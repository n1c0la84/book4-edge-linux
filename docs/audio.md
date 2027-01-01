# Audio

> **Current state (26 November 2026):** All four speakers (2 woofers + 2
> tweeters; `swr0` = left, `swr3` = right, corrected 17 Nov on `book4/7.3`)
> and both DMICs work via `book4-edge` (system-wide UCM + PipeWire drop-ins:
> `book4-speakers.conf`, `book4-mic-ns.conf` WebRTC noise suppression,
> `book4-clock.conf` + `api.alsa.htimestamp = true` + `rtkit` fixing PipeWire
> resyncs on 25 Nov). Topology alias is shipped by `book4-edge-firmware`.
> Sporadic SoundWire clashes after resume remain open ([TODO.md](TODO.md),
> `docs/upstream-drafts/2026-11-soundwire-clash.txt`). The sections below are
> the bring-up history from October 2026.

With the Anatase device tree the sound card is named
`X1E80100-GalaxyBook4Edge`, and the speakers are two WSA883x amplifiers
(`SpkrLeft`, `SpkrRight`), one on each WSA macro, plus a WCD938x headset codec
and two DMICs.

Two things are missing from stock Fedora:

1. **Topology.** The kernel loads `qcom/x1e80100/<card name>-tplg.bin`, and no
   `X1E80100-GalaxyBook4Edge-tplg.bin` is shipped, so the card fails with
   `-ENOENT`. The card's DAI links (WCD playback/capture, WSA playback, VA
   capture, same back-end ids) match the CRD's exactly, so we alias it:

       /usr/lib/firmware/updates/qcom/x1e80100/X1E80100-GalaxyBook4Edge-tplg.bin.xz
           -> ../../../qcom/x1e80100/X1E80100-CRD-tplg.bin.xz

2. **UCM profile.** UCM looks up `conf.d/x1e80100/<card long name>.conf`, where
   the long name is built from DMI (here
   `SAMSUNGELECTRONICSCO.LTD.-GalaxyBook4Edge-2.1-NP940XMA_KB1IT`). Our profile,
   [`userspace/audio/ucm2`](../userspace/audio/ucm2), is the X1E80100 CRD
   profile with the WSA883x two-speaker sequences and the WSA883x `Speakers`
   volume remap.

The speaker PCM is **four-channel** (the CRD topology drives four speakers):
channel 1 is the left speaker, channel 2 the right, 3 and 4 are silent. Stereo
content plays correctly. Declaring it as two channels makes PipeWire drop the
whole profile (`snd_pcm_hw_params_set_channels(2) failed`).

Internal microphones: two DMICs on DMIC0/DMIC1 (DMIC2/3 are silent; the
`dmic23` pin group is configured but nothing answers there). The stock
sequences set `VA_DEC0/1 Volume` to 100 (+16 dB), which leaves speech around
-34 dBFS. At 120 (+36 dB) normal speech reached about -14 dBFS but louder
speech clipped (407 samples in 5 s) and sounded distorted, so the profile uses
114 (+30 dB): normal speech around -20 dBFS with headroom. The enable sequences are inlined because an
`EnableSequence` placed after an `Include` of the stock one does not override
it.

Each speaker bus also enumerates a second WSA883x (part `0x0202`) at
SoundWire address 1 that no device tree describes (checked 5 October:
`sdw:1:0:0217:0202:00:1` and `sdw:4:0:0217:0202:00:1`, no driver bound).
Samsung lists **2 × 4 W woofers + 2 × 2.7 W tweeters**, behind one long slit
at each end of the base.

## Four speakers (5 October)

**Measured again, 17 November (omarchy#15860: hegjon's tree has both
tweeters on one bus):** `tools/experiments/speaker-id-sweep.py` plays a
-20 dBFS tone into one channel of the raw 4-channel sink and measures it with
the internal microphones (Goertzel at the tone; floor ~10 dB at 200 Hz, so
the 150 Hz row is noise). Levels in dB:

