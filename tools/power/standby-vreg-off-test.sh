#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Zero-reboot helper using tools/power/vreg-off/vreg_off.ko to send explicit
# RPMh "off" votes for the 10 genuinely unused (u=0) UEFI-voted regulators on
# Book4 Edge 14", to measure whether any of them explain the remaining
# ~0.16-0.22 W standby gap after the PS8830 retimer fix (0.329 W / 19.6 mA).
#
# Reboot restores UEFI's original votes (vreg_off.ko leaves no persistent state).
#
# Excluded on purpose:
#   - vreg_l3c_0p8: broke fda000.phy resume on 19 Oct 2026
#   - vreg_l1c_1p2, vreg_l2c_0p8: camss CSIPHY supplies
#   - vreg_l1i_1p8, vreg_l3d_1p8, vreg_l8b_3p0: Windows PEP \_SB.USB4 rails
#     (a200000.usb / fingerprint 1c7a:05a1; turning them off caused the reader
#     to vanish on resume, 28 Dec 2026)
#   - vreg_l2b_3p0, vreg_l14b_3p0, vreg_l1d_0p8: Windows PEP USB-C port 0/1
#     rails (eusb0/eusb1 repeaters and USB-C/DP PHYs)
#
# Usage:
#   bash tools/power/standby-vreg-off-test.sh status
#   bash tools/power/standby-vreg-off-test.sh apply [comma-separated-names]
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
vreg_dir="$here/vreg-off"
ko="$vreg_dir/vreg_off.ko"
rel=$(uname -r)

DEFAULT_REGS="vreg_l6b_1p8,vreg_l9b_2p9,vreg_l12b_1p2,vreg_l5b_3p0,vreg_l16b_2p9,vreg_l1f_1p0,vreg_l2f_1p0,vreg_l3f_1p0,vreg_s1i_0p9,vreg_s2i_1p0"
EXCLUDED_REGS="vreg_l3c_0p8 vreg_l1c_1p2 vreg_l2c_0p8 vreg_l2b_3p0 vreg_l8b_3p0 vreg_l14b_3p0 vreg_l1d_0p8 vreg_l3d_1p8 vreg_l1i_1p8"

show_summary() {
    local csv=$1
    local pattern
    pattern=$(printf '%s' "$csv" | tr ',' '|')
    sudo grep -E "(^|[[:space:]])($pattern)([[:space:]]|$)" \
        /sys/kernel/debug/regulator/regulator_summary | sed 's/^/  /' || true
}

check_excluded() {
    local csv=$1
    local -a req=()
    IFS=, read -r -a req <<< "$csv"
    for name in "${req[@]}"; do
        for ex in $EXCLUDED_REGS; do
            if [ "$name" = "$ex" ]; then
                echo "error: refusing excluded regulator '$name' (vreg_l3c_0p8 breaks fda000.phy; l1c/l2c feed camss; l1i/l3d/l8b feed USB4/fingerprint; l2b/l14b/l1d feed USB-C)" >&2
                exit 1
            fi
        done
    done
}

ensure_ko() {
    local ko_rel=""
    if [ -e "$ko" ]; then
        ko_rel=$(modinfo -F vermagic "$ko" 2>/dev/null | cut -d' ' -f1 || true)
    fi
    if [ "$ko_rel" != "$rel" ]; then
        echo "Building vreg_off.ko for running kernel $rel (was: ${ko_rel:-missing})..."
        bash "$vreg_dir/build.sh"
    fi
}

cmd=${1:-status}
case "$cmd" in
status)
    echo "Kernel: $rel"
    if [ -e "$ko" ]; then
        ko_rel=$(modinfo -F vermagic "$ko" 2>/dev/null | cut -d' ' -f1 || echo unknown)
        echo "vreg_off.ko: $ko (vermagic=$ko_rel)"
    else
        echo "vreg_off.ko: missing (will build on 'apply')"
    fi
    if grep -q '^vreg_off ' /proc/modules; then
        echo "vreg_off loaded: YES"
    else
        echo "vreg_off loaded: no"
    fi
    echo "Default 10 safe targets:"
    echo "  $DEFAULT_REGS"
    echo "Excluded (never sent):"
    echo "  $EXCLUDED_REGS"
    echo ""
    echo "=== Live regulator_summary (default 10 targets) ==="
    sudo -v
    show_summary "$DEFAULT_REGS"
    ;;
apply)
    names=${2:-$DEFAULT_REGS}
    [ -n "$names" ] || { echo "error: empty regulator list" >&2; exit 1; }
    check_excluded "$names"
    ensure_ko
    sudo -v
    echo "=== Before ==="
    show_summary "$names"
    if grep -q '^vreg_off ' /proc/modules; then
        sudo rmmod vreg_off
    fi
    echo ""
    echo "=== Loading vreg_off.ko ==="
    sudo insmod "$ko" "names=$names"
    sudo dmesg | grep 'vreg_off:' | tail -n 40 | sed 's/^/  /' || true
    echo ""
    echo "=== After ==="
    show_summary "$names"
    echo ""
    echo "Done. Votes remain active until reboot (which restores UEFI votes)."
    echo "Next: test a short battery lid nap, verify USB-C/Wi-Fi/audio/resume, then sleep overnight."
    ;;
*)
    sed -n '3,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'
    exit 1
    ;;
esac
