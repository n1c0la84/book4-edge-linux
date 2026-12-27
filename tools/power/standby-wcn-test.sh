#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Reversible Limine test UKI for Option B standby isolation on Book4 Edge 14":
# Wires VREG_WCN_3P3 (tlmm 214, regulator-always-on removed, regulator-boot-on
# kept) through vreg_wcn_0p95 and vreg_wcn_1p9 into wcn7850-pmu (matching
# Book4 Edge 15" and Dell XPS 13 9345).
#
# With BT ON, hci_qca keeps "bluetooth" active in s2idle so VREG_WCN_3P3 stays
# up. With BT blocked (rfkill block bluetooth/all), both bluetooth and wlan
# drop in s2idle and VREG_WCN_3P3 powers off, measuring the WCN7850 draw.
#
# Daily UKI stays untouched and remains the Limine default.
#
#   bash tools/power/standby-wcn-test.sh [setup|status|undo]
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
rel=$(uname -r)
daily=/boot/EFI/Linux/book4-$rel-el2.efi
base_dtb=/usr/lib/modules/$rel/dtb/qcom/x1e80100-samsung-galaxy-book4-edge-14.dtb
test_uki=/boot/EFI/Linux/test-standby-wcn-el2.efi
extra=/etc/book4/limine-extra.conf
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
el2_overlay=$repo/dts/src/x1-el2-book4.dtso
[ -e "$el2_overlay" ] || el2_overlay=/usr/share/book4/x1-el2-book4.dtso
wcn_overlay=$repo/dts/src/x1e80100-book4-edge-14-standby-wcn.dtso
begin='# >>> tools/power/standby-wcn-test.sh'
end='# <<< tools/power/standby-wcn-test.sh'

SUPPLIES=(vdd-supply vddio-supply vddaon-supply vdddig-supply vddrfa1p2-supply vddrfa1p8-supply)

drop_entry() {
    [ -e "$extra" ] || return 0
    sudo sed -i "\|^$begin|,\|^$end|d" "$extra"
}

case "${1:-setup}" in
status)
    sudo ls -la "$test_uki" 2>&1 | sed 's/^/  /' || true
    sudo grep -A5 -- "$begin" "$extra" 2>/dev/null | sed 's/^/  /' || echo "  no entry in $extra"
    echo "Live DT checks:"
    if [ -e /sys/firmware/devicetree/base/regulator-wcn-3p3/regulator-always-on ]; then
        echo "  [FAIL] /regulator-wcn-3p3/regulator-always-on PRESENT"
    else
        echo "  [PASS] /regulator-wcn-3p3/regulator-always-on ABSENT"
    fi
    if [ -e /sys/firmware/devicetree/base/regulator-wcn-3p3/regulator-boot-on ]; then
        echo "  [PASS] /regulator-wcn-3p3/regulator-boot-on PRESENT"
    else
        echo "  [FAIL] /regulator-wcn-3p3/regulator-boot-on MISSING"
    fi
    for node in /regulator-wcn-0p95 /regulator-wcn-1p9; do
        if [ -e "/sys/firmware/devicetree/base${node}" ]; then
            echo "  [PASS] $node PRESENT"
        else
            echo "  [FAIL] $node MISSING"
        fi
    done
    for prop in vdd-supply vddrfa1p8-supply; do
        if [ -e "/sys/firmware/devicetree/base/wcn7850-pmu/${prop}" ]; then
            echo "  [PASS] /wcn7850-pmu/${prop} PRESENT"
        else
            echo "  [FAIL] /wcn7850-pmu/${prop} MISSING"
        fi
    done
    echo "Live regulator_summary (target rails):"
    sudo grep -E 'VREG_WCN_|wcn7850|vreg_l15b_1p8' \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /' || true
    echo "rfkill & wlan0:"
    rfkill list 2>/dev/null | sed 's/^/  /' || true
    ip -br link show wlan0 2>&1 | sed 's/^/  /' || true
    echo "Current-boot dmesg (wcn7850 / pwrseq / ath12k / hci0 / BT / pcie / VREG_WCN / resume):"
    sudo dmesg -T | grep -E 'wcn7850|pwrseq|ath12k|hci0|Bluetooth|1c08000\.pcie|VREG_WCN|PM: resume devices' | tail -n 60 | sed 's/^/  /' || true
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
test -s "$wcn_overlay" || { echo "error: no $wcn_overlay" >&2; exit 1; }
fdtget -l "$base_dtb" / | grep -qx __symbols__ || { echo "error: $base_dtb has no __symbols__" >&2; exit 1; }

