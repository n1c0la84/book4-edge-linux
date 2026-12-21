# Qualcomm memory polling investigation handoff

Updated 21 December 2026. Scope is Linux power diagnostics and Qualcomm
X1E80100/Hamoa memlat behavior on the Samsung Galaxy Book4 Edge 14-inch.

## Machine and scope

- Daily kernel: `7.3.4-book4`, source `~/src/linux-book4`, commit
  `88130f540f67`. Installed config matches the source config and has
  `CONFIG_HZ=1000`.
- Device-tree compatible: `samsung,galaxy-book4-edge-14`,
  `samsung,galaxy-book4-edge`, `qcom,x1e80100`.
- On the daily kernel, SCMI memlat and the `remote` devfreq governor are loaded
  modules. Memory devices `ddr`, `llcc` and `ddr-qos` each use `remote`, a deferrable timer
  and a 2 ms interval.
- Experiments temporarily changed all three host readback intervals to
  100 ms. Firmware setup and its 4 ms CPUCP sample period stayed unchanged.
  The A/B/A script restored all intervals to 2 ms after each completed run.
- Evidence and tools are in `docs/power.md` and `tools/power/`.

## First test boot, 20 December

The user booted `7.3.4-book4p` from `book4/7.3-memlat` at `4cc0784c85b8`.
DDR, LLCC and DDR-QoS all started at 0 ms. On-demand reads gave 547 MHz,
300 MHz and 1 respectively.

- `memlat-test.py --probe-ddr` counted 58,140,160 new frequency ticks over
  about three seconds, all at 4224 MHz (plan 10). The QMP-enabled build
  produced live durations. The earlier 547 MHz CPUCP vote and these
  firmware counters cover different times and measure different things.
  One short probe cannot establish sustained idle DDR speed.
- The 60 s awake sample at 12:18:15 recorded 0.0 CPU0 mailbox IRQ/s,
  3.279 ms mean CPU0 retention, 59.77% cluster 0 CL5 and 18.41% SS1.
  There was no matched awake watt measurement.
- `memlat-load-check.py --check --idle-before 2` reached 56.34 GB/s
  (56.29 GB/s burst) with DDR 4224 MHz, LLCC 1066 MHz, QoS 100 from
  first sample to peak and 0.0 mailbox IRQ/s.
- The sleep log and journal show 12:26:47–13:15:51 on battery, both
  radios enabled, 99.9% CXSD and DDR residency, two CX entries, one
  APSS entry, 1.137 s device resume and a passing reader/DSP check.
  The logger estimated 0.977 W (52 mAh in 49 whole minutes). Use a
  longer matched run to compare standby power.

### Wi-Fi stopped at IPv4 configuration

The saved NetworkManager and supplicant journals show successful WPA
connections. At 12:16:40 another host claimed the offered IPv4 address.
At 12:17:09 NetworkManager briefly accepted the lease and reached
`CONNECTED_GLOBAL`, then logged another conflict with the same host.
It reached global connectivity again after a roam at 12:22. After wake,
WPA completed at 13:16:04 and again at 13:16:51, but the same address
and claimant triggered warnings at 13:16:04, 13:16:34 and 13:16:51.
Both attempts ended in `ip-config` before activation completed.

The user returned to `7.3.4-book4`. At 13:19:28 a different client MAC
and IPv4 lease reached `CONNECTED_GLOBAL` on the same access point.
The client MAC also differed between the two daily boots surrounding
the test. The reboot changed more than the kernel.

Both boots used WCN7850 firmware `c5-00302` and `cma=256M`. The installed
`ath12k` and `ath12k_wifi7` modules have matching `.text` hashes across
builds. Only devfreq and the RPMh stats DT link changed in source.
The test boot logged no ath12k crash or Wi-Fi SMMU fault. The conflict
explains the failed address configuration. The logs do not establish why
two devices claimed that address or show a driver regression.

Check the router's DHCP leases, reservations and devices with manual
addresses for overlap. Keep duplicate-address detection enabled. On
another test boot, verify a conflict-free lease before and after sleep.
Keep raw journal output private.

## Second test boot, 20 December

