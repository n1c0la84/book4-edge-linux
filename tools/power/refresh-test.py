#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Book4 SDC4189 fixed-rate A/B/A test. Run in the user's Hyprland session."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import runpy
import signal
from statistics import mean
import subprocess
import sys
import time
import tempfile

refresh = runpy.run_path(str(Path(__file__).resolve().parents[2] / "userspace/desktop/book4-refresh"))
BAT = Path("/sys/class/power_supply/samsung-galaxybook-battery")
AC = refresh["AC_ONLINE"]


@contextmanager
def paused(unit, allow=True):
    cmd = ["systemctl", "--user"]
    state = subprocess.run(cmd + ["is-active", unit], capture_output=True, text=True, timeout=5)
    active = state.stdout.strip() == "active"
    if not active and state.stdout.strip() != "inactive":
        raise RuntimeError(f"cannot determine {unit} state: {state.stderr.strip()}")
    if active and not allow:
        raise RuntimeError("pass --pause-autobrightness to hold the current brightness")
    try:
        if active:
            subprocess.run(cmd + ["stop", unit], check=True, timeout=15)
        yield
    finally:
        if active:
            subprocess.run(cmd + ["start", unit], check=True, timeout=15)


def monitor(env, hz=None):
    mon = refresh["find_edp_monitor"](env)
    if (not mon or mon["name"] != "eDP-1" or mon.get("disabled") or not mon.get("dpmsStatus")
            or (mon["width"], mon["height"]) != (2880, 1800)):
        raise RuntimeError("need eDP-1 awake at 2880x1800")
    if hz is not None and abs(float(mon["refreshRate"]) - hz) > 0.25:
        raise RuntimeError(f"expected {hz} Hz, saw {mon['refreshRate']}")
    return mon


def switch(env, mon, mode, hz, vrr=None):
    result = refresh["switch_mode"](mon, mode, env, vrr)
    if result.returncode or result.stdout.strip() != "ok":
        raise RuntimeError(f"hyprctl failed: {result.stdout} {result.stderr}")
    time.sleep(1)
    monitor(env, hz)


def sample(panel, backlight, level):
    if (AC.read_text().strip() != "0" or (BAT / "status").read_text().strip() != "Discharging"
            or (panel / "dpms").read_text().strip() != "On"
            or int((backlight / "brightness").read_text()) != level):
        raise RuntimeError("power, DPMS or brightness changed, discard run")
    return abs(int((BAT / "current_now").read_text())) * int((BAT / "voltage_now").read_text()) / 1e12


def check_log(start):
    log = subprocess.check_output(["journalctl", "-k", "-b", "--since", f"@{start}", "-p", "warning",
                                   "--no-pager", "-q", "-o", "cat"], text=True, timeout=5)
    if any(tag in log.lower() for tag in ("drm", "dpu", "msm_dp", "edp", "vblank", "underflow")):
        raise RuntimeError("display warning in kernel journal, inspect journalctl -k -b")


def check_rate(tool, card, hz, adaptive):
    result = subprocess.check_output([tool, card], text=True, timeout=6)
    print(result.strip(), flush=True)
    if adaptive:
        if "vrr_capable=1 VRR_ENABLED=1" not in result:
            raise RuntimeError("KMS did not enable VRR")
    elif "VRR_ENABLED=1" in result:
        raise RuntimeError("expected fixed timing")
    rate = float(result.split("vblank=")[1].split()[0])
    if not (45 <= rate <= 125 if adaptive else abs(rate - hz) < 3):
        raise RuntimeError("unexpected vblank cadence")


def test(args, modes, tmp):
    adaptive = args.target == "avr"
    if adaptive and Path("/sys/module/msm/parameters/book4_avr").read_text().strip() != "Y":
        raise RuntimeError("boot the Book4 AVR test UKI first")
    tool = Path(tmp) / "rate"
    source = Path(__file__).with_name("avr") / "rate.c"
    flags = subprocess.check_output(["pkg-config", "--cflags", "--libs", "libdrm"], text=True)
    subprocess.run(["cc", "-O2", source, "-o", tool, *flags.split()], check=True)
    env, _ = refresh["get_hypr_env"]()
    mon = monitor(env, 60)
    if refresh["OVERRIDE_FILE"].exists():
        raise RuntimeError("clear refresh override with book4-refresh auto first")
    panel = refresh["find_edid_path"]().parent
    card = Path("/dev/dri") / panel.name.split("-")[0]
    check_rate(tool, card, 60, False)
    backlight, = Path("/sys/class/backlight").glob("*")
    start = int(time.time())
    check_log(start)
    with paused("book4-autobrightness.service", args.pause_autobrightness), paused("book4-refresh.service"):
        level = int((backlight / "brightness").read_text())
        print(f"Brightness {level}/{int((backlight / 'max_brightness').read_text())}", flush=True)
        sample(panel, backlight, level)
        watts = []
        changed = False
        try:
            for i, hz in enumerate((60, 120 if adaptive else int(args.target), 60)):
                use_avr = adaptive and i == 1
                if i:
                    changed = True
                    switch(env, mon, modes[hz], hz, True if use_avr else (False if adaptive else None))
                    check_rate(tool, card, hz, use_avr)
                    changed = hz != 60
                    check_log(start)
                monitor(env, hz)
                if args.hold:
                    if use_avr:
                        input("AVR active. Test motion, AC and suspend. Enter restores 60 Hz. ")
                    continue
                values = []
                for second in range(10 + args.seconds):
                    time.sleep(1)
                    value = sample(panel, backlight, level)
                    if second >= 10:
                        values.append(value)
                    if second % 5 == 0:
                        monitor(env, hz)
                        check_log(start)
                monitor(env, hz)
                check_rate(tool, card, hz, use_avr)
                watts.append(mean(values))
                label = "AVR" if use_avr else f"{hz} Hz"
                print(f"{label}: {watts[-1]:.3f} W", flush=True)
        finally:
            if changed:
                switch(env, mon, modes[60], 60, False if adaptive else None)
        check_log(start)
    if args.hold:
        return
    print(f"{args.target} minus mean(60): {watts[1] - mean(watts[::2]):+.3f} W, "
          f"60 Hz drift: {watts[2] - watts[0]:+.3f} W")


def interrupted(*_):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=("48", "120", "avr"), default="48")
    parser.add_argument("--seconds", type=int, default=45, choices=range(5, 301), metavar="5..300")
    parser.add_argument("--pause-autobrightness", action="store_true")
    parser.add_argument("--run", action="store_true", help="switch modes and measure (default: EDID only)")
    parser.add_argument("--hold", action="store_true", help="keep AVR active until Enter, no power run")
    args = parser.parse_args()
    if args.hold and (not args.run or args.target != "avr"):
        parser.error("--hold needs --run --target avr")
    modes = {hz: refresh["build_ext_vblank_modeline"](hz) for hz in (60, 48)}
    modes[120] = "preferred"
    for hz, mode in modes.items():
        print(f"{hz}: {mode}", flush=True)
    if args.run:
        for sig in (signal.SIGHUP, signal.SIGTERM):
            signal.signal(sig, interrupted)
        with tempfile.TemporaryDirectory() as tmp:
            test(args, modes, tmp)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
