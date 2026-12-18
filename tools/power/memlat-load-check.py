#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify memory-bandwidth scaling and throughput at 2/0/2 or 2/N/2 ms on Book4 Edge 14."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import memlat_window as window

CPUFREQ_POLICIES = (0, 4, 8)


def mailbox_cpu0():
    with open("/proc/interrupts") as stream:
        width = len(next(stream).split())
        for line in stream:
            fields = line.split()
            if len(fields) > width + 1 and fields[-1] == "apss_cpucp_mbox":
                return int(fields[1])
    raise ValueError("CPUCP mailbox IRQ not found in /proc/interrupts")


def read_bus_freqs():
    freqs = {}
    for bus in window.BUSES:
        val = int(window.read(bus / "cur_freq"))
        freqs[bus.name] = val // 1_000_000 if bus.name in ("ddr", "llcc") else val
    return freqs


def read_cpu_freqs():
    freqs = {}
    for policy in CPUFREQ_POLICIES:
        path = Path(f"/sys/devices/system/cpu/cpufreq/policy{policy}/scaling_cur_freq")
        try:
            freqs[policy] = int(window.read(path)) // 1000
        except (OSError, ValueError):
            freqs[policy] = None
    return freqs


def exchange(helper, token=None):
    if token:
        print(token, file=helper.stdin, flush=True)
    response = helper.stdout.readline()
    if not response:
        raise ValueError("privileged helper exited early")
    return response.strip()


def measure_load(seconds, size_mb, src=None, dst=None):
    if src is None or dst is None:
        size = size_mb * 1024 * 1024
        src = bytearray(b"\x5a") * size
        dst = bytearray(size)
        dst[:] = src  # fault in pages before timing

    irq0 = mailbox_cpu0()
    copies = 0
    slice_copies = 0
    per_sec = []
    t0 = slice_t0 = time.monotonic()
    while True:
        dst[:] = src
        copies += 1
        slice_copies += 1
        now = time.monotonic()
        if now - slice_t0 >= 1.0:
            per_sec.append((slice_copies * len(src) * 2) / ((now - slice_t0) * 1e9))
            slice_copies = 0
            slice_t0 = now
        if now - t0 >= seconds:
            break
    elapsed = now - t0
    if slice_copies and now - slice_t0 >= 0.2:
        per_sec.append((slice_copies * len(src) * 2) / ((now - slice_t0) * 1e9))
    irq1 = mailbox_cpu0()
    if irq1 < irq0 or elapsed <= 0:
        raise ValueError("invalid IRQ or clock delta")

    # Read CPU freq and very first bus cur_freq right after the silent pass,
    # before repeated cur_freq probing can wake CPUCP.
    cpu_mhz = read_cpu_freqs()
    first = read_bus_freqs()
    last = dict(first)
    peaks = dict(first)

    burst_copies = 0
    t1 = time.monotonic()
    next_sample = t1 + 0.25
    while True:
        dst[:] = src
        burst_copies += 1
        now = time.monotonic()
        if now >= next_sample:
            last = read_bus_freqs()
            for bus, val in last.items():
                peaks[bus] = max(peaks[bus], val)
            next_sample = now + 0.25
        if now - t1 >= 1.0:
            break
    burst_elapsed = now - t1
    burst_gb_s = (burst_copies * len(src) * 2) / (burst_elapsed * 1e9)

    # Each dst[:] = src reads len(src) bytes and writes len(src) bytes.
    gb_s = (copies * len(src) * 2) / (elapsed * 1e9)
    if not per_sec:
        per_sec.append(gb_s)
    return {
        "gb_s": gb_s,
        "per_sec": per_sec,
        "burst_gb_s": burst_gb_s,
        "irq_s": (irq1 - irq0) / elapsed,
        "cpu_mhz": cpu_mhz,
        "first": first,
        "last": last,
        "ddr_mhz": peaks["ddr"],
        "llcc_mhz": peaks["llcc"],
        "ddr_qos": peaks["ddr-qos"],
    }


