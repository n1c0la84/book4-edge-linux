# eDP adaptive refresh on the Book4 Edge 14

**1 January 2027 · continuous DPU 9.2 AVR verified and promoted to daily `linux-book4 7.3.4-19` + `book4-edge`.**
Enable/disable anytime via `userspace/modprobe/book4-avr.conf` (`options msm book4_avr=1 psr_enabled=0`) or `msm.book4_avr=0` on the kernel command line.

## Verified AVR results (1 January 2027)

Run on EL2 (`7.3.4-book4 #14` / `7.3.4-18` base with temporary `Book4 AVR test` UKI bind-mounting `msm.ko` at switch-root), battery, static desktop at `262/2047` brightness with autobrightness paused:

| Mode | eDP vblank checks (Hz) | Mean system draw |
|---|---|---|
| 60 Hz before | `59.63` | `4.094 W` |
| **AVR (48–120 Hz)** | **`50.27`, `49.81`** | **`3.959 W`** |
| 60 Hz after | `59.63`, `59.63` | `4.164 W` |

- **Power:** **`−0.170 W` (`−4.1%`)** vs mean 60 Hz control (`+0.070 W` drift between controls; ~`1.44 W` total vs native 120 Hz).
- **Dynamic modulation (`--hold`):** `49.19 Hz` idle → `75.97 Hz` motion/scrolling → `49.05 Hz` idle (`vrr_capable=1 VRR_ENABLED=1`).
- **AC transition:** 65 W USB-PD plug/unplug (`20000 mV 3250 mA`) with **zero modeset / zero black blink**.
- **Visual & suspend/resume:** Zero flicker, shimmer, or brightness shift; `s2idle` nap (`17:05:13 → 17:05:26`, `1.182 s` resume) automatically re-armed `Book4 AVR: enabled=1 period=6824200` with `icc_hold` clean, `book4-resume-check: ok`, and zero DRM/underflow/timeout/GMU errors.
- **Promotion:** Applied `0001-frame-pending.patch` + `0002-book4-avr.patch` to `book4/7.3` (`linux-book4 7.3.4-19`), packaged `userspace/modprobe/book4-avr.conf` (`options msm book4_avr=1 psr_enabled=0`), and updated `book4-refresh` to hold native `preferred` with `vrr = 1` on both AC and battery when `book4_avr=Y` (falling back to 60/120 Hz when disabled; manual `book4-refresh 60|120` overrides pass `vrr = 0`).

## Fixed-rate baseline

Owner's Hyprland run on 7.3.4-book4 #13 (-16), 15:52–15:56 CET, on
battery with autobrightness paused at 339/2047 (16.6% of backlight scale).
The default run takes 45 EC samples per leg after settling.

| Fixed mode | eDP vblank checks (Hz) | Mean system draw |
|---|---|---|
| 60 Hz before | 59.92, 59.66 | 4.050 W |
| 48 Hz | 47.84, 47.75 | 3.910 W |
| 60 Hz after | 59.92, 59.92 | 4.049 W |

The two controls averaged 4.0495 W and differed by 1 mW. The middle
leg saved **about 140 mW (3.4%)** against their mean. The November
1.27 W result used a different brightness, so these two measurements
should be compared separately.

The daily driver exposed no vrr_capable property (-1 in rate.c) and
VRR_ENABLED stayed 0. This verifies fixed extended blanking and the
return to 60 Hz. Visual flicker wasn't reported either way. No kernel
warnings or errors appeared during the run. The user journal confirms
both services restarted at 15:55:53. AVR cadence, AC transitions, power
and suspend/resume still need a separate run.

## Why test AVR first

The SDC4189 advertises one native mode. At 655130 kHz, 2980 pixels/line
and 1832 lines it scans at 120.001 Hz. Moving only the front porch to
make 3664 or 4580 lines gives 60.001 or 48.0005 Hz. The latter is
`655.13 2880 2912 2920 2980 1800 4556 4564 4580 +hsync -vsync`.
The EDID range and the previously read DPCD 0x007 bit 6 are evidence for
trying this, not proof of flicker-free operation. DPCD 0x070–073 is the
PSR capability block. Use KMS properties to check VRR support.

