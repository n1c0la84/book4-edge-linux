# Ambient light sensor

The Galaxy Book4 Edge 14" has a Vishay VEML3328 colour/light sensor. Linux
can't reach it directly: it hangs off the ADSP's **Qualcomm Sensor Core
(SSC)**, the sensor hub that runs in the audio DSP's firmware. Windows drives
it through Qualcomm's sensor drivers. The approach here is Rafael Meneses' for
the 16" (github.com/rafaelmnz/SB4-Edge-Linux, `overlay/sensors`,
`build-ssc.sh`), adapted to the 14" and to Arch.

## The chain

1. **Sensor config and registry** (local only, from this laptop's Windows, in
   `book4-edge-firmware`, under `/usr/share/book4/sensors/`):
   - `config/`: the JSON files of the `qcsensorsconfigcrd8380` driver package,
     including the 14"'s own `8380_ss_nx14_veml3328_0.json` (the 16" has
     `nx16`), and `json.lst`;
   - `sns_reg_config`: which files the firmware reads (it names
     `/sys/devices/soc0/*`, `/vendor/etc/sensors/config`,
     `/persist/sensors/registry/registry`);
   - `socinfo/`: the six SoC values Windows gives it (`soc_id` 555, `CRD`,
     `revision` 3.1, ...);
   - `registry/`: the registry Windows' sensor stack generated from the
     config (`System32/drivers/DriverData/Qualcomm/fastRPC/persist/sensors/registry`).
   Picked by checksum (`packages/book4-edge-firmware/sha256sums.txt`) by
   `install/arch/firmware-stage.sh`.
2. **`book4-sensors-setup`** (`book4-sensors` package) copies them into
   `/var/lib/book4/vendor` (linked as `/vendor`), rewrites `sns_reg_config`'s
   paths, sets the config files' mtime to Windows' (`1719257058`; the
   registry records it, and a mismatch makes the firmware rebuild the
   registry at every start), and seeds the writable registry once.
3. **`adsprpcd sensorspd adsp`** (`fastrpc` package, `book4-sensors.service`)
   serves those files to the ADSP's sensors domain. The firmware writes to the
   registry and asserts (taking the ADSP down) if it can't.
4. **`libssc`** reads the sensor over QRTR. The VEML3328 is published with
   data type `color`, not `ambient_light`, so `libssc-book4` carries Rafael's
   `LIBSSC_LIGHT_DATA_TYPE` override (`color`, set in the iio-sensor-proxy
   drop-in).
