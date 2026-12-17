#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Trace EC transfers across one normal lid sleep. Never initiate suspend.
set -euo pipefail

die() { echo "$*" >&2; exit 1; }
(( EUID != 0 )) || die "Run as your user. Only the tracefs helper needs sudo."
[[ $# == 0 || ( $# == 1 && $1 == --check ) ]] || die "Usage: $0 [--check]"
grep -zFxq 'samsung,galaxy-book4-edge-14' /sys/firmware/devicetree/base/compatible ||
    die "Expected the Book4 Edge 14 device tree."
for path in b80000.i2c/i2c-4/4-0064 b94000.i2c/i2c-5/5-0062; do
    [[ $(readlink -e "/sys/bus/i2c/devices/${path##*/}") == */"$path" ]] ||
        die "Unexpected EC topology for $path"
done
irq=$(awk '$NF=="4-0064" && $(NF-1)=="Edge" && $(NF-2)==66 && $(NF-3)=="msmgpio" {
    sub(/:$/, "", $1); print $1
}' /proc/interrupts)
[[ $irq =~ ^[0-9]+$ ]] || die "Could not identify a unique EC interrupt."
[[ $(<"/sys/kernel/irq/$irq/wakeup") == disabled ]] || die "Unexpected EC wake policy."
[[ $(</sys/power/mem_sleep) == *'[s2idle]'* && $(</sys/power/pm_test) == *'[none]'* ]] ||
    die "Expected s2idle with pm_test disabled."
psu=/sys/class/power_supply/samsung-galaxybook
[[ $(<"$psu-ac/online") == 0 && $(<"$psu-battery/status") == Discharging ]] ||
    die "Unplug while awake and wait for Discharging. On AC, lid close only locks."
(( $(<"$psu-battery/capacity") > 10 )) || die "Recharge before testing."
echo "Book4 Edge 14, EC IRQ $irq, I2C 4-0064 and 5-0062, s2idle on battery."
[[ ${1:-} != --check ]] || exit 0

umask 077
dir=${BOOK4_POWER_OUT:-$HOME/src/book4-acpi}/linux-state
mkdir -p "$dir"
sudo -v
out=$(mktemp "$dir/ec-resume-$(date +%Y%m%d-%H%M%S)-XXXXXX.trace")
echo "Private trace file: $out"
# The caller owns the output file. The privileged helper uses fixed sysfs paths.
sudo /usr/bin/bash -s -- "$irq" >"$out" <<'ROOT'
set -euo pipefail
irq=$1
T=/sys/kernel/tracing/instances/book4-ec-$$
stats=/sys/power/suspend_stats
mkdir "$T"
cleanup() {
    trap '' INT TERM HUP
    echo 0 > "$T/tracing_on" || :
    echo 0 > "$T/events/enable" || :
    rmdir "$T" || { echo "Check leftover trace instance $T" >&2; exit 1; }
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP
echo 0 > "$T/tracing_on"
echo global > "$T/trace_clock"
echo 256 > "$T/buffer_size_kb"
event() {
    local path="$T/events/$1"
    if (( $# == 2 )); then echo "$2" > "$path/filter"; fi
    echo 1 > "$path/enable"
}
devices='device == "b80000.i2c" || device == "b94000.i2c" || device == "4-0064" || device == "5-0062"'
controllers='name == "b80000.i2c" || name == "b94000.i2c"'
event power/suspend_resume
event power/device_pm_callback_start "$devices"
event power/device_pm_callback_end "$devices"
event irq/irq_handler_entry "irq == $irq"
event rpm/rpm_resume "$controllers"
event rpm/rpm_return_int "$controllers"
# Read requests and transfer results only. Never record I2C payloads.
event i2c/i2c_read '(adapter_nr == 4 && addr == 100) || (adapter_nr == 5 && addr == 98)'
event i2c/i2c_result 'adapter_nr == 4 || adapter_nr == 5'
success=$(<"$stats/success")
fail=$(<"$stats/fail")
echo 1 > "$T/tracing_on"
echo "Close the lid now. Reopen after 3–5 min. Stay on battery." >&2
for ((i=0; i<120; i++)); do
    sleep 1
    if [[ $(<"$stats/fail") != "$fail" || $(<"$stats/success") != "$success" ]]; then
        sleep 1
        echo 0 > "$T/tracing_on"
        cat "$T/trace"
        if [[ $(<"$stats/fail") != "$fail" ]]; then
            echo "Suspend failed. Trace saved for diagnosis only." >&2
            exit 1
        fi
        exit 0
    fi
done
echo "No completed suspend in two awake minutes. Discard this attempt." >&2
exit 1
ROOT

grep -q 'suspend_resume: dpm_resume_noirq\[.*begin' "$out" &&
    grep -q 'suspend_resume: dpm_resume_early\[.*end' "$out" ||
    die "Incomplete resume trace. Discard this attempt."
echo "Resume through early PM and any EC IRQ transfers or access errors:"
awk '/suspend_resume: dpm_resume_noirq\[.*begin/ {show=1}
     show || /irq_handler_entry:|ret=-13/ || index($0, "irq/" irq "-") {print}
     /suspend_resume: dpm_resume_early\[.*end/ {show=0}' irq="$irq" "$out"
echo "Wait a minute on battery for the usual book4-sleep report."
