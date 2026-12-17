# Qualcomm memory polling investigation handoff

Updated 17 December 2026. Scope is Linux power diagnostics and Qualcomm
X1E80100/Hamoa memlat behavior on the Samsung Galaxy Book4 Edge 14-inch.

## Machine and scope

- Running kernel: `7.3.4-book4`, source `~/src/linux-book4`, commit
  `88130f540f67`. Installed config matches the source config and has
  `CONFIG_HZ=1000`.
- Device-tree compatible: `samsung,galaxy-book4-edge-14`,
  `samsung,galaxy-book4-edge`, `qcom,x1e80100`.
- SCMI memlat and the `remote` devfreq governor are loaded modules. Memory
  devices `ddr`, `llcc` and `ddr-qos` each use `remote`, a deferrable timer
  and a 2 ms interval.
- Experiments temporarily changed all three host readback intervals to
  100 ms. Firmware setup and its 4 ms CPUCP sample period stayed unchanged.
  The A/B/A script restored all intervals to 2 ms after each completed run.
- Evidence and tools are in `docs/power.md` and `tools/power/`.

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
| 14:03 quick | 440.56 / 62.00 / 468.56 | 1.47 / 3.05 / 1.59 | 2.43 / 6.04 / 2.57 | 33.01 / 48.42 / 33.01 |
| 14:10 five-minute | 446.12 / 60.69 / 429.33 | 1.52 / 3.35 / 1.63 | 2.47 / 6.61 / 2.78 | 33.09 / 48.12 / 34.79 |
| 14:42 quick + DDR stats | 446.23 / 61.32 / 428.89 | 1.43 / 3.17 / 1.65 | 2.48 / 7.09 / 2.85 | 27.81 / 45.15 / 32.86 |

Linux sampled transition rates in the 14:42 run were:

| Bus | A1/s | B/s | A2/s |
|---|---:|---:|---:|
| DDR | 20.74 | 3.80 | 19.64 |
| LLCC | 5.93 | 1.24 | 6.71 |
| DDR-QoS | 2.47 | 0.47 | 2.53 |

Across three runs, mailbox IRQs fell about 86%, CPU0 retention roughly
doubled, and cluster idle residency increased. These changes reversed in
A2. This is strong evidence that host polling contributes to CPU activity
and short idle intervals under the tested workload.

The single longer run measured A1 at 5.424 W and B at 5.204 W, both at 24%
brightness. A2 measured 5.456 W, but brightness changed from 24 to 21%
during that phase. GPU runtime-active time also fell during B and A2. The
0.220 W (4.1%) A1-to-B difference is preliminary. No matched watt result
has established energy savings.

## DDR duration counter

`/sys/kernel/debug/qcom_stats/ddr_stats` exists, but all frequency duration
bins were unchanged across A1, B and A2 in the 14:42 test. Four older
saved captures also show ten bins with zero duration. Linux transition
counts changed normally, so these are separate data sources.

The running tree's `/soc@0/sram@c3f0000` node is `qcom,rpmh-stats` but has
no `qcom,qmp` property. AOSS QMP exists at
`/soc@0/power-management@c300000`. In `drivers/soc/qcom/qcom_stats.c`, a
successful `qmp_get()` enables `{class: ddr, action: freqsync}` before
reading shared DDR duration data. Without the phandle, the request is
skipped. Qualcomm's [kernel change](https://lkml.iu.edu/2506.1/04080.html)
describes the sync requirement on newer SoCs.

The missing link is a plausible explanation, not a confirmed cause. The
user has not run `python3 tools/power/memlat-test.py --probe-ddr`, which
reads the file twice over three seconds without changing polling.

An uninstalled overlay is staged at
`dts/src/x1e80100-book4-edge-14-ddr-stats.dtso`:

```dts
&{/soc@0/sram@c3f0000} {
	qcom,qmp = <&aoss_qmp>;
};
```

It compiled with `dtc -@` and applied offline with `fdtoverlay` to the
local Book4 DTB. Sorted decompilation showed only this added property. It
has not been booted. Keep it out of the default boot chain. If testing,
use a separate reversible boot and run `--probe-ddr` before repeating the
A/B/A counter test. Preserve the overnight baseline.

## Accounting risk

Setting `polling_interval` to zero cancels delayed work without setting the
devfreq `stop_polling` state. Later accounting may credit an unobserved
gap to the last cached vote. A fresh `cur_freq` read cannot reconstruct
history. Zero polling has not been tested.

At 100 ms, Linux can sample at most about ten times per second per bus.
Short votes can be missed from `trans_stat` and transition traces. Keep the
2 ms default until a kernel design addresses accounting gaps, consumers,
suspend/resume and teardown.

## Roadmap

1. Keep the default intact. All three live intervals were verified at 2 ms
   after each completed user run.
2. Check DDR durations with `python3 tools/power/memlat-test.py --probe-ddr`
   from a normal terminal. If they advance, rerun the residency experiment.
   If they remain stationary, test the staged QMP overlay
   (`dts/src/x1e80100-book4-edge-14-ddr-stats.dtso`) in a separate boot
   after the unmodified overnight baseline. (Upstream `sc8280xp`–`sm8750`
   DTSIs already carry `qcom,qmp = <&aoss_qmp>` on `sram@c3f0000`.)
3. Charge above 50% and test `2 / 0 / 2 ms` quickly with
   `python3 tools/power/memlat-test.py --quick --interval 0`, then repeat
   the 19-minute watt test at `100 ms` and `0 ms` with
   `--pause-autobrightness` (or `book4-autobrightness.service` stopped),
   stable lighting, browser content and GPU activity. Compare per-minute
   values as well as mean and median.
4. Check loaded performance at 2 ms, 100 ms and 0 ms, including memory
   bandwidth, latency, video playback, responsiveness and memory-bound
   workloads.
5. Design a kernel solution. Source inspection of `qcom-generic-ext.c` and
   `qcom_generic.rst` confirms the protocol has only `SET_PARAM`, `GET_PARAM`,
   `START_ACTIVITY` and `STOP_ACTIVITY` (no event-driven SCMI notifications).
   With no active passive-governor or DTPM/cooling consumer, prefer making
   periodic polling opt-in (`polling_ms = 0` by default in
   `scmi-qcom-memlat-devfreq.c`) plus fixing `devfreq.c` so `polling_ms == 0`
   skips `devfreq_update_status()` in `trans_stat_show()` and resamples
   `get_cur_freq()` / resets `stats.last_update` on `0 -> >0` transitions,
   preserving on-demand `cur_freq`, `trans_stat`, notifiers, traces and resume.
6. Build and benchmark changes separately with a fallback boot entry.
   Consider a default change only after repeatable power savings and
   acceptable performance. Prefer an upstream-compatible patch.

## Repository history

Investigation commits `bc38336` through `1467a31` and the subsequent
`--interval` / `--pause-autobrightness` tool update were pushed to
`origin/main` on 17 December 2026.