w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
sudo cat "$daily" > "$w/daily.efi"
for s in linux initrd cmdline; do
    objcopy -O binary --only-section=".$s" "$w/daily.efi" "$w/$s"
    [ -s "$w/$s" ] || { echo "error: no .$s section in $daily" >&2; exit 1; }
done

dtc -q -@ -I dts -O dtb -o "$w/el2.dtbo" "$el2_overlay"
dtc -q -@ -I dts -O dtb -o "$w/wcn.dtbo" "$wcn_overlay"
fdtoverlay -i "$base_dtb" -o "$w/merged.dtb" "$w/el2.dtbo" "$w/wcn.dtbo"

fdtput -d "$w/merged.dtb" /regulator-wcn-3p3 regulator-always-on
echo "DTB: removed regulator-always-on from /regulator-wcn-3p3 (kept regulator-boot-on)"

dtc -q -I dtb -O dtb -p 8192 -o "$w/dtb" "$w/merged.dtb"

[ "$(fdtget -ts "$w/dtb" /soc@0/gpu@3d00000/zap-shader status)" = disabled ] ||
    { echo "error: EL2 DTB check failed (zap shader not disabled)" >&2; exit 1; }
if fdtget "$w/dtb" /regulator-wcn-3p3 regulator-always-on >/dev/null 2>&1; then
    echo "error: /regulator-wcn-3p3 still has regulator-always-on" >&2
    exit 1
fi
fdtget "$w/dtb" /regulator-wcn-3p3 regulator-boot-on >/dev/null 2>&1 ||
    { echo "error: /regulator-wcn-3p3 lost regulator-boot-on" >&2; exit 1; }
for node in /regulator-wcn-0p95 /regulator-wcn-1p9; do
    fdtget -l "$w/dtb" "$node" >/dev/null 2>&1 ||
        { echo "error: missing node $node" >&2; exit 1; }
done
for prop in "${SUPPLIES[@]}"; do
    fdtget "$w/dtb" /wcn7850-pmu "$prop" >/dev/null 2>&1 ||
        { echo "error: /wcn7850-pmu missing $prop" >&2; exit 1; }
done

cmdline=$(tr -d '\0' < "$w/cmdline")
ukify build --linux "$w/linux" --initrd "$w/initrd" --devicetree "$w/dtb" --cmdline "$cmdline" \
    --stub "$stub" --uname "$rel" --output "$w/test.efi" >/dev/null
sudo install -m 644 "$w/test.efi" "$test_uki"
echo "UKI: $test_uki ($rel, daily command line)"

drop_entry
sudo tee -a "$extra" >/dev/null <<EOF
$begin (VREG_WCN_3P3 -> wcn7850-pmu; 'undo' removes this)
/Omarchy ($rel) - Standby WCN 3P3 test (Option B)
    protocol: efi
    resolution: 1024x768
    path: boot():/EFI/Linux/test-standby-wcn-el2.efi
$end
EOF
sudo book4-boot menu

echo ""
echo "Done. Daily entry stays default."
echo "Next:"
echo "  1. Reboot and pick 'Standby WCN 3P3 test (Option B)' in Limine."
echo "  2. Check Wi-Fi + BT awake and across a 2-min nap (radios ON)."
echo "  3. Test 'rfkill block bluetooth' + 2-min nap + 'rfkill unblock bluetooth' (confirm recovery)."
echo "  4. Run: bash tools/power/standby-wcn-test.sh status"
echo "  5. For tonight's WCN isolation sleep: rfkill block bluetooth (or rfkill block all) before closing the lid."
