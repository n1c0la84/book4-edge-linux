#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Reversible Limine test UKI for Option A standby isolation on Book4 Edge 14":
#   1. Replaces the four permanently-high camera GPIO hogs (96, 99, 221, 225)
#      with chained regulator-fixed nodes under vreg_l7b_2p8 wired to camera@36
#      (ov02c10) so all four drop LOW when the camera is idle or in s2idle.
#   2. Declares vdd-supply (vreg_misc_3p3), vddl-supply (vreg_l15b_1p8) and
#      post-power-on-delay-ms = <150> on touchpad@40 (2-0040) to fix the -6
#      suspend / incomplete-report resume errors when VREG_MISC_3P3 powers off.
#
# Daily UKI stays untouched and remains the Limine default.
#
#   bash tools/power/standby-cam-test.sh [setup|status|undo]
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
rel=$(uname -r)
daily=/boot/EFI/Linux/book4-$rel-el2.efi
base_dtb=/usr/lib/modules/$rel/dtb/qcom/x1e80100-samsung-galaxy-book4-edge-14.dtb
test_uki=/boot/EFI/Linux/test-standby-cam-el2.efi
extra=/etc/book4/limine-extra.conf
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
el2_overlay=$repo/dts/src/x1-el2-book4.dtso
[ -e "$el2_overlay" ] || el2_overlay=/usr/share/book4/x1-el2-book4.dtso
cam_overlay=$repo/dts/src/x1e80100-book4-edge-14-standby-cam.dtso
begin='# >>> tools/power/standby-cam-test.sh'
end='# <<< tools/power/standby-cam-test.sh'

HOGS=(
    '/soc@0/pinctrl@f100000/cam-vdd-en-96-hog'
    '/soc@0/pinctrl@f100000/cam-vdd-en-99-hog'
    '/soc@0/pinctrl@f100000/cam-shutter-hog'
    '/soc@0/pinctrl@f100000/cam-enable-hog'
)
REGS=(
    '/regulator-cam-en-225'
    '/regulator-cam-shutter-221'
    '/regulator-cam-vdd-99'
    '/regulator-cam-vdd-96'
)
TP_NODE='/soc@0/geniqup@ac0000/i2c@a94000/touchpad@40'

drop_entry() {
    [ -e "$extra" ] || return 0
    sudo sed -i "\|^$begin|,\|^$end|d" "$extra"
}

case "${1:-setup}" in
status)
    sudo ls -la "$test_uki" 2>&1 | sed 's/^/  /' || true
    sudo grep -A5 -- "$begin" "$extra" 2>/dev/null | sed 's/^/  /' || echo "  no entry in $extra"
    echo "Live DT camera hogs (must be ABSENT):"
    for hog in "${HOGS[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${hog}" ]; then
            echo "  [FAIL] $hog: PRESENT"
        else
            echo "  [PASS] $hog: ABSENT"
        fi
    done
    echo "Live DT chained camera regulators (must be PRESENT):"
    for reg in "${REGS[@]}"; do
        if [ -e "/sys/firmware/devicetree/base${reg}" ]; then
            echo "  [PASS] $reg: PRESENT"
        else
            echo "  [FAIL] $reg: ABSENT"
        fi
    done
    echo "Live DT touchpad@40 supplies:"
    if [ -e "/sys/firmware/devicetree/base${TP_NODE}/vdd-supply" ]; then
        echo "  [PASS] touchpad@40 vdd-supply PRESENT"
    else
        echo "  [FAIL] touchpad@40 vdd-supply MISSING"
    fi
    delay_file="/sys/firmware/devicetree/base${TP_NODE}/post-power-on-delay-ms"
    if [ -e "$delay_file" ]; then
        delay_ms=$(od -An -t u4 --endian=big "$delay_file" | tr -d ' \n')
        if [ "$delay_ms" = "150" ]; then
            echo "  [PASS] touchpad@40 post-power-on-delay-ms = ${delay_ms} ms"
        else
            echo "  [FAIL] touchpad@40 post-power-on-delay-ms = ${delay_ms} ms (expected 150)"
        fi
    else
        echo "  [FAIL] touchpad@40 post-power-on-delay-ms MISSING"
    fi
    echo "Live regulator_summary (target rails):"
    sudo grep -E 'VREG_CAM_|vreg_l7b_2p8|vreg_bob2|VREG_MISC_3P3|2-0040|0-005d|6-0036' \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /' || true
    echo "Camera runtime PM:"
    if [ -r /sys/bus/i2c/devices/6-0036/power/runtime_status ]; then
        echo "  6-0036 runtime_status: $(cat /sys/bus/i2c/devices/6-0036/power/runtime_status)"
    else
        echo "  6-0036 runtime_status: unavailable"
    fi
    if command -v cam >/dev/null 2>&1; then
        echo "cam -l:"
        cam -l 2>&1 | sed 's/^/  /' || true
    fi
    echo "Current-boot dmesg (0-005d / 2-0040 / ov02c10 / regulator-cam / VREG_CAM / resume):"
    sudo dmesg -T | grep -E '0-005d|2-0040|ov02c10|regulator-cam|VREG_CAM|PM: resume devices' | tail -n 60 | sed 's/^/  /' || true
    echo "i2c_hid error check:"
    if sudo dmesg | grep -E 'i2c_hid.*(-6|incomplete report|failed to change power setting)'; then
        echo "  [FAIL] Found i2c_hid suspend/resume error(s) above"
    else
        echo "  [PASS] No i2c_hid -6 / incomplete report / failed to change power setting errors"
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

