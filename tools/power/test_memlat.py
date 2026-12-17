# SPDX-License-Identifier: GPL-2.0-only
"""Unprivileged tests with temporary devfreq and genpd files."""
import datetime as dt
import importlib.util
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import memlat_window as window

spec = importlib.util.spec_from_file_location("experiment", Path(__file__).with_name("memlat-test.py"))
test = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test)


class MemlatTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        buses = [self.root / p.name for p in window.BUSES]
        for bus in buses:
            bus.mkdir()
            (bus / "governor").write_text("remote")
            (bus / "timer").write_text("deferrable")
            (bus / "polling_interval").write_text("2")
        self.enterContext(patch.multiple(window, BUSES=buses,
                                         INTERVALS=[p / "polling_interval" for p in buses]))

    def test_partial_write(self):
        write = window.write

        def fail(path, value):
            write(path, value)
            if path == window.INTERVALS[1] and value == "100":
                raise OSError("injected read-back failure")

        with patch.object(window, "write", fail), self.assertRaises(OSError):
            with window.slow_polling():
                self.fail("continued after failure")
        window.check(2)

    def test_existing_custom_interval(self):
        window.INTERVALS[1].write_text("20")
        with self.assertRaises(ValueError), window.slow_polling():
            self.fail("changed user settings")
        self.assertEqual([window.read(p) for p in window.INTERVALS], ["2", "20", "2"])

    def test_helper(self):
        # Redirect all hardware paths, including the board check, in a child.
        (self.root / "genpd").write_text("mock")
        child = """
import sys
from pathlib import Path
from unittest.mock import patch
import memlat_window as window
root = Path(sys.argv[1])
window.BUSES = [root / p.name for p in window.BUSES]
window.INTERVALS = [p / "polling_interval" for p in window.BUSES]
window.GENPD = [root / "genpd"]
with patch.object(Path, "read_bytes", return_value=b"samsung,galaxy-book4-edge-14"):
    window.main(quick=True)
"""
        for action in ("complete", "disconnect", signal.SIGALRM, signal.SIGINT, signal.SIGTERM):
            with self.subTest(action=action), subprocess.Popen(
                    [sys.executable, "-B", "-S", "-c", child, self.root], text=True,
                    cwd=Path(__file__).parent,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as helper:
                def endpoints():
                    for token in ("start", "end"):
                        self.assertEqual(test.exchange(helper, token), '"mock"')

                self.assertEqual(test.exchange(helper), "A1")
                endpoints()
                self.assertEqual(test.exchange(helper, "slow"), "B")
                window.check(100)
                if action == "complete":
                    endpoints()
                    self.assertEqual(test.exchange(helper), "A2")
                    window.check(2)
                    endpoints()
                elif action == "disconnect":
                    helper.stdin.close()
                else:
                    helper.send_signal(action)
                self.assertEqual(helper.wait(timeout=3) == 0, action == "complete")
                window.check(2)

    def test_quick_sequence(self):
        clock = self.enterContext(patch.object(test, "time"))
        now = 1234.0

        def advance(seconds):
            nonlocal now
            now += seconds

        clock.sleep.side_effect = advance
        clock.time.side_effect = clock.monotonic.side_effect = lambda: now
        clock.clock_gettime.side_effect = lambda _: now
        self.enterContext(patch.object(test, "conditions", side_effect=lambda: dict(brightness_pct="24")))
        self.enterContext(patch.object(test, "log_rows", side_effect=AssertionError("unexpected log read")))
        self.enterContext(patch.object(test.awake, "snapshot", return_value=({}, {})))
        self.enterContext(patch.object(test.awake, "parse_domains", return_value={}))
        exchange = self.enterContext(patch.object(test, "exchange", side_effect=[
            "A1", '"start"', '"end"', "B", '"start"', '"end"', "A2", '"start"', '"end"']))
        summary = self.enterContext(patch.object(test, "summarize"))
        for phase in ("A1", "B", "A2"):
            test.measure(None, phase, {}, {}, set(), quick=True)
        self.assertEqual(now - 1234, 180)
        self.assertEqual([call.args[2] for call in summary.call_args_list], [55] * 3)
        self.assertEqual([call.args[1] for call in exchange.call_args_list],
                         [None, "start", "end", "slow", "start", "end", None, "start", "end"])

    def test_metrics(self):
        labels = {(f"cpu-cluster{i}", "S1"): "CL5" for i in range(3)}
        labels["system", "S0"] = "SS1"
        counters = {"mailbox_cpu0": 90000, (0, 1, "time"): 180000000,
                    (0, 1, "usage"): 90000, "active": 100000, "suspended": 200000,
                    "busy": 120, "all": 6000}
        first = dict.fromkeys(counters, 0), dict.fromkeys(labels, (0, 0, 0, 0))
        last = counters, dict.fromkeys(labels, (180000, 60000, 30000, 0))
        result = test.summarize(first, last, 300, labels, [5, 6, 5, 6, 5])
        self.assertEqual(result["IRQ_s"], 300)
        self.assertEqual(result["CPU0_ms"], 2)
        self.assertEqual(result["CL5_0"], 60)
        self.assertEqual(result["CL5_ms"], 3)
        self.assertEqual(result["W"], 5.4)
        self.assertNotIn("W", test.summarize(first, last, 300, labels))
        last[1]["system", "S0"] = (200, 1, 0, 1)
        with self.assertRaises(ValueError):
            test.summarize(first, last, 300, labels, [5] * 5)

    def test_log(self):
        self.enterContext(patch.object(test, "LOG", self.root))
        log = self.root / "drain-2026-12.csv"
        log.write_text("time,status,w_avg,brightness_pct\n"
                       "2026-12-17T12:06:01,Mixed,12,26\n"
                       "2026-12-17T12:07:01,Discharging,5.68,26\n"
                       "2026-12-17T12:08:00,Discharging,5.67,27\n")
        end = int(dt.datetime(2026, 12, 17, 12, 8).timestamp())
        expected = dict(status="Discharging")
        brightness = set()
        self.assertEqual(test.log_rows([end-60, end], expected, brightness), [5.68, 5.67])
        self.assertEqual(brightness, {26, 27})
        for ends in ([end-120], [end+60]):
            with self.assertRaises(ValueError):
                test.log_rows(ends, expected, brightness)
        with self.assertRaises(ValueError):
            test.log_rows([end], dict(expected, brightness_pct="30"), brightness)


if __name__ == "__main__":
    unittest.main()
