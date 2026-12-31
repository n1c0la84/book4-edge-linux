# qualcomm/fastrpc issue — CDSP fatal error `sleep_statsi.c:537`

- **URL:** https://github.com/qualcomm/fastrpc/issues/461
- **Date:** 2026-12-31
- **Title:** `X1E80100: CDSP fatal error (sleep_statsi.c:537) when opening an unsigned PD session after idle or s2idle`

---

### Environment
- **Hardware:** Samsung Galaxy Book4 Edge 14" (`NP940XMA`, Snapdragon X Elite `X1E80100`), booted at EL2 (attach-only `qcom_q6v5_pas` for ADSP/CDSP)
- **CDSP firmware:** `CDSP.HT.2.9.c1-00078-HAMOA-1` with matching user-PD shells (`fastrpc_shell_unsigned_3`, etc.)
- **Kernel:** Linux `7.3.4` (mainline-based, with `dspsignal` ported to `drivers/misc/fastrpc.c`)
- **Userspace:** `qualcomm/fastrpc` `v1.0.9` (`89508ea`) with the `dspsignal` + Queue Monitor (`create_queue2` / `queue_monitor`) patches discussed in #377
- **Client:** `llama.cpp` `b11874` (`ggml-hexagon`, `--device HTP0`, `Llama-3.2-1B-Instruct-Q4_0.gguf`)

### Problem description
On a **fresh boot** (within ~1–2 minutes of boot, before long idle or system suspend), `HTP0` inference works cleanly:
- `DSPRPC_GET_DSP_INFO` reports `attribute 130 = 1` (`DSPSIGNAL_DSP_SUPPORT`) and `attribute 259 = 1` (`DSPSIGNAL_DRIVER_SUPPORT`).
- Unsigned PD creation, `dspqueue_rpc_create_queue2`, Queue 0 import, and `llama-completion --device HTP0` all succeed (`~137 tok/s` prompt / `~47 tok/s` eval, exit `0`, `remoteproc1` remains `attached`).

However, after the machine has been **idle (~10–20 minutes)** or after an **`s2idle` cycle** (where CDSP enters deep sleep, `cxsd 98–100%`), waking the CDSP via FastRPC triggers an immediate CDSP firmware panic at **`sleep_statsi.c:537`**:

```text
Dec 31 11:20:07 book4-edge kernel: qcom_q6v5_pas 32300000.remoteproc: fatal error received: sleep_statsi.c:537:
Dec 31 11:20:07 book4-edge kernel: remoteproc remoteproc1: crash detected in cdsp: type fatal error
Dec 31 11:20:07 book4-edge kernel: remoteproc remoteproc1: handling crash #1 in cdsp
Dec 31 11:20:38 book4-edge kernel:  32300000.remoteproc:glink-edge: intent request timed out
```

Userspace log (`llama-completion --device HTP0`):
```text
0.00.006.298 I llama_completion: llama backend init
0.00.006.302 I llama_completion: load the model and apply lora adapter, if any
0.10.426.589 E ggml-hex: HTP0 failed to open session : uri file:///libggml-htp-v73.so?htp_iface_skel_handle_invoke&_modver=1.0&_dom=cdsp&_session=0 error 0x80000580
0.10.443.108 E llama_model_load: error loading model: ggml-hex: failed to open session (see log for details)
0.30.907.106 E ggml-hex: HTP0 failed to open session : uri file:///libggml-htp-v73.so?htp_iface_skel_handle_invoke&_modver=1.0&_dom=cdsp&_session=0 error 0xffffffff
```

In today's repro (uptime ~10 min, including one 3-minute `s2idle` nap), `DSPRPC_GET_DSP_INFO` for attributes 130 and 259 succeeded first, and then `FASTRPC_IOCTL_INIT_CREATE` / session open hit `sleep_statsi.c:537`. In an earlier run after ~19 minutes of idle (no `s2idle` at all), the very first capability probe hit `sleep_statsi.c:537` directly.

Because `remoteproc1` is attach-only at EL2, the CDSP stays `crashed` until a full reboot (and breaks subsequent `s2idle` deep sleep until reboot).

### Questions
1. What condition triggers the `sleep_statsi.c:537` fatal error in `CDSP.HT.2.9.c1-00078-HAMOA-1` when waking from idle/`s2idle`?
2. Is Linux (`drivers/misc/fastrpc.c`, `qcom_q6v5_pas`, or userspace `fastrpc`/`cdsprpcd`) missing a wakeup latency / QoS vote, power-domain/clock handshake, or sleep-state notification that Windows performs before/during CDSP wakeup?
3. Is there any kernel or userspace workaround to avoid hitting `sleep_statsi.c:537` after idle or `s2idle`?
