# Power: suspend drain

## 4C (`vreg_l10b_1p8`) overnight sleep & standby wrap-up, 31 December–1 January

Overnight battery sleep on `linux-book4 7.3.4-16` (`7.3.4-book4 #13`) booted
via `test-standby-l10b-el2.efi` (**4C**: `regulator-always-on` dropped from
`/soc@0/rsc@17500000/regulators-0/ldo10`, sole DT consumer `camera@36`
`dovdd-supply`) with **4A** (`a200000`/`a600000`/`a800000.usb`
`power/wakeup=disabled`), `2026-12-31T23:02:37` → `2027-01-01T11:16:01`,
`bluetooth:on wlan:on`:

| Run | Setup | Radios | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT on, Wi-Fi on | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | BT on, Wi-Fi on | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | BT on, Wi-Fi on | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Option B (`VREG_WCN_3P3` off) | **BT off**, Wi-Fi on | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | Option B + Target C (`7.3.4-13`, `vreg_bob1`) | BT on, Wi-Fi on | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |
| 28 Dec PM | + PS8830 retimers (`7.3.4-14`) | BT on, Wi-Fi on | 334 min | 109 mAh | 19.6 mA | 0.329 W | 0.330 W | 207 / 1 |
| 28 Dec eve | + eUSB2 repeaters + 10-rail `vreg_off` | BT on, Wi-Fi on | 223 min | 53 mAh | 14.3 mA | 0.245 W | 0.240 W | 206 / 1 |
| 28–29 Dec | + eUSB2 repeaters alone (`7.3.4-15`) | BT on, Wi-Fi on | 745 min | 197 mAh | 15.9 mA | 0.264 W | 0.267 W | 213 / 1 |
| 29–30 Dec | + LPASS sleep PM + `ps883x` `xo_clk` (`7.3.4-16`) | BT on, Wi-Fi on | 1072 min | 285 mAh | 15.95 mA | 0.256 W | 0.269 W | 20 / 1 |
| 30 Dec PM | + 4A + 4B (4 h afternoon) | BT on, Wi-Fi on | 230 min | 81 mAh | 21.13 mA | 0.324 W | 0.356 W | 6 / 1 |
| 30–31 Dec | + 4A + 4B (overnight) | BT on, Wi-Fi on | 893 min | 257 mAh | 17.27 mA | 0.290 W | 0.291 W | 17 / 1 |
| **31 Dec–1 Jan** | **+ 4A + 4C (`vreg_l10b_1p8`)** | **BT on, Wi-Fi on** | **733 min** | **197 mAh** | **16.13 mA** | **0.273 W** | **0.272 W** | **15 / 1** |

- **`733 min` (`12 h 13 min`), `197 mAh` / `3.33 Wh`** (ended at `93%` / `16.53 V`, `2697 / 2900 mAh`; `16.90 V` implied; `0.272 W` normalized to `16.86 V`).
- **`cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, `15` CX / `1` APSS** (~1.23 CX/hr), `1.187 s` resume, `book4-resume-check: ok` (`1c7a:05a1` present on `1-1`), `remoteproc0`/`1` both `attached`, **0 errors** (`HS-PHY not in L2` still logged on `a600000`/`a800000`).
- **4C verification:** `standby-l10b-test.sh status` confirmed `vreg_l10b_1p8` `always-on ABSENT` and **`use=0`** alongside all 5 other camera rails, with `ov02c10` (`10-0036`) remaining `suspended` and `cam -l` clean.
- **Verdict:** `+0.14 mA` (`+2.4 mW` normalized) vs `29–30 Dec` (`15.99 mA` / `0.269 W` @ `16.86 V`) — flat within noise (`< 5 mW`, clean DT hygiene, zero regressions). This closes out every Linux-controllable idle DT `always-on` rail, camera hog, retimer, eUSB2 repeater, XO clock, mic-bias, LPASS clock, and unused RPMh rail on Book4 Edge 14" (**`0.811 W → 0.26–0.27 W`**, **`−66.5%` / `−540 mW`**, ~7.5–7.9 days standby with radios ON). Remaining `~0.15 W` over Windows (`~0.11 W`) is deep platform/firmware (`aosd=0%` + `dwc3-qcom`/`pcie` L2).

## 4A + 4B overnight sleep (USB-C wakeup + 10-rail `vreg_off` ruled out), 30–31 December

Full overnight battery sleep on daily **`linux-book4 7.3.4-16`** (`7.3.4-book4 #13`)
with **4A** (`book4-edge r796.e55528b-1`: `a200000.usb`/`a600000.usb`/`a800000.usb`
`power/wakeup=disabled` across suspend) and **4B** (temporary 10-rail
`standby-vreg-off-test.sh apply`), `2026-12-30T20:01:23` → `2026-12-31T10:54:33`,
`bluetooth:on wlan:on`:

| Run | Setup | Radios | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT on, Wi-Fi on | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | BT on, Wi-Fi on | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | BT on, Wi-Fi on | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Option B (`VREG_WCN_3P3` off) | **BT off**, Wi-Fi on | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | Option B + Target C (`7.3.4-13`, `vreg_bob1`) | BT on, Wi-Fi on | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |
| 28 Dec PM | + PS8830 retimers (`7.3.4-14`) | BT on, Wi-Fi on | 334 min | 109 mAh | 19.6 mA | 0.329 W | 0.330 W | 207 / 1 |
| 28 Dec eve | + eUSB2 repeaters + 10-rail `vreg_off` | BT on, Wi-Fi on | 223 min | 53 mAh | 14.3 mA | 0.245 W | 0.240 W | 206 / 1 |
| 28–29 Dec | + eUSB2 repeaters alone (`7.3.4-15`) | BT on, Wi-Fi on | 745 min | 197 mAh | 15.9 mA | 0.264 W | 0.267 W | 213 / 1 |
| 29–30 Dec | + LPASS sleep PM + `ps883x` `xo_clk` (`7.3.4-16`) | BT on, Wi-Fi on | 1072 min | 285 mAh | 15.95 mA | 0.256 W | 0.269 W | 20 / 1 |
| 30 Dec PM | + 4A + 4B (4 h afternoon) | BT on, Wi-Fi on | 230 min | 81 mAh | 21.13 mA | 0.324 W | 0.356 W | 6 / 1 |
| **30–31 Dec** | **+ 4A + 4B (overnight)** | **BT on, Wi-Fi on** | **893 min** | **257 mAh** | **17.27 mA** | **0.290 W** | **0.291 W** | **17 / 1** |

- **`893 min` (`14 h 53 min`), `257 mAh` / `4.32 Wh`** (ended at `90%` / `16.40 V`, `2610 / 2900 mAh`; `16.81 V` implied; `0.291 W` normalized to `16.86 V`).
- **`cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, `17` CX / `1` APSS** (~1.14 CX/hr), `1.181 s` resume, `book4-resume-check: ok` (`1c7a:05a1` present on `1-1`), all 3 USB controllers (`a200000`/`a600000`/`a800000.usb`) `wakeup=disabled`, **0 errors** (`dwc3-qcom a600000.usb / a800000.usb: port-1 HS-PHY not in L2` still logged).
- **Verdict:** `+1.28 mA` (`+22 mW` normalized) vs `29–30 Dec` (`15.99 mA` / `0.269 W` @ `16.86 V`) — conclusively rules out the 10 unused `vreg_off` rails (**4B**) as a meaningful standby win (normal reboot clears it; no custom workaround needed). Keep **4A** USB-C `power/wakeup=disabled` hygiene in `book4-edge`. Next optional DT rail isolation is **4C** (`vreg_l10b_1p8`, staged in `tools/power/standby-l10b-test.sh`).

## LPASS sleep PM + `ps883x` `xo_clk` overnight sleep (`7.3.4-16`), 29–30 December

Overnight battery sleep on daily **`linux-book4 7.3.4-16`** (`7.3.4-book4 #13`,
`2026-12-29T17:36:32` → `2026-12-30T11:29:08`, `el2-sleep`,
`bluetooth:on wlan:on`, combining `eusb0`/`eusb1`, Omarchy LPASS sleep PM
`3113`/`3114`/`#6399`/`#6407`, and `ps883x` `xo_clk` gating):

| Run | Setup | Radios | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT on, Wi-Fi on | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | BT on, Wi-Fi on | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | BT on, Wi-Fi on | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Option B (`VREG_WCN_3P3` off) | **BT off**, Wi-Fi on | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | Option B + Target C (`7.3.4-13`, `vreg_bob1`) | BT on, Wi-Fi on | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |
| 28 Dec PM | + PS8830 retimers (`7.3.4-14`) | BT on, Wi-Fi on | 334 min | 109 mAh | 19.6 mA | 0.329 W | 0.330 W | 207 / 1 |
| 28 Dec eve | + eUSB2 repeaters + 10-rail `vreg_off` | BT on, Wi-Fi on | 223 min | 53 mAh | 14.3 mA | 0.245 W | 0.240 W | 206 / 1 |
| 28–29 Dec | + eUSB2 repeaters alone (`7.3.4-15`) | BT on, Wi-Fi on | 745 min | 197 mAh | 15.9 mA | 0.264 W | 0.267 W | 213 / 1 |
| **29–30 Dec** | **+ LPASS sleep PM + `ps883x` `xo_clk` (`7.3.4-16`)** | **BT on, Wi-Fi on** | **1072 min** | **285 mAh** | **15.95 mA** | **0.256 W** | **0.269 W** | **20 / 1** |

- **`1072 min` (`17 h 52 min`), `285 mAh` / `4.57 Wh`** (`16.05 V` implied;
  `0.269 W` normalized to `16.86 V`), `cxsd 100.0%`, `ddr 100.0%`,
  `aosd 0.0%`, **`20` CX / `1` APSS** (~1.1 CX/hr), `1.184 s` resume,
  `book4-resume-check: ok`, **0 errors**.
- **Delta vs `7.3.4-15` (`15.87 mA` / `0.267 W` @ `16.86 V`):** `+0.09 mA`
  (`+0.5%`, `+1.4 mW` — flat within noise). Confirms LPASS was already
  runtime-suspending cleanly before `s2idle` and `clk3`/`clk4` XO buffers
  draw `< 2 mW` when the retimers are unpowered (keep both for `#6407`
  audio-during-sleep and the upstream `ps883x` leak/cleanup fix).
- **Overall vs `17–18 Dec` (`48.1 mA` / `0.811 W`):** **`−32.1 mA`
  (`−66.8%`, `−542 mW` normalized)** — ~188 h (~7.8 days) standby on a
  ~3000 mAh pack with both radios ON.

## USB-C eUSB2 repeaters overnight sleep & LPASS sleep PM (`7.3.4-15`), 28–29 December

Following the PS8830 retimer win (`0.329 W` / `19.6 mA`), two more
omitted hardware nodes were traced via Windows PEP and DSDT `UCS0._CRS`:
the two USB-C **NXP PTN3222 eUSB2 repeaters** (`eusb0` on `i2c2`/`0xb88000`
`0x4f` `tlmm 10` → `vreg_l2b_3p0` + `vreg_l3d_1p8`, and `eusb1` on
`i2c4`/`0xb90000` `0x4f` `tlmm 19` → `vreg_l14b_3p0` + `vreg_l3d_1p8`).
Both `gpio10` and `gpio19` had been stuck `out high` in
`s2idle-audit-20261228-091440`.

A 16-rail `standby-vreg-off-test.sh` nap first caught that 6 of the
previously-untouched rails are active USB/fingerprint supplies (`l1i`,
`l3d`, `l8b` on `\_SB.USB4` / `a200000.usb`; `l2b`, `l14b`, `l1d` on
USB-C ports 0/1) — narrowing `standby-vreg-off-test.sh` to the 10
genuinely unused rails (`SDC2`: `l6b`/`l9b`/`l12b`; not in PEP:
`l5b`/`l16b`/`l1f`/`l2f`/`l3f`/`s1i`/`s2i`).

Two runs on battery with `bluetooth:on wlan:on` (`el2-sleep`) then
isolated the eUSB2 repeaters from the 10 unused rails:

| Run | Setup | Radios | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT on, Wi-Fi on | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | BT on, Wi-Fi on | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | BT on, Wi-Fi on | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Option B (`VREG_WCN_3P3` off) | **BT off**, Wi-Fi on | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | Option B + Target C (`7.3.4-13`, `vreg_bob1`) | BT on, Wi-Fi on | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |
| 28 Dec PM | + PS8830 retimers (`7.3.4-14`) | BT on, Wi-Fi on | 334 min | 109 mAh | 19.6 mA | 0.329 W | 0.330 W | 207 / 1 |
| 28 Dec eve | + eUSB2 repeaters + 10-rail `vreg_off` | BT on, Wi-Fi on | 223 min | 53 mAh | 14.3 mA | 0.245 W | 0.240 W | 206 / 1 |
| **28–29 Dec** | **+ eUSB2 repeaters alone (no `vreg_off`)** | **BT on, Wi-Fi on** | **745 min** | **197 mAh** | **15.9 mA** | **0.264 W** | **0.267 W** | **213 / 1** |

Result for the **isolated `eusb0`/`eusb1` overnight run** (`2026-12-28T21:17:21`
→ `2026-12-29T09:42:57`, `745 min` / `12 h 25 min`):
- **`197 mAh` / `3.28 Wh`** (`16.64 V` implied), `cxsd 99.99%`,
  `ddr 99.99%`, `aosd 0.0%`, `213` CX / `1` APSS, `1.187 s` device
  resume, fingerprint `1c7a:05a1` present (`book4-resume-check: ok`),
  **0** `ptn3222`/`ps883x`/`wcd938x`/`i2c_hid` errors.
- **`−3.7 mA` (`−19.0%`, `−63 mW` normalized)** vs PS8830 alone
  (`19.6 mA` / `0.329 W`), accounting for ~70% of the combo drop.
- **`−32.2 mA` (`−67.0%`, `−543 mW` normalized)** vs `17–18 Dec`
  (`48.1 mA` / `0.811 W`) — ~189 h (~7.9 days) standby on a ~3000 mAh
  pack with both radios ON.
- The 10 unused `vreg_off` rails (`−1.6 mA` / `−27 mW` delta in the
  shorter 223 min combo run) are **not abandoned** — they stay in
  `tools/power/standby-vreg-off-test.sh` as a clean follow-up once the
  higher-leverage upstream LPASS sleep PM fixes below are measured.

Promoted into **`linux-book4 7.3.4-15`** (`book4/7.3` `67d59d344fb1`),
bundling:
1. `eusb0`/`eusb1` `nxp,ptn3222` repeaters in
   `x1e80100-samsung-galaxy-book4-edge-14.dts` (`c1618493b8a5`,
   `PHY_NXP_PTN3222=m` ensured in `PKGBUILD`).
2. `soundwire: qcom` system-sleep PM (adapted from `omacom/omarchy-pkgs`
   `3113`, David Heinemeier Hansson).
3. `lpass-{rx,tx,va,wsa}-macro` system-sleep PM (`omacom/omarchy-pkgs`
   `3114`, David Heinemeier Hansson).
4. `pinctrl: qcom: lpass-lpi` common `dev_pm_ops` + force runtime
   suspend on system sleep (`omacom/omarchy-pkgs#6399`, upstream
   `d4a6257af491` + `55d571be69fa`, Gopi Chandra Sekhar Reddy Kanala)
   — targeting the 6 LPASS clocks still enabled inside `s2idle`.
5. `q6apm-dai`, `q6apm_stop_graphs()`, and `x1e80100` `suspend_pre`
   stream teardown (`omacom/omarchy-pkgs#6407`, Stuart Foy) — fixes
   sleeping while audio plays.

Note: `dwc3-qcom a600000.usb / a800000.usb: port-1 HS-PHY not in L2`
still appears on resume with `eusb0`/`eusb1` wired, confirming it is a
separate `dwc3-qcom` behavior. Upstream drafts prepared (not posted) in
`docs/upstream-drafts/2026-12-omarchy-book4-14-standby.md` and
`docs/upstream-drafts/2026-12-omarchy-6509-libfprint-sdcp.md`.

## PS8830 USB-C/USB4 retimers standby win, 28 December

The live `tools/power/s2idle-audit.sh` capture
(`s2idle-audit-20261228-091440`, `2809` trace events) showed all 19
Linux-managed rails turned OFF before `machine_suspend` and all RPMh
`[sleep]` TCS votes zero (`cx=0`, `mx=0`, BCMs zero). Cross-checking
`gpio.before` against Windows DSDT `Device (UCS0)` exposed the root
cause: Book4 Edge 14" DT omitted both Parade PS8830 USB-C/USB4 retimers,
leaving all **8 enable/reset GPIOs stuck `out high`** (`pm8550` 10/11,
`pm8550ve_9` 8, `pmc8380_5` 8 for port 0 on `i2c3`/`0xb8c000`; `tlmm`
175/176/186/188 for port 1 on `i2c7`/`0xb9c000`).

The reversible test boot (`/boot/EFI/Linux/test-standby-retimer-el2.efi`
from `tools/power/standby-retimer-test.sh`, matching
`omacom/omarchy-pkgs#2968` patch `2969` by Jonny Heggheim / Birk Skyum)
replaced the shared dtsi FSUSB42 SBU muxes with the two `parade,ps8830`
retimers and six switched `regulator-fixed` nodes (`VREG_RTMR{0,1}_{1P15,1P8,3P3}`):
- `ps883x` bound cleanly to `5-0008` (`i2c3`/`0xb8c000`) and `7-0008`
  (`i2c7`/`0xb9c000`); all 6 `VREG_RTMR*` rails reported `use=0` /
  `disabled` when unplugged.
- 2-min battery lid nap (`09:39:54`): `cxsd 97.9%`, `ddr 97.9%`,
  `aosd 0.0%`, `2` CX / `1` APSS, `1.154 s` resume, `book4-resume-check: ok`,
  0 errors.
- USB-C charging (`09:46:21`): `port0` negotiated **20 V / 3.25 A (65 W)**
  (`orient=reverse`), dynamically enabling `VREG_RTMR0_*` while unplugged
  `port1` kept `VREG_RTMR1_*` `disabled`.

The 5 h 34 min battery sleep ran on `2026-12-28T10:36:36` (`334 min`,
`el2-sleep`, `bluetooth:on wlan:on`):

| Run | Setup | Radios | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT on, Wi-Fi on | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | BT on, Wi-Fi on | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | BT on, Wi-Fi on | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Option B (`VREG_WCN_3P3` off) | **BT off**, Wi-Fi on | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | Option B + Target C (`7.3.4-13`, `vreg_bob1`) | BT on, Wi-Fi on | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |
| 28 Dec PM | + PS8830 retimers (test UKI) | BT on, Wi-Fi on | 334 min | 109 mAh | **19.6 mA** | **0.329 W** | **0.330 W** | 207 / 1 |

Residency and health were spotless: `109 mAh` / `1.84 Wh` (`16.80 V`
implied), `cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, `207` CX / `1` APSS,
`1.162 s` device resume, `book4-resume-check: ok`, and **0** kernel
errors.

Result: **`−21.1 mA` (`−51.9%`, `−356 mW` normalized)** vs `27–28 Dec`
(`40.7 mA` / `0.686 W`), and **`−28.5 mA` (`−59.3%`, `−480 mW`
normalized)** vs `17–18 Dec` (`48.1 mA` / `0.811 W`) — roughly `153 h`
(`~6.4 days`) of standby on a `~3000 mAh` pack with both radios ON.

Promoted into `linux-book4 7.3.4-14` (`book4/7.3` `54787e1626f6`),
bundling `touchpad@40` `post-power-on-delay-ms` `150 → 200 ms` (to give
margin after the single benign `2-0040` `incomplete report (32/65312)`
seen on `7.3.4-13`) and ensuring `CONFIG_TYPEC_MUX_PS883X=m` in
`packages/linux-book4/PKGBUILD`. Built `linux-book4 7.3.4-14` +
`linux-book4-headers 7.3.4-14` and synced `/var/lib/book4-repo` (install
and retire `test-standby-retimer-el2.efi` via
`bash ~/book4-install-734-14.sh`).

Next step: chase the remaining `~0.16–0.22 W` gap vs Windows (`0.11 W`)
using `tools/power/standby-vreg-off-test.sh` (zero-reboot `vreg_off.ko`
helper for the 16 safe untouched `u=0` RPMh regulators; excludes
`vreg_l3c_0p8`, `vreg_l1c_1p2`, and `vreg_l2c_0p8`).

## Target C (wcd938x vreg_bob1) overnight sleep, 27–28 December

Daily `linux-book4 7.3.4-13` (`7.3.4-book4 #11`, combining Option B
`6bc0c8633b5e` and Target C `8c0793e1d267`: `wcd938x.c` disables
`vdd-mic-bias` in system suspend so PM8550 `vreg_bob1` `3.032 V` HPM
can power off in `s2idle`) was installed cleanly, retiring
`test-standby-wcn-el2.efi`. All 15 live DT checks passed and audio
(speakers and mic) worked cleanly across resume.

The overnight run on battery ran from `2026-12-27T18:52:29` to
`2026-12-28T08:15:01` (`802 min` / `13 h 22 min`, `el2-sleep`,
`bluetooth:on wlan:on`):

| Run | Setup | Radios | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT on, Wi-Fi on | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | BT on, Wi-Fi on | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | BT on, Wi-Fi on | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Option B (`VREG_WCN_3P3` off) | **BT off**, Wi-Fi on | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | Option B + Target C (`7.3.4-13`, `vreg_bob1`) | BT on, Wi-Fi on | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |

Residency and health were spotless: `cxsd 100.0%` (`99.9998%`),
`ddr 100.0%`, `aosd 0.0%` (by design via `aoss_cxsd_only`), `88` CX /
`1` APSS entries, `1.141 s` device resume, `book4-resume-check: ok`,
zero `wcd938x` errors and zero `i2c_hid` errors.

Result: **`0.0 mA` delta** vs Option A (`40.70 mA` vs `40.66 mA`,
identical `0.686 W` normalized to `16.86 V`). The compiled DTB and sysfs
confirm `vreg_bob1` has no `regulator-always-on` and its only two awake
consumers are `audio-codec-vdd-mic-bias` (disabled by
`wcd938x_suspend`) and `vreg_l13b_3p0` → `eusb6_repeater` (`5-004f`,
disabled when `book4-resume-check` unbinds `a200000.usb` pre-sleep). So
`vreg_bob1` reached `use=0` in `s2idle` and saved `< 5 mW` (keep the
clean `wcd938x` patch). `VREG_WCN_3P3` stays on when Bluetooth is on,
so the `−2.2 mA` Option B saving applies only with BT blocked.

For the remaining `~0.54 W` gap vs Windows (`0.11 W`), `aosd=0%`
(`aoss_cxsd_only`) is not the main cause (`x1e-sleep` Vivobook S15
reaches `~0.17 W` with `aoss_cxsd_only`), and `icc_hold`'s 5 UFS clocks
were already ruled out as the `0.5 W` source on 1 December (`0.808 W`
with clocks released vs `0.806 W` leaked). Next step: run
`tools/power/s2idle-audit.sh` across a short battery lid nap to capture
every regulator, clock, RPMh vote and output-high GPIO still active at
the exact moment `s2idle` is entered.

## Option B (VREG_WCN_3P3) isolation sleep, 27 December

The Option B test boot (`/boot/EFI/Linux/test-standby-wcn-el2.efi` from
`tools/power/standby-wcn-test.sh`) removed `regulator-always-on` from
`VREG_WCN_3P3` (keeping `regulator-boot-on`) and wired it through
`vreg_wcn_0p95`/`vreg_wcn_1p9` into `wcn7850-pmu`. Both radios-ON and
BT-blocked short naps recovered cleanly (`1.146 s` / `1.139 s` resume;
`hci0` re-initialized cleanly after `rfkill unblock bluetooth`).

With Bluetooth blocked (`bluetooth:off wlan:on`, cutting `VREG_WCN_3P3`
in `s2idle`), the afternoon sleep ran from `2026-12-27T13:06:12` to
`17:31:13` (`265 min` / `4 h 25 min`):

| Run | Setup | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (`7.3.4-12`, cam regs + `touchpad@40`) | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec | Option B (`VREG_WCN_3P3` off, BT blocked) | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |

Option B trimmed **`−2.2 mA` (`−5.3%`, `−37 mW` normalized)** beyond
Option A (`−9.6 mA` / `−19.9%` / `−162 mW` normalized vs `17–18 Dec`).
CXSD reached `99.97%`, DDR `99.98%`, device resume took `1.140 s`,
`book4-resume-check: ok`, with zero EC `-13`, zero CDSP crashes and
zero Wi-Fi SMMU faults.

