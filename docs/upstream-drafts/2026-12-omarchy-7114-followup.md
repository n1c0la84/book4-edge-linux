# Draft Comment — Follow-up on `omacom/omarchy-pkgs#7114`

> **Status:** Posted (2026-12-30) — https://github.com/omacom/omarchy-pkgs/issues/7114#issuecomment-8219743011
> **Target:** Comment on https://github.com/omacom/omarchy-pkgs/issues/7114

---

Thanks for the review and for merging #7072 (and #7080 for the tweeters)!

Quick update with last night's `7.3.4-16` (`#13`) overnight `s2idle` result (both radios ON, `eusb0`/`eusb1` PTN3222 + LPASS sleep PM `3113`/`3114`/`#6399`/`#6407` + `ps883x` `xo_clk` gating; `a200000.usb` unbind hook unchanged, `a600000.usb`/`a800000.usb` wakeup toggle not enabled):

- **29–30 Dec (`1072 min` / `17 h 52 min`):** `285 mAh` / `4.57 Wh` / **`0.256 W`**, mean **`15.95 mA`** (`16.05 V` implied; `0.269 W` @ `16.86 V`), `cxsd`/`ddr` `100.0%`, `aosd 0.0%`, **`20` CX / `1` APSS** (~1.1 CX/hr), `1.184 s` resume, `1c7a:05a1` ok, **0 errors**.
- Flat vs `7.3.4-15` (`15.87 mA` / `0.267 W` @ `16.86 V`, `+0.09 mA` / `+1.4 mW`), confirming LPASS was already runtime-suspending cleanly and `clk3`/`clk4` XO buffers draw `< 2 mW` with retimers unpowered (`clk3`/`clk4` now both sit at `enable_count=0 prepare_count=0` unplugged and after charger plug/unplug).
- Overall vs our `17–18 Dec` baseline (`48.1 mA` / `0.811 W`): **`−32.1 mA` (`−66.8%`, `−542 mW` normalized)**, ~7.8 days standby on ~3000 mAh with radios ON.

Following your split recommendation, we've prepared two separate PRs against `master`:
1. `linux-omarchy-dtbs`: 14" PTN3222 eUSB2 repeaters (`0177`, lockstep `efi-signed`).
2. `linux-omarchy-aarch64`: `ps883x` `xo_clk` gating in reset + balanced `probe()`/`remove()` cleanup (`3145`, lockstep `aarch64-modules` + `dtbs` + `efi-signed`).

*(AI disclosure: drafted and verified via Antigravity CLI; all measurements collected on hardware.)*
