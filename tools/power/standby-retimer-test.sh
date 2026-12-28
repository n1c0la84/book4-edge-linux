#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Reversible Limine test UKI for USB-C/USB4 Parade PS8830 retimers on
# Book4 Edge 14" (omacom/omarchy-pkgs#2968 patch 2969; verified against
# Windows DSDT UCS0 and live s2idle-audit gpio.before showing all 8 enable
# and reset GPIOs stuck out high).
#
# ps883x immediately calls ps883x_reset() on probe (and on port detach),
# asserting reset and disabling all 6 VREG_RTMR* regulators when unplugged.
# Removes the unused /usb-1-ss0-sbu-mux and /usb-1-ss1-sbu-mux nodes and
# re-wires both S2MM006 connectors + QMP PHYs through the two retimers.
#
# Daily UKI stays untouched and remains the Limine default.
#
#   bash tools/power/standby-retimer-test.sh [setup|status|undo]
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
rel=$(uname -r)
daily=/boot/EFI/Linux/book4-$rel-el2.efi
base_dtb=/usr/lib/modules/$rel/dtb/qcom/x1e80100-samsung-galaxy-book4-edge-14.dtb
test_uki=/boot/EFI/Linux/test-standby-retimer-el2.efi
extra=/etc/book4/limine-extra.conf
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
el2_overlay=$repo/dts/src/x1-el2-book4.dtso
[ -e "$el2_overlay" ] || el2_overlay=/usr/share/book4/x1-el2-book4.dtso
retimer_overlay=$repo/dts/src/x1e80100-book4-edge-14-standby-retimer.dtso
begin='# >>> tools/power/standby-retimer-test.sh'
end='# <<< tools/power/standby-retimer-test.sh'

RTMR_REGS=(
    /regulator-rtmr0-1p15
    /regulator-rtmr0-1p8
    /regulator-rtmr0-3p3
    /regulator-rtmr1-1p15
    /regulator-rtmr1-1p8
    /regulator-rtmr1-3p3
)
SBU_MUXES=(/usb-1-ss0-sbu-mux /usb-1-ss1-sbu-mux)
I2C_NODES=(
    /soc@0/geniqup@bc0000/i2c@b8c000
    /soc@0/geniqup@bc0000/i2c@b9c000
)

drop_entry() {
    [ -e "$extra" ] || return 0
    sudo sed -i "\|^$begin|,\|^$end|d" "$extra"
}

case "${1:-setup}" in
status)
    sudo ls -la "$test_uki" 2>&1 | sed 's/^/  /' || true
    sudo grep -A5 -- "$begin" "$extra" 2>/dev/null | sed 's/^/  /' || echo "  no entry in $extra"
    echo "Live DT checks:"
    for node in "${SBU_MUXES[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${node}" ]; then
            echo "  [FAIL] $node PRESENT"
        else
            echo "  [PASS] $node ABSENT"
        fi
    done
    for node in "${RTMR_REGS[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${node}" ]; then
            echo "  [PASS] $node PRESENT"
        else
            echo "  [FAIL] $node MISSING"
        fi
    done
    for node in "${I2C_NODES[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${node}/typec-mux@8" ]; then
            echo "  [PASS] ${node}/typec-mux@8 PRESENT"
        else
            echo "  [FAIL] ${node}/typec-mux@8 MISSING"
        fi
    done
    echo "Loaded modules (ps883x / samsung_emuec / gpio_sbu_mux):"
    lsmod | grep -E '^(ps883x|samsung_emuec|gpio_sbu_mux)\b' | sed 's/^/  /' || echo "  (none)"
    echo "Live regulator_summary (target rails):"
    sudo grep -E 'VREG_RTMR|typec-mux|ps883|vreg_l15b|vreg_bob' \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /' || true
    echo "Type-C ports:"
    for p in /sys/class/typec/port*; do
        [ -d "$p" ] || continue
        echo "  $(basename "$p"): data=$(cat "$p/data_role" 2>/dev/null) power=$(cat "$p/power_role" 2>/dev/null) orient=$(cat "$p/orientation" 2>/dev/null)"
    done
    echo "Current-boot dmesg (ps883 / retimer / typec-mux / emuec / s2mm006 / VREG_RTMR / b8c000 / b9c000 / resume):"
    sudo dmesg -T | grep -E 'ps883|retimer|typec-mux|emuec|s2mm006|VREG_RTMR|b8c000|b9c000|PM: resume devices' | tail -n 60 | sed 's/^/  /' || true
    exit 0 ;;
undo)
    sudo -v
    sudo rm -f "$test_uki"
    drop_entry
    sudo book4-boot menu
    echo "Removed $test_uki and its Limine entry."
    exit 0 ;;
setup) ;;
*) sed -n '3,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 1 ;;
esac

for t in objcopy dtc fdtoverlay fdtget fdtput ukify python3; do
    command -v "$t" >/dev/null || { echo "error: $t missing" >&2; exit 1; }
done
sudo -v
sudo test -s "$daily" || { echo "error: no $daily (daily UKI of $rel); sudo book4-boot menu" >&2; exit 1; }
test -s "$base_dtb" || { echo "error: no $base_dtb" >&2; exit 1; }
test -s "$el2_overlay" || { echo "error: no $el2_overlay" >&2; exit 1; }
test -s "$retimer_overlay" || { echo "error: no $retimer_overlay" >&2; exit 1; }
fdtget -l "$base_dtb" / | grep -qx __symbols__ || { echo "error: $base_dtb has no __symbols__" >&2; exit 1; }

