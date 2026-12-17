#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Book4 Edge 14 awake counters. Two snapshots, no tracing or PM changes."""
import argparse
from collections import Counter
import datetime as dt
import os
from pathlib import Path
import statistics
import subprocess
import time

CPU = Path("/sys/devices/system/cpu")
DT = Path("/sys/firmware/devicetree/base")
DOMAINS = [f"cpu-cluster{i}" for i in range(3)] + ["system"]
LABELS = {0x01000044: "CL4", 0x01000054: "CL5", 0x02000154: "SS1", 0x0200C354: "DRIPS"}


def domain_labels():
    # The system state's phandle order differs from lexical order on this DT.
    names = {}
    for p in (DT / "cpus/domain-idle-states").glob("*/phandle"):
        code = int.from_bytes((p.parent / "arm,psci-suspend-param").read_bytes(), "big")
        names[p.read_bytes()] = LABELS.get(code, hex(code))
    labels = {}
    for domain in DOMAINS:
        data = (DT / "psci" / f"power-domain-{domain}" / "domain-idle-states").read_bytes()
        for i in range(0, len(data), 4):
            labels[domain, f"S{i//4}"] = names[data[i:i+4]]
    return labels


def read_domains():
    files = [f"/sys/kernel/debug/pm_genpd/power-domain-{d}/idle_states" for d in DOMAINS]
    raw = subprocess.check_output(["sudo", "-n", "/usr/bin/cat", *files], text=True)
    return parse_domains(raw)


def parse_domains(raw):
    tables = raw.split("State  Time(ms)")
    if len(tables) != len(DOMAINS) + 1:
        raise ValueError("unexpected genpd idle_states format")
    result = {}
    for domain, table in zip(DOMAINS, tables[1:]):
        for line in table.splitlines()[1:]:
            state, ms, used, rejected, above, below, s2idle = line.split()
            result[domain, state] = (int(ms), int(used), int(above), int(s2idle))
    return result


def probe_memlat():
    # This separate experiment deliberately generates a few mailbox requests.
    # Never include these reads in a passive idle sample.
    irq, = [p.parent for p in Path("/sys/kernel/irq").glob("*/actions")
            if p.read_text().strip() == "apss_cpucp_mbox"]

    def count():
        return sum(map(int, (irq / "per_cpu_count").read_text().split(",")))

    print(f"CPUCP IRQ {irq.name} during single reads, including concurrent traffic")
    for field in ("polling_interval", "cur_freq"):
        for bus in ("ddr", "llcc", "ddr-qos"):
            path = Path("/sys/class/devfreq") / bus / field
            samples = []
            for _ in range(15):
                time.sleep(0.041)
                before = count()
                path.read_text()
                samples.append(count() - before)
            print(f"{bus:8} {field:16} median {statistics.median(samples)}, "
                  f"range {min(samples)}–{max(samples)}")


def tasks():
    # Voluntary switches are a proxy for blocking activity, not CPU wakeups.
    result = {}
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            name = (proc / "comm").read_text(errors="replace").strip()
            for thread in (proc / "task").iterdir():
                stat = (thread / "stat").read_text(errors="replace").rsplit(")", 1)[1].split()
                key = (name, thread.name, stat[19])  # starttime guards against TID reuse
                status = (thread / "status").read_text(errors="replace")
                switches = int(status.split("\nvoluntary_ctxt_switches:", 1)[1].split()[0])
                result[key] = switches, int(stat[11]) + int(stat[12])
        except (OSError, ValueError, IndexError):
            continue  # short-lived or inaccessible task
    return result


def snapshot(domains):
    n = {}
    for cpu in range(12):
        for state in (0, 1):
            p = CPU / f"cpu{cpu}/cpuidle/state{state}"
            for field in ("time", "usage", "above"):
                n[cpu, state, field] = int((p / field).read_text())
    with open("/proc/interrupts") as stream:
        width = len(next(stream).split())
        for line in stream:
            fields = line.split()
            if len(fields) > width + 1:
                key = fields[0] + " " + " ".join(fields[width + 1:])
                n["irq", key] = sum(map(int, fields[1:width + 1]))
                if fields[-1] == "apss_cpucp_mbox":
                    n["mailbox_cpu0"] = int(fields[1])
    for line in Path("/proc/stat").read_text().splitlines():
        if line.startswith("cpu "):
            ticks = list(map(int, line.split()[1:9]))
            n["all"] = sum(ticks)
            n["busy"] = sum(ticks) - ticks[3] - ticks[4]
        elif line.startswith("ctxt "):
            n["ctxt"] = int(line.split()[1])
    for field in ("active", "suspended"):
        n[field] = int(Path(f"/sys/bus/platform/devices/3d00000.gpu/power/runtime_{field}_time").read_text())
    return n, read_domains() if domains else {}


