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
reproduce in any of the four controlled/cold-start runs. CPUCP autonomous
scaling is confirmed performance-neutral with `polling_interval = 0`.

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

1. Keep the default intact on the running kernel (`2 ms` verified) until
   tonight's unmodified radios-off overnight baseline completes.
2. ~~Run `python3 tools/power/memlat-load-check.py`~~: **done (18 Dec)** —
   `0 ms` scaled cleanly from cold idle to `4224 / 1066 / 100` (`53.63–54.33 GB/s`,
   `0.0 IRQ/s`), clearing `book4/7.3-memlat` for reversible Limine boot testing.
3. Three upstream-style kernel/DT patches are drafted and compile-tested on
   `~/src/linux-book4` branch `book4/7.3-memlat` (leaving `book4/7.3`
   untouched):
   - `drivers/devfreq/devfreq.c`: pause `trans_stat` accounting when
     `TRACK_REMOTE` polling is `0` and resample/reset `last_update` on `0 -> >0`.
   - `drivers/devfreq/scmi-qcom-memlat-devfreq.c`: default `polling_ms = 0`
     (opt-in via `polling_interval`, `cur_freq` stays live on demand).
   - `arch/arm64/boot/dts/qcom/hamoa.dtsi`: add `qcom,qmp = <&aoss_qmp>;` on
     `sram@c3f0000` (matching `sc8280xp`–`sm8750` DTSIs).
4. After tonight's radios-off sleep, test `book4/7.3-memlat` in a separate
   reversible Limine boot entry: run `memlat-test.py --probe-ddr` to verify
   live `ddr_stats` ticks, run `--quick --ddr-stats` with polling on vs `0`,
   and verify loaded benchmarks + `trans_stat` toggle behavior.

## Repository history

Investigation commits `bc38336` through `6e7a0c0` and the subsequent
loaded scaling verification (`--idle-before` and results) were pushed to
`origin/main` on 18 December 2026.
