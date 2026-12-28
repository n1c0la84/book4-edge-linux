#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Zero-reboot s2idle audit: snapshot debugfs (regulators, clocks, GPIOs,
# TLMM pinconf, genpd, qcom_stats, wakeup sources) and trace suspend transitions
# (power/suspend_resume, regulator, clk, rpmh) across a single lid nap, then
# report everything still active at the exact moment s2idle is entered.
#
# Usage (run as your normal user, never sudo bash):
#   bash tools/power/s2idle-audit.sh            # live capture across 1 lid nap
#   bash tools/power/s2idle-audit.sh --check    # read-only preflight + self-test
#   bash tools/power/s2idle-audit.sh --parse DIR
set -euo pipefail

mode=live
parse_dir=""
case "${1:-}" in
  --check)
    mode=check
    ;;
  --parse)
    mode=parse
    parse_dir="${2:-}"
    [ -n "$parse_dir" ] && [ -d "$parse_dir" ] || {
      echo "usage: $0 --parse DIR" >&2
      exit 1
    }
    ;;
  "")
    ;;
  *)
    echo "usage: $0 [--check | --parse DIR]" >&2
    exit 1
    ;;
esac

TRACEFS=/sys/kernel/tracing
DEBUGFS=/sys/kernel/debug
EVENTS=(
  "power/suspend_resume"
  "regulator/regulator_enable_complete"
  "regulator/regulator_disable_complete"
  "clk/clk_enable_complete"
  "clk/clk_disable_complete"
  "rpmh/rpmh_send_msg"
)

read -r -d '' ANALYZER_PY <<'PY' || true
import os
import re
import sys
import tempfile

ICC_HOLD_UFS_CLKS = {
    "core_clk",
    "bus_aggr_clk",
    "iface_clk",
    "core_clk_unipro",
    "ref_clk",
    "gcc_ufs_phy_axi_clk",
    "gcc_aggre_ufs_phy_axi_clk",
    "gcc_ufs_phy_ahb_clk",
    "gcc_ufs_phy_unipro_core_clk",
    "clk8",
}

def read_text(path):
    try:
        with open(path, "r", errors="replace") as f:
            return f.read()
    except OSError:
        return ""

def parse_soc_sleep_stats(text):
    stats = {}
    cur = None
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        m = re.match(r"^(AOSD|CXSD|DDR|APSS|MPSS|ADSP|CDSP|SLPI|NPU|WPSS|SPSS|GPU|DISPLAY)$", s, re.I)
        if m:
            cur = m.group(1).upper()
            stats.setdefault(cur, {"count": 0, "duration": 0})
            continue
        if cur is None:
            m2 = re.match(r"^Stat Type\s*:\s*(\S+)", s, re.I)
            if m2:
                cur = m2.group(1).upper()
                stats.setdefault(cur, {"count": 0, "duration": 0})
            continue
        mc = re.match(r"^Count\s*:\s*(\d+)", s, re.I)
        if mc:
            stats[cur]["count"] = int(mc.group(1))
            continue
        md = re.match(r"^Accumulated Duration\s*:\s*(\d+)", s, re.I)
        if md:
            stats[cur]["duration"] = int(md.group(1))
            continue
    return stats

def parse_sleep_stats_kv(text):
    """Handle both block-style qcom_stats (soc_sleep_stats / subsystem_sleep_stats)."""
    stats = {}
    cur = None
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        # Block header without colon (e.g. 'aosd', 'cxsd', 'ddr', 'APSS', 'ADSP')
        if ":" not in s and re.match(r"^[A-Za-z0-9_-]+$", s):
            cur = s.lower()
            stats.setdefault(cur, {"count": 0, "duration": 0})
            continue
        if cur is None:
            continue
        m = re.match(r"^Count\s*[:=]\s*(\d+)", s, re.I)
        if m:
            stats[cur]["count"] = int(m.group(1))
            continue
        m = re.match(r"^Accumulated\s+Duration\s*[:=]\s*(\d+)", s, re.I)
        if m:
            stats[cur]["duration"] = int(m.group(1))
            continue
    return stats