| Hz | ch1 FL | ch3 RL | 1-3 | ch2 FR | ch4 RR | 2-4 |
|---|---|---|---|---|---|---|
| 300 | 46.4 | 43.6 | +2.9 | 48.2 | 44.9 | +3.3 |
| 600 | 54.8 | 53.0 | +1.8 | 62.9 | 59.8 | +3.0 |
| 1000 | 60.1 | 57.0 | +3.1 | 65.6 | 62.9 | +2.7 |
| 2000 | 60.3 | 57.3 | +3.0 | 57.4 | 54.4 | +3.0 |
| 4000 | 63.1 | 60.5 | +2.6 | 56.5 | 53.8 | +2.7 |
| 8000 | 61.0 | 57.6 | +3.4 | 48.7 | 47.9 | +0.8 |

The two amplifiers on one bus (1 and 3 = WSA2/swr3, 2 and 4 = WSA/swr0)
give the same spectrum, 3 dB apart, from 300 Hz to 8 kHz; the two buses
differ by a ~20 dB tilt (swr3 brighter). That contradicts "a woofer and a
tweeter on each bus" (the 5 October tone ladder was by ear), and fits either
"one bus woofers, the other tweeters" (hegjon) or two identical drivers per
side with the microphone nearer one side. By ear the owner placed 1 and 3
on the left, 2 and 4 on the right, but could not tell levels apart. Open:
a phone at each end of the base, or the VI-sense impedance per amp.

**Settled with a phone at each slit, 17 November** (Spectroid, phone ~2 cm
from the slit, `speaker-id.sh phone`, 5 s tones at -24 dBFS; peak in dB):

| Phone at | Hz | ch1 (swr3 a2) | ch3 (swr3 a1) | ch2 (swr0 a2) | ch4 (swr0 a1) |
|---|---|---|---|---|---|
| left slit | 1000 | -29 | -31 | -50 | -56 |
| right slit | 1000 | | | -30 | -34 |
| left slit | 300 | -48 | -56 | | |
| right slit | 300 | | | -42 | -49 |

- **Sides:** channels 2 and 4 are 20 dB quieter at the left slit than at
  the right one: each bus is one side (swr3 left, swr0 right), as in our
  tree. Both tweeters on one bus (hegjon) is ruled out.
- **Woofer vs tweeter:** at 1 kHz the two amps of a side are 2-4 dB apart,
  at 300 Hz 7-8 dB, the address-2 amp louder: address 2 has more bass
  (woofer), address 1 less (tweeter). The difference is modest, so the
  "tweeters" still play well down to 300 Hz; a high-pass on them stays
  prudent, at 2 kHz or lower.
- The internal-microphone sweep's tilt between the buses was the
  microphone being nearer the left end.
- Posted with the PA 23 notes for omarchy-pkgs#2968 (birkskyum and
  hegjon): omarchy#15860 discussioncomment-19679162.

**Corrected the same day: swr0 is the LEFT side.** The channel tests above
only show which *channel* plays where; which amplifier a channel reaches
is the routing's business. hegjon's `speaker-amp-id.sh` picks each amp by
bus and address (the other three off with their `DAC Switch`, sink
suspended while switching) and records the internal mics (run with
`SINK=alsa_output.platform-sound.HiFi__Speaker__sink` and the raw mic as
default source; our noise-suppressed source cancels the speakers):

| Amp | 300 Hz | 3 kHz | channel that came through |
|---|---|---|---|
| swr0 addr 1 | -0.9 | 59.2 | 3 RL (+5) |
| swr0 addr 2 | 31.4 | 58.8 | 1 FL (+2) |
| swr3 addr 1 | -2.1 | 65.9 | 4 RR (+11) |
| swr3 addr 2 | 29.9 | 64.3 | 4 RR (+1, unclear) |

