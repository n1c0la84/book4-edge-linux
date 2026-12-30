# Draft PR — `linux-omarchy-dtbs`: Galaxy Book4 Edge 14" USB-C PTN3222 eUSB2 repeaters

> **Status:** Posted (2026-12-30) — https://github.com/omacom/omarchy-pkgs/pull/7216
> **Branch:** `book4-14-ptn3222-eusb2` (`90a6022`) in `/home/nicola/src/omarchy-pkgs`
> **Target:** `omacom/omarchy-pkgs` `master`
> **Title:** `linux-omarchy-dtbs: Galaxy Book4 Edge 14: add USB-C PTN3222 eUSB2 repeaters`

---

Adds the two missing NXP PTN3222 USB-C eUSB2 repeaters to `x1e80100-samsung-galaxy-book4-edge-14.dts` (mirrors Book4 Edge 15" and Windows DSDT `UCS0._CRS`), keeping `linux-omarchy-efi-signed` in lockstep:

- `pkgbuilds/linux-omarchy-dtbs` (`7.3-219 → 7.3-220`): patch `0177` wires `eusb0_repeater` (`redriver@4f` on `i2c2`/`0xb88000`, reset `tlmm gpio10`, `vreg_l2b_3p0` + `vreg_l3d_1p8`) onto `&usb_1_ss0_hsphy`, and `eusb1_repeater` (`redriver@4f` on `i2c4`/`0xb90000`, reset `tlmm gpio19`, `vreg_l14b_3p0` + `vreg_l3d_1p8`) onto `&usb_1_ss1_hsphy`.
- `pkgbuilds/linux-omarchy-efi-signed` (`7.3-61 → 7.3-62`): lockstep `rebuilt_against.aarch64.linux-omarchy-dtbs = "7.3-220"`.
- `CONFIG_PHY_NXP_PTN3222=m` is already enabled in `linux-omarchy-aarch64/config.aarch64`.

### Why

Without these two repeater nodes, `gpio10` and `gpio19` stay stuck `output-high` in `s2idle` and Linux never drops `vreg_l2b_3p0`, `vreg_l14b_3p0`, or `vreg_l3d_1p8`.

### Hardware measurement (Galaxy Book4 Edge 14", `NP940XMA`, EL2 `s2idle`)

Isolated before/after with both radios ON, no `vreg_off`, and the `a200000.usb` unbind sleep hook unchanged:

| Run | Setup | Duration | Charge | Mean mA | Power | @ `16.86 V` | CX / APSS |
|---|---|---:|---:|---:|---:|---:|---:|
| 28 Dec PM | PS8830 retimers (`7.3.4-14`) | 334 min | 109 mAh | 19.6 mA | 0.329 W | 0.330 W | 207 / 1 |
| **28–29 Dec** | **+ `eusb0`/`eusb1` PTN3222 (`7.3.4-15`)** | **745 min** | **197 mAh** | **15.9 mA** | **0.264 W** | **0.267 W** | **213 / 1** |

- **`−3.7 mA` (`−19.0%`, `−63 mW` normalized)**, `cxsd`/`ddr` `99.99%`, `1.187 s` device resume, `1c7a:05a1` fingerprint reader intact, zero `ptn3222`/`ps883x`/`i2c_hid` errors.
- Also verified in `s2idle-audit-20261229-100533`: `vreg_l2b_3p0`, `vreg_l14b_3p0`, and `vreg_l3d_1p8` now turn OFF before `machine_suspend`.
- Note: tested on `linux-book4 7.3.4-15` (same DTS change, `a200000.usb` unbind hook unchanged; `a600000.usb`/`a800000.usb` wakeup toggle from `#7072` was not enabled).

### Verification

- `patch -Np1 --fuzz=0 --dry-run` passed against reconstructed `x1e80100-samsung-galaxy-book4-edge-14.dts` (after `2592`, `2962`, `2964`, `2967`, `2968`, `2969`, `0173`, `0174`, `0175`).
- `recipe-hygiene.py`, `pinned-sources.sh`, `package-metadata.sh`, `pkgname-unique.sh`, `pgp-keys-vendored.sh`, and `in-pr-rebuilds.py` all passed.

Ref: #7114

*(AI disclosure: drafted and verified via Antigravity CLI; all measurements collected on hardware.)*