def parse_regulator_summary(text):
    """
    Parse /sys/kernel/debug/regulator/regulator_summary.
    Distinguishes regulator rows (3 integer columns: use, open, bypass)
    from consumer rows (1 integer column: use, followed by mA/mV/mV).
    """
    regs = {}
    stack = []  # list of (indent, reg_name)
    for line in text.splitlines():
        if not line.strip():
            continue
        low = line.lower()
        if low.strip().startswith("regulator") and "use" in low and "open" in low:
            continue
        indent = len(line) - len(line.lstrip(" "))
        tokens = line.split()
        if len(tokens) < 2:
            continue
        name = tokens[0]
        # Regulator row: name, use, open, bypass, [opmode/state/voltage...]
        is_reg = (
            len(tokens) >= 4
            and tokens[1].isdigit()
            and tokens[2].isdigit()
            and tokens[3].isdigit()
        )
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if is_reg:
            use = int(tokens[1])
            opmode = ""
            mv = ""
            state = ""
            for t in tokens[4:]:
                if t.endswith("mV") and not mv:
                    mv = t
                elif t in ("unknown", "normal", "fast", "idle", "standby", "enabled", "disabled"):
                    if t in ("enabled", "disabled"):
                        state = t
                    elif not opmode:
                        opmode = t
            parent = stack[-1][1] if stack else ""
            regs[name] = {
                "name": name,
                "use": use,
                "open": int(tokens[2]),
                "bypass": int(tokens[3]),
                "opmode": opmode,
                "state": state,
                "mv": mv,
                "parent": parent,
                "consumers": [],
                "init_on": use > 0,
            }
            stack.append((indent, name))
        else:
            # Consumer row
            if stack:
                parent_name = stack[-1][1]
                c_use = tokens[1] if tokens[1].isdigit() else ""
                if c_use and int(c_use) > 0:
                    regs[parent_name]["consumers"].append(f"{name}(u={c_use})")
                else:
                    regs[parent_name]["consumers"].append(name)
    return regs

def parse_clk_summary(text):
    """
    Parse /sys/kernel/debug/clk/clk_summary.
    Format: name enable_cnt prepare_cnt protect_cnt rate ...
    """
    clks = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("enable") or s.startswith("clock") or s.startswith("---"):
            continue
        tokens = s.split()
        if len(tokens) < 4:
            continue
        name = tokens[0]
        if not (tokens[1].isdigit() and tokens[2].isdigit()):
            continue
        enable_cnt = int(tokens[1])
        prepare_cnt = int(tokens[2])
        rate = tokens[4] if len(tokens) > 4 else ""
        clks[name] = {
            "name": name,
            "enable_cnt": enable_cnt,
            "prepare_cnt": prepare_cnt,
            "rate": rate,
        }
    return clks

TRACE_RE = re.compile(
    r"^\s*\S+-\d+\s+\[\d+\]\s+\S+\s+(\d+\.\d+):\s+(\S+):\s+(.*)$"
)

def parse_trace(text):
    events = []
    for line in text.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        m = TRACE_RE.match(line)
        if not m:
            continue
        ts = float(m.group(1))
        ev = m.group(2)
        payload = m.group(3)
        events.append((ts, ev, payload))
    return events

def find_s2idle_boundary(events):
    """
    Find the suspend boundary timestamp (just as we enter s2idle).
    Prefer machine_suspend begin; fallback to dpm_suspend_noirq end.
    """
    machine_begins = []
    noirq_ends = []
    for idx, (ts, ev, payload) in enumerate(events):
        if ev == "suspend_resume":
            if "machine_suspend[" in payload and payload.endswith("begin"):
                machine_begins.append((idx, ts, payload))
            elif "dpm_suspend_noirq[" in payload and payload.endswith("end"):
                noirq_ends.append((idx, ts, payload))
    if machine_begins:
        return machine_begins[-1][0], machine_begins[-1][1], machine_begins[-1][2]
    if noirq_ends:
        return noirq_ends[-1][0], noirq_ends[-1][1], noirq_ends[-1][2]
    return len(events) - 1, (events[-1][0] if events else 0.0), "end-of-trace"

def parse_gpio_before(text):
    out_hi = []
    claimed_pins = set()
    cur_chip = ""
    for line in text.splitlines():
        mchip = re.match(r"^gpiochip\d+:\s*GPIOs\s+(\d+)-(\d+),\s*(.*):", line)
        if mchip:
            cur_chip = mchip.group(3)
            continue
        mg = re.match(r"^\s*gpio-(\d+)\s*\((.*?)\s*\)\s*(out|in)\s*(hi|lo)", line)
        if mg:
            num = int(mg.group(1))
            label = mg.group(2).strip()
            direction = mg.group(3)
            val = mg.group(4)
            if "tlmm" in cur_chip.lower() or "f100000" in cur_chip.lower():
                claimed_pins.add(num)
            if direction == "out" and val == "hi":
                out_hi.append((cur_chip, num, label, line.strip()))
    return out_hi, claimed_pins

