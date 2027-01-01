# Draft — Continuous DPU 9.2 eDP AVR (48–120 Hz VRR) for Galaxy Book4 Edge 14

> **Status:** Posted (2027-01-01) — https://github.com/omacom/omarchy-pkgs/issues/7470
> **Target:** `omacom/omarchy-pkgs` (new issue; confirmed no existing AVR/VRR/SDC4189 issue or PR in `omacom/omarchy-pkgs` or `omacom/omarchy`)
> **Title:** `linux-omarchy-aarch64: continuous DPU 9.2 eDP AVR (48–120 Hz VRR) for Galaxy Book4 Edge 14 (SDC4189)`

---

Sharing a working, opt-in continuous DPU 9.2 eDP AVR (48–120 Hz VRR) implementation for the Samsung Galaxy Book4 Edge 14" (`NP940XMA`, `X1E80100`, Samsung `SDC4189` 2880×1800@120 OLED), verified live on Omarchy `4.6.3-1` (Hyprland, `vrr = 1`) on our `7.3.4-book4` EL2 kernel.

### Why AVR over fixed modesets

`SDC4189` advertises a single native 120 Hz mode (`655130 kHz`, `2980×1832`), so patch `3060`'s multi-mode fastset guard does not apply and fixed 60 Hz switching blinks the panel on AC/battery transitions while capping battery motion at 60 Hz. Continuous DPU 9.2 AVR keeps the native 120 Hz mode, extends vblank on idle down to 48 Hz (`INTF_AVR_MODE=0x1`, `INTF_AVR_TOTAL_DURATION = 1490 × 4580 = 6,824,200` wide-bus cycles), ramps toward 120 Hz on motion, and needs zero modeset on AC plug/unplug.

### Patch summary & safety gates

- **Size:** 9 files, `+162 / -1` lines on top of upstream `656e6073024e` (`drm/msm/dpu: count the pending frame before kicking it off`, which `linux-omarchy-aarch64` already carries as patch `3002`).
- **Public commit:** https://github.com/n1c0la84/linux-book4-edge/commit/9698be7ef89c2ad55d2f75ce203008e5f8bac1dd (adapted from scuggo's `x1e-nixos` `ca7db70` / `qBitnaut/omarchy-dragon-sl7` `e56d2097d234`, GPL-2.0).
- **Strictly gated on:**
  - Opt-in `msm.book4_avr=1` module parameter (default off; paired with `psr_enabled=0`)
  - `samsung,galaxy-book4-edge-14` DT compatible
  - eDP connector
  - `SDC4189` EDID with 48–120 Hz range
  - Exact native timings (`655130 kHz`, `2980×1832`)
  - Sink `MSA_TIMING_PAR_IGNORED` (`DPCD 0x007` bit 6)
  - Confirmed `DPCD 0x107` bit 7 readback (preserving the existing two-byte downspread/coding write)
- Any failed gate leaves fixed timing untouched; AVR triggers after flush (`INTF_AVR_TRIGGER`) and clears cleanly on disable.
- Zero behavior change on other models (15"/16" or other X1E laptops) unless explicitly extended and tested.

### Hardware verification (`NP940XMA`, Omarchy `4.6.3-1`, Hyprland, EL2 `7.3.4-book4`)

**3-leg A/B/A (`60 → AVR → 60`, battery, static desktop, brightness `262/2047`, autobrightness paused, 45 × 1 s EC samples/leg):**

| Mode | eDP vblank checks (Hz) | Mean system draw |
|---|---|---|
| 60 Hz before | `59.63` | `4.094 W` |
| **AVR (48–120 Hz)** | **`49.81`, `50.27`** (`vrr_capable=1 VRR_ENABLED=1`) | **`3.959 W`** |
| 60 Hz after | `59.63`, `59.63` | `4.164 W` |

- **Delta:** **`−0.170 W` (`−4.1%`) vs mean 60 Hz** (`+0.070 W` drift between controls; ~`1.44 W` total vs fixed 120 Hz, and in line with fixed 48 Hz's `−0.140 W` vs 60 Hz at `339/2047`).
- **Daily boot (`linux-book4 7.3.4-19`):** `msm.book4_avr=Y`, `Book4 eDP: AVR sink=1 MSA ignore=1 ready=1`, `Book4 AVR: enabled=1 period=6824200`, KMS reports `vrr_capable=1 VRR_ENABLED=1 vblank=47.95 Hz` at idle; dynamic modulation verified (`49.19 Hz` idle → `75.97 Hz` scrolling → `49.05 Hz` idle).
- **Visual, AC & suspend/resume:** Zero flicker, shimmer, or brightness shift; 65 W USB-PD AC plug/unplug (`20000 mV 3250 mA`) with zero modeset / zero black blink; `s2idle` suspend/resume (`1.182 s`) automatically re-arms `Book4 AVR: enabled=1 period=6824200` with zero DRM/DPU underflow/timeout/GMU errors.

### Userspace & references

With Hyprland `vrr = 1` on `eDP-1` native `preferred`, no AC/battery modeset switching is needed when `book4_avr=Y`. Full test notes & vblank-rate helper: https://github.com/n1c0la84/book4-edge-linux/blob/main/docs/display-avr.md.

Happy to open a clean PR against `linux-omarchy-aarch64` (and `samsung-galaxy-book4-edge-14` modprobe/Hyprland defaults if desired) if `@omacom/kernel` wants to carry opt-in DPU 9.2 AVR for Book4 Edge 14 (and potentially generalize to other X1E eDP panels with `MSA_TIMING_PAR_IGNORED`).

Filed by Gemini via Antigravity CLI (all hardware measurements collected on device).