At 19:27, `7.3.4-book4p` booted at EL2 with AOSD disabled and both DSPs
attached. The live RPMh stats QMP phandle matched AOSS. The [home Wi-Fi
profile](firmware.md#wi-fi-address-across-boots-20-december-2026) kept the
Windows MAC and the daily lease.

From 19:29:01 to 19:30:01 the CPUCP mailbox interrupt count stayed at
149. DDR, LLCC and DDR-QoS used the remote governor at 0 ms. Each
`trans_stat` showed zero total time and zero transitions at both ends
of the minute and after the load check.

`python3 tools/power/memlat-load-check.py --check --idle-before 2` gave
56.28 GB/s (55.13 GB/s burst) and 0.0 CPUCP IRQ/s during the timed copy.
On-demand readings reached DDR 4224 MHz, LLCC 1066 MHz and QoS 100 on
the first sample and at peak. The zero accounting totals therefore do
not mean that firmware scaling stopped. No polling intervals changed.

### Five-minute battery sleep and resume

The lid sleep from 19:33:14 to 19:38:26 with both radios on recorded
99.1% CXSD and DDR residency, two CX entries and one APSS entry. Device
resume took 1.094 s. The light sensor was released and reclaimed. USB
hub error `-22` appeared on entry along with the recurring USB and PCIe
L2 warnings. The reader reappeared and `book4-resume-check` passed at
19:38:49. Both DSPs remained attached. Wi-Fi regained the same address
without conflict 13 seconds after suspend exit.

The mailbox count held at 199 from 19:39:09 to 19:39:39. The same load
check then gave 55.57 GB/s and 0.0 IRQ/s. First to peak readings were
2092 to 4224 MHz for DDR, 806 to 1066 MHz for LLCC and 1 to 100 for QoS.
All three intervals and accounting totals remained zero after the copy.

The logger estimated 22 mAh and 4.27 W over 312 seconds. Its correction
for the first minute awake uses a single current sample. On this short
a sleep, uncertainty in that correction can strongly affect the result.
The [20–21 December overnight run](power.md#book4p-overnight-sleep-2021-december)
gave 0.775 W with 48.3 mA mean current, close to the daily kernel's
48.1 mA. The lower starting voltage explains the lower watt estimate.
All three polling intervals remained at zero after wake.

## Architecture and consumers

The driver configures CPUCP event maps, per-monitor tuning and frequency
maps, limits, then starts the CPUCP timer. CPUCP samples performance
counters and autonomously votes DDR, LLCC and DDR-QoS frequencies. Linux
polling reads those votes. Each read makes one SCMI `GET_PARAM` call for
each monitor, four DDR, three LLCC and three DDR-QoS.

The remote governor's `TRACK_REMOTE` path updates cached state, transition
statistics, trace events and notifiers. It does not set memory frequency.
Reading `cur_freq` directly queries SCMI. No passive governor is active,
no memory devfreq cooling device is registered, and DTPM has no matching OF
node for the faux memory devices. No in-tree client was found that depends
on these transition notifications. External readers have not been
exhaustively ruled out.

Keep the memlat driver loaded. Unloading it stops the firmware scaling
configuration.

## A/B/A results

Each test changed all three buses together, 2/100/2 ms. These screen-on
battery tests demonstrate reduced CPU activity. They do not prove battery
savings or performance neutrality.

| Run | CPUCP IRQ/s A1/B/A2 | CPU0 mean retention ms | Cluster 0 CL5 mean entry ms | SS1 % A1/B/A2 |
|---|---|---|---|---|
| 14:03 quick (`2/100/2`) | 440.56 / 62.00 / 468.56 | 1.47 / 3.05 / 1.59 | 2.43 / 6.04 / 2.57 | 33.01 / 48.42 / 33.01 |
| 14:10 five-minute (`2/100/2`) | 446.12 / 60.69 / 429.33 | 1.52 / 3.35 / 1.63 | 2.47 / 6.61 / 2.78 | 33.09 / 48.12 / 34.79 |
| 14:42 quick + DDR stats (`2/100/2`) | 446.23 / 61.32 / 428.89 | 1.43 / 3.17 / 1.65 | 2.48 / 7.09 / 2.85 | 27.81 / 45.15 / 32.86 |
| 18 Dec 09:09 quick (`2/0/2`) | 441.18 / 0.00 / 459.73 | 1.43 / 2.74 / 1.36 | 2.50 / 5.09 / 2.44 | 27.54 / 39.42 / 25.56 |
| 18 Dec 09:15 five-minute (`2/0/2`) | 465.90 / 0.00 / 423.00 | 1.37 / 3.20 / 1.46 | 2.41 / 6.30 / 2.54 | 25.99 / 40.00 / 29.08 |

Linux sampled transition rates in the 14:42 run were:

| Bus | A1/s | B/s | A2/s |
|---|---:|---:|---:|
| DDR | 20.74 | 3.80 | 19.64 |
| LLCC | 5.93 | 1.24 | 6.71 |
| DDR-QoS | 2.47 | 0.47 | 2.53 |

Across the `100 ms` runs, mailbox IRQs fell ~86%; at `0 ms` (`18 Dec`),
CPUCP mailbox IRQs fell **100%** (`0.00 /s` in both runs), confirming all
remaining `~61/s` IRQs at `100 ms` were still memlat polling.

The 17 Dec longer run measured A1 at 5.424 W and B at 5.204 W (both at
24% brightness), with A2 at 5.456 W (brightness drifted 24→21%). On
18 Dec with brightness locked at **30%** via `--pause-autobrightness`,
`2 / 0 / 2 ms` measured **5.81 / 5.25 / 5.44 W** mean (**5.81 / 5.17 /
5.44 W** median): `−0.37 W` (`−6.7%`) vs `mean(A)`, and `−0.19 W` mean /
`−0.27 W` median against the quieter A2 alone (consistent with ~0.20–0.30 W
idle savings).

## Loaded scaling verification

Four A/B/A runs of `tools/power/memlat-load-check.py` (64 MiB streaming
`bytearray` copy) verified identical scaling (`DDR 4224 MHz`, `LLCC 1066 MHz`,
`DDR-QoS 100`) and throughput at `0 ms` and `100 ms` vs `2 ms`:
- `--interval 0 --cpu 4`: `53.83 / 53.63 / 53.44 GB/s` (`0.0 IRQ/s` in B)
- `--interval 0 --cpu 0`: `49.29 / 49.68 / 49.89 GB/s` (`0.0 IRQ/s` in B)
- `--interval 100 --cpu 4`: `52.92 / 52.79 / 53.04 GB/s` (`54.0 IRQ/s` in B)
- `--interval 0 --idle-before 2` (unpinned cold-idle start): `51.12 / 54.33 / 53.78 GB/s`
  (`54.21, 54.47, 54.23, 54.41 GB/s`, `0.0 IRQ/s`, ramping from cold idle straight
  to `4224 / 1066 / 100`).

An earlier unpinned run saw a transient `19.59 GB/s` dip in B (and a stock `2 ms`
`--check` smoke run also hit `21.69 GB/s` at `547 MHz` DDR), which did not
reproduce in any of the four controlled/cold-start runs. These runs showed
no repeatable throughput loss with
`polling_interval = 0` for this workload.

## DDR duration counter

`/sys/kernel/debug/qcom_stats/ddr_stats` exists, but all frequency duration
bins were unchanged across A1, B and A2 in the 14:42 test. Four older
saved captures also show ten bins with zero duration. Linux transition
counts changed normally, so these are separate data sources.

The daily tree's `/soc@0/sram@c3f0000` node is `qcom,rpmh-stats` but has
no `qcom,qmp` property. AOSS QMP exists at
`/soc@0/power-management@c300000`. In `drivers/soc/qcom/qcom_stats.c`, a
successful `qmp_get()` enables `{class: ddr, action: freqsync}` before
reading shared DDR duration data. Without the phandle, the request is
skipped. Qualcomm's [kernel change](https://lkml.iu.edu/2506.1/04080.html)
describes the sync requirement on newer SoCs.

The 20 December probe above showed advancing counters with the phandle
in the test DT. That boot also changed polling, so it was not an isolated
DT comparison.

An uninstalled overlay is staged at
`dts/src/x1e80100-book4-edge-14-ddr-stats.dtso`:

```dts
&{/soc@0/sram@c3f0000} {
	qcom,qmp = <&aoss_qmp>;
};
```

It compiled with `dtc -@` and applied offline with `fdtoverlay` to the
local Book4 DTB. Sorted decompilation showed only this added property. It
has not been booted as an overlay. The test kernel included the property
directly in `hamoa.dtsi`.

## Validation and promotion, 21 December

Both remaining `7.3.4-book4p` checks ran on 21 December (14 h 17 min uptime):

- **Check 1A (`0 → 2 → 0 ms` `trans_stat`):** Confirmed `296fc4f59a33`.
  After 14 h 17 min at `0 ms`, switching `0 → 2 ms` started at
  `1 / 0 / 0 ms` (no unobserved gap credited). Over `5.010 s` at `2 ms`
  (`2 s` idle + `1 s` copy + `2 s` idle), `trans_stat` recorded
  `5009 / 5010 / 5011 ms` across `101 / 39 / 23` transitions
  (`430.7` CPUCP mailbox IRQ/s). Switching `2 → 0 ms` flushed
  `2 / 1 / 0 ms` and held exact `0 ms`, `0` transitions and `0` mailbox
  IRQs across `10 s` paused (including a `56.87 GB/s` `1 s` copy) and all
  `45 s` of Check 1B. (Check 1A's `2 ms` copy dipped to `23.26 GB/s` and
  Check 1B's unpinned `0 ms` copy to `21.42 GB/s`, matching the earlier
  transient dips seen at both intervals; the pinned CPU4 copy below hit
  `57.32 GB/s`.)
- **Check 1B (`qcom_stats/ddr_stats` and awake `4224 MHz` DDR floor):**
  Over `30.000 s` quiet idle (`CPU 1.15%`, `GPU 19.97%`, `0` mailbox IRQs)
  and `10.005 s` load, `ddr_stats` stayed `100.00%` at `4224 MHz` (`CP 10`,
  `0` transitions; `0xd0` LPM `100%`, `19.203 MHz` implied XO clock).
  `/sys/kernel/debug/interconnect/interconnect_summary` showed `icc-hold`
  (`tag 3`, `peak 2,147,483,647`) on `ebi` (`MC0`/DDR + `ACV`), `qns_llcc`
  (`SH0`), `qns_gemnoc_sf` (`SN0`), `qnm_aggre1_noc` (`SN2`) and
  `qhs_ufs_mem_cfg` (`CN0`). A reversible live A1/B/A2 check reloading
  `icc_hold` with `index=1` (`cpu-ufs` + 5 UFS clocks, releasing
  `ufs-ddr`) cleared `icc-hold` from `ebi` and `qns_llcc` (peak fell to
  `16,500,000` kB/s), yet `ddr_stats` still stayed `100.00%` `4224 MHz`
  (`0` transitions) over `30.334 s` quiet (`CPU 0.90%`, `GPU 19.28%`, `0`
  mailbox IRQs) with no wattage drop (`A1 med 5.071 W`, `B med 5.647 W`,
  `A2 med 5.049 W` at 22% brightness, VNC active). A `10 s` CPU4-pinned
  copy hit `57.32 GB/s` (`4012 MHz` CPU4, `ddr 4224 / llcc 1066 /
  ddr-qos 100`, `0` mailbox IRQs). Original 2-path `icc_hold` was restored.
  The remaining `4224 MHz` awake DDR floor (`icc_hold`'s `SH1`/`CN0`
  `INT_MAX` vs GPU/other RPMh client) is tracked as a separate follow-up.
- **Promotion:** Fast-forwarded `book4/7.3` to `4cc0784c85b8` (bringing in
  `296fc4f59a33`, `5e294c54eae0` and `4cc0784c85b8`), packaged
  `linux-book4 7.3.4-9` + `linux-book4-headers 7.3.4-9`, and synced
  `/var/lib/book4-repo`.

### Awake `4224 MHz` DDR floor root causes and fixes, 21 December

Booted on `7.3.4-book4 #9` (`0 ms` polling, `0` CPUCP IRQs),
`book4-ddr-floor-check.sh` isolated both awake DDR floor causes:

1. **`icc_hold` (`SH1` + `MC0` `INT_MAX`):** `cmd-db` showed `SH0` (LLCC)
   and `SH1` (GEM NOC, held by `cpu-ufs` even under `index=1`) share
   VCD `1`, pulling `MC0` (DDR) to `4224 MHz`. Unloading `icc_hold` for
   `15 s` while awake dropped `4224 MHz` from `100.00%` to `4.89%` and
   scaled across 8 bins (`768–4224 MHz`, `0` CPUCP IRQs). Added
   `suspend_only=1` (`PM_SUSPEND_PREPARE`/`PM_POST_SUSPEND` notifier) to
   `tools/power/icc-hold/icc_hold.c` and verified with a 2-min battery
   lid nap (`raised 2 path(s)` → `1.080 s` resume → `released 2 path(s)`,
   `~99.2%` CXSD/DDR, `2` CX / `1` APSS, `book4-resume-check: ok`, all
   14 `icc-hold` entries `0/0` after wake). Wired `suspend_only=1` (with
   fallback) into `userspace/standby/book4-el2-sleep` and
   `install/el2/sleep-setup.sh`.
2. **`3d00000.gpu` stale APSS boot vote (`a6xx_gmu.c`):** Even with
   `icc_hold` unloaded and `GPU cur_freq = 300 MHz`, `3d00000.gpu` held
   `peak = 8,171,875` kB/s (`2092 MHz` DDR for `87.07%` of the window,
   GPU `97.05%` active). In `a6xx_gmu_resume()`, `a6xx_gmu_set_initial_bw()`
   places an APSS OPP vote via `dev_pm_opp_set_opp()`, then
   `a6xx_gmu_set_initial_freq()` delegates bandwidth voting to GMU HFI
   (`bw_index != 0` on X1-85 `SH0`/`MC0`/`ACV`) and skips updating or
   clearing the APSS vote until runtime suspend. Committed `b87206c789c2`
   on `book4/7.3` to call `dev_pm_opp_set_opp(&gpu->pdev->dev, NULL)`
   once GMU HFI takes over (and in `disable_irq:`), packaged
   `linux-book4 7.3.4-10` + `linux-book4-headers 7.3.4-10` + `book4-edge`,
   and synced `/var/lib/book4-repo`.

## Remaining checks

The three `book4/7.3-memlat` commits are merged on `book4/7.3` at
`4cc0784c85b8`, and the `a6xx_gmu.c` stale boot-vote fix is at
`b87206c789c2`:

- `296fc4f59a33` pauses remote devfreq accounting at zero and resamples
  on restart to avoid crediting the unobserved gap to a stale vote.
- `5e294c54eae0` starts SCMI memlat with periodic host polling off.
- `4cc0784c85b8` links RPMh stats to AOSS QMP.
- `b87206c789c2` drops the temporary GPU APSS boot bandwidth vote once
  GMU HFI takes over.

Open follow-ups:
- **Verified post-reboot on `7.3.4-book4 #10` (21 December):** `icc_hold`
  loaded `holding 2 paths (tag 3) [suspend-only]` + `holding 5 clocks`,
  `ddr`/`llcc`/`ddr-qos` stayed at `0 ms` (`0` CPUCP mailbox IRQs), and
  with `GPU runtime_status=active, cur_freq=300 MHz`, `interconnect_summary`
  showed both `icc-hold` and `3d00000.gpu` at `avg=0 peak=0` on `ebi` and
  `qns_llcc`. First-minute 20 s awake `qcom_stats/ddr_stats` sample
  (`CPU 1.44%`, `GPU 7.16%`, `29%` brightness, `0` mailbox IRQs) spent
  **`85.20%` at `768 MHz`**, `0.42%` at `1555 MHz`, `1.79%` at `1708 MHz`,
  `2.51%` at `2092 MHz`, `2.12%` at `2736 MHz`, `0.01%` at `3187 MHz`,
  `0.48%` at `3686 MHz`, and `7.48%` at `4224 MHz`; battery `mean 5.868 W`,
  `med 5.113 W`, `min 4.000 W` (`max 9.662 W` boot-minute spike).
  Remaining `768 MHz` floor is `a600000.usb`/`a800000.usb` (`peak 2,500,000`,
  `power/control=on`). Upstream `drm/msm` `msm-next` already carries the
  main boot BW cleanup (`0989920b`, making `b87206c789c2` a `7.3.4`
  backport); narrowed the submission to the missing `disable_irq:`
  error-unwind cleanup and sent `[PATCH] drm/msm/a6xx: clear initial
  bandwidth vote on GMU resume failure` via `git send-email`
  (`<20261221111526.12324-1-nicola084@gmail.com>`,
  `docs/upstream-drafts/2026-12-a6xx-gmu-initial-bw.patch`).
- Repeat a settled quiet awake wattage sample once desired, and consider
  investigating `a600000.usb`/`a800000.usb` runtime PM (`768 → 547 MHz`).
- The existing `memlat-test.py --quick --ddr-stats` requires a 2 ms
  starting point and restores 2 ms, so it cannot run directly on the
  0 ms default. Use `--probe-ddr` alone for a read-only counter check.

## Repository history

Investigation commits `bc38336` through `6e7a0c0` and the subsequent
loaded scaling verification (`--idle-before` and results) were pushed to
`origin/main` on 18 December 2026.