def parse_tlmm_pinconf(text, claimed_pins):
    unclaimed_hi = []
    for line in text.splitlines():
        m = re.match(r"^pin\s+(\d+)\s*\(([^)]*)\):(.*)$", line.strip())
        if not m:
            continue
        num = int(m.group(1))
        name = m.group(2)
        rest = m.group(3)
        if "output high" in rest.lower() and num not in claimed_pins:
            unclaimed_hi.append((num, name, rest.strip()))
    return unclaimed_hi

def analyze(cap_dir):
    print(f"=== s2idle-audit report: {cap_dir} ===")

    # 1. Sleep stats delta
    soc_b = parse_sleep_stats_kv(read_text(os.path.join(cap_dir, "soc_sleep_stats.before")))
    soc_a = parse_sleep_stats_kv(read_text(os.path.join(cap_dir, "soc_sleep_stats.after")))
    sub_b = parse_sleep_stats_kv(read_text(os.path.join(cap_dir, "subsystem_sleep_stats.before")))
    sub_a = parse_sleep_stats_kv(read_text(os.path.join(cap_dir, "subsystem_sleep_stats.after")))

    print("\n[1] Sleep residency delta (19.2 MHz ticks)")
    if soc_a or sub_a:
        for label, b, a in [("soc", soc_b, soc_a), ("subsys", sub_b, sub_a)]:
            for k in sorted(a.keys()):
                dc = a[k]["count"] - b.get(k, {}).get("count", 0)
                dt = a[k]["duration"] - b.get(k, {}).get("duration", 0)
                secs = dt / 19_200_000.0
                if dc != 0 or dt != 0 or k in ("aosd", "cxsd", "ddr", "apss", "adsp", "cdsp"):
                    print(f"  {label:6s} {k:8s}: count_d={dc:+d}, duration_d={secs:.3f} s ({dt} ticks)")
    else:
        print("  (no qcom_stats snapshots found)")

    # 2. Parse trace & boundary
    trace_text = read_text(os.path.join(cap_dir, "trace.txt"))
    events = parse_trace(trace_text)
    b_idx, b_ts, b_label = find_s2idle_boundary(events)
    print(f"\n[2] Trace boundary: {len(events)} total events; s2idle entry at idx={b_idx} t={b_ts:.6f} ({b_label})")

    # 3. Regulators
    regs = parse_regulator_summary(read_text(os.path.join(cap_dir, "regulator_summary.before")))
    reg_state = {k: bool(v["init_on"]) for k, v in regs.items()}
    reg_touched = set()
    reg_turned_off = []
    for ts, ev, payload in events[: b_idx + 1]:
        if ev in ("regulator_enable_complete", "regulator_disable_complete"):
            m = re.search(r"name=(\S+)", payload)
            if not m:
                continue
            rname = m.group(1)
            reg_touched.add(rname)
            if ev == "regulator_enable_complete":
                reg_state[rname] = True
            else:
                if reg_state.get(rname, True):
                    reg_turned_off.append((ts, rname))
                reg_state[rname] = False

    print("\n[3] Regulators turned OFF before s2idle entry")
    if reg_turned_off:
        seen = set()
        for ts, rn in reg_turned_off:
            if rn not in seen:
                seen.add(rn)
                meta = regs.get(rn, {})
                print(f"  OFF  {rn:24s} ({meta.get('mv',''):>7s} {meta.get('opmode',''):>7s}) at t={ts:.6f}")
    else:
        print("  (none traced)")

    print("\n[4] Regulators STILL HARDWARE-ENABLED inside s2idle")
    still_on = sorted(k for k, on in reg_state.items() if on and k != "regulator-dummy")
    if still_on:
        for rn in still_on:
            meta = regs.get(rn, {})
            cons = ", ".join(meta.get("consumers", [])) or "(no active consumer)"
            src = "traced" if rn in reg_touched else "initial"
            print(f"  ON   {rn:24s} {meta.get('mv',''):>7s} {meta.get('opmode',''):>7s} [{src}]  <- {cons}")
    else:
        print("  (none)")

    unknown_regs = sorted(
        k for k, v in regs.items()
        if not v["init_on"] and v["opmode"] == "unknown" and k not in reg_touched
    )
    if unknown_regs:
        print(f"\n[4b] Unknown-state RPMh/fixed regulators (untouched by Linux; may keep UEFI vote): {len(unknown_regs)}")
        print("  " + ", ".join(unknown_regs))

    # 4. Clocks
    clks = parse_clk_summary(read_text(os.path.join(cap_dir, "clk_summary.before")))
    clk_on = {k: (v["enable_cnt"] > 0) for k, v in clks.items()}
    clk_events = 0
    for ts, ev, payload in events[: b_idx + 1]:
        if ev in ("clk_enable_complete", "clk_disable_complete"):
            clk_events += 1
            cname = payload.strip().split()[0]
            clk_on[cname] = (ev == "clk_enable_complete")

    remaining_clks = sorted(k for k, on in clk_on.items() if on)
    ufs_clks = [c for c in remaining_clks if c in ICC_HOLD_UFS_CLKS or "ufs" in c.lower()]
    other_clks = [c for c in remaining_clks if c not in ufs_clks]
    print(f"\n[5] Clocks STILL ENABLED inside s2idle ({len(remaining_clks)} total; {clk_events} clk events before boundary)")
    print(f"  UFS/icc_hold ({len(ufs_clks)}): {', '.join(ufs_clks) if ufs_clks else '(none)'}")
    print(f"  Other ({len(other_clks)}):")
    for c in other_clks:
        rate = clks.get(c, {}).get("rate", "")
        print(f"    {c:40s} rate={rate}")

    # 5. RPMh writes
    rpmh_last = {}
    rpmh_count = 0
    for ts, ev, payload in events[: b_idx + 1]:
        if ev != "rpmh_send_msg":
            continue
        rpmh_count += 1
        ma = re.search(r"addr\((0x[0-9a-fA-F]+)\)", payload)
        md = re.search(r"data\((0x[0-9a-fA-F]+)\)", payload)
        ms = re.search(r"state\(([^)]+)\)", payload)
        if not ma:
            ma = re.search(r"addr[=:]\s*(0x[0-9a-fA-F]+)", payload)
        if not md:
            md = re.search(r"data[=:]\s*(0x[0-9a-fA-F]+)", payload)
        if not ms:
            ms = re.search(r"(sleep|wake|active)", payload, re.I)
        if ma and md:
            addr = ma.group(1)
            data = md.group(1)
            st = ms.group(1) if ms else "?"
            rpmh_last[(addr, st)] = (ts, data)

    nonzero = sorted((addr, st, data, ts) for (addr, st), (ts, data) in rpmh_last.items() if int(data, 16) != 0)
    print(f"\n[6] RPMh writes before s2idle entry ({rpmh_count} msgs, {len(rpmh_last)} unique addr/state, {len(nonzero)} nonzero last-value)")
    for addr, st, data, ts in nonzero:
        print(f"  NONZERO addr={addr} state={st:6s} data={data} (t={ts:.6f})")

    # 6. GPIOs & TLMM
    out_hi, claimed_pins = parse_gpio_before(read_text(os.path.join(cap_dir, "gpio.before")))
    print(f"\n[7] GPIOs configured 'out hi' before suspend ({len(out_hi)})")
    for chip, num, label, _raw in out_hi:
        print(f"  out hi  [{chip}] gpio-{num:<4d} ({label})")

    unclaimed_hi = parse_tlmm_pinconf(read_text(os.path.join(cap_dir, "pinctrl_tlmm.before")), claimed_pins)
    print(f"\n[8] Unclaimed TLMM pins configured 'output high' ({len(unclaimed_hi)})")
    for num, name, rest in unclaimed_hi:
        print(f"  TLMM pin {num:<3d} ({name}): {rest}")

    # 7. Wakeup sources
    wake = [l.strip() for l in read_text(os.path.join(cap_dir, "wakeup_enabled.before")).splitlines() if l.strip()]
    print(f"\n[9] Wakeup-enabled devices ({len(wake)})")
    for w in wake:
        print(f"  {w}")