Address 2 is the woofer beyond doubt (~30 dB at 300 Hz, the tweeters
nothing). swr0 carries FL and RL, which the phone test placed at the left
slit: swr0 is left, swr3 right, as hegjon found on the NP944XMA and as the
shared dtsi names the woofers. So `dts/patches/0005` (woofers "by side")
swapped correct names into wrong ones, and 0003's tweeter names are on the
wrong sides too. What plays is right (the crossover sends left to channels
1 and 3); only the control names were wrong. The PCM channel table further
down is wrong in its path/amp columns. Fixed on book4/7.3 (555bdfe16f);
the daily 7.2 overlays still carry the old names.

**Confirmed without any routing, 17 November** (`speaker-id.sh amp`: one
amplifier on by its DAC Switch, 1 kHz on all four channels, phone at each
slit; peak dB, left / right): swr3 address 2 woofer -47 / -30 (right),
swr0 address 2 woofer -24 / -46 (left), swr3 address 1 tweeter none / -73
(right), swr0 address 1 tweeter -59 / none (left). swr0 is the left side.

The address-1 amplifiers are the **tweeters**, and Linux used to drive only
the **woofers** (a tone ladder: woofers heard from 300 Hz, tweeters from
600 Hz). The device tree
[`-14-speakers.dts`](../dts/src/x1e80100-samsung-galaxy-book4-edge-14-speakers.dts)
(the first test version) adds them as `SpkrLeft2`/`SpkrRight2` on SoundWire ports `<4 5 6 7>`, fed by
the WSA macros' second output (RX1), exactly as on the CRD. It works; no driver
changes are needed. Install it with `install/speakers-dtb.sh` (test entry).

| PCM channel | Macro path | Amplifier | Speaker |
|---|---|---|---|
| 1 (FL) | WSA2 RX0 | `SpkrLeft` (bus 4, addr 2) | left woofer |
| 2 (FR) | WSA RX0 | `SpkrRight` (bus 1, addr 2) | right woofer |
| 3 (RL) | WSA2 RX1 | `TweeterLeft` (bus 4, addr 1) | left tweeter |
| 4 (RR) | WSA RX1 | `TweeterRight` (bus 1, addr 1) | right tweeter |

Since 10 October ([`dts/patches/0005`](../dts/patches)) all four are named
by side; before, the inherited woofer names were swapped. The default DTB (since 5 Oct) is the camera DTS built on
[`dts/patches/0003`](../dts/patches) (tweeters, woofers routed from SPK1),
which is what went to Anatase. Machine-driver caps: the tweeter prefixes are
in its list; the earlier `SpkrLeft2`/`SpkrRight2` were capped only because
`snd_soc_limit_volume()` writes `platform_max` into the WSA883x driver's
static control template, shared by every instance.

**EL2 / sleep kernel** (28 October). The sleep kernel's DTB
(`/dtb-test/book4-sleep.dtb`, the daily EL2 boot) is built from the Anatase
base without `dts/patches`, so at EL2 only the two woofers played, with
swapped names, and the crossover sent the highs to channels with no
amplifier: quiet and muffled. The fingerprint reader (0004) and the camera
(0001/0002) were missing too. Those patches build on each other and do not
apply to that base, so they are also overlays in `dts/src/`:
`x1e80100-book4-edge-14-{speakers,fingerprint,camera}.dtso` (the camera one
generated from its `.dtso.in` by `tools/kernel/gen-dt-overlays.sh`), checked
property by property against the fork's 14" DTS.
`tools/kernel/apply-sleep-overlays.sh` applies them; `build-sleep-kernel.sh`
uses it, and for an installed sleep kernel `install/el2/sleep-dtb.sh
[nocamera|restore]` redoes the DTB on /boot from the copy as built
(`book4-sleep.dtb.pre-overlays`) and refreshes the EL2 entry. Verified at EL2 the same
day: tweeters attached, fingerprint and camera work, deep sleep unchanged.