for t in objcopy dtc fdtoverlay fdtget fdtput ukify; do
    command -v "$t" >/dev/null || { echo "error: $t missing" >&2; exit 1; }
done
sudo -v
sudo test -s "$daily" || { echo "error: no $daily (daily UKI of $rel); sudo book4-boot menu" >&2; exit 1; }
test -s "$base_dtb" || { echo "error: no $base_dtb" >&2; exit 1; }
test -s "$el2_overlay" || { echo "error: no $el2_overlay" >&2; exit 1; }
test -s "$cam_overlay" || { echo "error: no $cam_overlay" >&2; exit 1; }
fdtget -l "$base_dtb" / | grep -qx __symbols__ || { echo "error: $base_dtb has no __symbols__" >&2; exit 1; }

w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
sudo cat "$daily" > "$w/daily.efi"
for s in linux initrd cmdline; do
    objcopy -O binary --only-section=".$s" "$w/daily.efi" "$w/$s"
    [ -s "$w/$s" ] || { echo "error: no .$s section in $daily" >&2; exit 1; }
done

dtc -q -@ -I dts -O dtb -o "$w/el2.dtbo" "$el2_overlay"
dtc -q -@ -I dts -O dtb -o "$w/cam.dtbo" "$cam_overlay"
fdtoverlay -i "$base_dtb" -o "$w/merged.dtb" "$w/el2.dtbo" "$w/cam.dtbo"

for hog in "${HOGS[@]}"; do
    fdtput -r "$w/merged.dtb" "$hog"
    echo "DTB: removed hog $hog"
done

dtc -q -I dtb -O dtb -p 8192 -o "$w/dtb" "$w/merged.dtb"

[ "$(fdtget -ts "$w/dtb" /soc@0/gpu@3d00000/zap-shader status)" = disabled ] ||
    { echo "error: EL2 DTB check failed (zap shader not disabled)" >&2; exit 1; }
for hog in "${HOGS[@]}"; do
    if fdtget -l "$w/dtb" "$hog" >/dev/null 2>&1; then
        echo "error: hog $hog still present after removal" >&2
        exit 1
    fi
done
for reg in "${REGS[@]}"; do
    fdtget -l "$w/dtb" "$reg" >/dev/null 2>&1 ||
        { echo "error: missing chained regulator node $reg" >&2; exit 1; }
done
fdtget "$w/dtb" "$TP_NODE" vdd-supply >/dev/null 2>&1 ||
    { echo "error: $TP_NODE missing vdd-supply" >&2; exit 1; }
fdtget "$w/dtb" "$TP_NODE" vddl-supply >/dev/null 2>&1 ||
    { echo "error: $TP_NODE missing vddl-supply" >&2; exit 1; }
[ "$(fdtget -tu "$w/dtb" "$TP_NODE" post-power-on-delay-ms)" = 150 ] ||
    { echo "error: $TP_NODE post-power-on-delay-ms is not 150" >&2; exit 1; }

cmdline=$(tr -d '\0' < "$w/cmdline")
ukify build --linux "$w/linux" --initrd "$w/initrd" --devicetree "$w/dtb" --cmdline "$cmdline" \
    --stub "$stub" --uname "$rel" --output "$w/test.efi" >/dev/null
sudo install -m 644 "$w/test.efi" "$test_uki"
echo "UKI: $test_uki ($rel, daily command line)"

drop_entry
sudo tee -a "$extra" >/dev/null <<EOF
$begin (cam hogs -> chained regulators + touchpad@40 supplies; 'undo' removes this)
/Omarchy ($rel) - Standby cam+touchpad test (Option A)
    protocol: efi
    resolution: 1024x768
    path: boot():/EFI/Linux/test-standby-cam-el2.efi
$end
EOF
sudo book4-boot menu

echo ""
echo "Done. Daily entry stays default."
echo "Next:"
echo "  1. Reboot and pick 'Standby cam+touchpad test (Option A)' in Limine."
echo "  2. Test camera (cam -c1 -C3), touchpad, touchscreen, and a 2-minute battery nap."
echo "  3. Run: bash tools/power/standby-cam-test.sh status"
echo "  4. If healthy, run tonight's overnight battery sleep."
