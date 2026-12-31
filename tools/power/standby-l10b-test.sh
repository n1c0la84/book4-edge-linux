#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Reversible Limine test UKI for 4C standby DT rail isolation on Book4 Edge 14":
# drops `regulator-always-on` from /soc@0/rsc@17500000/regulators-0/ldo10
# (vreg_l10b_1p8), the last idle always-on rail on the 14" board.
#
# In the compiled 14" DTB, vreg_l10b_1p8 (phandle 0x125) has exactly one
# consumer: camera@36 (ov02c10) dovdd-supply.
#
# Daily UKI stays untouched and remains the Limine default.
# After booting "Standby vreg_l10b_1p8 test (4C)", check camera (`cam -c1 -C3`),
# lid wake, and a 2-minute battery nap (plus `status`) before an overnight sleep.
#
#   bash tools/power/standby-l10b-test.sh [setup|status|undo]
set -euo pipefail

rel=$(uname -r)
daily=/boot/EFI/Linux/book4-$rel-el2.efi
test_uki=/boot/EFI/Linux/test-standby-l10b-el2.efi
extra=/etc/book4/limine-extra.conf
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
begin='# >>> tools/power/standby-l10b-test.sh'
end='# <<< tools/power/standby-l10b-test.sh'
NODE='/soc@0/rsc@17500000/regulators-0/ldo10'
EXPECTED='vreg_l10b_1p8'

drop_entry() {
    [ -e "$extra" ] || return 0
    sudo sed -i "\|^$begin|,\|^$end|d" "$extra"
}

case "${1:-setup}" in
status)
    sudo ls -la "$test_uki" 2>&1 | sed 's/^/  /' || true
    sudo grep -A5 -- "$begin" "$extra" 2>/dev/null | sed 's/^/  /' || echo "  no entry in $extra"
    echo "Live DT regulator-always-on:"
    if [ -e "/sys/firmware/devicetree/base${NODE}/regulator-always-on" ]; then
        echo "  [FAIL] $EXPECTED ($NODE): always-on PRESENT"
    else
        echo "  [PASS] $EXPECTED ($NODE): always-on ABSENT"
    fi
    echo "Live regulator_summary (target rails):"
    sudo grep -E 'vreg_l10b_1p8|6-0036|vreg_l7b_2p8|VREG_CAM' \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /' || true
    echo "Camera runtime PM:"
    cam_pm=$(ls /sys/bus/i2c/devices/6-0036/power/runtime_status 2>/dev/null || true)
    if [ -n "$cam_pm" ]; then
        echo "  6-0036 runtime_status: $(cat "$cam_pm")"
    else
        echo "  6-0036 runtime_status: unavailable"
    fi
    if command -v cam >/dev/null; then
        echo "cam -l:"
        cam -l 2>&1 | sed 's/^/  /' || true
    fi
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

for t in objcopy fdtget fdtput ukify; do
    command -v "$t" >/dev/null || { echo "error: $t missing" >&2; exit 1; }
done
sudo -v
sudo test -s "$daily" || { echo "error: no $daily (daily UKI of $rel); sudo book4-boot menu" >&2; exit 1; }

w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
sudo cat "$daily" > "$w/daily.efi"
for s in linux initrd dtb cmdline; do
    objcopy -O binary --only-section=".$s" "$w/daily.efi" "$w/$s"
    [ -s "$w/$s" ] || { echo "error: no .$s section in $daily" >&2; exit 1; }
done
[ "$(fdtget -ts "$w/dtb" /soc@0/gpu@3d00000/zap-shader status)" = disabled ] ||
    { echo "error: daily DTB is not the EL2 one (zap shader enabled)" >&2; exit 1; }

actual=$(fdtget -ts "$w/dtb" "$NODE" regulator-name)
[ "$actual" = "$EXPECTED" ] || { echo "error: $NODE regulator-name is '$actual', expected '$EXPECTED'" >&2; exit 1; }
fdtget "$w/dtb" "$NODE" regulator-always-on >/dev/null 2>&1 ||
    { echo "error: $NODE ($EXPECTED) does not have regulator-always-on" >&2; exit 1; }
fdtput -d "$w/dtb" "$NODE" regulator-always-on
if fdtget "$w/dtb" "$NODE" regulator-always-on >/dev/null 2>&1; then
    echo "error: failed to remove regulator-always-on from $NODE ($EXPECTED)" >&2
    exit 1
fi
echo "DTB: removed regulator-always-on from $EXPECTED ($NODE)"

cmdline=$(tr -d '\0' < "$w/cmdline")
ukify build --linux "$w/linux" --initrd "$w/initrd" --devicetree "$w/dtb" --cmdline "$cmdline" \
    --stub "$stub" --uname "$rel" --output "$w/test.efi" >/dev/null
sudo install -m 644 "$w/test.efi" "$test_uki"
echo "UKI: $test_uki ($rel, daily command line)"

drop_entry
sudo tee -a "$extra" >/dev/null <<EOF
$begin (drop always-on on vreg_l10b_1p8; 'undo' removes this)
/Omarchy ($rel) - Standby vreg_l10b_1p8 test (4C)
    protocol: efi
    resolution: 1024x768
    path: boot():/EFI/Linux/test-standby-l10b-el2.efi
$end
EOF
sudo book4-boot menu

echo ""
echo "Done. Daily entry stays default."
echo "Next:"
echo "  1. Reboot and pick 'Omarchy ($rel) - Standby vreg_l10b_1p8 test (4C)' in Limine."
echo "  2. Run: bash tools/power/standby-l10b-test.sh status"
echo "  3. Test camera (cam -c1 -C3), lid wake, and a 2-minute battery nap before an overnight sleep."
echo "  4. Revert anytime with: bash tools/power/standby-l10b-test.sh undo"
