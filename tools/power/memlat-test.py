#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare host memory vote polling (e.g. 2/100/2 or 2/0/2 ms) on a quiet Book4 Edge 14."""
import argparse
from contextlib import contextmanager
import csv
import datetime as dt
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

import dbus
import memlat_window as window

spec = importlib.util.spec_from_file_location("awake", Path(__file__).with_name("awake-idle.py"))
awake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(awake)
POWER = Path("/sys/class/power_supply")
LOG = Path.home() / ".local/state/book4-drain"
MINUTES = 5
AUTOBRIGHTNESS_UNIT = "book4-autobrightness.service"


def autobrightness_active():
    try:
        res = subprocess.run(
            ["systemctl", "--user", "is-active", "--quiet", AUTOBRIGHTNESS_UNIT],
            timeout=5, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode == 0:
        return True
    if res.returncode in (3, 4):
        return False
    return None


@contextmanager
def paused_autobrightness(pause, quick):
    if quick:
        yield
        return
    active = autobrightness_active()
    if active is True and not pause:
        raise ValueError(
            f"{AUTOBRIGHTNESS_UNIT} is active and can drift brightness during a watt run; "
            "stop it first or pass --pause-autobrightness"
        )
    stopped = False
    if active is True and pause:
        subprocess.run(["systemctl", "--user", "stop", AUTOBRIGHTNESS_UNIT], check=True, timeout=15)
        stopped = True
        print(f"Paused {AUTOBRIGHTNESS_UNIT} for fixed-brightness watt run.", flush=True)
        time.sleep(1)
    try:
        yield
    finally:
        if stopped:
            try:
                subprocess.run(["systemctl", "--user", "start", AUTOBRIGHTNESS_UNIT], check=True, timeout=15)
                print(f"Restarted {AUTOBRIGHTNESS_UNIT}.", flush=True)
            except (OSError, subprocess.SubprocessError) as error:
                print(f"WARNING: failed to restart {AUTOBRIGHTNESS_UNIT} ({error}).", file=sys.stderr, flush=True)


def conditions():
    read = window.read
    if (read(POWER / "samsung-galaxybook-ac/online") != "0" or
            read(POWER / "samsung-galaxybook-battery/status") != "Discharging"):
        raise ValueError("stay on battery")
    panel, = Path("/sys/class/drm").glob("card*-eDP-1/dpms")
    if read(panel) != "On":
        raise ValueError("internal display must stay on")
    backlight, = Path("/sys/class/backlight").glob("*")
    wlan, = Path("/sys/class/net").glob("wl*/operstate")
    radios = sorted((read(p / "type"), read(p / "soft"), read(p / "hard"))
                    for p in Path("/sys/class/rfkill").glob("rfkill*"))
    return dict(brightness_pct=str(round(100 * int(read(backlight / "brightness")) /
                                         int(read(backlight / "max_brightness")))),
                display="On", status="Discharging", wifi=read(wlan),
                kbd=read(Path("/sys/class/leds/samsung-galaxybook::kbd_backlight/brightness")),
                radios=radios)


def log_rows(ends, expected, brightness):
    # book4-drain timestamps the END of each minute. Allow a few seconds
    # for process accounting. Never take the minute crossing a switch.
    paths = {LOG / dt.datetime.fromtimestamp(t).strftime("drain-%Y-%m.csv") for t in ends}
    rows = {}
    for path in paths:
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                stamp = dt.datetime.fromisoformat(row["time"]).timestamp()
                end = int(stamp // 60) * 60
                if end not in ends:
                    continue
                if end in rows or stamp - end > 4:
                    raise ValueError(f"duplicate or delayed log row at {row['time']}")
                brightness.add(int(row["brightness_pct"]))
                for key, value in expected.items():
                    if key != "radios" and row[key] != value:
                        raise ValueError(f"{key} changed at {row['time']}, discard run")
                watts = float(row["w_avg"])
                if not math.isfinite(watts) or watts <= 0:
                    raise ValueError("invalid drain reading")
                rows[end] = watts
    if rows.keys() != set(ends):
        raise ValueError("missing battery minutes, check book4-drain.service")
    return [rows[t] for t in ends]


def summarize(first, last, elapsed, labels, watts=None):
    a, d0 = first
    b, d1 = last
    if labels.keys() != d0.keys() or labels.keys() != d1.keys():
        raise ValueError("genpd counters disagree with DT")
    def delta(key):
        value = b[key] - a[key]
        if value < 0:
            raise ValueError("counter reset")
        return value

    result = dict(IRQ_s=delta("mailbox_cpu0") / elapsed,
                  CPU0_ms=delta((0, 1, "time")) / delta((0, 1, "usage")) / 1000,
                  CPU_pct=100 * delta("busy") / delta("all"),
                  GPU_pct=100 * delta("active") / (delta("active") + delta("suspended")))
    if watts is not None:
        result["W"] = statistics.mean(watts)
    for key, label in labels.items():
        ms, count, above, slept = (y-x for x, y in zip(d0[key], d1[key]))
        if slept or min(ms, count, above) < 0:
            raise ValueError("suspend or domain counter reset")
        if label == "CL5":
            result["CL5_" + key[0][-1]] = ms / (10 * elapsed)
            if key[0] == "cpu-cluster0":
                result["CL5_ms"] = ms / count if count else 0
        if label == "SS1":
            result["SS1_pct"] = ms / (10 * elapsed)
    return result


def exchange(helper, token=None):
    if token:
        print(token, file=helper.stdin, flush=True)
    response = helper.stdout.readline()
    if not response:
        raise ValueError("privileged helper exited early")
    return response.strip()


def vote_counts():
    # trans_stat uses the cached vote. Reading cur_freq here would add SCMI calls.
    counts = {}
    for bus in window.BUSES:
        table = (bus / "trans_stat").read_text()
        match = re.search(r"^Total transition : (\d+)$", table, re.MULTILINE)
        if not match:
            raise ValueError(f"{bus.name} transition count unavailable")
        counts[bus.name] = int(match[1])
    return counts


def ddr_ticks(raw):
    # qcom_stats omits frequency bins until the first visit. Keep clock plan
    # indices as part of the key, and exclude separate low-power-mode rows.
    if isinstance(raw, dict) and "error" in raw:
        raise ValueError(raw["error"])
    ticks = {}
    for line in raw.splitlines():
        if line.startswith("DDR LPM Stat"):
            continue
        match = re.fullmatch(r"DDR Freq (\d+)Mhz:\s+CP IDX:(\d+)\s+count:\d+\s+Duration \(ticks\):(\d+)", line)
        if not match:
            raise ValueError("unexpected qcom_stats DDR format")
        mhz, index, duration = map(int, match.groups())
        if (mhz, index) in ticks:
            raise ValueError("duplicate DDR frequency bin")
        ticks[mhz, index] = duration
    if not ticks:
        raise ValueError("no DDR frequency bins in qcom_stats")
    return ticks


def ddr_report(raw0, raw1):
    ticks0, ticks1 = ddr_ticks(raw0), ddr_ticks(raw1)
    if not ticks0.keys() <= ticks1.keys():
        raise ValueError("missing DDR frequency bins")
    bins = {key: n - ticks0.get(key, 0) for key, n in ticks1.items()}
    if min(bins.values()) < 0:
        raise ValueError("DDR counter reset")
    total = sum(bins.values())
    if not total:
        detail = "all zero" if not any(ticks1.values()) else "unchanged"
        raise ValueError(f"DDR frequency durations {detail} across {len(bins)} bins")
    shares = " ".join(f"{mhz}/{idx} {100 * n / total:.1f}%" for (mhz, idx), n in sorted(bins.items()) if n)
    return f"DDR frequency ticks ({total}), MHz/plan: {shares}"


def memory_report(before, after, elapsed):
    votes0, raw0 = before
    votes1, raw1 = after
    if votes0.keys() != votes1.keys():
        raise ValueError("missing Linux vote counters")
    changes = {bus: votes1[bus] - n for bus, n in votes0.items()}
    if min(changes.values()) < 0:
        raise ValueError("Linux vote counter reset")
    rates = " ".join(f"{bus} {count / elapsed:.2f}" for bus, count in changes.items())
    try:
        residency = ddr_report(raw0, raw1)
    except ValueError as error:
        residency = f"DDR residency unavailable ({error}). Skip DDR residency comparison."
    return f"Linux vote transitions/s: {rates}\n{residency}"


def probe_ddr():
    # Check the firmware counter independently of all polling experiments.
    command = ["sudo", "-n", "/usr/bin/cat", str(window.DDR_STATS)]
    subprocess.run(["sudo", "-v"], check=True)
    first = subprocess.check_output(command, text=True)
    time.sleep(3)
    last = subprocess.check_output(command, text=True)
    print(ddr_report(first, last))


def measure(helper, name, initial, labels, brightness, quick, memory_reports=None, target_ms=100):
    if exchange(helper, "slow" if name == "B" else None) != name:
        raise ValueError("unexpected phase")
    if quick:
        start = time.time() + 5
        duration = 55
    else:
        start = (int(time.time() + 22) // 60 + 1) * 60
        duration = 60 * MINUTES
    print(f"{name} verified {target_ms if name == 'B' else 2} ms, "
          f"sampling from {dt.datetime.fromtimestamp(start):%H:%M:%S}", flush=True)

    levels = set()
    memory = []

    def endpoint(token, target):
        time.sleep(max(0, target - time.time()))
        current = conditions()
        levels.add(int(current.pop("brightness_pct")))
        if abs(time.time() - target) > 2 or current != initial:
            raise ValueError("missed boundary or changed conditions, discard run")
        counters, _ = awake.snapshot(False)
        votes = vote_counts() if memory_reports is not None else None
        raw = json.loads(exchange(helper, token))
        if memory_reports is not None:
            raw, ddr = raw
            memory.append((votes, ddr))
        return counters, awake.parse_domains(raw)

    before = time.monotonic()
    boot = time.clock_gettime(time.CLOCK_BOOTTIME)
    first = endpoint("start", start)
    t0 = time.monotonic()
    last = endpoint("end", start + duration)
    elapsed = time.monotonic() - t0
    if (abs(elapsed - duration) > 2 or
            abs(time.clock_gettime(time.CLOCK_BOOTTIME) - boot - (time.monotonic() - before)) > 0.1):
        raise ValueError("sleep or clock change, discard run")
    if memory_reports is not None:
        memory_reports.append(f"{name} {memory_report(*memory, elapsed)}")
    if quick:
        brightness.update(levels)
        return summarize(first, last, elapsed, labels)
    time.sleep(5)  # let the logger finish the final minute
    ends = [start + 60 * i for i in range(1, MINUTES + 1)]
    watts = log_rows(ends, initial, levels)
    brightness.update(levels)
    print(f"{name} brightness % {sorted(levels)}, W per minute:", *watts, flush=True)
    return summarize(first, last, elapsed, labels, watts)


def run(initial, labels, quick, ddr_stats, target_ms=100, pause_autobrightness=False):
    window.validate_interval(target_ms)
    brightness = set()
    memory_reports = [] if ddr_stats else None
    with paused_autobrightness(pause_autobrightness, quick):
        subprocess.run(["sudo", "-v"], check=True)
        bus = dbus.SessionBus(private=True)
        try:
            service = "org.freedesktop.ScreenSaver"
            screen = dbus.Interface(bus.get_object(service, "/org/freedesktop/ScreenSaver"), service)
            screen.Inhibit("Book4 memlat test", "Measure screen-on idle power")
            command = ["sudo", "-n", "/usr/bin/python3", "-I", "-S", str(Path(window.__file__).resolve()),
                       "--interval", str(target_ms)]
            if quick:
                command.append("--quick")
            if ddr_stats:
                command.append("--ddr-stats")
            with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as helper:
                try:
                    results = [measure(helper, name, initial, labels, brightness, quick,
                                       memory_reports, target_ms=target_ms)
                               for name in ("A1", "B", "A2")]
                finally:
                    # Close the pipe and let rollback finish before checking sysfs,
                    # even on Ctrl-C (Popen's own interrupt wait is very short).
                    helper.stdin.close()
                    helper.wait(timeout=10)
            if helper.returncode:
                raise ValueError(f"helper exited with {helper.returncode}")
        finally:
            bus.close()  # Omarchy drops the inhibition when this private connection closes
            try:
                window.check(2)
            except (OSError, ValueError) as error:
                sys.exit(f"WARNING: 2 ms restore unverified ({error}). Reboot before further testing.")
            print("Verified DDR, LLCC and DDR-QoS back at 2 ms.")
    if len(brightness) != 1:
        print("Brightness varied. Repeat in steady lighting before drawing conclusions.")
        for row in results:
            row.pop("W", None)
    if memory_reports:
        print(*memory_reports, sep="\n")
    print("GPU_pct is runtime-active. CL5_0/1/2 are percentages. CL5_ms is cluster 0.")
    print("Metric          A1        B       A2    B-mean(A)")
    for key in results[0]:
        a, b, c = (r[key] for r in results)
        print(f"{key:10s}{a:8.2f} {b:8.2f} {c:8.2f}    {b-(a+c)/2:+8.2f}")
    print("Compare A1 and A2 for drift before interpreting the B difference.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="read-only preflight, no sudo or inhibitor")
    parser.add_argument("--quick", action="store_true",
                        help="3 min, 5 s settling and 55 s of counters per phase, no watt comparison")
    parser.add_argument("--ddr-stats", action="store_true",
                        help="also compare Linux vote transitions and Qualcomm DDR frequency residency")
    parser.add_argument("--probe-ddr", action="store_true",
                        help="read DDR counters twice over 3 s using sudo, without changing polling")
    parser.add_argument("--interval", type=int, default=100,
                        help="polling interval in ms for phase B (0 or 10-1000; default 100)")
    parser.add_argument("--pause-autobrightness", action="store_true",
                        help="temporarily stop book4-autobrightness.service during a watt run and restart it on exit")
    args = parser.parse_args()
    window.validate_interval(args.interval)
    if args.probe_ddr and (args.quick or args.check or args.ddr_stats or
                          args.pause_autobrightness or args.interval != 100):
        parser.error("use --probe-ddr on its own")
    if os.geteuid() == 0:
        parser.error("run as your desktop user, without sudo")
    if b"samsung,galaxy-book4-edge-14" not in (awake.DT / "compatible").read_bytes().split(b"\0"):
        parser.error("expected Book4 Edge 14")
    if args.ddr_stats or args.probe_ddr:
        node = awake.DT / "soc@0/sram@c3f0000"
        if node.is_dir() and not (node / "qcom,qmp").exists():
            print("No qcom,qmp on RPMh stats. DDR durations may be stale. Linux vote counts are separate.")
    if args.probe_ddr:
        probe_ddr()
        return
    window.check(2)
    labels = awake.domain_labels()
    if list(labels.values()).count("CL5") != 3 or "SS1" not in labels.values():
        parser.error("unexpected idle states")
    initial = conditions()
    if "mailbox_cpu0" not in awake.snapshot(False)[0]:
        parser.error("CPUCP mailbox unavailable")
    print(f"2 ms on all three buses, phase B target {args.interval} ms, {initial.pop('brightness_pct')}% brightness.")
    if args.interval == 0:
        print("Note: 0 ms stops the periodic devfreq worker during B (cur_freq stays live on demand; trans_stat pauses until 2 ms is restored).")
    if args.quick:
        print("Quick test, 5 s settling + 55 s sampling per phase. No watt comparison.")
    else:
        if args.check and autobrightness_active() is True:
            print(f"Note: {AUTOBRIGHTNESS_UNIT} is active; stop it or pass --pause-autobrightness for a 19-min watt run.")
        end = int((time.time() - 5) // 60) * 60
        last = log_rows([end], {"status": "Discharging"}, set())
        print(f"Last minute {last[0]} W.")
    if args.ddr_stats:
        print("Linux vote counters:", vote_counts())
        if args.check:
            print("Use --probe-ddr separately to check privileged DDR counters without changing polling.")
    if not args.check:
        minutes = 3 if args.quick else 19
        print(f"Keep lid open on battery, hands off for ~{minutes} min. Automatic screen lock will be inhibited.")
        run(initial, labels, args.quick, args.ddr_stats,
            target_ms=args.interval, pause_autobrightness=args.pause_autobrightness)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Cancelled. Discard incomplete run.")
    except (OSError, ValueError, KeyError, ZeroDivisionError, dbus.DBusException,
            subprocess.SubprocessError) as error:
        sys.exit(f"Test stopped: {error}")
