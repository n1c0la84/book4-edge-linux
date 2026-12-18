#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify memory-bandwidth scaling and throughput at 2/0/2 ms on Book4 Edge 14."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import memlat_window as window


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
    t0 = time.monotonic()
    while time.monotonic() - t0 < seconds:
        dst[:] = src
        copies += 1
    elapsed = time.monotonic() - t0
    irq1 = mailbox_cpu0()
    if irq1 < irq0 or elapsed <= 0:
        raise ValueError("invalid IRQ or clock delta")

    # Separate 1 s loaded burst for on-demand cur_freq peak sampling so the
    # timed pass measures pure memcpy throughput and uncontaminated IRQ/s.
    peaks = read_bus_freqs()
    t1 = time.monotonic()
    next_sample = t1 + 0.2
    while time.monotonic() - t1 < 1.0:
        dst[:] = src
        now = time.monotonic()
        if now >= next_sample:
            sample = read_bus_freqs()
            for bus, val in sample.items():
                peaks[bus] = max(peaks[bus], val)
            next_sample = now + 0.25

    # Each dst[:] = src reads len(src) bytes and writes len(src) bytes.
    gb_s = (copies * len(src) * 2) / (elapsed * 1e9)
    return {
        "gb_s": gb_s,
        "irq_s": (irq1 - irq0) / elapsed,
        "ddr_mhz": peaks["ddr"],
        "llcc_mhz": peaks["llcc"],
        "ddr_qos": peaks["ddr-qos"],
    }


def run_live(seconds, size_mb):
    window.check(2)
    size = size_mb * 1024 * 1024
    src = bytearray(b"\x5a") * size
    dst = bytearray(size)
    dst[:] = src

    subprocess.run(["sudo", "-v"], check=True)
    command = [
        "sudo", "-n", "/usr/bin/python3", "-I", "-S",
        str(Path(window.__file__).resolve()), "--quick", "--interval", "0",
    ]
    results = []
    try:
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as helper:
            try:
                for phase in ("A1", "B", "A2"):
                    if exchange(helper, "slow" if phase == "B" else None) != phase:
                        raise ValueError(f"unexpected phase {phase}")
                    json.loads(exchange(helper, "start"))
                    row = measure_load(seconds, size_mb, src=src, dst=dst)
                    json.loads(exchange(helper, "end"))
                    results.append((phase, 0 if phase == "B" else 2, row))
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="unprivileged single-pass load smoke test at current polling interval")
    parser.add_argument("--seconds", type=int, default=4,
                        help="timed streaming duration per phase in seconds (2-15; default 4)")
    parser.add_argument("--size-mb", type=int, default=64,
                        help="buffer size in MiB per array (16-256; default 64)")
    args = parser.parse_args()
    if not 2 <= args.seconds <= 15:
        parser.error("--seconds must be 2-15")
    if not 16 <= args.size_mb <= 256:
        parser.error("--size-mb must be 16-256")
    if os.geteuid() == 0:
        parser.error("run as your desktop user, without sudo")

    if args.check:
        intervals = [window.read(p) for p in window.INTERVALS]
        print(f"Current polling intervals (ms): {', '.join(intervals)}")
        row = measure_load(args.seconds, args.size_mb)
        print(f"Load smoke ({args.seconds} s, {args.size_mb} MiB x2): "
              f"{row['gb_s']:.2f} GB/s, {row['irq_s']:.1f} IRQ/s, "
              f"peak DDR {row['ddr_mhz']} MHz, LLCC {row['llcc_mhz']} MHz, DDR-QoS {row['ddr_qos']}")
        return

    results = run_live(args.seconds, args.size_mb)
    print("Verified DDR, LLCC and DDR-QoS back at 2 ms.")
    print("Phase  Interval  GB/s    IRQ/s    DDR_MHz  LLCC_MHz  DDR-QoS")
    for phase, ms, row in results:
        print(f"{phase:5s}  {ms:5d} ms  {row['gb_s']:5.2f}  {row['irq_s']:7.1f}  "
              f"{row['ddr_mhz']:7d}  {row['llcc_mhz']:8d}  {row['ddr_qos']:7d}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Cancelled.")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"Load check stopped: {error}")