5. **`iio-sensor-proxy`** 3.9 with SSC support (`iio-sensor-proxy-book4`, plus
   Rafael's client-vanished crash fix) publishes the light level on D-Bus
   (`net.hadess.SensorProxy`); `monitor-sensor` shows it. The udev rule
   `81-book4-ssc-light.rules` marks `/dev/fastrpc-adsp` as an SSC light
   sensor and starts it.
6. **Automatic brightness**: `book4-autobrightness` (below) drives the panel
   backlight from `iio-sensor-proxy` (screen done 25 Nov; automatic keyboard
   backlight is optional / not yet added).

## Safety

- At EL2 a crashed ADSP stays down until reboot (no PAS restart), and with it
  sound. The chain was tested at EL1 and then at EL2 (25 Nov 2026: ~91-112
  lux, 0 covered, jump with a torch, ADSP attached, audio unaffected), so the
  `/dev/kvm` guard is gone: it runs at both.
- `fastrpc` ships no udev rules or units: upstream's start `cdsprpcd` by
  themselves, which crashed the CDSP on other X1E laptops.
- `book4-sensors.service` and `iio-sensor-proxy` are started automatically by
  udev at boot; `book4-autobrightness` is not enabled on install.

## Installing and verifying

    bash install/arch/firmware-stage.sh && (cd packages/book4-edge-firmware && makepkg -f)
    bash install/arch/book4-repo.sh add book4-edge-firmware
    sudo pacman -Syu && sudo pacman -S book4-sensors
    # After a reboot (EL2 or EL1; udev starts the services automatically):
    journalctl -u book4-sensors -b; journalctl -k -b | grep -i -E "adsp|remoteproc"
    LIBSSC_LIGHT_DATA_TYPE=color ssccli --sensor light
    monitor-sensor --light

## Automatic brightness

`book4-autobrightness` (user service, in book4-sensors, not enabled on
install) claims the light sensor on iio-sensor-proxy and sets the panel
backlight (`dp_aux_backlight`) through logind's `Session.SetBrightness`, so it
needs neither root nor the video group.

- Curve: lux to percent, interpolated on log10(lux + 1): 0 lux 5 %, 10 lux
  20 %, 100 lux 38 %, 1000 lux 70 %, 10000 lux 100 %. Readings are smoothed
  (factor 0.3 per sample) and differences under 3 % are left alone; moves go
  in 1 % steps every 40 ms (under a second for 20 %).
- A brightness set by hand (keys, OSD, brightnessctl) is kept: the difference
  to the curve becomes an offset (saved in
  `~/.local/state/book4-autobrightness/offset`, limited to +-60 %). The
  backlight is checked every second, since iio-sensor-proxy signals only a
  changed value.
- Nothing is written while the panel is off (Hyprland DPMS, lock).

    systemctl --user enable --now book4-autobrightness     # on
    systemctl --user disable --now book4-autobrightness    # off
    journalctl --user -u book4-autobrightness              # what it did

## Testing the sleep cadence

On 25 November the normal EL2 sleep logs changed from one CX collapse per
sleep to roughly one per second, even when APSS stayed down and CX residency
exceeded 99%. Automatic brightness began that morning. The Python backlight
timer is frozen during sleep. Its existing sensor request could outlive it.

The installed binaries match the local build IDs for iio-sensor-proxy 3.9
and libssc 0.4.4. The original brightness client kept its claim when the panel went
off. In the proxy, `client_vanished_cb` releases it on disconnect and
`client_release` disables polling when the last client leaves. The SSC light
driver then calls `ssc_sensor_light_close_sync` and libssc sends
`SSC_MSG_REQUEST_DISABLE_REPORT`. While subscribed, `ssc_client_send` sets
`SSC_PROCESSOR_APSS` and `SSC_SUSPEND_MODE_WAKEUP`. Firmware behavior during
suspend is still unknown.

From the repo root, on the laptop, as the desktop user:

    python3 tools/power/sensor-cadence.py             # read-only, 20 s awake
    python3 tools/power/sensor-cadence.py --compare   # three lid sleeps on battery

Save work, unplug while awake and wait for the battery to report Discharging.
Stay on battery for all three trials. Keep radios and peripherals unchanged,
pause audio and close other sensor clients. On this setup logind ignores lid
close on AC. An open-lid suspend on AC woke immediately on the lid IRQ on
16 December. Use the normal battery lid-close path instead. The tool checks
power before sampling and before each lid prompt. It never requests suspend.
Close the lid when prompted, reopen after 3–5 minutes, then wait for the
delayed report before continuing. The tool stops the user brightness service
for B and starts it again on wake or interruption.
If the terminal is forcibly killed during B, recover with
`systemctl --user start book4-autobrightness.service`. Leave the DSPs, system
sensor services, UFS clock holds and AOSD setting alone.

Look for a drop in periodic awake GLINK traffic and CX entries per collapsed
second in B, with both returning in A2. GLINK is shared with other ADSP
clients. Another light client can keep the sensor running. Check the three
`journalctl -b -t book4-sleep` reports for comparable CX and DDR residency.
Exclude missing or failed collapses. The CSV truncates elapsed minutes, so
the tool divides entries by CX ticks converted at 19.2 MHz. A short test
can identify a cadence change. Establish any energy saving separately with
long matched battery-only sleeps.

### Battery A/B/A result, 16 December 2026

Stopping `book4-autobrightness` for one sleep removed the once-per-second
CX activity. Restarting it brought the pattern back. All three trials used
`7.3.4-book4`, `el2-sleep`, Wi-Fi and Bluetooth on, and lid wake (IRQ 133).
The user journal confirms the stop at 17:35:44, restart at 17:39:29 and
successful light claim at 17:39:30. Times are local.

| Start | Brightness service | Awake GLINK IRQs in 20 s | CX entries | APSS entries | CX residency | DDR residency |
|---|---|---:|---:|---:|---:|---:|
| 17:31:18 | A1 on | 25 | 190 | 10 | 98.0% | 98.1% |
| 17:36:12 | B off | 0 | 1 | 1 | 98.4% | 98.4% |
| 17:41:41 | A2 on | 24 | 192 | 9 | 98.1% | 98.2% |

B had one initial CX entry with no repeat in 193.8 seconds of collapse.
The APSS counts and single kernel resume per trial distinguish these
transitions from full system wakes. Both USB-C PHY warnings and the PCIe
L2 timeout occurred in all three trials. Fingerprint USB error -22 occurred
in both A trials only, but the 15 December 18:57 sleep had 47,269 CX entries
without that error. The sensor subscription is the leading mechanism.
This test stopped the whole client and did not trace firmware.

The three short charge estimates were negative after the logger's awake
correction. Discard them. The test establishes neither a wattage saving nor
a cause for the separate zero-residency failures.

### Suspend-aware brightness (17 December 2026)

The client subscribes to logind's `PrepareForSleep` and holds a sleep delay
inhibitor while awake. On sleep it stops any brightness ramp, ignores
sensor notifications and sends `ReleaseLight` from the same D-Bus client
that claimed the sensor. It closes the inhibitor even on a timeout (1.5 s
for release). Other clients can still hold their own claims. An ordinary
screen lock or DPMS off leaves the subscription alone.

On resume or cancelled suspend the client renews the inhibitor and claims
the sensor again. Transient claim errors retry after ten seconds. The
first post-resume brightness reading initializes the backlight baseline
without learning an offset from a firmware reset. If logind denies the
inhibitor, the service logs a warning and still handles the sleep signal.

Run the offline tests with `python3 -B -m unittest discover -s userspace/sensors`.
After upgrading the package, restart the running user service with
`systemctl --user restart book4-autobrightness`. Verify with a normal
3–5 minute lid sleep on battery, leaving automatic brightness enabled:

    journalctl --user -b -u book4-autobrightness -n 12 -o cat --no-pager
    journalctl -b -t book4-sleep -n 1 -o cat --no-pager

Wait about a minute after opening the lid for the new sleep report.
Expect a release before suspend and a claim after wake with the same
offset. Check that the panel responds to changes in light. Look for one
or a few CX entries with high CX/DDR residency, and normal periodic
GLINK activity while awake. The original A/B/A should now have similar
sleep counts in all three trials. Compare long matched battery sleeps
before estimating energy savings.

First live check (17 December, r745.375343f-1): the client released at
09:19:59, s2idle ran 09:20:00–09:23:10, and the same process claimed again
at 09:23:12 with its −16% offset. Wi-Fi and Bluetooth stayed enabled.
CX and DDR both reached 98.7% residency, with 2 CX entries in 187.4 s
of collapse and 1 APSS entry. Awake GLINK activity resumed (5/5 intervals
near 1 s). The 7.61 W estimate came from just 0.40 Wh over 190 s. Charge
readings around the test crossed from 97% to 96% and the logger applies
an estimated awake correction. Exclude this short run from energy comparisons.
