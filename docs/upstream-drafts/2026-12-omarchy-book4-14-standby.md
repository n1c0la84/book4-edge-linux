# Draft — Galaxy Book4 Edge 14" (and 16") standby power findings for Omarchy

> **Status:** Posted (2026-12-29) — https://github.com/omacom/omarchy-pkgs/issues/7114
> **Target:** Open a fresh issue/discussion on `omacom/omarchy-pkgs` tagging `@birkskyum` (since `omacom/omarchy#15860` is 15"-focused and last active Nov 17, and `#23482` for 16" closed Dec 25), and confirm whether DT/kernel PRs should target `7.3` or the `7.4` rebase (`omacom/omarchy-pkgs#6923`).

---

Hi Birk,

Sharing our Galaxy Book4 Edge 14" (`NP940XMA`, `X1E80100`) `s2idle` standby power series — we cut overnight drain (both Bluetooth and Wi-Fi ON, `cxsd`/`ddr` ~100%) from **0.811 W / 48.1 mA** down to **0.264 W / 15.9 mA (−67%, ~7.9 days standby on ~3000 mAh)**, with several fixes that also apply directly to your new Book4 Edge 16" tree (`#6489` / `0161`).

### Overnight / multi-hour battery sleep progression (EL2, `s2idle`)

| Date | Change | Radios | Duration | Charge | Mean mA | Power | @ `16.86 V` | CX / APSS |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 17–18 Dec | Daily baseline (`7.3.4-book4`) | BT+Wi-Fi | 684 min | 548 mAh | 48.1 mA | 0.811 W | 0.811 W | 13 / 1 |
| 21–22 Dec | Drop `always-on` on `vreg_misc_3p3`, `vreg_l7b_2p8`, `vreg_l12b_1p2` | BT+Wi-Fi | 617 min | 432 mAh | 42.0 mA | 0.708 W | 0.708 W | 12 / 1 |
| 22–23 Dec | Chained camera regulators (`l7b→225→221→99→96`) + `touchpad@40` supplies | BT+Wi-Fi | 633 min | 429 mAh | 40.7 mA | 0.678 W | 0.686 W | 12 / 1 |
| 27 Dec PM | Wire `VREG_WCN_3P3` (`boot-on`, drop `always-on`) → `wcn7850-pmu` | **BT off** | 265 min | 170 mAh | 38.5 mA | 0.637 W | 0.649 W | 206 / 1 |
| 27–28 Dec | `wcd938x`: disable `vdd-mic-bias` in system suspend (`vreg_bob1`) | BT+Wi-Fi | 802 min | 544 mAh | 40.7 mA | 0.686 W | 0.686 W | 88 / 1 |
| 28 Dec PM | Add both Parade PS8830 USB-C retimers (`i2c3`/`i2c7`, matching `2969`) | BT+Wi-Fi | 334 min | 109 mAh | 19.6 mA | 0.329 W | 0.330 W | 207 / 1 |
| **28–29 Dec** | **Add both NXP PTN3222 USB-C eUSB2 repeaters (`i2c2`/`i2c4`)** | **BT+Wi-Fi** | **745 min** | **197 mAh** | **15.9 mA** | **0.264 W** | **0.267 W** | **213 / 1** |

