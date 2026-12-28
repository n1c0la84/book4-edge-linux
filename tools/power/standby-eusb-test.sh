#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Reversible Limine test UKI for USB-C eUSB2 repeaters (NXP PTN3222) on
# Book4 Edge 14" (matches x1p42100-samsung-galaxy-book4-edge-15.dts, Windows
# DSDT UCS0._CRS, PEP, and live s2idle-audit gpio.before showing gpio10 and
# gpio19 stuck out high).
#
# Wires eusb0_repeater (i2c2/0xb88000, 0x4f, tlmm 10) -> vreg_l2b_3p0 +
# vreg_l3d_1p8 and eusb1_repeater (i2c4/0xb90000, 0x4f, tlmm 19) ->
# vreg_l14b_3p0 + vreg_l3d_1p8 onto usb_1_ss0_hsphy / usb_1_ss1_hsphy so
# Linux manages both repeaters and powers them down cleanly in s2idle.
#
# Daily UKI stays untouched and remains the Limine default.
#
#   bash tools/power/standby-eusb-test.sh [setup|status|undo]
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
rel=$(uname -r)
daily=/boot/EFI/Linux/book4-$rel-el2.efi
base_dtb=/usr/lib/modules/$rel/dtb/qcom/x1e80100-samsung-galaxy-book4-edge-14.dtb
test_uki=/boot/EFI/Linux/test-standby-eusb-el2.efi
extra=/etc/book4/limine-extra.conf
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
el2_overlay=$repo/dts/src/x1-el2-book4.dtso
[ -e "$el2_overlay" ] || el2_overlay=/usr/share/book4/x1-el2-book4.dtso
eusb_overlay=$repo/dts/src/x1e80100-book4-edge-14-standby-eusb.dtso
begin='# >>> tools/power/standby-eusb-test.sh'
end='# <<< tools/power/standby-eusb-test.sh'