That rules out the WCN7850 card as the main culprit behind the
remaining **`~0.54 W`** gap vs Windows (`0.11 W`). Promoted Option B
(`6bc0c8633b5e`) bundled with Target C (`8c0793e1d267`: `wcd938x.c`
disables `vdd-mic-bias` in system suspend so PM8550 `vreg_bob1`
`3.032 V` HPM can power off in `s2idle` even with radios ON) into
`linux-book4 7.3.4-13`. Remaining targets after `vreg_bob1`: `aosd=0%`
(`aoss_cxsd_only`), `icc_hold` UFS clocks / `INT_MAX` paths during
`s2idle`, and USB-C `HS-PHY not in L2`.

## Option A (camera regulators and touchpad) overnight sleep, 22–23 December

The Option A test boot (`/boot/EFI/Linux/test-standby-cam-el2.efi` from
`tools/power/standby-cam-test.sh`) replaced the four permanently-high
camera GPIO hogs (`96`, `99`, `221`, `225`) with chained `regulator-fixed`
nodes under `vreg_l7b_2p8` (`l7b → 225 → 221 → 99 → 96`) and declared
`vdd-supply` (`vreg_misc_3p3`), `vddl-supply` (`vreg_l15b_1p8`) and
`post-power-on-delay-ms = <150>` on `touchpad@40` (`2-0040`).

Pre- and post-nap `cam -c1 -C3` captured 3 frames (`40.31 / 41.60 fps`
pre-nap, `37.14 / 45.15 fps` post-nap) and returned `ov02c10` (`6-0036`)
to `suspended` with `vreg_l7b_2p8` and all four `VREG_CAM_*` rails
`disabled`. `VREG_MISC_3P3` was cleanly refcounted by both `2-0040-vdd`
and `0-005d-vdd` while awake.

The overnight run ran from `2026-12-22T21:21:41` to `2026-12-23T07:55:19`
(`633 min` / `10 h 33 min`, `100% → 84%`, `el2-sleep`, `bluetooth:on
wlan:on`):

| Night | Setup (`100%` start, radios on) | Duration | Charge lost | Mean current | Mean power | @ `16.86 V` | CX / APSS |
|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | 3 rails dropped (`7.3.4-11`) | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Option A (+cam regs + `touchpad@40`) | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |

Option A trimmed **`−1.3 mA` (`−3.2%`, `−22 mW` normalized)** beyond
`7.3.4-11` (`−30 mW` reported at implied `16.67 V`), bringing the
cumulative saving vs `17–18 Dec` to **`−7.4 mA` (`−15.4%`, `−125 mW`
normalized)**. CXSD and DDR each hit `100.0%`, resume took `1.145 s`,
`book4-resume-check: ok`, with **zero** `i2c_hid` errors (`0-005d` and
`2-0040` spotless across all 8 suspends in 22 h uptime), zero EC `-13`
and zero CDSP crashes. `icc_hold suspend_only=1` and `0 ms` memlat
intervals held clean throughout.

Promoted into `linux-book4 7.3.4-12` (`book4/7.3` `7cdfc8f8745f`).
Remaining standby gap vs Windows (`0.11 W`) is `~0.57 W`. Next targets:
`VREG_WCN_3P3` (`tlmm 214` → `wcn7850-pmu`, to measure Wi-Fi/BT standby
draw with radios off) and `vreg_bob1` (pinned in HPM by `wcd938x`
`vdd-mic-bias`).

## Standby rails overnight sleep, 21–22 December

The `[el2-nomisc]` test boot (`/boot/EFI/Linux/test-standby-rails-el2.efi`
from `tools/power/standby-rails-test.sh`) dropped `regulator-always-on`
from `VREG_MISC_3P3`, `vreg_l7b_2p8` and `vreg_l12b_1p2` on `7.3.4-book4 #10`.
Before sleep, `regulator_summary` confirmed `vreg_l12b_1p2` (`use=0`) and
`vreg_l7b_2p8` (`use=0`, unpinning `vreg_bob2` `use=1`), with
`VREG_MISC_3P3` at `use=1` (`0-005d-vdd`). A 2-minute battery nap hit
`cxsd 97.9%`; touchscreen (`/dev/input/event3`) and camera (`cam -c1 -C3`,
~40 fps then returned to `suspended`) both worked after wake.

The overnight run ran from `2026-12-21T22:20:21` to `2026-12-22T08:37:31`
(`617 min` / `10 h 17 min`, `100% → 85%`, `el2-sleep`, `bluetooth:on
wlan:on`):

| Night | Kernel / DT | Charge lost | Mean current | Estimated energy | Mean power | CX / APSS entries |
|---|---|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily (`7.3.4-book4`) | 548 mAh | 48.1 mA | 9.25 Wh | 0.811 W | 13 / 1 |
| 20–21 Dec | Test (`7.3.4-book4p`) | 604 mAh | 48.3 mA | 9.69 Wh | 0.775 W | 14 / 1 |
| 21–22 Dec | Test (`[el2-nomisc]`) | 432 mAh | 42.0 mA | 7.28 Wh | 0.708 W | 12 / 1 |

At the same `100%` starting state (`16.86 V` implied vs `16.87 V` on
17–18 Dec), dropping the three rails cut standby draw by **`−6.1 mA`
(`−12.7%`, `−103 mW`)**. CXSD and DDR each reached `100.0%`, with `12`
CX entries and `1` APSS entry. Device resume took `1.145 s`,
`book4-resume-check: ok`, with zero EC `-13`, zero CDSP crashes and zero
Wi-Fi SMMU faults. `icc_hold suspend_only=1` worked cleanly across 9
suspends (`ddr`/`llcc`/`ddr-qos` remained at `0 ms`).