*(With 10 unused UEFI-voted RPMh rails also forced off via `vreg_off` for a 223 min nap alongside `eusb0`/`eusb1`, drain dropped to **0.245 W / 14.3 mA**; we're keeping that separate while measuring the `ps883x` `xo_clk` gating fix below.)*

### Items we can open clean PRs for (including 16" overlap)

1. **Chained camera `regulator-fixed` nodes (14" and 16"):** replaces the 4 permanently-high GPIO hogs (`225`, `221`, `99`, `96`, which `0161` just added on 16" too) with chained regulators under `vreg_l7b_2p8` in Windows `CAMF_RES_QRD.bin` order (`l7b → 225 → 221 → 99 → 96`, 1 ms startup delay). Camera streams ~40 fps across resume and all 5 rails drop to `disabled` when idle.
2. **Book4 Edge 14" standby DT (`x1e80100-samsung-galaxy-book4-edge-14.dts`):**
   - Drop `regulator-always-on` on `vreg_misc_3p3`, `vreg_l7b_2p8`, `vreg_l12b_1p2` (`−6.1 mA` / `−103 mW`).
   - Add `post-power-on-delay-ms = <200>` on `touchscreen@5d` and `vdd`/`vddl` + `200 ms` on `touchpad@40` (silences `i2c_hid_of` `-6` / incomplete report errors when `VREG_MISC_3P3` drops in `s2idle`).
   - Wire `VREG_WCN_3P3` (`regulator-boot-on`, drop `always-on`) → `vreg_wcn_0p95`/`1p9` → `wcn7850-pmu` (`−2.2 mA` / `−37 mW` with BT blocked).
   - Add the two missing `nxp,ptn3222` eUSB2 repeaters (`eusb0` on `i2c2`/`0xb88000` `tlmm 10` → `vreg_l2b_3p0` + `vreg_l3d_1p8`, `eusb1` on `i2c4`/`0xb90000` `tlmm 19` → `vreg_l14b_3p0` + `vreg_l3d_1p8`) onto `usb_1_ss{0,1}_hsphy` (`−3.7 mA` / `−63 mW`, matching 15" and DSDT `UCS0._CRS`).
   - Disable CoreSight `ctcu@10001000` on 14" (mirrors 15" patch `0158`; prevents QDSS clock from holding `cxsd`/`ddr` at 0%).
3. **Small shared X1E kernel patches:**
   - `hamoa.dtsi`: add `qcom,qmp = <&aoss_qmp>` to `sram@c3f0000` so `qcom_stats/ddr_stats` reports live hardware DDR residency on all X1E laptops.
   - `drivers/devfreq/devfreq.c`: pause/resample `trans_stat` accounting while `polling_ms = 0` (clean companion to David's `2997` patch so `0 → N → 0 ms` profiling doesn't credit the paused gap).
   - `sound/soc/codecs/wcd938x.c`: disable `vdd-mic-bias` in system suspend so PM8550 `vreg_bob1` can drop to `use=0` in `s2idle`.
   - `drivers/usb/typec/mux/ps883x.c`: disable `retimer->xo_clk` (`clk3`/`clk4`, two 38.4 MHz PMIC XO buffers) inside `ps883x_reset()` and re-enable it in `ps883x_configure()` when exiting reset (paired with `2450`'s VDDIO stabilizing delay); also skip the redundant clock/regulator unwind on post-reset `probe()` failures and call `ps883x_reset()` in `remove()` to avoid double-disabling `xo_clk` and regulators when already in reset. Live `s2idle-audit` caught both `clk3` and `clk4` staying enabled 24/7 and inside `s2idle` when both USB-C ports are unplugged; verified live on `7.3.4-book4 #13` (`clk3`/`clk4` `0/0` unplugged and after charger plug/unplug, 0 errors).

Also: our `book4-autobrightness` helper releases the ALS claim on `PrepareForSleep` (dropped CX wakes from ~45k/night to ~12/night), and `book4-refresh` drops panel refresh to 60 Hz extended-vblank on battery (`−1.27 W` awake) if either is useful for Omarchy's Snapdragon defaults.

Let me know whether you'd prefer PRs targeted at `7.3` or held for the `7.4` rebase (`#6923`), and which pieces you want split up.

*(Also huge thanks for `2969`, `3113`/`3114`, `#6399`, and `#6407` — verified on 14" (`linux-book4 7.3.4-15`): audio-during-sleep passes cleanly and all 6 LPASS clocks autosuspend to `0` once `clk_summary` isn't waking them via `pm_runtime_get_sync()`.)*

*(AI disclosure: drafted and verified with AI assistance; all measurements collected on hardware.)*
