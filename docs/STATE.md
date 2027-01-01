# State

**Memlat handoff and roadmap: [memlat-handoff.md](memlat-handoff.md)** (21 December 2026).

**Start here: [ROADMAP.md](ROADMAP.md)** (17 November 2026): the single list of
what to do next and where it is heading (stock Omarchy plus a Book4 layer on
top), with the scripts, the kernel port analysis to Anatase's 7.3 and the
boot move from GRUB/Fedora to Limine.

**1 January 2027 — [Dual-bus VI capture (`WSA` `TX_0` + `WSA2` `TX_1`) promoted to daily `linux-book4 7.3.4-20`, `book4-edge`, & `book4-edge-firmware 2027.01.01-1`](audio.md#4-speaker-impedance-sweep-s2idle-check--promotion-to-734-20-1-january-2027).**
- **Verified live (`26cbe39b98a6`, EL2 `7.3.4-19`, AVR active):** Both `MultiMedia8` (`00-07`, `WSA_CODEC_DMA_TX_0` / `swr0` Left) and `MultiMedia9` (`00-08`, `WSA_CODEC_DMA_TX_1` / `swr3` Right) captured **simultaneously** at 48 kHz and 24 kHz (`rails=0`, zero SoundWire/ASoC/q6apm errors). 24 kHz impedance sweep (`38–49 dB` SNR, `rails=0`) confirmed identical scaling on both buses: woofers `L/R = 1.011` (`620 Hz` resonance), tweeters `L/R = 1.001` (series DC-blocking capacitor). `s2idle` collapsed cleanly (`cxsd=1`, `ddr=1`, `apss=1`, `1.186 s` resume, AVR re-armed, `book4-resume-check` ok) with clean post-resume dual-bus 24 kHz capture and zero kernel errors.
- **Promoted (`book4/7.3` `e0ed2463e9f1`, `linux-book4 7.3.4-20`):** Cherry-picked the 9 clean VI commits (dropped the unneeded `>8`-codec `common.c` patch since both links have 5 codecs; zero DRE/gain changes). Added BSD-3-Clause `userspace/audio/topology/X1E80100-GalaxyBook4Edge.conf`, compiled by `book4-edge` (`alsatplg`) into `/usr/lib/firmware/updates/qcom/x1e80100/X1E80100-GalaxyBook4Edge-tplg.bin`; removed the old CRD symlink from `book4-edge-firmware` (`2027.01.01-1`).
- **Verified daily EL2 (`book4-install-734-20.sh --verify`):** All checks `[PASS]` (`test-book4-vi-el2.efi` removed, `book4.spk` absent, zero bind mounts, regular 51,896-byte `X1E80100-GalaxyBook4Edge-tplg.bin`, `MultiMedia8` + `MultiMedia9` capture PCMs & mixers live, all 4 PA Volumes = `23`, `msm.book4_avr=Y`, `Book4 AVR: enabled=1 period=6824200`, `vrr_capable=1 VRR_ENABLED=1 vblank=49.15 Hz`, `icc_hold` `suspend_only=Y` / 5 clocks, `a200000.usb`/`xhci-hcd.1.auto`/`1-1` `auto/suspended`, `clk3`/`clk4` `0/0`, all 6 `VREG_RTMR*` `use=0`, zero errors).
- **Upstream audit & submissions (1 January 2027):** Audited Srinivas Kandagatla's Dec 16 v6 series (`Series 1245084`, 25 patches, tested on WSA8845 only): Patch 08 matches our `wsa883x` VI DAI + `HOST_CLK_DIV2_CTL = 0x01` fix, while `lpass-wsa-macro.c` (`TOP_CFG1`/`TX{0..3}_SPKR_PROT_PATH_CFG0`), `wsa883x.c` `reg_init[]` (`ISENSE2`/`ADC_6`/`ADC_2`), and `wsa883x` thermal zone registration (Patches 09/22) are missing. Audited mainline 7.5-rc1 (`4282ca8931bb`) + patchwork: `soundwire-qcom` already merged `03f82dc5f175` (`offset2`), `3a872d6a6e6c` (`clk_prepare_enable`), `666034b20ec2` (`remove` PM/hclk), and `145d6af78660` (`intr_lock`); Marek Szyprowski / Birk Skyum already posted `IRQF_TRIGGER_RISING` (`b292f7f0f006`), and Vishnu Reddy already posted `iris_remove()` `cancel_delayed_work_sync()` (`[v3,2/4]`). All 3 submissions signed (`Signed-off-by:`), verified (`git apply --check`, `checkpatch.pl`, per-patch `W=1` compile-test + `kernel-doc` 0 errors/0 warnings on `4282ca8931bb`), and **sent** via `git send-email` (`libsecret` configured for `smtp://smtp.gmail.com:587`):
  - WSA883x v6 reply (`docs/upstream-drafts/2027-01-linux-sound-wsa883x-vi-v6-reply.txt`): https://lore.kernel.org/r/20270101184206.41473-1-nicola084@gmail.com
  - `soundwire: qcom` `[0/2..2/2]` (`docs/upstream-drafts/2027-01-soundwire-qcom/`): https://lore.kernel.org/r/20270101184239.41819-2-nicola084@gmail.com
  - `media: iris` `[0/2..2/2]` (`docs/upstream-drafts/2027-01-qcom-iris/`, excluding out-of-tree `use_tz` hunk): https://lore.kernel.org/r/20270101184306.42173-2-nicola084@gmail.com

**1 January 2027 — [VI capture test built for EL2 7.3.4-19](audio.md#vi-test-build-on-73).**
- Separate worktree `~/src/linux-book4-spk`, branch `book4/7.3-spk`, tip `9187d065023f` on `9698be7ef89c`. Built six modules against the installed headers and checked the complete EL2 DTB delta. Daily kernel, gain handling, UFS holds, boot entries and installed files unchanged.
- Private helpers `~/book4-vi.sh` (manual Limine test, check/setup/status/undo) and `~/book4-vi-map.py` (quiet left/right tags, local recordings under `~/src/qcaudio-re/vi-capture/`). The private test topology stays local. Fixture UKI checks passed. ARM64 QEMU verified the seven file mounts, checksum rejection and rollback. No installation, reboot or speaker test yet.
- Next run `bash ~/book4-vi.sh setup` as the desktop user, select **Book4 VI test** manually, then check status and identify the two TX0 words at 48 kHz before trying 24 kHz. Return to daily before package changes. No automatic protection.

**1 January 2027 — [Speaker VI port review](audio.md#vi-port-review-1-january-2027) and upstream checks.**
- Daily EL2 `7.3.4-19` unchanged. The old VI link already listed both buses. Verify which pair supplied the two captured words before extending capture. The 7.3 DTS routes WSA/swr0 left and WSA2/swr3 right. Ten of twelve patches through `c23b7c21cc4f` applied to scratch copies. The board DTS and S32_LE change need adaptation. No build or hardware test.
- The [v6 series](https://patchew.org/linux/20261216080323.19893-1-srinivas.kandagatla%40oss.qualcomm.com/) covers WSA883x and keeps VI inside the DSP. Its capture DAI is absent from 7.4, the 7.5 merge window snapshot, next-20261229 and the sound trees checked. Keep raw capture experiments separate.
- [FastRPC #461](https://github.com/qualcomm/fastrpc/issues/461) and [AVR #7470](https://github.com/omacom/omarchy-pkgs/issues/7470) open with zero comments. [PTN3222 #7216](https://github.com/omacom/omarchy-pkgs/pull/7216#issuecomment-8251458770) and [ps883x #7217](https://github.com/omacom/omarchy-pkgs/pull/7217#issuecomment-8251632800) open and no longer mergeable. No maintainer ping. Wait before rebasing. Daily USB 3 / DP tests would help triage, but packaged-build verification remains outstanding.

**1 January 2027 — [Continuous DPU 9.2 AVR verified & promoted to daily `linux-book4 7.3.4-19` + `book4-edge`](display-avr.md#verified-avr-results-1-january-2027).**
- **Verified live on `Book4 AVR test` (EL2, `7.3.4-18` base, zero flicker):** `60 → AVR → 60` A/B/A (`262/2047` brightness) measured `4.094 / 3.959 / 4.164 W` (**`−0.170 W` vs mean 60 Hz**, `+0.070 W` drift; ~`1.44 W` total vs 120 Hz); `--hold` confirmed `49.19 Hz` idle → `75.97 Hz` motion → `49.05 Hz` idle (`vrr_capable=1 VRR_ENABLED=1`), zero-blink 65 W AC plug/unplug, and clean `s2idle` resume (`1.182 s`, `Book4 AVR: enabled=1 period=6824200` re-armed, `book4-resume-check: ok`, 0 DRM/GMU errors).
- **Fixed `tools/power/refresh-test.py` teardown** (`b6f07b0`, passes `vrr = 0` when leaving AVR).
- **Promoted to daily (`linux-book4 7.3.4-19`, `book4/7.3` `9698be7ef89c`):** Applied `0001-frame-pending.patch` (`401a2a8d9689`) + `0002-book4-avr.patch` (`9698be7ef89c`), added `userspace/modprobe/book4-avr.conf` (`options msm book4_avr=1 psr_enabled=0`), and updated `userspace/desktop/book4-refresh` to hold native `preferred` with `vrr = 1` on both AC and battery when `book4_avr=Y` (manual `60|120` overrides pass `vrr = 0`; falls back to 60/120 Hz if disabled).
- **Verified daily EL2 (`book4-install-734-19.sh --verify`):** All checks `[PASS]` (`test-book4-avr-el2.efi` removed, `msm.ko` not bind-mounted, `msm.book4_avr=Y`, `Book4 eDP: AVR sink=1 MSA ignore=1 ready=1`, `Book4 AVR: enabled=1 period=6824200`, `book4-refresh` `avr: enabled` / `vrr=True`, `vrr_capable=1 VRR_ENABLED=1 vblank=47.95 Hz` idle, `icc_hold` `suspend_only=Y` / 5 clocks, `a200000.usb`/`xhci-hcd.1.auto`/`1-1` `auto/suspended`, `clk3`/`clk4` `0/0`, all 6 `VREG_RTMR*` `use=0`, zero errors). Posted upstream to https://github.com/omacom/omarchy-pkgs/issues/7470 (copy in `docs/upstream-drafts/2027-01-omarchy-book4-14-edp-avr.md`).

**1 January 2027 — [`linux-book4 7.3.4-18`: reverted `ufs-qcom` in-kernel suspend hold after `#14` EL2 GMU lockups; restored `icc_hold`](power.md#4c-vreg_l10b_1p8-overnight-sleep--standby-wrap-up-31-december1-january).**
- **Root cause narrowing on `#14` (`7.3.4-17`) EL2:** Both EL2 boot attempts hit `3d6a000.gmu` `HFI_H2F_MSG_GX_BW_PERF_VOTE` timeouts → `Timeout waiting for GMU OOB set GPU_SET: 0x4` → continuous `hangcheck detected gpu lockup` (`boot -2` hung at `16:22:02` before `book4-el2-sleep` forced `state_synced` at `16:22:04` and before `soundwire-qcom` probed at `16:22:03`; `boot -1` hung right after login at `16:25:28`). `0/7` prior `#13` EL2 boots and `0/1` `#14` EL1 boot had any GMU error. Ruled out `qcom_icc_set()` (0 `pr_err` calls), `soundwire-qcom` (not yet probed in `boot -2`), `samsung-galaxybook-ec` (I2C only), and `90-book4-usb2-power.rules` (clean on `#13` EL2 & `#14` EL1).
- **Fix (Option A):** Reverted `86ca64f9aacb` (`ufs-qcom` suspend hold) on `book4/7.3` (`bf98ea550cc3`), bumped `linux-book4` to `7.3.4-18`, and restored unconditional `icc_hold` (5 awake UFS clock holds + `suspend_only=1` paths) in `userspace/standby/book4-el2-sleep`. Kept the other 4 DHH wins (`90-book4-usb2-power.rules`, `qcom_icc_set`, `soundwire-qcom` `hclk` checks, `samsung-galaxybook-ec` battery refresh hardening).

**1 January 2027 — [AVR installer corrected for late msm loading](display-avr.md#test-order).**
- Setup stopped before writing the ESP because the Book4 initramfs omits kms and blacklists msm. Replaced the early-module assumption with a test-only bind mount at switch-root, guarded by a stock module checksum. The installed module and depmod indexes stay intact. Reboot normally before package updates.
- Verified a throwaway UKI and ARM64 QEMU switch-root with the test module, plus fallback on checksum mismatch. No hardware AVR boot yet. Rerun `bash tools/power/avr/test-uki.sh setup` as the desktop user without undo.

**1 January 2027 — [SDC4189 fixed 48 Hz saves ~140 mW vs 60 Hz](display-avr.md#fixed-rate-baseline).**
- Owner's 60/48/60 run on 7.3.4-book4 #13 (-16) at 339/2047 brightness measured 4.050 / 3.910 / 4.049 W. Vblank reached 47.84 and 47.75 Hz at vtotal 4580, then returned to 59.92 Hz. Fixed modes only (VRR_ENABLED=0). No kernel warnings during the run. Both services restarted. Visual stability unconfirmed.
- The AVR helper now checks Limine's generated menu on setup and undo. Next, if the 48 Hz picture was stable, boot the manual AVR entry to check idle/motion cadence, AC transitions, power and s2idle.
- Built the opt-in DPU 9.2 AVR module with the upstream frame_pending fix on 7.3.4-16 and verified a temporary UKI fixture. No install or reboot. Daily 60/120 policy unchanged. Omarchy's fastset requires a mode pair absent here. PSR stays parked pending a separate direct-SDP and link-standby test.

**1 January 2027 — [DHH `omarchy-pkgs` backports (`linux-book4 7.3.4-17` + `a200000.usb` runtime PM), online CI `#53125731004` green, & 4C (`vreg_l10b_1p8`) overnight sleep (`0.273 W`, `16.13 mA`)](power.md#4c-vreg_l10b_1p8-overnight-sleep--standby-wrap-up-31-december1-january).**
- **Online `[book4]` CI build `#53125731004` succeeded** (`linux-book4 7.3.4-16`, `book4-edge r796.e55528b-1`, `book4-sensors r745.375343f-1`).
- **Ported DHH's `omacom/omarchy-pkgs` Book4 Edge 14" / kernel fixes into `linux-book4 7.3.4-17` (`book4/7.3` `47ffd94b0867`):**
  1. `#7072` patch `3143` (`74b7ebf29364`): `qcom_icc_set()` propagates `qcom_icc_bcm_voter_commit()` errors.
  2. `#7072` patch `3141` (`86ca64f9aacb`): in-kernel `ufs-qcom` suspend hold on `samsung,galaxy-book4-edge-14` (5 non-lane clocks + active-only `ufs-ddr`/`cpu-ufs` held only across `PM_SUSPEND_PREPARE..PM_POST_SUSPEND`, plus read-only `suspend_hold` module param so `book4-el2-sleep` skips `icc_hold` when `Y`).
  3. `#7417` patch `3145` (`5e936c3a2fe7`): `soundwire-qcom` checks `clk_prepare_enable(ctrl->hclk)` in `qcom_swrm_probe()` and `swrm_runtime_resume()` (re-enabling `wake_irq` on failure).
  4. `#7064` patch `3138` (`47ffd94b0867`): hardened `samsung-galaxybook-ec` battery-refresh-on-read (`2 * HZ` TTL + error backoff, dynamic-property-only refresh, `notify_pending` race guard, cache invalidation after `external_power_changed`, forced refresh on resume).
- **Ported `#7198` internal USB2 (`a200000.usb`) runtime PM into `book4-edge` (`~0.3 W` awake idle savings):** Live test on `7.3.4-book4 #13` confirmed `a200000.usb`, `xhci-hcd.1.auto`, `usb1`, and `1-1` (`1c7a:05a1`) all enter `runtime_status=suspended` at `autosuspend_delay_ms=200` with `1c7a:05a1` still enumerated and zero USB errors. Replaced `userspace/fingerprint/90-book4-fingerprint.rules` with `userspace/standby/90-book4-usb2-power.rules` (`a600000.usb`/`a800000.usb` untouched at `power/control=on`).
- *(Skipped as already covered or strictly worse: `0174`/`3142`/`0175`/`0173`, `3140` KIOXIA quirk, `3139` `adsp-pwr-lmts` blacklist, `#7198` `wifi-address` vs pinned Windows permanent MAC, `#25581` native KMS boot.)*
- **31 Dec–1 Jan `4A + 4C` overnight sleep (`test-standby-l10b-el2.efi` on `7.3.4-book4 #13`, `23:02 → 11:16`, `733 min` / `12 h 13 min`, `bluetooth:on wlan:on`, ended at `93%` / `16.53 V`):** `197 mAh` / `3.33 Wh` / **`0.273 W`**, mean **`16.13 mA`** (`16.90 V` implied; `0.272 W` @ `16.86 V`), `cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, **`15` CX / `1` APSS**, `1.187 s` resume, `book4-resume-check: ok` (`1c7a:05a1` on `1-1`), `remoteproc0`/`1` `attached`, **0 errors**. Post-wake `standby-l10b-test.sh status` confirmed `vreg_l10b_1p8` `always-on ABSENT` and `use=0` alongside all 5 other camera rails (`10-0036` `suspended`, `cam -l` clean).
- **Verdict:** `+0.14 mA` (`+2.4 mW`) vs `29–30 Dec` — flat within noise (clean DT hygiene, zero regressions). Closes out all Linux-controllable idle DT `always-on` rails on Book4 Edge 14" (**`0.811 W → 0.26–0.27 W`**, **`−66.5%` / `−540 mW`**, ~7.5–7.9 days standby with radios ON). Remaining `~0.15 W` over Windows (`~0.11 W`) is deep platform/firmware (`aosd=0%` + `dwc3-qcom`/`pcie` L2).

**31 December 2026 — [4A + 4B overnight sleep (`0.290 W`, `17.27 mA`, 10-rail `vreg_off` ruled out), 4C (`vreg_l10b_1p8`) test staged, & PR `#7216`/`#7217` status](power.md#4a--4b-overnight-sleep-usb-c-wakeup--10-rail-vreg_off-ruled-out-3031-december).**
- **30–31 Dec `4A + 4B` overnight sleep (`linux-book4 7.3.4-16`, `#13`, `20:01 → 10:54`, `893 min` / `14 h 53 min`, `bluetooth:on wlan:on`, ended at `90%` / `16.40 V`):** `257 mAh` / `4.32 Wh` / **`0.290 W`**, mean **`17.27 mA`** (`16.81 V` implied; `0.291 W` @ `16.86 V`), `cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, **`17` CX / `1` APSS**, `1.181 s` resume, `book4-resume-check: ok` (`1c7a:05a1` on `1-1`), all 3 USB controllers `wakeup=disabled`, **0 errors** (`HS-PHY not in L2` still logged on `a600000`/`a800000`). Verdict: `+1.28 mA` (`+22 mW`) vs `29–30 Dec` conclusively rules out the 10 unused `vreg_off` rails (**4B**); drop after reboot and keep **4A** USB-C wakeup hygiene in `book4-edge`. Daily `7.3.4-16` standby stands at **`0.26–0.29 W` (`16–17 mA`, ~7–8 days, −65% vs baseline)**.
- **Staged reversible 4C test helper (`tools/power/standby-l10b-test.sh`):** Drops `regulator-always-on` from `/soc@0/rsc@17500000/regulators-0/ldo10` (`vreg_l10b_1p8`, the last idle always-on rail on 14", whose sole compiled DTB consumer is `camera@36` `dovdd-supply`, phandle `0x125`). Offline `fdtget`/`fdtput` verified; not yet installed to `/boot`.
- **Upstream PR check:** `omacom/omarchy-pkgs#7216` (`0177` PTN3222) and `#7217` (`3145` `ps883x` `xo_clk`) both have Greptile 5/5 and `omarchybot` confirmed no code defects after the USB 2.0 hotplug reports; rebased both onto `origin/master` `80a2e27d` (`#7216`: `0181`, `dtbs 7.3-225` / `efi-signed 7.3-67`, `fc80cd68`; `#7217`: `3145`, `aarch64 7.3.8-42` / `modules 7.3.8-45` / `dtbs 7.3-225` / `efi-signed 7.3-67`, `e4a40a2d`), force-pushed (`--force-with-lease`), both now `MERGEABLE`. (`matsutitech3/llama.cpp#1` is `OPEN`, 0 comments.)
- **NPU `sleep_statsi.c:537` repro & upstream report:** Verified 4C (`vreg_l10b_1p8`) live (`always-on ABSENT`, `use=0`, `ov02c10` 38–43 fps before/after 3-min nap, `cxsd`/`ddr 98.0%`, `1.187 s` resume, `book4-resume-check: ok`). A subsequent `tools/npu/dspsignal-test.sh` run after ~10 min uptime + the 3-min nap passed `caps` (`130=1`, `259=1`) and reproduced `qcom_q6v5_pas 32300000.remoteproc: fatal error received: sleep_statsi.c:537:` (`remoteproc1: crashed`, reboot needed before 4C overnight sleep). Filed upstream at https://github.com/qualcomm/fastrpc/issues/461 (record in `docs/upstream-drafts/2026-12-qualcomm-fastrpc-cdsp-sleep-statsi-537.md`).

**30 December 2026 — [`7.3.4-16` overnight sleep (`0.256 W`, `15.95 mA`, `17 h 52 min`), `omacom/omarchy-pkgs#7072` merged, & two clean PR branches prepared](power.md#lpass-sleep-pm--ps883x-xo_clk-overnight-sleep-734-16-2930-december).**
- **29–30 Dec overnight sleep (`linux-book4 7.3.4-16`, `#13`, `17:36 → 11:29`, `1072 min` / `17 h 52 min`, `bluetooth:on wlan:on`):** `285 mAh` / `4.57 Wh` / **`0.256 W`**, mean **`15.95 mA`** (`16.05 V` implied; `0.269 W` @ `16.86 V`) — flat vs `7.3.4-15` (`+0.09 mA` / `+1.4 mW` normalized), confirming LPASS was already runtime-suspending cleanly and `clk3`/`clk4` XO buffers draw `< 2 mW` with retimers unpowered. Logged `cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, **`20` CX / `1` APSS** (~1.1 CX/hr), `1.184 s` resume, `book4-resume-check: ok`, **0 errors**. Overall: **`−32.1 mA` (`−66.8%`, `−542 mW` normalized)** vs `17–18 Dec` (~188 h / ~7.8 days standby with radios ON).
- **Upstream `omacom/omarchy-pkgs#7072` merged (`29 Dec 02:44 UTC`):** Brought `linux-omarchy-aarch64 7.3.8-39` (`3141` in-kernel `ufs-qcom` suspend hold + `3142` `wcd938x` mic-bias suspend), `linux-omarchy-dtbs 7.3-212` (`0174` 14" CoreSight CTCU, rail drops, `wcn7850-pmu`, `200 ms` touch/touchpad delays, camera regulator chain; `#7080` added `0175` tweeters), and `samsung-galaxy-book4-edge-14-support 1-3` (`a200000.usb` unbind + `a600000.usb`/`a800000.usb` `power/wakeup` disable across suspend). On `#7114`, `omarchybot` recommended splitting the remaining two fixes into separate PRs.
- **Opened two `omacom/omarchy-pkgs` PRs (from fork `n1c0la84/omarchy-pkgs`) & posted `#7114` follow-up:** `book4-14-ptn3222-eusb2` (`linux-omarchy-dtbs` + `linux-omarchy-efi-signed`) → https://github.com/omacom/omarchy-pkgs/pull/7216; `ps883x-gate-xo-clk-in-reset` (`linux-omarchy-aarch64` + `linux-omarchy-aarch64-modules` + `linux-omarchy-dtbs` + `linux-omarchy-efi-signed`) → https://github.com/omacom/omarchy-pkgs/pull/7217; `#7114` follow-up comment → https://github.com/omacom/omarchy-pkgs/issues/7114#issuecomment-8219743011 (records saved in `docs/upstream-drafts/`).
- **Caught & fixed `a600000.usb/power/wakeup=enabled` leak in `book4-edge`:** `90-book4-usb-nowake.rules` matched only `bind|change`, missing boot-time `add` when `systemd-udev-trigger` ran. Updated the rule to `ACTION=="add|bind|change"` and added `a600000.usb`/`a800000.usb` `power/wakeup` disable/restore across suspend in `userspace/standby/book4-resume-check` (matching `#7072`'s `samsung-galaxy-book4-edge-14-sleep` hook), rebuilt `book4-edge`, and synced `/var/lib/book4-repo`.
- **4 h afternoon `4A + 4B` sleep (`13:08 → 16:58`, `230 min`, `bluetooth:on wlan:on`, ended at `58%` / `15.31 V`):** `81 mAh` / `1.24 Wh` / **`0.324 W`**, mean **`21.13 mA`** (`15.33 V` implied; `0.356 W` @ `16.86 V`), `cxsd`/`ddr` `100.0%`, `6` CX / `1` APSS, `1.189 s` resume, `book4-resume-check: ok`, **0 errors**. Both `a600000.usb` and `a800000.usb` still logged `port-1 HS-PHY not in L2` with `wakeup=disabled`, and the `±15–20 mAh` spread across the two 4 h `vreg_off` runs (`14.3 mA` vs `21.1 mA`) confirms the 10 unused `vreg_off` rails are not a major win (`< 15 mW` / within mid-discharge EC fuel-gauge relaxation).
- **Updated PR `#7216` (`021b5d88ce78`) & verified USB-C hotplug for both PRs:** Addressed `omarchybot`'s review by citing the 14-inch Galaxy Book4 Edge Windows DSDT (`UCS0._CRS`) directly instead of Book4 Edge 15" in `0177` and `README.md`, refreshed `b2sum`, and passed all 6 `omarchy-pkgs` checks + `--fuzz=0` dry-run (Greptile scored both `#7216` and `#7217` 5/5). Verified via `~/book4-usbc-pr-verify.sh` using USB 2.0 `1908:0226` (`480M`) on `7.3.4-book4 #13` across both `port1` (`clk3`/`6-0008`/`VREG_RTMR0_*`) and `port0` (`clk4`/`9-0008`/`VREG_RTMR1_*`), both `reverse`/`normal` orientations, and 10 s `s2idle` naps: both clocks toggled `0/0 → 1/1 → 0/0` with the idle port staying `0/0`, `1c7a:05a1` stayed intact, and zero `ps883x`/`ptn3222`/`emuec` errors. Posted verification comments on `#7216` (https://github.com/omacom/omarchy-pkgs/pull/7216#issuecomment-8226932799) and `#7217` (https://github.com/omacom/omarchy-pkgs/pull/7217#issuecomment-8226933201).

**29 December 2026 — [USB-C eUSB2 repeaters overnight win (`0.264 W`, `15.9 mA`, `−67.0%` vs baseline), `linux-book4 7.3.4-15` live verification, & `ps883x` `xo_clk` fix (`7.3.4-16`)](power.md#usb-c-eusb2-repeaters-overnight-sleep--lpass-sleep-pm-734-15-2829-december).**
- **28–29 Dec isolated `eusb0`/`eusb1`-only overnight sleep (`21:17 → 09:42`, `745 min` / `12 h 25 min`, `bluetooth:on wlan:on`, no `vreg_off`):** `197 mAh` / `3.28 Wh` / **`0.264 W`**, mean **`15.9 mA`** (`16.64 V` implied; `0.267 W` @ `16.86 V`) — **`−3.7 mA` (`−19.0%`, `−63 mW` normalized)** vs `7.3.4-14` (`19.6 mA` / `0.329 W`), and **`−32.2 mA` (`−67.0%`, `−543 mW` normalized)** vs `17–18 Dec` (`48.1 mA` / `0.811 W`; ~189 h / ~7.9 days standby with radios ON). Logged `cxsd 99.99%`, `ddr 99.99%`, `aosd 0.0%`, `213` CX / `1` APSS, `1.187 s` resume, `1c7a:05a1` present (`book4-resume-check: ok`), 0 errors. (Earlier `223 min` combo run with the 10 unused `vreg_off` rails hit `14.3 mA` / `0.245 W`; `standby-vreg-off-test.sh` is kept, deferred behind clean upstream fixes.)
- **Built & verified live `linux-book4 7.3.4-15` (`7.3.4-book4 #12`, `book4/7.3` `67d59d344fb1`):** Bundles `eusb0`/`eusb1` `nxp,ptn3222` repeaters (`c1618493b8a5`, `PHY_NXP_PTN3222=m` ensured in `PKGBUILD`) + Omarchy LPASS sleep PM (`3113` `soundwire-qcom` adapted, `3114` `lpass-macro`, `#6399` `pinctrl-lpass-lpi` `d4a6257af491`+`55d571be69fa`) + `#6407` audio-stream suspend (`q6apm-dai`, `q6apm_stop_graphs()`, `x1e80100.c` `suspend_pre` adapted). Post-reboot `--verify` passed 29/29 DT checks, 5/5 modules (`ps883x` ref=6, `phy_nxp_ptn3222` ref=3), `1c7a:05a1`, `VREG_RTMR*` `use=0`, and `#6407` audio-during-sleep (`test-standby-eusb-el2.efi` retired). Only `dmesg` hit was benign `Parent card not yet available, widget card binding deferred` matching `err`.
- **Live `s2idle-audit-20261229-100533` & `ps883x.c` `xo_clk` fix (`linux-book4 7.3.4-16`, `7.3.4-book4 #13`, `book4/7.3` `57882c219c8b`):** Confirmed 22 Linux rails now OFF before `s2idle` (added `vreg_l2b_3p0`, `vreg_l14b_3p0`, `vreg_l3d_1p8`) and 9 fewer TLMM pins stuck `out high`. Proved LPASS `enable_count=6` in `clk_summary` was a Heisenberg effect (`clk_summary` wakes all 6 LPASS providers via `pm_runtime_get_sync()`; all 6 autosuspend cleanly to `0`). Caught a real leak in `drivers/usb/typec/mux/ps883x.c`: `clk3` and `clk4` (two 38.4 MHz PMIC XO buffers) remained enabled 24/7 and inside `s2idle` when both USB-C ports were unplugged. Patched `ps883x.c` in two commits: (1) `11b12b869757` (Omarchy `2450`, author Jens Glathe): `ps883x_release_reset()` with 20 ms VDDIO stabilizing delay + 60 ms init delay; (2) `57882c219c8b`: disable `retimer->xo_clk` in `ps883x_reset()`, re-enable it in `ps883x_configure()` when exiting reset (rolling back vregs on error), fix post-reset `probe()` error unwind, and call `ps883x_reset()` in `remove()`. Built `linux-book4 7.3.4-16` + `linux-book4-headers 7.3.4-16`, synced `/var/lib/book4-repo`, and **installed & verified live (`7.3.4-book4 #13`)**: `--verify` all PASS (`ps883x` ref=6, `phy_nxp_ptn3222` ref=3, `clk3`/`clk4` both `enable_count=0 prepare_count=0` unplugged and after charger plug/unplug, all 6 `VREG_RTMR*` `use=0`, `1c7a:05a1` present, 0 driver errors).
- **Posted upstream to `omacom/omarchy-pkgs`:** `docs/upstream-drafts/2026-12-omarchy-book4-14-standby.md` → https://github.com/omacom/omarchy-pkgs/issues/7114 (tagging `@birkskyum`), and `docs/upstream-drafts/2026-12-omarchy-6509-libfprint-sdcp.md` → https://github.com/omacom/omarchy-pkgs/pull/6509#issuecomment-8181089631 (`1c7a:05a1` field report).

**28 December 2026 — [PS8830 USB-C/USB4 retimers standby win (`0.329 W`, `19.6 mA`, `−51.9%`) & `linux-book4 7.3.4-14`](power.md#ps8830-usb-cusb4-retimers-standby-win-28-december).**
- **5 h 34 min PS8830 retimers battery sleep (`28 Dec`, `10:36:36`, `334 min`, `bluetooth:on wlan:on`, `test-standby-retimer-el2.efi`):** `109 mAh` / `1.84 Wh` / **`0.329 W`**, mean **`19.6 mA`** (`16.80 V` implied; `0.330 W` @ `16.86 V`) — **`−21.1 mA` (`−51.9%`, `−356 mW` normalized)** vs `27–28 Dec` `40.7 mA` / `0.686 W`, and **`−28.5 mA` (`−59.3%`, `−480 mW` normalized)** vs `17–18 Dec` `48.1 mA` / `0.811 W` (~153 h / ~6.4 days standby with radios ON). Logged `cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, `207` CX / `1` APSS, `1.162 s` resume, `book4-resume-check: ok`, 0 errors. USB-C charging verified at **20 V / 3.25 A (65 W)** on `port0` while unplugged `port1` stayed disabled; 2-min nap clean (`1.154 s` resume, `cxsd 97.9%`).
- **Promoted to `linux-book4 7.3.4-14` (`book4/7.3` `54787e1626f6`):** Replaced shared dtsi FSUSB42 SBU muxes with the two `parade,ps8830` retimers (`i2c3`/`0xb8c000`, `i2c7`/`0xb9c000`) and six switched `VREG_RTMR*` fixed regulators (`omacom/omarchy-pkgs#2968` patch `2969`), and bumped `touchpad@40` `post-power-on-delay-ms` `150 → 200 ms`. Ensured `CONFIG_TYPEC_MUX_PS883X=m` in `packages/linux-book4/PKGBUILD`. Built `linux-book4 7.3.4-14` + `linux-book4-headers 7.3.4-14`, verified tarball DTB + `ps883x.ko` + `icc_hold.ko`, and synced `/var/lib/book4-repo` (install + retire `test-standby-retimer-el2.efi` via `bash ~/book4-install-734-14.sh`).
- **Added `tools/power/standby-vreg-off-test.sh` (narrowed to 10 unused rails after live nap):** First 16-rail run caused fingerprint `1c7a:05a1` to vanish after resume (`a200000.usb rebound, reader still missing`) because Windows PEP enables `vreg_l1i_1p8`, `vreg_l3d_1p8`, and `vreg_l8b_3p0` for `\_SB.USB4` (`a200000.usb`) and `vreg_l2b_3p0`, `vreg_l14b_3p0`, and `vreg_l1d_0p8` for USB-C ports 0/1. Reboot restored `1c7a:05a1`. Narrowed default list to the 10 genuinely unused rails (`SDC2`: `l6b`/`l9b`/`l12b`; not in PEP: `l5b`/`l16b`/`l1f`/`l2f`/`l3f`/`s1i`/`s2i`) and moved those 6 + `l3c`/`l1c`/`l2c` to the excluded list (all 9 guarded).
- **Staged USB-C eUSB2 repeaters test UKI (`tools/power/standby-eusb-test.sh` + `dts/src/x1e80100-book4-edge-14-standby-eusb.dtso`):** Wires the two missing `nxp,ptn3222` repeaters (`&i2c2`/`0xb88000` `0x4f` `tlmm 10` → `vreg_l2b_3p0` + `vreg_l3d_1p8`, and `&i2c4`/`0xb90000` `0x4f` `tlmm 19` → `vreg_l14b_3p0` + `vreg_l3d_1p8`, both `gpio10`/`gpio19` stuck `out high` in `s2idle-audit`) onto `&usb_1_ss0_hsphy` / `&usb_1_ss1_hsphy`, matching Book4 Edge 15" and DSDT `UCS0._CRS`. Offline `dtc`/`fdtoverlay` merge and phandle checks verified.

**28 December 2026 — [Target C (`wcd938x` `vreg_bob1`) overnight sleep (`0.686 W`, `40.7 mA`, `0.0 mA` delta) & `s2idle-audit.sh`](power.md#target-c-wcd938x-vreg_bob1-overnight-sleep-2728-december).**
- **Overnight `linux-book4 7.3.4-13` (`#11`, Option B + Target C, `27–28 Dec`, `18:52 → 08:15`, `802 min` / `13 h 22 min`, `bluetooth:on wlan:on`):** `544 mAh` / `9.18 Wh` / **`0.686 W`**, mean **`40.7 mA`** (`16.86 V` implied; `0.686 W` normalized) — **`0.0 mA` delta** vs Option A `22–23 Dec` (`40.66 mA` / `0.686 W` normalized). Logged `cxsd 100.0%`, `ddr 100.0%`, `aosd 0.0%`, `88` CX / `1` APSS, `1.141 s` resume, `book4-resume-check: ok`, 0 `wcd938x` errors, 0 `i2c_hid` errors.
- **Ruled out `vreg_bob1` as the `~0.54 W` gap:** `vreg_bob1` has no `regulator-always-on` and its only awake consumers (`audio-codec-vdd-mic-bias` and `vreg_l13b_3p0` → `eusb6_repeater`) both drop before `s2idle`, saving `< 5 mW` (keep the clean `wcd938x` patch). `aoss_cxsd_only` (`~0.17 W` on Vivobook S15) and `icc_hold`'s UFS clocks (1 Dec: `0.808 W` released vs `0.806 W` leaked) are also already ruled out as the main `0.5 W` source.
- **Added `tools/power/s2idle-audit.sh`:** zero-reboot ftrace + debugfs snapshot tool (`--check`, `--parse <dir>`, or live battery lid nap) that reports the exact hardware-enabled regulators, clocks, RPMh writes, output-high GPIOs / unclaimed TLMM pins, and wakeup sources active at the `s2idle` entry boundary.
- **Live `s2idle-audit.sh` capture (`s2idle-audit-20261228-091440`, 2809 trace events):** All 19 Linux-managed rails turned OFF before `machine_suspend` (`VREG_EDP_3P3`/`DISPLAY_VDD`/`OCTA_VDD`, `vreg_bob1`, `vreg_bob2`, UFS `l17b`/`l2i`, USB-C PHYs `l1j`/`l2d`/`l2j`/`l3j`, PCIe/UFS PHYs `l3e`/`l3i`, USB2/FP `l2e`/`l4b`/`l13b`, `VREG_MISC_3P3`, `vreg_s5j_1p2`, `vreg_s1f_0p7`), and all RPMh `[sleep]` TCS votes flushed at `timekeeping_freeze` were zero (`cx=0`, `mx=0`, BCMs zero). **#1 smoking gun:** `gpio.before` + Windows DSDT `Device (UCS0)` caught all **8 Parade PS8830 USB-C/USB4 retimer enable/reset GPIOs stuck `out high`** (`pm8550` 10/11, `pm8550ve_9` 8, `pmc8380_5` 8 for port 0 on `i2c3`/`0xb8c000`; `tlmm` 175/176/186/188 for port 1 on `i2c7`/`0xb9c000`) because Book4 14" DT omits both retimers (secondary: 17 untouched `u=0` RPMh regulators including 6 USB4/USB-C LDOs + `s1i`/`s2i`).
- **Staged PS8830 retimer test UKI:** Added `dts/src/x1e80100-book4-edge-14-standby-retimer.dtso` and `tools/power/standby-retimer-test.sh` (matching `omacom/omarchy-pkgs#2968` patch `2969`; `CONFIG_TYPEC_MUX_PS883X=m` and `samsung_emuec` `typec_retimer_set()` already present; `ps883x_probe()` immediately resets & powers off all 6 rails when unplugged). Offline `dtc`/`fdtoverlay` merge verified (`zap-shader: disabled`, 6 `VREG_RTMR*` nodes, both `parade,ps8830` nodes, SBU muxes removed, all 6 reciprocal endpoint pairs match). Daily `7.3.4-book4` untouched.

**27 December 2026 — [Option B WCN isolation (`0.637 W`, `38.5 mA`) and `linux-book4 7.3.4-13` (Option B + `wcd938x` `vreg_bob1`)](power.md#option-b-vreg_wcn_3p3-isolation-sleep-27-december).**
- **Daily `linux-book4 7.3.4-12` & Omarchy `4.6.3-1` upgrade clean:** Upgraded `omarchy`/`omarchy-settings` (`4.6.1-1 → 4.6.3-1`), `linux-omarchy` (`7.3.6-47 → 7.3.8-26`), `linux-omarchy-dtbs` (`7.3-141 → 7.3-189`), and apps/CLIs. Drift audit passed (0 `.pacnew`/`.pacsave`, 12/12 `[book4]` intact, `/etc/pacman.conf` unchanged, `91-book4-boot.hook` preserved default `Omarchy (7.3.4-book4)` in GRUB and Limine).
- **Option B afternoon isolation sleep (`13:06:12 → 17:31:13`, `265 min` / `4 h 25 min`, `bluetooth:off wlan:on`, `VREG_WCN_3P3` off in `s2idle`):** `170 mAh` / `2.81 Wh` / **`0.637 W`**, mean **`38.5 mA`** (implied `16.55 V`; `0.649 W` normalized to `16.86 V`) — **`−2.2 mA` (`−5.3%`, `−37 mW` normalized)** vs `22–23 Dec` `40.7 mA` / `0.678 W`, and **`−9.6 mA` (`−19.9%`, `−162 mW` normalized)** vs `17–18 Dec` `48.1 mA` / `0.811 W`. Logged `cxsd 99.97%`, `ddr 99.98%` (`206` CX / `1` APSS), `1.140 s` resume, `book4-resume-check: ok`, 0 EC `-13`, 0 CDSP crashes, 0 Wi-Fi SMMU faults; Wi-Fi and BT both recovered cleanly. Rules out WCN7850 as the main remaining `~0.54 W` floor.
- **Bundled into `linux-book4 7.3.4-13` (`book4/7.3` `6bc0c8633b5e` + `8c0793e1d267`):** (1) Option B DT wiring (`VREG_WCN_3P3` → `vreg_wcn_0p95`/`1p9` → `wcn7850-pmu`, `regulator-always-on` removed, `regulator-boot-on` kept); (2) Target C (`sound/soc/codecs/wcd938x.c`: split `vdd-mic-bias` out of `wcd938x_supplies[]` and disable/re-enable it in system-sleep-only `pm_ops` so PM8550 `vreg_bob1` `3.032 V` HPM can power off in `s2idle` even with radios ON; runtime PM untouched). Built `linux-book4 7.3.4-13` + `linux-book4-headers 7.3.4-13` and synced `/var/lib/book4-repo` (ready for install + `standby-wcn-test.sh undo` via `bash ~/book4-install-734-13.sh`).

**23 December 2026 — [Option A overnight win (`0.678 W`, `40.7 mA`) and `linux-book4 7.3.4-12`](power.md#option-a-camera-regulators-and-touchpad-overnight-sleep-2223-december).**
- **Overnight Option A standby (`22–23 Dec`, `21:21:41 → 07:55:19`, `633 min` / `10 h 33 min`, `100% → 84%`, `el2-sleep`, `bluetooth:on wlan:on`):** `429 mAh` / `7.15 Wh` / **`0.678 W`**, mean **`40.7 mA`** (implied `16.67 V`; `0.686 W` normalized to `16.86 V`) — **`−1.3 mA` (`−3.2%`, `−22 mW` normalized)** vs `21–22 Dec` `42.0 mA` / `0.708 W`, and **`−7.4 mA` (`−15.4%`, `−125 mW` normalized)** vs `17–18 Dec` `48.1 mA` / `0.811 W`. Logged `cxsd 100.0%`, `ddr 100.0%`, `12` CX / `1` APSS entries, `1.145 s` resume, `book4-resume-check: ok`, **0** `i2c_hid` errors (`0-005d` and `2-0040` spotless across all 8 suspends in 22 h uptime), **0** EC `-13`, **0** CDSP crashes, `icc_hold suspend_only=1` clean, `ddr`/`llcc`/`ddr-qos` at `0 ms`. Pre- and post-nap `cam -c1 -C3` streamed ~40 fps and returned `6-0036` to `suspended` with all 5 camera rails (`vreg_l7b_2p8`, `VREG_CAM_EN_225`, `VREG_CAM_SHUTTER_221`, `VREG_CAM_VDD_99`, `VREG_CAM_VDD_96`) `disabled`.
- **Promoted to `linux-book4 7.3.4-12` (`book4/7.3` `7cdfc8f8745f`):** Replaced the 4 permanent camera GPIO hogs (`96`, `99`, `221`, `225`) with chained `regulator-fixed` nodes under `vreg_l7b_2p8` (`l7b → 225 → 221 → 99 → 96`) and added `vdd-supply = <&vreg_misc_3p3>`, `vddl-supply = <&vreg_l15b_1p8>`, and `post-power-on-delay-ms = <150>` to `touchpad@40` in `x1e80100-samsung-galaxy-book4-edge-14.dts`. Built `linux-book4 7.3.4-12` + `linux-book4-headers 7.3.4-12` and synced `/var/lib/book4-repo` (ready for install + `standby-cam-test.sh undo` via `bash ~/book4-install-734-12.sh`).

**22 December 2026 — [standby rails overnight win (`0.708 W`, `42.0 mA`) and `linux-book4 7.3.4-11`](power.md#standby-rails-overnight-sleep-2122-december).**
- **Overnight `[el2-nomisc]` standby (`21–22 Dec`, `22:20:21 → 08:37:31`, `617 min` / `10 h 17 min`, `100% → 85%`, `bluetooth:on wlan:on`):** `432 mAh` / `7.28 Wh` / **`0.708 W`**, mean **`42.0 mA`** (implied `16.86 V`) vs `17–18 Dec` `100%`-start daily `48.1 mA` / `0.811 W` (**`−6.1 mA` / `−12.7%`**, **`−103 mW`**). Logged `cxsd 100.0%`, `ddr 100.0%`, `12` CX / `1` APSS entries, `1.145 s` resume, `book4-resume-check: ok`, `0` EC `-13`, `0` CDSP crashes, `0` Wi-Fi SMMU faults. `icc_hold suspend_only=1` stayed clean across 9 suspends. Pre-overnight checks verified `regulator_summary` `use=0` on `vreg_l12b_1p2` and `vreg_l7b_2p8` (`use=1` on `vreg_bob2`/`VREG_MISC_3P3`), 2-min nap `cxsd 97.9%`, touchscreen (`/dev/input/event3`), and camera (`cam -c1 -C3`).
- **`i2c_hid_of 0-005d` (`27C6:0123`) resume catch & fix:** With `VREG_MISC_3P3` powering off in `s2idle`, every `[el2-nomisc]` resume logged `failed to change power setting` / `i2c_hid_core_pm_resume returns -6` / `incomplete report` because `touchscreen@5d` had no `post-power-on-delay-ms`. Added `post-power-on-delay-ms = <200>;` to `x1e-samsung-galaxy-book4-edge.dtsi` (`i2c_hid_of_power_up()` sleeps it on both probe and resume; matches `i2c-hid-of-goodix` `10 + 180 ms`).
- **Promoted to `linux-book4 7.3.4-11` (`book4/7.3` `42867d2fbc39`):** Scoped the three `/delete-property/ regulator-always-on;` overrides (`vreg_misc_3p3`, `vreg_l7b_2p8`, `vreg_l12b_1p2`) strictly to `x1e80100-samsung-galaxy-book4-edge-14.dts` (15" uses `vreg_misc_3p3` and `vreg_l12b_1p2`; 16" uses `vreg_misc_3p3`). Built `linux-book4 7.3.4-11` + `linux-book4-headers 7.3.4-11` and synced `/var/lib/book4-repo`.
- **Live `7.3.4-11` post-nap verification & Option A test staged:** Booted `7.3.4-11` (temporary `test-standby-rails-el2.efi` retired, all 4 live DT checks passed). `0-005d` (`post-power-on-delay-ms = 200 ms`) resumed with **zero** errors and `/dev/input/event7` reported touch cleanly. `--verify` caught `2-0040` (`touchpad@40`, `14E5:650E`) logging `-6` / `failed to change power setting` during suspend and `incomplete report (32/404)` on resume because `14.dts` omits `vdd-supply = <&vreg_misc_3p3>` (unlike 15"/16"; touchpad stayed functional). Remaining 14" DTB audit found only 4 `regulator-always-on` rails (`vph_pwr`, `vreg_l15b_1p8`, `vreg_l10b_1p8`, `VREG_WCN_3P3`) and 4 permanent `output-high` camera GPIO hogs (`96`, `99`, `221`, `225`). Staged reversible **Option A** Limine test helper `tools/power/standby-cam-test.sh` + `dts/src/x1e80100-book4-edge-14-standby-cam.dtso` (chaining the 4 camera hogs as `regulator-fixed` nodes under `vreg_l7b_2p8` in Windows `CAMF_RES_QRD.bin` order + declaring `vdd-supply`, `vddl-supply`, and `post-power-on-delay-ms = <150>` on `touchpad@40`; offline DTB merge, phandle checks, and diff verified).

**21 December 2026 — USB-C runtime-PM check (keep `on`) & [staged `standby-rails-test.sh`](power.md#book4p-overnight-sleep-2021-december).**
- **Track A (`a600000.usb`/`a800000.usb` runtime PM A1/B/A2 on `7.3.4-book4 #10`):** Both USB-C controllers runtime-suspended cleanly (`30.1 s` each), dropping awake DDR from `768 MHz` (`88.3%`/`89.3%`) → `547 MHz` (`84.2%`, `0` mailbox IRQs), with no measurable watt gain (`B med 4.592 W` at `GPU 10.85%` vs `A2 med 4.419 W` at `GPU 6.66%`, `28%` brightness) and `port-1 HS-PHY not in L2`; keep `power/control=on`. Settled `#10` baseline at `28%` brightness confirmed **`med 4.42–4.53 W` (`min 4.12 W`)**.
- **Track B (standby DT rails):** Audited live `regulator_summary` (`vreg_l12b_1p2` `use=1 open=0`, `vreg_l7b_2p8` `use=1 open=2` with both `6-0036` camera supplies `0` pinning parent `vreg_bob2` `fast`, `VREG_MISC_3P3` `use=2 open=1` with `0-005d-vdd`). Added reversible Limine test helper `tools/power/standby-rails-test.sh` dropping `regulator-always-on` from `VREG_MISC_3P3`, `vreg_l7b_2p8` and `vreg_l12b_1p2` (offline DTB diff verified). Ready for `setup`, 2-min nap check, and tonight's overnight sleep.

**21 December 2026 — [awake `4224 MHz` DDR floor solved: `icc_hold suspend_only=1` + `a6xx_gmu.c` stale BW fix (`linux-book4 7.3.4-10`)](memlat-handoff.md#validation-and-promotion-21-december).**
- `book4-ddr-floor-check.sh` on `7.3.4-book4 #9` proved two awake DDR floor causes: (1) `icc_hold`'s `SH1`/`MC0` `INT_MAX` holds (`cmd-db` showed `SH0`/`SH1` share VCD 1; `rmmod icc_hold` dropped `4224 MHz` from `100.00%` to `4.89%` across 8 bins, `768–4224 MHz`, with `0` CPUCP IRQs), and (2) an `a6xx_gmu.c` bug where `a6xx_gmu_set_initial_bw()` leaked `3d00000.gpu`'s APSS resume OPP vote (`8,171,875` kB/s = `2092 MHz` DDR or `16,500,000` kB/s = `4224 MHz` DDR) while `cur_freq = 300 MHz` because `a6xx_gmu_set_freq()` skips `dev_pm_opp_set_opp()` when GMU HFI bandwidth voting (`bw_index != 0`) is active (`2092 MHz` held `87.07%` with GPU `97.05%` active).
- Added `suspend_only=1` (`PM_SUSPEND_PREPARE`/`PM_HIBERNATION_PREPARE` raise, `PM_POST_SUSPEND`/`PM_POST_HIBERNATION` release; 5 UFS clocks stay held) to `tools/power/icc-hold/icc_hold.c` and verified live with a 2-min battery lid nap (`raised 2 path(s)` → `1.080 s` resume → `released 2 path(s)`, `~99.2%` CXSD/DDR, `2` CX / `1` APSS, `book4-resume-check: ok`, all 14 `icc-hold` entries `0/0` after wake). Wired `suspend_only=1` (with fallback for older kernels) into `userspace/standby/book4-el2-sleep` and `install/el2/sleep-setup.sh`.
- Committed `b87206c789c2` on `linux-book4` `book4/7.3` to drop the temporary APSS boot bandwidth vote via `dev_pm_opp_set_opp(&gpu->pdev->dev, NULL)` once GMU HFI takes over (and in `disable_irq:`). Built `linux-book4 7.3.4-10`, `linux-book4-headers 7.3.4-10`, and `book4-edge`, and synced `/var/lib/book4-repo`.
- **Verified live after reboot (`7.3.4-book4 #10`):** `icc_hold` loaded `holding 2 paths (tag 3) [suspend-only]` + `holding 5 clocks`, `ddr`/`llcc`/`ddr-qos` at `0 ms` with `0` CPUCP mailbox IRQs, and with `GPU runtime_status=active, cur_freq=300 MHz`, `interconnect_summary` showed both `icc-hold` and `3d00000.gpu` at `avg=0 peak=0` on `ebi` and `qns_llcc`. First-minute 20 s awake `qcom_stats/ddr_stats` sample (`CPU 1.44%`, `GPU 7.16%`, `29%` brightness, `0` mailbox IRQs): **`768 MHz` `85.20%`** (up from `0%` / `3.60%`; `4224 MHz` `7.48%`), battery `med 5.113 W`, `min 4.000 W` (boot-minute spike `max 9.662 W`). Remaining `768 MHz` floor is `a600000.usb`/`a800000.usb` (`peak 2,500,000`, `power/control=on`). Upstream check found the main boot BW vote cleanup already in `drm/msm` `msm-next` (`0989920b`, making `b87206c789c2` a `7.3.4` backport); narrowed the upstream submission to the missing `disable_irq:` error-unwind cleanup and sent `[PATCH] drm/msm/a6xx: clear initial bandwidth vote on GMU resume failure` via `git send-email` (`<20261221111526.12324-1-nicola084@gmail.com>`, recorded in `docs/upstream-drafts/2026-12-a6xx-gmu-initial-bw.patch`).

**21 December 2026 — [memlat checks passed and promoted to daily `linux-book4 7.3.4-9`](memlat-handoff.md#validation-and-promotion-21-december).**
- Check 1A (`0 → 2 → 0 ms` `trans_stat`) passed: after 14 h 17 min at `0 ms`, switching to `2 ms` started at `1/0/0 ms` (no gap credited), counted `5009/5010/5011 ms` (`101/39/23` transitions, `430.7` mailbox IRQ/s) over `5.010 s`, and held exact `0 ms` / `0` transitions / `0` mailbox IRQs across `10 s` paused (including a `56.87 GB/s` copy) and all `45 s` of Check 1B.
- Check 1B (`qcom_stats/ddr_stats`) found hardware DDR pinned at `100.00%` `4224 MHz` (`CP 10`, `0` transitions) during both `30 s` quiet idle and `10 s` load. `interconnect_summary` showed `icc-hold` (`tag 3`, `INT_MAX`) on `ebi`/`qns_llcc`/`qns_gemnoc_sf`/`qnm_aggre1_noc`/`qhs_ufs_mem_cfg`; a reversible A1/B/A2 reload with `icc_hold index=1` (`cpu-ufs` + 5 UFS clocks) cleared `ebi`/`qns_llcc` to `16,500,000` kB/s peak yet DDR remained `100.00%` `4224 MHz` (`A1 med 5.071 W`, `B med 5.647 W`, `A2 med 5.049 W`, 22% brightness, VNC active; `10 s` CPU4 copy `57.32 GB/s`, `0` mailbox IRQs). Remaining `4224 MHz` awake floor (`SH1`/`CN0` `INT_MAX` vs GPU/other RPMh client) parked as next awake-power follow-up.
- Fast-forwarded `book4/7.3` to `4cc0784c85b8` and pushed (`88130f540f67..4cc0784c85b8`). Built `linux-book4 7.3.4-9` + `linux-book4-headers 7.3.4-9` and synced `/var/lib/book4-repo` (ready for user install via `bash ~/book4-install-734-9.sh`, `linux-book4p` removal, and reboot).

**21 December 2026 — [first book4p overnight result](power.md#book4p-overnight-sleep-2021-december).**
- On battery for 12 h 30 min with both radios on, `7.3.4-book4p` used 604 mAh (9.69 Wh, 0.775 W). Mean current was 48.3 mA versus 48.1 mA on daily. The lower starting voltage accounts for the apparent watt reduction. No demonstrated standby saving.
- CXSD and DDR each reached 99.995%, with 14 CX entries and one APSS entry. Device resume took 1.141 s, Wi-Fi regained its lease in 13 s and the resume check passed. All three buses stayed at 0 ms with zero mailbox interrupts over 30 s. No settings changed.

**20 December 2026 — [book4p battery nap and Wi-Fi reconnection](memlat-handoff.md#second-test-boot-20-december).**
- 19:33:14–19:38:26, both radios on. CXSD and DDR each reached 99.1% with two CX entries and one APSS entry. Devices resumed in 1.094 s. The home profile regained the same lease at 19:38:39 without conflict. The reader and DSP check passed.
- Polling stayed off across resume. The copy test reached 55.57 GB/s with 0.0 CPUCP IRQ/s. The five-minute 4.27 W estimate is too short for comparison. No settings changed.

**20 December 2026 — [second book4p boot](memlat-handoff.md#second-test-boot-20-december).**
- At 19:27 the home profile automatically used the Windows MAC on `7.3.4-book4p` and received the same IPv4 lease as the daily kernel. No conflict through 19:30.
- All three buses stayed at 0 ms with zero recorded time and transitions across a 60 s sample and a 56.28 GB/s load check. No CPUCP mailbox interrupts during the minute or the timed copy. No settings changed. Keep the daily boot default.

**20 December 2026: [home Wi-Fi profile now uses the Windows MAC](firmware.md#wi-fi-address-across-boots-20-december-2026).**
- The user ran `bash ~/book4-wifi-mac.sh` on daily `7.3.4-book4`. The helper verified the saved and active setting. Independent checks matched the profile, live interface and latest kernel association to the intended values. NetworkManager reported `CONNECTED_GLOBAL` at 13:47:37 with a different lease from the disputed one and no conflict through 13:53. The second test boot above verified the setting across reboot.
- Only the home profile in private `~/src/book4-acpi/home-wifi.uuid` changed. Run `bash ~/book4-wifi-mac.sh --check` to verify or `bash ~/book4-wifi-mac.sh --undo` to restore the previous unset value from `~/src/book4-acpi/home-wifi.previous`. Scan policy, other profiles, firmware and boot settings are unchanged.

**20 December 2026: [Windows Wi-Fi address recovered](firmware.md#wi-fi-address-across-boots-20-december-2026).**
- Five Linux boots used five association MACs, one per boot, including on the daily kernel. The Windows FastConnect 7800 permanent and current values match in the active and upgrade-backup records. Original provisioning source still unknown. No changes to Wi-Fi, firmware or boot settings.
- Private files stay local. The verified address is in `~/src/book4-acpi/windows-wifi-permanent.mac` (0600), from `~/src/qcaudio-re/win/hives/SYSTEM` via `~/src/qcaudio-re/regdump.py`. Do not commit the address or hive.

**20 December 2026: [first 7.3.4-book4p boot and Wi-Fi lease conflict](memlat-handoff.md#first-test-boot-20-december).**
- Private test output `~/output_201226.txt` confirmed 0 ms on all three buses, 0.0 CPUCP IRQ/s, live DDR duration counters and 56.34 GB/s under load. A 49-minute battery sleep reached 99.9% CXSD and DDR residency with two CX entries and one APSS entry.
- Wi-Fi associated, but NetworkManager repeatedly detected another host claiming the offered IPv4 address, including after wake. The user returned to `7.3.4-book4` (2 ms verified). A different client MAC and lease succeeded on the same AP. Check the router's leases and static assignments before another test. Keep the daily default. No installed changes during diagnosis.

**19 December 2026: [radios-off overnight sleep (`0.965 W`, `12` CX entries)](power.md#radios-off-overnight-sleep-1819-december) & `linux-book4p` (`7.3.4-book4p`) side-by-side test build.**
- **Radios-off overnight (`18–19 Dec`, unmodified `7.3.4-book4` `el2-sleep`, `rfkill block all`):** `23:29:39 → 08:31:02` (`541 min`, `544 mAh` / `8.71 Wh`, `75% → 56%`, `0.965 W`, `cxsd 100.0%`, `ddr 100.0%`, **12 CX entries**, **1 APSS entry**, `1.090 s` resume, `book4-resume-check: ok`, 0 EC `-13`, 0 CDSP crashes). Soft `rfkill` yields no savings over `0.811 W` (`17–18 Dec` radios-on); `1c08000.pcie` still reloads `ath12k`, USB-C PHYs still warn `HS-PHY not in L2`, and `VREG_WCN_3P3` stays `always-on`. Next standby isolation targets DT rails (`VREG_MISC_3P3`, `VREG_WCN_3P3`, camera `vreg_l7b_2p8` / `vreg_bob2`). (Also logged 18 Dec daytime `143 min` radios-on sleep at `0.868 W`, `4` CX / `1` APSS.)
- **Side-by-side memlat + QMP test kernel (`linux-book4p` `7.3.4-8`):** Built `packages/linux-book4/linux-book4p-7.3.4-8-aarch64.pkg.tar.xz` (`BOOK4_SUFFIX=-book4p`, release `7.3.4-book4p`) from `~/src/linux-book4` branch `book4/7.3-memlat` (`4cc0784c85b8`), keeping daily `linux-book4 7.3.4-8` (`7.3.4-book4`) and `/boot` untouched until installed by the user.

**18 December 2026: [overnight baseline (`0.811 W`, 13 CX entries)](power.md#overnight-baseline-after-ambient-light-fix-1718-december) & [`2 / 0 / 2 ms` fixed-brightness watt win (`0.00 IRQ/s`, `−0.19` to `−0.37 W`)](power.md#zero-polling-quick-and-five-minute-results-18-december).**
- **Overnight baseline (unmodified `7.3.4-book4` `el2-sleep`, `bluetooth:on wlan:on`):** `21:37:47 → 09:01:54` (`684 min`, `548 mAh` / `9.25 Wh`, `0.811 W`, `cxsd 100.0%`, `ddr 100.0%`, **13 CX entries**, **1 APSS entry**, `1.142 s` resume, `book4-resume-check: ok`, 0 EC `-13`, 0 CDSP crashes). Confirms `book4-sensors r745.375343f-1` stopped the ~41k–47k/night CX wakes while leaving static standby power unchanged (`0.811 W` vs `0.806–0.808 W`). Next standby check: untraced radios-off night on the same unmodified boot.
- **Awake `2 / 0 / 2 ms` quick + 19-min fixed-brightness runs (`30%`, `--pause-autobrightness`):** `0 ms` eliminated 100% of CPU0 `apss_cpucp_mbox` IRQs (`441.18 / 0.00 / 459.73` quick; `465.90 / 0.00 / 423.00` 5-min), more than doubled CPU0 retention (`1.37 / 3.20 / 1.46 ms`) and Cluster 0 CL5 entry length (`2.41 / 6.30 / 2.54 ms`), and raised SS1 by `+12.87 pp` / `+12.46 pp`. Locked-brightness power averaged `5.81 / 5.25 / 5.44 W` (`−0.37 W` vs `mean(A)`; `−0.19 W` mean / `−0.27 W` median vs quieter A2 alone). Live `polling_interval` verified back at `2 ms` on all three buses.
- **Loaded scaling sanity check & drafted kernel/DT branch (`book4/7.3-memlat`):** Completed four `tools/power/memlat-load-check.py` A/B/A runs (`--interval 0 --cpu 4`: `53.83/53.63/53.44 GB/s`; `--interval 0 --cpu 0`: `49.29/49.68/49.89 GB/s`; `--interval 100 --cpu 4`: `52.92/52.79/53.04 GB/s`; `--interval 0 --idle-before 2` cold-idle start: `51.12/54.33/53.78 GB/s`), all hitting `DDR 4224 / LLCC 1066 / QoS 100` in phase B with `0.0 IRQ/s` at `0 ms` (an earlier transient `19.59 GB/s` unpinned dip, also seen once at `2 ms`, did not recur). `~/src/linux-book4` branch `book4/7.3-memlat` (`devfreq.c` pause/resample for `polling_ms = 0`, `scmi-qcom-memlat-devfreq.c` default `polling_ms = 0`, `hamoa.dtsi` `qcom,qmp = <&aoss_qmp>` on `sram@c3f0000`) is compile-tested and cleared for a reversible Limine test boot after tonight's unmodified radios-off overnight baseline (`book4/7.3` and `/boot` untouched).

**17 December 2026: added `--interval` (`0` / `10`–`1000` ms) and `--pause-autobrightness` guard to `memlat-test.py`.**
- Parameterized `tools/power/memlat_window.py` and `tools/power/memlat-test.py` to accept `--interval` (`0` or `10`–`1000` ms, default `100`) so `2 / 0 / 2 ms` can be tested after charging, and added `--pause-autobrightness` (refusing watt runs if `book4-autobrightness.service` is active without it, or temporarily stopping and restoring the service across the run). Verified all 11 fixture tests in `tools/power/test_memlat.py` and 3 tests in `userspace/sensors/test_autobrightness.py`.
- Cross-checked `~/src/linux-book4`: `qcom-generic-ext.c` / `qcom_generic.rst` have no SCMI notification channel, and `sc8280xp`–`sm8750` DTSIs all carry `qcom,qmp = <&aoss_qmp>` on `sram@c3f0000` (missing only in `hamoa.dtsi`). No live kernel, DT, boot, service or polling-interval changes (`ddr`/`llcc`/`ddr-qos` verified at `2 ms`).

**17 December 2026: repeat quick polling result at 14:42–14:45.**
- The user completed A/B/A with DDR stats enabled. Linux sampled transitions/s were DDR 20.74/3.80/19.64, LLCC 5.93/1.24/6.71 and DDR-QoS 2.47/0.47/2.53. CPUCP interrupts were 446.23/61.32/428.89 per second. CPU0 retention grew from a 1.54 ms control mean to 3.17 ms; SS1 rose from 30.34% to 45.15%, then returned to 32.86%. All intervals restored to 2 ms.
- The DDR duration bins stayed unchanged across all three phases, so there is no residency result. This is consistent with the missing QMP link but does not identify why the firmware counter is stationary. Further QMP overlay boot can wait. No power or performance conclusion from this run.

**17 December 2026: [DDR durations stale on the running DT](power.md#stale-ddr-duration-counters-17-december).**
- The 14:37:01 quick run stopped after A1. No B phase. All polling intervals verified at 2 ms. The live RPMh stats node lacks `qcom,qmp`, so qcom_stats skips DDR freqsync. Four older captures under `~/src/book4-acpi/linux-state/*/qcom_stats-ddr_stats.txt` have ten frequency bins each and zero duration throughout. A later successful A/B/A also found unchanged bins in all phases.
- Added an experimental, uninstalled `dts/src/x1e80100-book4-edge-14-ddr-stats.dtso`. Offline compilation and application to the local Book4 DTB changed only the stats link to AOSS. Hardware effect unverified. Keep the existing boot configuration for the overnight baseline. After a separate test boot use `python3 tools/power/memlat-test.py --probe-ddr` before comparing residency.
- Stale or unreadable DDR stats now leave the other measurements usable. Eight tests passed, including a simulated stale A1/B/A2. No live hardware, boot or service changes.

**17 December 2026: [memory polling consumers and independent DDR counters](power.md#who-consumes-memory-polling-on-this-book4).**
- On 7.3.4-book4 the firmware votes autonomously after driver setup. Found no active passive-governor dependency or memory cooling device. A zero interval would leave misleading transition accounting. Keep 2 ms as the installed default during testing and preserve firmware setup and the 4 ms CPUCP timer.
- At 14:32 the three host counters recorded 1,036/701/217 transitions in 30 s at 2 ms. Added `python3 tools/power/memlat-test.py --quick --ddr-stats` to compare sampled vote rates with independent DDR frequency durations during the existing 2/100/2 ms test. Seven fixture tests and unprivileged preflight passed. Live debugfs access needs a normal terminal. No interval, kernel or service changes during this investigation.

**17 December 2026: [five-minute polling phases at 14:10–14:27](power.md#five-minute-memory-polling-result-17-december).**
- The longer desktop run reproduced the quick test. At 100 ms, CPU0 mailbox IRQ/s fell 86.1% versus the two 2 ms controls, CPU0 mean retention reached 3.35 ms and SS1 gained 14.18 percentage points. The script restored 2 ms on DDR, LLCC and DDR-QoS, confirmed separately at 14:27.
- A1 and B both logged 24% brightness and averaged 5.424 and 5.204 W. The 0.220 W difference is preliminary. GPU runtime-active time also fell. A2 averaged 5.456 W but four of its five brightness readings were 21%. Repeat at stable brightness and comparable GPU activity, then check performance before considering a default change. No settings changed by this analysis.

**17 December 2026: [live memory polling result at 14:03–14:06](power.md#quick-memory-polling-result-17-december).**
- The user's 2/100/2 ms test at 24% brightness cut CPU0 mailbox IRQ/s from a control mean of 454.56 to 62.00 (−86.4%). Mean CPU0 retention rose from 1.53 to 3.05 ms, cluster 0 CL5 from 2.50 to 6.04 ms per entry and SS1 from 33.01% to 48.42%. The effect reversed in A2. Verified all three intervals at 2 ms again at 14:07.
- No clean full battery minutes per quick phase. The subsequent longer run is recorded above. Keep the 2 ms default pending repeatable energy and performance evidence. No suspend settings changed.

**17 December 2026: three-minute screen-on memory polling test.**
- Run `python3 tools/power/memlat-test.py --quick` from the desktop on battery. Each 2/100/2 ms phase settles for 5 seconds and samples counters for 55 seconds. B has a 90-second rollback alarm. Use the longer default run to investigate watts if mailbox IRQs fall and idle improves in B.
- Six fixture tests passed. Both read-only checks passed at 24% brightness. The live attempt stopped at sudo under NoNewPrivs before any writes. All three intervals remain at 2 ms. The subsequent desktop run is recorded above.

**17 December 2026: [awake memory polling comparison](power.md#awake-memory-polling-comparison).**
- Added `python3 tools/power/memlat-test.py` for a separate screen-on battery run now, before the overnight series. Three five-minute measurements at 2/100/2 ms with the existing drain logger, CPUCP, retention, CL5, SS1 and GPU counters. Only the host DDR, LLCC and DDR-QoS monitoring intervals change temporarily.
- Read-only preflight passed at 2 ms on all three buses. Brightness moved from 26 to 27% during preparation, so the test withholds watt comparisons on brightness drift. Five fixture tests passed including interrupted rollback. This session has NoNewPrivs and no session bus access. The short desktop run later verified live writes and restoration. The long run above provides a preliminary watt comparison.

**17 December 2026: [quiet screen-on control, 12:06–12:08](power.md#quiet-desktop-control-17-december-12061208).**
- Matched the user's 120 s domain sample to 5.68 and 5.67 W at 26% brightness. All clusters entered CL5 (61.53%, 51.99%, 54.21%). Cluster 0 averaged 2.44 ms per entry with 92.6% short of target. CPU0 still received 460.7 mailbox IRQ/s. SS1 17.25%, DRIPS correctly reserved for suspend. GPU runtime-active 40.7%, busy 0–1%. No live changes during this sample. Test host readback separately.

**17 December 2026: [awake CPU and mailbox samples](power.md#awake-cpu-and-mailbox-activity).**
- Added `tools/power/awake-idle.py`. Three active screen-on minutes drew 8.32–9.18 W. Chrome led app CPU, GPU runtime-active 91–100%. Follow-up found CPU0 receiving 1,253 CPUCP IRQ/s and averaging 360 µs per retention entry versus 2.63–2.84 ms on cores 1–3. Two independent read checks gave 4/3/3 median mailbox IRQs for DDR/LLCC/DDR-QoS frequency versus zero for controls. The energy effect of 2 ms devfreq monitoring is unknown.
- No trace, governor, polling or installed changes. For a quiet desktop sample use `python3 tools/power/awake-idle.py --domains --seconds 120` in a normal terminal. This session cannot see privileged genpd counters or desktop threads. Keep tonight's overnight run unmodified.

**17 December 2026: awake power from the widget and existing drain logs.**
- The installed widget reports absolute battery current × voltage. December through 11:41, 3,547 screen-on discharging minutes with CPU, GPU and brightness data had a 6.56 W median. With Wi-Fi up, keyboard light off, brightness 20–32% and CPU below 15% of one core, the screen-on median was 5.29 W (47 min). Seven transitions from two on minutes to three off minutes (same radio and keyboard conditions, 20–32% before blanking, ≤30% of one core in compared minutes) showed a median 2.63 W drop comparing the first two with the last two. Includes display-path and workload changes. No per-component power counters used. No live changes.

**17 December 2026: [suspend power paths on the 14-inch board](power.md#board-power-paths-on-the-14-inch-book4).**
- Extended the offline log audit. All 30 qualifying daily sleeps had PCIe link return followed by an ath12k firmware log and fingerprint bus removal followed by reader re-enumeration. Kernel teardown should lower WLAN GPIO 117 with PCI wake disabled. Bluetooth in-band sleep differs from rfkill shutdown. The fixed GPIO 214 rail stays always-on in the DT and all seven WCN PMU inputs use dummy regulators.
- Reproduced the 99 local PEP recipes. ACPI USB4 at 0x0a200000 maps to the fingerprint path with PTN3222 at 5-004f, separate from both USB-C warnings. Do not use the legacy GRUB `nomisc` helper on Limine. No live changes or extra tracing. Keep the untraced radios-on overnight baseline, then compare off/on.

**17 December 2026: [healthy EC trace at 10:01](power.md#ec-interrupt-ordering-on-resume).**
- Overnight preparation check at 10:11 found both DSPs attached, both radios unblocked and the installed logger matching the repo. No settings changed. The 10:04:52 wake produced its delayed report at 10:06:01 (69 s). Keep the charger disconnected and the lid open until the report arrives, allowing two minutes after waking.
- Private capture `~/src/book4-acpi/linux-state/ec-resume-20261217-100136-sqdi7z.trace` retained 872/872 events. All 191 bus 4 transfers succeeded. No EC IRQ or bus 5 read, so the race remains untested. CX/DDR 98.2%, CX entries 2, APSS 1. Brightness released and reclaimed. Ignore the short −2.37 W estimate.
- Added `--sleep-boot el2-sleep` to `tools/power/book4-log-audit.py`. On the daily setup, EC −13 occurred in 6/6 zero-residency and 0/24 high-residency sleeps. The healthy 685-minute case with errors was `el2-mods+hpdc`. Five of the six daily failures followed CDSP crashes. No driver change. Next measurement is the normal untraced overnight battery baseline with radios on.

**17 December 2026: [EC interrupt ordering on resume](power.md#ec-interrupt-ordering-on-resume).**
- All eight observed EC failures followed the same event-bus then battery-bus sequence. Kernel `88130f540f67` restores device IRQs before early resume re-enables runtime PM on both GENI controllers. The race is plausible and needs a trace. Added `bash tools/power/ec-resume-trace.sh` for one normal battery lid sleep. Private output goes to `~/src/book4-acpi/linux-state/ec-resume-*.trace`. Live `--check` and offline simulations passed. Privileged capture still pending. No driver, wake policy or installed changes.
- Keep the overnight baseline separate and untraced. None of the 17 daily EL2 sleeps ≥150 whole minutes on 7.3.4-book4 combined three discharging readings with positive CX residency. Leave the charger disconnected until the delayed report.

**17 December 2026: [Wi-Fi, EC and power audit](power.md#december-17-diagnostic-audit).**
- Added read-only `tools/power/book4-log-audit.py`. Across 11 saved boots, 64/64 Wi-Fi SMMU faults followed disconnects within 152 ms. The upstream REO flush report is a lead on different hardware. Of 32 qualifying sleep reports, 7 had zero CX/DDR, 6 of those followed a CDSP crash, and all 7 had EC I²C read errors during resume. PCIe and USB-C L2 warnings also occurred in all 25 high-residency reports. No live changes. Next power comparison is matched overnight battery runs with the brightness fix and radios on/off/on.

**17 December 2026: [release the ambient light claim across suspend](sensors.md#suspend-aware-brightness-17-december-2026).**
- Updated `userspace/sensors/book4-autobrightness` to handle logind sleep signals, release under a bounded delay inhibitor and reclaim on resume. Cancels the ramp and preserves the user's offset. No kernel, DSP or lid policy changes. Offline lifecycle tests passed, including real pipe closure on a failed release. Built `packages/book4-sensors/book4-sensors-r745.375343f-1-any.pkg.tar.xz` from `375343f`. Pacman dry run passed and only the brightness executable changed in the payload. Verified installed executable and local repo version r745.375343f-1. The first battery test (09:20–09:23) gave 2 CX entries, 1 APSS entry and 98.7% CX/DDR residency with auto brightness enabled. Same process released and reclaimed the sensor at −16% offset. No reliable energy saving measured yet.

**16 December 2026: [battery A/B/A](sensors.md#battery-aba-result-16-december-2026) isolated the 1 Hz CX activity to automatic brightness.**
- On/off/on: awake ADSP GLINK interrupts per 20 s 25/0/24, CX entries 190/1/192, APSS entries 10/1/9. All three sleeps had ≥98% CX and DDR residency. The client reclaimed the sensor after B. The short battery estimates are unusable. Next test is to release just the sensor claim before sleep and reclaim on wake, then measure overnight. No installed change.

**16 December 2026: use normal lid suspend on battery for the sensor comparison.**
- Open-lid AC A1: kernel s2idle entry 17:24:07.390, exit 17:24:11.010, CX 0.771 s, DDR 0.772 s. Wake IRQ 133 mapped to msmgpio 92, the sole gpio-keys switch (lid) in the live DT. No corresponding logind lid transition. The short power key press came later (17:27:16). The trigger of the lid IRQ remains unknown. No valid sleep trial. The tool now checks for battery operation, waits for normal lid suspend and prints the wake IRQ on resume. No policy or wake source changes. Live A/B/A pending.

**16 December 2026: first sensor comparison on external power (superseded above).**
- A1 at 17:18 recorded 19/19 awake ADSP gaps near one second. The lid closed at 17:18:10 and opened at 17:21:19. Omarchy locked, logind never requested suspend (`/etc/systemd/logind.conf.d/30-lid-external-power.conf` sets `HandleLidSwitchExternalPower=ignore`), and the kernel stayed at 21 successes / 0 failures. No sleep sample or brightness service change. The comparison now asks for an explicit `suspend` after each awake sample and calls `systemctl suspend` with the lid open. No policy change. Live A/B/A still pending.

**16 December 2026: traced a change in CX sleep cadence to the day automatic brightness was enabled.**
- In the sleep CSV from 16 Nov through 16 Dec (through 13:33, `el2-sleep`, `7.3.4-book4`, ≥10 whole minutes), 9/10 sleeps before 25 Nov reached CX collapse, each with a single entry. From 25 Nov, 19/28 did, median 1.005 entries per second spent collapsed. On 15 Dec there were 47,269 CX entries but only 9 APSS entries in 787 min. The ADSP sensor subscription is a candidate. The earlier ~0.7 W standby draw predates it.
- [Sensor comparison](sensors.md#testing-the-sleep-cadence) and `tools/power/sensor-cadence.py` added. Read-only run showed 19/19 ADSP GLINK gaps near 1 s while awake. A/B/A still pending (no session bus access from the assistant). No installed changes or suspend initiated.
- Separate failure on 16 Dec at 13:33: zero CX and DDR ticks, 17 APSS entries in 7 min. Fingerprint USB error -22 during pre-sleep unbind also preceded the healthy 685 min, 99.5% CXSD sleep on 1 Dec. Both USB-C L2 warnings and the Wi-Fi PCIe L2 timeout appeared on all 21 suspends this boot. All 28 SMMU translation faults identified the Wi-Fi endpoint. None of these observations singles out a cause. Only 20 sleep reports for 21 successes: on 13 Dec a second suspend 55 s after resume reused the logger's shared pre/post slots before the first delayed report.

**14 December 2026: fixed the stale `systemd --user` display environment behind six `folio chooser` SIGABRTs.**
- Six `folio chooser` aborts in 11 s (`14:58:10`–`14:58:21`): the portal file-chooser backend died in `QGuiApplication` init (`QMessageLogger::fatal` → `abort`) because the **systemd user manager** environment pointed at displays that no longer exist (`WAYLAND_DISPLAY=wayland-2`, `DISPLAY=:1`), while the live session is `wayland-1` (Hyprland `2062`, from boot) and `Xwayland :0`. Nothing listened on `wayland-2`; it was a dead socket left on 11 Dec `11:49` by a nested Hyprland launched without `start-hyprland` (DRM seat busy → Wayland backend), whose display names leaked into the shared user manager.
- Fixed live with `systemctl --user set-environment WAYLAND_DISPLAY=wayland-1 DISPLAY=:0` and removed the stale `/run/user/1000/wayland-2{,.lock}`; `systemd-run --user` now sees `wayland-1`/`:0` and `/usr/bin/folio chooser` stays up. Session-only fix (logout/reboot also clears it); no repo change.

**11 December 2026: post-4.6.1 drift cleanup (0 failed units, `mkinitcpio` unpinned, stock `omarchy.notifications`) and `sda6` reclaimed for stock ISO testing.**
- Reclaimed `sda6` (`74.5 GiB`) to unallocated space for a separate stock `edge-snapdragon` ISO install test: cleaned old caches/ISOs/snapshots/VMs, backed up `sda1`, `sda7` (`BOOK4ESP`), `sfdisk -d`, and `efibootmgr -v` to Unraid (`book4-pre-stock-iso-20261211`, SHA-256 verified), ran `btrfs balance` + `btrfs device remove /dev/sda6 /`, and deleted `sda6`. Daily `/` is now single-device btrfs on `sda5` (`50G / 121G`, `65G` free) alongside `74.5 GiB` unallocated.
- Masked `samsung-galaxy-book4-edge-14-bdaddr@.service` (installed by Omarchy 4.6's `samsung-galaxy-book4-edge-14-support 1-1`, previously racing `book4-bt-addr.service` and failing at boot) — 0 failed systemd units.
- Removed `mkinitcpio` from `IgnorePkg` in `/etc/pacman.conf` and upgraded `mkinitcpio 42.1-1` → `42.2-1` cleanly (`book4-boot` rebuilt the `7.3.4-book4` EL2 UKI; `pacman -Qu` empty).
- Removed leftover unowned `/usr/lib/modules/7.3.4-book4/updates/dkms/v4l2loopback.ko` (plus `depmod -a 7.3.4-book4`), `/etc/systemd/system/v4l2-relayd@book4.service.d`, and old `/etc/pacman*` backups.
- Switched `~/.config/omarchy/shell.json` from Oct-16 `nicola.notifications` back to stock 4.6.1 `omarchy.notifications` (archived `nicola.{notifications,agents,dock}` to `~/backup/omarchy-plugins-20261211/`), removed redundant `SUPER + code:49` Quake binds from `~/.config/hypr/bindings.lua`, and removed stale `~/.local/bin/{claude,grok}` symlinks (`machine-setup` snapshot `43dcc78`).

**10 December 2026: upgraded to Omarchy 4.6.1-1, switched to Omarchy's stable ARM mirror, and unpinned `folio`.**
- **Mirror switch & `folio` unpin:** `/etc/pacman.d/mirrorlist` still pointed at rolling plain-HTTP `archlinuxarm.org`, where `extra/hyprgraphics 0.8.0-1` bumped `libhyprgraphics.so=6-64` → `7-64` ahead of `[omarchy]` stable's `hyprland 0.57.2-12.1` (`libhyprgraphics.so=6-64`). Switched `/etc/pacman.d/mirrorlist` to `/usr/share/omarchy/default/pacman/aarch64/mirrorlist-stable` (`https://arm-stable-mirror.omarchy.org/$arch/$repo`, matching `[omarchy]` stable), commented out unused `[aur]` in `/etc/pacman.conf`, and removed `folio` from `IgnorePkg` (keeping `IgnorePkg = mkinitcpio`).
- **Omarchy `4.6.1-1` upgrade & post-upgrade drift audit:** Completed `book4-update` (`omarchy 4.6.0-1` → `4.6.1-1`, `omarchy-settings 4.6.1-1`, `hyprland 0.57.2-12.1`, `aquamarine 0.16.0-1.4`, `folio 0.6.1-1` → `0.8.7-1`, `linux-omarchy 7.3.6-47`, `linux-omarchy-dtbs 7.3-141`, plus AUR updates `antigravity-ide 2.10.0-1`, `artcraft-launcher-appimage 0.20.9-1`, `ocrmypdf 17.15.1-1`). All 9 `4.6.1` migrations cleanly no-op'd on Book4 Edge; new `omarchy-settings` drop-ins `/etc/mkinitcpio.conf.d/omarchy_compression.conf` (`COMPRESSION="zstd"`, verified `CONFIG_RD_ZSTD=y` in `linux-book4 7.3.4-8`) and `omarchy_mount_events.conf` coexist cleanly with `book4.conf`. `book4-boot` rebuilt `7.3.4-book4` EL2 UKI cleanly (`/boot/limine.conf` 9 entries, `631M / 1.5G`), `90-book4-verify.sh` passed 8/8 (`linux-book4 7.3.4-8`, `libfprint-sdcp`, `fastrpc-book4`, `linux-modules-cleanup.service` masked, `book4-el2 status` ok, Hyprland `0.57.2-12.1` config ok, 0 `.pacnew`/`.pacsave`), and all 12 `[book4]` packages in `/var/lib/book4-repo` stay in sync.

**8 December 2026: fixed `qcom-soundwire` runtime-PM self-deadlock (`pipewire` `D`-state hang / 101 s failed suspend) and packaged `linux-book4 7.3.4-8`.**
- **Root cause:** Before `18:06`, `pipewire` (`pid 2613`) wedged in `D` state inside `snd_pcm_prepare()` → `dapm_power_widgets()` → `async_synchronize_cookie_domain()`, causing the `18:49:05 → 18:50:46` suspend attempt to stall for 101 s (`user.slice` freeze 60 s timeout + two 20 s kernel task-freeze timeouts on `pipewire`) and fail with `-EBUSY`. Live sysfs/process inspection showed `6ad0000.soundwire` stuck in `runtime_status = resuming`, its child `wcd9380-codec` (`sdw:2:0:0217:010d:00:4`) stuck in `status = Alert` / `runtime_status = suspended`, and `irq/259-soundwire` + `kworker/u50:4+async` + `kworker/5:1+device_link_wq` wedged in `D` state. Because commit `3db44c681d91` sets `ctrl->clock_stop_not_supported = true` on `SWRM_VERSION_2_0_0+`, `swrm_runtime_resume()` called `sdw_handle_slave_status()` synchronously while the controller was still in `RPM_RESUMING`; when `wcd9380-codec` reported `SDW_SLAVE_ALERT`, `sdw_handle_slave_alerts()` called `pm_runtime_get_sync(&slave->dev)`, deadlocking on its parent controller's own runtime resume (and calling `sdw_handle_slave_status()` from `qcom_swrm_irq_handler()` could likewise AB-BA deadlock with `synchronize_irq(ctrl->irq)` in `swrm_runtime_suspend()`).
- **Fix & package (`linux-book4 7.3.4-8`):** Committed `88130f540f67` on `linux-book4` (`book4/7.3`) to defer `sdw_handle_slave_status()` to a `status_work` workqueue (reading `SWRM_MCP_SLV_STATUS` into a local array under `pm_runtime_get_sync(ctrl->dev)`, masking `SLAVE_PEND_IRQ` until handled/cleared, serializing `ctrl->intr_mask` updates under `intr_mask_lock`, marking the controller active before `qcom_swrm_init()`, and calling `disable_work_sync(&ctrl->status_work)` in `remove`/error unwind). Bumped `packages/linux-book4/PKGBUILD` to `7.3.4-8`, synced `/var/lib/book4-repo`, and installed `linux-book4` + `linux-book4-headers` `7.3.4-8` (Limine EL2 UKI rebuilt cleanly; reboot needed to clear the live `D`-state deadlock on `7.3.4-book4 #6` and boot into `7.3.4-8`).

**7 December 2026: stopped `cdsprpcd` 32% CPU `ENOSPC` spin loop and renamed `[book4]` FastRPC package to `fastrpc-book4`.**
- **Root cause:** During the 5 Dec (`14:53`) Omarchy 4.6 upgrade, `[omarchy]`'s newly added `fastrpc 1.0.10-2` silently replaced `[book4]`'s patched `fastrpc r402.89508ea-2` (`[omarchy]` precedes `[book4]` in `/etc/pacman.conf` and `1.0.10-2 > r402.89508ea-2`). `[omarchy]`'s `fastrpc` ships `/usr/lib/udev/rules.d/60-fastrpc.rules` and `/usr/lib/systemd/system/cdsprpcd.service`, which auto-started `cdsprpcd` on boot, crashed `remoteproc1` (`cdsp`), and left `cdsprpcd` retrying `attachguestos` every 100 ms with `ENOSPC` (`No space left on device`), burning ~32% CPU (~15 h CPU time) and pushing idle battery draw to ~11–15 W while also dropping our 3 NPU patches (`0001`–`0003`).
- **Permanent fix:** Renamed `packages/fastrpc/` → `packages/fastrpc-book4/` (`provides=('fastrpc=1.0.9')`, `conflicts=(fastrpc)`, `replaces=(fastrpc)`), updated `packages/book4-sensors/PKGBUILD`, `packages/book4-edge/PKGBUILD`, `install/arch/book4-repo.sh`, CI scripts, and docs, and added a `fastrpc-book4` / `cdsprpcd.service` guard to `userspace/update/book4-post-update-check`. Stopped `cdsprpcd`, removed `[omarchy]`'s `fastrpc`, synced `/var/lib/book4-repo` (`fastrpc-book4`, `book4-sensors`, `book4-edge`), and installed them (`remoteproc1` stays `crashed` until next reboot, after which NPU `libcdsprpc.so` is clean and `cdsprpcd` never auto-starts).

**5 December 2026: fixed `qcom_iris` `IRIS_CORE_ERROR` / `disable_irq()` deadlock and packaged `linux-book4 7.3.4-7`.**
- **Iris deadlock root cause (Chrome video hang + `s2idle` freeze failure):** On 4 Dec (`12:31`), `qcom-iris` hit an SMMU fault (`iova=0x00000000`, `cb=8`) and entered `IRIS_CORE_ERROR` (`system error 0x5000002`/`0x5000003`). Subsequent `iris_core_init()` calls saw `IRIS_CORE_ERROR` and jumped to `error:`, overwriting `core->state = IRIS_CORE_DEINIT` without unloading firmware or powering off, so `iris_sys_error_handler()`'s `iris_core_deinit()` became a no-op (`failed to map firmware in IOMMU: -17` `-EEXIST` and unbalanced IRQ `193`). At `12:46`, `ThreadPoolSingl` (`pid 150415` in Chrome GPU process `39351`) hit `-EEXIST` in `iris_fw_load()` while holding `core->lock` and called `iris_vpu_power_off()` → `disable_irq(193)` → `synchronize_irq()`, deadlocking AB-BA with `irq/193-iris` (`pid 656`) waiting on `mutex_lock(&core->lock)` — breaking Chrome video playback and blocking `s2idle` task freezing (`Freezing user space processes failed after 20.009 seconds`).
- **Fix & package (`linux-book4 7.3.4-7`):** Committed `4803da44758d` on `linux-book4` (`book4/7.3`): keep `IRIS_CORE_ERROR` in `iris_core_init()` (`goto exit;`), schedule `sys_error_handler` on `iris_wait_for_system_response()` timeout, track `core->hw_powered` under `core->lock`, use `disable_irq_nosync()` in `iris_vpu_power_off()` and guard `iris_fw_unload()` / `iris_hfi_isr_handler()` against powered-off access, and move `synchronize_irq(core->irq)` outside `core->lock` in `iris_core_init()` error unwind, `iris_core_deinit()`, `iris_pm_suspend()`, and `iris_pm_resume()` (plus `cancel_delayed_work_sync(&core->sys_error_handler)` in `iris_remove()` and locking `core->state` in `iris_hfi_gen2_handle_system_error()`). Bumped `packages/linux-book4/PKGBUILD` to `7.3.4-7`, synced `/var/lib/book4-repo`, and installed `linux-book4` + `linux-book4-headers` `7.3.4-7` (Limine EL2 UKI rebuilt cleanly; reboot needed to clear the live `D`-state deadlock and boot into `7.3.4-7`).
- **UCM adopted by Omarchy 4.6 `alsa-ucm-conf`:** Omarchy 4.6's `alsa-ucm-conf` (`1.2.16.1.r45.gd260eed-11`) shipped `Samsung-GalaxyBook4Edge.conf` and `Samsung-GalaxyBook4Edge-HiFi.conf` directly from `book4-edge-linux` (plus a `NP94[04]XMA` DMI rule in `x1e80100.conf`), causing a file conflict during `book4-update`. Dropped those two files from `packages/book4-edge/PKGBUILD` (keeping the `conf.d` symlink and `userspace/audio/ucm2/` in-repo), rebuilt/installed `book4-edge`, and synced `/var/lib/book4-repo` to unblock the 4.6 upgrade.
- **Omarchy 4.6.0 upgrade & shell sync:** Completed `omarchy-update` to `4.6.0-1` (`hyprland 0.57.2-12`, `quickshell 0.3.2-15`, `linux-omarchy 7.3.6-29`) after adding `/usr/local/bin/limine-mkinitcpio` shim wrapping `book4-boot hook-install <<< "all"` so 4.6's Snapdragon migrations rebuilt the `linux-book4` EL2 UKI cleanly. Switched `nicola.agents` and `nicola.dock` in `~/.config/omarchy/shell.json` back to 4.6 stock (`omarchy.agents` now includes `retrieveUserQuota` fallback + local/Tailscale models), and removed the 4.5 `slotSize` workaround in `userspace/omarchy/plugins/nicola.power-graph/Panel.qml` for 4.6's auto-widening `BarIconButton` `labelExtent`.

**3 December 2026: added `nicola.power-graph` Omarchy bar widget; `icc_hold clks=ref_clk` still lost UFS on resume — expanded to all 5 non-lane UFS clocks.**
- **UFS root disk loss on `7.3.4-6` despite `icc_hold clks=ref_clk` (extended to 5 non-lane clocks):** Boot `-1` (`2059bfab`, `7.3.4-book4 #6` with `icc_hold clks=ref_clk`) lost the UFS root disk on resume from the `17:23:02` `s2idle` sleep (3rd loss since `7.3.4-5`, 1st with `ref_clk` held). Because `omarchy-shell`'s lock screen was already resident in RAM, it showed up as fingerprint unavailable (`a200000.usb` stayed unbound) and valid password failing PAM auth (`pam_unix`/`unix_chkpwd` couldn't access disk; zero disk writes after `17:23:02 PM: suspend entry (s2idle)`). Extended `userspace/standby/book4-el2-sleep` and `install/el2/sleep-setup.sh` to hold all 5 non-lane UFS clocks (`core_clk,bus_aggr_clk,iface_clk,core_clk_unipro,ref_clk`) via `icc_hold`, matching the pre-`f07317a8d57f` (`7.3.4-4`) 0-loss baseline; rebuilt/installed `book4-edge`, synced `/var/lib/book4-repo`, and reloaded `icc_hold` live (verify `holding 5 clocks` and next battery sleeps for CXSD ~99% + zero UFS losses).
- **Book4 wattage graph plugin (`userspace/omarchy/plugins/nicola.power-graph/`):** Added the Omarchy shell `bar-widget` plugin displaying live `samsung-galaxybook-battery` wattage in the bar (`5.6W`, `+28W` charging, `AC` when idle) and an interactive popup graph (`1h`/`6h`/`24h`/`7d`, min–max band, battery % overlay, hover CPU/GPU/brightness/top-3-process breakdown from `~/.local/state/book4-drain/drain-*.csv`, and last sleep summary from `/var/log/book4-sleep.csv`); enabled in `~/.config/omarchy/shell.json` and pushed `machine-setup` snapshot `26fe17c` to Unraid.

**2 December 2026: overnight `MODS + HPDC` sleep stayed at `0.77 W` (no gain); PSR1 Stage 1 parked; Iris + `qcom-va-driver` working system-wide.**
- **Overnight `MODS + HPDC` EC standby test (`0.77 W`, no gain):** `20:53–08:18` (`685 min` / `11 h 25 min` on battery, `bluetooth:on`, `wlan:on`, `test-ecstandby-el2.efi` with `icc_hold clks=ref_clk` + `a200000.usb` unbind): `539 mAh = 8.82 Wh = 0.77 W`, `aosd 0.0%`, `cxsd 99.5%`, `ddr 99.6%`, `41,228` CX entries (~1/s), `10` APSS wakes; `book4-ec-standby` confirmed `MODS (44) = 0, HPDC (49) = 1` pre-suspend and restored on wake; `resume devices took 1.146 s`, `book4-resume-check: ok` (zero UFS loss, zero xHCI hang). Matches the `0.70–0.81 W` `[el2-sleep]` baseline (`MODS + HPDC` ruled out as the gap to Windows' `0.11 W`). Test UKI, hook, and Limine entry removed (`icc_hold.ko` kept).
- **PSR1 Stage 1 link-standby parked:** Tested `msm` PSR1 link-standby (`DP_PSR_MAIN_LINK_ACTIVE` for `DP_PSR_NO_TRAIN_ON_EXIT=0`, DPCD `0x170=0x03`, `0x2006..2008=00 00 00`) on `7.3.4-book4` (`msm.psr_enabled=1`). DPU runtime-suspended during idle and ISR logging confirmed hardware asserts `PSR_CAPTURE_INT` (`0x4`) followed 1 frame (`8.35–8.86 ms` at 120 Hz) later by `PSR_UPDATE_INT` (`0x1`) and `PSR_EXIT_INT` (`0x10`), with zero PSR timeouts. However, both `PSR_UPDATE_INT | PSR_CAPTURE_INT` and `PSR_UPDATE_INT`-only still blinked to black at 120 Hz (brief transition pulses at 60 Hz extended-vblank) and hit `dpu_crtc_disable: wait for frame done failed`; deferring `PSR_EXIT` past `wait_flush()` broke DPU↔DP frame lock (`blinks to black always`). Parked PSR1, removed `/usr/lib/modules/7.3.4-book4/updates/msm.ko` and `# >>> psr1-test`, and reverted `linux-book4` `dp/*` edits; `book4-refresh` 60 Hz (`-1.27 W`) stays the clean awake win.
- **Iris & `qcom-va-driver` VA-API bridge enabled:** Active firmware is `vpu30_p4_s7.mbn` (`vfw-0:rel0095`, `Sep 29 2025`, `sm8550_data` fallback); direct V4L2 (`/dev/video13`) passed 1080p baseline, EL2 runtime-PM suspend/resume (`autosuspend_delay_ms=1500`), and headless `2832×1700` `screenrecording-2026-11-18_12-38-14.mp4` decode. Applied and pushed the 5 Radxa `qcom-iris` patches (`8623fea4e410..08aeb82e698e`) plus error-recovery fix (`08442dbc9787`, `reinit_completion(&core->core_init_done)` + `pm_runtime_resume_and_get` in `iris_sys_error_handler`) to `linux-book4` (`book4/7.3`), and live-reloaded `/usr/lib/modules/7.3.4-book4/updates/qcom-iris.ko`. Packaged `radxa-pkg/qcom-va-driver` `1.1.1-1` (`ee8622c`, GPU copy + Vulkan VPP, `-Dcdsp_vpp=disabled`) in `packages/qcom-va-driver/`, added it to local `[book4]` and CI allowlists, installed system-wide (`/usr/lib/dri/qcom_drv_video.so` + `msm_drv_video.so`), and added `AcceleratedVideoDecoder` to `~/.config/chrome-flags.conf`. Verified H.264/HEVC/VP9/AV1 decode, H.264 encode, Vulkan VPP (`scale_vaapi`), zero-copy `mpv --hwdec=vaapi` (`VO: [gpu-next] 2832x1700 vaapi[nv12]`), Chromium YouTube AV1 (`av01.0.05M.08`), and auto-load without `LIBVA_*` env vars, all with zero SMMU/Iris kernel errors.
- **Packages synced (`linux-book4 7.3.4-6` + `/var/lib/book4-repo`):** Bumped `packages/linux-book4/PKGBUILD` to `7.3.4-6` (`_commit=08442dbc9787`), baking in `icc_hold clks=ref_clk` and all 6 Iris commits, removed the `updates/{icc_hold,qcom-iris}.ko` overrides, synced `linux-book4` / `linux-book4-headers` `7.3.4-6`, `fastrpc r402.89508ea-2`, `book4-edge-firmware 2026.11.30-1`, and `qcom-va-driver 1.1.1-1` into `/var/lib/book4-repo`, and upgraded `linux-book4` (`pacman -Sl book4`: all 12 packages in sync and `[installed]`).
- **Post-reboot `7.3.4-6` NPU verification, online sync, rail/DPCD audit, & `ROADMAP.md` refresh:** Booted cleanly into `7.3.4-book4 #6` (`tainted=12288`, `remoteproc0`/`1` attached, zero `updates/` overrides) and verified the system-packaged NPU stack (`bash tools/npu/dspsignal-test.sh`: `130=1`, `259=1`, `/usr/share/qcom/x1e80100/dsp/cdsp/fastrpc_shell_unsigned_3`, `create_queue2 succeeded`, `llama-completion` `HTP0` `136.91 tok/s` prompt / `46.62 tok/s` eval, `exit 0`, `remoteproc1` stayed `attached`; CDSP `sleep_statsi.c:537` idle-wakeup crash remains open). Triggered online `[book4]` workflow run `#46873314905` for the 8 out-of-sync/missing public packages; read-only OLED DPCD check on `/dev/drm_dp_aux2` (`0x300 = 00 00 00` after overnight `s2idle`, confirming `VREG_EDP_3P3` powers down while `ATNA40CU07` keeps brightness working) and `regulator_summary` audit (`vreg_l7b_2p8` `always-on` HPM pinning `vreg_bob2`, `vreg_wcn_3p3` unreferenced by `wcn7850-pmu`); refreshed `docs/ROADMAP.md`.
- **Wake-on-plug-in during sleep verified & `book4_dsp_sleepstate` blacklisted:** Closed-lid charger plug-in during `s2idle` woke cleanly (`13:26:48 → 13:27:00`, `1.087 s` resume), negotiated `5000 mV / 3000 mA (PDO 1)` → `20000 mV / 3000 mA (PDO 5)` (60 W), re-entered `s2idle` (`+593 mAh` over 23 min), and woke cleanly on unplug (`0.281 s`, `book4-resume-check: ok`). However, 8.5 ms into the `13:27:24` `PM_SUSPEND_PREPARE`, `book4_dsp_sleepstate` (still auto-loaded via `book4,dsp-sleepstate` in `x1-el2-book4.dtso`, even though `docs/power.md` showed it isn't needed for CX collapse) rang `smp2p-cdsp`'s `"sleepstate"` doorbell and woke CDSP straight into `sleep_statsi.c:537` (`ERROR: Bad wakeup delta` / `Bad component exit latency delta`), leaving `cxsd`/`ddr` at `0.0%` for the 23 min charging sleep. Added `userspace/modprobe/book4-no-sleepstate.conf` to `book4-edge`, rebuilt/installed `book4-edge`, synced `/var/lib/book4-repo`, and unloaded `book4_dsp_sleepstate` live (verify one short battery nap after next reboot to confirm CXSD stays ~99% without it).

**1 December 2026, 20:30: 17 s resumes = fingerprint USB controller dying; it is now unbound across sleep (`book4-resume-check` `pre`/`post`).**
- Every slow resume (`resume devices took 14.9–17.2 s`) is `xhci-hcd.1.auto` (`a200000.usb`, `usb_2`, EGIS reader `1c7a:05a1`): `Abort failed to stop command ring: -110`, `xHCI host controller not responding, assume dead`, `HC died`, `Timeout waiting for reset device command`. Then `book4-resume-check` rebinds it 15 s after the resume. Journal since 20 Nov: once before `7.3.4-5` (25 Nov, charger plugged in during resume), and 5 of about 12 resumes on `7.3.4-5` (27 Nov 13:33 and 17:55, 1 Dec 12:32, 16:25, 20:00). The `20:00` one already had the `clk8` hold, so `clk8` is not the cause. The other UFS clocks no longer leaked since `f07317a8d57f` (`gcc_aggre_ufs_phy_axi` etc.) remain a guess. The reader's pre-suspend resets (`usb 1-1: reset` from fprintd) don't separate the good resumes from the bad.
- Workaround: `book4-resume-check` `pre` unbinds `a200000.usb` from `dwc3-qcom` (marker `/run/book4-resume-check.usb2`), and `post` binds it again and queues `systemctl --no-block try-restart fprintd`. Measured while awake: unbind `3 ms`, bind `6 ms`, reader back within a second. The 15 s check stays as a backstop. A proper fix would be in the kernel or DT (`xhci` reset-on-resume for this controller, or finding what the controller loses in s2idle).
- **Verified 20:22–20:24 (2 min nap):** `resume devices took 1.138 s` (was 17 s), no `xhci-hcd.1` errors, reader re-enumerated at wake, lock screen asked for the finger 2 s after wake (`fingerprint-recovered`), 15 s check `ok`, UFS fine (with the `clk8` hold), CXSD about 97 % of the nap (130 entries).

**1 December 2026: UFS root disk lost twice after `s2idle` on `7.3.4-5`; fixed by holding UFS `ref_clk` (`clk8`) through sleep (`icc_hold clks=ref_clk`).**
- Both boots (`13:26`, second sleep of the boot; `17:00`, first sleep, `msm.psr_enabled=1` PSR1 test entry) end on disk at `PM: suspend entry (s2idle)` and nothing after it, so the root disk went away during resume. `book4-el2-sleep` had run on both (`UFS held`, `sync_state forced on 4 provider(s)`). The first loss came before the PSR test boot, so PSR is not the cause.
- Count from the journal (since 23 Nov) and `/var/log/book4-sleep.csv`: `7.3.4-book4` up to `-4` shows 0 losses in more than 30 resumes; `7.3.4-5` (installed 27 Nov 13:15) shows 2 losses in about 13 resumes. The earlier losses (`7.3.0-78`, `7.3.6-6`) were stock `linux-omarchy` test kernels.
- Main suspect: `f07317a8d57f` (UFS lane clocks), new in `-5`. Before it, `ufshc` leaked enables on `ref_clk` = `clk8` (RPMh `LN_BB_CLK3`, which also votes in the sleep set), so the UFS PHY's XO buffer was never released in sleep. With the fix it is released. That brings back the known resume fragility (`docs/power.md` "Forcing the sync breaks resume": `qcom-qmp-ufs-phy 1d80000.phy: phy initialization timed-out`). The `icc_hold` active-only (`tag=3`) hold does not cover the clock. This is not proven yet: the failure can't be logged because it takes the only disk. Also seen: every good resume today took `17 s` in `resume devices` (`xhci-hcd.1.auto: Abort failed to stop command ring: -110`), which is a separate USB issue.
- **Fix (keeps `f07317a8d57f`):** `tools/power/icc-hold/icc_hold.c` gained `clks=` (`of_clk_get_by_name()` + `clk_prepare_enable()` on each `nodes=` node, released on unload). `book4-el2-sleep` (and the old `install/el2/sleep-setup.sh`) now load `icc_hold nodes=/soc@0/ufshc@1d84000 tag=3 clks=ref_clk`, and warn if `holding ... clock ref_clk` is missing (an older `icc_hold` ignores the parameter). Running system: built against `7.3.4-book4`, installed as `/usr/lib/modules/7.3.4-book4/updates/icc_hold.ko` (shadows the `linux-book4` `extra/` copy until the next kernel build picks up the source), reloaded live. `clk_summary` shows `clk8` enable count `2` (`ufshc` + hold), so it stays at `1` when UFS gates its clocks.
- **Deep sleep cost: none measured.** `clk8` was effectively held the same way before `7.3.4-5` (leaked), and the CSV shows the same sleep with and without it: 26 Nov `17:28`, `102 min`, `0.806 W`, CXSD ~100 % (leaked) vs 1 Dec `10:08`, `143 min`, `0.808 W`, CXSD `99.3 %` (released). The hold only blocks XO shutdown at AOSD, which `aoss_cxsd_only` already disables (hourly resets). If AOSD is turned back on (`BOOK4_AOSD=1`), try the active-only `clk8_ao` (`RPMH_LN_BB_CLK3_A`) instead.
- To verify: sleeps on battery without a disk loss (two losses in about 13 resumes before), and `book4-sleep` CXSD staying around 99 %.

**30 November 2026: display power (`60 Hz` extended-vblank saves `1.27 W`, `book4-refresh` packaged) and `linux-omarchy` `7.3.6-6` `pm_test` narrowing (`arewearmyet#10`).**
- **Display power (awake gap vs Windows):** Windows DSDT (`\_SB.GPU0._ROM.PCFG`) caps PSR at `EDPMaxPsrVersion=1` (`540000` kHz, `EDPDSCOverride=3`), and `monitordriver_ss.inf` binds `Monitor\SDC4189` (`ATNA40CU07-0`) to `DPI200_DRR`. Panel DPCD (`0x70..73 = 033a400b`, `msa_ign=1`) supports PSR2 + 48–120 Hz VRR (`219.842 kHz` fixed line rate), with `DP_PSR_NO_TRAIN_ON_EXIT=0` (requires link retrain on exit). Booting `7.3.4-book4` with `msm.psr_enabled=1` flickered black (`dp_ctrl.c` disables the mainlink without retraining on exit, and `dpu_crtc.c` trips `driver disabled vblank in self-refresh`). Switching `eDP-1` on Hyprland 0.57.2 (`hyprctl eval 'hl.monitor(...)'`) to an EDID-matched extended-vblank 60 Hz modeline (`655.13 2880 2912 2920 2980 1800 3640 3648 3664 +hsync -vsync`) ran clean with zero kernel errors and dropped awake draw from `6.05 W` (`120.00 Hz`) to `4.78 W` (`59.99 Hz`, min `4.66 W`, `-1.27 W`) at 36.5 % brightness. Added `userspace/desktop/book4-refresh` + `book4-refresh.service` to `book4-edge` (60 Hz on battery, 120 Hz on AC, event-driven via UPower/logind/Hyprland socket2).
- **`linux-omarchy` `7.3.6-6` EL1 `pm_test` follow-up (`arewearmyet#10`):** `pm_test=devices` passed (`rc=0`, UFS resumed cleanly; `ath12k` hit `wiphy_resume -108` + HW restart and recovered). `pm_test=platform` (stopping before `s2idle_loop()`) reproducibly failed in `late`/`noirq`: without `pcie_port_pm=force` (stock cmdline), one run woke the display with the UFS disk lost and a second hard-reset; with `pcie_port_pm=force`, 2/2 runs hard-reset. Posted update to `https://github.com/birkskyum/arewearmyet/issues/10#issuecomment-7273931836`.
- **Fixed `ec-standby-test.sh` / `book4-boot` UKI pruning:** `book4-boot`'s `limine()` prune glob (`book4-*-el2.efi`) deleted `book4-ecstandby-el2.efi` right after `ec-standby-test.sh setup` built it. Renamed the test UKI to `/boot/EFI/Linux/test-ecstandby-el2.efi`, guarded `book4-boot`'s prune loop with `.uki-$r.sum`, and rebuilt/verified `test-ecstandby-el2.efi` on `/boot`.
- **`dspsignal-test.sh` fix & NPU audit (`0041`):** the 10:45 `llama-completion` run hung for 60 s before reaching `llama_backend_init()`, `dspqueue`, or `dspsignal` because plain `timeout` puts `llama-completion` into a background process group with stdin still on the tty, so `console::init()` (`tcsetattr(0)`) tripped `SIGTTOU`. Fixed `tools/npu/dspsignal-test.sh` (`timeout --foreground` + `< /dev/null`) and broadened its `journalctl` grep to also include `fatal error`, `crash detected`, `Unsigned PD`, `Successfully opened`, and `created Queue`. Offline audit shows `0041` + `0002` match `dsp-kernel`; when a probe bypassed `console::init()` on `7.3.4-5`, the CDSP hit `fatal error received: sleep_statsi.c:537` during `FASTRPC_IOCTL_INIT_CREATE` before `dspqueue`/`dspsignal` ran — needs a clean post-reboot run of `dspsignal-test.sh`.
- **NPU Queue Monitor root cause, `0003` patch, & working `HTP0` inference (`CDSP.HT.2.9.c1-00078-HAMOA-1`):** Clean-boot `dspsignal-test.sh` run at 13:52 probed `130=1`, `259=1`, spawned the unsigned PD, created/imported Queue 0 with `dspsignal`, and then timed out every 1 s in `dspsignal_wait` (`Error 0xc`) with zero CDSP crash (`remoteproc1` stayed `attached` and system stayed alive). Disassembly of `~/npu/rt/share/qcom/x1e80100/dsp/cdsp/fastrpc_shell_unsigned_3` shows `CDSP.HT.2.9.c1-00078-HAMOA-1` removed the per-queue `qurt_thread_create` worker from `dspqueue_import` (unlike `00451`) and instead implements host-driven `dspqueue_rpc_queue_monitor` (method 9) and `dspqueue_rpc_create_queue2` (method 10) in `dspqueue_rpc_slim`. Added host-side `dspqueue_rpc_create_queue2` auto-detection and an async `dspqueue_queue_monitor_thread` calling `dspqueue_rpc_queue_monitor` to `~/npu/fastrpc` (`book4-dspsignal`), rebuilt/installed `~/npu/rt/lib/libcdsprpc.so`, and exported `tools/npu/fastrpc-patches/0003-dspqueue-add-Queue-Monitor-support-for-newer-CDSP-fi.patch`. After an earlier 14:25 run hit the pre-existing `sleep_statsi.c:537` (`sleepStats_adjustLatency()` >750 ms or >15x wakeup latency delta) CDSP crash during `FASTRPC_IOCTL_INIT_CREATE` before `0003` ran, a clean-boot `dspsignal-test.sh` run at 14:35 passed (`exit 0`): `130=1`, `259=1`, `create_queue2 succeeded`, Queue 0 imported, `dspsignal_domain_deinit` clean, zero kernel errors, `remoteproc1` stayed `attached`, and `llama-completion --device HTP0` generated 31 tokens on battery (`138.98 tok/s` prompt eval, `47.54 tok/s` eval, `0.3%` unaccounted time). Reported findings and patch to `https://github.com/qualcomm/fastrpc/issues/377#issuecomment-7280224582`.
- **NPU packaged (`fastrpc`, `book4-edge`, `book4-edge-firmware`):** Rebased `dspsignal` (`0001`), Queue Monitor using `dspqueue_domain_queues_lookup()` (`0002`), and `FASTRPC_MAP_MAX` +2 extended-map flags (`0003`) onto `v1.0.9` (`89508ea`) in `packages/fastrpc/` (`r402.89508ea-2`); added `userspace/npu/70-book4-fastrpc.rules` (`fastrpc-cdsp*` + `dma_heap/system` mode `0660`, group `fastrpc`) and `userspace/npu/70-book4-fastrpc.yaml` (`/usr/share/qcom/conf.d/70-book4.yaml`) to `packages/book4-edge/`; staged all 18 `CDSP.HT.2.9.c1-00078-HAMOA-1` user-PD shells to `/usr/share/qcom/x1e80100/dsp/cdsp/` in local-only `packages/book4-edge-firmware/` (`2026.11.30-1`, widening `install/arch/firmware-stage.sh` `windows:` find to `-maxdepth 3`). Built and installed all 3 packages cleanly (`rm -f /etc/udev/rules.d/70-book4-fastrpc.rules`, no live `adsprpcd` restart), updated `tools/npu/dspsignal-test.sh` to default to the system packages, and verified `/usr/lib/libcdsprpc.so` (`130=1`, `259=1`), `/usr/share/qcom/conf.d/70-book4.yaml`, and `/usr/share/qcom/x1e80100/dsp/cdsp/fastrpc_shell_unsigned_3` resolution (first CDSP wakeup during `caps` after 19 min idle hit `sleep_statsi.c:537`, leaving final system-wide `HTP0` inference test for after next reboot).

**27 November 2026, 12:57: 0% deep sleep traced to `sdw:2` `Alert` clash; built `linux-book4` `7.3.4-5` with UFS `clk8` + `soundwire-qcom` fixes.**
- The 50-minute `11:33` sleep hit `0%` `cxsd`/`ddr` (`1.64 W`) despite `apss`/`adsp`/`cdsp` sleeping cleanly and an identical `vote-dump-7.3.4-book4.txt` to healthy boots; the one anomaly on this boot was the `11:11:16` WCD9380 parity error + `6ad0000.soundwire` bus clash leaving `sdw:2:0:0217:010d:00:4` in `Alert`.
- `vote-dump-7.3.4-book4.txt` also showed `clk8` / `gcc_ufs_phy_*` enable counts leaked to `834`. Cherry-picked upstream `f07317a8d57f` ("scsi: ufs: ufs-qcom: Enable only lane clocks in lane clock APIs") onto `book4/7.3` (`30a5e3ba3b90`), followed by three `soundwire-qcom` fixes (`3db44c681d91`): take controller IRQ trigger from DT (`omacom/omarchy-pkgs` `2290`), quiesce IRQs + balance `pm_runtime`/hclk in `qcom_swrm_remove()` (combining `2292` with `disable_irq()` before `sdw_bus_master_delete()`), and extend v3.1.0 runtime-resume soft-reset/re-enumeration (`2438`) to `v2.0.0+` controllers to avoid clock-stop bus clashes.
- Fixed `cp -a --no-preserve=ownership` in `packages/linux-book4/PKGBUILD` `_package_headers()`, bumped to `7.3.4-5`, and built `linux-book4` + `linux-book4-headers` locally (ready to install with `bash tools/kernel/install-book4-kernel.sh book4` and reboot). Also refreshed `docs/upstream-drafts/2026-11-soundwire-clash.txt` (unsent, owner review).

**27 November 2026: `linux-omarchy` `7.3.6-6` EL1 test run (`arewearmyet#10`) — charging works, both speakers work, `s2idle` loses UFS on resume.**
Ran `linux-omarchy` `7.3.6-6-omarchy` + `linux-omarchy-dtbs` `7.3-74` on the NP940XMA at EL1 (stock DTB, `qcom_tsens` in initramfs, `qcom_aoss.prevent_aoss_sleep=1` verified `Y`, `usbcore.autosuspend=-1`, no `earlycon=efifb keep_bootcon`; report `~/boot-report-7.3.6-6-omarchy-20261127-1005.txt`). Results:
- **Boot:** clean, both ADSP/CDSP running, zero `qcom_tsens` or `dpu_encoder` errors.
- **Awake charging:** works (`samsung-emuec 2-0033` PD `20000 mV 3250 mA (PDO 5)`; battery `88%` → `94%` in 10 min, `2816` → `3008 mAh`, `16.564 V` → `17.156 V`, ~19.4 W net in CV taper). The earlier `~0.27 A` / `4 W` reading on `7.3-78` (and `0` / `306 mA` today) is stale sysfs cache because `linux-omarchy`'s `samsung-galaxybook-ec` lacks `refresh-battery-on-read` (`drivers/anatase/patches-galaxybook-ec/0001`).
- **Speakers:** both left and right speakers work (quieter at PA Volume `17` with tweeters intentionally omitted, explaining the two `UNATTACHED` `00:1` SoundWire devices).
- **Sleep (`s2idle`, unplugged on battery):** screen woke cleanly (no `dpu_encoder_frame_done_timeout` freeze), **but the UFS root disk was lost on resume** (nothing logged to disk after `PM: suspend entry (s2idle)`), requiring a reboot — matches the `docs/power.md` `state_synced` / UFS QMP PHY (`1d80000.phy`) resume failure. Also logged `ufshcd_set_timestamp_attr: failed to set timestamp -22` (`Query RSP: fd`) every ~3–10 s while awake.
- Posted update to `birkskyum/arewearmyet#10` (`https://github.com/birkskyum/arewearmyet/issues/10#issuecomment-7214575393`); temporary draft removed. Also prepped `omarchy-kernel-test.sh` (defaults `OMARCHY_TEST_TSENS=1` and adds Omarchy 4.6 Book4 Edge 14 cmdline params) and `omarchy-kernel-report.sh` (logs `power_supply` voltage/current and `emuec`/`galaxybook`/SoundWire/`dpu_encoder` kernel lines).

**26 November 2026, 17:17: first `book4-update` → `omarchy-update` run, reboot OK; Agents widget Antigravity quota fix.**
The first run through `omarchy-update` upgraded `hyprland` 0.57.2, `hyprgraphics`
0.7.0 and Qt 6.12.1 (Omarchy's `quickshell` hook warns it was built against
6.12.0; the shell runs fine). `90-book4-verify.sh` passed, the reboot came up
clean (EL2, both DSPs attached, all six SoundWire devices attached, no failed
units, kernel no longer tainted by `v4l2loopback`). `mirrorlist.pacnew` removed.
Private, outside the repo: `~/.config/omarchy/plugins/nicola.agents/bin/omarchy-agent-usage-agy`
(see its `LOCAL-FIX.md`) shows the real Gemini quota from
`v1internal:retrieveUserQuota`; Omarchy's stock collector reads only
`retrieveUserQuotaSummary`, which currently returns just the Claude/GPT group,
and showed that unused group as the main Session/Weekly bars (always 0 %).

**26 November 2026, 16:55: safe `omarchy-update` integration and post-update verification hook.**
Added `userspace/update/book4-post-update-check`, installed by
`install/arch/update.sh` as Omarchy's post-update hook
`~/.config/omarchy/hooks/post-update.d/90-book4-verify.sh` so every
`omarchy-update` (whether run from the Omarchy menu or `book4-update`) verifies
core Book4 packages, `libfprint-sdcp`, `linux-modules-cleanup.service` masked,
`book4-el2 status`, `/boot/limine.conf` + UKIs, `Hyprland --verify-config`, and
`.pacnew` files. Updated `userspace/update/book4-update` to prune cache, take
the `arch-45-pre-update-*` btrfs snapshot, unblock `extra/hyprland` when
`[omarchy]` shadows a newer `extra` build needed for `hyprgraphics`, and
delegate to `OMARCHY_UPDATE_UNATTENDED=0 omarchy-update -y` (`--direct` keeps
the raw `pacman -Syu` fallback). Also verified that renaming the two LAN
repeaters stopped the mDNS storm (`~180 pkts/s` -> `0.0/s`, `avahi-daemon`
wakeups `~178/s` -> `0/s`).

**26 November 2026, 16:25: awake-drain & performance fixes (`powerprofiles`, `book4-gpu-busy`, `book4-live-log`, UFW logging, LAN mDNS storm found).**
Investigated awake battery drain and CPU performance:
- **CPU `2.515 GHz` cap on AC:** `omarchy-power-profiles-daemon 0.30-3` caps
  `scmi` `scaling_max_freq` to 75 % (`2.515 GHz`) in `balanced`, 60 %
  (`2.19 GHz`, `boost=0`) in `power-saver`, and 100 % (`3.42 / 4.01 GHz`,
  `boost=1`) in `performance`. Omarchy defaults AC to `performance`, but a
  stale `~/.local/state/omarchy/powerprofiles/ac` file from 10 October (before
  Snapdragon PPD support existed) was forcing `balanced` on AC. Running
  `omarchy-powerprofiles-set ac performance` immediately restored full
  `3.42 / 4.01 GHz` clocks on AC while keeping `balanced` (`2.515 GHz`) on
  battery.
- **Root cause of `avahi-daemon` #3 CPU & high idle wakeups:** live mDNS
  capture found three LAN repeaters in an mDNS name-conflict storm over
  `_tr064._tcp.local`, flooding ~180 IPv4+IPv6 multicast packets/s continuously
  (~1.3 M wakeups in 2 h on `avahi-daemon`, plus waking `ath12k` and Chrome's
  mDNS sockets). Fix is on the repeaters themselves, not in Linux.
- **`book4-gpu-busy` (`userspace/desktop/book4-gpu-busy`):** skipped `/proc`
  scans and `fdinfo` polling when eDP DPMS is `Off`, filtered `/proc` by UID,
  deduplicated DRM FDs by `drm-client-id` (27 -> 11 FDs), raised `RESCAN`
  from 10 s to 30 s (rescanning early on stale FDs), and skipped rewriting
  `gpu_busy_percent` when unchanged.
- **`book4-live-log` (`userspace/crash-log/book4-live-log`) & UFW:** switched
  the background syncer from blind 2 s `sync` to 5 s `sync -d` only when file
  size grew; deleted the 1.0 GB stale live log from the earlier `adsprpcd`
  `ENOSPC` loop; set `ufw logging off` to stop LAN SSDP/IGMP/multicast
  `[UFW BLOCK]` kernel log spam (~376 lines/2 h) from triggering journal/btrfs
  flushes (all firewall rules unchanged). Rebuilt and installed `book4-edge`
  and synced `/var/lib/book4-repo`.

**26 November 2026, 16:08: live system cleanup (dead camera loopback, `linux-omarchy`, `libfprint-sdcp` OpenSSL 4 rebuild, repo sync, hygiene).**
Cleaned up the running Arch/Omarchy system after auditing it: removed the dead
out-of-tree `v4l2-relayd` / `v4l2loopback-dkms` / `v4l2loopback-utils` stack,
`/etc/modprobe.d/v4l2loopback-exclusive-caps.conf`, and
`/etc/systemd/system/book4-camera-loopback.service` (kernel will boot untainted
on the next reboot); removed the unused `linux-omarchy` `7.3-79` test kernel and
its unmarked `/etc/book4/limine-extra.conf` lines while keeping the
`ec-standby-test.sh` block intact; backed up unowned
`/usr/lib/systemd/system-sleep/fprintd-resume` to `~/backup/fprintd-resume.bak`
and removed it (superseded by `book4-resume-check`); rebuilt and installed
`book4-edge-el2 2026.11.19-6` (ESP updated cleanly via `95-book4-el2.hook`) and
`libfprint-sdcp 1.94.100.r547.g2d7c5277-1` (verified `libfprint-2.so.2` now
links `libcrypto.so.4`, OpenSSL 4); synced `/var/lib/book4-repo` so all 11
packages match the installed versions (`linux-book4 7.3.4-4`,
`linux-book4-headers 7.3.4-4`, `book4-edge r695.4d38d25-1`,
`book4-edge-boot r695.4d38d25-1`, `book4-edge-el2 2026.11.19-6`,
`book4-edge-firmware 2026.11.23-1`, `book4-sensors r695.4d38d25-1`,
`fastrpc r402.89508ea-1`, `libssc-book4 0.4.4-1`, `iio-sensor-proxy-book4 3.9-1`,
`libfprint-sdcp 1.94.100.r547.g2d7c5277-1`); merged all 3 `.pacnew` files,
removed leftover `/etc/modprobe.d/book4-emuec-debug.conf`,
`/etc/systemd/system/book4-modules-swap.service`, and
`/etc/systemd/system/book4-spk-test.service`, and removed all orphan Python
build dependencies. Still open on the live machine: `pacman -Syu` blocked by
`[omarchy]` shadowing `extra/hyprland` (`hyprgraphics 0.7.0-1` needs
`extra/hyprland 0.57.2-2` or `--ignore hyprgraphics`), plus awake-drain/perf
tuning (`omarchy-power-profiles-daemon` capping `balanced` at 2.515 GHz, UFW
multicast log spam + `book4-live-log` 2 s sync, and `avahi-daemon` CPU usage).

**26 November 2026, 15:35: active userspace/boot bug fixes and `hangover.sh` kept.**
Fixed daily userspace and boot script bugs (installed live 15:45: `book4-edge`,
`book4-edge-boot`, `book4-sensors` `r695.4d38d25-1`, `book4-edge-el2`
`2026.11.19`, bumped to `pkgrel=6` for future repo/CI upgrades;
`book4-autobrightness` and `book4-drain` restarted cleanly): `book4-sleep-log` (normalize spaces in `"Not charging"` so
`read -r` never shifts fields and drops CSV rows; skip awake-discharge adjustment
when charging; omit wattage for sleeps `< 60 s`; `--collect` on transient
timer), `book4-autobrightness` (guard `ClaimLight`/`SetBrightness`/sysfs calls
so a `GLib.Error` cannot wedge `self.timer` permanently; ignore initial cached
`0.0` lux placeholder; read eDP DPMS from sysfs instead of forking `hyprctl` at
1 Hz), `book4-drain` (skip short post-resume partial minutes; tag AC-transition
minutes as `Mixed`; use `voltage_min_design` for full Wh; guard `W == 0` and
empty sysfs reads; integer `cpu_mhz`/`gpu_pct`; LF endings), `book4-resume-check`
+ `iio-sensor-proxy-book4.conf` (shorten `ExecStartPre` to 15 tries well under
90 s timeout; runtime-mask `book4-sensors.service` in `/run` when stopping an
`ENOSPC` loop so `iio-sensor-proxy` cannot restart it; match USB `1c7a:05a1`;
wait for `fprintd` exit after `SIGKILL`; accurate notification titles;
`--collect`), `book4-boot` (prevent `pkgrel()` `pipefail` abort when
`DEFAULT_PKG` is absent; omit empty `rootflags=subvol=`; clean temp dir on
failure; verify `$STUB`; `grep -qxF`; single menu pass on multi-kernel
`hook-remove`), `startup-limine.nsh` (locate ESP via `book4-el2-arch` files
instead of requiring Arch GRUB; guard GRUB fallback with `if exist`),
`book4-el2` (verify `vfat` mount in `esp()`; compute delta/atomic-replace space
for in-place updates), `book4-el2-sleep` (match `X1E80100-GalaxyBook4Edge` in
`/proc/asound/cards`; tolerate restart after `dmesg` wrap; don't abort
`state_synced` loop on one error; `.ko*` glob in unit), `book4-update` (sort
snapshots by timestamp instead of name so `arch-45-pre-update-*` isn't pruned
before older `arch-pre-update-*`; distinguish `checkupdates` exit 2 vs error),
and `install/arch/omarchy-kernel-test.sh` (marker-delimited block in
`/etc/book4/limine-extra.conf` so it doesn't clobber `ec-standby-test.sh`;
remove any subset of installed test packages). Kept `install/arch/hangover.sh`
from `worktree-hangover` and removed the three leftover `.claude/worktrees/*`
worktrees and `worktree-*` branches.

**26 November 2026, 15:25: documentation refresh, provenance update and lint CI.**
Rewrote `README.md`, `docs/install.md`, `docs/updates.md` and the bottom
summary of `docs/STATE.md` to match the current Arch/Omarchy 4.5 + Limine/UKI
+ `linux-book4` 7.3.4 + signed `[book4]` setup (retiring Fedora/GRUB/7.2
contradictions across `ROADMAP.md`, `sensors.md`, `firmware.md`, `power.md`,
`camera.md`, `fedora-retired.md`, `plan-limine.md`, `plan-arch-boot.md` and
topic docs). Updated `CREDITS.md` (Rafael Meneses / `SB4-Edge-Linux`,
`sleep-backport` `0029–0045`, `UEFI-Shell`, `fastrpc`, `libssc`,
`iio-sensor-proxy`, `libfprint` MR !547, community contributors) and `LICENSE`.
Redacted home LAN IPs, personal email/usernames from `STATE.md` and handoff
docs per the privacy rule. Added `.claude/` to `.gitignore` and added
`.github/workflows/lint.yml` (`bash -n`, Python AST + `unittest`, `dtc`
overlay compile check, YAML check).

**26 November 2026, 15:15: packaging and fresh-install fixes.**
`packages/book4-edge`: added missing runtime `depends` (`swh-plugins`,
`pipewire-audio`, `bluez-utils`, `kmod`, `util-linux`, `python`) and `fprintd`
in `optdepends`, switched to `arch=(any)`, and packaged
`app-slice-oomd.conf`. `packages/book4-edge-boot`: added `python-pefile` to
`optdepends` and added `usr/share/book4/x1-el2-book4.dtso` and
`etc/mkinitcpio.conf.d/*` triggers to `91-book4-boot.hook`.
`packages/linux-book4`: added `git` to `makedepends`, fixed `_package_headers`
so required files fail loudly if missing and broken-symlink cleanup is not
cut short by `head -3`. `packages/libssc-book4`: added `gobject-introspection`
and `protobuf` to `makedepends` (eliminates CI-vs-local `.gir`/`.typelib`
drift), pinned patch sha256sum, made `prepare()` idempotent.
`packages/iio-sensor-proxy-book4`: pinned patch sha512sum, made `prepare()`
idempotent. `packages/book4-sensors`: dropped "(experimental)" and added a
`post_install` hint for `book4-autobrightness`. Moved `libfprint-sdcp` from
`userspace/fingerprint/arch/PKGBUILD` into `packages/libfprint-sdcp/` and
added it to CI (`packages.yml`, `build-packages.sh`) and `book4-repo.sh`
(along with the four sensor packages). `install/arch/firmware-stage.sh`:
fixed `sudo sha256sum "$c"` redirection, `BOOK4_WIN_DEV`, trap ordering, and
added `BOOK4_FW_LOCAL` + `/usr/lib/firmware/$path` fallback so `gen70500_sqe.fw`
stages automatically on a fresh install and c5-00302 Wi-Fi files can be supplied
from a backup dir. `book4-edge-migrate.sh`: filtered `.sig` files. Updated
`docs/packages-online.md`.

**26 November 2026, 15:00: CI signing/publish hardening and backup script updated.**
`.github/scripts/build-packages.sh` now imports `BOOK4_SIGN_KEY` into a
root-only keyring and unsets it before any `makepkg` build runs as `builder`
(builds unsigned, checks `.BUILDINFO`/`.PKGINFO`, then signs packages and
runs `repo-add` as root; `builder` only owns `packages/`). `.github/workflows/packages.yml`
only skips `gh release download` when the `repo` release has 0 assets (no
`|| true`, so a transient download error cannot wipe existing packages on a
partial build), disables globbing for `$PKGS`, and uploads `*.pkg.tar.*`
before `book4.{db,files}*`. `tools/backup/linux-backup.sh` updated for the
post-23-Nov layout: detects the running btrfs subvolume (`arch-45`, failing
if missing instead of silently skipping deleted `root`/`home`/`arch`), backs
up Limine's `/boot` (`sda7` `BOOK4ESP`) and fallback GRUB `/boot` (`sda4`),
archives all Linux/EL2 directories plus `firmware/` from `sda1`, and saves
`efibootmgr -v`. Not yet run live on an external drive or CI workflow.

**26 November 2026, 13:00: resume health check and drain logger installed**
(book4-edge r685.8ed440e). `book4-resume-check` (system-sleep hook; runs
15 s after every resume, also after a failed suspend, through a transient
timer): fingerprint reader (1c7a) missing -> rebind a200000.usb; fprintd
log since the resume shows an assertion / "already claimed" / claim
failure (or the reader was rebound) -> kill and restart fprintd;
adsprpcd >= 20 retries since the resume -> stop book4-sensors (a restart
does not help; reboot restores it). One line per resume in
`journalctl -t book4-resume-check`, a notification only when it repaired
something. Dry runs on today's journal: flags the 12:48 fprintd wedge and
the overnight adsprpcd loop, "ok" on a clean window. Not yet seen live.
`book4-drain` (user service book4-drain, enabled): one CSV row a minute in
~/.local/state/book4-drain/drain-YYYY-MM.csv (avg/min/max W from the EC's
current x voltage sampled every 5 s, capacity, brightness, kbd backlight,
eDP DPMS, CPU % of one core, mean CPU MHz, GPU % from book4-gpu-busy,
Wi-Fi, top 3 processes by name); `book4-drain report [DAYS]` (battery
only: by screen brightness band, by CPU use, top CPU users in core-hours),
`book4-drain now` (10 s sample). First look, 12:57: 8.0 W at brightness
38 %, CPU 47 % of one core, mean 975 MHz, GPU 10 %.
First live resume check (13:02:11, lid 13:00:53-13:01:48): "ok". That
resume took 2.4 s (resume devices): the USB-C port with the hub and USB stick
(a600000.usb, QMP combo PHY fd5000) failed to resume (`phy initialization
timed-out`, `dwc3_qcom_pm_resume returns -110`, clk WARNING
`gcc_usb3_prim_phy_pipe_clk already disabled` in qmp_combo_usb_power_on);
the stick (USB 2) re-enumerated and works. Owner saw the touchpad pointer
frozen for a moment after opening; no i2c-hid or input error in the log.
book4-drain r687: a minute that spans a suspend is dropped (wall clock vs
monotonic gap > 5 s).
13:13: no sound: SoundWire clash at 13:02:21 after that resume, all four
WSA amps UNATTACHED, playback fails -61. Amp rebind impossible (wsa883x
has no bind/unbind), see TODO.md "SoundWire clash". Controller rebind
(6ab0000, 6b10000) tried at the owner's request: removed the sound card,
re-probe failed (IRQ type mismatch); reboot needed.
Upstream bug report drafts (not sent; owner reviews, checklist at the end
of each): docs/upstream-drafts/2026-11-soundwire-clash.txt (clash, wsa883x
not rebindable, qcom_swrm_remove IRQ race and re-probe IRQ type mismatch)
and docs/upstream-drafts/2026-11-usb-resume.txt (xHCI death on usb_2, QMP
combo PHY init timeout with the pipe-clock unwind warnings). Both need a
retest on an untainted kernel first.

**26 November 2026, 12:48: fingerprint unavailable on the lock screen after
a resume** (reader present on the bus). The fprintd-resume hook
(`/usr/lib/systemd/system-sleep/fprintd-resume`, unowned, restarts fprintd
after every resume) restarted it at 12:47:59; the lock screen's PAM claimed
at 12:48:01.25 while the reader was being reset (`usb 1-1: reset` 12:48:00.1
and 12:48:01.4); at 12:48:01.5 `fpi_sdcp_device_connect_complete: assertion
'priv->host_private_key' failed` (libfprint-sdcp, MR !547), the claim
hung (lock: `fingerprint-reach-timeout`) and later claims got `Device was
already claimed`. First such assertion in the last four boots (the 12:29
resume unlocked by finger). `systemctl restart fprintd` (12:5x) cleared it;
the old one only died on the stop timeout. Suspect: the restart racing the
lock screen's immediate claim and the reader's reset after resume.

**26 November 2026, 12:30: after a reboot (12:23) sleep works again.**
Lid closed 12:25:20-12:29:34 on battery: one suspend (no retries), 253 s,
cxsd 249 s (98.5 %), ddr 99.6 %, 7 CX entries; resume devices 1.3 s; the
fingerprint reader (usb 1-1) survived, ADSP and CDSP attached, no
adsprpcd loop. Charge unchanged over 4 min (EC step), so no wattage. Still
`qcom-pcie 1c08000.pcie: Timeout waiting for L2 entry` (Wi-Fi) on resume,
harmless here, also present before the xhci death. Wi-Fi back 15.0 s after
wake (12:29:35 -> CONNECTED_GLOBAL 12:29:50): ath12k reloads its firmware
on resume and the driver hints regdomain US; 5.6 s later IT (from the AP);
NM auto-activates only at +12.2 s (first scan with the new channel list,
6 GHz enabled); auth+assoc 0.27 s, DHCP 2.2 s. Same on earlier real
resumes: 12.7-14.9 s (23-25 Nov). This time it joined 2.4 GHz (ch 5,
...a7) instead of the 5 GHz BSSID (...a8) used before.
Tried 12:37 and reverted (both removed): (1) `cfg80211
ieee80211_regdom=IT` took (global IT) but the ath12k phy is
`self-managed`, so it ignores it and still starts on its own hint US after
each firmware load (boot: US, IT 5.5 s later, as before); (2) a cloned NM
profile with `band a` and priority 10 never connected: wpa_supplicant
scanned 18 s and NM failed it with `ssid-not-found`, although the three
APs' 5 GHz BSSIDs (ch 36) are visible and the original profile has joined
...a8 on 5 GHz before. The 2.4/5 GHz choice stays with wpa_supplicant.

**26 November 2026: awake drain measured; sleep broken this boot (xhci).**
UPower charge history, 19-26 Nov, awake on battery only (gaps > 15 min
dropped): 27.5 h, 395 % of 49.7 Wh, **7.1 W average** (segments 5.5-11 W,
most 6.5-8 W) = ~7 h from full; at the moment 6-9 W at brightness 640/2047,
balanced. Windows-class light use on this SoC is ~4-5 W, so the awake
budget, not s2idle, is where the hours are. Found while looking: since the
22:27 boot of 25 Nov every suspend fails (2991 attempts, ~every 30 s with
the lid closed, overnight and 09:19-11:57): `dwc3-qcom a800000.usb: port-1
HS-PHY not in L2`, then `xhci-hcd.1.auto ... platform_pm_suspend returns
-22`. Lid closed in that loop drained 3.2 W (vs ~0.7 W real sleep). The same
message appeared 8 times on boot -5 without blocking every sleep.
Cause narrowed: on internal bus 1 (xhci-hcd.1, the EGIS ETU905A80-E fingerprint
reader, 1c7a:05a1) the reader normally drops and re-enumerates on every
resume (24 and 25 Nov: `USB disconnect` then `new high-speed USB device`
in the same second). At 22:28:38 (first resume, 25 s after boot, charger
plugged in during it) it dropped and never came back; every suspend since
fails on that controller. Kernel log of that resume: `xhci-hcd.1.auto:
Abort failed to stop command ring: -110`, `xHCI host controller not
responding, assume dead`, `HC died`, resume took 15.75 s (suspend_test
WARNING). The same resume had `qcom-pcie 1c08000.pcie: Timeout waiting for
L2 entry` (Wi-Fi). Not the SDDM greeter (its PAM has no fprintd;
fprintd was not running). Recovery, verified 12:13 26 Nov: rebind the controller,
`echo a200000.usb > /sys/bus/platform/drivers/dwc3-qcom/unbind; sleep 1;
echo a200000.usb > /sys/bus/platform/drivers/dwc3-qcom/bind` (root); the
reader re-enumerates within 1 s.
book4-ec-standby hook inert (daily DTB). Also `adsprpcd sensorspd adsp`
restarts every 100 ms (`remote_init ... No space left on device`, ~10
log lines/s, 15 min CPU in 13.5 h). Cause: a side effect of the suspend
storm, not of the sensor setup: at 23:00:40, in one of the failed suspends
(user space frozen mid-call), the DSP call returned 0x8000042f, the
listener thread exited, and adsprpcd's in-process restart (every 100 ms)
cannot reattach (ENOSPC). The daily kernel's fastrpc.c returns -ENOSPC
only at probe ("too many sessions"), so at runtime it is most likely the
ADSP's own answer passed through: its sensorspd is still running (the
sensor reads) and still bound to the dead session, so a new attach is
refused. Not seen on earlier boots. The sensor keeps working
(monitor-sensor 153 lux at 12:2x): the PD runs, only its file service is
gone, so a registry write would now fail (the firmware asserts if it
can't write, taking the ADSP and sound down). A service
restart (12:16) does NOT clear it: the new process loops the same way from
its first try, so the session is not freed by the process exit; only a
reboot. Also found: the CDSP crashed at 22:29:20 25 Nov
(`sleep_statsi.c:537`, as on 25 Nov 10:11), during the first failed
suspends, stays down at EL2 until reboot; lasting fix
to do: make adsprpcd exit after N failed restarts so systemd restarts it
cleanly.

**25 November 2026, 15:00: slow charging on 7.3 fixed (kernel built, not installed).**
Charging at 11 % was ~5 W (0.34 A at 14.9 V): the 65 W charger, plugged in
while awake (14:46), was left at `PD contract 5000 mV 3000 mA (PDO 1)`.
emuec had requested PDO 5 (RDO 0x53051545), the TX bit cleared, the active
RDO stayed PDO 1, and the 7.3 driver's duplicate check never sent the
request again (7.2 had `drivers/anatase/patches/0001`, the retry, which the
7.3 port does not carry). The 29 October input-limit fix itself is in 7.3
as antheas' version (0x90/0x91 from the AC supply's external_power_changed,
silent on success), so the old patches-galaxybook-ec/0002 and patches/0005
are not needed there. Fix: book4/7.3 fabd94f46778 "samsung-emuec: repeat a
PD request the source did not take" (resend 1 s apart, up to 5 times,
logged as `PD request … not taken … retry N`). Tested by loading the
module by hand (14:52): 20 V / 3.25 A within 1 s, battery 1.48 A at 15.2 V
(~22 W); the retry itself was not needed on that reprobe, so it is still to
be seen on a real hot plug. linux-book4 7.3.4-4 built locally
(PKGBUILD `_commit` bumped); install with
`bash tools/kernel/install-book4-kernel.sh book4` (book4-boot's hook refreshes Limine), then reboot.

**25 November 2026: EC standby test prepared (for tonight, not run).**
`tools/power/ec-standby-test.sh` (run as the owner: `setup`, `status`,
`undo`) gives the EC the Modern Standby inputs Windows' firmware gives it,
together: GPIO 44 MODS low + GPIO 49 HPDC high while asleep (hook
`book4-ec-standby`, values held by a daemonized gpioset through the sleep).
Test UKI `/boot/EFI/Linux/book4-ecstandby-el2.efi` = the daily EL2 UKI with
GPIO 44 freed (`<35 1>, <45 3>`), Limine entry "EC standby test, MODS +
HPDC" through limine-extra.conf (daily stays default); the hook is inert on
the daily DTB. Sleeps are logged `[el2-mods+hpdc]` (book4-sleep-log now also
tags on /run/book4-ec-standby; setup installs the repo copy). LDOS is
already 0 here. **RESP dropped:** EC2.sys's MCU1 handler only logs and
stores it (0x140001f60, ctx+476, read nowhere; fedora-archive/home/book4-ec/
EC2.ann:949), so it never reaches the EC. Baseline 0.70 W (el2-sleep).

**25 November 2026: s2idle rails vs the Slim 5x (read-only check, nothing changed).**
Slim 5x (jglathe/linux_ms_dev_kit PR #109) went 1.2 -> 0.244 W at EL2 mostly by
dropping `regulator-always-on` from VREG_EDP_3P3 (~0.9 W). We already did the
same on 19 Oct (linux-book4 ec97fe5588ac, OCTA_VDD -> DISPLAY_VDD -> EDP_3P3
chain; live DT confirms no always-on), so our ~0.7 W is after that fix.
Always-on rails here vs Slim 5x: same MISC_3P3 (touchscreen), vph_pwr,
l12b, l15b; extra here: VREG_WCN_3P3 (Slim 5x lets pwrseq switch it; Wi-Fi
stays powered in s2idle anyway) and l7b_2p8 + l10b_1p8 in HPM, the ov02c10
camera's avdd/dvdd/dovdd (upstream DT, be19068f31ec; few mW at most). Slim 5x
has a switchable VREG_NVME_3P3 (GPIO 18); we have no NVMe rail in the DT.
No big Linux-visible always-on rail left: the remaining excess is likely
EC-controlled or a device in a higher state (NVMe, WCN, USB-C retimers).

**25 November 2026, 11:00: "dirty" speaker sound fixed (PipeWire resyncs).**
The speaker PCM followed the mic, which the echo canceller (book4-mic-ns.conf,
16 Nov) joins to every playback, at quantum 256 (480 rounded down to a power
of two); the DSP moves the speaker in fixed 480-frame periods, so its fill
swung ~±485 and PipeWire logged `follower ... resync` every ~2 s with hundreds
suppressed (199 lines in 22 min this boot). Fix: `book4-clock.conf` (min
quantum 480, no power-of-two rounding) and `api.alsa.htimestamp = true` on the
Speaker sink (book4-speakers-wireplumber.conf): 0 resyncs in 6 min, mic filter
clean. Dead ends: the speaker as driver (priority.driver 2000) stalls, hw_ptr
stays 0; period-size 240 is refused (stays 480); quantum 960 broke the echo
canceller. Also: **rtkit was not installed**, PipeWire ran without realtime
(threads SCHED_OTHER); installed, now RR 20, and book4-edge depends on it.
Check: `journalctl --user -u pipewire | grep -c resync`.

**25 November 2026, 10:20: automatic brightness on.** New user service
`book4-autobrightness` in book4-sensors r666.9411678 (userspace/sensors;
docs/sensors.md, "Automatic brightness"): claims the light sensor on
iio-sensor-proxy, log curve lux->percent (0:5, 10:20, 100:38, 1000:70,
10000:100), smoothing 0.3/sample, 3 % dead zone, 1 % steps every 40 ms via
logind SetBrightness; a brightness set by hand becomes a saved offset
(~/.local/state/book4-autobrightness/offset, now -2 %); skips while eDP DPMS
is off. Needs a 1 s backlight check, since iio-sensor-proxy only signals
changed values (first try missed manual changes). Tested: manual 60 %/40 %
learned as +18/-2 %, ramp 40->63->41 % in under a second each. Enabled for
the user (`systemctl --user enable --now book4-autobrightness`). Installing
r666 with only the real units running: no adsprpcd retry, ADSP and CDSP
attached.

**25 November 2026, 10:00: ambient light sensor works at EL1** (Limine
"Omarchy (7.3.4-book4) - EL1"). book4-sensors.service started by itself at
boot (udev rule); adsprpcd sensorspd read the registry and the 14"'s
`veml3328_0.json` from /vendor; only misses: `sns_tppe.so` and
`c:/Data/test/cam_registry_dump.txt` (both optional). ADSP stayed running.
`LIBSSC_LIGHT_DATA_TYPE=color ssccli --sensor light` (output only shows with a
tty or `-v`; piped it is buffered): ~91 lux every second, value[1] ~3955
(probably colour temperature, K). iio-sensor-proxy: HasAmbientLight true,
unit lux; `monitor-sensor --light` 91-93 lux (LightLevel reads 0 until a
client claims the sensor). Owner checked the response: 0 lux when covered, a
jump with a phone torch. **EL2 test (10:08, transient units, guard
bypassed): works** (ssccli ~106 lux, monitor-sensor 110-112 lux, ADSP attached,
four amps Attached, owner confirmed audio). Guard removed (book4-sensors
r663.3a83ca6). **But:** installing it reloaded udev and started the real units
while the test units still ran: the second adsprpcd sensorspd failed ~37 times
(listener register error, a session opened and closed each time) for 14 s;
the test units were stopped at 10:11:08 and at 10:11:09 the **CDSP** crashed
(`fatal error received: sleep_statsi.c:537`), the first CDSP crash in the
journal since 10 Nov; at EL2 it stays down until reboot. Sensor (115-120 lux),
ADSP and audio unaffected; bus-4 amps showed UNATTACHED while idle and
Attached during playback (idle state, not the stuck case). **Reboot at EL2 (10:14): clean.** The units
started at boot (udev rule), no listener retry loop, ADSP and CDSP attached
(no crash 48 s after the service started; the earlier one came after 15 s),
monitor-sensor 134-135 lux, four amps Attached. Guard removal kept: the light
sensor is on in daily use. The CDSP crash is put down to the two-daemon swap;
watch for a repeat. Next: auto-brightness. Was: the same at EL2 (the units are guarded off at EL2: a crashed ADSP stays down
there until reboot); then auto-brightness.

**25 November 2026: the tsens fix is ready to test on linux-omarchy 7.3-79.**
birkskyum (arewearmyet#10) confirmed the `qcom_tsens` crash; Christian
Schmidbauer's fix (lore 20261104145740.2623473-1-opensource@grische.xyz) is in
Omarchy's 7.3-79 on edge. Checked in the package: `init_common`,
`init_tsens_v{1,2}_no_rpm` and the v0_1/v1 `init_*` are in `.text` in
qcom_tsens.ko (they were in `.init.text` in 7.3-78). `omarchy-kernel-test.sh`
has a new switch `OMARCHY_TEST_TSENS=1` that keeps `qcom_tsens` in the
initramfs, as stock Omarchy has it, and checks that it is there. To run:
`OMARCHY_TEST_TSENS=1 OMARCHY_TEST_DEBUG=1 bash install/arch/omarchy-kernel-test.sh setup --yes`,
then the EL1 stock DTB entry. **Result (25 Nov): it boots.** EL1 stock-DTB
entry with earlycon: qcom_tsens.ko.zst in the initramfs, all four controllers
(c271000-c274000) bound, every thermal zone reading 42-45 C, no oops, no
WARNING/BUG. DT compatible `qcom,x1e80100-tsens`, `qcom,tsens-v2`, so this
exercises patch 1 (`init_common`); patch 2's per-SoC callbacks are not used on
X1E. Christian's cover letter listed `CONFIG_QCOM_TSENS=m` on hardware as
untested. Side note: every `?`-marked module in Omarchy's Qualcomm list logs
"Failed to find module 'x?'" from systemd-modules-load in the initramfs
(mkinitcpio's systemd hook writes MODULES with the `?` into
/etc/modules-load.d/MODULES.conf); harmless, udev loads them by modalias.
**Sent 25 Nov:** Tested-by as a reply to the cover letter (git send-email;
mail file `.git/upstream-mail/tsens-tested-by.eml`, not committed) and the
result on #10 (issuecomment-7157487373). `git send-email` is configured in
`~/.gitconfig` (`perl-authen-sasl` + `perl-io-socket-ssl`). On lore in the
thread (5 messages), under the cover letter, at 08:46 UTC. Next: wait for
Christian/Daniel; a v2 would need the Tested-by carried or re-given.

**24 November 2026, afternoon: no sound, recovered without a reboot.** The
SoundWire clash at playback (TODO.md, "SoundWire clash at the first playback")
came back on the 23 Nov Limine boot after ~23 h: clashes 15:38-16:14, PipeWire
links failed, the YouTube Music player stayed paused. Unlike 23 Nov, all four
WSA amps returned to `Attached` on their own; unpausing played. Not fixed;
check `cat /sys/bus/soundwire/devices/sdw:[14]*/status` first next time
(`Alert` = the stuck case, reboot).

**24 November 2026**: controlling the Mac mini from here: the Mac's own Screen
Sharing (VNC on 5900; Apple login type 30) with `remmina` + `libvncserver`
installed here. Profiles in `~/.local/share/remmina/` (LAN and Tailscale,
private); launcher entry `~/.local/share/applications/macmini-remote.desktop`
("Mac mini"). Remmina prefs: toolbar and single-tab strip hidden. Host key is
Right Ctrl (alone: keyboard grab so Super reaches the Mac as Cmd; +F fullscreen;
+T toolbar). Gliff (Omarchy's remote desktop, installed) is Hyprland-to-Hyprland
only. If VNC is too choppy: Sunshine on the Mac + the moonlight-qt already here.

**17 November 2026**: printing set up: HP ENVY Photo 6200 on the LAN as
driverless IPP Everywhere queue `HP_ENVY_6200` (`lpadmin -m everywhere`, dnssd
URI, A4, not shared), system default. Needs only cups + avahi + nss-mdns, all
already installed; no HP driver.
Scanning: `sane sane-airscan simple-scan` installed (eSCL over the network);
`escl` and `v4l` commented out in `/etc/sane.d/dll.conf` (duplicate entry; v4l
probed the camera and printed junk). If a job sits at "printing", check the
printer panel: it holds jobs until a low-ink alert is acknowledged
(`/DevMgmt/ProductStatusDyn.xml`).
Scan to PDF: `~/.local/bin/scan [name] [dpi] [color|gray]` (private, A4 area,
300 dpi default, to ~/Documents/Scans); Document Scanner set to text mode,
300 dpi, PDF, same folder, HP preselected (gsettings org.gnome.SimpleScan).

**18 November 2026, later: videos would not open (mpv, no window).** Omarchy
4.5's migration ran `omarchy-install-video-decode` (11:17), which put
`hwdec=auto-safe,v4l2m2m-copy` in `~/.config/mpv/mpv.conf`. On el2-73 the
Iris decoder then faults on the first stream (SMMU SID 0x1940 at iova 0,
`qcom-iris: system error 0x5000003`, vb2_start_streaming WARN); mpv creates
its window but never presents a frame and ignores SIGTERM, so nothing shows.
First fault 12:39 (a 2832x1700 screen recording); after it Iris fails at every
size, 1080p included, until reboot. mpv.conf now has plain `hwdec=auto-safe`
(the Omarchy script keeps a global hwdec the user set); software decode plays
fine. Still to find: whether Iris fails from a fresh boot or only after the
first fault (`tools/video/iris-test.sh` after a reboot, then a 2832x1700 file).

**Updated 23 November 2026**: **Online [book4] gets the four new public packages** (fastrpc, libssc-book4, iio-sensor-proxy-book4, book4-sensors; build-packages.sh allowlist, book4-sensors built with -d since book4-edge-firmware is never online); run 45211790953 succeeded, online db now 9 packages. Then rebuilt online (run 45212506973): book4-edge-boot r653 (with the Limine side), book4-edge-el2 2026.11.19-5. **Private [book4-private] on the Unraid share** (`install/arch/book4-private.sh publish|list|install`, /mnt/storage/BACKUPS/book4-private): book4-edge-firmware 2026.11.23-1 stored; not in pacman.conf (unreachable away from home would break -Syu). **Ambient light sensor, step 1 (packages built, in local [book4], not installed):** `packages/fastrpc` (quic/fastrpc 89508ea, Rafael's pin; adsprpcd/cdsprpcd and libs only, no udev rules or units, so nothing auto-starts cdsprpcd), `packages/libssc-book4` (Arch's libssc 0.4.4 + Rafael's LIBSSC_LIGHT_DATA_TYPE patch: the VEML3328 is published as data type "color", stock libssc looks for "ambient_light"; replaces libssc), `packages/iio-sensor-proxy-book4` (3.9, -Dssc-support=enabled, + Rafael's client_vanished fix; replaces iio-sensor-proxy). Arch extra already has libssc 0.4.4 and iio-sensor-proxy 3.9 with SSC. Patches from github.com/rafaelmnz/SB4-Edge-Linux (GPL-2.0). **Step 2 (23 Nov):** the 14"'s files found in Windows: config in DriverStore `qcsensorsconfigcrd8380.inf_arm64_*` (37 JSON incl. `8380_ss_nx14_veml3328_0.json`, json.lst, sns_reg_config, 6 socinfo files: soc_id 555, CRD, rev 3.1; config mtime 1719257058), generated registry in `System32/drivers/DriverData/Qualcomm/fastRPC/persist/sensors/registry` (111 files + sns_reg_version); 157 checksum lines added to book4-edge-firmware (2026.11.23, new `driverdata:` source in firmware-stage.sh), files stay local, installed to /usr/share/book4/sensors. New package `book4-sensors` (userspace/sensors: setup script after Rafael's, adsprpcd sensorspd service, /vendor tmpfiles link, udev rule, iio-sensor-proxy drop-in with LIBSSC_LIGHT_DATA_TYPE=color); nothing enabled, service and rule inert at EL2 (/dev/kvm). Installed 16:54 at EL2: iio-sensor-proxy still started (upstream's 80-iio-sensor-proxy.rules tags fastrpc-adsp* as ssc-light ssc-compass), ran its ssccli wait, stopped by hand; ADSP stayed attached, no crash. Guard moved into the iio-sensor-proxy drop-in (ConditionPathExists=!/dev/kvm). Verified after the update (16:56: proxy skipped at EL2). **Next (postponed by the owner):** the first sensor test on Limine's EL1 entry: `systemctl start book4-sensors`, watch the ADSP, `ssccli --sensor light`, then iio-sensor-proxy / `monitor-sensor --light` (docs/sensors.md, Testing). docs/sensors.md. Was: next the 14"'s sensor registry from the Windows driver files (Rafael's are for the 16": 8380_ss_nx16_veml3328_0.json), then the setup service (/vendor/etc/sensors/sns_reg_config, writable registry seeded from Windows), adsprpcd sensorspd adsp, udev rule for iio-sensor-proxy, at EL1 first. **7.3 at EL1 works (16:16, Limine entry "Omarchy (7.3.4-book4) - EL1", linux protocol with kernel, initramfs and EL1 DTB as separate files, so that entry type is proven too):** all CPUs at EL1, ADSP/CDSP running (kernel-started), all four WSA amps attached, Speakers sink, GPU firmware loaded, charging 2.96 A, book4-el2-sleep skipped by its condition, no failed units, only the usual APM timeout and MultiMedia5 messages (report ~/boot-report-7.3.4-book4-20261123-1617.txt). 2-min s2idle nap at EL1 (16:18, charger in): resumed fine, but cxsd/ddr residency 0 (book4-sleep.csv tag el1): no collapse, as expected at EL1 without `deep` + cntv_arm (the 13 Nov EL1 collapse used both). **Wi-Fi dropped twice after it: my fault, not the kernel:** `tools/omarchy-kernel-report.sh` called `iwctl`, which D-Bus-activated the disabled iwd next to NetworkManager; iwd segfaulted on resume (16:21:24) and on exit deauthenticated wlan0, and `systemctl stop iwd` deauthenticated it once more. iwctl removed from the script, iwd stopped, NetworkManager reconnected. iwd then masked and removed by the owner (stock Omarchy 4.5 also uses NetworkManager and disables iwd). **Omarchy-kernel test for birkskyum (arewearmyet#10) prepared:** `install/arch/omarchy-kernel-test.sh` (edge linux-omarchy 7.3-77 + dtbs 7.3-61 + systemd-stub-omarchy via pacman -U; two UKIs from Omarchy's own 14" DTB, EL2 with our overlay and EL1 stock; Limine entries through the new `/etc/book4/limine-extra.conf`, which book4-boot r612 appends to limine.conf; `remove` undoes it). `hw-test` is birkskyum's tool, installed with `omarchy-mise-install github:birkskyum/arewearmyet hw-test`; it shows its report and asks before sending (results, model, BIOS, hardware IDs, kernel and package versions, names of non-Omarchy kernel options and modules), `--no-send` sends nothing. **Set up 23 November ~12:40:** linux-omarchy 7.3-77 (7.3.0-77-omarchy), dtbs 7.3-61, systemd-stub-omarchy installed; mkinitcpio preset built /boot/initramfs-linux-omarchy.img; UKIs omarchy-kernel-test-el{2,1}.efi; limine.conf 7 entries (the two test entries before Arch GRUB); /boot 630 MB of 1.5 GB. DKMS v4l2loopback not built for it (no linux-omarchy-headers; only the parked camera relay uses it). **First boot (EL2 test entry, ~12:42) hung early:** the top of the screen filled with garbage (the firmware framebuffer overwritten), nothing reached the journal (no boot with 7.3.0-77-omarchy in `journalctl --list-boots`), so it stopped before root was mounted. Verbose variants of both test entries added to the script (earlycon keep_bootcon ignore_loglevel through Limine's cmdline). **Readable after the resolution fix; both EL2 and EL1 test boots stop in the initramfs:** `Timed out waiting for device /dev/disk/by-uuid/4d74e1d5…`, emergency mode, no keyboard. Cause: linux-omarchy builds pinctrl-x1e80100 and qnoc-x1e80100 (UFS suppliers) and i2c-qcom-geni as modules; our mkinitcpio config only names the three UFS modules (enough for linux-book4, where those are built in). Stock Omarchy adds them in /etc/mkinitcpio.conf.d/qualcomm-platform.conf (install/hardware/qualcomm/initramfs.sh), never written here. omarchy-kernel-test.sh now gives linux-omarchy its own /etc/book4/mkinitcpio-omarchy.conf (ours + that list) through its preset; linux-book4's initramfs unchanged. **Next EL1 try (13:15) stopped at 0.716 s** on screen (after gpio-keys), no journal: the only change was the platform modules in the initramfs; stock Omarchy boots Snapdragon with `clk_ignore_unused pd_ignore_unused` (+ `iommu.passthrough=0`), ours not, so the EL1 stock UKI now takes Omarchy's kernel-params.sh parameters on top of ours. **With those parameters it still stopped at ~0.76 s** (screen; the console lags the kernel, so the real stop point is unknown; no journal). The nightly ISO (17 Nov) booted Omarchy's kernel with no UEFI Shell/qebspil/slbounce in front and an older kernel without our EC/USB-C drivers and 14" DT nodes. Isolating test: firmware entry Boot0005 "Omarchy kernel test (EL1, direct)" = the EL1 UKI on sda7 started by the firmware itself (no Shell, no EL2 chain, no Limine), not in BootOrder, BootNext set once. **Direct boot (Boot0005, 13:3x) crashed too:** `[0.964339] Unable to handle kernel paging request at virtual address ffffcac4dd807150`, ESR 0x86000007 (IABT, current EL, level-3 translation fault), right after `amba 1004f000.tmc: Adding to iommu group 13`; screen froze before the call trace, no journal. So not our EL2 chain. Reserved-memory of Omarchy's 14" DTB identical to ours (38 regions). Reported to birkskyum: arewearmyet#10 issuecomment-7101574455 (23 November). **Lead found afterwards:** the nightly ISO (7.3.0-66, booted) had `initramfs_async=0` on its command line, and every stock install has it (omarchy-settings' /etc/limine-entry-tool.d/omarchy-defaults.conf, NoExtract here; Omarchy: since 7.1 the async initramfs unpack races early boot). In the ISO log qcom_scm/qseecom/efivars/arm-smmu probe after `Run /init`; in the crashing boots they ran at 0.85-0.96 s during the background unpack, and the crash came only once our initramfs grew (the ISO's was 156 MB, unpacked synchronously). Test entries now carry `initramfs_async=0 systemd.tty.term.console=dumb`. **Still crashed with them (7.3-78, which the rerun had fetched):** now inside the initramfs while udev loaded modules, at 1.13 s, `Unable to handle kernel execute from non-executable memory at ffffc4bf1c2c5150` (ESR 0x8600000f), again right after the apps SMMU (15000000) assigned its groups; both faulting addresses end in 0x150 at the same page offset (KASLR aside), so a fixed target. Ruled out: async unpack, our EL2 chain, reserved-memory, the Samsung EC modules (not in the initramfs). linux-omarchy 66->78: RPi4 and hibernation config (#2681, #3179; birkskyum's other X1E boot them), our #2968 (EC/USB-C drivers, 14" DT). DTB diff Omarchy 7.3-61 vs ours: Omarchy enables i2c3 and i2c7 with two parade,ps8830 retimers (ours: neither), ours enables spss_glink. Next: Omarchy's kernel with our DTB (`OMARCHY_TEST_DTB=ours`). **Our DTB crashed too (14:28):** same oops (`…04150`, page offset 0x150 again), so not the DTB alone; that boot also printed `scmi_module: Loaded SCMI Vendor Protocol 0x80` just before (our DTB has protocol@80, Omarchy's 7.3-61 has none, and it crashed as well, so not that). The ISO's own 14" DTB (from the .dtbauto of omarchy-live.efi) vs both crashing ones: both enable usb_2 (a200000.usb, + usb_2_hsphy), camss, cci0, i2c9, i2c15 (EC, s2mm006, ov02c10, gpio-leds); the ISO enables usb_mp instead. a200000.usb never appears in the ISO boot log, and dwc3-qcom/phy-snps-eusb2 are in the initramfs, so it probes at the crash point. Next: our DTB minus usb_2 (`OMARCHY_TEST_DISABLE`). **Without usb_2 it still crashed (…43b150)**, again right after the last SMMU group assignment (the second TMC), so not a client device; the target is a fixed object at page offset 0x150 (a function pointer into data). Next: the call trace, with `earlycon=efifb keep_bootcon` (OMARCHY_TEST_DEBUG=1) so the oops prints whole. **ROOT CAUSE (14:5x, full trace via earlycon=efifb):** `pc : 0xffffc2f2779b4150`, `lr : tsens_probe+0x170/0x670 [qcom_tsens]`, `Workqueue: events_unbound deferred_probe_work_func`. tsens_probe+0x16c is `blr` to `priv->ops->init`; for ops_generic_v2 that is `init_common()`, declared `int __init` (drivers/thermal/qcom/tsens.c:932; also init_tsens_v2_no_rpm, init_tsens_v1_no_rpm and the v0_1/v1 init_* are __init), so it lives in the module's .init.text (section 19 in both Omarchy's and our qcom_tsens.ko), freed after module load. Loaded from the initramfs (Omarchy's Qualcomm list has qcom_tsens) the probe is deferred and the retry jumps into freed memory (first unmapped: translation fault; later reused: permission fault). linux-book4 has the same latent bug but loads qcom_tsens from the root fs, where it probes at once. Fixed once upstream in 2019 ("thermal: qcom: tsens: fix crash due to incorrect __init"); `init_common` is `__init` again at least since a7ff82976122 (2020, "Merge tsens-common.c into tsens.c", which carried the annotation over), and ff0cf0ab9073 (2025, V2 enable/calibration) added `__init init_tsens_v2_no_rpm`. Long-standing and latent: it only fires when the probe is deferred past module load. Workaround in the test: qcom_tsens left out of the test initramfs. **It boots (15:06, direct UKI, EL1, Omarchy's DTB):** qcom_tsens loaded from the root fs and reads all zones, which confirms the cause. Report ~/boot-report-7.3.0-78-omarchy-20261123-1508.txt: no failed units, ADSP/CDSP running (EL1), sound card and Speakers sink, Wi-Fi and Bluetooth up, keyboard/touchpad/touchscreen (hid-over-i2c), eDP 2880x1800, samsung_galaxybook_ec battery 28 % and samsung_emuec ports, ov02c10 camera found, no /dev/kvm (EL1). Open: two WSA amps `UNATTACHED` (sdw:1:…:1, sdw:4:…:1; all four Attached on linux-book4). **hw-test on 7.3-78 (sent, 15 working, 4 partly, 3 broken):** broken: hardware video decoding (no iris/venus decoder), headphone jack (sound stays on speakers), WebGPU (only swiftshader); partly: speakers (only the left heard; two WSA amps UNATTACHED), touchscreen (touches register, desktop does not react), USB (no SuperSpeed controller), WebGL (CPU); works: keyboard, touchpad, brightness, microphones, webcam, external screen, built-in screen, GPU, Wi-Fi, Bluetooth, ADSP, CDSP, battery, fans/temperatures (46->80 C under load). The guided lid step froze: DPU `frame done timeout` from ~704 s, then s2idle suspend at 875 s never resumed (journal ends at `PM: suspend entry`); lid and sleep not tested. First guided run was never sent (pending.json replaced by the next run); rerun sent. Sleep hang posted as NOTE-SS3MSVFM96 (with that boot's log). Follow-up with the tsens root cause, the fix and these results: arewearmyet#10 issuecomment-7104749649. Open on our side: the same __init fix for linux-book4 (latent there). **Charging on 7.3-78:** the charger negotiates 20 V/3.25 A (`PD contract … PDO 5`) but the battery charges at ~0.27 A (14.5 V, ~4 W) while awake; on linux-book4 the same charger gives 3.18 A at 15.9 V (~50 W) (our 29 October fix hands the PD contract to the EC). Added as a note to arewearmyet#10 issuecomment-7104749649. The skipped samsung-galaxy-book4-edge-14-support (keyboard rule, Bluetooth address service, tplg symlink to the CRD topology) has equivalents here (99-book4-keyboard.rules, book4-bt-addr.service, book4-edge-firmware's same symlink), so it did not change the results. The stale unowned `updates/qcom/x1e80100/X1E80100-GalaxyBook4Edge-tplg.bin.xz` deleted (23 Nov); the packaged symlink remains. Fix: drop __init from those functions. **Emergency mode once on the default boot (14:25, linux-book4 via Limine):** in the initrd the root device unit went active at 1.244 s (`Found device … fedora`) and inactive 13 ms later (`systemd-fsck-root.service: Bound to unit dev-disk-by…4d74e1d5….device, but unit isn't active`), so /sysroot failed and the emergency shell waited for Enter; after Enter the boot continued. The root btrfs spans sda5+sda6 (same filesystem UUID on both); 64-btrfs.rules sets SYSTEMD_READY=0 until both halves are scanned, and the two udev events raced. First time in 25 boots. Proposed fix (not done, owner to decide): book4-boot's command line `root=PARTUUID=<sda5>` plus `rootflags=device=<sda5>,device=<sda6>,subvol=…`, tried first as test entries. Boot0005 stays outside BootOrder. **Striped boot text under Limine (our kernel too):** the UEFI Shell sets the GOP to 1024x768 and x1-el2-book4.dtso's boot framebuffer says 1024x768 (the 23 October GRUB fix); Limine switched the mode for its menu and left it, so the console no longer matched. book4-boot now writes `interface_resolution: 1024x768` into limine.conf; that alone did not help (still striped): Limine also picks a mode for each booted program unless the entry has `resolution:`, so every generated entry and the Omarchy test entries now carry `resolution: 1024x768` (book4-edge-boot r619). **Fedora deletion approved** (owner), with the pre-4.5 Arch copy: `install/arch/fedora-delete.sh` written (dry run by default; `--yes`: sda4 image + efibootmgr + ESP listing to ~/backup/boot-DATE, removes the five GRUB test entries on subvol=arch, Fedora's files on sda4 and the 7.2.7-book4 initramfs images, deletes subvolumes `root`, `home`, `arch`; never writes the ESP). Not run yet. Found on the way: Fedora's GRUB fallback finds /boot by `/vmlinuz-7.2.7-book4` (kept); `tools/backup/snapshot-arch.sh` only accepted a subvolume named `arch`, so `book4-update` has taken no snapshots since the move to arch-45: now uses the running subvolume (`arch-45-pre-update-*`), book4-update prunes `arch*-pre-update-*`. First step of docs/plan-limine.md. **Run by the owner 23 November (11:23):** subvolumes `root`, `home`, `arch` deleted (only `arch-45` left; space returns as the btrfs cleaner runs), five test entries removed (`omarchy45` kept), /boot down to 222 MB of 2 GB; backup in ~/backup/boot-20261123/ (sda4.img, efibootmgr.txt, esp-listing.txt, Fedora's ESP grub.cfg). Reboot after it fine (owner, 23 November). Next: `install/arch/boot-split.sh` (written, dry run by default): sda4 -> 512 MiB ext4 (same start and UUID) + sda7 1.5 GiB FAT32 XBOOTLDR `BOOK4BOOT`, sectors from `sfdisk -d` of 23 November. **Changed the same day (owner): sda7 is a second ESP** (EFI System, FAT32 `BOOK4ESP`, fstab `/boot`, as stock Omarchy mounts its ESP; old /boot folder content to ~/backup); dry run passed (323 MiB used counted with journal and inode tables). `book4-el2` no longer falls back to a `/boot` labelled BOOK4ESP (in the repo; reaches the system with the next book4-edge-el2 build; /efi is found first anyway). **Split done 23 November 11:38** (second run; the first stopped after `e2fsck -p` exited 1, now accepted): sda4 512 MiB ext4, UUID 3c3204e5 kept, 222 MB used, 180 MB free (one more kernel set of ~100 MB fits during an upgrade); sda7 1.5 GiB EFI System FAT32 `BOOK4ESP` (UUID 7A97-F511, PARTUUID 4f826327-7600-4cab-9da9-a6e57eae65e7) mounted at /boot by fstab (`nofail`); `LIMINE_PART` in /etc/book4/boot.conf; book4-boot menu regenerated (7 entries); backups in ~/backup (GPT dump, fstab, old /boot folder). Reboot after the split fine (owner; /boot is sda7). Step 3 prepared, not run: `install/arch/limine-test.sh` (Limine + a UKI with only our EL2 DTB on sda7, Shell folder `\EFI\book4-el2-limine\` on sda1, firmware entry "Omarchy (EL2, Limine)" created outside BootOrder, one-time test via BootNext); run `book4-update` first (package database from 19 Nov; also the first snapshot with the arch-45 fix). Details in plan-limine.md step 3. **Set up 23 November** (`setup --yes`): limine 12.11.1, systemd-ukify 262.2, python-pefile installed; /boot (sda7) 193 MB used: Limine, limine.conf, kernel set, UKI `EFI/Linux/book4-7.3.4-book4-el2.efi` (sections .linux, .initrd, one .dtb = our EL2 DTB with the zap shader disabled, .cmdline = the GRUB default's, .hwids unused without .dtbauto); `\EFI\book4-el2-limine\` on sda1; firmware entry Boot0001 "Omarchy (EL2, Limine)", BootOrder unchanged (0004,0003,0000,0002). **First Limine boot OK (23 November 11:59, BootNext):** BootCurrent 0001, LoaderInfo Limine 12.11.1, entry "EL2, UKI" (`\EFI\Linux\book4-7.3.4-book4-el2.efi`, systemd-stub 262.2), all CPUs at EL2, /dev/kvm, ADSP and CDSP attached, sound card and Speakers sink, no failed units, only the usual boot messages (APM CMD timeout, MultiMedia5); **no `cutmem`** and no instant reboot. Limine sets LoaderDevicePartUUID to sda7 (fstab mounts it at /boot anyway; /efi still sda1). **Suspend on the Limine boot OK** (12:01-12:03, 2 min on battery, el2-sleep helper active): `cxsd`/`ddr` 97.3 %, `aosd` 0 by design, one CX entry, clean resume (book4-sleep log; the 11.7 W figure is the EC's ~1 % charge step over 2 min, not a drain). **Limine made the default by the owner (23 November, ~12:10):** BootOrder 0001 (Limine), 0004 (Arch GRUB), 0003 (Fedora GRUB fallback), 0000, 0002; plan step 5 done ahead of step 4. **Until step 4 exists, a linux-book4 update does not reach Limine:** the UKI on /boot (sda7) keeps the old kernel and initramfs (modules of a new release would be missing); after a kernel update, rerun `limine-test.sh setup --yes` or pick "Arch GRUB" in Limine's menu. **Step 4 installed** (book4-edge-boot r602.6463e07, 12:13; docs/plan-limine.md step 4): `book4-boot menu` wrote the UKIs of 7.3.4-book4 and 7.2.7-book4s, the 7.3.4 files and a 5-entry /boot/limine.conf (sda7 287 MB of 1.5 GB); kernel updates now reach Limine. book4-edge-el2 2026.11.19-5 installed (`book4-el2 status` all current, Limine chain Boot0001); **first default boot with the generated Limine menu OK (23 November ~12:25):** BootCurrent 0001 (first in BootOrder, no BootNext), entry "Omarchy (7.3.4-book4)" = the UKI book4-boot built, systemd-stub 262.2, all CPUs at EL2, /dev/kvm, ADSP and CDSP attached, Speakers sink, no failed units. **No sound on that boot:** at 53 s, ~4 s after the YouTube Music player started (first playback), SoundWire bus clashes and parity errors on bus 1 (6ab0000/6ad0000; `sdw:1:0:0217:0202:00:1` and `:2`, the left WSA883x pair) left both left amps in `Alert` instead of `Attached`, the speaker pipeline stuck in `[init]` (the 20 October symptom, power.md); restarting PipeWire did not recover them; the kernel (7.3.4-3, 19 Nov) already has the synchronize_irq fix f354813695b4. Earlier boots: the GRUB boot of 11:25 had 2 clashes, the first Limine boot none: sporadic at playback start, not tied to Limine as far as seen. TODO entry added. After a reboot (Limine default again): all four amps `Attached`, no clash, sound back. Earlier: -5 built and in the local [book4] repository (only `status` no longer lists startup-limine.nsh under the GRUB chain): `book4-el2` skips a /boot labelled BOOK4ESP, and owns the Limine chain's folder `\EFI\book4-el2-limine\` (`userspace/el2/startup-limine.nsh`, `book4-el2 install-limine` creates folder and entry outside BootOrder, `update`/the hook keep it current once present, `status` reports it); Shell, qebspil, slbounce, startup.nsh byte-identical to -1; the hook will rewrite the Limine startup.nsh once (header comment only). **`cutmem`:** this boot's memory map (no cutmem) ends at 0xbffffffff (Normal zone 0x100000000-0xbffffffff); the cut range 0x8800000000-0x8fffffffff is not in it at all, so there is nothing to cut on the current firmware and kernel. Still to test (plan step 3): a day of use without `cutmem`, entries 2 (kernel + `dtb_path` at EL2) and 3 (EL1), the way back to GRUB.

**Updated 22 November 2026**: Replied on jglathe/linux_ms_dev_kit#102 (issuecomment-7079688959; jglathe credited our syscon fix, now in 7.3.3-jg-2): their T14s ADSP stuck awake in s2idle may be `qcom_adsp_pwr_lmts` crashing it (dead DSP at EL2 looks frozen in qcom_stats); our blacklist, the 7.3 LPASS va/wsa macro fix and our ~0.7 W EL2 numbers. Open: birkskyum (arewearmyet#10) asks for a run of Omarchy's kernel (linux-omarchy 7.3-75, edge) beside ours; side-by-side test entry "omarchy-el2" prepared, not installed yet (edge alsa-ucm-conf would collide with book4-edge's Samsung UCM files; hw-test not available on the stable channel). **Limine plan written** (docs/plan-limine.md, not started): sda4 /boot measured (2 GB ext4, 1.3 GB used, ~1 GB of it Fedora rescue/fc45 files and old copies); clean it with the Fedora deletion, split into 512 MiB ext4 (same UUID, GRUB unaffected) + ~1.5 GiB FAT32 for Limine, Limine started by the UEFI Shell after qebspil/slbounce from a second firmware entry, our EL2 DTB per entry, `cutmem` need to be tested.

**Updated 20 November 2026**: **[book4] online** (docs/packages-online.md): workflow `.github/workflows/packages.yml` (manual) builds linux-book4, book4-edge, book4-edge-boot and book4-edge-el2 on GitHub's arm64 runner in an Arch Linux ARM container (official rootfs, signature checked against keys/archlinuxarm-build-system.asc), signs with makepkg --sign and publishes a signed repository in the release `repo`. Signing key E75AAB6A080DCE59DC84259D595D834A7E98BBCE (ed25519, made in RAM, private part only in the secret BOOK4_SIGN_KEY, public in keys/book4-repo.asc). linux-book4's PKGBUILD pins `_commit` (book4/7.3 f1ea704) and falls back to packages/linux-book4/config (this machine's .config). Firmware never built there. Nothing changed on the laptop: it keeps the local [book4]. First publish 09:50 (run 44713389902, after three fixes: DisableSandbox, explicit mirror list, runner paths allowed in the home-path check since the upstream UEFI Shell carries one): book4-edge r581, book4-edge-boot r581, book4-edge-el2 -2; signatures checked from outside with keys/book4-repo.asc; the CI-built Shell, qebspil and slbounce are byte-identical to the installed ones. Kernel published 13:30 (run 44734722137, ~70 min build; signature checked from outside; same 5910 files as the installed linux-book4 7.3.4-3). The first two kernel runs built and signed fine but were stopped by the home-path check (upstream kernel files name developers' homes: BPF iterators skeleton, scripts in the headers); the check now reads only the build metadata (.BUILDINFO/.PKGINFO), where a local build shows `/home/<user>`. Local builds record that path, so publish only CI builds. All four public packages are now in the release `repo`.

**Updated 19 November 2026**: **Camera in Qt apps (Monologue):** Qt Multimedia 6.12 finds cameras only through V4L2, where this laptop has just the raw CAMSS nodes; the camera itself is a libcamera camera (PipeWire shows "Built-in Front Camera", so browsers and portal apps see it). `libcamerify` (libcamera's V4L2 compatibility layer) presents it as /dev/video0 with BGRA/BGRX up to 1920x1080 (a frame grabbed through ffmpeg). That did not help: Qt finds the camera through libcamerify but drops it (no frame intervals: "Camera does not support FrameDurationLimits"). Then `install/arch/camera-relay.sh` (v4l2-relayd + v4l2loopback "Book4 Camera", as Omarchy's Cam Link; the unit needed DeviceAllow for /dev/udmabuf and dma_heap, else no software ISP): the relay hands out a frozen frame (60 identical frames), while a plain `gst-launch libcamerasrc ! videoconvert ! NV12 ! v4l2sink` into the same loopback gives live video (58 of 60 frames distinct) and libcamerasrc alone runs at 41 fps. Relay parked (stopped, not started at boot) until solved; next idea: an on-demand relay of our own (start that gst pipeline on the loopback's client-usage event). Browsers use PipeWire's "Built-in Front Camera": Chromium already had --enable-features=WebRtcPipeWireCamera, Google Chrome did not (webcamtests failed); added to ~/.config/chrome-flags.conf; works (webcamtests), a bit washed out: libcamera has no ov02c10 tuning file and uses simple/uncalibrated.yaml (possible later: an ov02c10.yaml with a colour matrix, contrast and saturation). Bar after the packaging: the hw-monitor plugin enabled GPU load only for ~/.local/bin/book4-gpu-busy; its hw-probe (and userspace/desktop/hw-monitor-snapdragon.patch) now also accepts /usr/lib/book4/book4-gpu-busy. Plugin updated 1.1.1 -> 1.7.0 (our local changes had blocked the plugin manager); our changes rebased onto it (two conflicts: upstream's new temperature-only GPU dial kept, Apple SMC and Snapdragon tsens both kept), the repo patch regenerated against 1.7.0; old copy in ~/.config/omarchy/plugins-hw-monitor-1.1.1-patched.bak. OmaSettings removed from the bar and kept as a service plugin (shell.json "plugins"), so the launcher entry / `omarchy-shell omasettings toggle` still open it. **EL2 chain packaged and installed** (13:02, through [book4]: book4-edge-el2, book4-edge-boot r566, book4-edge-firmware -2 with tcblaunch; the 95-book4-el2 hook put the new slbounce.efi and startup.nsh on the ESP; `book4-el2 status` all current; first boot with everything packaged 13:05 OK: BootCurrent 0004, EL2 + KVM, el2-sleep helper (AOSD off, UFS held), all packaged units success, no failed units, Wi-Fi c5-00302, ADSP/CDSP attached, sound card and Speakers sink, fingerprints, Bluetooth; the boot-time audio messages (one APM CMD timeout, MultiMedia5 no backend) are in every earlier boot too): `packages/book4-edge-el2` (UEFI Shell 26H1 pinned; qebspil 8e4d9e6 and slbounce c090a8c built from upstream with our patches; startup.nsh, windows.nsh; `book4-el2 install|update|status` writes only \EFI\book4-el2-arch\ and \firmware\..., never deletes; hook 95-book4-el2 keeps the ESP current). Built: Shell and qebspil byte-identical to the ESP copies; slbounce differs (patch now also looks in \EFI\book4-el2-arch\, so a fresh install needs no \EFI\book4-el2\). tcblaunch.exe 10.0.26100.9616 joins book4-edge-firmware (from WinSxS by checksum; System32 is now 9882). windows.nsh moved from book4-edge-boot to the EL2 package. **Local pacman repository [book4]** written (`install/arch/book4-repo.sh setup`, not yet run): /var/lib/book4-repo (yours, never published), /etc/pacman.d/book4-repo.conf included at the end of /etc/pacman.conf (Omarchy migrations edit pacman.conf in place, so the Include survives); `book4-repo.sh add [NAME]` after a makepkg, then pacman -Syu / omarchy-update installs it. **Firmware packaged** (12:41): book4-edge-firmware 2026.11.19 installed (staged from Windows by checksum, install/arch/firmware-stage.sh; all of /usr/lib/firmware/updates now owned except the old tplg .bin.xz copy, superseded by the packaged .bin alias; delete it after a reboot with sound). **Book4 layer packaged** (afternoon): `packages/book4-edge` and `packages/book4-edge-boot` build (makepkg); `install/arch/book4-edge-migrate.sh` (run 12:33: both installed, 30 copies backed up and retired, units now from /usr/lib, hook rebuilt the initramfs with the blacklists and the menu) installs them and retires the script-installed copies (all 26 checked identical to the packaged files, two differ only in comments; backups to ~/book4-edge-migrated-*). Brought into the repo from the system: the EL2 sleep helper and unit (userspace/standby/book4-el2-sleep*), the pwrlmts and spss-nvm blacklists, the USB no-wake rule, the WirePlumber software-volume drop-in (90-book4-software-volume.conf, 30 Oct), the mkinitcpio drop-in. Not packaged on purpose: test/debug pieces (book4-modules-swap, book4-spk-test, emuec dyndbg, fastrpc rule, sshd drop-in). **Windows round trip (12:02-12:11):** fingerprints enrolled in Windows Hello and imported at the next Linux boot (left and right index; book4-fingerprint-import on arch-45). Two problems: (1) Arch GRUB 2.16 cannot chainload Windows (bootmgr: BCD 0xc00000bb; Fedora GRUB 2.12 could; suspect the device path GRUB gives the image on this 4K-sector disk); the GRUB entry now chainloads the UEFI Shell with windows.nsh (`arch-grub.sh windows`; untested), F10 meanwhile; lock screen uses the fingerprint by itself (pam omarchy-lock-fingerprint + fprintd-list); (2) Windows re-created its BCD copy of the old "Fedora" firmware entry (0002, \EFI\fedora\grubaa64.efi at EL1) and put it FIRST; at EL1 its default omarchy45 (EL2 DTB) hangs. Fix: BootOrder 0004,0003,0000,0002 (arch-grub.sh default no longer renames that entry), and in Windows `bcdedit /delete` its firmware object. Roadmap rewritten at the top (Status table, next steps, the owner's plan for a fresh install from the official ISO instead of Limine now: space, the 260 MB ESP, cutmem/DTB/EL2, package the layer first). **Windows shrunk, root grown to 196 GB (89 GB free)** (`install/arch/windows-shrink.sh`, 11:40-11:55; three restarts: chkdsk-flagged volume needs `ntfsresize --info --force`, this UFS disk has 4096-byte logical sectors so sfdisk counts in 4K units, partx -a on an already-added sda6). Table before: ~/sda-table-before-shrink.sfdisk. Boot Windows once (chkdsk scheduled). The root btrfs now spans sda5 + sda6 (devid 2, 74.5 GiB): any rescue/live system must see both. NTFS 380 -> 300 GB (264 GB used; ntfsresize dry run OK, 43 GB to relocate), sda3 shrunk in place (start/GUID kept), new sda6 (~80 GB) added to the root btrfs (`btrfs device add`; the initramfs systemd hook carries 64-btrfs.rules, so a two-device root assembles at boot). Iris from a fresh boot: 1080p h264/hevc decode clean (h264 hw 2.2 s vs sw 0.39 s, hevc 1.3 vs 1.7 s per 600 frames); the fault needs the 2832x1700 stream. **Unplug-during-sleep reset is back on 7.3, fix ported** (morning: charger out with the lid shut, hard reset, no log; Anatase's reworked samsung-emuec re-enables its interrupt at device resume instead of after every device has resumed). Ported our 0002 quiesce (PM notifier, PM_SUSPEND_PREPARE to PM_POST_SUSPEND) to book4/7.3 (8c90bfa97a), plus 0003 wake on plug-in into an empty port (f1ea704def); linux-book4 7.3.4-3. Checked 7.2-sleep against 7.3 by commit subject: nothing else missing (0001 PD retry covered by Anatase's rework; timer half-range and DSP attach present in other commits). Test: sleep with the charger in, unplug, wake; journal must show `samsung-emuec ... pm: quiesced (attached=1 wake=0)` / `pm: resumed, resync`. Screensaver turned off (`omarchy toggle screensaver`). **Verified** 10:28-10:29 (charger port 1-0033 `attached=1 wake=0`, empty port 3-0033 `wake=1`, unplugged with the lid shut, resumed on battery, no reset). **Part B: Arch GRUB boots** (first test boot via `arch-grub.sh next`, BootCurrent 0004: Shell + qebspil + slbounce + Arch GRUB 2.16 + 7.3.4-3, EL2, KVM, sleep service active). Normal boot is still 0003 (Fedora GRUB). B3 installed and booted (10:48 setup, test entries retitled; Arch GRUB boot via `next`: BootCurrent 0004, EL2, sleep service active, no failed units): `install/arch/book4-boot-setup.sh` installs book4-boot and its pacman hooks (plan-arch-boot.md B3); test entries get real titles (`test-entry.sh retitle`; they all said "Arch Linux (7.2.7-book4)"). B5 done 19 Nov (`arch-grub.sh default`; BootOrder 0004,0003,0001,0000): labels "Omarchy (EL2, Arch GRUB)", "Omarchy (EL2, Fedora GRUB, fallback)", "Fedora GRUB (EL1)", OpenBSD entry removed (files stay), order Arch GRUB first; the Arch startup.nsh falls back to Fedora GRUB; `/efi` gets an fstab automount (gpt-auto mounts the ESP only when Fedora GRUB booted: it sets LoaderDevicePartUUID, Arch GRUB does not). Back: `arch-grub.sh fedora-default`. EL1 entry still to try. **Part C started (retire, not delete):** archive done 11:17 (home 1.9 GB reflinked, 3487 files; both 7.2 .git copies fsck clean; dirty patch 69 files; disk unchanged at 15 GB free) by `install/arch/fedora-retire.sh archive` (Fedora home -> ~/fedora-archive reflinked; patchwork/patchwork-sleep .git copies plus dirty patch, 69 uncommitted files in patchwork-sleep = 7.2.7-book4s source; linux-73 branches -> refs/fedora/linux-73/*); diagnostic module builds now on Arch (`tools/power/build-module.sh`, 7 built on 7.3.4); docs/fedora-retired.md classifies every Fedora-using script.

**Updated 18 November 2026**: **The daily kernel is now the pacman package linux-book4 7.3.4-1, built on Arch** (packages/linux-book4, tools/kernel/install-book4-kernel.sh; plan A done). Kernel built on Arch as a pacman package works (linux-book4p test, nap 97.2 %; docs/plan-arch-boot.md A). Disk: deleted the snapshots arch-pre-omarchy-20261003-1109 and arch-pre-update-20261104-0934 and Fedora-home kernel trees patchwork-pdc, patchwork-ufs-qcom-lane-clks-guard, tweeters: 8.5 -> 22 GiB free (82 %). **el2-73 (7.3.4-book4) is now the daily kernel** (owner switched, 18 Nov; 7.2.7-book4s stays as the fallback entry). el2-73 rebuilt with both fixes: check clean, nap 96.6 %; daily switch after a long battery sleep and a few days of use. 7.3 audio fixed: reverting c663014e45 (audioreach channel maps) makes the mic record and the speakers play (book4/7.3 767f896; running as updates/ modules until rebuilt). 7.3 sleep blocker found: the CoreSight CTCU (new in 7.3's hamoa.dtsi) keeps the QDSS clock on; with it disabled 7.3 collapses (97 %). Fixed on book4/7.3 (f79c9d4); boot "test: 73-noctcu" until rebuilt. Mic broken on 7.3 (APM port 110). Earlier, 17 November: 7.3: no CX collapse in s2idle (ROADMAP 7a, suspect a600000.usb votes); 0040/0041/battery refresh ported, release name fixed, rebuild pending. el2-73 (7.3.4) first boot: works broadly; qcom_spss_nvm probe loop blacklisted (/etc/modprobe.d/book4-spss-nvm.conf), Iris needs 0040 ported (ROADMAP 7a). Speakers: swr0 is the LEFT side (one amp at a time, phone at each slit); our woofer renaming was wrong, fixed on book4/7.3 (555bdfe16f), corrections posted to omarchy#15860 and kernel-anatase#1; the daily 7.2 overlays still carry the old names. Performance note (memlat, boost, capacities, 95 C trip) posted to birkskyum. Omarchy's nightly image boots on the 14" to the installer (no Wi-Fi/GPU/audio firmware in it; reported). Anatase reworked the Samsung drivers; our remaining changes sent (kernel-anatase#1). Roadmap in ROADMAP.md. Earlier, 16 November: Added `install/arch/gparted-hidpi.sh`: GParted
needs `xorg-xhost` under Wayland to open (`sudo pacman -S xorg-xhost`), and its
root GTK process loses the user's `GDK_SCALE=2`; running the script installs a
root-only GTK3 22-point font setting for readable GParted text. **Windows
standby on battery measured: 0.11 W** over 570 min (sleep study; Linux 0.70-0.84 W), so ~0.6 W of board power is still to find (TODO.md, board power item). Earlier:: CL5/DRIPS comparison measured (EL2, book4s
kernel, battery, radios on; details in [TODO.md](TODO.md)): A (Omarchy
shape, no CL5, no system state) 6.18 W awake, 1.46 W asleep, cxsd 0 %;
B (daily: CL5 + SS1/DRIPS) 5.97 W, 0.70 W, cxsd 100 %; C (no CL5,
SS1/DRIPS kept) 6.05 W, 2.27 W, cxsd 0 %. Posted 13 November
(omarchy#15860 discussioncomment-19584893, edited the same day: the
result holds at EL2 only, with the rejection counts; mainline v7.3
`system_pd` has DRIPS only, so linux-omarchy is about C). **Re-read of the whole sleep
work, 13 November (TODO.md, CL5/DRIPS item):** C spins: TrustZone refused
DRIPS 1.63 billion times that night (system states need the clusters in
CL5 at EL2); that says nothing about EL1, where linux-omarchy reports
full collapse with the CL5 drop on a Surface Pro 11 and a Slim 7x; our
"EL1 never collapses" rests on one test made before the last blocker was
fixed; two B sleeps without collapse were probably a KVM guest left
running. **EL1 deep sleep reached the same day** (entry `el1-sleep`,
`tools/experiments/el1-sleep-prep.sh`): first no collapse (1.42 W,
`apss` 0), then, with `cntv_arm` arming CNTV unmasked (Gunyah ignores a
masked vCPU timer), `apss`/`cxsd`/`ddr` 97.9 % of a 141 s sleep, and
**0.77 W with `cxsd` 100 % over 127 min on battery** (EL2: 0.70 W),
reported in omarchy#15860 (discussioncomment-19594936). birkskyum: the
other machines' EL1 collapse was `deep` (SYSTEM_SUSPEND); their s2idle
fails like ours did. **Late 13 November, EL1:** x1e-crash ran 10 min
with CL5 in use, no reset; a `deep` suspend resumed cleanly with `cxsd`
97.4 % and no timer module; both reported in omarchy#15860
(discussioncomment-19601392), with the UFS-on-resume caveat and, added
14 November, that linux-omarchy's ADSP standby message (2176) crashes
this ADSP. **Night of 13-14 November: `deep` at EL1, 631 min on
battery, 0.84 W, `cxsd` 100 %, clean resume** (not reported yet). In
that night CX came up ten times with APSS down throughout, about hourly
(the last at 11 h + 5 s of the AOP's clock), possibly the event behind
the hourly AOSD resets. With the Secure Processor stopped
(`tools/experiments/spss-stop.sh`, 11:04) a 273 min sleep on the same
boot had a single CX entry, no visit at all (0.80 W, `cxsd` 100 %): **the
Secure Processor is the hourly visitor**, confirmed from the other side
after the reboot (EL2, s2idle: 122 min, visits at 1 h and 2 h + 5 s of the
AOP clock). **It is not the cause of the hourly AOSD reset:** at EL2 in
s2idle with it stopped and AOSD allowed, the machine power-cycled at the
3 h mark of the AOP clock + ~70 s, 45 min into the sleep, RTC back at
2024-05-29. Both follow the same hourly tick of the always-on side. AOSD
stays off, SPSS stays running (TODO.md, "Why AOSD resets"). (At EL1 in
deep the same attempt reset after ~55 s with the RTC intact: a different
failure.) **15 November: the stock-image condition (EL1, deep, AOSD
allowed, SPSS running) lost the disk on resume** (btrfs errors, power
held; filesystem clean afterwards): on this laptop AOSD has to stay off
in every setup tried (reported in omarchy#15860). Lead for the EL2 hourly
reset: it is reported only with qebspil-started DSPs; a Surface Pro 11 at
EL2 with Linux-started DSPs (x1e-dsp) ran AOSD 73 min without it. At EL1
in s2idle AOSD worked for the first sleep of a boot (92.8 %, UFS fine)
and then blocked every collapse (152 min at 2.00 W) until switched off
again. AOSD stays off everywhere. The kernel's own switch
(`qcom_aoss` debugfs `prevent_aoss_sleep`, Y or N) does not turn it off
here, only the `val:` form aoss_cxsd_only sends (reported in omarchy#15860,
discussioncomment-19640176: linux-omarchy needs that message for the 14").
birkskyum will carry a `qcom_aoss` patch (format fix + kernel parameter
sending the `val:` form) and send the format fix to linux-arm-msm with our
table; credit agreed 16 November (discussioncomment-19655186, address = the
commit address, not written in the thread). To do: test his kernel when posted.
The
sleep log now records CX entries per sleep (installed 14 November). The CNTV
arming is now a kernel patch, sleep-backport 0045 (written, not built or
tested; parked, the build would replace the daily kernel). Instead: a
reply on Burch's linux-arm-msm thread with the finding, drafted in
`docs/drafts/` for the owner to send. Next (plan in TODO.md): the blog post's EL1
claim, the VM check, a Windows
battery-standby figure for the ~0.7 W, the Omarchy edge image with one
suspend. Boot entries tidied 15 November: `el2-sleep` (default),
`el1-sleep`, `el2-spk`, `el2-nomisc` remain. Still pending: the Omarchy edge image boot test (live only) when
birkskyum links it. The one page to read at the start of every
working session on this machine, and to update (with the commit) at the end.
Details live in the linked docs; open work in [TODO.md](TODO.md); history in
`git log`.

## How the machine runs today (26 November 2026)

- **Hardware:** Galaxy Book4 Edge 14" NP940XMA (X1E80100), 476.7 GB UFS:
  `sda1` firmware ESP (260 MiB FAT32, `/efi`, shared with Windows), `sda2` MSR,
  `sda3` Windows (300 GB NTFS), `sda4` fallback GRUB `/boot` (512 MiB ext4,
  unmounted normally), `sda5` + `sda6` two-device btrfs (196 GB, subvolume
  `arch-45`), `sda7` second ESP `BOOK4ESP` (1.5 GiB FAT32, `/boot`, Limine +
  UKIs). Fedora (`root`, `home`) and pre-4.5 `arch` were deleted 23 November
  ([fedora-retired.md](fedora-retired.md)); `~/fedora-archive/` keeps Fedora's
  archived home and 7.2 `.git` trees.
- **Daily system:** Arch Linux ARM + **Omarchy 4.5** (from `[omarchy]` repo),
  kernel **`linux-book4` 7.3.4** (branch `book4/7.3` of
  `n1c0la84/linux-book4-edge`, built natively on Arch via `packages/linux-book4`;
  `7.2.7-book4s` remains as fallback), booted **at EL2** via **Limine**
  (`Boot0001` "Omarchy (EL2, Limine)" -> UEFI Shell in `\EFI\book4-el2-limine\`
  -> `qebspil` + `slbounce` -> Limine on `sda7` -> EL2 UKI; no `cutmem` needed
  on Limine/7.3). Arch GRUB (`Boot0004`, `\EFI\book4-el2-arch\`) and Fedora GRUB
  (`Boot0003`, `\EFI\fedora\`) stay as fallbacks.
- **Book4 layer packages:** built in `packages/` (`linux-book4`, `book4-edge`,
  `book4-edge-boot`, `book4-edge-el2`, `fastrpc`, `libssc-book4`,
  `iio-sensor-proxy-book4`, `book4-sensors`, `libfprint-sdcp`, plus local-only
  `book4-edge-firmware`). This laptop uses its local `[book4]` repo
  (`/var/lib/book4-repo`); the public packages are also built and signed in CI
  ([packages-online.md](packages-online.md)), and `book4-edge-firmware` is
  backed up to the private LAN repo (`install/arch/book4-private.sh`).
- **Updates:** `book4-update` (snapshots `arch-45` via
  `tools/backup/snapshot-arch.sh`) or `omarchy-update`. `91-book4-boot.hook`,
  `92-book4-limine.hook` and `95-book4-el2.hook` keep `/boot`, `sda4` GRUB and
  `/efi` current on package upgrades ([updates.md](updates.md)).
- **Android development:** Google Android CLI `1.1.16717390` for Linux ARM64
  at `~/.local/bin/android`; SDK root `~/Android/Sdk`.

## What works (EL2, 7.3.4-book4)

Deep sleep in `s2idle` with both DSPs (~0.70 W at EL2, ~0.77–0.84 W at EL1,
AOSD off everywhere; [power.md](power.md)); four speakers at PA 23 (+12 dB)
with crossover, limiter, PipeWire clock resync fix (`book4-clock.conf` +
`rtkit`) and WebRTC mic noise suppression ([audio.md](audio.md)); ambient light
sensor (VEML3328 via SSC) + `book4-autobrightness` at EL1 and EL2
([sensors.md](sensors.md)); webcam in browsers/PipeWire ([camera.md](camera.md));
fingerprint reader (`libfprint-sdcp` + Windows enrolment import); EFI variables
and RTC; KVM; battery and 20 V charging (including awake charging, hot replug,
and unplug during sleep); Wi-Fi (`c5-00302`, [firmware.md](firmware.md)) and
Bluetooth; awake drain logger (`book4-drain`) and resume health check
(`book4-resume-check`).

Low battery: Omarchy warns at 10 %, `book4-battery-warn` at 8 % and 5 %,
UPower powers off at 3 %. Under heavy load the EC's reading can drop from ~8 %
to 0 in seconds, so plug in at the 8 % warning.

Not working / open: external monitor over USB-C DP (AUX timeouts; HDMI works);
NPU inference (`dspqueue` hang; `dspsignal` ported, untested); Iris hardware
decode faults on odd-size streams (e.g. 2832×1700; 1080p works from fresh boot,
mpv uses `hwdec=auto-safe`); Qt V4L2 camera apps (`camera-relay.sh` parked);
sporadic SoundWire clash after resume (`TODO.md`); charging through VIA VL817
powered USB-C hub; ~0.6 W board power delta over Windows in sleep (`0.11 W` vs
`0.70 W`) and ~7.1 W average awake drain.

## In progress

- **Board sleep power (~0.70 W vs Windows 0.11 W):** `tools/power/ec-standby-test.sh`
  (MODS + HPDC together) ready for an overnight run; next candidates in
  [ROADMAP.md](ROADMAP.md) section 2.
- **Awake battery drain (~7.1 W avg):** `book4-drain` collecting per-minute
  data; report with `book4-drain report`.
- **SoundWire clash & USB-C/xHCI resume bugs:** upstream report drafts in
  `docs/upstream-drafts/` (need retest on an untainted kernel before sending);
  `book4-resume-check` mitigates fingerprint xHCI / `fprintd` / `adsprpcd` after
  resume.
- **Toward stock `linux-omarchy`:** `qcom_tsens` initramfs crash verified fixed
  on 7.3-79 (Tested-by sent 25 Nov); remaining upstream items in
  [ROADMAP.md](ROADMAP.md) and [upstream.md](upstream.md).
- **Live ISO / reset installer:** `install/arch/live-iso.sh`, `book4-install.sh`
  and `rescue-usb.sh` still target the pre-23-Nov `arch`/GRUB layout and need
  updating for `arch-45`/Limine before reuse.

## Hard rules

- **Boot:** keep `cma=256M` (and `cutmem` on GRUB entries; Limine on 7.3 does
  not need `cutmem`). Never delete anything from the firmware ESP (`sda1`).
  Keep `linux-modules-cleanup.service` masked while Arch has more than one
  kernel. Never run `omarchy-reinstall-configs`, `omarchy-refresh-limine`,
  `omarchy-setup-security-fingerprint` or Omarchy's `post-install/pacman.sh`.
- **Resets the machine:** reading `clk_summary` after LPASS powers down,
  unbinding `lpasscc-sc8280xp`, reading `0xAF20000` at EL1, stopping DSPs at
  EL2 (votes stay stuck), a hung NPU session (reboot at once; no NPU runs
  that can hang until dspsignal works). Unbinding `qcom-soundwire` controllers
  breaks audio until reboot (IRQ type mismatch on re-probe).
- **Speakers:** never hand the gain to the amps' DRE (garbled output, one
  PMIC reset). Thermal at PA 23 is a non-issue (coils +3 °C).
- **Keep blacklisted:** `qcom_adsp_pwr_lmts` (crashes the ADSP on this
  machine; Samsung disables it on Windows too) and `qcom_spss_nvm` (probe loop
  on 7.3).
- **Privacy and publishing:** no personal data (MAC, IPs, SSIDs) in this
  repo; Windows/Samsung/Qualcomm binaries, decompiled code and ACDB data stay
  local; posting on GitHub, mailing upstream or force-pushing needs the
  owner's OK first. The live ISO is never uploaded.
- **Root:** the assistant has no sudo. Short commands go through `pkexec`
  (the owner approves); longer root work is a script in `~` that the owner
  runs as themself (`bash ~/x.sh`, sudo inside), never `sudo bash`.

## Where things are

- This repo: docs index in [README.md](../README.md); kernel fork
  n1c0la84/linux-book4-edge (sparse clone `~/src/linux-book4-edge`).
- Private, local only: `~/src/qcaudio-re` (speakers), `~/src/qcpep-re`,
  `~/src/qcsubsys-re`, `~/src/book4-acpi` (power), `~/src/el2-usb`,
  `~/src/ext` (qebspil, x1e-sleep), `~/src/slbounce`, `~/src/omarchy-build`,
  `~/src/book4-iso` (ISO work tree, ~14 GB; `live-iso.sh clean` deletes it, the next build copies the system again), `~/npu`.
- Scripts still in `~` and not in the repo (one-offs from the speaker work):
  `fix-crossover-volume.sh`, `install-woofer-highpass.sh`,
  `spk-test-prep.sh`, `spk-tplg-reload.sh`, `spk-vi-sweep.sh`,
  `vi-capture-test.sh`, `vi-debug*.sh`; `nas-mount.sh` (CIFS automount of the NAS share at `/mnt/storage`, credentials root-only in `/etc/samba/credentials/`, kept out of the ISO); older: `audio-modules-prep.sh`
  (obsolete), `npu-setup.sh`, `install-arch.sh`.

## Working protocol

1. Start: read this file and `git log --oneline -20`, then the doc of the
   topic at hand.
2. Everything that must survive goes into the repo (code, docs, this file),
   or is at least named here by path if it is private.
3. End: update this file (date, what changed), commit and push. Parallel
   sessions see each other through git: pull before editing.
