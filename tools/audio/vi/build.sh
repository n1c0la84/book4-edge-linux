#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Build the six experimental modules against the exact daily kernel ABI.
# No install, depmod or changes to the daily source or installed modules.
set -euo pipefail
src=${BOOK4_VI_TREE:-$HOME/src/linux-book4-spk}
out=${1:?pass a fresh output directory}
rel=7.3.4-book4
mod=/usr/lib/modules/$rel
dtb=x1e80100-samsung-galaxy-book4-edge-14.dtb
here=$(cd "$(dirname "$0")" && pwd)
[[ $EUID != 0 && $(uname -r) == "$rel" ]]
for pkg in linux-book4 linux-book4-headers; do
    [[ $(pacman -Q "$pkg") == "$pkg 7.3.4-19" ]] || { echo "wrong $pkg version" >&2; exit 1; }
done
grep -Fq "$(uname -v)" "$mod/build/include/generated/utsversion.h"
[[ $(git -C "$src" rev-parse HEAD) == 9187d065023f015b8a21951148e0953555ad8b1b ]] ||
    { echo "expected reviewed book4/7.3-spk snapshot" >&2; exit 1; }
git -C "$src" diff --quiet HEAD --
mkdir "$out"
cd "$out"
# Keep local includes relative to the real source files.
for file in drivers/soundwire/qcom.c sound/soc/codecs/{wsa883x,lpass-wsa-macro}.c \
            sound/soc/qcom/{x1e80100,common,qdsp6/q6apm-dai}.c; do
    ln -s "$src/$file" .
    printf 'CFLAGS_%s.o := -I%s\n' "$(basename "$file" .c)" "$src/${file%/*}" >> Kbuild
done
cat >> Kbuild <<'KBUILD'
obj-m := snd-soc-qcom-common.o snd-soc-x1e80100.o q6apm-dai.o soundwire-qcom.o
obj-m += snd-soc-wsa883x.o snd-soc-lpass-wsa-macro.o
snd-soc-qcom-common-y := common.o
snd-soc-x1e80100-y := x1e80100.o
soundwire-qcom-y := qcom.o
snd-soc-wsa883x-y := wsa883x.o
snd-soc-lpass-wsa-macro-y := lpass-wsa-macro.o
KBUILD
make -s -j6 -C "$mod/build" M="$PWD" modules
for ko in ./*.ko; do
    name=$(modinfo -F name "$ko")
    stock=$(realpath "$(modinfo -n "$name")")
    [[ $stock == "$mod/kernel/"*"/${ko#./}" ]]
    for field in name vermagic; do
        [[ $(modinfo -F "$field" "$ko") == "$(modinfo -F "$field" "$stock")" ]]
    done
    diff <(modinfo -F depends "$stock" | tr , '\n' | sort) \
         <(modinfo -F depends "$ko" | tr , '\n' | sort)
    printf '%s %s\n' "$name" "$stock" >> modules.list
done
[[ $(wc -l < modules.list) == 6 ]]
# The EL2 overlay and DTB padding follow book4-boot.
make -s -C "$src" LOCALVERSION= -j6 "qcom/$dtb"
dtc -q -@ -I dts -O dtb -o el2.dtbo /usr/share/book4/x1-el2-book4.dtso
for variant in daily vi; do
    input=$mod/dtb/qcom/$dtb
    if [[ $variant == vi ]]; then input=$src/arch/arm64/boot/dts/qcom/$dtb; fi
    fdtoverlay -i "$input" -o merged.dtb el2.dtbo
    dtc -q -I dtb -O dtb -p 8192 -o "$variant.dtb" merged.dtb
done
python3 "$here/check-dtb.py" daily.dtb vi.dtb
