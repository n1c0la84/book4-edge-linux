#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Privileged half of memlat-test.py. Only accept fixed synchronization tokens."""
import argparse
from contextlib import contextmanager
import fcntl
import json
from pathlib import Path
import signal
import sys

BUSES = [Path("/sys/class/devfreq") / name for name in ("ddr", "llcc", "ddr-qos")]
INTERVALS = [bus / "polling_interval" for bus in BUSES]
GENPD = [Path("/sys/kernel/debug/pm_genpd") / f"power-domain-{name}/idle_states"
         for name in ("cpu-cluster0", "cpu-cluster1", "cpu-cluster2", "system")]
DDR_STATS = Path("/sys/kernel/debug/qcom_stats/ddr_stats")
SIGNALS = (signal.SIGALRM, signal.SIGHUP, signal.SIGTERM, signal.SIGINT)


def read(path):
    return path.read_text().strip()


def check(ms):
    for bus in BUSES:
        for field, expected in (("governor", "remote"), ("timer", "deferrable"),
                                ("polling_interval", str(ms))):
            if read(bus / field) != expected:
                raise ValueError(f"expected {bus.name} {field} = {expected}")


def write(path, value):
    path.write_text(value + "\n")
    if read(path) != value:
        raise OSError(f"{path} failed read-back for {value} ms")


def validate_interval(ms):
    if isinstance(ms, bool) or not isinstance(ms, int) or (ms != 0 and not 10 <= ms <= 1000):
        raise ValueError(f"unsupported phase B interval {ms} ms (use 0 or 10-1000)")
    return ms


@contextmanager
def slow_polling(target_ms=100):
    validate_interval(target_ms)
    check(2)
    saved = {path: read(path) for path in INTERVALS}
    if set(saved.values()) != {"2"}:
        raise ValueError("polling intervals changed during preflight")
    try:
        for path in INTERVALS:
            write(path, str(target_ms))
        check(target_ms)
        yield
    finally:
        # Even a failed write may have reached sysfs. Try all three independently.
        signal.alarm(0)
        previous = signal.pthread_sigmask(signal.SIG_BLOCK, SIGNALS)
        try:
            errors = []
            for path, value in saved.items():
                try:
                    write(path, value)
                except OSError as error:
                    errors.append(str(error))
            if errors:
                raise RuntimeError("RESTORE FAILED: " + ", ".join(errors))
            check(2)
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, previous)


def request(token):
    line = sys.stdin.readline()
    if not line:
        raise SystemExit(1)
    if line != token + "\n":
        raise ValueError(f"expected {token}")


def phase(name, ms, ddr_stats):
    check(ms)
    print(name, flush=True)
    for endpoint in ("start", "end"):
        request(endpoint)
        check(ms)
        domains = "".join(p.read_text() for p in GENPD)
        if ddr_stats:
            try:
                raw = DDR_STATS.read_text()
            except OSError as error:
                # The optional statistics file is independent of genpd and
                # polling read-back. Keep those mandatory checks intact.
                raw = {"error": str(error)}
            print(json.dumps([domains, raw]), flush=True)
        else:
            print(json.dumps(domains), flush=True)


def stop(signum, frame):
    raise SystemExit(f"Memlat helper interrupted by signal {signum}")


def main(quick=False, ddr_stats=False, target_ms=100):
    validate_interval(target_ms)
    for sig in SIGNALS:
        signal.signal(sig, stop)
    if b"samsung,galaxy-book4-edge-14" not in Path(
            "/sys/firmware/devicetree/base/compatible").read_bytes().split(b"\0"):
        raise ValueError("expected Book4 Edge 14")
    with INTERVALS[0].open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        signal.alarm(450)
        phase("A1", 2, ddr_stats)
        request("slow")
        signal.alarm(90 if quick else 420)
        with slow_polling(target_ms):
            phase("B", target_ms, ddr_stats)
        signal.alarm(450)
        phase("A2", 2, ddr_stats)
        signal.alarm(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--ddr-stats", action="store_true")
    parser.add_argument("--interval", type=int, default=100)
    args = parser.parse_args()
    try:
        main(quick=args.quick, ddr_stats=args.ddr_stats, target_ms=args.interval)
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"Memlat helper: {error}")
