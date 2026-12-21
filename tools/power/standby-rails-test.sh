#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Reversible Limine test UKI for standby DT rail isolation on Book4 Edge 14":
# drops `regulator-always-on` from three safe, non-shared rails:
#   - /regulator-misc-3p3 (VREG_MISC_3P3): Goodix touchscreen 0-005d drops
#     its vote in i2c_hid_core_suspend().
#   - /soc@0/rsc@17500000/regulators-0/ldo7 (vreg_l7b_2p8): only consumer is
#     runtime-suspended ov02c10; always-on pins parent vreg_bob2 in fast mode.
#   - /soc@0/rsc@17500000/regulators-0/ldo12 (vreg_l12b_1p2): Windows PEP lists
#     SDC2 (OFF in D3); no SD slot and 0 DT consumers on the 14".
#
# Daily UKI stays untouched and remains the Limine default.
# After booting "Standby rails test", check touchscreen, camera, lid wake,
# and a 2-minute battery nap (plus `status`) before an overnight sleep.
#
#   bash tools/power/standby-rails-test.sh [setup|status|undo]
set -euo pipefail

rel=$(uname -r)
daily=/boot/EFI/Linux/book4-$rel-el2.efi
test_uki=/boot/EFI/Linux/test-standby-rails-el2.efi
extra=/etc/book4/limine-extra.conf
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
begin='# >>> tools/power/standby-rails-test.sh'
end='# <<< tools/power/standby-rails-test.sh'
TARGETS=(
    '/regulator-misc-3p3:VREG_MISC_3P3'
    '/soc@0/rsc@17500000/regulators-0/ldo7:vreg_l7b_2p8'
    '/soc@0/rsc@17500000/regulators-0/ldo12:vreg_l12b_1p2'
)

drop_entry() {
    [ -e "$extra" ] || return 0
    sudo sed -i "\|^$begin|,\|^$end|d" "$extra"
}

case "${1:-setup}" in
status)
    sudo ls -la "$test_uki" 2>&1 | sed 's/^/  /' || true
    sudo grep -A5 -- "$begin" "$extra" 2>/dev/null | sed 's/^/  /' || echo "  no entry in $extra"
    echo "Live DT regulator-always-on:"
    for entry in "${TARGETS[@]}"; do
        path=${entry%%:*}
        name=${entry#*:}
        if [ -e "/sys/firmware/devicetree/base${path}/regulator-always-on" ]; then
            echo "  $name ($path): always-on PRESENT"
        else
            echo "  $name ($path): always-on ABSENT"
        fi
    done
    echo "Live regulator_summary (target rails):"
    sudo grep -E 'vreg_bob2|vreg_l7b_2p8|vreg_l12b_1p2|VREG_MISC_3P3|VREG_WCN_3P3|6-0036|0-005d' \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /'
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

for entry in "${TARGETS[@]}"; do
    path=${entry%%:*}
    expected=${entry#*:}
    actual=$(fdtget -ts "$w/dtb" "$path" regulator-name)
    [ "$actual" = "$expected" ] || { echo "error: $path regulator-name is '$actual', expected '$expected'" >&2; exit 1; }
    fdtget "$w/dtb" "$path" regulator-always-on >/dev/null 2>&1 ||
        { echo "error: $path ($expected) does not have regulator-always-on" >&2; exit 1; }
    fdtput -d "$w/dtb" "$path" regulator-always-on
    if fdtget "$w/dtb" "$path" regulator-always-on >/dev/null 2>&1; then
        echo "error: failed to remove regulator-always-on from $path ($expected)" >&2
        exit 1
    fi
    echo "DTB: removed regulator-always-on from $expected ($path)"
done

cmdline=$(tr -d '\0' < "$w/cmdline")
ukify build --linux "$w/linux" --initrd "$w/initrd" --devicetree "$w/dtb" --cmdline "$cmdline" \
    --stub "$stub" --uname "$rel" --output "$w/test.efi" >/dev/null
sudo install -m 644 "$w/test.efi" "$test_uki"
echo "UKI: $test_uki ($rel, daily command line)"

drop_entry
sudo tee -a "$extra" >/dev/null <<EOF
$begin (drop always-on on misc_3p3/l7b/l12b; 'undo' removes this)
/Omarchy ($rel) - Standby rails test (no always-on misc/l7b/l12b)
    protocol: efi
    resolution: 1024x768
    path: boot():/EFI/Linux/test-standby-rails-el2.efi
$end
EOF
sudo book4-boot menu

echo ""
echo "Done. Daily entry stays default."
echo "Next:"
echo "  1. Reboot and pick 'Standby rails test (no always-on misc/l7b/l12b)' in Limine."
echo "  2. Test touchscreen, camera, lid wake, and a 2-minute battery nap."
echo "  3. Run: bash tools/power/standby-rails-test.sh status"
echo "  4. If healthy, run tonight's overnight battery sleep."