def run_live(seconds, size_mb, target_ms=0, idle_before=0.0):
    window.validate_interval(target_ms)
    window.check(2)
    size = size_mb * 1024 * 1024
    src = bytearray(b"\x5a") * size
    dst = bytearray(size)
    dst[:] = src

    subprocess.run(["sudo", "-v"], check=True)
    command = [
        "sudo", "-n", "/usr/bin/python3", "-I", "-S",
        str(Path(window.__file__).resolve()), "--quick", "--interval", str(target_ms),
    ]
    results = []
    try:
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as helper:
            try:
                for phase in ("A1", "B", "A2"):
                    if exchange(helper, "slow" if phase == "B" else None) != phase:
                        raise ValueError(f"unexpected phase {phase}")
                    json.loads(exchange(helper, "start"))
                    if idle_before > 0:
                        time.sleep(idle_before)
                    row = measure_load(seconds, size_mb, src=src, dst=dst)
                    json.loads(exchange(helper, "end"))
                    results.append((phase, target_ms if phase == "B" else 2, row))
            finally:
                helper.stdin.close()
                helper.wait(timeout=10)
        if helper.returncode:
            raise ValueError(f"helper exited with {helper.returncode}")
    finally:
        try:
            window.check(2)
        except (OSError, ValueError) as error:
            sys.exit(f"WARNING: 2 ms restore unverified ({error}). Reboot before further testing.")
    return results


def format_cpu_freqs(cpu_mhz):
    return "/".join("-" if cpu_mhz.get(p) is None else str(cpu_mhz[p]) for p in CPUFREQ_POLICIES)


def print_results(rows):
    print("Phase  Interval   GB/s  BurstGB/s   IRQ/s  DDR first->peak  LLCC first->peak   QoS  CPU0/4/8 MHz")
    for phase, ms, row in rows:
        ddr = f"{row['first']['ddr']:4d}->{row['ddr_mhz']:4d}"
        llcc = f"{row['first']['llcc']:4d}->{row['llcc_mhz']:4d}"
        qos = f"{row['first']['ddr-qos']}->{row['ddr_qos']}"
        print(f"{phase:5s}  {ms:5d} ms  {row['gb_s']:5.2f}      {row['burst_gb_s']:5.2f}  "
              f"{row['irq_s']:6.1f}  {ddr:15s}  {llcc:16s}  {qos:>5s}  {format_cpu_freqs(row['cpu_mhz'])}")
    for phase, _, row in rows:
        slices = ", ".join(f"{val:.2f}" for val in row["per_sec"])
        print(f"  {phase} slices (GB/s): {slices}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="unprivileged single-pass load smoke test at current polling interval")
    parser.add_argument("--seconds", type=int, default=4,
                        help="timed streaming duration per phase in seconds (2-15; default 4)")
    parser.add_argument("--size-mb", type=int, default=64,
                        help="buffer size in MiB per array (16-256; default 64)")
    parser.add_argument("--interval", type=int, default=0,
                        help="polling interval in ms for phase B (0 or 10-1000; default 0)")
    parser.add_argument("--cpu", type=int, default=None,
                        help="optional CPU core (0-11) to pin the workload to")
    parser.add_argument("--idle-before", type=float, default=0.0,
                        help="idle sleep seconds inside each phase before load (0-5; default 0)")
    args = parser.parse_args()
    if not 2 <= args.seconds <= 15:
        parser.error("--seconds must be 2-15")
    if not 16 <= args.size_mb <= 256:
        parser.error("--size-mb must be 16-256")
    if not 0.0 <= args.idle_before <= 5.0:
        parser.error("--idle-before must be 0-5")
    window.validate_interval(args.interval)
    if args.cpu is not None:
        if not 0 <= args.cpu <= 11:
            parser.error("--cpu must be 0-11")
        os.sched_setaffinity(0, {args.cpu})
    if os.geteuid() == 0:
        parser.error("run as your desktop user, without sudo")

    if args.check:
        intervals = [window.read(p) for p in window.INTERVALS]
        pin = f", pinned CPU {args.cpu}" if args.cpu is not None else ""
        print(f"Current polling intervals (ms): {', '.join(intervals)}{pin}")
        if args.idle_before > 0:
            time.sleep(args.idle_before)
        row = measure_load(args.seconds, args.size_mb)
        print_results([("check", int(intervals[0]), row)])
        return

    results = run_live(args.seconds, args.size_mb, target_ms=args.interval, idle_before=args.idle_before)
    print("Verified DDR, LLCC and DDR-QoS back at 2 ms.")
    print_results(results)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Cancelled.")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"Load check stopped: {error}")