def report(first, last, seconds, labels):
    a, d0 = first
    b, d1 = last
    delta = {k: b[k] - a[k] for k in a.keys() & b.keys()}
    if min(delta.values()) < 0 or delta["all"] == 0:
        raise ValueError("counter reset or no CPU ticks")
    print(f"CPU busy across 12 cores {100*delta['busy']/delta['all']:.2f}%, "
          f"context switches/s {delta['ctxt']/seconds:.0f}")
    print("Cores   WFI %   retention %   retention entries/s/core   mean µs   above %")
    for start in range(0, 12, 4):
        def total(state, field):
            return sum(delta[c, state, field] for c in range(start, start + 4))
        us, count, above = (total(1, k) for k in ("time", "usage", "above"))
        scale = 100 / (4 * seconds * 1e6)
        print(f"{start}-{start+3:<3} {total(0, 'time')*scale:7.1f} {us*scale:13.1f}"
              f" {count/(4*seconds):26.1f} {us/max(1,count):9.0f} {100*above/max(1,count):9.1f}")
    if "mailbox_cpu0" in delta:
        print(f"CPU0 mailbox IRQ/s {delta['mailbox_cpu0']/seconds:.1f}")
        for cpu in range(4):
            entries = delta[cpu, 1, "usage"]
            if entries:
                print(f"  CPU{cpu} retention mean {delta[cpu, 1, 'time']/entries:.0f} µs, "
                      f"above {100*delta[cpu, 1, 'above']/entries:.1f}%")
    if labels and (labels.keys() != d0.keys() or labels.keys() != d1.keys()):
        raise ValueError("genpd states do not match live DT")
    for key, name in labels.items():
        ms, count, above, slept = (y-x for x, y in zip(d0[key], d1[key]))
        if slept or min(ms, count, above) < 0:
            raise ValueError("suspend or domain counter reset")
        print(f"{key[0]} {name}: {ms/(10*seconds):.2f}% of interval, {count} entries, {above} above")
    if not labels:
        print("Cluster states unmeasured. Use --domains to read genpd counters.")
    gpu_time = delta["active"] + delta["suspended"]
    if gpu_time:
        print(f"GPU runtime-active {100*delta['active']/gpu_time:.1f}% (not utilization)")
    print("Interrupts/s (includes IPIs)")
    irqs = Counter({k[1]: v for k, v in delta.items() if k[0] == "irq"})
    for name, count in irqs.most_common(12):
        print(f"{count/seconds:8.1f}  {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=60)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--domains", action="store_true", help="use sudo only to read four genpd files")
    mode.add_argument("--probe-memlat", action="store_true",
                      help="instead of idle sampling, measure IRQs caused by devfreq reads")
    args = parser.parse_args()
    if not 5 <= args.seconds <= 300:
        parser.error("use 5–300 seconds")
    if b"samsung,galaxy-book4-edge-14" not in (DT / "compatible").read_bytes().split(b"\0"):
        parser.error("expected Book4 Edge 14")
    if args.probe_memlat:
        return probe_memlat()
    if args.domains:
        subprocess.run(["sudo", "-v"], check=True)
    labels = domain_labels() if args.domains else {}
    print("Keep the machine awake. Start", dt.datetime.now().isoformat(timespec="seconds"), flush=True)
    before = tasks()
    boot = time.clock_gettime(time.CLOCK_BOOTTIME)
    start = time.monotonic()
    first = snapshot(args.domains)
    time.sleep(args.seconds)
    last = snapshot(args.domains)
    elapsed = time.monotonic() - start
    if time.clock_gettime(time.CLOCK_BOOTTIME) - boot - elapsed > 0.1:
        parser.error("sleep occurred during sample, discard it")
    after = tasks()
    report(first, last, elapsed, labels)
    counts, ticks = Counter(), Counter()
    for k in before.keys() & after.keys():
        counts[k[0]] += max(0, after[k][0] - before[k][0])
        ticks[k[0]] += max(0, after[k][1] - before[k][1])
    print("Voluntary switches/s   CPU % of one core   Program (threads at both endpoints)")
    for name, count in counts.most_common(10):
        cpu = 100 * ticks[name] / os.sysconf("SC_CLK_TCK") / elapsed
        print(f"{count/elapsed:20.1f} {cpu:19.2f}   {name}")
    if not Path("/proc/1/comm").exists() or len(before) < 20:
        print("Limited process visibility. Run in a local terminal for desktop processes.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Sample unavailable: {error}") from None