w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
sudo cat "$daily" > "$w/daily.efi"
for s in linux initrd cmdline; do
    objcopy -O binary --only-section=".$s" "$w/daily.efi" "$w/$s"
    [ -s "$w/$s" ] || { echo "error: no .$s section in $daily" >&2; exit 1; }
done

dtc -q -@ -I dts -O dtb -o "$w/el2.dtbo" "$el2_overlay"
dtc -q -@ -I dts -O dtb -o "$w/retimer.dtbo" "$retimer_overlay"
fdtoverlay -i "$base_dtb" -o "$w/merged.dtb" "$w/el2.dtbo" "$w/retimer.dtbo"

for node in "${SBU_MUXES[@]}"; do
    fdtput -r "$w/merged.dtb" "$node"
done
echo "DTB: removed ${SBU_MUXES[*]} and added 6 VREG_RTMR* + 2 PS8830 retimers"

dtc -q -I dtb -O dtb -p 8192 -o "$w/dtb" "$w/merged.dtb"

# Verify merged DTB invariants
[ "$(fdtget -ts "$w/dtb" /soc@0/gpu@3d00000/zap-shader status)" = disabled ] ||
    { echo "error: EL2 DTB check failed (zap shader not disabled)" >&2; exit 1; }
for node in "${SBU_MUXES[@]}"; do
    if fdtget -l "$w/dtb" "$node" >/dev/null 2>&1; then
        echo "error: $node still present" >&2
        exit 1
    fi
done
for node in "${RTMR_REGS[@]}"; do
    fdtget -l "$w/dtb" "$node" >/dev/null 2>&1 ||
        { echo "error: missing node $node" >&2; exit 1; }
done
for node in "${I2C_NODES[@]}"; do
    [ "$(fdtget -ts "$w/dtb" "$node" status)" = okay ] ||
        { echo "error: $node status is not okay" >&2; exit 1; }
    [ "$(fdtget -ts "$w/dtb" "${node}/typec-mux@8" compatible)" = "parade,ps8830" ] ||
        { echo "error: ${node}/typec-mux@8 compatible != parade,ps8830" >&2; exit 1; }
done

# Verify reciprocal remote-endpoint phandles
python3 - "$w/dtb" <<'PY'
import subprocess, sys

dtb = sys.argv[1]
def get_u32(path, prop):
    return int(subprocess.check_output(["fdtget", "-t", "u", dtb, path, prop], text=True).strip())

pairs = [
    ("/soc@0/geniqup@ac0000/i2c@a84000/pdic@33/connector/ports/port@1/endpoint",
     "/soc@0/geniqup@bc0000/i2c@b8c000/typec-mux@8/ports/port@0/endpoint"),
    ("/soc@0/geniqup@ac0000/i2c@a84000/pdic@33/connector/ports/port@2/endpoint",
     "/soc@0/geniqup@bc0000/i2c@b8c000/typec-mux@8/ports/port@2/endpoint"),
    ("/soc@0/phy@fd5000/ports/port@0/endpoint",
     "/soc@0/geniqup@bc0000/i2c@b8c000/typec-mux@8/ports/port@1/endpoint"),
    ("/soc@0/geniqup@ac0000/i2c@a9c000/pdic@33/connector/ports/port@1/endpoint",
     "/soc@0/geniqup@bc0000/i2c@b9c000/typec-mux@8/ports/port@0/endpoint"),
    ("/soc@0/geniqup@ac0000/i2c@a9c000/pdic@33/connector/ports/port@2/endpoint",
     "/soc@0/geniqup@bc0000/i2c@b9c000/typec-mux@8/ports/port@2/endpoint"),
    ("/soc@0/phy@fda000/ports/port@0/endpoint",
     "/soc@0/geniqup@bc0000/i2c@b9c000/typec-mux@8/ports/port@1/endpoint"),
]
for a, b in pairs:
    pa, ra = get_u32(a, "phandle"), get_u32(a, "remote-endpoint")
    pb, rb = get_u32(b, "phandle"), get_u32(b, "remote-endpoint")
    if ra != pb or rb != pa:
        raise SystemExit(f"endpoint mismatch: {a} (ph={pa}, rem={ra}) <-> {b} (ph={pb}, rem={rb})")
print(f"DTB: verified all {len(pairs)} reciprocal endpoint pairs")
PY

cmdline=$(tr -d '\0' < "$w/cmdline")
ukify build --linux "$w/linux" --initrd "$w/initrd" --devicetree "$w/dtb" --cmdline "$cmdline" \
    --stub "$stub" --uname "$rel" --output "$w/test.efi" >/dev/null
sudo install -m 644 "$w/test.efi" "$test_uki"
echo "UKI: $test_uki ($rel, daily command line)"

drop_entry
sudo tee -a "$extra" >/dev/null <<EOF
$begin (PS8830 USB-C/USB4 retimers; 'undo' removes this)
/Omarchy ($rel) - Standby PS8830 retimers test
    protocol: efi
    resolution: 1024x768
    path: boot():/EFI/Linux/test-standby-retimer-el2.efi
$end
EOF
sudo book4-boot menu

echo ""
echo "Done. Daily entry stays default."
echo "Next:"
echo "  1. Reboot and pick 'Standby PS8830 retimers test' in Limine."
echo "  2. Run: bash tools/power/standby-retimer-test.sh status"
echo "  3. Confirm both PS8830 probe, all 6 VREG_RTMR* are use=0 when unplugged, and USB-C charging/data work."
echo "  4. Check awake idle watts and run a short nap / overnight battery sleep."
