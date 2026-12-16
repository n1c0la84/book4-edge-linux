#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Book4 14": compare ADSP interrupts and CX entries with and without auto brightness."""
import argparse
import csv
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

UNIT = "book4-autobrightness.service"
LOG = Path("/var/log/book4-sleep.csv")
PM = Path("/sys/power/suspend_stats")
AC = Path("/sys/class/power_supply/samsung-galaxybook-ac/online")
BAT = Path("/sys/class/power_supply/samsung-galaxybook-battery")
RATE = 19_200_000


def interrupts():
    # Live DT remoteproc@6800000/glink-edge: IPCC client 3, signal 0.
    with open("/proc/interrupts") as f:
        ncpu = len(next(f).split())
        for line in f:
            fields = line.split()
            if fields[-4:] == ["ipcc", "196608", "Edge", "glink-smem"]:
                return sum(map(int, fields[1:1 + ncpu]))
    raise RuntimeError("ADSP GLINK interrupt not found")


def sample(seconds=20):
    baseline = last = interrupts()
    start = time.monotonic()
    bursts = []
    while time.monotonic() - start < seconds:
        time.sleep(0.05)
        count = interrupts()
        if count != last:
            bursts.append(time.monotonic() - start)
            last = count
    gaps = [b - a for a, b in zip(bursts, bursts[1:])]
    periodic = sum(0.9 <= gap <= 1.1 for gap in gaps)
    print(f"ADSP GLINK in {time.monotonic()-start:.1f}s: {last-baseline} IRQs, "
          f"{len(bursts)} changed polls, {periodic}/{len(gaps)} gaps near 1 s", flush=True)


def check_power():
    if AC.read_text().strip() != "0" or (BAT / "status").read_text().strip() != "Discharging":
        raise RuntimeError("Unplug while awake and wait for Discharging. On AC, lid close only locks")
    if int((BAT / "capacity").read_text()) <= 10:
        raise RuntimeError("Low battery. Recharge before testing")


def wake_source():
    try:
        irq = Path("/sys/power/pm_wakeup_irq").read_text().strip()
        if irq.isdecimal():
            path = Path("/sys/kernel/irq") / irq
            print(f"Wake IRQ {irq}", end=" ")
            print((path / "actions").read_text().strip(), "hardware IRQ",
                  (path / "hwirq").read_text().strip())
    except OSError:
        print("Wake IRQ details unavailable")


def summarize(row):
    # The CSV truncates wall time to minutes. Normalize by CX residency instead.
    cx = int(row["cxsd_ticks"]) / RATE
    ddr = int(row["ddr_ticks"]) / RATE
    entries = int(row["cxsd_entries"])
    minutes = int(row["minutes"])
    print(f"{row['start']}  {minutes} whole min, CX {cx:.1f}s, DDR {ddr:.1f}s, "
          f"CX entries {entries}, APSS entries {row['apss_entries']}, {row['radios']}")
    if row["status"] != "Discharging/Discharging/Discharging":
        raise RuntimeError("Charger state changed. Exclude this trial.")
    if minutes < 2:
        raise RuntimeError("Woke before two minutes. Exclude this trial.")
    if min(cx, ddr) < 0.9 * minutes * 60 or min(cx, ddr) < 120 or entries <= 0:
        raise RuntimeError("Too short or insufficient collapse. Exclude this trial.")
    print(f"{entries / cx:.4f} entries per second spent in CX collapse", flush=True)


def service(action):
    subprocess.run(["systemctl", "--user", action, UNIT], check=True, timeout=15)


def check_claim():
    invocation = subprocess.check_output(["systemctl", "--user", "show", "-p", "InvocationID",
                                          "--value", UNIT], text=True, timeout=10).strip()
    messages = subprocess.check_output(["journalctl", "--user", "-b", "--no-pager", "-o", "cat",
                                        "_SYSTEMD_INVOCATION_ID=" + invocation], text=True, timeout=10)
    if not invocation or "light sensor claimed;" not in messages:
        raise RuntimeError("Cannot verify a light claim for this service invocation")


def trial(label, active):
    input(f"\n{label}: press Enter when ready to sample, or Ctrl-C to quit. ")
    check_power()
    restore = False
    try:
        if not active:
            restore = True
            service("stop")
        time.sleep(3)
        sample()
        state = subprocess.check_output(["systemctl", "--user", "show", "-p", "ActiveState",
                                         "--value", UNIT], text=True, timeout=10).strip()
        if state != ("active" if active else "inactive"):
            raise RuntimeError(f"Unexpected {UNIT} state: {state}")
        if active:
            check_claim()
        check_power()
        offset = LOG.stat().st_size
        before = int((PM / "success").read_text())
        failed = (PM / "fail").read_text()
        start = time.time()
        print("Close the lid now on battery. Reopen after 3–5 min and wait for the report.", flush=True)
        deadline = time.monotonic() + 120
        while int((PM / "success").read_text()) == before:
            if (PM / "fail").read_text() != failed:
                raise RuntimeError("Kernel suspend failed. Check journalctl -b -u systemd-suspend.service")
            if time.monotonic() > deadline:
                raise RuntimeError("No suspend recorded. Check journalctl -b -u systemd-logind")
            time.sleep(1)
    finally:
        if restore:
            service("start")
            print("Automatic brightness restarted.", flush=True)

    print(f"Elapsed since lid prompt: {time.time() - start:.1f}s (includes time before lid close).")
    wake_source()
    print("Resumed. Waiting for the sleep report (usually about one minute).", flush=True)
    deadline = time.monotonic() + 150
    while time.monotonic() < deadline:
        with LOG.open("rb") as f:
            header = f.readline()
            f.seek(offset)
            data = f.read()
        if data.endswith(b"\n"):
            rows = list(csv.DictReader((header + data).decode().splitlines()))
            if len(rows) != 1 or int((PM / "success").read_text()) != before + 1:
                raise RuntimeError("Ambiguous sleep reports")
            stamp = time.mktime(time.strptime(rows[0]["start"], "%Y-%m-%dT%H:%M:%S"))
            if stamp < int(start) or (PM / "fail").read_text() != failed:
                raise RuntimeError("Stale report or failed suspend")
            summarize(rows[0])
            return
        time.sleep(2)
    raise RuntimeError("Timed out waiting for book4-sleep-log")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true",
                        help="A/B/A with three manual lid sleeps on battery; pause auto brightness in B")
    if not parser.parse_args().compare:
        sample()
        return
    if not sys.stdin.isatty() or os.geteuid() == 0:
        raise RuntimeError("Run as the logged-in user in a terminal")
    if "[s2idle]" not in Path("/sys/power/mem_sleep").read_text() or not LOG.is_file():
        raise RuntimeError("Requires s2idle and the Book4 sleep logger")
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, signal.default_int_handler)
    check_power()
    print("Save work. Stay on battery. Keep radios unchanged, close other sensor clients and pause audio.")
    for label, active in [("A1 on", True), ("B off", False), ("A2 on", True)]:
        service("is-active")
        trial(label, active)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.SubprocessError, KeyboardInterrupt, EOFError) as error:
        sys.exit(f"Stopped ({error or 'interrupted'}).")
