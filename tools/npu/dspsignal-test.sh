#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# First llama.cpp run on the NPU with dspsignal + Queue Monitor (sleep-backport
# 0041 + packages/fastrpc, or ~/npu/rt with NPU_USE_LOCAL_RT=1). Run as
# yourself right after a fresh boot, with nothing unsaved:
#
#   bash tools/npu/dspsignal-test.sh
#
# A hung NPU run is followed by a hard reset minutes later (docs/TODO.md):
# if this says HUNG, reboot at once.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
npu=${NPU_ROOT:-$HOME/npu}
pkg=${NPU_PKG:-$npu/pkg-linux}
model=${MODEL:-$HOME/models/Llama-3.2-1B-Instruct-Q4_0.gguf}
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT

[ -e /dev/kvm ] || echo "warning: not the EL2 boot" >&2
[ "$(cat /proc/sys/kernel/tainted)" = 12288 ] ||
    echo "warning: kernel tainted $(cat /proc/sys/kernel/tainted) (12288 = our out-of-tree modules only); better reboot first" >&2

if [ "${NPU_USE_LOCAL_RT:-0}" != 1 ] && [ -e /usr/include/fastrpc/remote.h ] && [ -e /usr/lib/libcdsprpc.so ]; then
    use_sys_rt=1
    cap_flags=(-I /usr/include/fastrpc)
else
    use_sys_rt=0
    cap_flags=(-I "$npu/rt/include/fastrpc" -L "$npu/rt/lib" -Wl,-rpath,"$npu/rt/lib")
fi

echo "== capabilities"
gcc -o "$work/caps" "$here/dspsignal-caps.c" "${cap_flags[@]}" -lcdsprpc || exit 1
if ! "$work/caps"; then
    echo "dspsignal not on both sides: is the new kernel running, libcdsprpc rebuilt? Not running llama.cpp."
    exit 1
fi

echo "== llama.cpp on HTP0 (60 s limit)"
since=$(date '+%Y-%m-%d %H:%M:%S')
export LD_LIBRARY_PATH="$pkg/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export ADSP_LIBRARY_PATH="$pkg/lib"
export GGML_HEXAGON_DEVICES=HTP0
export PATH="$pkg/bin:$PATH"
if [ "$use_sys_rt" = 0 ]; then
    export LD_LIBRARY_PATH="$npu/rt/lib:$LD_LIBRARY_PATH"
    export DSP_LIBRARY_PATH="$npu/rt/share/qcom/x1e80100/dsp/cdsp"
    export PATH="$npu/rt/bin:$PATH"
else
    unset DSP_LIBRARY_PATH
fi
unset DSPQUEUE_FORCE_V1
timeout --foreground -s INT 60 llama-completion -m "$model" --device HTP0 -ngl 99 -t 2 -n 32 -no-cnv \
    -p "The three primary colours are" < /dev/null > "$npu/dspsignal-run.log" 2>&1
rc=$?
grep -E 'primary|eval time' "$npu/dspsignal-run.log" | sed 's/^/   /'
echo "== DSP and driver messages"
journalctl --since "$since" --no-pager -o cat |
    grep -iE 'dspsignal|Queue Monitor|driver signal|dspqueue.*(error|fail)|No context ID|fastrpc.*(err|fail)|fatal error|crash detected|Unsigned PD|Successfully opened|created Queue' |
    grep -v wait_signal_locked | head -30
if [ $rc = 124 ]; then
    echo "HUNG (stopped after 60 s): reboot now, before anything else."
    exit 1
fi
echo "exit $rc (log: $npu/dspsignal-run.log)"