Software: the UCM profile switches the tweeters with the woofers when their
controls exist (same profile for both DTBs), sets all four amplifiers' PA
Volume to 23 (+12 dB, see below; the woofers' used to be left to alsactl),
and puts the macros' digital gain at the kernel's cap (81 = -3 dB; test
scripts had left it at 72 = -12 dB, which alsactl kept: "very low volume").
The Speaker device has no hardware mixer element: PipeWire uses software
volume for all four channels. The speaker filter starts with a look-ahead
limiter (`ladspa-swh-plugins`, +9 dB since 28 October, +6 before; peaks held
at -1 dBFS): louder on average, same peaks. A PipeWire filter-chain,
[`pipewire/book4-speakers.conf`](../userspace/audio/pipewire/book4-speakers.conf),
is a WirePlumber *smart filter* on the Speaker sink: woofers get a 120 Hz,
tweeters a 2 kHz 4th-order Linkwitz-Riley high-pass (two Butterworth biquads
each). A WirePlumber rule disables up-mixing on the raw 4-channel sink so
nothing full-range reaches the tweeters by accident. On Fedora,
`install/update-audio.sh` installs all of it; on a running Arch, install the
changed files by hand (`sudo install -m 644 userspace/audio/ucm2/*.conf
/usr/share/alsa/ucm2/Qualcomm/x1e80100/`, the PipeWire/WirePlumber files
under `~/.config`) and restart `wireplumber pipewire pipewire-pulse`.

**Which output to pick** (5 October, Arch/Omarchy). Select the hardware
Speaker sink, labelled **"Speakers"** by the WirePlumber rule; the crossover
is inserted in front of it automatically and its volume is the one to use.
The crossover's own sink ("Speaker crossover (automatic)") and output stream
("Speaker crossover (keep at 100%)") appear in volume panels too; leave both
at 100 % and never pick the crossover as the output. Chosen as the default,
it stayed the default when headphones were plugged in (it is always
"available") and kept sending audio to the switched-off speakers: silence.
WirePlumber falls back through its history of chosen defaults
(`~/.local/state/wireplumber/default-nodes`), so once the crossover has been
picked, select Headphones once with them plugged in and Speakers once
without. Also: the raw sink's volume is software gain only (no mixer
element since the gain is fixed at the kernel caps); a leftover 50 % there
was -18 dB of silent loss.

**USB-C earphones** (5 October, Arch). Digital ones, with their own DAC,
work on either port as a USB sound card (`snd-usb-audio`; tested with an
`AB13X USB Audio` pair); they bypass the speaker crossover. The first time,
select them by hand: WirePlumber does not switch to a new device while the
chosen output is available. After that they are in its history, so it
switches to them when plugged in and back to Speakers when unplugged.
Unplugging during playback pauses the video in Chrome, by design (as on a
phone). Passive USB-C earphones (analog, no DAC; USB-C Audio Accessory
Mode) are not supported: `samsung-emuec` does not route analog audio to the
connector.
Windows does the same fan-out (`MapSpkrStereoChToQuadDevices=1`, a
4-channel `SpeakerInternalChannelMapping`), with its own (unknown) tuning.

Pitfalls met on the way: a quiet 1 kHz test tone is near the bottom of the
tweeters' range and disappears in the amplifiers' hiss when the woofers are
muted, which first looked like "the tweeters' ports carry no audio" (test
with 3 kHz or more). The variant with shared ports
([`-14-speakers-shared.dts`](../dts/src/x1e80100-samsung-galaxy-book4-edge-14-speakers-shared.dts),
both amps on `<1 2 3 7>`) also plays, but sends the woofer's full-range
signal to the tweeter: test only. A filter-chain output port cannot be both
linked inside the graph and a graph output (`use copy`).

## Loudness and speaker feedback (30 October)

**The PA gain.** The kernel capped PA Volume at 6, meant as "0 dB until
Linux has speaker protection". Measured through the amplifiers' own voltage
and current feedback, PA Volume 0..15 is a single flat gain step on these
WSA883x (3 and 6 give identical output), so the cap limited nothing, and
16..23 are clean 1.5 dB steps (current distortion at most 0.04 %): 23 is
+12 dB over the old level, about what the amplifiers deliver in the mode
the Windows driver uses. The daily kernel now caps at 23
([`sleep-backport/0042`](../tools/kernel/sleep-backport)) and the UCM
profile sets 23. With the woofers' 120 Hz high-pass (a laptop woofer
reproduces nothing below that, and below its ~620 Hz resonance the cone
moves more for the same voltage), ten minutes of music at full volume at
23 warmed the voice coils by about 3 °C (woofer) and under 1 °C (tweeter),
against about 120 °C in Samsung's calibration data; no rattling.