Every `[el2-nomisc]` resume logged `i2c_hid_of 0-005d: failed to change
power setting.` / `i2c_hid_core_pm_resume returns -6` /
`i2c_hid_get_input: incomplete report` because `VREG_MISC_3P3` now
powers off in `s2idle` and `touchscreen@5d` lacked
`post-power-on-delay-ms`. All three rail drops (scoped via
`/delete-property/ regulator-always-on;` to
`x1e80100-samsung-galaxy-book4-edge-14.dts`, leaving 15"/16" untouched)
and `post-power-on-delay-ms = <200>;` on `touchscreen@5d` (matching
`i2c-hid-of-goodix`'s `10 + 180 ms` power-up delay) were promoted in
`linux-book4 7.3.4-11` (`book4/7.3` `42867d2fbc39`).

Remaining standby gap vs Windows (`0.11 W`) is `~0.60 W`. Next
candidates: the four permanently-high camera GPIO hogs (`96`, `99`,
`221`, `225`) in `x1e80100-samsung-galaxy-book4-edge-14.dts`,
`VREG_WCN_3P3` (`tlmm 214`, `regulator-always-on`, unreferenced by
`wcn7850-pmu`), and `vreg_bob1` `audio-codec-vdd-mic-bias`.

## Book4p overnight sleep, 20–21 December

The first overnight battery run on `7.3.4-book4p` ran from 20:42:12 to
09:12:26 (12 h 30 min 14 s). Both runs below used `el2-sleep`, Wi-Fi
and Bluetooth on, and three discharging readings. The logger corrects
charge loss for the first minute awake.

| Night | Kernel | Charge lost | Mean current | Estimated energy | Mean power | CX / APSS entries |
|---|---|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily | 548 mAh | 48.1 mA | 9.25 Wh | 0.811 W | 13 / 1 |
| 20–21 Dec | Test | 604 mAh | 48.3 mA | 9.69 Wh | 0.775 W | 14 / 1 |

The logger multiplies charge loss by the voltage at suspend. The reported
figures imply about 16.87 V on the daily run and 16.04 V on the test run.
The last awake samples before sleep showed 100% and 84% respectively.
The first available sample after the test was 62% at 09:15. The lower
starting voltage accounts for the 36 mW difference within rounding.
These nights show similar charge loss per hour and do not establish a
standby saving from disabling host polling.

CXSD and DDR each covered 99.995% of the test interval. AOSD stayed off.
Device resume took 1.141 s. The light sensor was released and reclaimed,
both DSPs were attached and the fingerprint and DSP check passed. The
usual USB and PCIe L2 warnings recurred. No EC `-13`, CDSP crash or
Wi-Fi translation fault appeared. Wi-Fi regained the same lease at
09:12:39, 13 seconds after suspend exit. A reason-7 deauthentication at
09:17:09 was followed by reassociation in the same second. No duplicate
address warning was logged through 09:29.

At 09:28:36–09:29:06 the CPUCP mailbox count held at 249. DDR, LLCC and
DDR-QoS still had 0 ms intervals, zero accounting time and zero transitions.

Follow-up validation on 21 December (see
[memlat-handoff.md](memlat-handoff.md#validation-and-promotion-21-december))
passed the `0 → 2 → 0 ms` `trans_stat` check (`1/0/0 ms` on resume,
`5009/5010/5011 ms` during `5.010 s` at `2 ms`, exact `0 ms` / `0` IRQs
after pause). QMP `ddr_stats` showed hardware DDR pinned at `100.00%`
`4224 MHz` (`CP 10`, `0` transitions) during both quiet idle and load.
`interconnect_summary` showed `icc-hold` (`tag 3`, `INT_MAX`) on `ebi`,
`qns_llcc`, `qns_gemnoc_sf`, `qnm_aggre1_noc` and `qhs_ufs_mem_cfg`; a
reversible A1/B/A2 reload with `index=1` (`cpu-ufs` only) cleared
`icc-hold` from `ebi`/`qns_llcc` (peak fell to `16,500,000` kB/s) but
left DDR at `100.00%` `4224 MHz` with no wattage drop (`A1 med 5.071 W`,
`B med 5.647 W`, `A2 med 5.049 W` at 22% brightness, VNC active; `10 s`
CPU4 copy `57.32 GB/s`, `0` mailbox IRQs). The remaining `4224 MHz`
awake floor is parked as a follow-up. `book4/7.3-memlat` (`4cc0784c85b8`)
was fast-forwarded onto `book4/7.3` and packaged as `linux-book4 7.3.4-9`.

Later on 21 December (see
[memlat-handoff.md](memlat-handoff.md#awake-4224-mhz-ddr-floor-root-causes-and-fixes-21-december)),
unloading `icc_hold` on `7.3.4-book4 #9` dropped `4224 MHz` from
`100.00%` to `4.89%` (`87.07%` at `2092 MHz` due to a stale
`3d00000.gpu` APSS boot vote of `8,171,875` kB/s). `icc_hold`
`suspend_only=1` passed a 2-min battery lid nap (`1.080 s` resume,
`~99.2%` CXSD/DDR, `book4-resume-check: ok`, all 14 `icc-hold` nodes
`0/0` after wake) and was wired into `book4-el2-sleep`; `a6xx_gmu.c`
fix `b87206c789c2` was packaged in `linux-book4 7.3.4-10`.

A follow-up A1/B/A2 runtime-PM check on `a600000.usb`/`a800000.usb`
(`7.3.4-book4 #10`, `28%` brightness) dropped DDR from `768 MHz`
(`88.3%`/`89.3%`) to `547 MHz` (`84.2%`, `0` mailbox IRQs) with both
controllers runtime-suspended (`30.1 s` each), but showed no watt win
(`B med 4.592 W` at `GPU 10.85%` vs `A2 med 4.419 W` at `GPU 6.66%`) and
logged `port-1 HS-PHY not in L2`, so `power/control=on` stays. The
settled A1/A2 baselines confirm `7.3.4-book4 #10` draws `med 4.42–4.53 W`
(`min 4.12 W`) at `28%` brightness. For standby isolation, live
`regulator_summary` confirmed `vreg_l12b_1p2` (`use=1 open=0`),
`vreg_l7b_2p8` (`use=1 open=2`, both `6-0036` camera supplies `0`,
pinning `vreg_bob2` `fast`) and `VREG_MISC_3P3` (`use=2 open=1`,
`0-005d-vdd`) are held only by `regulator-always-on`; staged reversible
Limine helper `tools/power/standby-rails-test.sh` to drop those three
properties for a nap check and overnight sleep.

## December 17 diagnostic audit

### Overnight baseline after ambient-light fix, 17–18 December

The first clean overnight battery sleep on `7.3.4-book4` (`el2-sleep`,
both radios on) after the suspend-aware `book4-sensors r745.375343f-1`
update ran from `2026-12-17T21:37:47` to `09:01:54` (`684 min`,
`548 mAh` / `9.25 Wh`, `Discharging/Discharging/Discharging`). It logged
`aosd 0.0%`, `cxsd 100.0%`, `ddr 100.0%`, **13 CX entries**, **1 APSS
entry**, `1.142 s` device resume, `book4-resume-check: ok`, zero EC `−13`
errors, zero CDSP crashes, and **`0.811 W`**.

Eliminating ~41,000–47,000/night 1 Hz CX cycles left standby draw
unchanged against the earlier `7.3.4-book4` baseline (`0.806 W` on
26 Nov, `0.808 W` on 1 Dec), confirming the ~0.81 W floor is static
board/rail power rather than sensor wakes. A clean 18 December daytime
sleep (`11:32`, `143 min`, `bluetooth:on wlan:on`) likewise hit `100.0%`
CXSD/DDR with `4` CX entries and `1` APSS entry at `0.868 W`.

### Radios-off overnight sleep, 18–19 December

With `rfkill block all` (`bluetooth:off wlan:off`) on the same unmodified
`7.3.4-book4` `el2-sleep` boot, the overnight run from `2026-12-18T23:29:39`
to `08:31:02` (`541 min`, `544 mAh` / `8.71 Wh`, `75% → 56%`,
`Discharging/Discharging/Discharging`) logged `aosd 0.0%`, `cxsd 100.0%`,
`ddr 100.0%`, **12 CX entries** (~1/hour on the AOP clock), **1 APSS
entry**, `1.090 s` device resume, `book4-resume-check: ok`, zero EC `−13`
errors, zero CDSP crashes, and **`0.965 W`**.

Soft-blocking both radios gave no reduction (`0.965 W` vs `0.811 W`
radios-on baseline; the `+0.15 W` difference may reflect fuel-gauge
settling after stopping a 22 W charge at 75% vs starting settled at 100%).
Even with `wlan:off`, `1c08000.pcie` still timed out entering L2 and
reloaded `ath12k` firmware on wake, `a600000`/`a800000.usb` still logged
`HS-PHY not in L2`, and `VREG_WCN_3P3` stays `regulator-always-on` with
dummy `wcn7850-pmu` supplies. Next standby isolation targets the always-on
DT rails (`VREG_MISC_3P3`, `VREG_WCN_3P3`, camera `vreg_l7b_2p8` /
`vreg_bob2`, and USB-C `HS-PHY not in L2`).

Use `python3 tools/power/book4-log-audit.py` for all saved Book4 live logs,
or pass one or more boot logs as arguments. The tool reads local files only
and prints counts and timings. It assumes the Book4 interface and PCI address.
For each Wi-Fi fault it considers the most recent disconnect in the previous
second and resets the match at suspend boundaries. Reports are delayed, so
the sleep summary counts only completed, reported sleeps of at least three
logged minutes. Short attempts, failures without reports and overwritten
reports are outside this sample. The live logs use monotonic time. Do not
derive sleep duration from their timestamp differences.

### Failed collapse and EC timing

11 saved boot logs through 17 December 10:06, 33 qualifying reports:

| CX and DDR | Reports | CDSP crash logged earlier in boot or during entry | EC event read -13 | PCIe and both USB-C L2 warnings |
|---|---:|---:|---:|---:|
| Both zero | 7 | 6 | 7 | 7 |
| Both ≥90% | 26 | 0 | 1 | 26 |

Use `python3 tools/power/book4-log-audit.py --sleep-boot el2-sleep` to
isolate the daily configuration. The filter matches the full report tag
and leaves Wi-Fi and total suspend entry counts unchanged. On this setup
6/6 zero-residency sleeps had EC errors versus 0/24 high-residency sleeps.
Five of those six followed CDSP crashes. The other three reports came from
`el2-mods` (one zero with errors, one high without) and `el2-mods+hpdc`
(the 685-minute high-residency sleep with errors). The errors occur on
resume, so this association cannot establish why collapse failed earlier.

Several reports share a boot and failure state. Six of seven zero reports
came from just three boots with a CDSP crash. The 16 December 13:33 failure
was the exception. Both DSPs are attached now. Never stop them to test this.

In all eight EC error cases, PCIe link retraining was logged before the
errors and the resume devices summary followed them. The 685-minute
99.5% CX sleep on 1 December also showed the errors. Investigate an IRQ
arriving before runtime PM is available on resume separately from the
original loss of collapse. In kernel `88130f540f67`, `galaxybook_ec_irq_thread`
first reads events at 5-0062 (b94000), then falls back to the battery
interface at 4-0064 (b80000) on failure. GENI reports -EACCES from
`pm_runtime_get_sync` on both. The EC has no suspend callback and a
threaded interrupt. The event adapter is separate from the EC's parent.
Before changing ordering, trace the EC handler and both adapters' PM
callbacks around resume, including one healthy run. Preserve pending
events and charger handling.

### EC interrupt ordering on resume

**Healthy control, 17 December 10:01–10:04.** The trace retained 872/872
events. Both GENI noirq callbacks succeeded. Early resume took 528.487 ms
system-wide. The first observed controller runtime resume after sleep
started 3.790 ms after that phase ended, on b80000 with disable depth zero.
The EC's driver resume began 3.852 ms after the phase ended and succeeded.
All 191 bus 4 transfers across the trace returned their requested message
counts. IRQ 249 never fired, there were no bus 5 reads and no −13 returns.
This confirms normal battery access. The suspected interrupt path was
untested. The phase duration does not measure either controller's individual
runtime PM disable interval.

The lid woke the system (IRQ 133, GPIO 92). The same brightness process
released and reclaimed the sensor. CX and DDR reached 98.2% with two CX
entries and one APSS entry, both radios on. Discard the −2.37 W estimate
from this short run. Keep the next overnight measurement untraced.

On the 14-inch system, IRQ 249 is the EC's threaded, non-wake interrupt
(msmgpio 66, edge, action 4-0064). Its number can change. The battery
client is a child of b80000.i2c. The event client is a dummy on b94000.i2c
and the live EC supplier links cover pinctrl and the two PD controllers
only. In all eight errors across 11 boot logs the same sequence occurred
after PCIe link up and before suspend exit. On 16 December at 13:33 the
kernel journal's `_SOURCE_MONOTONIC_TIMESTAMP` gives these offsets:

| Offset from first error | Message |
|---:|---|
| 0 µs | b94000 failed to turn on SE resources, −13 |
| 20 µs | EC event read failed, −13 |
| 27 µs | b80000 failed to turn on SE resources, −13 |
| 33 µs | EC battery read failed, −13 |

Kernel `88130f540f67` allows a pending interrupt to run between two steps:

1. In `drivers/i2c/busses/i2c-qcom-geni.c`, `geni_i2c_resume_noirq()`
   undoes the driver's nested runtime PM disable and marks the adapter
   resumed. After all noirq callbacks, `dpm_resume_noirq()` in
   `drivers/base/power/main.c` restores device interrupts.
2. The PM core's own disable from late suspend remains until each
   `device_resume_early()` calls `pm_runtime_enable()`. In that window
   `geni_i2c_xfer()` can see −EACCES from `pm_runtime_get_sync()` if the
   controller was runtime suspended. See `rpm_resume()` in
   `drivers/base/power/runtime.c`. The inverse window exists on entry.

The short error sequence fits an immediate PM rejection. The journal
doesn't establish the handler's timing against those phases. Adding a
supplier link alone would still allow IRQ delivery before early resume.

For one diagnostic sleep, save work, unplug and run as the normal user:

```sh
bash tools/power/ec-resume-trace.sh
```

Wait for the prompt, close the lid for 3–5 minutes, then stay unplugged
for a minute after opening it. `--check` only checks the board, IRQ, sleep
mode and battery. The full command uses sudo for a temporary tracefs
instance, waits up to two awake minutes for a normal lid sleep and removes
the instance on exit. It leaves the global buffer alone. Read requests
and results contain no I²C payloads. Keep the private trace in
`~/src/book4-acpi/linux-state/ec-resume-*.trace` (or under
`$BOOK4_POWER_OUT/linux-state`). Use a separate untraced overnight run
for energy measurement.

Look for the EC IRQ thread's read at 5-0062, then `rpm_resume` with
positive `dep-` and `rpm_return_int` with `ret=-13` on b94000. Check for
the fallback on b80000 in the same thread. A primary IRQ alone cannot
date the threaded read. Compare against a healthy trace and the delayed
`book4-sleep` report. A run without an EC event is inconclusive.
If confirmed, test masking and synchronizing only the EC IRQ in regular
suspend and re-enabling it in regular resume after both controllers are
available. Verify pending edge delivery, hotkeys, battery refresh, charger
handling and aborted suspend. Leave the separate PD wake IRQs alone.

### Wi-Fi fault correlation

All 64 Wi-Fi SMMU translation faults in those logs followed a connection
transition by 29.7–151.5 ms. On the current boot:

| Kernel transition | Transitions | With faults | Faults |
|---|---:|---:|---:|
| Change to another AP | 80 | 8 | 12 |
| Reason 7 deauthentication | 124 | 6 | 15 |
| Local deauthentication | 28 | 2 | 2 |

Only the two local cases immediately preceded system suspend. Neither
coincided with the zero-CX failure. The 124 reason-7 events were followed
by authentication to the same AP within one second. 119 came from one AP
in the same 11-second window of a repeating ten-minute cycle. The other
five had a different phase on a second AP. Check AP logs for periodic
station expiry, rekey or steering events before changing network settings.
Across 79 matching screen-on battery minutes at constant reported brightness,
mean draw in the event minute minus the average of its two neighbors was
−0.10 W (SD 0.54 W). This observational comparison shows no clear positive
wattage penalty and cannot resolve individual short bursts.

The installed kernel includes `b706fb4e580b` and the single-command QoS
flush in `drivers/net/wireless/ath/ath12k/wifi7/dp_rx.c`. Of 64 logged
fault addresses, 62 were at 0x100 and two at 0x180 modulo 2048. This
resembles the [upstream REO cache flush report and review](https://lore-kernel.gnuweeb.org/linux-wireless/265ee3ce-b953-4cef-a34e-c2f51a86ec26%40oss.qualcomm.com/T/)
on QCN9274. Address alignment alone cannot identify the original allocation
on this WCN7850. Compare fault counts per connection transition on a
separate test kernel with a reviewed fix. Keep IOMMU protection enabled.
Do not unload the live Wi-Fi driver or remove the PCI endpoint.

### Board power paths on the 14-inch Book4

17 December, kernel `88130f540f67`, daily EL2. The evidence below combines
the running DT and driver links, the installed sleep hook, kernel source
and 99 firmware recipes decoded from the local DSDT. The recipes describe
requested states. They cannot establish the measured voltage or current
of a rail during Windows or Linux suspend.

`python3 tools/power/book4-log-audit.py --sleep-boot el2-sleep` now checks
two sequences in the saved logs. All 24 high-residency and all six
zero-residency reports through 10:06 had **both** sequences:

1. PCIe 1c08000 logged link up, then ath12k printed the firmware version
   for 0004:01:00.0 before kernel suspend exit.
2. The fingerprint xHCI bus deregistered within two seconds before kernel
   suspend entry. The Egis reader re-enumerated on 1-1 after suspend exit
   and before the delayed report.

These are checks for the current board and log format. A missing marker
needs investigation if the bus numbering, driver messages or hooks change.
Neither sequence measures leakage.

#### Wi-Fi and Bluetooth

Keep the first overnight run unchanged. Compare with both radios blocked
on the second night and restored on the third. If a repeatable reduction
appears, isolate Bluetooth first, then Wi-Fi, with the other radio on.
The two functions share a package but follow different suspend paths.

- Both PCI devices on domain 0004 currently have wake disabled. The L2
  timeout confirms that the DesignWare host passed the D3cold eligibility
  check on these sleeps. With wake still disabled at that check, the
  host should leave `skip_pwrctrl_off` clear. Qualcomm host teardown then
  calls `pci_pwrctrl_power_off_devices()` despite the timeout. The bound
  `pci-pwrctrl-pwrseq` driver drops the WLAN target, which should lower
  GPIO 117 on its last reference. This is a source-based prediction.
  An awake wake setting cannot prove what was armed at suspend.
  See `drivers/pci/controller/pci-host-common.c`, the DesignWare
  `pcie-designware-host.c` and `pcie-qcom.c`, and the
  [Qualcomm D3cold patch](https://patchew.org/linux/20260429-d3cold-v5-0-89e9735b9df6%40oss.qualcomm.com/20260429-d3cold-v5-5-89e9735b9df6%40oss.qualcomm.com/).
- Bluetooth on serial0-0 also links to the WCN PMU. In
  `drivers/bluetooth/hci_qca.c`, ordinary `qca_suspend()` handles
  in-band sleep. Blocking a configured, running controller goes through
  `hci_rfkill_set_block()` in `net/bluetooth/hci_core.c`. Its power-off
  path can call `qca_hci_shutdown()` and release the Bluetooth target on
  GPIO 116. The logged rfkill state alone cannot confirm the pin level.
- The fixed GPIO 214 rail `VREG_WCN_3P3` remains always-on in the DT.
  The local `qcom,qca6390-pmu.yaml` binding requires six WCN7850 inputs
  (vdd, vddio, vddaon, vdddig, vddrfa1p2 and vddrfa1p8).
  `drivers/power/sequencing/pwrseq-qcom-wcn.c` also requests vddio1p2.
  All seven use dummy regulators in this boot's log. The
  [Book4 Edge v9 DT proposal](https://lkml.iu.edu/hypermail/linux/kernel/2611.2/21333.html)
  has the same missing inputs and always-on switch. The 15-inch DTS
  supplies six inputs, but its converter wiring is unverified on this
  board. A flat radio comparison would leave the fixed supply unresolved.

#### Fingerprint and USB-C

The reader is USB device 1c7a:05a1 on `a200000.usb`. Its PHY at 88e0000
uses the NXP PTN3222 repeater at I²C 5-004f. The 0x43 node is disabled.
The pre-sleep unbind in `userspace/standby/book4-resume-check` removes
DWC3. Follow `dwc3_core_remove()` through `dwc3_core_exit()` and
`snps_eusb2_hsphy_exit()` to `ptn3222_exit()`. On final PHY exit the
driver asserts active-low reset on GPIO 184 and releases L13B and L4B.
The [NXP PTN3222 family data sheet](https://www.nxp.com/docs/en/data-sheet/PTN3222_CUK.pdf#page=5)
describes the reset polarity. The exact package suffix is unverified.
The driver's 11 and 55 mA initial loads are regulator requests, not
observed current. The only enabled DT consumer of each rail is the repeater.

The firmware's `\_SB.USB4` maps to **0x0a200000** in the DSDT. Its D3
recipe drops L13B and L4B. The similarly named USB3 recipe retains them,
so match by base address. L3E is shared with both the UFS and PCIe PHYs.
Leave all UFS safeguards intact. The reader removal and return make
the repeater a lower priority, though they do not prove rail shutdown.

The two HS-PHY warnings come from **a600000 and a800000**, the external
USB-C paths. Both were in device role when inspected. In that active
role the DWC3 core exits the PHYs before the Qualcomm wrapper reads the
L2 event bit. The QMP combo driver releases common resources only when
its final user exits. If revisiting USB, check the last PHY reference
and regulator disable results on a separate short diagnostic sleep.

#### Touchscreen and camera

The live Goodix 27c6:0123 touchscreen at 0-005d has no wakeup attribute
and is the only declared consumer of `VREG_MISC_3P3`. Its ID has no
skip-sleep quirk. `i2c_hid_core_suspend()` requests HID sleep and the
OF driver drops the supply vote. The always-on constraint keeps the rail
enabled. The DSDT's 0x5d path is `STSP` (SBF3). Its TSPR power resource
only updates a status variable. The separate TSC1 recipe for GPIOs 48
and 51 cannot be assigned to this touchscreen from the available evidence.

If radio tests are flat, the touchscreen is a better isolated experiment
than cutting shared supplies. The old `el2-dt-test.sh nomisc` targets
GRUB and /dev/sda4. **Do not run it on the current Limine layout.**
Any future test needs a separate reversible boot entry. Check touch,
keyboard wake, touchpad and lid resume first. The live touchscreen DT
specifies neither a reset GPIO nor a post-power-on delay.

The runtime-suspended OV02C10 driver asserts reset and releases its three
supply votes. L7B and L10B remain always-on, and the four GPIO hogs stay
outside driver control. The [camera evidence](camera.md) records a
Windows off sequence lowering 96 before 99. The firmware also lists L10B
for SAR sensors. Establish the 14-inch wiring before changing these lines,
and keep the privacy LED independent.

### Awake CPU and mailbox activity

On 17 December, three consecutive one-minute samples were aligned to
`book4-drain` from 11:52 to 11:55. All had the display on at 26%, keyboard
light off, Wi-Fi up and the battery discharging. These are active-use
samples. They cannot establish the cause of the 5–7 W light-use baseline.

| Minute ending | Battery W | CPU busy, all cores | Chrome scope, one core | GPU busy | GPU runtime-active | CPUCP IRQ/s | Context switches/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11:53 | 8.32 | 5.79% | 28.18% | 6% | 100% | 1170 | 11669 |
| 11:54 | 9.18 | 5.80% | 28.06% | 6% | 100% | 1152 | 11944 |
| 11:55 | 8.35 | 5.51% | 22.06% | 6% | 91.4% | 1081 | 10633 |

CPU time came from /proc/stat and cgroup v2 cpu.stat deltas. The Hyprland
session service used 11–14% of one core. The brightness service used about
0.08% of one core. A service can contain child processes. Neither CPU
time nor interrupt rates assign watts to a program. GPU runtime-active
time includes idle time before autosuspend (66 ms delay here).

Per-core retention averaged 83–85% across cores 0–3, 75–77% on 4–7
and 82–84% on 8–11. The first group averaged 0.95–1.21 ms per retention
entry and about 70–75% of its entries fell short of the 600 µs target.
These are per-core counters. They cannot establish CL4 or CL5 residency.
The live DT defines both states on all three clusters.

The 11:56–11:57 follow-up separated the first four cores. All 1,253
mailbox interrupts/s went to CPU0. Its retention entries averaged 360 µs,
with 86.85% below target. Cores 1–3 averaged 2,634–2,844 µs, with
33.79–34.75% below target. Other interrupts also run on CPU0. This makes
CPU0 a useful comparison point without attributing every exit to CPUCP.

#### Quiet desktop control, 17 December 12:06–12:08

The two discharging minutes ending at 12:07 and 12:08 averaged 5.68 and
5.67 W respectively (about **5.68 W** together). Both had the display on
at 26%, keyboard backlight off and Wi-Fi up. Across 120 s, CPU busy was
1.74% of 12 cores. Chrome used 5.25% of one core with 297 voluntary
switches/s. Quickshell used 0.63% of a core with 67/s. Neither count
measures hardware wakeups. The GPU was runtime-active 40.7% of the time
with just 1% and 0% rounded busy in the corresponding minute logs.

| Domain | CL4 time | CL5 time | CL5 entries | Mean CL5 interval | CL5 entries short of target |
|---|---:|---:|---:|---:|---:|
| Cores 0–3 | 18.08% | 61.53% | 30,207 | 2.44 ms | 27,973 (92.6%) |
| Cores 4–7 | 21.11% | 51.99% | 10,028 | 6.22 ms | 7,161 (71.4%) |
| Cores 8–11 | 22.98% | 54.21% | 9,267 | 7.02 ms | 6,200 (66.9%) |

The averages divide reported state time by entries. In
`drivers/pmdomain/core.c`, `genpd_reflect_residency()` counts an
`above` event when elapsed time falls short of entry latency plus
minimum residency. For CL5 the DT specifies 2 + 7 ms. The kernel can
adjust latency. Short entries do not quantify wasted energy. SS1 reached
17.25%. Zero runtime DRIPS entries are expected because the live DT marks
domain-sleep-0 `system-sleep-only`. Preserve that restriction.

The mailbox still delivered 460.7 IRQ/s to CPU0, whose mean retention
interval was 1.28 ms versus 13.16–18.18 ms on cores 1–3. The first
cluster is reaching CL5 frequently but in shorter stretches. To test
whether host polling contributes, compare CPU0, CL5, SS1 and battery
watts separately in a dedicated awake run. Hold Chrome content,
brightness, radios and the 4 ms firmware sample period fixed.

#### Memory frequency monitoring

The CPUCP interrupt (134 this boot) services SCMI on CPU0. The installed
Hamoa driver configures a 4 ms firmware sample period. Linux separately
tracks the resulting votes using three deferrable 2 ms devfreq timers.
The [Qualcomm driver description](https://lkml.iu.edu/hypermail/linux/kernel/2607.3/00226.html)
and local patches 0034–0035 in `tools/kernel/sleep-backport/` distinguish
firmware control from host monitoring. In kernel `88130f540f67`:

- `drivers/devfreq/governor_remote.c` starts the monitor. The
  `TRACK_REMOTE` path in `devfreq.c` updates statistics and notifiers
  without setting the hardware frequency.
- In `scmi-qcom-memlat-devfreq.c`, each `get_cur_freq` loops over
  four DDR, three LLCC or three DDR-QoS monitors, issuing one SCMI
  GET_PARAM per monitor. The three workers need not run together.
- Two separate checks of 15 reads per bus and attribute found median
  mailbox IRQ deltas of 4/3/3 around `cur_freq` and 0/0/0 around
  `polling_interval`. Other clients can interrupt in the same window.
  The 2 ms setting alone cannot predict the total. Deferrable work can
  wait for a busy CPU and requeues after the read completes.

The short test below isolates a large interrupt effect in this workload.
The longer run provides a preliminary power estimate. Keep the firmware algorithm, CPU governor
and display fixed. Do not unload memlat or change polling during suspend
tests.

#### Awake memory polling comparison

Run from the desktop as the logged-in user. Start on battery with the lid
open, lighting steady, a static desktop and no changes to apps or radios.
Stay nearby as automatic screen lock is inhibited for the run.

For a three-minute check of interrupt rate and idle residency, run

```sh
python3 tools/power/memlat-test.py --quick
```

Each phase settles for 5 seconds and measures for 55 seconds. This skips
the battery logger and watt calculation. Compare B with both controls.
Look for lower CPU0 mailbox IRQ/s, longer CPU0 retention and longer cluster
0 CL5 entries in B, followed by a return toward A1 in A2. Check CPU and
GPU activity for workload changes before attributing a difference to polling.

For a watt comparison, keep conditions stable for a full logger minute
before launch with the normal `book4-drain` service active, then run

```sh
python3 tools/power/memlat-test.py --pause-autobrightness
```

Without `--pause-autobrightness`, watt runs now refuse to start if
`book4-autobrightness.service` is active so brightness cannot drift mid-run.
Pass `--interval 0` (or `10`–`1000`, default `100`) to test stopping the
periodic devfreq worker during phase B (`2 / 0 / 2 ms`; `cur_freq` stays live on
demand and `trans_stat` pauses until 2 ms is restored).

With `--check` only read the unprivileged controls, counters and recent
telemetry. Both modes request sudo and an Omarchy ScreenSaver inhibitor
bound to a private D-Bus connection. Allow about 19 minutes for the watt test. Each phase
settles for 22–82 seconds before five full minutes synchronized to the logger.
A1 uses the existing 2 ms setting. B changes only the three deferrable
remote devfreq monitoring intervals to the `--interval` value (100 ms by default).
A2 starts after restoration to 2 ms. Host transition statistics can miss short
votes in B.

The isolated Python helper reads the four genpd tables. It checks the board,
governors, timers and original values, serializes concurrent runs with flock,
and verifies each write. It restores all three on leaving B, including partial
failure, pipe closure, Ctrl-C or a helper alarm (90 seconds in quick mode, 420 seconds otherwise). Forced termination
of the privileged helper itself (SIGKILL) can bypass cleanup. If interrupted
check all three before any sleep measurement. Reboot if they have not returned
to 2 ms.

```sh
cat /sys/class/devfreq/{ddr,llcc,ddr-qos}/polling_interval
```

The watt report uses the logger's end timestamps, battery current × voltage and
endpoint counter deltas. Brightness drift suppresses the watt comparison
while preserving the counter results. Changes in logged Wi-Fi, keyboard
light, display state or discharge status invalidate the run. Radio blocks and
panel state are also checked at endpoints. Brief changes between samples
can escape detection. Discard visibly disturbed runs. Compare B with both
controls and their spread. A negative watt difference means lower measured
draw in B. Repeat and check performance before considering a default change.
Run `python3 -B tools/power/test_memlat.py` for unprivileged fixture tests.

#### Quick memory polling result, 17 December

The user ran `memlat-test.py --quick` on battery at 24% brightness.
The 55-second windows started at 14:03:52, 14:04:53 and 14:05:53.
The script verified 2 ms on restoration. A separate read at 14:07
confirmed 2 ms for DDR, LLCC and DDR-QoS.

| Metric | A1 2 ms | B 100 ms | A2 2 ms |
|---|---:|---:|---:|
| CPU0 mailbox IRQ/s | 440.56 | 62.00 | 468.56 |
| CPU0 mean retention (ms) | 1.47 | 3.05 | 1.59 |
| CPU busy across 12 cores (%) | 1.42 | 1.18 | 1.40 |
| GPU runtime-active (%) | 11.45 | 11.53 | 11.31 |
| Cluster 0 CL5 (%) | 74.38 | 77.40 | 74.37 |
| Cluster 0 mean CL5 entry (ms) | 2.43 | 6.04 | 2.57 |
| Cluster 1 CL5 (%) | 68.61 | 73.14 | 67.15 |
| Cluster 2 CL5 (%) | 67.46 | 75.31 | 67.92 |
| System SS1 (%) | 33.01 | 48.42 | 33.01 |

Compared with the mean of the controls, B removed 392.56 mailbox IRQ/s
(86.4%), nearly doubled CPU0's mean retention interval and added 15.41
percentage points of SS1. All three clusters spent more time in CL5.
The reversal in A2 and similar GPU activity support a polling effect.
This one run tests the three monitors together. Interrupts cannot be
converted directly into wakeups or energy savings.

No full logger minute fit inside any sampled phase. In particular, the
minute ending 14:05 crossed into B and the one ending 14:06 included
restoration. Use the longer aligned run for watts. Check performance and
the effect of coarser transition accounting before changing any default.

#### Five-minute memory polling result, 17 December

The user ran `python3 tools/power/memlat-test.py` on battery. The three
five-minute windows began at 14:10, 14:16 and 14:22 local time. Each
logger row describes the minute ending at its timestamp. The 15 rows
in `~/.local/state/book4-drain/drain-2026-12.csv` all show discharge,
screen on, keyboard backlight off and Wi-Fi up. The script verified
restoration and a separate read at 14:27 confirmed 2 ms on all three buses.

| Metric | A1 2 ms | B 100 ms | A2 2 ms |
|---|---:|---:|---:|
| Mean battery power (W) | 5.424 | 5.204 | 5.456 |
| Brightness at minute ends (%) | 24 × 5 | 24 × 5 | 24, 21, 21, 21, 21 |
| CPU0 mailbox IRQ/s | 446.12 | 60.69 | 429.33 |
| CPU0 mean retention (ms) | 1.52 | 3.35 | 1.63 |
| CPU busy across 12 cores (%) | 1.38 | 1.13 | 1.39 |
| GPU runtime-active (%) | 11.68 | 7.85 | 7.37 |
| Cluster 0 CL5 (%) | 74.55 | 78.04 | 75.11 |
| Cluster 0 mean CL5 entry (ms) | 2.47 | 6.61 | 2.78 |
| Cluster 1 CL5 (%) | 66.85 | 74.57 | 68.20 |
| Cluster 2 CL5 (%) | 69.35 | 76.34 | 69.44 |
| System SS1 (%) | 33.09 | 48.12 | 34.79 |

B reduced CPU0 mailbox IRQ/s by 86.1% against the two controls, close to
the quick run's 86.4%. Mean CPU0 retention more than doubled and SS1 rose
14.18 percentage points. Both reversed in A2 even as GPU runtime-active
time remained close to B. The three monitors changed together.

At the same logged brightness, B averaged 0.220 W (4.1%) below A1.
The difference between their minute medians was 0.14 W. These are
descriptive comparisons from one run. GPU runtime-active time also fell
from A1 to B. The first lower brightness reading was at 14:24, so only
the first A2 minute ended at 24%. The exact time of the change is unknown.
The script correctly withheld the combined watt comparison. Repeat with
steady lighting and similar desktop activity before attributing a watt
saving to polling. Test performance and transition reporting separately.

#### Zero-polling quick and five-minute results, 18 December

On battery at 78% capacity, the user ran `memlat-test.py --quick --interval 0`
(`2 / 0 / 2 ms`, 55-second windows from `09:09:38`, `09:10:38`, `09:11:38`)
and then the 19-minute fixed-brightness run `memlat-test.py --pause-autobrightness --interval 0`
(five-minute windows from `09:15:00`, `09:21:00`, `09:27:00`, locked at
`30%` brightness across all 15 minutes). Both runs verified restoration to
`2 ms` on DDR, LLCC and DDR-QoS afterwards.

| Metric | Quick A1 (`2 ms`) | Quick B (`0 ms`) | Quick A2 (`2 ms`) | 5-min A1 (`2 ms`) | 5-min B (`0 ms`) | 5-min A2 (`2 ms`) |
|---|---:|---:|---:|---:|---:|---:|
| Mean battery power (W) | — | — | — | 5.81 | **5.25** | 5.44 |
| Median battery power (W) | — | — | — | 5.81 | **5.17** | 5.44 |
| Floor `w_min` mean (W) | — | — | — | 4.87 | **4.69** | 4.77 |
| Brightness (%) | 27 | — | — | 30 × 5 | 30 × 5 | 30 × 5 |
| CPU0 mailbox IRQ/s | 441.18 | **0.00** | 459.73 | 465.90 | **0.00** | 423.00 |
| CPU0 mean retention (ms) | 1.43 | **2.74** | 1.36 | 1.37 | **3.20** | 1.46 |
| CPU busy across 12 cores (%) | 1.36 | **1.18** | 1.53 | 1.62 | **1.16** | 1.36 |
| GPU runtime-active (%) | 36.06 | 35.42 | 33.20 | 37.57 | 33.95 | 31.99 |
| Cluster 0 CL5 (%) | 69.13 | 72.83 | 70.80 | 69.45 | 73.09 | 73.41 |
| Cluster 0 mean CL5 entry (ms) | 2.50 | **5.09** | 2.44 | 2.41 | **6.30** | 2.54 |
| Cluster 1 CL5 (%) | 58.76 | **68.79** | 57.91 | 57.91 | **67.76** | 62.16 |
| Cluster 2 CL5 (%) | 60.98 | **69.55** | 62.24 | 61.99 | **70.68** | 65.30 |
| System SS1 (%) | 27.54 | **39.42** | 25.56 | 25.99 | **40.00** | 29.08 |

Per-minute `w_avg` in the 5-minute run (`drain-2026-12.csv`):
- A1 (`09:16–09:20`): `5.53 5.94 5.81 5.70 6.06`
- B (`09:22–09:26`): `5.17 5.05 5.38 5.48 5.16`
- A2 (`09:28–09:32`): `5.53 5.32 5.68 5.44 5.22`

Setting `polling_interval = 0` eliminated 100% of CPU0 `apss_cpucp_mbox`
IRQs (`0.00 /s` in both runs), confirming that all `~61/s` remaining at
`100 ms` were still `scmi-qcom-memlat-devfreq` polling. Against `mean(A)`
the power difference is `−0.37 W` (`−6.7%`); against the quieter A2 alone
(which had slightly *lower* `GPU_pct` than B), B is still `−0.19 W` mean
(`−0.27 W` median), consistent with the `−0.22 W` seen at `100 ms` and
pointing to ~0.20–0.30 W idle savings.

#### Loaded memory-bandwidth verification at 0 ms, 18 December

Using `tools/power/memlat-load-check.py` (64 MiB `bytearray` copy loop,
4 s silent timed pass followed by 1 s on-demand `cur_freq` probing), all four
controlled and cold-start A/B/A runs scaled cleanly to peak DDR/LLCC/DDR-QoS
with zero throughput loss at `0 ms` or `100 ms`:

| Run | A1 (`2 ms`) GB/s | B GB/s | A2 (`2 ms`) GB/s | B IRQ/s | B first→peak DDR / LLCC / QoS |
|---|---:|---:|---:|---:|---|
| `--interval 0 --cpu 4` | 53.83 | **53.63** | 53.44 | 0.0 | `4224→4224` / `1066→1066` / `100→100` |
| `--interval 0 --cpu 0` | 49.29 | **49.68** | 49.89 | 0.0 | `4224→4224` / `1066→1066` / `100→100` |
| `--interval 100 --cpu 4` | 52.92 | **52.79** | 53.04 | 54.0 | `4224→4224` / `1066→1066` / `100→100` |
| `--interval 0 --idle-before 2` | 51.12 | **54.33** | 53.78 | 0.0 | `4224→4224` / `1066→1066` / `100→100` |

In the `--idle-before 2` cold-idle start, phase B ramped straight from idle
to `4224 / 1066 / 100` across all four slices (`54.21, 54.47, 54.23, 54.41 GB/s`)
with `0.0 IRQ/s`. An earlier unpinned run saw a transient `19.59 GB/s` dip in B
(and a `2 ms` `--check` smoke run also saw a `21.69 GB/s` transient dip at
`547 MHz` DDR), which did not recur across any of the four controlled or
cold-start runs; CPUCP autonomous DDR/LLCC scaling works cleanly from cold idle
with `polling_interval = 0`.

#### Who consumes memory polling on this Book4?

17 December, running 7.3.4-book4, local Linux tree `88130f540f67`.
The installed build config matches the local config byte for byte.
`CONFIG_HZ=1000`. Both the remote governor and SCMI memlat are loaded
modules. The source paths below refer to that tree and the Book4 backports.

- **Scaling.** In `drivers/devfreq/scmi-qcom-memlat-devfreq.c`,
  `scmi_qcom_memlat_configure_events()` configures and starts CPUCP before
  registering the three devfreq devices. The host samples the maximum
  reported monitor vote per bus. DDR-QoS uses synthetic keys 1 and 100.
  The driver removal path sends STOP_TIMER. Keep the driver loaded.
  [Qualcomm's explanation](https://lists.infradead.org/pipermail/linux-arm-kernel/2026-July/1150721.html)
  and the [RFC driver](https://lists.openwall.net/linux-kernel/2026/07/24/467)
  agree with the installed implementation.
- **Consumers.** In this tree the sole in-tree transition-notifier registrant
  outside devfreq core is `drivers/devfreq/governor_passive.c`. All five
  live devfreq instances use either remote (three memory buses) or
  simple_ondemand (GPU and UFS). The passive module is absent. The only
  devfreq cooling device is the GPU. DTPM is compiled in but its devfreq
  lookup requires an OF node. These three faux parents have none and
  `/sys/class/powercap` is empty. The local drain logger and desktop
  hardware probe showed no dependency on these memory transition tables.
  This does not exclude external clients, trace subscribers or modules.
- **Accounting.** `governor_remote.c` reads votes. The TRACK_REMOTE branch
  in `drivers/devfreq/devfreq.c` sends transition notifications and updates
  tracing, `previous_freq` and sampled time in state. `cur_freq_show()`
  can request a fresh vote without a periodic worker. `target_freq` returns
  EINVAL as expected. The debugfs devfreq summary reads the cached value.
  The installed Qualcomm protocol exposes no memlat change notification
  or history stream that would recover missed transitions.
- **Zero interval.** `devfreq_update_interval()` cancels the delayed work
  at zero without setting `stop_polling`. A later `trans_stat_show()`,
  suspend or first resumed update can therefore credit the unobserved
  gap to the old vote. A fresh `cur_freq` read does not fix that history.
  A nonzero interval starts the worker again. System resume also has
  a one-shot frequency read. This is a source finding. Zero was not tried.

From 14:32:41 to 14:33:11, two endpoint reads of `trans_stat` at the
stock interval counted 1,036 DDR, 701 LLCC and 217 DDR-QoS changes
(34.53, 23.37 and 7.23 per second). This was a separate active desktop
sample, not a power baseline. At 100 ms the periodic path has only about
ten observations per second per bus. Even the 2 ms deferrable worker can
run late. These statistics describe sampled CPUCP requests and cannot
reconstruct every physical DDR clock change.

**Independent check.** On battery with a static screen, run

```sh
python3 tools/power/memlat-test.py --quick --ddr-stats
```

This retains the existing three-minute 2/100/2 ms sequence and rollback.
Each endpoint adds three `trans_stat` reads and one privileged read of
`/sys/kernel/debug/qcom_stats/ddr_stats`. No `cur_freq` loop is needed.
`--check` only checks the unprivileged inputs. The first live A1 snapshot
checks the debugfs file before B. The RPMh stats driver is bound at
`c3f0000.sram`. `drivers/soc/qcom/qcom_stats.c` creates the file only
when the DDR signature matches and can send a frequency sync request
on platforms with QMP. The live stats node has no `qcom,qmp` property.

The report divides each MHz/clock-plan duration delta by the sum of
frequency duration deltas, excluding low-power rows. Inspect the total
ticks for comparable coverage. These are shares of reported frequency
time, not percentages of the entire interval. A similar DDR distribution
with fewer sampled votes in B would support an observation effect.
Other clients also vote for DDR. This cannot establish LLCC behavior,
bandwidth, latency or application performance. The run at 14:42 below
found no duration changes in any phase.

**Design implication.** Keep CPUCP setup and control unchanged. For a
future on-demand design, explicitly pause or invalidate statistics across
unobserved gaps, resample before restarting accounting, preserve active
notifier and trace consumers, and test suspend/resume and teardown.
Until then the existing 100 ms setting is a reversible experiment with
lower time resolution. Check repeatable fixed-brightness power savings
and loaded performance before selecting a default.

#### Stale DDR duration counters, 17 December

At 14:37:01 the user's A1 phase began with the stock 2 ms host intervals.
The two samples 55 seconds apart had no increase in DDR frequency duration.
The original tool stopped before B. All three intervals still read 2 ms.
This says nothing about whether DDR was changing frequency. Four older
captures in `~/src/book4-acpi/linux-state/*/qcom_stats-ddr_stats.txt`
each contain ten frequency bins with zero duration. The run at 14:42 repeated A/B/A successfully, with 20.74/3.80/19.64
DDR sampled transitions per second. All DDR frequency duration bins were
unchanged across all three phases. The tool correctly retained the Linux
vote and idle results while suppressing a DDR residency comparison.

The live `/soc@0/sram@c3f0000` node matches `qcom,rpmh-stats` but lacks
`qcom,qmp`. The AOSS QMP provider is bound at `power-management@c300000`.
In the installed kernel, `qmp_get()` requires the phandle. Without it
`qcom_stats_probe()` keeps a null handle and `qcom_ddr_stats_show()`
skips the DDR freqsync request before reading shared memory.
[Qualcomm's driver change](https://lkml.iu.edu/2506.1/04080.html)
describes the need for this request on recent SoCs. The local
`qcom-stats.yaml` binding permits the property for this compatible.
The missing request is verified in source. Whether this firmware responds
with fresh data still needs a hardware test.

The optional overlay `dts/src/x1e80100-book4-edge-14-ddr-stats.dtso`
adds only that phandle. Compiled with `dtc -@` and applied offline with
`fdtoverlay` to the local 7.3.4 Book4 Edge 14 DTB. Sorted decompilation
showed one new property, pointing to the existing AOSS QMP provider.
It is outside the normal overlay list. No installation, reboot or runtime
overlay. The stats driver obtains its handle at probe time.

After a separate test boot, use the three-second check first. It reads
only the debugfs file twice via sudo, leaving polling and idle policy alone.

```sh
python3 tools/power/memlat-test.py --probe-ddr
```

Look for advancing frequency durations before repeating the residency
comparison. With `--ddr-stats`, missing, malformed, reset or stationary
firmware data now produces an explicit unavailable result for that phase.
Skip the DDR comparison in that case. The Linux vote counts, CPUCP and
idle results remain separate. Mandatory interval, genpd, timing and
restoration checks still apply.

#### Repeat quick test with DDR statistics, 17 December

At 14:42 the user completed the quick 2/100/2 ms test. DDR sampled
transitions per second were 20.74/3.80/19.64, LLCC 5.93/1.24/6.71 and
DDR-QoS 2.47/0.47/2.53. The CPUCP mailbox delivered 446.23/61.32/428.89
IRQs/s. CPU0 retention rose from a 1.54 ms control mean to 3.17 ms.
System SS1 rose from a 30.34% control mean to 45.15%, then returned to
32.86% in A2. The installed intervals returned to 2 ms.

All DDR duration bins were stationary in A1, B and A2. The QMP device-tree
omission is a plausible explanation. It is not confirmed as the cause.
Leave the current default and the stats overlay unchanged until the counter
can be validated on a separate boot.

#### Repeat the awake sample

From a normal terminal, leave the screen on and the desktop untouched:

```sh
python3 tools/power/awake-idle.py --domains --seconds 120
```

Only the four genpd `idle_states` files require sudo. Without `--domains`
the sample is unprivileged. The tool takes two snapshots and rejects
sleep across the interval. It does not change policy or enable tracing.
The `above` counter counts entries shorter than the kernel's target.
Voluntary context switches show blocking activity of threads visible at
both endpoints. They cannot identify which task woke a CPU from idle.
Compare with full overlapping minutes in `~/.local/state/book4-drain/`.
Use `--probe-memlat` separately to reproduce the short read experiment.
It intentionally generates mailbox traffic.

### Standby and awake draw

The PCIe timeout at LTSSM 0x11 (L0) is nonfatal in
`dw_pcie_suspend_noirq`. The driver proceeds to stop the link and
deinitialize the host. Qualcomm then requests interconnect shutdown.
All five exposed Wi-Fi link ASPM/PCI-PM controls were already enabled.
Both unattached USB-C controllers were in device role. DWC3 forbids
runtime PM by default at probe, matching their awake control=on, active
and zero runtime-suspended milliseconds. During system suspend the Qualcomm
wrapper tests an L2 event bit, then still disables clocks and requests
interconnect shutdown. These messages cannot establish residual rail draw.
The fingerprint controller is separate. Given prior USB resume failures,
leave runtime policy unchanged during the radio comparison.

The WCN7850 power sequencer has seven dummy input supplies. The DT holds
VREG_WCN_3P3 enabled on GPIO 214 with no listed regulator consumer. The
camera was runtime suspended while l7b and l10b remained enabled and the
DT holds four camera GPIOs high. These are awake observations. No rail
was switched and no wattage has been assigned to one.

First obtain an overnight battery-only baseline with the brightness fix,
then a similar night with both radios off, then repeat the baseline.
Keep boot, peripherals and UFS safeguards fixed. Compare only high-residency
runs with stable charge status through the first minute after wake. Radio
blocking tests radio activity but may leave a fixed supply on. The 15-inch
model's supply mapping is not evidence of the wiring on this 14-inch board.

Through 17 December 09:24, 15 of 17 `7.3.4-book4` / `el2-sleep` CSV rows
of at least 150 whole minutes lacked three discharging readings. The other
two had zero CX ticks (1.039 and 1.060 W). None is a clean long baseline
for successful collapse. With the current 3000 mAh full charge, one
percentage point is 30 mAh, about 0.49 Wh at 16.4 V. The short 09:20
result of 24 mAh after the awake-minute correction is consistent with
one such step. Its 7.61 W estimate cannot resolve the brightness fix.

**Where it stands (26 November 2026; details in [STATE.md](STATE.md) and [TODO.md](TODO.md)).**
- Daily setup (`linux-book4` `7.3.4`, EL2, CL5 + SS1/DRIPS, CTCU disabled, AOSD
  off): `cxsd`/`ddr` ~98–100 %, **0.70 W** over 3.5–4 h on battery (0.64–1.03 W
  across October–November). Other X1E laptops: 0.17–0.26 W; **Windows on this
  board: 0.11 W** (sleep study, 570 min on battery, 16 November). A 25 Nov rail
  comparison against the Slim 5x confirmed no large Linux-visible always-on
  rail remains; `tools/power/ec-standby-test.sh` (MODS + HPDC together) is
  ready to test EC-controlled standby rails.
- **Awake drain (26 November):** UPower history (19–26 Nov, 27.5 h awake on
  battery) averaged **7.1 W** (~7 h from full vs ~4–5 W Windows light use);
  `book4-drain` now logs per-minute awake wattage and top CPU consumers.
- At EL2 TrustZone needs three things for DRIPS: every Linux vote gone, the
  wake deadline in the EL1 timer (`el1tmr`), and the clusters in CL5.
  Without CL5 it refuses SS1 and DRIPS every time and one CPU spins
  (2.27 W); with no system state at all the SoC just stays up (1.46 W). A
  KVM guest left running probably blocks it too.
- At EL1 (stock boot, Gunyah) the Book4 collapses too (13 November:
  `apss`/`cxsd`/`ddr` 97.9 % of a 141 s sleep) once CNTV is armed
  **unmasked** at each idle entry in s2idle (`cntv_arm`): `tick_freeze()`
  disables it, and Gunyah ignores a disabled or masked vCPU timer and then
  holds DRIPS without collapsing APSS (1.42 W, all counters 0). It also
  needs what the EL2 setup does: providers synced, UFS hold. **0.77 W,
  `cxsd` 100 %, over 127 min on battery**: the same as EL2 within the
  gauge's error. `deep` (PSCI SYSTEM_SUSPEND) at EL1 needs no timer
  help: it resumed cleanly with `cxsd` 97.4 % (2 min, 13 November), and
  a night on battery gave **0.84 W, `cxsd` 100 %, over 631 min** (14
  November).

**Status (19 October 2026, 22:39): full deep sleep with the DSPs running and
audio working.** EL2 (slbounce, `qebspil` starting ADSP and CDSP, attached
by Linux), sleep test kernel 7.2.7-book4s, `el1tmr`, providers synced,
patches 0024/0025: `aosd`/`cxsd`/`ddr` **97.5 %** of a 90 s suspend, both DSPs
attached, no crash, sound working. The last blocker was in our 7.2 kernel:
the VA and WSA LPASS macros held the `LPASS_HW_MACRO`/`LPASS_HW_DCODEC` votes
at the ADSP from probe to remove, so the ADSP kept the LPASS hardware (and
CX) powered through every suspend. Upstream fixed it in 7.3 (`cd054a6e272c`
wsa, `eb667d0fbdd3` va, "Switch to PM clock framework for runtime PM"; we had
backported only the rx/tx half of that series); patches 0024/0025 are now
those two commits (details at the end of the ADSP section).
Open: a long drain on battery for the wattage. (EL2 is the default boot since
20 October; EFI variables and the RTC work at EL2 since 21 October.)
**The hourly AOSD reset is here too (night of 19-20 October):** the EL2 boot
of 22:35:41 suspended at 23:21 (lid) and hard-reset in its sleep at about
23:36, an hour and a minute after boot, exactly x1e-sleep's open issue
(resets at "N hours + ~38 s after boot", only in AOSD; cause unknown). The
firmware's default path then booted EL1, which suspended again with the lid
shut; the RTC came back at 2024-05-29 until NTP. Workaround, as x1e-sleep's
default: `aoss_cxsd_only` (AOSS told not to enter AOSD; CX collapse and DDR
self-refresh stay allowed; x1e-sleep: ~0.17 W over a 16.9 h night), now
loaded by `book4-el2-sleep.service` (`install/el2/sleep-setup.sh`).
**Daily setup, 66 min on battery (20 October, 09:29-10:35, boot at 08:47):**
both DSPs attached, LPASS votes 0, AOSD off: `cxsd`/`ddr` **99.9 %**
(3943.9 of ~3946 s), `aosd` 0 by design, no ADSP crash, and **no reset**
across the boot's one-hour mark (09:48). Wattage: the EC kept the old
`charge_now` for over a minute after resume (the test read 0 mAh), then
dropped 3045 -> 2975 mAh (87 -> 85 %): about 63 mAh asleep, **roughly 1 W**,
but the EC moves `charge_now` in steps of about 1 % (35 mAh), so 0.5-1.5 W.
The 1.55 W of 19 October (70 mAh in 41 min) has the same uncertainty.
`tools/power/sleep-drain.sh` now waits for `charge_now` to change; precise
figures need long sleeps (overnight: ~4 %).
**Speakers lost after that sleep (20 October):** one WSA883x amp
(`sdw:4:0:0217:0202:00:1`) `UNATTACHED` after resume, SoundWire parity errors
from the amps at suspend/resume, the speaker pipeline stuck in `[init]`;
sound back only after a reboot. The known race (x1e-sleep): SoundWire gates
its clock while the interrupt thread still touches the controller, and the
next clock-stop exit clashes. Probably more frequent now that the VA/WSA
macros runtime-suspend after 100 ms (0024/0025), which means many more
clock-stop cycles (a guess). Fix: patch 0026, Oleg Keri's
`synchronize_irq()` before gating the clock (posted 7 October, not merged;
x1e-sleep carries it); in the next sleep kernel build.

**Others have reached full DRIPS on X1E (found 19 October, late).**
github.com/justririll/x1e-sleep (ASUS Vivobook S15, X1E80100, jglathe 7.2 at
EL2 via slbounce, DSPs started by qebspil): `aosd`/`cxsd`/`ddr` for ~99.7 %
of sleep, ~0.25 W (Windows ~0.23 W), from ~4 W. And on linux-arm-msm,
"x1e80100: no AOSD/CXSD in suspend with APPS votes at zero" (Michael Burch,
Dell XPS 13 9345, 8 October; replies from Konrad Dybcio and Val Packett).
**Read in full 11 November: nobody in it reached CXSD/AOSD at EL1.** Burch,
at EL1 under Gunyah, zeroed every APPS vote (BCMs, ARCs incl. xo.lvl, the
active-only rpmh-regulator votes, boot-firmware LDOs l8b/l1c/l2c/l1i/l2i/
ldof1, all modes RET/LPM) and quieted the ADSP: aosd/cxsd still 0, 0.43 W
(Windows 159 mW); the last cxpc voter is DRV21, outside what EL1 can read
(the AOSS ARC and drv-1 RSC windows abort at EL1). Val Packett (Latitude
7455) got DDR LPM only, not CXSD, once the qcrypto driver dropped the boot
firmware's QCE vote; her "reproduced ... with nVHE EL2 and EL1 as well I
think" is second-hand from IRC. Akhil's GMU sync-state RFT was rejected;
without `CONFIG_FW_DEVLINK_SYNC_STATE_TIMEOUT` sync_state can stay pending
on the GMU. Thread: lore.kernel.org/linux-arm-msm/20261008215540.15933-1-me@michaelburch.net/T/
(lore refuses automated reads; owner pasted it). Their documented
blockers and candidate differences for the Book4:
- the firmware computes the APSS wake deadline from the **EL1 timers**: at
  EL2 their `el1tmr` writes the next deadline into `CNTP_CVAL_EL02` before
  power-down and clears the CNTV that UEFI leaves armed; on the Vivobook the
  expired CNTV made firmware abort system-level entry. On the Book4,
  `timer_check` already disarmed CNTV at EL2 without fixing the bounce, so
  the physical timer deadline and other blockers still need testing. At EL1,
  Burch found that `tick_freeze()` disarmed CNTV and APSS did not collapse
  unless it was armed; the Book4's EL1 request is likewise held without
  collapse, but its cause is not yet established;
- **GPU RSC stale votes**: inverted `GMU_STATUS_FW_START` check in
  `a6xx_rpmh_stop()` (upstream "drm/msm/a6xx: Fix stale rpmh votes after
  suspend", d9108bfdb746, in 7.3), "the first big sleep blocker" there;
  Anatase 7.2.7 already carries both halves of it, so not a Book4 blocker;
- **LPASS tx/rx macro** clock votes kept by the ADSP forever (fixed in 7.3,
  b9b23e72ab, b05482e7ce);
- **qcom-geni serial** keeps the BT UART's clocks/CX votes (7.3, d0cd9c8d0fd5);
- QCE's DDR vote, a syscon TCSR clock pinning XO, and `regulator-always-on`
  panel supplies (Vivobook: 1.43 W -> 0.25 W). The Book4 DT has
  `VREG_OCTA_VDD`, `VREG_DISPLAY_VDD` and `VREG_EDP_3P3` always on;
- DRIPS must be system-suspend-only (runtime DRIPS hangs the SoC after the
  first s2idle); full AOSD resets about hourly there (CXSD-only workaround);
  a DC ZVA erratum with CL5 can hard-reset (maybe our 14 October reset).
The GPU RSC is separate from the display RSC found empty below. These fixes
were demonstrated on other boards; the Book4 has tested the PDC series but
not this timer/deadline and vote-fix combination. Their code is cloned at
`~/src/ext/x1e-sleep`.

**Combined test kernel `7.2.7-book4s` (19 October; `tools/kernel/build-sleep-kernel.sh`,
GRUB `test: sleep`, EL1):** branch `book4/7.2-sleep` = book4/7.2 + the PDC
series and domain_ss3 + upstream 7.3 LPASS tx/rx macro PM-clock series
(b9b23e72abef, b05482e7ce1b, b8ca90fafe6a) + upstream qcom-geni force
suspend (d0cd9c8d0fd5) + x1e-sleep's system-sleep-only genpd state, SS1 for
runtime idle and syscon fix + our DT change dropping `regulator-always-on`
from the panel chain (OCTA_VDD -> DISPLAY_VDD -> EDP_3P3). Modules
(`tools/power/sleep-modules`, under extra/): `cntv_arm` (ours: at EL1, arm
CNTV with a far, masked deadline at each CPU_PM entry where the frozen tick
left it off), `qcom_adsp_pwr_lmts` and `aoss_cxsd_only` (x1e-sleep,
unchanged; the latter not loaded by default). Its own release, modules and
initramfs, so the normal kernel is untouched. Test: `tools/experiments/sleep-test.sh`.
**EL1 result (19 October):** all pieces active (PDC pass-through, SS1 +
system-sleep-only DRIPS, both modules loaded, ADSP channel bound; `cntv_arm`
armed CNTV at 24 CPU_PM entries). Two suspends: system domain entered once
and held, `aosd`/`cxsd`/`ddr` 0. Same as Burch's XPS 13 at EL1. The proven
configuration is EL2 with `el1tmr` (the real next deadline in the EL1
physical timer), never tried here: `tools/kernel/build-sleep-modules.sh`
adds it, entry `el2-sleep` (`tools/experiments/el2-sleep-prep.sh`, `tools/experiments/el2-sleep-test.sh`).
**EL2 result (19 October, 17:00): FULL COLLAPSE.** `test: el2-sleep`
(book4s kernel at EL2 via slbounce, `el1tmr` loaded, DSPs not started): one
~30 s suspend, `aosd`/`cxsd`/`ddr` 0 -> **1/1/1**; `CPU_SUSPEND(0x0200c354)`
requested once and returned 0 (no bounces); SS1 (`0x02000154`) used 63 times
in the awake seconds. The difference from the 1.3 M bounces earlier the
same day (pdc kernel at EL2, CNTV disarmed) is the deadline `el1tmr` writes
into `CNTP_CVAL_EL02` (plus the 7.3 LPASS/geni fixes, SS1, the panel
supplies). Next: residency and drain over a longer sleep; then the EL1 path
or a usable EL2 setup (DSPs via qebspil, EFI variables).
**41-minute drain at EL2 (19 October, 17:57, `tools/power/el2-drain-test.sh`, on
battery, DSPs not running):** 70 mAh = **1.55 W (2.9 %/h)**, against 3.1-3.8 W
before; residency **99.9 %** in `aosd`, `cxsd` and `ddr` (2435.7 s of
~2438 s asleep); no reset. The SoC is collapsed nearly all the time, so the
remaining ~1.5 W (the Vivobook S15 reaches ~0.25 W) is outside the SoC:
board power that stays on (always-on `VREG_WCN_3P3` and `VREG_MISC_3P3`,
the Wi-Fi card on PCIe, USB-C retimers, EC, touchscreen, keyboard backlight)
or a panel chain that does not actually switch off. Next: find it.

**With the DSPs running (19 October, evening; EL2 from the ESP, qebspil):**
speakers work. A 2-minute suspend reached `ddr` (98.4 %) but not `cxsd` or
`aosd`, and the **ADSP crashed during the suspend** (`fatal error received:
EX:kernel:0x1:ipcc_irq121:0xf7`), which at EL2 cannot be recovered (no
restart without the hypervisor): sound gone until reboot. The same crash
happened at both suspends of the EL1 `test: sleep` boot (Linux silently
restarted the ADSP there) and never on boots without `qcom_adsp_pwr_lmts`:
x1e-sleep's Windows "Modern Standby" message crashes this ADSP firmware
(Samsung's build; wrong format or wrong moment). Blacklisted
(`/etc/modprobe.d/book4-no-pwrlmts.conf`); qcpep8380.sys opens the same
`APPS_ADSP_PWR_LMTS_GLINK_PORT`, so the real message format can be read
from the decompile if the ADSP turns out to hold CX without it.
With the module blacklisted (same evening): the ADSP survives suspend
(both DSPs still `attached`, sound card present); 74 s suspend: `ddr` 96.8 %,
`cxsd`/`aosd` 0. So with the DSPs running, a DSP keeps CX up. Stopping the
CDSP at EL2 (`echo stop`) then made it worse (`ddr` 0 % too): without the
hypervisor a stop is a PAS shutdown that halts the DSP without its own
power-down, so its RPMh votes most likely stay stuck; not a usable test.
State of play: full collapse (99.9 %, 1.55 W) needs the DSPs not running at
EL2; with them running only DDR self-refresh. Next: what Windows sends the
ADSP (and CDSP) before DRIPS, from qcpep8380.sys (the
`APPS_ADSP_PWR_LMTS_GLINK_PORT` client) and x1e-sleep's SMP2P sleepstate
bit (`adsp-sleepstate`), so the DSPs drop their votes themselves.

**The ADSP message, decoded from qcpep8380.sys (19 October, night).** The PEP
opens `APPS_ADSP_PWR_LMTS_GLINK_PORT` (SMEM edge "lpass") and sends 24-byte
messages built at `ctx+0x1b0`, through `ctx+0x40` with the channel at `ctx+0xc0`:
- type 0, power limits (`FUN_1400ec2a8`, re-sent on connect by
  `FUN_1400e7480`): `{0x18, 0, 1, limit 0-2, value}`, the lowest value any
  client requested for that limit, acknowledged with up to 3 retries;
- type 1, Modern Standby (`FUN_1400ebb00(state)`): `{0x18, 1, 1, state, 0, 0}`,
  byte for byte x1e-sleep's message. Sent from the `_DSM` "MSBN" handler
  (`FUN_140455210`) on phase 7 (entry, state 1) and phase 8 (exit, state 0),
  gated by a feature flag, followed by `\Callback\QcModernStandby`; before it
  the PEP only stops/starts one of its own timers (`FUN_1400a5b10`/`a5728`).
So the format was right and the timing wrong: Windows sends it as standby
starts with every device active; x1e-sleep's module sent it from the rpmsg
device's suspend callback, after LPASS was suspended, and the Book4 ADSP
crashed. `qcom_adsp_pwr_lmts` v2 sends it from a PM notifier
(`PM_SUSPEND_PREPARE` / `PM_POST_SUSPEND`, before tasks freeze and devices
suspend). Test: `tools/experiments/pwrlmts-v2.sh`, then `tools/power/el2-drain-test.sh` at EL2.
**v2 crashed the ADSP the same way** (same PC, `ipcc_irq121`). The reason:
the PEP only sends it when registry feature `EnablePowerLimitsInterface`
(lookup item `0xaa`, default 1) is set, and Samsung's
`qcadc8380_ext.inf` (bound to `ACPI\QCOM0C11`, present in the Book4 DSDT)
sets `EnablePowerLimitsInterface=0` and `EnableEmiForE3=0` under
`Services\qcpep\Parameters`. **Windows never sends this message on the
Book4**; its ADSP firmware does not handle it. The module stays blacklisted,
and whatever lets Windows reach DRIPS with the ADSP running is elsewhere
(next suspect: the SMP2P sleep-state bit, x1e-sleep's `adsp-sleepstate`).

**What Windows does tell the DSPs on the Book4 (qcsubsys8380.sys, decompiled
19 October).** The PEP's `\\Callback\\QcModernStandby` notification is not
gated by `EnablePowerLimitsInterface`. qcsubsys registers it
(`FUN_14000ae80`), opens an outbound SMP2P entry named `"sleepstate"` towards
each subsystem (`FUN_1400a4a80`), and writes `0` on Modern Standby entry
(`FUN_14001eb50`) and `0x1000` (bit 12, APSS awake) on exit (`FUN_14001eef0`),
through `FUN_140011e38`. Linux never creates that entry, so the DSPs likely
take the CPUs as always awake. Test: outbound `sleepstate` entries in
`smp2p-adsp` and `smp2p-cdsp` (EL2 overlay) and `book4_dsp_sleepstate`
(ours, after x1e-sleep's untested `adsp-sleepstate`): 0x1000 at probe, 0 at
`PM_SUSPEND_PREPARE`, 0x1000 at `PM_POST_SUSPEND`. `tools/experiments/sleepstate-prep.sh`.
Result (19 October, 21:30, EL2, both DSPs attached): the module bound to
both entries, 3-minute suspend, no ADSP crash, DSPs still attached; `ddr`
98.9 %, `cxsd`/`aosd` 0. The sleepstate entries are harmless but not
sufficient. Next: the ADSP/CDSP sleep stats across a suspend
(`tools/power/dsp-sleep-stats.sh`) to see which DSP never sleeps.
Per-subsystem sleep stats over a 250 s suspend (same boot): `adsp` and `cdsp`
each entered sleep and slept the whole time (~100 %), `apss` and `ddr` 94 %,
`cxsd`/`aosd` 0; `adsp_island`, `gpu`, `display` 0. No DSP stays awake, so
it is a DSP's sleep-set vote (or something it leaves on) that keeps CX up,
which never happens when the DSPs are not started. Next: EL2 with only the
ADSP started (`tools/experiments/el2-adsponly-prep.sh`, entry `el2-adsponly`: no
`qcom,broken-reset` on the CDSP, so qebspil never starts it).
ADSP only (CDSP never started; 19 October, 21:46): `ddr` 99.2 %, `cxsd`/`aosd` 0,
no crash. **The ADSP's presence keeps CX up**, although it sleeps. Candidate:
qebspil votes the ADSP's rails through UEFI's PIL proxy protocol
(`PilProxyDxe`, `pil_proxy_vote()`) and never unvotes ("we just vote early
and hope the OS will drop the vote later"; the protocol is gone once the DSP
starts at ExitBootServices), and Linux only attaches ("Handover signaled,
but it already happened"), so the proxy vote may stay in force. Test:
qebspil built with `QEBSPIL_NO_PROXY_VOTE=1`
(`tools/experiments/qebspil-no-proxy-vote.patch`, which also carries the AOSS
`load_state` hunks of `pil.c`), swapped in with `tools/experiments/qebspil-swap.sh noproxy`.
**Result (19 October, 21:57): without the proxy vote the ADSP does not
boot** (`qcom_q6v5_pas: reset broken and remoteproc not running during
boot`; no battery supply, no sound card). A suspend on that boot gave
`cxsd`/`ddr` 97.7 % but `aosd` 0 (never entered), unlike the 99.9 % of all
three with no DSPs started by qebspil; possibly the AOSS `load_state adsp
up` qebspil sends for a DSP that then never ran. Normal build restored.
**What the proxy vote is** (Samsung's firmware FDT inside the UEFI capsule,
`/soc/pil/pil_proxy_vote`): ADSP (`PIL_ADSP`, subsys 1 and 36) votes
`/vcs/vdd_lpi_mx` and `/vcs/vdd_lpi_cx` (LMX, LCX) at level 0x100 plus
100 MB/s on ICB master 0x19 -> slave 0; CDSP (18, 37) votes MX, CX, MXC, NSP
plus master 0xad -> slave 0x2f. UEFI drops it on the DSP's SMP2P
`slave-kernel` bit 2 (handover, `/soc/ssr/smp2p_proxy_unvote`), which comes
after UEFI is gone. But UEFI can only vote through `drv-2` (`drv-0`/`drv-1`
are secure-only), Linux's own channel, and the drain test forces
`sync_state` (rpmhpd then sends 0 for every unused rail, LCX/LMX included;
`state_synced` is 0 otherwise, rpmhpd waiting for the unbound video clock
controller). So the proxy vote is most likely overwritten already, and what
keeps CX up is the ADSP's own sleep-set vote or something Linux asks it to
keep on. Next: the same drain with Linux's audio stack unbound and the ADSP
running (`tools/experiments/el2-audio-off-test.sh`: PipeWire stopped; sound card, LPASS
macros, SoundWire, codecs, q6prm LPASS clocks unbound).
**Audio stack unbound (19 October, 22:20):** sound card, wcd938x SoundWire
devices, WSA macros, SoundWire masters and q6apm DAIs unbound (rx/tx/va
macros forbid unbinding), ADSP and CDSP attached: `ddr` 98.8 %,
`cxsd`/`aosd` 0. Linux still held `LPASS_HW_MACRO` and `LPASS_HW_DCODEC` at
the ADSP (enable count 1 each, 3 each with PipeWire idle): `va_macro`
enables its `macro`/`dcodec` clocks at probe and drops them only in
`remove()` (runtime suspend drops only mclk/npl), so the ADSP is asked to keep
the LPASS macro and codec hardware powered for as long as the driver is
bound, through every suspend. Fix: patch 0024 (`lpass-va-macro` drops them
in runtime suspend, as rx/tx do through `pm_clk`); module-only install on
the existing kernel with `~/va-macro-prep.sh`.
Two mistakes on the way: unbinding `lpasscc-sc8280xp`, and reading
`/sys/kernel/debug/clk/clk_summary` once LPASS is powered down (it reads the
hardware of every clock), each faulted and reset the machine. Read
`/sys/kernel/debug/clk/<name>/clk_enable_count` instead (software counter).
**0024 installed (19 October, 22:30):** va_macro runtime-suspended, sound
works, `LPASS_HW_MACRO`/`DCODEC` 3 -> 2, but `ddr` 98.2 %, `cxsd`/`aosd` 0.
The other two holders are the WSA and WSA2 macros, same bug (enable at
probe, runtime suspend drops only mclk/npl/fsgen): patch 0025, installed with
the same script (now builds both modules). With both, Linux should hold no
LPASS vote at the ADSP while idle.
**0024 + 0025 (19 October, 22:39): full collapse with both DSPs attached.**
`aosd`/`cxsd`/`ddr` 97.5 % each over ~90 s asleep, no ADSP crash, audio
works after resume. (Battery figure not usable on such a short run.)
**Already upstream (found 19 October, 23:00):** the same fix is in 7.3,
`cd054a6e272c` (wsa) and `eb667d0fbdd3` (va) by Ajay Kumar Nandam, patches 1-2
of the series whose rx/tx half is our 0011/0012. 0024/0025 are now those two
commits (cherry-picked, apply cleanly to 7.2.7); our own first versions are on
branch `book4/7.2-sleep-own-macros`. `~/va-macro-prep.sh` swaps them in the
build tree and rebuilds the two modules; to verify: both clock counts 0 when
idle and the collapse as above.

**Upstream's x1e PDC fix (found 19 October, evening; tested: not the blocker here, see below).** Linux 7.3
contains Qualcomm's series "x1e80100: Enable PDC wake GPIOs and deepest idle
state" (Maulik Shah; lore `20260707-hamoa_pdc_v3-v4-0`): on Windows
firmware the X1E PDC runs in **secondary controller mode, latching GPIO
interrupts as levels that upstream Linux never cleared**. 7.3 switches the
PDC to pass-through through an SCM write where newer firmware allows it,
handles secondary mode otherwise, acknowledges PDC IRQs in pinctrl, reverts
the x1e "bypass PDC wakeup parent" workaround, and adds `domain_ss3`
(`0x0200c354`, our DRIPS value) to `power-domain-system`. Commits:
irqchip `ef631c422f2c 8766c87e9bb4 f1a5a0f4c0ea 83e089ef0d4e 60caa95aa14a
45af2d61edf6 ad01c2b2f291 d307a7e7d939`, pinctrl `f790ea0b699d 77fbc756d9cb`,
DT `c39df6b350ef 95f827ceb21e`. Our 7.2.7 has none of it (no
`qcom_pdc_gic_secondary_set_type`). A latched wake at the PDC would explain
the EL2 "accepted, returns after ~50 us" and the always-pending lines.
Nobody has published `cxsd` counts with it yet (tested on a CRD and a
Slim 7x for GPIO wake). **Backport (19 October):** the nine commits apply
cleanly to `book4/7.2` (branch `book4/7.2-pdc` in our kernel fork, patch
files in `tools/kernel/pdc-backport/`, plus a local one-line log of the PDC
mode the firmware ends up in). `tools/kernel/build-pdc-kernel.sh` builds
only the image and the 14" DTB in a reflink copy of the tree (the drivers
are built in, the release stays `7.2.7-book4`) and adds GRUB test entry
`pdc`.
**EL1 result (19 October):** the firmware accepts the switch
(`qcom-pdc: x1e: pass-through mode (SCM pass-through write: 0)`), the DT's
`domain-sleep-0` is `0x0200c354`; one suspend: system domain entered once
and held, `aosd`/`cxsd`/`ddr` 0, as before. At EL1 the PDC latch was not the
visible blocker (Gunyah holds the request). Next: the same kernel at EL2,
where the PDC latch would explain the ~50 us bounces (entry `el2-pdc`).
**EL2 result (19 October, `el2-pdc`):** pass-through mode again, EL1 virtual
timer kept disarmed (`timer_check`: 0 re-armed in 1 310 536 exits). One
suspend: 1 288 849 accepted `0x0200c354` calls, `aosd`/`cxsd`/`ddr` 0. **The
PDC GPIO latch is not the blocker on this machine.** (Secondary mode only
latched GPIO interrupts; direct SPIs never were.) 7.3's x1e PDC/domain_ss3
work is right and worth having, but it does not bring CX collapse here on
its own.

**RPMh read-back (19 October, set up):** linux-next's `rpmh_read()`
(`edbafe65eef2`, Maulik Shah, "useful for clients … to know the settings
applied during bootloader stage", plus `e284de4dfc01`) added to the test
kernel (`pdc-backport/0011-0012`). `tools/power/rpmh-read` reads all 256
cmd-db addresses (ARC, BCM, VRM +0/+4/+8) through the APSS RSC, as booted and
after releasing the boot votes (`tools/experiments/rpmh-read-test.sh`). It most likely
returns Linux's own DRV's setting, so it shows bootloader votes on our
channel that no Linux driver ever touched. **Result: loading the module
hung the whole machine** (EL1, `test: pdc`; nothing reached the journal after
the module build). Most likely the first read request never completes on
X1E (the read path was added for newer SoCs/RSCs), so the active TCS stays
busy and every RPMh client blocks. RPMh read-back is not available to us;
the script refuses to run.

**Current status (19 October 2026).** **Full deep sleep reached once, at EL2
with the sleep test kernel and `el1tmr` (see "Combined test kernel" above).**
Before that, the SoC never reached deep sleep in s2idle (`aosd`/`cxsd`/`ddr`
stayed 0 in every configuration tried). What
is established, in order of the sections below:

- Releasing the boot votes, `pcie_port_pm=force`, USB wakeup off and
  Bluetooth unbound bring every APSS (drv-2) RPMh vote Linux makes to 0 at
  sleep; best measured drain about 3.1 W (hour-long runs; differences of a
  few percent between runs are within the method's error). That is
  necessary, not sufficient.
- Windows' DRIPS is PSCI `0x0200C354`; our DT had no system-level idle
  state. With it, at EL1 under Gunyah the system domain is entered once per
  suspend and held, with no collapse.
- At EL2 (slbounce, no Gunyah) with the OSI hierarchy, TrustZone **accepts**
  `0x0200C354` (returns 0). Most calls return within about 27-107 us,
  roughly 16 000 times per second of suspend. The timed probe also put five
  calls in its 28-56 s histogram bucket and the sampled probe put three
  there; several CPUs appear to remain inside a successful PSCI call for
  nearly the whole suspend. The 19.2 MHz counter in `tools/power/psci-probe`
  measured 31-32 s in these requested ~30 s suspends, but no external
  stopwatch reading was recorded to validate suspend-time counter behavior.
  The overall mean call latency includes the long calls and is not typical.
  The variant with the StateType bit, `0x4200C354`, is `NOT_SUPPORTED`. A
  working PC-mode test was never achieved (the switch to PC failed), so
  PC vs OSI is still open.
- Interrupts: on the one CPU with a leftover EL1 virtual timer
  (`CNTV_CTL_EL02=5`, an EL2-boot artifact; KVM keeps PPI 27 enabled) PPI 27
  is pending and enabled at every call. But other CPUs bounce just as fast
  with no pending+enabled interrupt visible in the GIC right at the SMC
  (CPU 11: 65 983 calls, 0 of 257 samples). A pending+enabled GIC interrupt
  was not visible at those sampled boundaries; interrupts between snapshots,
  secure interrupts and PDC/AOSS-side wake or abort reasons remain possible.
- Things tried that did not change the result on their own: stopping the
  DSPs, stopping the Secure Processor (PAS 14), the PEP's `_DSM`/GPIO 44
  notifications, voting off the nine regulators Linux never votes, masking
  PPI 27. With several blockers, each could still be one of them.
- The display RSC (RPMh DRV 9), which UEFI leaves clocked and Linux never
  uses, holds no commands (read at EL2; at EL1 the read resets the
  machine). These Linux-side tests have not exposed the missing condition.

Windows' own DRIPS entry does no hardware setup (it only snapshots the sleep
stats), so whatever allows collapse is set up earlier. Next on Linux: compare
the Book4 with the working X1E configuration above, starting with the EL1
timer deadline and GPU RSC fix, then the remaining votes and supplies. The
[Windows investigation](windows-investigation.md) remains useful if those
tests do not explain the difference. Hibernation is a parallel workaround;
its entry currently resets before writing an image (end of this file).
The sections below keep the chronology; early hypotheses there are
superseded where this summary says otherwise.

**Latest reset investigation (3 October evening):** unbinding only the
charging port's `samsung-emuec` before sleep avoids the unplug reset in both
`pm_test=devices` and real s2idle. The tests implicate driver activity or the
USB state it manages, without identifying a faulty function. See
[the test matrix and reproduction scripts](#further-isolation-3-october-evening-charging-port-driver-unbind-succeeds).

**Drain investigation as of 14-15 October (superseded by the status
above):** two causes were identified then; the second ("the system domain
is never entered") was fixed by adding DRIPS to the DT. See
[Why the SoC never reaches deep sleep](#why-the-soc-never-reaches-deep-sleep-14-15-october-2026).

## Why the SoC never reaches deep sleep (14-15 October 2026)

Baseline, normal Arch boot (`clk_ignore_unused pd_ignore_unused`), lid
closed, 60 min on battery: **252 mAh = 3.76 W (7.0 %/h)**; `qcom_stats`
`aosd`/`cxsd`/`ddr` 0 before and after (`tools/power/sleep-drain.sh`). The
"1.7 W" in older notes was a miscalculation: 6-7 %/h of the 54.8 Wh pack is
3.3-3.8 W.

### 1. The firmware's boot votes are never released (ours, understood)

Interconnect, RPMh power-domain and clock-controller providers keep the
firmware's boot-time state (interconnect nodes at `INT_MAX`, i.e. DDR and
buses at maximum; CX/MX at boot level; boot-on GDSCs on) until their
`sync_state` runs, which needs every DT consumer bound to a driver. Here it
never runs (`state_synced` 0, `tools/power/power-dump.sh` lists them):

| Provider | Waits for | Why it never binds |
|---|---|---|
| `17500000.rsc:power-controller` (RPMh power domains) | `aaf0000` video clock controller | `CONFIG_SM_VIDEOCC_8550` not set (it drives `qcom,x1e80100-videocc`) |
| `interconnect-1` (mc-virt), `1700000.interconnect` (aggre2) | `crypto@1dfa000` | `CONFIG_CRYPTO_DEV_QCE` not set |
| GCC `100000`, GPU CC `3d90000` | `3d6a000.gmu` | the GPU driver uses the GMU without binding it |

In 7.2 the interconnect floors are dropped for all nodes at once, when the
last interconnect provider syncs (`icc_sync_state()`, one global flag). Both
modules build as `=m` with no change to the built-in kernel (vermagic
matches); `CRYPTO_DEV_QCE_*` bools only select algorithms inside `qcrypto`.

`clk_ignore_unused pd_ignore_unused` add to it: ~155 clocks are on in
hardware with no user (USB multiport and third USB controller at 200 MHz,
SD card, QUP serial engines, five unused PCIe controllers, UFS ICE at
403 MHz, camera PLLs). Without the flags 57 really switch off and everything
still works, but the boot console goes dark between `simpledrm` and `msm`
(no clocks/power domain in the `simple-framebuffer` node); the unused USB
GDSCs then still stay on until GCC syncs.

Windows' DSDT recipes (`tools/power/pep-dump.py` on the decompiled DSDT)
switch the same blocks off in D3, and keep UFS at 4.8 GB/s memory and
299 MB/s register bandwidth for the whole of D0.

### Forcing the sync breaks resume

`fw_devlink.sync_state=timeout deferred_probe_timeout=30` (the timeout is 0
in this kernel's config, so `fw_devlink.sync_state=timeout` alone never
fires), or per provider `printf 1 | sudo tee .../state_synced` (exactly
`1`, no newline), forces it. After that, `pm_test=devices`
(`tools/power/suspend-check.sh`) loses the disk:
`qcom-qmp-ufs-phy 1d80000.phy: phy initialization timed-out`,
`Failed to calibrate PHY: -110`; the suspend is aborted ("Some devices failed
to suspend") and every read/write fails afterwards. In one such run Wi-Fi
also failed to resume (`ath12k ... error -108`). Bisected:

- Syncing only the interconnects is enough to break it (the RPMh power
  domains and clock controllers were not tested on their own). Syncing
  mc-virt alone changes nothing, because the floors only drop when the last
  interconnect provider (aggre2) syncs.
- With `tools/power/icc-hold/icc_hold.ko` (holds a peak vote on any DT
  node's interconnect paths), holding **any one path** saves UFS: UFS's own
  `ufs-ddr` or `cpu-ufs`, the Wi-Fi PCIe controller's, or the display's
  memory-only or register-only path. So it is a bus/rail level (RPMh raises
  the CX/MX corner with any bus clock), not one path.
- `tools/power/icc-trace.sh`: on resume UFS re-votes only its PWM-gear levels
  (`ufs-ddr` 255 591 kB/s, `cpu-ufs` 1 000 kB/s peak) while the PHY is
  re-initialised, and raises them only once the link is back at HS gear.
  At probe the driver votes `MODE_MAX` first (`ufs_qcom_icc_init()`).
  `tools/power/ufs-qcom-max-bw-during-phy-init.patch` does the same in
  `ufs_qcom_power_up_sequence()`. With it and no held path, the cycle no
  longer aborts at UFS but the machine then stops with a black screen and
  logs nothing; untested further.
- An **active-only** hold (`tag=3`: applied while the CPUs run, dropped by
  RPMh in deep sleep) made a full real suspend and resume work with all
  providers forced to sync and no `clk/pd_ignore_unused`, stock modules:
  **3.53 W** for 61 min, counters still 0. Small gain, because of 2.

(`crypto@1dfa000`'s own vote was a wrong lead: with `qcrypto` loaded the
interconnects sync, CE0 is voted, and UFS still fails the same way.)

### 2. The system power domain is never entered in s2idle (upstream, open)

`/sys/kernel/debug/pm_genpd/power-domain-system/idle_states` after that
hour: state S0 used 31 833 times in normal idle, **S2idle 0**. The CPUs do
sleep (each entered `cpu-sleep-0` once for the whole hour, no spurious
wake-ups; `s2idle/time` stays tiny because timekeeping is frozen), but the
step that hands the SoC to RPMh for CX collapse never happens in s2idle.
Known on Snapdragon X: an IdeaPad Slim 5x owner
([linux_ms_dev_kit #94](https://github.com/jglathe/linux_ms_dev_kit/issues/94))
has the same counters; with the PDC wake-up series, Ulf Hansson's
cpuidle-psci/genpd fixes and a `domain_ss3` system idle state the system
domain does power off in s2idle, but `cxsd`/`aosd`/`ddr` stay 0, the drain
went up to ~3.6 W and the lid switch stopped working. Qualcomm's
["cpuidle/pmdomain: Correctly track state of excluded CPU clusters"](https://ratatoskr.run/linux-pm/2026/08/17394853/t)
(in linux-next since September) fixes one reason the system domain refuses
to power off. Nobody reports CX collapse on Linux yet; Windows Modern
Standby on these machines is quoted at 0.2-0.5 W.

**Status:** stopped here. Fixing 1 alone gains little until 2 is solved
upstream; when it is, 1 is needed: `CONFIG_SM_VIDEOCC_8550=m`, a driver (or
`status = "disabled"`) for `crypto@1dfa000`, the GMU blocker, and resume
votes for UFS (the patch above) and whatever stops after it. For nights on
battery: hibernation (TODO) or shut down.

### 3. Our DT has no system-level idle state; Windows' is DRIPS (16 October)

Ghidra on Qualcomm's PEP (`qcpep8380.sys` 10.9, from the Windows driver
store) and the DSDT: the PEP registers its system-collapse callbacks
(`PepIdleEnterSysCollapse`/`Exit`) on the LPI mode `platform.DRIPS`; they
only timestamp and collect subsystem sleep stats. The state itself comes
from `\_SB.SYSM._LPI`: SS1 (`0x100`), SS2 (`0x200`) and **DRIPS (`0xC300`,
wake latency 5 ms, min residency 9 ms)**, reachable only from cluster CL5
(`0x50`, enabled parent state 3) with cores in C4 (`0x4`). The PSCI
parameter Windows uses for DRIPS is therefore **`0x0200C354`**, the value of
the `domain_ss3` state tried in linux_ms_dev_kit #94.

In our running DT `psci/power-domain-system` has **no `domain-idle-states`**
(only the clusters have `0x01000044`/`0x01000054`), although the RSC and
all three clusters are its children. So Linux never requests a system-level
PSCI state, which is when the RSC writes the RPMh sleep sets.
`tools/power/drips-dtb.sh IN OUT` adds DRIPS to a DTB
(`book4-drips.dtb` from `book4-default-1010.dtb`). Test: GRUB test entry
`drips`, then `tools/power/sleep-drain.sh drips` for an hour (the
`system-pd-s2idle` sum now includes the new state).

**Result (16 October, `drips`, with `clk/pd_ignore_unused`, boot votes
held):** the system domain entered DRIPS for the first time
(`system-pd-s2idle` 0 -> 1: once, for the whole hour), `aosd`/`cxsd`/`ddr`
still 0, and **4.67 W** (baseline 3.76 W). So the request now reaches RPMh,
which refuses to collapse because sleep-set votes remain (boot floors,
~155 unused clocks). Next: DRIPS with the votes released (no flags, every
provider forced to sync, active-only UFS hold as on 15 October).

**Result (16 October, `drips-synced`: no flags, all providers synced,
active-only UFS hold):** resume fine, DRIPS entered again (also 12 338 times
in runtime idle), `aosd`/`cxsd`/`ddr` still 0, 3.91 W over only 18 min.
`adsp`/`cdsp` sleep ~97 % of the time, so they are not the blocker.
`bi_tcxo` (RPMh XO, the non-`_ao` one that also votes in the sleep set) has
10 users awake: Wi-Fi's PCIe PHY (`tcsr_pcie_2l_4_clkref_en`,
`pcie4_pipe_clk`), the USB PHYs, UFS PHY, eDP PHY. Any one held over
suspend prevents XO shutdown (`aosd`). The Windows PEP has a "PCIe HW DRV"
(`PcieHwDrv`, `RSC_DRV_PCIE`, `gcc_pcie_rscc_*`) that takes PCIe's votes
off the APSS so the SoC can collapse with the link in L1ss; Linux does not
use the PCIe RSC (those clocks are off). Next: `drips-nowifi`
(`pci@1c08000` and `phy@1c0e000` disabled, USB wakeups off).

**Taking the Wi-Fi link down for suspend (16 October, evening).** PCI
remove of the card alone leaves the link up (and ASPM off), so the host
driver keeps its resources in `suspend_noirq`. Adding Link Disable on the
root port (`setpci -s 0004:00:00.0 CAP_EXP+10.w=0010:0010`) drops the link
(`pciehp: Slot(0): Link Down`, `DLActive-`), and in suspend the controller
powers down (on resume `qcom-pcie ... PCIe Gen.3 x2 link up` from a fresh
host init). But the card does not come back: awake, clearing Link Disable
does not retrain it, and pciehp has turned slot 0 off and refuses to power
it on (`No such device`); after the suspend the link retrained but the
rescan found nothing. Wi-Fi needs a reboot each time. Cleaner route: make
`qcom_pcie_suspend_noirq()` deinit the host also when no endpoint driver
is bound, so a sleep hook only removes the card and rescans (which works).

**PHY review (16 October, book4/7.2 source).** In system suspend: UFS
(`spm_lvl 5`, link off) powers its PHY and ref clock down in
`ufs_qcom_setup_clocks()`; eDP's PHY exits in `msm_dp_pm_runtime_suspend()`.
USB keeps every PHY initialised (combo and eUSB2 ref clocks, so the XO vote)
whenever the controller may wake (`dwc3_suspend_common()`, host role,
`device_may_wakeup`): the default `power/wakeup` is `enabled` on all three.
PCIe: 7.2's `dw_pcie_suspend_noirq()` already sends PME_Turn_Off, takes the
link to L2 and deinits the host, but only if every device on the bus,
including the root port, is in D3hot (`pci_host_common_d3cold_possible()`).
No suspend today re-inited the controller, so it is not taken; the root port
needs `bridge_d3` to be put in D3hot. Test: `pcie_port_pm=force` (GRUB entry
`drips-pcie`), short suspend, look for a fresh `link up` after resume.
**It works:** with `pcie_port_pm=force` the suspend logs `Timeout waiting for
L2 entry! LTSSM: 0x11` (non-fatal), and on resume `PCIe Gen.3 x2 link up`
from a fresh host init; ath12k reloads its firmware and Wi-Fi reconnects
after 11 s, with no remove/rescan. Next: one hour with everything
(`drips-full`: DRIPS, no flags, providers synced, active-only UFS hold,
`pcie_port_pm=force`, USB wakeups off).
**Result (16 October, `drips-full`, 62 min): 3.06 W** (best so far:
baseline 3.76 W, hold-active 3.53 W), Wi-Fi back after resume, but
`aosd`/`cxsd`/`ddr` still 0 and the system domain entered once. With every
known XO/CX holder released the SoC still does not collapse: the remaining
blocker is unidentified.

**Suspect (16 October): UFS leaks enables on its `ref_clk`.** In the dump,
`clk8` (an RPMh XO buffer, voting in the sleep set too) has enable count 42,
all from `1d84000.ufshc` `ref_clk`. `ufs_qcom_enable_lane_clks()` enables the
whole clock bulk (`devm_clk_bulk_get_all()`, `ref_clk` included) without
checking `is_lane_clks_enabled`, while `ufs_qcom_disable_lane_clks()` is
guarded. It is called from `ufs_qcom_hce_enable_notify()`,
`ufs_qcom_resume()` and the ungate path of `ufs_qcom_setup_clocks()` (link
in hibern8), so overlapping calls leave references that are never dropped
and `clk8` can never be released for sleep. Same code in mainline.
Check: `tools/experiments/ufs-refclk-check.sh` (count before/after two suspends); fix:
return early in `ufs_qcom_enable_lane_clks()` when already enabled.
**Confirmed:** `clk8` count 106 -> 106 -> 110 over two suspends, a few hours
into the boot (42 after 20 minutes). Fix:
`tools/power/ufs-qcom-lane-clks-guard.patch`, built with
`build-ufs-patch.sh PATCH`.
**With the fix (`ufsfix` entry, `drips-full`, 61 min): 3.11 W**, counters
still 0. `clk8` stays at 0 across suspends with the patch, so the leak is
real but was not what blocks XO shutdown (the earlier runs were on fresh
boots, where the leaked count was still low). The deep-sleep blocker
remains unidentified.
**Already fixed upstream (found 19 October):** Qualcomm's
`f07317a8d57f` ("scsi: ufs: ufs-qcom: Enable only lane clocks in lane clock
APIs", Nitin Rawat, reviewed by Manivannan Sadhasivam), queued in
`7.4/scsi-staging`, restores the guard and limits the lane-clock APIs to
the three lane clocks; its message names the same effect (blocked CXO
shutdown). No `Fixes:`/`Cc: stable`, so 7.3 doesn't get it automatically:
after 7.4-rc1, a stable backport request (or a cherry-pick in the Anatase
kernel) is the useful step. Our `tools/power/upstream/0001-*.patch` is
superseded and not sent.

**USB GDSCs (16 October).** The ten USB GDSCs are `PWRSTS_RET_ON` on X1E,
so `gdsc_disable()` leaves them on; Windows' PEP lists exactly these ten
as `SUPPRESSIBLE_RESOURCES` footswitches (INF blob `CSRL`).
`tools/power/gdsc-drips` collapses them at the start of noirq suspend and
restores them at the end of noirq resume. Result (`drips-full-gdsc`,
23 min): all ten collapsed and restored, **4.03 W, counters still 0**, and
on resume the runtime-suspended USB 2.0 controller (`a200000`, fingerprint
reader) died (`xHCI host controller not responding, assume dead`: it relies
on retention), plus `geni_i2c ... error turning SE resources:-13` on
b94000/b80000. Not the blocker; dropped.

**RPMh trace from boot (16 October, `trace_event=rpmh:rpmh_send_msg` plus a
`stacktrace` trigger).** In s2idle Linux does vote CX/MMCX/MX to 0
(`genpd_suspend_noirq` -> `rpmhpd_power_off`) and the buses to 0 in the sleep
set; journald's timestamps had suggested otherwise (they are read times).
But `xo.lvl` is voted on (3) from 9 s after boot and never changes, so the XO
can never shut down (`aosd` 0). Clock tracing (`clk_prepare`/`clk_enable`
transitions from a `clk_summary` baseline) at the moment CX is voted off: the
only clock still prepared below `bi_tcxo` is
`bi-tcxo-div2-clk` -> `gcc_gpll0` -> `gcc_qupv3_wrap1_s6_clk`, consumer
`a98000.serial`, the Bluetooth UART (`hci_uart_qca` keeps the port open).
Test: `tools/experiments/bt-unbind-test.sh` (unbind `serial0-0`, suspend, compare counters).

**Clean run (fresh boot, providers synced, Bluetooth unbound):** at the
moment of sleep no clock below `bi_tcxo` is prepared, and every APSS RPMh vote
is off: `cx.lvl`, `mx.lvl`, `mmcx.lvl`, `xo.lvl` 0 (active, not overridden),
every BCM 0 in the sleep set or already 0. `aosd`/`cxsd`/`ddr` still 0. So
the remaining blocker is not a Linux (APSS DRV) vote: candidates are the
DSPs' own RPMh votes (adsp/cdsp DRVs, invisible to this trace) or the
hypervisor/firmware. (A runtime-PM experiment on the USB controllers leaked an
`SN4` vote through `dwc3_qcom_resume()` -> `icc_enable()` on that boot; not
present in the clean state.) Next: `tools/experiments/dsp-stop-test.sh` (stop adsp and cdsp,
then suspend), then EL2.
**DSPs stopped (16 October):** adsp and cdsp `offline` (their own sleep
counters advance), providers synced, Bluetooth unbound: `aosd`/`cxsd`/`ddr`
still 0. Linux and the DSPs are both ruled out; next is the hypervisor: the
same test at EL2 (`install/el2/el2-dtb.sh /dtb-test/book4-drips.dtb
el2-drips -clk_ignore_unused -pd_ignore_unused`).

**The other RSC channels (16 October).** The apps RSC has `drv-0`, `drv-1`,
`drv-2` (DT `reg-names`); Linux is `drv-2` (`qcom,drv-id = <2>`), the others
are normally TrustZone and the hypervisor. A read-only `/dev/mem` dump of
their TCSes (`~/src/rsc-peek`) gets a bus error on both (`drv-2` itself is
refused by the strict-devmem check): their votes are invisible from EL1.

**Gunyah aggregates sleep requests across VMs.** In the public Gunyah source
(`hyp/vm/psci_osi/src/psci_osi.c`, `get_vpm_groups_aggregated_state()`) the
physical cluster/system level is the shallowest one any VM group allows; a
level any VM keeps at 0 stops the request there. The X1E platform code
(`platform_psci_*`) is not public, and Windows never runs Gunyah on these
machines, so this path is unlikely to have been validated on X1E. EL2 (no
Gunyah) is the test.

**AOP messages in qcpep8380.** `{class: lpm_mon, type: cxpc|rbsc, ...}` asks
the AOP to monitor CX power collapse; only sent when debug config 0x7b is
set. `{class: image, res: load_state|pwr_state}` reports subsystem images
(Linux's qcom_aoss sends load_state too). The rest are DDR/BCM/GPU tuning.
None looks like a missing "sleep allowed" message.

**EL2 (17 October), `test: el2-drips`** (no Gunyah, DRIPS DTB, no clk/pd
flags, providers synced, Bluetooth unbound, DSPs never start at EL2): a
2 min 20 s suspend, `aosd`/`cxsd`/`ddr` still 0, but `power-domain-system`
S2idle = **2 203 027** (at EL1: 1 per suspend). A 30 s suspend
(`tools/experiments/irq-during-suspend.sh`): 965 760 system-domain entries against 58 178
`arch_timer` and ~14 000 IPIs (both including the awake seconds around it):
most DRIPS requests return from TrustZone immediately, without any interrupt.
So at EL1 Gunyah keeps the system-level request to itself (one entry,
held for the whole sleep, no collapse), and at EL2 TrustZone bounces it.
Boot log at EL2: `psci: [Firmware Bug]: failed to set PC mode: -3`
(DENIED), OSI mode in use. Open: a precondition Windows sets up (PDC, AOP
handshake), the composition/sequencing of the request in OSI mode, or DRIPS
being supported only under Hyper-V. All firmware-side; parked here.
Practical answer for nights on battery: hibernation (TODO).

**PEP's `LPDC` blob (17 October)** (INF `SystemLibResources`, `AeoB` format:
u16 type 0 int / 1 string / 3 package, u16 length; parser
`tools/power/aeob.py`): `INTERRUPT_CONFIG`, 27 entries
`[index, GSIV, 0, type 1|4, flags 0|8]` (`Acpi_PdcData.c`: `PdcIrq < 96`,
`LocalIrq > 0`). It is the DRIPS wake-source list: the three tsens "uplow"
interrupts (GSIV 538-540 = PDC 26-28 in Linux; PEP0 owns thermal) plus three
more tsens lines Linux's `pdc-ranges` do not cover (SPI 652-654), USB
controllers/PHYs (USB0/1/4), USB-C ports (PRT0-2) and the PMIC (PM01).
Not a precondition for DRIPS.

**How Windows defines "DRIPS reached".** The PEP's `NoHWDrips` bugcheck
(armed with `HWDripsTimeoutSeconds`) snapshots records 0 and 1 of the AOP
sleep-stats array (32-byte `{type, count, last_entered, last_exited,
accumulated}`, the layout `qcom_stats` reads) and fires if either count did
not advance: records 0/1 are `aosd` and `cxsd`, the counters used here.

**The PEP never executes DRIPS (17 October).** No PSCI call anywhere in
`qcpep8380.sys`: its only SMC is Qualcomm's secure-IO service (SCM
`0x2000501`/`0x2000502`, read/clear of a protected status register in one
interrupt handler). Imports: `PoFxRegisterPluginEx`, power-setting
callbacks, and only IRQL/timer functions from HAL. So the PEP provides policy
(platform states, vetoes such as "Required Bus BW vote veto", stats,
resource votes, the `CSRL` footswitches, the `LPDC` wake list); Windows'
kernel executes the `_LPI` states through HAL -> Hyper-V -> TrustZone.
Whatever makes TrustZone accept DRIPS under Windows but bounce it from Linux
at EL2 is therefore in Microsoft's HAL/Hyper-V path (or TrustZone only
accepting it from Hyper-V), not in Qualcomm's driver.

**Hypothesis (18 October): the request goes out as retention.**
`psci_cpu_suspend_enter()` only does a real power-down (`cpu_suspend()` with
a resume address) when `psci_power_state_loses_context(state)` sees the
StateType bit (bit 30 extended format, bit 16 original). `0x0200C354` (and
the DSDT's `0x4`/`0x50`/`0xC300`) has neither, so Linux calls CPU_SUSPEND
with entry point 0, as a retention state. A TrustZone that needs a resume
address for system collapse would refuse or no-op that, which matches the
millions of immediate returns at EL2. Test: the `el2-dripspd` entry
(`0x4200c354`). `tools/experiments/el2-probe.sh` now also records histograms of the
`power_state` passed to and the value returned by `psci_cpu_suspend_enter()`
(kprobes).

**Modern Standby notifications go to the PEP too (18 October).** Besides
the EC (`LDOS`, `RESP`) and GPIO (44 `MODS`, 49 `HPDC`) writes, every phase
of PEP0's Modern Standby `_DSM` writes `{"MSBN", phase}` to
`\_SB.PEP0.FLD1`, a `GenericSerialBus` field on `\_SB.ABD` (`QCOM0427`,
`qcabd.sys`, "Qualcomm ACPI Bridge Device", channel 5), which forwards it to
`qcpep8380.sys`. The PEP stores the phase and, on `MS:MS+`/`MS:MS-`, pauses
or restarts one of its own timers, sends `in_standby = 1/0` to the ADSP over
GLINK (`APPS_ADSP_PWR_LMTS_GLINK_PORT`), and fires `ExNotifyCallback`
(`\Callback\QcDeepStandby`, Qualcomm's modem/WLAN "Deep Standby"). Nothing
reaches TrustZone, and the ADSP is already ruled out (stopped at EL1, absent
at EL2). Still to try on a DRIPS boot: GPIO 44/49 as the `_DSM` drives them
and the qseecom UEFI app unbound (`tools/experiments/el2-probe.sh mods noqsee`).

**DRIPS with the power-down bit at EL1 (18 October, `drips-pd`,
`0x4200c354`):** PSCI returns 0 for all 95 requests (cores/clusters as
before: a few `-1` on cluster states, the OSI race), system domain entered
once, `aosd`/`cxsd`/`ddr` still 0. Under Gunyah the StateType bit changes
nothing; the EL2 run (`el2-dripspd`) is the one that tests it against
TrustZone. Note: the default DT reserves GPIOs `<35 1>, <44 4>`, so GPIO 44
(`MODS`) needs a DTB with `<35 1>, <45 3>` (`book4-drips-pd-gpio44.dtb`).

Kernel bug found on the way (18 October, 7.2.7): unbinding
`qcom_qseecom.uefisecapp.0` (`efivars: Unregistered efivars operations`)
with efivarfs still mounted, then suspending, oopses on resume in
`efivar_lock` (`efivarfs_unfreeze_fs` -> `efivar_entry_size`, from
`filesystems_thaw`): efivarfs resyncs without checking that the efivars
backend still exists. Unmounting efivarfs in the shell is not enough (services
keep it mounted in their own namespaces), so that test is dropped.

**TrustZone's answer at EL2 (19 October, `el2-dripspd`, `0x4200c354`):**
`psci_cpu_suspend_enter()` returns **-EOPNOTSUPP = `PSCI_RET_NOT_SUPPORTED`**
for the system-level request 622 493 times in one 30 s suspend (plus 16
-EPERM = `DENIED`); core and cluster states return 0 (clusters occasionally
`DENIED`, the OSI race). Under Gunyah (EL1) the same value returns 0 and
nothing collapses. The value passed Linux's extended-format check (bit 30
would be rejected otherwise), so TrustZone understands the format but does
not support a system-level power state with this StateID for the OS. Windows'
DRIPS therefore reaches TrustZone in some other form: Hyper-V composing a
different request, a different PSCI/SMC call, or a state TrustZone accepts
only from the hypervisor. Next: SS1/SS2 at EL2 (`el2-ss1`, `el2-ss2`) to see
whether any system-level StateID is supported.

**Hyper-V and Windows' kernel (19 October).** `hvaa64.exe` (no public
PDB) and `ntoskrnl.exe` (public PDB) contain the same Microsoft PSCI library
(`PsciLibraryInit`, `PscipInitDiscoverFeatures`, `PsciCpuSuspend`,
`PsciDecodeStateId`; Hyper-V's PSCI function table at `0xf800000066e0`).
- Windows: `HalpProcessorHaltPsciCpuSuspend(&power_state)` ->
  `PsciCpuSuspend(power_state, entry iff StateType bit, ctx)`, value
  unchanged, sent as HVC (`HalpPowerPsciHvcHandler`) under Hyper-V.
- Hyper-V: idle request type 5 -> `FUN_f8000022adc8` ->
  `FUN_f800002f6a68` = `CPU_SUSPEND(0xC4000001, power_state, ...)`, value
  unchanged (`FUN_f800002f6a40` only decodes the StateType bit). A core going
  offline uses `CPU_SUSPEND(0x10003)` or `CPU_DEFAULT_SUSPEND`.
- PSCI calls Hyper-V ever makes: CPU_ON/OFF/SUSPEND/DEFAULT_SUSPEND/FREEZE,
  SYSTEM_OFF/RESET/RESET2, MEM_PROTECT; **never SET_SUSPEND_MODE** (only
  probed with PSCI_FEATURES; OSI is treated as unavailable without it). In
  ntoskrnl `PsciSetSuspendMode` is reached only from
  `HaliSetSystemInformation` class 0x11 (no caller found yet).
So under Windows TrustZone most likely stays in its default
(platform-coordinated) mode, while Linux at EL2 switches it to OS-initiated
mode (`cpuidle-psci`). Hypothesis: Qualcomm's TrustZone supports DRIPS only
in PC mode, hence `NOT_SUPPORTED` under OSI. Test: an EL2 DTB without the
PSCI power-domain hierarchy, with core/cluster/DRIPS as flat CPU idle states
and the RSC flushing on the last CPU (cpu_pm) instead of the system domain.

**EL2, no PSCI hierarchy (19 October, `el2-pc`, flat states C4 / CL5
`0x01000054` / DRIPS `0x0200c354`):** TrustZone answers `DENIED` (-EPERM)
to DRIPS 900 411 times and to CL5 9 288 395 times (23 successes); C4 returns
0. So `0x0200C354` without the StateType bit is a state TrustZone knows (the
earlier `NOT_SUPPORTED` was for `0x4200C354`), and `DENIED` is OSI-style
coordination: TrustZone appears to stay in OS-initiated mode (it refused the
switch to PC at boot) and refuses cluster/system requests from a CPU that is
not the last in its domain. Next: OSI hierarchy + `0x0200c354` with the
return-value probe (`el2-drips`).

**EL2, OSI hierarchy, DRIPS `0x0200c354` (19 October, `el2-drips`): TrustZone
accepts DRIPS.** `CPU_SUSPEND(0x0200c354)` returns 0 for 690 627 calls in a
~30 s suspend (6 `DENIED`), cores and clusters as usual. The right request is
therefore Windows' value without the StateType bit, in OS-initiated mode.
The 690 602 system-domain entries against ~17 000 timer and ~12 000 IPI
interrupts suggest most calls return quickly, and `aosd`/`cxsd`/`ddr` stay 0.
The later PSCI probe measured the quick returns directly, alongside a few
calls that lasted nearly the whole suspend. Next at the time: measure each
call and inspect the wakeup IRQ (`el2-probe.sh lat`).

Timing at that stage used frozen s2idle timekeeping, so it could not measure
per-call latency there. The later `psci-probe` used the architected counter
instead. Awake with the display off, accepted DRIPS calls last 4-65 ms, but nothing collapses
while devices are active. CPU 0 had the EL1 virtual timer left enabled and
expired at EL2 (`CNTV_CTL_EL02=5`, `tools/power/timer-check`); disabling it
changed nothing. `tools/power/gic-pending` (GIC pending state at every
`CPU_PM_EXIT`) shows eleven SPIs pending at **every** return from deep idle
(572 158 of 572 158): the dp/dm HS-PHY wake lines of all four USB
controllers (PDC 11, 15, 49, 50, 58, 60, 61), `pcie4` msi0 (SPI 156), the
QUP SEs at `a98000` (SPI 806, Bluetooth UART) and `894000` (SPI 813), and SPI
352; PPI 27 (EL1 virtual timer) at 84 %. Linux never fired them. Next: are
they disabled-but-latched, and does clearing them (`gic-test.sh clear`) let
the collapse through?

Clearing pending-but-disabled interrupts before every entry removes six of
the USB lines (stale edges); SPI 352, 806, 813, 156 and 533 re-assert at once
(disabled in Linux, so a level held by the hardware). Entries still ~250 000.
Disarming CNTV/CNTP_EL02 at every CPU_PM entry/exit (they were never found
armed again) doesn't help either: PPI 27, enabled because KVM requests it as
the host vtimer, is still **pending and enabled at 77 % of CPU_PM entries**
(238 192 of 309 424) though Linux handled it once all boot. Next: disable
and clear PPI 27 at every entry (`gic-test.sh clear ppi27`).

With PPI 27 disabled it is gone, yet ~220 000 entries remain and at 97 % of
`CPU_PM_ENTER`s nothing enabled is pending. Still asserted (disabled in
Linux): SPI 806 (`a98000`, Bluetooth UART), SPI 813 (`894000`, the debug
UART), SPI 156 (`pcie4`, Wi-Fi), SPI 533 (`usb_1_ss2` dp HS-PHY) and **SPI 352
(INTID `0x180`), the Secure Processor `\_SB.SPSS` (`QCOM0C8D`)**, which Linux
has no driver for. The PEP's `_DSM` subsystem list (`SUBI`) is adsp, cdsp,
**spss**, and `qcsubsys_ext_spss8380.inf` sets
`SubsysUefiLoadedImageAction=1`: UEFI loads and starts SPSS (`RSPU.bin`) and
the Windows driver adopts it. Under Linux it would run, unattended, with
its interrupt raised, and never be put to sleep. Next: its SMEM sleep stats
(`tools/power/spss-check`, `tools/experiments/spss-check.sh`).

SMEM has no per-subsystem sleep stats here (every host falls back to the
same global items 602-631, none of them sleep stats). TrustZone does manage
SPSS as PAS 14 (`qcom_scm_pas_supported(14)` = 1), and
`qcom_scm_pas_shutdown(14)` returns 0, but SPI 352 stays pending at every
exit and the bounces are unchanged (273 895 accepted DRIPS calls, counters
0). SPSS is not why TrustZone returns at once. Last check of the
pending-line idea: silence Bluetooth, the debug UART and Wi-Fi together
(`tools/experiments/quiet-lines-test.sh`).

Unbinding Bluetooth and both UARTs and removing Wi-Fi doesn't deassert their
lines (unbinding doesn't reset the hardware's interrupt status), and the
bounces are unchanged (242 908). Since the GIC doesn't turn disabled
interrupts into wake requests, and the same lines are asserted at EL1 where
DRIPS is held, the EL2 bounce path ends here.

**Windows' DRIPS entry does no setup.** The PEP's `platform.DRIPS` callback
(`PepIdleEnterSysCollapse`, `FUN_140012ce0` -> `FUN_140020678`) only takes a
stable snapshot of the sleep-stats records for the `NoHWDrips` check. The
collapse depends on state set up earlier, at boot or as devices go to sleep.

**Regulators Linux never votes.** `rpmh-regulator` can't read state back, so
a regulator without a Linux consumer stays "unknown", `regulator_late_cleanup()`
skips it, and it keeps UEFI's last vote on the HLOS DRV. 18 are in that
state here. Nine of them are ones the PEP has off while their device sleeps
(`l1c l1d l1i l2c` and `l3d` in `GPU0`'s active recipe, `l3c` for USB3/PCI3
in D3, `l8b` for USB2 in D3, `l6b`/`l9b` for the SD slot). Test: vote them
off (`tools/power/vreg-off`, `tools/experiments/vreg-off-test.sh`).

At EL1 (`drips-noflags`), with those nine voted off: DRIPS entered once and
held, counters 0. Not the blocker. Side effect: on resume the USB QMP combo
PHY `fda000` timed out (`phy initialization timed-out`), so one of them
(probably `l3c`, 0.912 V, "USB3" in the PEP) supplies it although the DT
has no such consumer.

**Other RPMh voters.** `Resources-VRDL` names three DRVs: `HLOS_DRV` 2
(Linux's), `DISPLAY_DRV` 9 (`/icb/arbiter/display`) and `PCIE_DRV` 16. Only
`\_SB.PCI6` (PCIe 6A, the M.2 slot; `_STA` needs `PRP6`, which is only set by a
hot-plug probe) uses `PCIE_DRV` in the recipes. `DISPLAY_DRV` is used by the
display driver itself: `qcdxkm8380.sys` has `MDSS_RSCC_REGS`,
`RsccSendVoting`, `RsccComputeAbVote`, `RsccSetVoltageVoteData`. Linux never
uses the display RSC, yet `disp_cc_mdss_rscc_ahb_clk` and
`disp_cc_mdss_rscc_vsync_clk` are on in hardware with enable count 0: UEFI
started the display RSC and left it running. Next: dump its registers
(`tools/power/rscc-dump`, `tools/experiments/rscc-dump.sh`) for commands left by UEFI.

At EL1 the dump reset the machine on its first read (the previous boot's
journal ends right after the module build; nothing was logged). Under Gunyah
the display RSC isn't mapped for the Linux VM, so Linux can't read it or
vote through it there. A read is only possible at EL2 (where TrustZone's own
protection may still reset), and `rscc-dump.sh` now refuses EL1.

At EL2 (19 October, staged reads): stage 0, `0xAF20000 + 0x0` =
`0x00030000`, an RSC v3.0 ID word, so the address is right and readable
there. Stage 1 (first 0x100 bytes): solver config `0x01040401` (hardware
solver present), `0x80000002` (2 TCSs of 16 commands), and at `+0x20..+0x2C`
the PDC sequencer start/match values and slave ID 1, as in Qualcomm's
downstream display-RSC map (`qcom,tcs-offset = <0x1c00>`, one sleep and one
wake TCS). Stage 2 (a 20 KB sweep of both regions) reset the machine, so
`rscc_dump` now refuses it; stage 3 reads only the two TCSs (`0x1C00`,
stride 672) and names their command addresses from cmd-db.

Stage 3 (19 October, EL2): both TCSs idle (status `0x1`), no command
enabled (`enable 0x0000`), and every MSGID/address/data word is 0: UEFI never
programmed the display RSC, so it holds no vote. (A vote sent and then
wiped would still be in force at the AOSS; rpmh-rsc leaves address/data in
place after sending, so this is unlikely.) **Display RSC lead closed.**

#94 on 15 October (Slim 5x, x1p42100, jglathe 7.2.9-jg-0): s2idle 2.05 W,
`deep` (PSCI system suspend, resumes there) 1.89 W, `qcom_stats` still 0 in
both. Not directly comparable (8-core Purwa, different board). Jens'
`hamoa.dtsi` on `jg/ubuntu-qcom-x1e-7.2.y` has the same empty
`power-domain-system` (`/* TODO: system-wide idle states */`), so DRIPS has
not been tried there either.

## Charging stalls after a plug-in while awake (6-7 October 2026)

Symptom: plugged in while awake, the battery "charges" at ~1 W ("holding"):
stuck at 10 % for an hour on 6 October, on both ports. A brief spike
(~7.5-8 W into the battery) at each plug-in, then almost nothing, while the
laptop draws ~8-9 W: the adapter delivers ~10 W in total despite a 20 V
contract. Later the EC's battery values froze (voltage identical to the
microvolt for 10 minutes) until a reboot.

Pattern over 5-7 October (Arch, patches 0001-0003):

| plug-in | negotiation | result |
|---|---|---|
| lid closed (wake, resync, sleep again), 60 W | only `PD contract 20000 mV` | charged overnight, 58 -> 99 % and to 100 % |
| awake, 65 W (x3, both ports) | `request 1 failed: -110`, then 5 V, then 20 V | stuck at 10 % |
| awake, 60 W | same sequence | unclear (readings frozen) |

When the charger arrives during sleep, the PD firmware has already
negotiated 20 V by itself before the driver looks, so the driver sends no
request. Awake, the driver requests within milliseconds, the S2MM006 has not
settled, the request times out (`samsung_emuec_request_pdo`, 20 x 100 ms),
the port sits at 5 V and our retry (`patches/0001`) gets 20 V a second later.
**Hypothesis:** the EC's battery charger keeps the input limit it set for the
5 V step (~15 W) and does not follow the later 20 V renegotiation. The
charger is probably not at fault (the 60 W one charges on the sleep path;
the 65 W one was only tried awake), not proven.

Workaround: plug the charger in with the lid closed.

0004 installed on Arch (7 October, `pd_grace_ms` 3000): awake plug-in of the
65 W charger now gives `5000 mV` at attach and `20000 mV` 3.1 s later on the
**first** request (no -110, no retry). The 5 V step remains: awake, the
firmware does not raise the contract by itself within 3 s. Whether the
battery now charges is still to be measured. While a charger is connected
the EC does not refresh the battery values at all (identical for minutes,
also on 7 October), so `charge-test.sh` compares before plug-in with after
unplug.

**0004 does not fix it** (7 October, 15:18, Arch, 65 W charger, awake,
`charge-test.sh awake-0004 20`): clean negotiation (5 V at attach, 20 V /
3.25 A on the first request 3 s later), yet 80 -> 79 % in 22 minutes
(-36 mAh, about -1.6 W into the battery). Still open: the same 65 W charger
on the sleep path (it has never been seen charging this machine; it works
with other machines), or the 60 W charger awake, to rule the charger out.
If the awake path is confirmed: [handoff-windows-scdt.md](handoff-windows-scdt.md).

Battery trip point (Windows' only extra EC write at a plug-in, `_BTP` to
0x91-0x92), 8 October, 65 W, awake, 0004, `ectool.py btp-plugin` 15 s
after the plug-in: charge-test printed 95 -> 87 %, -11.4 W, but **that
result is invalid**: the "before" 95 % was stale (unchanged since an earlier
event), the reading jumped to 87 % at the plug-in itself (10:39:37) and
then did not move for the whole test, nor for 20 minutes on battery
afterwards (87 %, -79 mA, 17.12 V, constant). So the EC's battery block
seems to refresh **only at power events** (plug-in, unplug, maybe resume),
on battery as well as on AC, not just "freeze while a charger is
connected". The trip point test says nothing either way.

Cause found the same day: **the driver caches, not the EC.** `ectool.py
battery` read live values (rate 562 -> 460 mA, voltage 16623 -> 16616 mV
between two runs) while sysfs stayed at -122 mA / 16.75 V.
`samsung-galaxybook-ec` reads the EC battery block only at probe and from
its interrupt, which the EC raises for plug/unplug only. Fix:
[patches-galaxybook-ec/0001](../drivers/anatase/patches-galaxybook-ec/0001-samsung-galaxybook-ec-refresh-battery-on-read.patch)
(re-read when older than 1 s, like the ACPI battery driver), installed with
`install/update-galaxybook-ec-module.sh`. **All earlier charge-test results
are suspect**: their "before" value was whatever the last plug/unplug
event left, and "during" readings never moved. The awake-plug-in "stall"
(1-2 W) must be re-measured with the fix before anything else. Fix installed
on Fedora and Arch on 8 October: values now change between events.

First valid awake measurement (8 October 11:43, 65 W, Arch, 0004,
`charge-test.sh awake-fixed 24`, readings live): contract 20 V / 3.25 A
after 3 s, then battery current 14-66 mA for ~5 min and a steady
**~300 mA (~5 W)** after that; 78 -> 80 % in 24 min, **3 W average**. The
awake stall is real. Next: the same measurement for a plug-in during sleep
(lid closed, plug in, open after a minute) to compare the current.

Sleep attempt (12:10, `asleep-fixed`): the plug-in woke the machine
(patches/0003) and the contract (20 V / 2.99 A) was negotiated after
resume, so it was another awake plug-in: 79 -> 82 % in 21 min, ~200-300
mA, 5.2 W. Both valid runs were at **78-82 %**, where the charger may
already be tapering, and the earlier "sleep plug-in charges fine" came from
stale readings too. Decisive next test: awake plug-in **below ~50 %**
(`charge-test.sh awake-low 20`); ~20 W or more = nothing broken, ~5 W =
real problem.

Real sleep charge (12:34-13:50, lid closed, attached during sleep, live
readings since the fix): 82 % -> about 92 % in 76 min (back-calculated from
88 % after ~19 min awake at -540 mA), **~5 W, the same as awake** at this
level. So above ~80 % sleep and awake charge alike; the "awake stall" was
most likely stale readings plus the normal top-end taper. The below-50 %
awake test remains the confirmation. Both awake failures so far are with the 65 W charger;
next: the 60 W one awake without EC writes (`charge-test.sh awake-60w`).

**Fix B, what the DSDT says** (7 October; Fedora's `~/src/acpi/dsdt.dsl`,
the 14" machine's own dump). `EC2.sys` serves vendor operation region
`MCU1` (space `0xA0`, in `\_SB.ECTC`) with four fields: `BTPT`
(`BTPThreshold`, EC command 0x06), **`CBDT` (`CableDetect`, EC command
0x0d)**, `RESP` (Modern Standby phase, logged only) and `PSRC` (read in
the `_Q51`/`_Q52` charger events). The only writer of `CBDT` is
**`Method (SCDT, 1)`** ("set cable detect": logs `SCDT:<value>`, then
`CBDT = Arg0`), and **nothing in the DSDT calls `SCDT`** (nor `SBTP` for
`BTPT`): a Windows driver or service evaluates `\_SB.ECTC.SCDT` directly
with a 32-bit value. Next: find that caller on the Windows partition
(binaries containing `SCDT` / `\_SB.ECTC`, likely a Samsung service or a
Qualcomm charger/UCSI driver) and the value it passes, then try EC command
0x0d with it after an awake plug-in (`tools/ec/`, `charge-test.sh`). Also
in the DSDT: region `EMOP` (space `0x9C`: `DROL`, `PROL`, `CHGS`, `CHTY`,
`CCST`, `HPDS`, `MUXV`, ...: USB-C and charger state) and `BMOP` (space
`0x9E`: `SOC`, `CHST`, `VOLT`, `CHGC`, ...: battery manager), served by
other Windows drivers; the `SCDT` caller probably reads `CHTY`/`CHGS`.
The only EC mailbox call in the DSDT is `CMDD (0xEE, ...)`.
Searched the Windows partition (read-only, 7 October): no driver in
`DriverStore`/`drivers` and nothing under `Program Files/Samsung` contains
`SCDT` or `\_SB.ECTC`, as text or as the ARM64 immediate pair for 'SCDT'.
There are **no SSDTs**: Fedora's `~/src/acpi` holds the complete dump
(APIC, BGRT, CSRT, DBG2, DSDT, FACP, FPDT, GTDT, IORT, MCFG, PPTT, TPM2,
XSDT), so no ACPI table calls `SCDT` either (the DSDT's `External`
declarations are disassembler artefacts), and neither do Samsung's Store
apps (`WindowsApps`). `SCDT`/`CableDetect` may well be unused on this model,
which would make fix B a false lead. To settle it: in Windows, watch the
firmware's debug output (`SCDT` logs `SCDT:<value>` through `ADBG`) while
plugging in a charger. `ADBG` goes to `\_SB.SAFI.PRNT`: the string is
written to region `ECM2` (0x9F) and signalled with `Notify (SAFI, 0x89)` to
Samsung's "Samsung Firmware Interface" driver (`SAM0701`), only if it has
registered (`AVBL`), so DebugView will not show it; the capture has to come
from that driver. Steps for a Windows session:
[handoff-windows-scdt.md](handoff-windows-scdt.md). Only worth it if 0004
does not fix charging.

**Fix B is dead: Windows never calls `SCDT`** (8 October, Windows, 65 W
charger). The SAM0701 driver is `SafiDrv.sys` (service `SafiDrv`, oem27.inf,
2.12.27.700); `EC2.sys` is service `EC2` on `SAM060B` (oem79.inf,
15.27.1.994). Contrary to the guess above, SafiDrv passes every firmware
message to `DbgPrintEx` as `ADBG: <text>`, so **DebugView (elevated,
"Capture Kernel" + verbose: `Dbgview /k /v /l <file>`) shows all firmware
debug output** (truncated to ~15 characters). An ETW trace of the nine
provider GUIDs found in SafiDrv/EC2/EmuEC/UcmEm plus
`Microsoft-Windows-Kernel-Acpi` ran alongside; it contains no `SCDT`
either. Raw captures: `C:\scdt\` (`dbgview1.log`, `dbgview2.log`,
`scdt1/2.etl`).

| plug-in | firmware messages around it | `SCDT` |
|---|---|---|
| awake, lid open (97 %) | `GDRO>0x2`, `GPRO<1`, `Unknown event`, `CSFI=0x7A`/`DSBB=0x7A` (with hex buffers starting `43 58 7a 00`), `_Q66`, `_STA B1EX=1`, `_BTP<S…`/`_BTP<T…`, `NTCA=0x42`, `NTCA=0x84` | never |
| lid closed, in Modern Standby (`MS:DisplayOff`, `MS:MS+`, `MS:LPS+` logged) | same set: `LPS-`/`MS-`, `GDRO`/`GPRO`, `_Q66`, `_BTP`, `CSFI`/`DSBB`, `NTCA=0x42`, back to `MS:MS+` | never |

What those messages are (DSDT decompiled in Windows with Intel's
`iasl-win-20260408`, line numbers in that `dsdt.dsl`):

- **`_BTP` is the only EC write at plug-in.** After every `_Q66`
  (`Notify (BATC, 0x80)`) Windows' battery driver re-reads `_BST` and calls
  `_BTP` (~1368): first with 0, then with a value just below/around the
  remaining capacity (`RCAP` 0xDA4 = 3492 mAh, trip points 3437/3473/3474/3510).
  `_BTP` byte-swaps the 16-bit value and writes it to **`\_SB.ECTC.BTPC`,
  EC RAM offset 0x91-0x92** (region `ECR`, space 0xA1, the same map as
  `B1ST` 0x84, `LDOS` 0x89; high byte at 0x91). Standard Windows battery
  behaviour (a capacity alarm for the next status change); Linux on device
  tree never writes it. Probably not a charge-current control, but it is
  the one EC write Windows makes there that Linux does not, and cheap to try
  after an awake plug-in (`tools/ec/`, `charge-test.sh`).
- **`CSFI` / `DSBB`**: `CSFI` (~59672) passes a buffer to `\_SB.SAFI.DSBB`,
  a mailbox to SafiDrv (`Notify (SAFI, 0x87)`, waits for the reply). The
  buffers are Samsung settings calls in the `samsung-galaxybook` format
  (`43 58` = 0x5843, `7a`, `82`, ...): `82 e9 91` (reads as "get battery
  charge-control threshold" in that driver's terms, reply 0 = no limit),
  `82 a6 39`, `82 a6 42`, `82 88 4c`. Samsung's software reading settings,
  nothing charge-related is set.
- **`NTCA`** (~58335): logs and `Notify (\_SB.SCAI, Arg0)`; a Samsung
  notification, not an EC access.
- **`GDRO` / `GPRO`** (~59293): only read the data/power role from `EMOP`
  (`DROL`/`PROL`, served by EmuEC); `GDRO>0x2` at plug-in, `0x0` on unplug.
- **`Unknown event`**: `EVTQ` (~57975) got an EC event number other than
  0x51-0x54, 0x60, 0x61, 0x66, 0x7c at the plug-in; the charger events
  `_Q51`/`_Q52` (which read `PSRC`) did **not** run.

Fix ideas: (A) after attach, give the firmware a grace period (~3 s) to
negotiate on its own and request only if it is still below the best PDO,
so the awake path looks like the sleep path; (B) if not enough, tell the EC
about the contract as Windows does: EC2.sys's `CableDetect` handler sends
EC command `0x0d` (two-byte value), see below.

Test: [`tools/power/charge-test.sh`](../tools/power/charge-test.sh) LABEL
[MINUTES] waits for the plug-in (awake or during sleep), records the
contract and the battery every 10 s and reports capacity gained, average
power into the battery and whether the readings froze. Run below ~80 %:
awake vs. asleep, 60 W vs. 65 W, then again with fix A.

### Why awake charging stalls: nobody sets the charger's input limit (29 October)

**The stall is real at low charge.** 29 October, Arch (`book4s`), 65 W
charger plugged in awake at 16:33 (`request 1 failed: -110`, 5 V, then
20 V / 3.25 A), measured at **7 %**: at idle the battery current is
0-0.17 A (~1-2 W). Under CPU load (6 busy loops) the driver reports
`Charging` with +2.5-3.4 A, but the battery is **discharging**: voltage
14.6 -> 13.1 V and `charge_now` 210 -> 105 mAh in about a minute.
`samsung-galaxybook-ec` loses the direction while AC is online, so Omarchy's
widget shows "charging" under load and "holding" at idle. Either way the
laptop draws only about **5-7 W** from a 65 W contract: an input limit,
not a battery limit.

**What Windows does that Linux does not.** The DSDT's `EMEC` (`SAM0604`,
the S2MM006 device) is served by `EmuEC.sys` (`emuec.inf`, 492 144 bytes;
also owns SBS addresses 0x09/0x0B on `IC21` = I2C 0x890000, disabled in our
DT). After every contract its `SetSnkMaxInputCurrent_to_battery`
(0x1400366d8) computes the limit from the PDO (mV x mA, 95 % margin;
`Calculate_Limit_Watt`) and hands it to the EC through 0x14002eca0:

| EC ext. command | `EmuEC.sys` name | payload | sent |
|---|---|---|---|
| `0x90` | `SecEcSetInputChargeValue` (0x140005928) | input current, mA, LE16 | ramp 490 mA (0x1ea), 200 ms, 1300 mA (0x514), 200 ms, then the limit; default 1500 / 2000 mA by cable type |
| `0x91` | `SecEcSetTAInfoWatt` (0x140005a58) | [adapter W, adapter mV / 100] | with each 0x90 |

Both go through IOCTL `0x30800` (16-byte buffer, byte 0 = command) to
`EC2.sys`, which for commands >= 0x80 runs `SecEne9058KbcSendExCmdFull`
(0x1400066a0): parameters to XDATA F480.., command to FF10. That is the
mailbox `ectool.py` already drives for 0x88/0x89. Its length table at
0x14000c5a0 has `90 02 00 00` (2 in, 0 out); length 0 means the default 2
bytes, so 0x91 also takes 2. **Linux never sends 0x90/0x91**, so the
charger keeps whatever limit it had; 490 mA at 20 V (~9.8 W, ~7-8 W after
conversion) matches the measured draw. When the charger was present at boot
or before sleep, UEFI or the EC's own default may have set something
better, which would explain the earlier "sleep charges fine" readings.

Test: [`tools/power/inputcur-test.sh`](../tools/power/inputcur-test.sh)
[FINAL_MA] [W] [MV] (default 3000 65 20000; sudo for the EC only) records
the idle battery current, sends Windows' ramp with
`ectool.py inputcur MA W MV`, then records again. Several amps at idle
afterwards = cause confirmed.

First run (29 October 18:03, 4 %, 65 W, contract made awake at 16:33):
idle current 0.11-0.20 A before. Only the first step went out (0x90 490 mA
+ 0x91 65 W / 20 V); the next one found the mailbox still busy after
31 ms (`ex_cmd` now waits up to 1 s). Even so, 30 s later: **1.13-1.26 A
at idle, battery voltage 14.75 -> 15.07 V** (rising, so real charging),
~18 W into the battery instead of ~2.5 W. More than 490 mA x 20 V can
carry, so the EC seems to act on 0x91 (adapter watts) or does not take 0x90
as a plain input-current cap.

**Full ramp (18:06, 5 %): confirmed.** Before 1.17-1.28 A (left from the
first run); after 490 / 1300 / 3000 mA with 65 W / 20 V each time:
**1.579-1.580 A, flat**, voltage 15.20 -> 15.25 V, 5 -> 7 % in 2 minutes,
~24 W into the battery. A flat current means the battery's constant-current
phase now limits it, not the input. `EmuEC.sys` also has a charge-current
command (`mboxLiCACheckChargingCurrent`, `CMD_CHG_CUR`,
`VAL_CHG_CURR_1808`), so Windows may charge at ~1.8 A; not needed for the
stall. Log: `~/inputcur-test-20261029-1806.log`.

**Fix (29 October, installed and working):** after a reboot into the
patched modules, an awake plug-in at 21:17 logged `charger input limit
2850 mA (15 W, 5000 mV)` for the 5 V step and `3087 mA (65 W, 20000 mV)`
0.4 s later for 20 V, no errors (battery at 98 %, so no current test yet;
expect ~1.5 A at idle below ~50 %).
`drivers/anatase/patches/0005` makes the `samsung-emuec` supplies list
`samsung-galaxybook-battery` in `supplied_to`;
`patches-galaxybook-ec/0002` gives the battery an
`external_power_changed()` that picks the best online contract and sends
0x90 (95 % of the contract current) and 0x91, with Windows' 490/1300 mA
ramp on a fresh attach, and logs `charger input limit N mA (W, mV)`.
Open: whether the EC keeps the limit across s2idle (emuec does not report
an unchanged contract after resume, so nothing is resent). The fix was for
`samsung-emuec` to send
0x90/0x91 after each contract (through `samsung-galaxybook-ec`, which owns
the mailbox).

## CPU frequency scaling was off (5 October 2026)

There was **no cpufreq at all** (no `/sys/devices/system/cpu/cpufreq/policy*`):
on X1E the CPU clocks are set by firmware over the SCMI perf protocol, and
the kernel's `scmi-cpufreq.ko` (present in the Anatase build) **has no
autoload alias**, so nothing ever loaded it. Without it the firmware keeps
the cores at its **1.19 GHz** step under any load.

Loaded by hand on Arch (`7.2.7-book4`): three policies (CPUs 0-3, 4-7,
8-11), `scmi` driver, `schedutil`, 710-3417.6 MHz in 13 steps, `boost` 0.
Under load the busy clusters go to 3417.6 MHz and back down when idle.
The boot log's `[Firmware Bug]: Failed to add opps_by_lvl at 3417600 for
NCC1/NCC2` and the `EM: OPP ... is inefficient` lines did not stop it.

| `openssl speed sha256`, 16 KB blocks | with `scmi-cpufreq` | without | |
|---|---|---|---|
| 1 thread | 2 430 MB/s | 846 MB/s | ×2.9 |
| 12 threads (`-multi 12`) | 28 631 MB/s | 11 423 MB/s | ×2.5 |
| idle battery power, 30 s | 5.68 W | 5.68 W | same |

(846/2430 × 3417.6 MHz ≈ 1190 MHz: exactly the firmware's 1190.4 MHz step.)

Fix: [`userspace/modules-load/book4-cpufreq.conf`](../userspace/modules-load/book4-cpufreq.conf)
in `/etc/modules-load.d/`, installed by `install-fedora.sh` and Arch stage 1.
In place on Arch since 5 October; **Fedora still needs it** (same kernel and
modules, so almost certainly also stuck at 1.19 GHz until then).

Power profiles: `power-profiles-daemon` 0.30 has only its `placeholder`
backend here (no `intel_pstate`/`amd_pstate`, no ACPI platform profile), so
switching profiles (Omarchy menu, `powerprofilesctl`) changes nothing. The
Samsung EC does register a platform profile, `samsung-galaxybook`
(`quiet balanced performance`, `/sys/class/platform-profile/platform-profile-0`),
that nothing uses yet.

Tested 5 October (Arch, on battery, `scmi-cpufreq` loaded): 60 s of
`openssl speed -bytes 16384 -multi 12 sha256` per profile, 60 s rest between.

| profile | MB/s | clocks under load | power under load | CPU temp start -> peak |
|---|---|---|---|---|
| quiet | 29 019 | 3417 MHz, all clusters, whole minute | ~37-40 W | 42 -> 85 C |
| balanced | 29 030 | same | ~37-40 W | 46 -> 91 C |
| performance | 28 942 | same | ~39-44 W | 53 -> 96 C |

No measurable difference: same throughput, no throttling in any profile,
the same temperature rise during each run (+23 C in 50 s); the rising peaks
follow the starting temperature (60 s rest was not enough). The battery
current refreshes only every 10-20 s, so the power column is coarse. The fan
was a little louder at the end, consistent with the accumulated heat.
**Left as is**: not wired to the profile switch. A longer run (minutes per
profile, full cool-down) could still show a difference near the thermal
limit or in the fan curve.

## Result (2 October 2026)

**s2idle draws about 1.7 W on this machine, about 6 % of the battery per
hour.** A full battery lasts roughly 16 hours with the lid closed. This is the
same on the Fedora kernel and the Anatase kernel, and under GNOME and KDE.

An earlier figure of "0.2 W" (1 October, written into this repository) was
**wrong**: it came from reading the battery percentage right after opening the
lid, when the EC had not refreshed it yet. UPower's own history
(`/var/lib/upower/history-charge-*.dat`, readable by root) shows what actually
happened:

| date | kernel | desktop | lid closed | UPower history | rate |
|---|---|---|---|---|---|
| 1 Oct | Fedora 7.2.0-61 | GNOME | 13:13-16:17 (3 h 04 min) | 98 % -> 79 % | ~6 %/h, ~1.7 W |
| 1-2 Oct | Anatase 7.2.7-book4 | KDE Plasma | overnight | 100 % -> empty | same order |
| 2 Oct | Fedora 7.2.0-61 | KDE Plasma | 11:51-12:22 | 50 % -> 47 % | ~6 %/h |
| 2 Oct | Fedora 7.2.0-61 | GNOME | 12:29-12:59 | 52 % -> 45 % | higher, short run |
| 2 Oct | Fedora 7.2.0-61 | KDE Plasma | 13:33-17:30 (3 h 57 min) | 67 % -> 42 % | ~6.3 %/h |
| 2 Oct | Fedora 7.2.0-61 | KDE, **airplane mode** (rfkill Wi-Fi + BT) | 17:35-18:03 | 41 % -> 37 % | ~7 %/h: no better |

Nothing broke on 1 October: the full update, the Anatase kernel and KDE are
all cleared. This is simply how far suspend gets on this machine today.

UPower's live history is readable without root:
`busctl --system --json=short call org.freedesktop.UPower /org/freedesktop/UPower/devices/battery_kb9058_battery org.freedesktop.UPower.Device GetHistory suu charge 21600 500`
(the files in `/var/lib/upower/` are written only now and then).

## Charger plugged in during suspend is not negotiated

On 2 October a charger connected while the lid was closed did not charge for
4 hours. On resume `samsung-emuec 1-0033: failed to clear interrupt: -13`
(five times): the S2MM006 interrupt arrives while the I2C controller is
suspended, and no PD contract is made. Plug chargers in while awake.

Cause, from the driver (3 October): `samsung-emuec` has no suspend/resume
handling. The S2MM006 interrupt is level triggered and not a wake source, so
the core holds it during s2idle and replays it early in resume, before the
I2C controller is back; clearing it and the following sync both fail
(-EACCES), the consumer path is never enabled, and nothing re-checks the port
afterwards. Same on Fedora and Arch (same module).

Initial experimental patch (subsequently tested and superseded by v2 below):
[`0002-samsung-emuec-resync-after-system-sleep.patch`](../drivers/anatase/patches-experimental/0002-samsung-emuec-resync-after-system-sleep.patch)
masks the interrupt across sleep, arms it as a wake source (charger plug-in
wakes the machine to negotiate; logind should suspend again with the lid
closed) and resyncs the port on resume. For the Anatase kernel,
[`install/update-emuec-module.sh`](../install/update-emuec-module.sh) on
Fedora rebuilds only the module from `~/src/patchwork`, then
`install/arch/sync-kernel.sh` carries it to Arch. Test: unplugged, lid
closed, plug in; with the lid still closed it should charge, and on opening
`status` should read Charging without a replug, with a new "PD contract" line
and no `failed to clear interrupt`. Whether the masked interrupt can wake
the system depends on the msm GPIO irqchip; if it cannot, the resume resync
should still start charging when the lid is opened.

### Test of 0002, 3 October (Fedora, Anatase kernel): crash in sleep

Lid closed 16:51 on battery; charger plugged in with the lid closed. The
patched driver **woke the system** (16:54:46), the port resynced (request 1
-110, then 5 V, then **20 V**), no `failed to clear interrupt`, and KDE
**suspended again by itself** (16:54:59) since the lid was closed. Nothing
more was logged: the machine was found rebooting when the lid was opened at
18:35, with no crash record. Suspend on the charger with the previous module
had worked (2 October). Suspect: the 0002 sleep handling (wake-armed level
interrupt) during the second sleep while charging. **0002 rolled back** on
both systems (`.prev` module); the patched module is kept as
`samsung-emuec.ko.0002` for debugging. Next: reproduce with
`pm_debug_messages` and a short second sleep, or try 0002 without
`enable_irq_wake` (resync on resume only).

### v2, 3 October: wake only on an empty port

[`patches-experimental/0002-v2-...`](../drivers/anatase/patches-experimental/0002-v2-samsung-emuec-resync-after-system-sleep.patch)
arms the wake only on a port with nothing attached at suspend; the interrupt
stays masked otherwise and the port is resynced on resume. It covers both
suspects: the wake-armed level line while charging (no longer armed on the
charger's port) and, if the crash repeats with v2, a sleep while charging at
20 V as such (never tested for long before). Each port logs
`suspend: attached=.. wake=..` (dynamic debug). Tested 3 October, Fedora:
plug-in during sleep woke the machine and negotiated 20 V, then it slept
again (charger port `attached=1 wake=0`); one hour asleep while charging
was fine. **Unplugging the charger during sleep crashed it again** (19:56,
nothing logged after `suspend entry`), although no wake was armed on that
port. During sleep v2 leaves the charger's port as the stock driver does
(interrupt not serviced until resume), so the unplug crash may not be ours
at all: next test is the same unplug with the original module.

**Unplug during sleep crashes regardless of our patch** (3 October): same
crash with the original `samsung-emuec` on the Anatase kernel (20:07) and on
the Fedora fallback kernel with its DKMS drivers (`ene-kb9058-battery`
instead of `samsung-galaxybook-ec`, 20:17). Plug-in and charging during
sleep are fine. Not our patch, not the Anatase kernel, not the EC driver.
Remaining suspects: the USB controllers' wake-up (`a600000.usb`,
`a800000.usb` are wakeup-enabled) reacting to the detach, the USB-C side,
or the hardware itself. Until resolved: **open the lid before unplugging.**

Narrowed further the same evening (Anatase kernel, original driver):

- USB controllers' wakeup disabled (`a600000.usb`, `a800000.usb` and all USB
  devices): still crashes.
- **Every wakeup source disabled except the lid and the power key** (14:
  thermal sensors, ADSP/CDSP, USB, Wi-Fi `mhi0`, keyboard `4-0005`, both
  USB-C power supplies, EC battery/AC): still crashes.
- Nothing in EFI pstore after any of these crashes (`efi_pstore` is loaded
  and EFI variables work on this kernel), so no kernel panic was recorded.

So nothing in Linux wakes up for it, and no panic is logged: the machine
resets or loses power below Linux when the power source changes during
s2idle. Next: does Windows survive a charger unplug in Modern Standby? If
it does, the firmware expects something from the OS before sleep (e.g. a
regulator mode or a USB-C/charger setting); if it does not, it is a
platform bug.

**Windows survives it** (the owner never had the problem there). Looked at in
`EC2.sys` on 3 October:

- The `ResillencyPhase` ACPI operation region handler (Modern Standby
  phases) only logs the value and stores it in the device context; nothing
  reads it again and nothing is sent to the EC. Not the missing piece.
- `CableDetect` and `BTPThreshold` handlers do send EC commands (0x0d and
  0x06, value as two bytes).
- `IOCTL_START_WAKEUP` / `_ONCE` / `IOCTL_STOP_WAKEUP` (from a Windows
  service) send an EC command with a timeout (`"TimeOut %d"`): an **EC wake
  timer**. Decoded 8 October: `{02|03, T/60, T%60}` / `{04, 00}` on the raw
  target 0x62, T one byte, unit unknown
  ([ec-protocol.md](ec-protocol.md#wake-timer-raw-target-0x62-decoded-8-october-2026),
  test: [tools/ec/wake-timer.py](../tools/ec/wake-timer.py)). Not related to the unplug crash, but it is how this machine could
  wake itself up from sleep, which the RTC cannot (useful for
  suspend-then-hibernate).

So what Windows does differently is probably not in EC2.sys: candidates are
the ACPI side (the LPS0/PEP Modern Standby notifications in the DSDT, which
Linux on device tree never runs) or the Qualcomm PEP's PMIC configuration
for sleep. Needs the DSDT (`acpidump` in Windows).

### DSDT (3 October): what Windows does at Modern Standby

`PEP0` (`QCOM0C17`) `_DSM` with the Microsoft Modern Standby UUID
`11e00d56-ce64-47ce-837b-1f898f9aa461`:

| notification | firmware action |
|---|---|
| 3 `MS:DisplayOff` | `ECTC.LDOS = 0` (EC 0x89 bit 1), `GIO0.MODS = 0` (**TLMM GPIO 44**) |
| 4 `MS:DisplayOn` | `ECTC.LDOS = 1`, `GIO0.MODS = 1` |
| 5 `MS:LPS+` | `GIO0.HPDC = 1` (TLMM GPIO 49) |
| 7 / 8 `MS:MS+` / `MS:MS-` | `ECTC.RESP = 1 / 0` (logged only by EC2.sys) |

Linux on device tree runs none of this. Anatase's DTS also reserves GPIOs
44-47, so Linux cannot drive 44 at all.

Tests (Anatase kernel, original `samsung-emuec`):

1. **LDOS only** ([patches-experimental/0003](../drivers/anatase/patches-experimental/0003-samsung-galaxybook-ec-display-off-during-sleep.patch),
   EC write 0x89 added to `samsung-galaxybook-ec`): the EC accepts the write,
   but the bit was already 0 under Linux (never set), so nothing changed.
   Still resets.
2. **GPIO 44 freed** (DTB with `gpio-reserved-ranges = <35 1>, <45 3>`, boots
   fine, so 44 is not secure-protected) and driven low before sleep / high
   after by a systemd-sleep hook ([userspace/standby/book4-mods](../userspace/standby/book4-mods)).
   **Behaviour changes**: after the unplug the blue charge LED goes **off**
   (it stayed **on** in every earlier crash, so the EC had not handled the
   unplug). The machine still reset, apparently **when the lid was opened**,
   i.e. on resume rather than at the unplug.

MODS is clearly the EC's "system in standby" input. The remaining reset looks
like a resume problem after a power-source change during sleep.

Narrowing it down (same evening, gpio44 DTB, original `samsung-emuec`):

| during sleep | wake up on | result |
|---|---|---|
| nothing | battery | fine (every night) |
| plug in | charger | fine (with 0002 v2) |
| unplug, plug back in | charger | **fine** |
| unplug | **battery** | **reset** |

With journald syncing every second
([tools/power/journal-sync.sh](../tools/power/journal-sync.sh)) and PM
debug messages on, the last line on disk was systemd freezing the user
slices before suspend; **nothing from the resume reached the disk**, not even
`PM: suspend exit`. The reset happens during the kernel's own resume or
within about a second of it, before userspace runs.

Still open, two candidates: something in the early kernel resume (power
domains, the first drivers) when the power source changed during sleep, or a
hardware brownout at that moment. Next step: a kernel with
`CONFIG_PSTORE_CONSOLE` and a DTB with a `ramoops` reserved-memory region
(free RAM between `0xe36a0000` and `0xff800000` in the current map), so the
last console lines survive a warm reset; an empty region would point to a
power cut instead.

Until then: **open the lid before unplugging the charger.**

Test material: [install/gpio44-test.sh](../install/gpio44-test.sh) (separate
GRUB entry with GPIO 44 freed + the sleep hook),
[tools/power/allwake-off.sh](../tools/power/allwake-off.sh).

## Further isolation, 3 October evening: charging-port driver unbind succeeds

On Arch, `7.2.7-book4`, installed `samsung-emuec` without suspend/resume
callbacks, and no `book4-mods` hook:

| test | charger action | result |
|---|---|---|
| Real s2idle, lid open, power-button wake | unplug during sleep | automatic reset |
| Real s2idle | unplug, reconnect before wake | resumes (owner report) |
| `pm_test=freezer`, 30 s | unplug | passes, resumes on battery |
| `pm_test=devices`, 30 s | stay connected / unplug | passes / resets |
| `pm_test=devices`, `pm_async=0` | stay connected / unplug | passes / resets |
| `pm_test=devices`, charging port `1-0033` unbound | stay connected / unplug | both pass |
| Real s2idle, charging port `1-0033` unbound | stay connected / unplug | both pass |

The PM tests and final real-sleep tests write `mem` directly to
`/sys/power/state`, bypassing systemd sleep hooks. The unbind scripts first
negotiate charging normally, unbind only the charging port, wait 10 s and
check that the separate EC driver still reports AC online and Charging.
The other USB-C port stays bound. The driver is rebound after each successful
test. No automatic sleep workaround is installed.

Real-sleep control: 22:40:25 to 22:41:37. Unplug: 22:42:10 to 22:44:34.
Both logs show `pm_test=none`, `suspend-to-idle`, wake from IRQ 225
(`pmic_pwrkey`), successful resume and rebind. The unplug run's immediate EC
snapshot still said Charging and resume logged an EC read error `-13`;
later checks showed AC and USB-C offline and battery Discharging. An EC
read error therefore does not by itself explain the reset.

This supersedes the earlier inference that absent journal/pstore records
locate the reset below Linux. Lid movement, actual s2idle entry and parallel
PM callbacks are not required for the device-test failure. Reset timing is
uncertain: the delay observed by the owner cannot establish whether the
initial fault happens at unplug or during resume.

**Strong suspect: `samsung-emuec` activity or the USB state it establishes.**
Unbinding removes its IRQ handler and cancels work, but also calls
`samsung_emuec_detach()` while hardware is awake. That changes USB role,
orientation, retimer and mux and unregisters the partner. The tests do not
separate those effects or identify a faulty function. The real-sleep result
is one successful unplug run; lid-driven systemd suspend and other ports or
peripherals remain to be checked with any eventual workaround.

Next: separate event quiescing from pre-suspend USB detach with a targeted
`samsung-emuec` module experiment. A full kernel rebuild for persistent
console logging is deferred. See the [Fedora handoff](handoff-fedora-suspend.md)
for the build baseline, proposed experiment and test sequence.

### Reproducing the isolation tests

The tested scripts are now under `tools/power/`. These are interactive
hardware diagnostics, not an installed fix: save work first because the
failing variants can reset the machine. Use the built-in display, keep the
lid open, and connect the charger before each run. Avoid docks or external
displays for the unbind experiments, which temporarily detach that port's
USB role and mux as well as its driver.

| script | difference from the baseline |
|---|---|
| [pm-freezer-test.sh](../tools/power/pm-freezer-test.sh) | freezes processes, leaves devices operational |
| [pm-devices-test.sh](../tools/power/pm-devices-test.sh) | suspends devices, pauses 30 s, resumes automatically |
| [pm-devices-serial-test.sh](../tools/power/pm-devices-serial-test.sh) | devices test with `pm_async=0` |
| [pm-devices-no-pdic-test.sh](../tools/power/pm-devices-no-pdic-test.sh) | devices test with charging-port driver unbound |
| [s2idle-no-pdic-test.sh](../tools/power/s2idle-no-pdic-test.sh) | real sleep with charging-port driver unbound |

Each accepts `control` (leave charger connected) or `unplug`. For example,
from the repository root:

```sh
sudo bash tools/power/s2idle-no-pdic-test.sh control
# Only after the control returns normally:
sudo bash tools/power/s2idle-no-pdic-test.sh unplug
```

Follow the script's timing instructions. The `pm-*` tests return
automatically; the real-sleep test requires a brief power-button press to
wake. If a control fails, stop before the unplug run. Scripts check s2idle
and the initial charging state, record before/after state, and restore
changed PM settings and driver bindings on normal return or a handled
error. A reset bypasses cleanup; a normal reboot binds the driver again.
They call the kernel directly and do not run systemd sleep/lock hooks.

Logs are written beside the scripts and ignored by Git; inspect/redact
kernel logs before sharing because they can contain network identifiers.
The original local captures from this investigation remain in
`~/book4-power-tests/`. Scripts were exercised on the hardware as recorded
above; no permanent sleep configuration or kernel/module change was made.

## How to measure

- **UPower history** is the most reliable record: timestamped percentage, kept
  across reboots.
- [`tools/power/drain-test.sh`](../tools/power/drain-test.sh) reads
  `charge_now` before and after one lid-closed suspend. The EC refreshes the
  battery values late after resume, so it waits 60 s; still prefer runs of an
  hour or more, and unplug the charger a few minutes before starting.
- Ignore the percentage shown in the first minute after opening the lid.
- [`tools/power/sleep-drain.sh`](../tools/power/sleep-drain.sh) does the
  same and also logs the deep-sleep evidence: `qcom_stats` counters and the
  system power domain's s2idle entries.

## Board power in sleep: what Windows' PEP switches (23 October)

Daily EL2 sleep is ~0.9 W (sleep log, `cxsd` ~100 %). Compared with the
PEP's per-device recipes (`~/src/book4-acpi/pep-summary.txt`,
`tools/power/pep-dump.py`) for the rails Linux keeps on:

- `LDO10_B` (1.8 V): the SAR sensors (`\_SB.SAR1`/`SAR2`) request it in
  D0 and have no D3 action in these recipes.
- `LDO12_B` (1.2 V): the SD card controller (`\_SB.SDC2`), on in D0, off in
  D3. Both SD controllers are disabled in our DT (no slot on the 14").
- `LDO7_B`: only in the PEP's resource inventory (`PPPP`), no device recipe.
- `VREG_WCN_3P3` (TLMM GPIO 214) and `VREG_MISC_3P3` (PMIC GPIO 6): no
  recipe here drives either GPIO. Other firmware or drivers may control them.
- What Windows does switch off in D3 is what Linux already does in
  suspend: the Wi-Fi controller's PHY rails and clock buffer (ACPI `PCI4` =
  our `pci@1c08000`, address window `0x7c300000`; ACPI `PCI3` is a
  controller this 14" does not use), every USB controller's PHY rails
  (both bound controllers have `power/wakeup` disabled here), UFS.

The recipes alone do not explain the gap to the Vivobook S15's ~0.2 W.
See the [December follow-up](#board-power-paths-on-the-14-inch-book4)
for the device mapping and the current test order.

## Power while awake (23 October)

`tools/power/awake-test.sh` (on battery, hands off, one minute averaged per
setting after 20 s to settle; the EC refreshes `current_now` every 2-3 s, so
a single run resolves about ±0.2 W): idle at EL2, dark theme, brightness
50 %: **5.36 W**. Against that: Wi-Fi power saving +0.06, PCIe ASPM
`powersupersave` +0.20, USB runtime PM -0.09, brightness 25 % -0.07 and
100 % +0.13, all three savings together +0.04 W: nothing beyond the noise.
The OLED panel costs little at any brightness with a dark theme (it only
spends on lit pixels). CPU idle: per core only WFI and `cpu-sleep-0`
(retention, `0x00000004`); the cluster states CL4 `0x01000044` and CL5
`0x01000054` and SS1 `0x02000154` are in the PSCI domains (OSI), their use
only visible in `/sys/kernel/debug/pm_genpd` (root). Next: `screen-off` (the
panel's share) and the cluster-state residency.

## What we know about the sleep state

- **Windows reaches full low power in sleep** (`powercfg /sleepstudy`,
  8 October, sessions of 7-8 October on AC): hardware low-power time is
  ~98 % of each sleep session (e.g. 18 765 s of 19 063 s; 5 452 s of
  5 557 s). So the SoC can power-collapse on this machine; the Linux drain
  is a software problem. Those sessions were on AC, so they give no drain
  rate yet: an hour of battery standby in Windows would.
- **The machine stays asleep.** With `pm_debug_messages` on, one suspend of
  five minutes showed a single wake-up, IRQ 131 = `gpio_keys` (the lid), when
  the lid was opened. No wake-up storm.
- `/sys/kernel/debug/qcom_stats` (`aosd`, `cxsd`, `ddr`) read 0 on both
  kernels, before and after suspend, even since boot. Explained on 14-15
  October: the PSCI system domain is never entered in s2idle and the boot
  votes are never released, see
  [Why the SoC never reaches deep sleep](#why-the-soc-never-reaches-deep-sleep-14-15-october-2026).
- `EC read failed: -13` during suspend and `hwmon62: parent phy0 should not be
  sleeping` (ath12k) on resume appear on both kernels.
- The RTC cannot wake this machine (`/dev/rtc0 not enabled for wakeup
  events`), so `rtcwake` cannot be used for tests.

Not yet compared with other X1E laptops' figures; if they do much better,
the SoC here probably does not fully power-collapse. Something keeps a vote; candidates are the Wi-Fi (ath12k /
PCIe), the USB controllers (three are wakeup-enabled), the display and the
DSPs.

## Next steps

1. ~~Airplane mode~~: done, no improvement. Switching the radios off with
   rfkill does not help; whether the Wi-Fi PCIe link itself matters is still
   open (unbinding ath12k is avoided on this machine).
2. Unbind devices one at a time before suspending (Wi-Fi, USB, ...) and
   compare.
3. ~~Compare with other X1E machines' reports~~: done 15 October, the same
   on an IdeaPad Slim 5x; see the section at the top.

In practice: closing the lid is fine for a few hours; for a night on battery,
shut down.

### 0004 on Fedora (4 October): event quiescing only, driver bound

[patches-experimental/0004](../drivers/anatase/patches/0002-samsung-emuec-quiesce-events-across-sleep.patch)
(PM notifier: interrupt masked and sync/HPD work stopped from
`PM_SUSPEND_PREPARE` to `PM_POST_SUSPEND`, no detach, one resync after),
Fedora `7.2.7-book4`, original `samsung-galaxybook-ec`, charging port
`1-0033`, `pm-devices-test.sh`:

| Test | Result |
|---|---|
| `pm_test=devices`, control | success |
| `pm_test=devices`, unplug | **success**, resumed on battery (AC 0, Discharging), no delayed reset |

Both ports logged `pm: quiesced` / `pm: resumed, resync`. The same test
reset the machine with the stock driver on Arch. So stopping the driver's
event handling across sleep is sufficient in this mode; the detach that the
unbind experiment also did is not needed. Next: real s2idle with the driver
bound ([tools/power/s2idle-bound-test.sh](../tools/power/s2idle-bound-test.sh),
control then unplug, power-button wake, 90 s watch).

| Real s2idle, driver bound, 0004 | Result |
|---|---|
| control (charger connected) | success, 90 s watch clean |
| **unplug during sleep** (asleep 13:52:45-13:55:12, wake by `pmic_pwrkey`) | **success**: resumed on battery, no reset in the 90 s watch, AC 0 / Discharging |

**First real-sleep unplug survived with the driver bound and in normal
operation.** Fix candidate: 0004. Still to do before calling it a fix:
ordinary lid-close suspend through systemd/KDE, repeated cycles, the other
USB-C port, charger plug-in during sleep (0004 does not wake for it; the
port should be negotiated on resume), USB data and DisplayPort after resume,
then the same on Arch.

Everyday checks with 0004 (Fedora, KDE, 4 October):

| Check | Result |
|---|---|
| Lid-close suspend via systemd/KDE, charger unplugged during sleep (14:02:40-14:05:08) | **success**, no reset |
| USB stick plugged in after that resume | enumerated first time (high-speed, `sdb`) |
| On battery, charger plugged in during sleep (14:07:20-14:09:46) | negotiated **20 V on resume, first attempt**, no `failed to clear interrupt`; charges from the lid opening (0004 does not wake for a plug-in) |

(One earlier first plug of the stick after the devices-mode tests failed to
enumerate, `Cannot enable`, and worked on replug; not reproduced after a
real sleep. The `book4-mods` hook logged GPIO 44 changes in these runs but
GPIO 44 was still reserved in the booted DTB, so it had no effect: 0004 alone.)

Other USB-C port (`3-0033`), lid-close unplug: **success** (14:12:07-14:14:30).

**Result: fixed by 0004**, now `drivers/anatase/patches/0002`. The reset needs
the charging driver's event handling to run across the sleep transition
while the power source changes; keeping it quiet from `PM_SUSPEND_PREPARE`
to `PM_POST_SUSPEND` avoids it. Exactly which call in that path brings the
machine down (an I2C access to the S2MM006, a typec/mux/role call, or the
EC side reacting to it) is not identified. Not yet tested: an external
display over USB-C after resume, many cycles over days, Arch.

### Wake for a charger plugged in during sleep (5 October, Fedora)

`patches/0003` (from `patches-experimental/0004`, written on Arch): while
quiesced, the interrupt of a port that was **empty** at suspend is armed as
a wake source; attached ports stay unarmed. Lid-close suspend via KDE:

| # | Setup / action during sleep | Result |
|---|---|---|
| 1 | battery, nothing, 11:30:50-11:41:05 | no spurious wake (both ports `wake=1`) |
| 2 | battery, plug in | woke 11:43:17, 20 V (request 1 -110, retried), KDE re-suspended 11:43:30; Charging on opening |
| 3 | charger, unplug | no wake, no reset; on battery after resume (EC status lags ~20 s) |
| 4 | battery, plug in then unplug | woke for the plug-in (20 V first try), slept again with the charger port `wake=0`; unplug left alone, no reset |

With 0001+0002+0003, a charger plugged in with the lid closed now charges
during sleep. Still to test: Arch/Hyprland re-suspending after the
charger wake (logind instead of KDE).

### CPU frequency scaling on Fedora (5 October)

Same as on Arch: no `cpufreq` until `scmi-cpufreq` was loaded
(`userspace/modules-load/book4-cpufreq.conf` in `/etc/modules-load.d/`).
Then three policies (`policy0/4/8`, 4 cores each), driver `scmi`, governor
`schedutil`, 710-3417 MHz. `openssl speed -seconds 3 sha256`, 16 KB blocks:
**2 435 106k** (about 850 000k without the driver). The fallback kernel
7.2.0-61 ships `scmi-cpufreq.ko.xz` too. `boost` is 0 (the X1E-80-100 can
boost one or two cores to about 4 GHz); left off, an option to try.

## Hibernation (the practical fix)

Until the SoC collapses in s2idle, a night of suspend empties the battery.
`install/arch/hibernate-setup.sh` adds a 16 GiB swap file in its own btrfs
subvolume (priority below zram) and a systemd sleep hook that stops the
ADSP/CDSP before hibernating and starts them after resume (their firmware
doesn't survive power-off). The EFI variable driver is built in, so systemd
stores the image location in `HibernateLocation` and Arch's initramfs
(mkinitcpio `systemd` hook) resumes from it, with no `resume=` on the shared
command line. The PMIC RTC has no wake alarm, so `suspend-then-hibernate` is
impossible; `install/arch/hibernate-lid.sh` hibernates on lid close on
battery, suspends on AC, and hibernates at critical battery. Never boot
Fedora while Arch is hibernated: both mount the same btrfs filesystem.

First try (19 October): the swap file and the `HibernateLocation` path work
(the next boot's initramfs looked for the image at the swap file's offset,
found none, cleared the variable). But the DSP stop ran from a
`system-sleep` hook, after systemd had frozen the user session: stopping the
ADSP removes the sound card, which waits for PipeWire to close it, and the
frozen PipeWire never does, so the machine hung before writing the image.
The DSPs are now stopped by `book4-dsp-hibernate.service`, ordered before
`systemd-hibernate.service` (before the freeze) and started again on resume
(`StopWhenUnneeded`).

Second try (19 October): the service stopped both DSPs, then
`PM: hibernation: hibernation entry`, then the machine reset before a usable
image was on disk (the next boot did not try to resume and `/swap/swapfile`
still had a plain swap signature). Next: `pm_test` stages (`freezer`,
`devices`, `platform`, `processors`, `core`, then `test_resume`) to find the
step that resets (`tools/experiments/hibernate-pmtest.sh STAGE`).