def selftest():
    with tempfile.TemporaryDirectory() as td:
        with open(os.path.join(td, "regulator_summary.before"), "w") as f:
            f.write(
                " regulator                      use open bypass  opmode voltage current     min     max\n"
                "---------------------------------------------------------------------------------------\n"
                " vreg_bob2                        1    2      0    fast  3000mV     0mA  3000mV  3000mV\n"
                "    vreg_l17b_2p5                 1    1      0  normal  2504mV     0mA  2504mV  2504mV\n"
                "       1d84000.ufshc-vcc          1                                 0mA     0mV     0mV\n"
                " VREG_MISC_3P3                    1    1      0 unknown  3300mV     0mA  3300mV  3300mV\n"
                "    0-005d-vdd                    1                                 0mA     0mV     0mV\n"
                " vreg_l12b_1p2                    0    0      0 unknown  1200mV     0mA  1200mV  1200mV\n"
            )
        with open(os.path.join(td, "clk_summary.before"), "w") as f:
            f.write(
                "                                 enable  prepare  protect                                duty  hardware\n"
                "   clock                          count    count    count        rate   accuracy phase  cycle    enable\n"
                "-------------------------------------------------------------------------------------------------------\n"
                " gcc_ufs_phy_axi_clk                  1        1        0   200000000          0     0  50000         Y\n"
                " gcc_disp_hf_axi_clk                  1        1        0   300000000          0     0  50000         Y\n"
            )
        with open(os.path.join(td, "trace.txt"), "w") as f:
            f.write(
                "# tracer: nop\n"
                " bash-1234 [000] .... 100.001: regulator_disable_complete: name=VREG_MISC_3P3\n"
                " bash-1234 [000] .... 100.002: clk_disable_complete: gcc_disp_hf_axi_clk\n"
                " bash-1234 [000] .... 100.003: rpmh_send_msg: apps_rsc: send-msg: tcs(0) cmd(0) state(sleep) addr(0x30000) data(0x0) wait(0) flags(0x0)\n"
                " bash-1234 [000] .... 100.004: rpmh_send_msg: apps_rsc: send-msg: tcs(0) cmd(1) state(sleep) addr(0x30004) data(0x4) wait(0) flags(0x0)\n"
                " bash-1234 [000] .... 100.010: suspend_resume: machine_suspend[4] begin\n"
                " bash-1234 [000] .... 110.000: regulator_enable_complete: name=VREG_MISC_3P3\n"
            )
        with open(os.path.join(td, "soc_sleep_stats.before"), "w") as f:
            f.write("cxsd\n  Count : 10\n  Accumulated Duration : 1000\n")
        with open(os.path.join(td, "soc_sleep_stats.after"), "w") as f:
            f.write("cxsd\n  Count : 11\n  Accumulated Duration : 192001000\n")
        with open(os.path.join(td, "gpio.before"), "w") as f:
            f.write(
                "gpiochip0: GPIOs 0-237, parent: platform/f100000.pinctrl, f100000.pinctrl:\n"
                " gpio-214 (                    |regulator-wcn-3p3   ) out hi\n"
            )
        with open(os.path.join(td, "pinctrl_tlmm.before"), "w") as f:
            f.write(
                "pin 214 (GPIO_214): output high, pull none\n"
                "pin 49 (GPIO_49): output high, pull none\n"
            )
        with open(os.path.join(td, "wakeup_enabled.before"), "w") as f:
            f.write("/sys/devices/platform/gpio-keys/power/wakeup\n")

        analyze(td)
        # Assertions for key parser invariants
        regs = parse_regulator_summary(read_text(os.path.join(td, "regulator_summary.before")))
        assert regs["vreg_bob2"]["init_on"] is True
        assert regs["vreg_l17b_2p5"]["init_on"] is True
        assert regs["vreg_l12b_1p2"]["init_on"] is False
        assert regs["VREG_MISC_3P3"]["consumers"] == ["0-005d-vdd(u=1)"]
        out_hi, claimed = parse_gpio_before(read_text(os.path.join(td, "gpio.before")))
        assert 214 in claimed and len(out_hi) == 1
        unclaimed = parse_tlmm_pinconf(read_text(os.path.join(td, "pinctrl_tlmm.before")), claimed)
        assert [x[0] for x in unclaimed] == [49]
        print("\n[PASS] self-test passed")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "analyze":
        analyze(sys.argv[2])
    else:
        raise SystemExit(f"unknown cmd: {cmd}")
