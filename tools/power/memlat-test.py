#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare host memory vote polling at 2/100/2 ms on a quiet Book4 Edge 14."""
import argparse
import csv
import datetime as dt
import importlib.util
import json
import math
import os
from pathlib import Path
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


def measure(helper, name, initial, labels, brightness, quick):
    if exchange(helper, "slow" if name == "B" else None) != name:
        raise ValueError("unexpected phase")
    if quick:
        start = time.time() + 5
        duration = 55
    else:
        start = (int(time.time() + 22) // 60 + 1) * 60
        duration = 60 * MINUTES
    print(f"{name} verified {100 if name == 'B' else 2} ms, "
          f"sampling from {dt.datetime.fromtimestamp(start):%H:%M:%S}", flush=True)

    levels = set()

    def endpoint(token, target):
        time.sleep(max(0, target - time.time()))
        current = conditions()
        levels.add(int(current.pop("brightness_pct")))
        if abs(time.time() - target) > 2 or current != initial:
            raise ValueError("missed boundary or changed conditions, discard run")
        counters, _ = awake.snapshot(False)
        return counters, awake.parse_domains(json.loads(exchange(helper, token)))

    before = time.monotonic()
    boot = time.clock_gettime(time.CLOCK_BOOTTIME)
    first = endpoint("start", start)
    t0 = time.monotonic()
    last = endpoint("end", start + duration)
    elapsed = time.monotonic() - t0
    if (abs(elapsed - duration) > 2 or
            abs(time.clock_gettime(time.CLOCK_BOOTTIME) - boot - (time.monotonic() - before)) > 0.1):
        raise ValueError("sleep or clock change, discard run")
    if quick:
        brightness.update(levels)
        return summarize(first, last, elapsed, labels)
    time.sleep(5)  # let the logger finish the final minute
    ends = [start + 60 * i for i in range(1, MINUTES + 1)]
    watts = log_rows(ends, initial, levels)
    brightness.update(levels)
    print(f"{name} brightness % {sorted(levels)}, W per minute:", *watts, flush=True)
    return summarize(first, last, elapsed, labels, watts)


def run(initial, labels, quick):
    brightness = set()
    subprocess.run(["sudo", "-v"], check=True)
    bus = dbus.SessionBus(private=True)
    try:
        service = "org.freedesktop.ScreenSaver"
        screen = dbus.Interface(bus.get_object(service, "/org/freedesktop/ScreenSaver"), service)
        screen.Inhibit("Book4 memlat test", "Measure screen-on idle power")
        command = ["sudo", "-n", "/usr/bin/python3", "-I", "-S", str(Path(window.__file__).resolve())]
        if quick:
            command.append("--quick")
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as helper:
            try:
                results = [measure(helper, name, initial, labels, brightness, quick)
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
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run as your desktop user, without sudo")
    if b"samsung,galaxy-book4-edge-14" not in (awake.DT / "compatible").read_bytes().split(b"\0"):
        parser.error("expected Book4 Edge 14")
    window.check(2)
    labels = awake.domain_labels()
    if list(labels.values()).count("CL5") != 3 or "SS1" not in labels.values():
        parser.error("unexpected idle states")
    initial = conditions()
    if "mailbox_cpu0" not in awake.snapshot(False)[0]:
        parser.error("CPUCP mailbox unavailable")
    print(f"2 ms on all three buses, {initial.pop('brightness_pct')}% brightness.")
    if args.quick:
        print("Quick test, 5 s settling + 55 s sampling per phase. No watt comparison.")
    else:
        end = int((time.time() - 5) // 60) * 60
        last = log_rows([end], {"status": "Discharging"}, set())
        print(f"Last minute {last[0]} W.")
    if not args.check:
        minutes = 3 if args.quick else 19
        print(f"Keep lid open on battery, hands off for ~{minutes} min. Automatic screen lock will be inhibited.")
        run(initial, labels, args.quick)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Cancelled. Discard incomplete run.")
    except (OSError, ValueError, KeyError, ZeroDivisionError, dbus.DBusException,
            subprocess.SubprocessError) as error:
        sys.exit(f"Test stopped: {error}")