- [Mainline 4282ca89](https://github.com/torvalds/linux/tree/4282ca8931bb8199f569bb2bb46752b22b6b31f4/drivers/gpu/drm/msm),
  [linux-next 20261229](https://github.com/kernelorg-mirror/linux_kernel_git_next_linux-next/tree/7fb701e686ca2395cb196a473617499557d0e56c/drivers/gpu/drm/msm)
  and its [msm-next b1aa8624](https://github.com/kernelorg-mirror/linux_kernel_git_next_linux-next/tree/b1aa8624ea18f29fee8ce2f343071d7f7563c54f/drivers/gpu/drm/msm)
  still have the unused INTF_AVR definitions. I found no matching upstream
  eDP AVR, seamless porch update, PSR2 or Panel Replay series in the
  checked trees or mailing list search. The [December Surface Pro series](https://lists.openwall.net/linux-kernel/2026/12/08/2507)
  discusses variable refresh but changes YUV handling and PSR entry delay.
- **A.** [scuggo's AVR work as adapted for the Surface Laptop 7](https://github.com/qBitnaut/omarchy-dragon-sl7/commit/e56d2097d2345f67d3b8d735edd834ae5744ce73)
  has [an X1E80100 report of 24 Hz idle and ~116 Hz moving](https://github.com/qBitnaut/omarchy-dragon-sl7/commit/a0189691e81c9e66753fdc3b07ba12ea89fae698).
  Our 7.3.4 experiment keeps the native mode. Continuous AVR extends
  blanking until the next kickoff or the 48 Hz limit. The wide-bus INTF
  period is 1490 × 4580 = 6,824,200 cycles. The register takes total
  cycles, as in [downstream SDE](https://android.googlesource.com/kernel/msm.git/+/494fd11726717faabf58dbf2d7f56e58baafdda1/drivers/gpu/drm/msm/sde/sde_hw_intf.c).
  The opt-in patch gates on the 14-inch DT, eDP, SDC4189 EDID and
  48–120 range, native timings, MSA support and confirmed DPCD 0x107
  bit 7. The existing two-byte downspread/coding write is preserved.
  It sets vrr_capable after link enable, checks VRR_ENABLED at kickoff,
  triggers after flush and clears AVR on disable. No new mode_changed
  requirement. A failed gate leaves fixed timing. PSR stays off.
- **B.** Omarchy [2708](https://github.com/omacom/omarchy-pkgs/pull/4186)
  implements live vertical timing updates. [3060](https://github.com/omacom/omarchy-pkgs/pull/5034)
  requires two advertised vblank-only modes after a single-mode X13s
  went black. A Hyprland custom mode does not satisfy that check.
  The combined series also depends on DP/DSC changes absent here.
  Keep that guard. Consider panel-specific fixed fastsets only if A fails.
- **C.** [Mainline 656e6073](https://github.com/torvalds/linux/commit/656e6073024eb9b9b96fa60e3bb634fb62d09438)
  fixes a frame_pending race that can leave idle interrupts running and a
  frame unaccounted for. Included separately as 0001 (Omarchy 3002).
  It may explain the December wait timeout. [Direct PSR SDP flush](https://lore.kernel.org/r/20261207-topic-psr-v1-1-e6381af51d34@oss.qualcomm.com)
  and [Omarchy 2146, 3088 and 3089](https://github.com/omacom/omarchy-pkgs/tree/b420fb4a10850316b3276cc3f58ff1ddd10eb914/pkgbuilds/linux-omarchy-aarch64)
  address black captures, stuck PSR_EXIT on retraining, and starting INTF
  against an unpowered stream. They do not establish safe link-off exit
  on this panel. Test separately with link standby, direct SDP flush and
  the frame fix if revisiting PSR1. Check sink state *during* capture.
  PSR can stop source scanout while the panel continues refreshing.

## Test order

From the repository root as the desktop user, start on battery with the
internal panel awake at 60 Hz, no pin, no external displays. Keep the
same static content and brightness. The first command only prints timings.

```sh
python tools/power/refresh-test.py
python tools/power/refresh-test.py --run --pause-autobrightness
```

This checks 60 → 48 → 60 with ordinary modesets (a transition blink is
expected). Each leg settles for 10 s then averages 45 one-second EC
current × voltage samples. Compare the middle leg against the two outer
legs and report their drift. Repeat if drift or background load is
comparable to the change. The script checks Hyprland, vblank cadence,
power, brightness, DPMS and display warnings, then restores the 60 Hz
modeline and previously active services on normal exit or interruption.
A failed restore needs `book4-refresh auto` and a check of both user
services. Stop on unstable picture or panel errors.

After a clean baseline, in the same checkout run the following first
without privileges and then with the setup subcommand as your user.

```sh
bash tools/power/avr/test-uki.sh check
bash tools/power/avr/test-uki.sh setup
```

The first installer expected an uncompressed msm.ko inside the initramfs.
On this laptop `/etc/mkinitcpio.conf.d/book4.conf` omits kms, and
`/etc/initcpio/install/samsung-galaxy-book4-edge-14` explicitly blacklists
msm in the initramfs. The driver loads after switch-root. A setup failure
at the old check needs no cleanup. Rerun setup directly.

The check now builds a small systemd initramfs with the real Book4 hook.
Setup requires matching 7.3.4-16 or -17 packages and uses a copy of the
daily EL2 UKI's kernel, DTB, initramfs and command line. The appended
archive contains a test module outside the normal module tree and a
drop-in for initrd-switch-root.service. Just before switching root it
checks that msm is unloaded and the installed module matches its build-time
checksum. A file bind mount then makes the patched module visible to kmod
for this boot only. No depmod, disk module replacement or early KMS.
If the check or mount fails, switch-root continues with the stock file.
The helper checks the generated Limine entry and daily default.

On 1 January an ARM64 QEMU boot with a temporary root disk confirmed the
test module was visible after switch-root. A forced checksum mismatch
kept the stock module visible. That tests the mount, not the physical
GPU or display.

The test module and UKI are unsigned. The module may
taint the kernel. Save work before booting **Book4 AVR test** once.
If the panel blanks, reboot to the normal entry. Do not unload live msm.

```sh
journalctl -b -g 'Book4 AVR:'
findmnt --mountpoint "/usr/lib/modules/$(uname -r)/kernel/drivers/gpu/drm/msm/msm.ko"
cat /sys/module/msm/parameters/book4_avr  # expect Y before running the harness
journalctl -k -b -g 'Book4 (eDP|AVR)'
python tools/power/refresh-test.py --target avr --run --pause-autobrightness
python tools/power/refresh-test.py --target avr --run --pause-autobrightness --hold
```

The harness pauses the AC policy, requests per-monitor VRR on preferred
120 Hz and restores fixed 60 Hz on exit. Entering and leaving this test
can blink. **During** the hold, check for no flash on motion, idle and
AC changes. In another terminal run the following to compare a still
desktop and scrolling, then perform a short s2idle cycle and repeat.

```sh
cc -O2 tools/power/avr/rate.c -o /tmp/book4-rate $(pkg-config --cflags --libs libdrm)
/tmp/book4-rate /dev/dri/card1
bash tools/power/suspend-test.sh
/tmp/book4-rate /dev/dri/card1
journalctl -k -b -g 'Book4 (eDP|AVR)|drm|underflow|timeout|frame done|PM: suspend'
journalctl -b -g book4-resume-check
```

Check for vrr_capable=1, VRR_ENABLED=1 and actual vblank cadence near
48 Hz idle, approaching 120 Hz during motion. The helper waits for 48
relative vblanks on eDP-1's active CRTC. A missing property reads -1.
KMS flags or the nominal Hyprland mode alone cannot confirm modulation.
Check for no repeated link enables on AC changes, no flicker, underruns,
timeouts or failed resume checks. Return to battery and press Enter.
Repeat the fixed 60 Hz comparison on the same boot to isolate 0001.
Keep the daily policy until picture, suspend and watt tests pass.

```sh
bash tools/power/avr/test-uki.sh undo
```

Undo removes the manual entry and test UKI. The active mount and driver
last until reboot. **Reboot normally before any package or kernel update**
so the installed module is visible again.
