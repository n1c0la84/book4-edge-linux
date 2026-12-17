# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the brightness client's sleep lifecycle without touching hardware."""
import os
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock

from gi.repository import Gio, GLib

AutoBrightness = runpy.run_path(str(Path(__file__).with_name("book4-autobrightness")))["AutoBrightness"]


class SensorSleep(unittest.TestCase):
    def setUp(self):
        self.app = a = AutoBrightness.__new__(AutoBrightness)
        a.login, a.proxy = Mock(), Mock()
        a.login.call_with_unix_fd_list_sync.side_effect = self.inhibit
        a.proxy.get_cached_property.side_effect = {
            "HasAmbientLight": GLib.Variant("b", True), "LightLevel": GLib.Variant("d", 100.)
        }.get
        a.sleeping, a.inhibitor, a.retry = False, None, 0
        a.max, a.offset, a.last_set, a.smooth = 100, -16, 10, 1
        a.current_raw, a.panel_on = Mock(return_value=22), Mock(return_value=True)
        a.save_offset = Mock()
        a.timer = GLib.timeout_add_seconds(60, self.fail)
        self.addCleanup(a.drop_inhibitor)
        a.inhibit()

    def inhibit(self, method, args, flags, timeout, *_):
        self.assertEqual(method, "Inhibit")
        self.assertEqual(args.unpack()[::3], ("sleep", "delay"))
        read, write = os.pipe()
        os.set_blocking(read, False)
        self.read = read
        self.addCleanup(os.close, read)
        fds = Gio.UnixFDList.new()
        index = fds.append(write)
        os.close(write)
        return GLib.Variant("(h)", (index,)), fds

    def signal(self, preparing):
        self.app.on_login_signal(None, None, "PrepareForSleep", GLib.Variant("(b)", (preparing,)))

    def test_suspend_resume(self):
        a = self.app
        for _ in range(2):
            with self.assertRaises(BlockingIOError):
                os.read(self.read, 1)
            self.signal(True)
            self.signal(True)
            self.assertEqual(os.read(self.read, 1), b"")
            self.assertEqual(a.timer, 0)
            a.on_owner()
            a.on_props(None, GLib.Variant("a{sv}", {"LightLevel": GLib.Variant("d", 5.)}), [])
            a.tick()
            self.assertIsNone(a.smooth)
            self.signal(False)
            self.signal(False)
            self.assertEqual(a.last_set, 22)
            self.assertEqual(a.offset, -16)
            a.save_offset.assert_not_called()
        self.assertEqual([c.args[0] for c in a.proxy.call_sync.call_args_list],
                         ["ReleaseLight", "ClaimLight"] * 2)

    def test_timeout_and_retry(self):
        a = self.app
        a.proxy.call_sync.side_effect = [GLib.Error("timeout"), GLib.Error("busy"), None]
        self.signal(True)
        self.assertEqual(os.read(self.read, 1), b"")
        self.signal(False)
        self.assertTrue(a.retry)
        GLib.source_remove(a.retry)
        self.assertFalse(a.retry_claim())
        self.assertEqual(a.retry, 0)
        self.assertEqual(a.last_set, 22)

    def test_proxy_restart_and_missing_inhibitor(self):
        a = self.app
        a.proxy.get_name_owner.return_value = None
        self.signal(True)
        a.login.call_with_unix_fd_list_sync.side_effect = GLib.Error("denied")
        self.signal(False)
        a.proxy.call_sync.assert_not_called()
        a.proxy.get_name_owner.return_value = ":1.2"
        a.on_owner()
        self.assertEqual(a.proxy.call_sync.call_args.args[0], "ClaimLight")
        self.assertIsNone(a.inhibitor)