REDRIVER_NODES=(
    /soc@0/geniqup@bc0000/i2c@b88000/redriver@4f
    /soc@0/geniqup@bc0000/i2c@b90000/redriver@4f
)
I2C_NODES=(
    /soc@0/geniqup@bc0000/i2c@b88000
    /soc@0/geniqup@bc0000/i2c@b90000
)
PHY_NODES=(
    /soc@0/phy@fd3000
    /soc@0/phy@fd9000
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
    for node in "${REDRIVER_NODES[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${node}" ]; then
            echo "  [PASS] $node PRESENT"
        else
            echo "  [FAIL] $node MISSING"
        fi
    done
    for node in "${PHY_NODES[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${node}/phys" ]; then
            echo "  [PASS] ${node}/phys PRESENT"
        else
            echo "  [FAIL] ${node}/phys MISSING"
        fi
    done
    echo "Loaded module (phy_nxp_ptn3222):"
    if grep -q '^phy_nxp_ptn3222 ' /proc/modules; then
        grep '^phy_nxp_ptn3222 ' /proc/modules | sed 's/^/  [PASS] /'
    else
        echo "  [FAIL] phy_nxp_ptn3222 not loaded"
    fi
    echo "Live regulator_summary (target rails):"
    sudo grep -E 'vreg_l2b_3p0|vreg_l14b_3p0|vreg_l3d_1p8|vreg_l4b_1p8|vreg_l13b_3p0|redriver' \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /' || true
    echo "Fingerprint reader (1c7a:05a1):"
    fp_found=0
    for d in /sys/bus/usb/devices/*; do
        [ -e "$d/idVendor" ] || continue
        vid=$(cat "$d/idVendor" 2>/dev/null || true)
        pid=$(cat "$d/idProduct" 2>/dev/null || true)
        if [ "$vid:$pid" = "1c7a:05a1" ]; then
            echo "  [PASS] $(basename "$d"): $vid:$pid $(cat "$d/product" 2>/dev/null || true)"
            fp_found=1
        fi
    done
    [ "$fp_found" -eq 1 ] || echo "  [FAIL] 1c7a:05a1 not found"
    echo "Current-boot dmesg (ptn3222 / eusb / HS-PHY / b88000 / b90000 / resume):"
    sudo dmesg -T | grep -E 'ptn3222|eusb|HS-PHY|b88000|b90000|PM: resume devices' | tail -n 60 | sed 's/^/  /' || true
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

for t in objcopy dtc fdtoverlay fdtget ukify python3; do
    command -v "$t" >/dev/null || { echo "error: $t missing" >&2; exit 1; }
done
sudo -v
sudo test -s "$daily" || { echo "error: no $daily (daily UKI of $rel); sudo book4-boot menu" >&2; exit 1; }
test -s "$base_dtb" || { echo "error: no $base_dtb" >&2; exit 1; }
test -s "$el2_overlay" || { echo "error: no $el2_overlay" >&2; exit 1; }
test -s "$eusb_overlay" || { echo "error: no $eusb_overlay" >&2; exit 1; }
fdtget -l "$base_dtb" / | grep -qx __symbols__ || { echo "error: $base_dtb has no __symbols__" >&2; exit 1; }

w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
sudo cat "$daily" > "$w/daily.efi"
for s in linux initrd cmdline; do
    objcopy -O binary --only-section=".$s" "$w/daily.efi" "$w/$s"
    [ -s "$w/$s" ] || { echo "error: no .$s section in $daily" >&2; exit 1; }
done

dtc -q -@ -I dts -O dtb -o "$w/el2.dtbo" "$el2_overlay"
dtc -q -@ -I dts -O dtb -o "$w/eusb.dtbo" "$eusb_overlay"
fdtoverlay -i "$base_dtb" -o "$w/merged.dtb" "$w/el2.dtbo" "$w/eusb.dtbo"
dtc -q -I dtb -O dtb -p 8192 -o "$w/dtb" "$w/merged.dtb"

# Verify merged DTB invariants
[ "$(fdtget -ts "$w/dtb" /soc@0/gpu@3d00000/zap-shader status)" = disabled ] ||
    { echo "error: EL2 DTB check failed (zap shader not disabled)" >&2; exit 1; }
for node in "${I2C_NODES[@]}"; do
    [ "$(fdtget -ts "$w/dtb" "$node" status)" = okay ] ||
        { echo "error: $node status is not okay" >&2; exit 1; }
    [ "$(fdtget -ts "$w/dtb" "${node}/redriver@4f" compatible)" = "nxp,ptn3222" ] ||
        { echo "error: ${node}/redriver@4f compatible != nxp,ptn3222" >&2; exit 1; }
done

python3 - "$w/dtb" <<'PY'
import subprocess, sys

dtb = sys.argv[1]
def get_u32(path, prop):
    return int(subprocess.check_output(["fdtget", "-t", "u", dtb, path, prop], text=True).strip())

pairs = [
    ("/soc@0/phy@fd3000", "/soc@0/geniqup@bc0000/i2c@b88000/redriver@4f"),
    ("/soc@0/phy@fd9000", "/soc@0/geniqup@bc0000/i2c@b90000/redriver@4f"),
]
for phy_node, rep_node in pairs:
    phys_ref = get_u32(phy_node, "phys")
    rep_phandle = get_u32(rep_node, "phandle")
    if phys_ref != rep_phandle:
        raise SystemExit(f"error: {phy_node}/phys ({phys_ref}) != {rep_node}/phandle ({rep_phandle})")
    print(f"  phandle OK: {phy_node}/phys -> {rep_node} ({rep_phandle})")
PY

ukify build \
    --linux="$w/linux" \
    --initrd="$w/initrd" \
    --cmdline="$(tr -d '\0' < "$w/cmdline")" \
    --devicetree="$w/dtb" \
    --stub="$stub" \
    --output="$w/test.efi" >/dev/null
sudo install -m 700 "$w/test.efi" "$test_uki"

drop_entry
sudo tee -a "$extra" >/dev/null <<EOF
$begin (USB-C NXP PTN3222 eUSB2 repeaters; 'undo' removes this)
/Omarchy ($rel) - Standby USB-C eUSB2 repeaters test
    protocol: efi
    resolution: 1024x768
    path: boot():/EFI/Linux/test-standby-eusb-el2.efi
$end
EOF
sudo book4-boot menu

echo ""
echo "Built $test_uki and added Limine entry."
echo "Next:"
echo "  1. Reboot and pick: Omarchy ($rel) - Standby USB-C eUSB2 repeaters test"
echo "  2. Run: bash tools/power/standby-eusb-test.sh status"
echo "  3. Do a short battery lid nap, verify fingerprint, USB-C HS/SS data + charging, and HS-PHY not in L2."
echo "  4. Revert anytime with: bash tools/power/standby-eusb-test.sh undo"
