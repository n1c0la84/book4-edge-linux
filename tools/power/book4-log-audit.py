#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Aggregate Book4 live logs without printing network or device identifiers."""
import argparse
from collections import Counter
from pathlib import Path
import re

FAULT = re.compile(r"F_TRANSLATION client: 0004:01:00\.0 .*?iova: (0x[0-9a-fA-F]+)")
STAMP = re.compile(r"\[\s*([0-9.]+)\]")
REPORT = re.compile(r"slept (\d+) min.*cxsd ([0-9.]+)% ddr ([0-9.]+)%")
TRANSITIONS = {
    "new-auth": "for new auth to",
    "reason-7": "7=CLASS3_FRAME_FROM_NONASSOC_STA",
    "local": "deauthenticating from",
}


def audit(lines, counts, offsets, delays, sleep_boot=None):
    # Times in book4-live are monotonic within a boot. Never match across
    # suspend (the monotonic clock stops) or across separate boot files.
    transition = None
    cdsp_crashed = False
    sleep = None
    reader_bus_removed = None
    for line in lines:
        if "kernel:" not in line:
            if sleep is None or "book4-sleep[" not in line or "slept " not in line:
                continue
            match = REPORT.search(line)
            selected = sleep_boot is None or f"[{sleep_boot}] slept " in line
            if selected and sleep["exited"] and match and int(match[1]) >= 3:
                cx, ddr = float(match[2]), float(match[3])
                group = "zero" if cx == ddr == 0 else "high" if min(cx, ddr) >= 90 else "partial"
                counts[group] += 1
                for flag in ("cdsp", "ec", "usb0", "usb1", "pcie", "wifi_restart", "reader_cycle"):
                    counts[group, flag] += sleep.get(flag, False)
            sleep = None
            continue

        msg = line.split("kernel:", 1)[1]
        # The installed fingerprint workaround runs *outside* kernel suspend.
        # Match only this board's controller and never reuse an old removal.
        if "xhci-hcd.1.auto: USB bus 1 deregistered" in msg:
            stamp = STAMP.match(line)
            reader_bus_removed = float(stamp[1]) if stamp else None
        elif "usb 1-1: New USB device found, idVendor=1c7a, idProduct=05a1" in msg:
            reader_bus_removed = None
            if sleep and sleep["exited"] and sleep["reader_removed"]:
                sleep["reader_cycle"] = True
        if "crash detected in cdsp" in msg:
            cdsp_crashed = True
            if sleep and not sleep["exited"]:
                sleep["cdsp"] = True
        if "PM: suspend entry" in msg:
            transition = None
            counts["entries"] += 1
            stamp = STAMP.match(line)
            removed = (reader_bus_removed is not None and stamp is not None
                       and 0 <= float(stamp[1]) - reader_bus_removed <= 2)
            sleep = dict(exited=False, cdsp=cdsp_crashed, reader_removed=removed)
            reader_bus_removed = None
        if sleep and not sleep["exited"]:
            if "PM: suspend exit" in msg:
                sleep["exited"] = True
                transition = None
            elif "EC event read failed: -13" in msg:
                sleep["ec"] = True
            elif "a600000.usb: port-1 HS-PHY not in L2" in msg:
                sleep["usb0"] = True
            elif "a800000.usb: port-1 HS-PHY not in L2" in msg:
                sleep["usb1"] = True
            elif "1c08000.pcie: Timeout waiting for L2 entry" in msg:
                sleep["pcie"] = True
            elif "1c08000.pcie: PCIe Gen." in msg and "link up" in msg:
                sleep["link_up"] = True
            elif "ath12k_wifi7_pci 0004:01:00.0: fw_version " in msg and sleep.get("link_up"):
                sleep["wifi_restart"] = True

        if "F_TRANSLATION" in msg:
            fault = FAULT.search(msg)
            stamp = STAMP.match(line)
            if not fault or not stamp:
                continue
            counts["faults"] += 1
            offsets[int(fault[1], 16) % 2048] += 1
            if transition is not None and 0 <= (delta := float(stamp[1]) - when) <= 1:
                counts[transition, "faults"] += 1
                delays.append(delta * 1000)
                if not seen:
                    counts[transition, "affected"] += 1
                    seen = True
            else:
                counts["unmatched"] += 1
        elif "wlP4p1s0:" in msg:
            for label, marker in TRANSITIONS.items():
                if marker in msg and (stamp := STAMP.match(line)):
                    transition, when, seen = label, float(stamp[1]), False
                    counts[label] += 1
                    break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sleep-boot", metavar="TAG",
                        help="limit sleep reports to an exact boot tag, e.g. el2-sleep")
    parser.add_argument("logs", nargs="*", type=Path, help="one book4-live log per boot (default: all)")
    args = parser.parse_args()
    paths = args.logs or sorted(Path("/var/log/book4-live").glob("*.log"))
    if not paths:
        parser.error("no book4-live logs found")
    counts, offsets, delays = Counter(), Counter(), []
    for path in paths:
        with path.open(errors="replace") as stream:
            audit(stream, counts, offsets, delays, args.sleep_boot)

    print(f"{len(paths)} logs, {counts['entries']} suspend entries")
    print("Wi-Fi transitions   total  with faults  faults within 1 s")
    for label in TRANSITIONS:
        print(f"{label:18} {counts[label]:6} {counts[label, 'affected']:12} {counts[label, 'faults']:18}")
    print(f"Wi-Fi translation faults: {counts['faults']}, unmatched: {counts['unmatched']}")
    if delays:
        print(f"Matched delay: {min(delays):.1f}–{max(delays):.1f} ms")
    print("IOVA modulo 2048:", " ".join(f"{n:#x}={v}" for n, v in sorted(offsets.items())))
    if args.sleep_boot:
        print(f"Sleep report filter: [{args.sleep_boot}] (Wi-Fi and entry totals cover all boots)")
    print("Sleep reports >=3 logged min; high = both CX and DDR >=90%")
    print("Residency    total  CDSP crash earlier in boot  EC -13  USB0 L2  USB1 L2  PCIe L2")
    for group in ("zero", "partial", "high"):
        print(f"{group:10} {counts[group]:6} {counts[group, 'cdsp']:27} {counts[group, 'ec']:7}"
              f" {counts[group, 'usb0']:8} {counts[group, 'usb1']:8} {counts[group, 'pcie']:8}")
    print("Residency    total  PCIe link then ath12k FW log  Fingerprint bus removed + reader back")
    for group in ("zero", "partial", "high"):
        print(f"{group:10} {counts[group]:6} {counts[group, 'wifi_restart']:29}"
              f" {counts[group, 'reader_cycle']:38}")


if __name__ == "__main__":
    main()