**A hidden -31 dB.** The crossover's own input volume ("Speaker crossover
(automatic)") had been saved by WirePlumber at 3 % (30 % in panels), most
likely while the crossover was briefly the default output, and was
restored at every start: a -31 dB stage under the volume slider that no
panel shows as the output. Measured with monitor taps on both sides of the
crossover. It must stay at 100 %
(`~/.local/state/wireplumber/stream-properties`, key
`Speaker crossover (automatic)`).

**VI feedback** (kernel branch `book4/7.2-sleep-spk` in
n1c0la84/linux-book4-edge, test boot "el2-spk"; not in the daily kernel).
The WSA883x voltage/current sense worked on one pair (then labelled right).
Each 32-bit word
is V (low 16 bits) and I (high 16 bits) of one speaker, word 0 the woofer,
word 1 the tweeter. It needed a WSA883x "VI Capture" DAI and source port, a
VI capture link and topology on `WSA_CODEC_DMA_TX_0`, the amplifiers' banked
SoundWire clock divider (`HOST_CLK_DIV2_CTL` = 1 on bank switches, as WSA881x
does; without it the data is a clipped oscillation), the WSA macro's
speaker-protection path init, and the sense-ADC values Windows uses (`ADC_6`
0x0a, `ISENSE2` 0x40). A stepped-sine sweep shows a textbook impedance curve
(woofer: flat ~1.05 to 160 Hz, resonance at ~620 Hz, inductive rise). The
crossover carries two silent pilot tones (18 Hz to the woofers, 19.5 kHz to
the tweeters, amplitude 0 unless a monitor turns them on): the coil
resistance at a fixed pilot frequency, and so the coil temperature, can be
read independently of the music, as Windows' protection does with its pilot.
The monitor tools are private, next to the reverse-engineering notes.
Only one pair was measured. Automatic VI protection remains untested.

Pitfalls: the woofer's voltage sense compresses softly at high output at PA
Volume 3 (-5.7 %, a different state per gain setting), so a resistance read
from loud music is a few percent off; a fixed pilot avoids most of it.
**Never hand the PA gain to the amplifiers' DRE** (dynamic range
enhancement: clearing `DRE_CTL_1` bit 0 after start-up, as Qualcomm's
downstream driver does, or never setting it, as Windows does): on upstream's
configuration the output was heavily distorted, about 12 dB above the
capped level, and one such test ended in a power-level reset of the whole
machine. One SoundWire "Bus clash" (right woofer amplifier) was seen when a
VI capture started during playback at PA 23; it did not recur.