PY

if [ "$mode" = check ]; then
  command -v python3 >/dev/null || { echo "error: python3 missing" >&2; exit 1; }
  echo "bash: OK"
  echo "python3: $(python3 --version)"
  if [ -d "$TRACEFS" ]; then
    echo "tracefs: $TRACEFS present"
  else
    echo "tracefs: $TRACEFS missing"
  fi
  python3 -c "$ANALYZER_PY" selftest
  exit 0
fi

if [ "$mode" = parse ]; then
  python3 -c "$ANALYZER_PY" analyze "$parse_dir"
  exit 0
fi

# Live capture
ts=$(date +%Y%m%d-%H%M%S)
outdir="$HOME/src/book4-acpi/linux-state/s2idle-audit-$ts"
mkdir -p "$outdir"

sudo -v

enabled_events=()
cleanup() {
  sudo sh -c "echo 0 > $TRACEFS/tracing_on" 2>/dev/null || true
  for ev in "${enabled_events[@]}"; do
    sudo sh -c "echo 0 > $TRACEFS/events/$ev/enable" 2>/dev/null || true
  done
}
trap cleanup EXIT INT TERM

echo "Saving before-suspend snapshots to $outdir ..."
sudo cat "$DEBUGFS/regulator/regulator_summary" > "$outdir/regulator_summary.before" 2>/dev/null || true
sudo cat "$DEBUGFS/clk/clk_summary" > "$outdir/clk_summary.before" 2>/dev/null || true
sudo cat "$DEBUGFS/gpio" > "$outdir/gpio.before" 2>/dev/null || true
if sudo test -r "$DEBUGFS/pinctrl/f100000.pinctrl/pinconf-pins"; then
  sudo cat "$DEBUGFS/pinctrl/f100000.pinctrl/pinconf-pins" > "$outdir/pinctrl_tlmm.before" 2>/dev/null || true
