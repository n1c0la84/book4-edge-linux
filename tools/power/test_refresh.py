# SPDX-License-Identifier: GPL-2.0-only
"""Offline SDC4189 timings, KMS readback, policy and rollback tests."""
import argparse
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import Mock, patch

test_run = runpy.run_path(str(Path(__file__).with_name("refresh-test.py")))["test"]
bench = test_run.__globals__
desktop = bench["refresh"]
modeline = desktop["build_ext_vblank_modeline"]
native = "modeline 655.13 2880 2912 2920 2980 1800 "
mon = dict(name="eDP-1", width=2880, height=1800, refreshRate=60.0, dpmsStatus=True,
           scale=1.5, transform=0, x=10, y=12)


def edid():
    # Synthetic base block with just the timing and range, no panel dump.
    data = bytearray(128)
    data[:12] = bytes.fromhex("00 ff ff ff ff ff ff 00 4c 83 89 41")
    data[54:66] = bytes.fromhex("e9 ff 40 64 b0 08 20 70 20 08 88 00")
    data[71] = 0x1b
    data[75:83] = bytes.fromhex("fd 00 30 78 db db 42 01")
    return data


class RefreshTests(unittest.TestCase):
    def generate(self, hz, data):
        data[-1] = -sum(data[:-1]) % 256
        with patch.dict(modeline.__globals__, find_edid_path=lambda: Mock(read_bytes=lambda: data)):
            return modeline(hz)

    def test_exact_porch(self):
        for hz, timing in [(60, "3640 3648 3664"), (48, "4556 4564 4580")]:
            self.assertEqual(self.generate(hz, edid()), native + timing + " +hsync -vsync")

    def test_refuse_other_panel_range_timing_or_rate(self):
        for index in (8, 10, 54, 63, 71, 77):
            data = edid()
            data[index] += 1
            with self.assertRaises(RuntimeError):
                self.generate(48, data)
        with self.assertRaises(RuntimeError):
            self.generate(45, edid())

    def test_daily_stays_fixed(self):
        apply = desktop["apply_target"]
        switch = Mock(return_value=Mock(returncode=0, stdout="ok"))
        with patch.dict(apply.__globals__, find_edp_monitor=lambda env: mon,
                        read_override=lambda: None, get_hypr_env=lambda: ({}, None),
                        get_on_battery=lambda bus: True, avr_enabled=lambda: False,
                        switch_mode=switch):
            apply("battery", "60Hz")
            switch.assert_not_called()
            with patch.dict(mon, refreshRate=120):
                apply("battery", "60Hz")
                switch.assert_called_once_with(mon, "60Hz", {})

    def test_avr_policy(self):
        apply = desktop["apply_target"]
        switch = Mock(return_value=Mock(returncode=0, stdout="ok"))
        m120 = dict(mon, refreshRate=120.0, vrr=False)
        with patch.dict(apply.__globals__, find_edp_monitor=lambda env: m120,
                        read_override=lambda: None, get_hypr_env=lambda: ({}, None),
                        get_on_battery=lambda bus: True, avr_enabled=lambda: True,
                        switch_mode=switch):
            apply("startup", "60Hz")
            switch.assert_called_once_with(m120, "preferred", {}, True)
            switch.reset_mock()
            m120["vrr"] = True
            apply("upower", "60Hz")
            switch.assert_not_called()
            with patch.dict(apply.__globals__, get_on_battery=lambda bus: False):
                apply("upower", "60Hz")
                switch.assert_not_called()
            with patch.dict(apply.__globals__, read_override=lambda: 60):
                apply("cli", "60Hz")
                switch.assert_called_once_with(m120, "60Hz", {}, False)

    def test_adaptive_request(self):
        ctl = Mock()
        switch = desktop["switch_mode"]
        with patch.dict(switch.__globals__, run_hyprctl=ctl):
            switch(mon, "preferred", {}, True)
            self.assertIn("scale = 1.5, transform = 0, vrr = 1", ctl.call_args.args[0][1])
            switch(mon, "60Hz", {}, False)
            self.assertIn("scale = 1.5, transform = 0, vrr = 0", ctl.call_args.args[0][1])
            switch(mon, "preferred", {})
            self.assertNotIn("vrr", ctl.call_args.args[0][1])

    def test_readback(self):
        for cap, enabled, rate in ((0, 1, 48), (1, 0, 120), (1, 1, 240)):
            line = f"eDP-1 vrr_capable={cap} VRR_ENABLED={enabled} vblank={rate} Hz"
            with patch("subprocess.check_output", return_value=line), self.assertRaises(RuntimeError):
                bench["check_rate"]("rate", "card", 120, True)

    def test_rollback_on_failure(self):
        calls = []
        def run(cmd, **kwargs):
            if cmd[0] == "systemctl":
                calls.append(cmd[2:])
            return Mock(stdout="active", returncode=0)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "brightness").write_text("300")
            (root / "max_brightness").write_text("2047")
            args = argparse.Namespace(target="48", pause_autobrightness=True, hold=False)
            switch = Mock(side_effect=[RuntimeError("switch failed"), None])
            with patch.dict(bench, monitor=lambda env, hz: mon, check_log=Mock(), sample=Mock(return_value=4),
                            switch=switch, check_rate=Mock()), patch.dict(desktop, OVERRIDE_FILE=root/"absent",
                            find_edid_path=lambda: root/"card1-eDP-1"/"edid", get_hypr_env=lambda: ({}, None)), \
                    patch("subprocess.run", run), patch("subprocess.check_output", return_value=""), \
                    patch.object(Path, "glob", return_value=[root]), patch("time.sleep"):
                args.seconds = 5
                with self.assertRaisesRegex(RuntimeError, "switch failed"):
                    test_run(args, {60: "60", 48: "48"}, tmp)
            self.assertEqual([x.args[3] for x in switch.call_args_list], [48, 60])
            self.assertEqual(calls[-2:], [["start", "book4-refresh.service"],
                                         ["start", "book4-autobrightness.service"]])


if __name__ == "__main__":
    unittest.main()