Test scripts: [`tools/audio`](../tools/audio) (`speakers-voices.sh`,
`speakers-check.sh`; the rest are the investigation's raw tests).

Testing a profile without installing it:

    systemctl --user set-environment ALSA_CONFIG_UCM2=/path/to/ucm2-copy
    systemctl --user restart wireplumber pipewire pipewire-pulse
    # WIREPLUMBER_DEBUG=spa.alsa:4 shows why a profile is rejected

## VI port review (1 January 2027)

The [7.3 board DTS](https://github.com/n1c0la84/linux-book4-edge/blob/9698be7ef89c/arch/arm64/boot/dts/qcom/x1e80100-samsung-galaxy-book4-edge-14.dts#L561-L605)
routes **WSA/swr0 left** and **WSA2/swr3 right**, address 2 woofer and
1 tweeter on each. The old `30b37159e937` link already put both macros and
all four VI DAIs on `WSA_CODEC_DMA_TX_0`, with the old tweeter labels.
Playback routing alone cannot identify the physical source of a DMA word.
On a test boot, correlate low-level signals from one amp at a time with
each word, then trace the macro enables, DSP channel map and PCM width
through the topology. Keep the existing gain cap, crossover and limiter.
Leave DRE untouched and pilot amplitudes at zero by default.

On scratch copies of `9698be7ef89c`, ten patches in `93232a18c79c^..c23b7c21cc4f`
applied in order with the two failures skipped. Rework the board DTS
(`30b37159e937`) against the corrected names and adapt `fb24774fc212` to
the current q6apm capture flags. Exclude all later DRE and gain tests.
The undocumented SWR_CONTROL change (`40d3530116f9`) was never isolated
from the bank divider fix. Test the divider without it first.

The [16 December v6 series](https://patchew.org/linux/20261216080323.19893-1-srinivas.kandagatla%40oss.qualcomm.com/)
uses a bidirectional playback link and an SP/SP_VI topology. The DSP
consumes VI internally. [Patch 08](https://lore.kernel.org/linux-sound/20261216080323.19893-9-srinivas.kandagatla@oss.qualcomm.com/)
already covers WSA883x source ports, capture DAI and bank divider.
Compare the local ADC settings, macro path init and 24 kHz raw capture
separately before proposing any changes.

The WSA883x capture DAI was absent in [v7.4](https://github.com/torvalds/linux/blob/v7.4/sound/soc/codecs/wsa883x.c),
[mainline during the 7.5 merge window](https://github.com/torvalds/linux/blob/4282ca8931bb8199f569bb2bb46752b22b6b31f4/sound/soc/codecs/wsa883x.c),
[next-20261229](https://github.com/kernelorg-mirror/linux_kernel_git_next_linux-next/blob/next-20261229/sound/soc/codecs/wsa883x.c),
ASoC for-7.5/for-next and sound for-next. Mainline already has the
[offset2 guard](https://github.com/torvalds/linux/commit/03f82dc5f17577990139a14af7de0e99ad6cb321)
and a default channel map limit of 12, enough for the old ten-codec
link. Daily 7.3 still has a limit of eight and lacks the guard.

## VI test build on 7.3

On 1 January 2027 the separate `book4/7.3-spk` branch reached
`9187d065023f` on daily `9698be7ef89c`. Eight changes from the old test
branch applied directly. Two were adapted for the current capture flags
and 14-inch DTS. The 16-inch DT and shared DTSI are unchanged. This first
test omits the undocumented macro write and the DSP module configuration
patch (the raw capture graph has no protection module). The PA gain path,
volume ceilings, limiter, crossover and silent pilot defaults are unchanged.

[build.sh](../tools/audio/vi/build.sh) uses the prepared test worktree
and the installed `linux-book4-headers 7.3.4-19` for external Kbuild.
It checks the six modules' names, vermagic and dependencies against the
installed copies. [check-dtb.py](../tools/audio/vi/check-dtb.py) reconstructs
the permitted VI changes on a copy of the packaged EL2 tree and compares
the entire sorted result with the newly compiled, EL2-overlaid DTB.
Both checks passed. Deliberately changed GPU status and VI routing failed
the comparison as expected.

The local helper reproduces the current CRD and October TX0 test binaries
byte for byte before appending just the VI graph to the current CRD.
This keeps MultiMedia7 and its display audio route. The new image adds
MultiMedia8, two packed S32_LE words on WSA TX0. A separate boot is
necessary because the DT, modules and topology belong together.

1. As the desktop user run `bash ~/book4-vi.sh check` for a disposable
   fixture, or `bash ~/book4-vi.sh setup` to check the actual daily UKI
   and add a manual **Book4 VI test** entry. The default stays daily.
2. Select the test entry once. Run `bash ~/book4-vi.sh status`. Stop
   if any mount, driver or PCM is missing, or audio behaves abnormally.
3. Select Speakers, unplug headphones, pause other playback, set 20–35%
   and let the sink idle. Run `python3 -I ~/book4-vi-map.py`. The probe
   opens VI before playback, checks the negotiated format and sends four
   faded, channel-specific tags through the crossover. It restores the
   three VI routing switches on exit. No microphone or gain writes.
4. Compare both halves of each word against the left and right tags.
   The archived clean divider measurement used 48 kHz, so start there.
   With a clean result, repeat with `python3 -I ~/book4-vi-map.py 24000`.
   Startup rail hits are reported separately. Stop on steady clipping,
   missing data, a bus clash or a wedge. Do not increase gain or unbind
   SoundWire. Channel tags identify routing. Confirm physical amp identity
   independently before inferring which pair still needs capture.
5. Reboot normally to remove all overrides, then run
   `bash ~/book4-vi.sh undo` to remove the test menu entry and UKI.
   Do this before updating packages.

The fixture verified the UKI sections and embedded payloads. ARM64 QEMU
exercised the bind script with stock files, an invalid checksum and a
failed final mount. The mapping analyzer was exercised with synthetic
samples. Live boot, playback, VI, suspend and the second pair remain open.

### Live left-pair result & dual-bus split (1 January 2027)

On the first **Book4 VI test** boot (`9187d065023f`, `7.3.4-19` EL2, AVR active
at `period=6824200`), all 6 modules and the topology mounted cleanly and
`MultiMedia8` (`WSA_CODEC_DMA_TX_0`) captured the **left pair** at 48 kHz with
zero steady clipping (`rails=0`, zero SoundWire/ASoC/q6apm errors):

- **`word0` (`SpkrLeft` woofer, `swr0` addr 2):** `L-low` 310 Hz `3.6/0.2` V,
  `3.4/0.3` I; `L-high` 3310 Hz `4.2/0.3` V, `3.7/0.3` I; right `0.1–0.2`.
- **`word1` (`TweeterLeft` tweeter, `swr0` addr 1):** `L-high` 3310 Hz
  `3.7/0.2` V, `3.4/0.2` I; `L-low` and right `0.1–0.2`.

*(Two local pre-flight issues were cleared: stale `WSA_SPKR_VI_{1,2}` `true`
entries restored from `/var/lib/alsa/asound.state`, and a multi-value
`'off,off'` check on `MultiMedia8 Mixer WSA_CODEC_DMA_TX_0` in
`~/book4-vi-map.py`.)*

Extended `book4/7.3-spk` to `26cbe39b98a6` (two commits on top of
`9187d065023f`): `x1e80100_be_hw_params_fixup()` now lets both
`WSA_CODEC_DMA_TX_0` and `WSA_CODEC_DMA_TX_1` run at 8/24/48 kHz, and the 14"
DTS splits the 10-codec link into two 5-codec links — `vi-feedback-dai-link`
(`WSA_CODEC_DMA_TX_0`, left pair on `swr0`/`lpass_wsamacro`) and
`vi-feedback-right-dai-link` (`WSA_CODEC_DMA_TX_1`, right pair on
`swr3`/`lpass_wsa2macro`). [build.sh](../tools/audio/vi/build.sh) and
[check-dtb.py](../tools/audio/vi/check-dtb.py) verified all six modules and
both links byte-for-byte against the daily EL2 DTB. Private topology adds
`MultiMedia9` (`LPAIF_INTF_TYPE_WSA2` `CODEC_INTF_IDX_TX0`, `S32_LE` 2 ch)
alongside `MultiMedia8`, and `~/book4-vi-map.py` supports `--bus left|right|both`.
Hardware test of the dual-bus boot (48 kHz and 24 kHz) passed!

### Live dual-bus 4-speaker result (1 January 2027)

On the dual-bus **Book4 VI test** boot (`26cbe39b98a6`, EL2 `7.3.4-19`, AVR
active at `period=6824200`), all 6 modules and the dual-bus topology mounted
cleanly, both `MultiMedia8` (`00-07`) and `MultiMedia9` (`00-08`) captured
**simultaneously** with `rails=0` across all 8 V/I lanes and zero
SoundWire/ASoC/q6apm errors in `dmesg`. Earlier single-bus Left 24 kHz also
passed with `start=0, rails=0`.

| Bus / PCM | Rate | `word0` (woofer) | `word1` (tweeter) |
|---|---|---|---|
| **Left** (`WSA` / `swr0` / `TX_0` / `MultiMedia8`) | 48 kHz | `L-low` `5.27` (308 Hz), `L-high` `5.40` (3311 Hz) | `L-high` `4.75` (3311 Hz) only |
| **Right** (`WSA2` / `swr3` / `TX_1` / `MultiMedia9`) | 48 kHz | `R-low` `5.52` (428 Hz), `R-high` `5.46` (4203 Hz) | `R-high` `5.23` (4203 Hz) only |
| **Left** (`WSA` / `swr0` / `TX_0` / `MultiMedia8`) | 24 kHz | `L-low` `5.26–5.34` (306–307 Hz), `L-high` `5.24–5.34` (3311–3319 Hz) | `L-high` `4.66–4.77` (3311–3319 Hz) only |
| **Right** (`WSA2` / `swr3` / `TX_1` / `MultiMedia9`) | 24 kHz | `R-low` `5.42–5.57` (427–429 Hz), `R-high` `5.44` (4198–4200 Hz) | `R-high` `5.23–5.25` (4198–4200 Hz) only |

*(During startup, PipeWire's adaptive rate-matching DLL shifted `R-high` `4190 Hz`
to `4197–4203 Hz`, outside the fixed 5 Hz Goertzel bin in `~/book4-vi-map.py`.
Widening `level()` to scan a ±0.8% band passed both Left and Right across all
four speakers at both 48 kHz and 24 kHz. The raw 48/24 kHz band check also
showed `1.2–3.0` low-freq leakage on idle channels from the positive DC offset
in `level()` without mean subtraction.)*

### 4-speaker impedance sweep, `s2idle` check & promotion to `7.3.4-20` (1 January 2027)

- **Simultaneous 24 kHz impedance sweep (`100 Hz–10 kHz`, `-18 dBFS`, `rails=0`, `38–49 dB` SNR):**
  - **Woofers** match within ~1% across the band: `SpkrLeft` LF `Re(V/I)`
    `1.053`, `SpkrRight` `1.042` (`L/R = 1.011`), both hitting mechanical
    resonance at `620 Hz` (`|V/I| = 1.489` / `1.477`, phase crossing `0°` near
    `1.3 kHz`, rising inductive to `+19.5°` / `+19.0°` at `10 kHz`).
  - **Tweeters** match within `0.1%`: passband `Re(V/I)` (`2.2–4 kHz`)
    `TweeterLeft` `0.961`, `TweeterRight` `0.960` (`L/R = 1.001`), showing
    capacitive phase below `7.5 kHz` (`−76° @ 620 Hz → −50° @ 1.3 kHz → −2° @
    7.5 kHz → +5.0° @ 10 kHz`) from a series DC-blocking capacitor.
- **`s2idle` & post-resume VI capture:** `suspend-test.sh` collapsed cleanly
  (`cxsd=1`, `ddr=1`, `apss=1`, `1.186 s` resume, AVR re-armed, `icc_hold`
  raised/released, `book4-resume-check` clean, zero SoundWire/ASoC errors).
  A subsequent dual-bus 24 kHz capture passed all 4 speakers with `rails=0`
  and zero kernel audio/SoundWire errors.
- **Promoted to daily (`linux-book4 7.3.4-20`, `book4/7.3` `e0ed2463e9f1`):**
  Cherry-picked the 9 clean VI commits onto `book4/7.3` (dropping the
  now-unneeded `>8`-codec `common.c` patch since both links have 5 codecs; zero
  DRE/gain changes). Moved `X1E80100-GalaxyBook4Edge-tplg.bin` ownership from
  `book4-edge-firmware` (`2027.01.01-1`) to `book4-edge`, compiling
  `userspace/audio/topology/X1E80100-GalaxyBook4Edge.conf` (BSD-3-Clause) with
  `alsatplg` at package build time so daily `MultiMedia8` + `MultiMedia9` VI
  capture works out of the box.