fi
sudo cat "$DEBUGFS/pm_genpd/pm_genpd_summary" > "$outdir/pm_genpd_summary.before" 2>/dev/null || true
sudo cat "$DEBUGFS/qcom_stats/soc_sleep_stats" > "$outdir/soc_sleep_stats.before" 2>/dev/null || true
sudo cat "$DEBUGFS/qcom_stats/subsystem_sleep_stats" > "$outdir/subsystem_sleep_stats.before" 2>/dev/null || true
find /sys/devices -name wakeup -exec grep -l '^enabled$' {} + 2>/dev/null | sort > "$outdir/wakeup_enabled.before" || true

# Arm ftrace
sudo sh -c "echo 0 > $TRACEFS/tracing_on"
sudo sh -c "echo nop > $TRACEFS/current_tracer"
sudo sh -c "echo 16384 > $TRACEFS/buffer_size_kb"
sudo sh -c ": > $TRACEFS/trace"
for ev in "${EVENTS[@]}"; do
  if sudo test -e "$TRACEFS/events/$ev/enable"; then
    sudo sh -c "echo 1 > $TRACEFS/events/$ev/enable"
    enabled_events+=("$ev")
  else
    echo "warn: trace event $ev not found, skipping" >&2
  fi
done

succ0=$(cat /sys/power/suspend_stats/success 2>/dev/null || echo 0)
fail0=$(cat /sys/power/suspend_stats/fail 2>/dev/null || echo 0)
sudo sh -c "echo 1 > $TRACEFS/tracing_on"

echo
echo "Tracing armed (suspend_stats success=$succ0 fail=$fail0)."
echo "Unplug if on AC, close the lid for ~10-15 seconds, then open the lid..."

elapsed=0
while [ "$elapsed" -lt 300 ]; do
  sleep 1
  elapsed=$((elapsed + 1))
  succ=$(cat /sys/power/suspend_stats/success 2>/dev/null || echo 0)
  fail=$(cat /sys/power/suspend_stats/fail 2>/dev/null || echo 0)
  if [ "$succ" -gt "$succ0" ] || [ "$fail" -gt "$fail0" ]; then
    echo "Detected suspend cycle (success $succ0->$succ, fail $fail0->$fail); waiting 2s for post-resume..."
    sleep 2
    break
  fi
done

if [ "$elapsed" -ge 300 ]; then
  echo "Timed out after 300s waiting for a suspend cycle." >&2
  exit 1
fi

sudo sh -c "echo 0 > $TRACEFS/tracing_on"
sudo cat "$TRACEFS/trace" > "$outdir/trace.txt"
sudo cat "$DEBUGFS/qcom_stats/soc_sleep_stats" > "$outdir/soc_sleep_stats.after" 2>/dev/null || true
sudo cat "$DEBUGFS/qcom_stats/subsystem_sleep_stats" > "$outdir/subsystem_sleep_stats.after" 2>/dev/null || true
sudo cat "$DEBUGFS/regulator/regulator_summary" > "$outdir/regulator_summary.after" 2>/dev/null || true
sudo cat "$DEBUGFS/clk/clk_summary" > "$outdir/clk_summary.after" 2>/dev/null || true

cleanup
trap - EXIT INT TERM

echo
python3 -c "$ANALYZER_PY" analyze "$outdir"
echo
echo "Saved raw capture in $outdir (re-run with: bash $0 --parse $outdir)"
