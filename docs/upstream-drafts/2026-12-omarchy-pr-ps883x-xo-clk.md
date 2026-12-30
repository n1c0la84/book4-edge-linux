# Draft PR — `linux-omarchy-aarch64`: `ps883x`: disable `xo_clk` while in reset and balance cleanup

> **Status:** Posted (2026-12-30) — https://github.com/omacom/omarchy-pkgs/pull/7217
> **Branch:** `ps883x-gate-xo-clk-in-reset` (`70b100f`) in `/home/nicola/src/omarchy-pkgs`
> **Target:** `omacom/omarchy-pkgs` `master`
> **Title:** `linux-omarchy-aarch64: ps883x: disable xo_clk while in reset and balance cleanup`

---

Small standalone fix on top of `2450` (reset timing only), keeping paired `aarch64` packages in lockstep:

- `pkgbuilds/linux-omarchy-aarch64` (`7.3.8-41 → 7.3.8-42`): patch `3145` disables `retimer->xo_clk` in `ps883x_reset()` and re-enables it in `ps883x_configure()` when coming out of reset (rolling back regulators on error), skips the redundant clock/regulator unwind on post-reset `probe()` failures (`typec_switch_register()` / `typec_retimer_register()`), and replaces unconditional cleanup in `ps883x_retimer_remove()` with `ps883x_reset(retimer)` to avoid double-disabling when already in reset.
- `pkgbuilds/linux-omarchy-aarch64-modules` (`7.3.8-44 → 7.3.8-45`): lockstep `rebuilt_against`.
- `pkgbuilds/linux-omarchy-efi-signed` (`7.3-61 → 7.3-62`): lockstep `rebuilt_against`.
- `pkgbuilds/linux-omarchy-dtbs` (`7.3-219 → 7.3-220`): lockstep `rebuilt_against` (`rebuild_in_pr: true` on `linux-omarchy-aarch64`).

### Why

`ps883x_reset()` disabled all six regulators when holding the retimer in reset but left `retimer->xo_clk` enabled, keeping both 38.4 MHz PMIC XO buffers (`clk3`/`clk4` on Galaxy Book4 Edge 14") enabled 24/7 and inside `s2idle` when both USB-C ports are unplugged. It also left post-reset `probe()` failures and `remove()` calling `clk_disable_unprepare()` / `ps883x_disable_vregs()` twice when `in_reset == true`.

### Verification

- **On hardware (`linux-book4 7.3.4-16`, `#13`, Galaxy Book4 Edge 14"):**
  - `clk3` and `clk4` report `enable_count=0 prepare_count=0` when unplugged and after power-only charger plug/unplug (previously `1/1`).
  - Zero `ps883x`/driver errors across an **18 h (`1072 min`) overnight `s2idle` run** (`285 mAh`, `0.256 W` / `15.95 mA`, `cxsd`/`ddr` `100.0%`, `20` CX / `1` APSS, `1.184 s` resume; XO buffer saving itself is `< 2 mW` with retimers unpowered).
  - Note: USB3/DP/USB4 data/display cable hotplug toggling `0 → 1 → 0` was not separately tested; only unplugged + power-only charger plug/unplug.
- **Patch & hygiene:**
  - `patch -Np1 --fuzz=0 --dry-run` passed on `drivers/usb/typec/mux/ps883x.c` after `2445`, `2446`, `2447`, and `2450`.
  - `recipe-hygiene.py`, `pinned-sources.sh`, `package-metadata.sh`, `pkgname-unique.sh`, `pgp-keys-vendored.sh`, and `in-pr-rebuilds.py` (including `base_rev=origin/master`) all passed.

Ref: #7114

*(AI disclosure: drafted and verified via Antigravity CLI; all measurements collected on hardware.)*
