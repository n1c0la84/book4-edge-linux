#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Run as the desktop user. Default "check" builds an isolated module and a
# throwaway UKI with a synthetic initramfs. Only setup/undo touch /boot.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
src=$HOME/src/linux-book4
rel=7.3.4-book4
daily=/boot/EFI/Linux/book4-$rel-el2.efi
test_uki=/boot/EFI/Linux/test-book4-avr-el2.efi
extra=/etc/book4/limine-extra.conf
begin='# >>> book4-avr-test'
end='# <<< book4-avr-test'
module=usr/lib/modules/$rel/kernel/drivers/gpu/drm/msm/msm.ko
stub=/usr/lib/systemd/boot/efi/linuxaa64.efi.stub
entry="    path: boot():${test_uki#/boot}"
action=${1:-check}
fail() { echo "error: $*" >&2; exit 1; }
# The general "menu" command can suppress Limine errors. Check the actual
# menu before recommending a reboot or removing a referenced test image.
refresh_menu() {
    local config
    sudo book4-boot limine
    config=$(sudo cat /boot/limine.conf)
    check_menu "$config"
}
check_menu() {
    local config=$1
    [[ -n $config ]] || fail "empty Limine configuration"
    if [[ $action == setup ]]; then
        grep -Fxq "$entry" <<< "$config" || fail "AVR entry missing, run undo before retrying"
        grep -Fxq 'default_entry: 1' <<< "$config" &&
            [[ $(awk '/^    path: / { print; exit }' <<< "$config") == "    path: boot():${daily#/boot}" ]] ||
            fail "unexpected Limine default, inspect /boot/limine.conf before rebooting"
    elif grep -Fq "${test_uki#/boot}" <<< "$config"; then
        fail "Limine still references the test UKI, leaving it in place"
    fi
}
[[ $EUID != 0 ]] || fail "run as yourself"
case "$action" in
    undo)
        sudo -v
        if sudo test -e "$extra" && sudo grep -Fxq "$begin" "$extra"; then
            sudo grep -Fxq "$end" "$extra" || fail "missing end marker in $extra"
            sudo sed -i "\|^$begin$|,\|^$end$|d" "$extra"
        fi
        refresh_menu
        sudo rm -f "$test_uki"
        exit ;;
    check|setup) ;;
    *) fail "usage: bash $0 [check|setup|undo]" ;;
esac
[[ $(uname -r) == "$rel" ]] || fail "requires $rel"
version=$(pacman -Q linux-book4 | cut -d' ' -f2)
case "$version" in
    7.3.4-16) base=57882c219c8b4819f59cb9ce9435979d7be105ce ;;
    7.3.4-17) base=47ffd94b086702230d859df11cfd9e195283a534 ;;
    *) fail "unsupported linux-book4 version $version" ;;
esac
[[ $(pacman -Q linux-book4-headers) == "linux-book4-headers $version" ]] || fail "header mismatch"
grep -Fq "$(uname -v)" "/usr/lib/modules/$rel/build/include/generated/utsversion.h" ||
    fail "boot the installed kernel first"
grep -zqx 'samsung,galaxy-book4-edge-14' /proc/device-tree/compatible || fail "wrong board"
python "$here/../refresh-test.py"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
git -C "$src" archive "$base" drivers/gpu/drm/msm drivers/gpu/drm/drm_crtc_internal.h | tar xf -
# Avoid accidentally applying to an enclosing checkout when TMPDIR is inside one.
git init -q
git apply --check "$here"/000*.patch
git apply "$here"/000*.patch
mkdir -p include/trace
# The trace headers include ../../drivers/gpu/drm/msm/... from include/trace.
make -s -j5 -C "/usr/lib/modules/$rel/build" M="$work/drivers/gpu/drm/msm" \
    KCFLAGS="-I$work/include/trace" modules
ko=drivers/gpu/drm/msm/msm.ko
[[ $(modinfo -F vermagic "$ko") == "$(modinfo -F vermagic "/$module")" ]] || fail "vermagic mismatch"
modinfo -F parm "$ko" | grep '^book4_avr:'
if [[ $action == setup ]]; then
    [[ $(cat /sys/module/module/parameters/sig_enforce) == N ]] || fail "unsigned modules disabled"
    sudo -v
    if sudo test -e "$test_uki" || sudo grep -Fqs "$begin" "$extra"; then
        fail "test already present, run undo first"
    fi
    sudo cat "$daily" > daily.efi
    for s in linux initrd dtb cmdline; do
        objcopy -O binary --only-section=".$s" daily.efi "$s"
        [[ -s $s ]] || fail "missing .$s"
    done
    cmp linux "/usr/lib/modules/$rel/vmlinuz" || fail "daily UKI kernel differs from installed kernel"
    [[ $(fdtget -ts dtb /soc@0/gpu@3d00000/zap-shader status) == disabled ]] || fail "not EL2"
    cmdline=$(tr -d '\0' <cmdline)
    [[ $cmdline != *msm.psr_enabled=* && $cmdline != *msm.book4_avr=* ]] || fail "conflicting parameters"
else
    cp "/usr/lib/modules/$rel/vmlinuz" linux
    cp "$src/arch/arm64/boot/dts/qcom/x1e80100-samsung-galaxy-book4-edge-14.dtb" dtb
    cmdline=fixture
    (cd / && printf '%s\n' "$module" | cpio -o --quiet -H newc) | zstd -q > initrd
fi

# Override just the module already in the initramfs. Linux unpacks concatenated
# archives in order. Never change modules.dep or any module on the rootfs.
lsinitcpio --cpio -l initrd > listing
sed -i 's|^\./||' listing
[[ $(grep -Fxc "$module" listing) == 1 && $(grep -Ec '/msm\.ko(\..*)?$' listing) == 1 ]] ||
    fail "expected exactly one uncompressed $module in initramfs"
install -Dm644 "$ko" "overlay/$module"
(cd overlay && printf '%s\n' "$module" | cpio --quiet -o -H newc -R 0:0) > overlay.cpio
truncate -s %4 initrd
offset=$(stat -c %s initrd)
cat overlay.cpio >> initrd
ukify build --linux linux --initrd initrd --devicetree dtb --cmdline "$cmdline msm.book4_avr=1 msm.psr_enabled=0" \
    --stub "$stub" --uname "$rel" --output test.efi >/dev/null
objcopy -O binary --only-section=.initrd test.efi verify
cmp initrd verify
tail -c "+$((offset + 1))" verify | bsdtar -xOf - "$module" | cmp "$ko" -
echo "Verified test UKI and embedded msm.ko"
if [[ $action == check ]]; then
    echo "Fixture only, nothing installed."
    exit 0
fi
sudo install -m644 test.efi "$test_uki"
sudo cmp test.efi "$test_uki"
sudo tee -a "$extra" >/dev/null <<EOF

$begin
/Omarchy ($rel) - Book4 AVR test
    protocol: efi
    resolution: 1024x768
$entry
$end
EOF
refresh_menu
echo "Select Book4 AVR test manually once. Daily remains the default."
