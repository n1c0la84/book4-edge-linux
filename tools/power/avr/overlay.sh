#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Run in the private UKI build directory. Produce an extra initramfs archive.
# The Book4 mkinitcpio hooks deliberately defer msm until after switch-root.
set -euo pipefail
module=${1:?installed module path relative to /}
ko=${2:?test module}
[[ $module == "usr/lib/modules/$(uname -r)/kernel/drivers/gpu/drm/msm/msm.ko" ]] || exit 1
[[ $(readlink -f "$(modinfo -n msm)") == "/$module" ]] ||
    { echo "error: another msm override is active" >&2; exit 1; }
lsinitcpio --cpio -l initrd > listing
sed -i 's|^\./||' listing
if grep -Eq '(^|/)msm\.ko(\..*)?$' listing; then
    echo "error: unexpected early msm module in Book4 initramfs:" >&2
    grep -E '(^|/)msm\.ko(\..*)?$' listing >&2
    exit 1
fi
for required in usr/bin/busybox usr/bin/mount usr/lib/systemd/system/initrd-switch-root.service; do
    grep -Fxq "$required" listing ||
        { echo "error: missing $required in daily initramfs" >&2; exit 1; }
done

# Use systemd's last step before switch-root. A file bind mount below
# /sysroot follows the real root into the new namespace. The normal kmod
# lookup and dependency graph then work without loading msm early, editing
# the filesystem or changing any other boot entry.
dropin=usr/lib/systemd/system/initrd-switch-root.service.d
mkdir -p "overlay/$dropin" overlay/book4-avr
install -m644 "$ko" overlay/book4-avr/msm.ko
digest=$(sha256sum "/$module")
printf '%s  /sysroot/%s\n' "${digest%% *}" "$module" > overlay/book4-avr/stock.sha256
cat > overlay/book4-avr/bind.sh <<'EOF'
set -eu
if [ -d /sys/module/msm ] || ! /usr/bin/busybox sha256sum -c /book4-avr/stock.sha256; then
    echo "Book4 AVR: msm already loaded or stock module changed, skipping override" >&2
    exit 1
fi
/usr/bin/mount -n --bind /book4-avr/msm.ko "$1"
echo "Book4 AVR: test module mounted for this boot"
EOF
# A failed check or mount must never prevent switch-root.
cat > "overlay/$dropin/90-book4-avr.conf" <<EOF
[Service]
ExecStartPre=-/usr/bin/busybox sh /book4-avr/bind.sh /sysroot/$module
EOF
(
    cd overlay
    printf '%s\n' book4-avr book4-avr/{msm.ko,stock.sha256,bind.sh} \
        "$dropin" "$dropin/90-book4-avr.conf" | cpio --quiet -o -H newc -R 0:0
) > overlay.cpio
