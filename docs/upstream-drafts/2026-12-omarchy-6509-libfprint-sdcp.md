# Draft — Field report for `omacom/omarchy-pkgs#6509` (`libfprint-git` SDCP)

> **Status:** Posted (2026-12-29) — https://github.com/omacom/omarchy-pkgs/pull/6509#issuecomment-8181089631
> **Target:** Comment on https://github.com/omacom/omarchy-pkgs/pull/6509

---

Adding a data point from a **Galaxy Book4 Edge 14" (`NP940XMA`, `X1E80100`, EgisTec `1c7a:05a1` `ETU905A80-E`)** running the same `libfprint !547` (`2d7c5277`) SDCP patch series packaged locally (`libfprint-sdcp 1.94.100.r547.g2d7c5277-1`) with stock `fprintd` on Arch/Omarchy:

- **Works reliably across reboots and `s2idle`:** sudo/polkit auth and lock-screen unlock match consistently with zero lost prints or crashes over ~1 month of daily use.
- **Note on pre-existing `a200000.usb` (`usb_2`) resume quirk (unrelated to `libfprint`):** on the 14", if `a200000.usb` stays bound across `s2idle`, xHCI can die on resume; unbinding `a200000.usb` pre-sleep and rebinding after wake keeps `1c7a:05a1` present and `fprintd` clean across resume.
- **Windows Hello side note:** importing/sharing enrolments with Windows Hello works with SDCP, which matches why stock `libfprint-git` without `!547` loses prints right after enrol.

Happy to test the exact `#6509` package build (including fresh enrol + sleep + reboot) if helpful once you want another `1c7a:05a1` confirmation.
