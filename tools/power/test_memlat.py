# SPDX-License-Identifier: GPL-2.0-only
"""Unprivileged tests with temporary devfreq and genpd files."""
import datetime as dt
import importlib.util
import json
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

load_spec = importlib.util.spec_from_file_location("load_check", Path(__file__).with_name("memlat-load-check.py"))
load_check = importlib.util.module_from_spec(load_spec)
load_spec.loader.exec_module(load_check)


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

    def test_validate_interval(self):
        for good in (0, 10, 100, 1000):
            self.assertEqual(window.validate_interval(good), good)
        for bad in (-1, 1, 2, 9, 1001, True, False, "100"):
            with self.assertRaises(ValueError):
                window.validate_interval(bad)

    def test_partial_write(self):
        write = window.write

        for target in (100, 0):
            with self.subTest(target=target):
                def fail(path, value, target=target):
                    write(path, value)
                    if path == window.INTERVALS[1] and value == str(target):
                        raise OSError("injected read-back failure")

                with patch.object(window, "write", fail), self.assertRaises(OSError):
                    with window.slow_polling(target):
                        self.fail("continued after failure")
                window.check(2)

    def test_slow_polling_zero(self):
        with window.slow_polling(0):
            window.check(0)
        window.check(2)

    def test_existing_custom_interval(self):
        window.INTERVALS[1].write_text("20")
        with self.assertRaises(ValueError), window.slow_polling():
            self.fail("changed user settings")
        self.assertEqual([window.read(p) for p in window.INTERVALS], ["2", "20", "2"])

    def test_helper(self):
        # Redirect all hardware paths, including the board check, in a child.
        (self.root / "genpd").write_text("mock")
        (self.root / "ddr_stats").write_text("firmware")
        child = """
import sys
from pathlib import Path
from unittest.mock import patch
import memlat_window as window
root = Path(sys.argv[1])
window.BUSES = [root / p.name for p in window.BUSES]
window.INTERVALS = [p / "polling_interval" for p in window.BUSES]
window.GENPD = [root / "genpd"]
window.DDR_STATS = root / "ddr_stats"
target = int(sys.argv[3])
with patch.object(Path, "read_bytes", return_value=b"samsung,galaxy-book4-edge-14"):
    window.main(quick=True, ddr_stats=sys.argv[2] == "ddr", target_ms=target)
"""
        cases = [("complete", 100), ("zero", 0), ("ddr", 100), ("disconnect", 100),
                 (signal.SIGALRM, 100), (signal.SIGINT, 100), (signal.SIGTERM, 100)]
        for action, target in cases:
            with self.subTest(action=action, target=target), subprocess.Popen(
                    [sys.executable, "-B", "-S", "-c", child, self.root, str(action), str(target)], text=True,
                    cwd=Path(__file__).parent,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as helper:
                def endpoints():
                    for token in ("start", "end"):
                        expected = ["mock", "firmware"] if action == "ddr" else "mock"
                        self.assertEqual(json.loads(test.exchange(helper, token)), expected)

                self.assertEqual(test.exchange(helper), "A1")
                endpoints()
                self.assertEqual(test.exchange(helper, "slow"), "B")
                window.check(target)
                if action in ("complete", "zero", "ddr"):
                    endpoints()
                    self.assertEqual(test.exchange(helper), "A2")
                    window.check(2)
                    endpoints()
                elif action == "disconnect":
                    helper.stdin.close()
                else:
                    helper.send_signal(action)
                self.assertEqual(helper.wait(timeout=3) == 0, action in ("complete", "zero", "ddr"))
                window.check(2)

    def test_paused_autobrightness(self):
        with patch.object(test, "autobrightness_active", return_value=True):
            with self.assertRaisesRegex(ValueError, "pause-autobrightness"):
                with test.paused_autobrightness(False, quick=False):
                    self.fail("entered watt run with active auto brightness")
            with patch.object(test.subprocess, "run") as run, patch.object(test.time, "sleep"):
                with test.paused_autobrightness(False, quick=True):
                    pass
                run.assert_not_called()
            with patch.object(test.subprocess, "run") as run, patch.object(test.time, "sleep"):
                with self.assertRaises(RuntimeError):
                    with test.paused_autobrightness(True, quick=False):
                        self.assertEqual(run.call_count, 1)
                        self.assertEqual(run.call_args[0][0][:3], ["systemctl", "--user", "stop"])
                        raise RuntimeError("aborted run")
                self.assertEqual(run.call_count, 2)
                self.assertEqual(run.call_args[0][0][:3], ["systemctl", "--user", "start"])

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

        row = "DDR Freq 200Mhz: CP IDX:0 count:2 Duration (ticks):"
        exchange.side_effect = ["B", json.dumps(["start", row + "12"]), json.dumps(["end", row + "24"])]
        reports = []
        with patch.object(test, "vote_counts", side_effect=[{"ddr": 1}, {"ddr": 111}]):
            test.measure(None, "B", {}, {}, set(), quick=True, memory_reports=reports)
        self.assertIn("ddr 2.00", reports[0])
        self.assertIn("200/0 100.0%", reports[0])

        reports.clear()
        stale = json.dumps(["domains", row + "0"])
        exchange.side_effect = ["A1", stale, stale, "B", stale, stale, "A2", stale, stale]
        with patch.object(test, "vote_counts", side_effect=[{"ddr": n} for n in range(6)]):
            for phase in ("A1", "B", "A2"):
                test.measure(None, phase, {}, {}, set(), quick=True, memory_reports=reports)
        self.assertEqual(len(reports), 3)
        for report in reports:
            self.assertIn("Linux vote transitions/s", report)
            self.assertIn("all zero", report)
            self.assertNotIn("%", report)

    def test_memory_report(self):
        for bus in window.BUSES:
            (bus / "trans_stat").write_text("From : To\nTotal transition : 25\n")
        votes = test.vote_counts()
        self.assertEqual(votes, {"ddr": 25, "llcc": 25, "ddr-qos": 25})
        raw = ("DDR LPM Stat Name:0xd4\tcount:1\tDuration (ticks):500\n"
               "DDR Freq 200Mhz:\tCP IDX:0\tcount:2\tDuration (ticks):50\n")
        ticks = test.ddr_ticks(raw)
        self.assertEqual(ticks, {(200, 0): 50})
        after = (raw.replace("ticks):50\n", "ticks):125\n") +
                 "DDR Freq 547Mhz:\tCP IDX:1\tcount:1\tDuration (ticks):25\n")
        report = test.memory_report((votes, raw), (dict(votes, ddr=45), after), 10)
        self.assertIn("ddr 2.00", report)
        self.assertIn("200/0 75.0% 547/1 25.0%", report)
        for bad in (raw + raw, "unsupported", "", raw, raw.replace(":50\n", ":12\n"),
                    {"error": "missing debugfs file"}):
            with self.assertRaises(ValueError):
                test.ddr_report(raw, bad)
            report = test.memory_report((votes, raw), (dict(votes, ddr=45), bad), 10)
            self.assertIn("ddr 2.00", report)
            self.assertIn("DDR residency unavailable", report)
            self.assertNotIn("%", report)
        with self.assertRaisesRegex(ValueError, "Linux vote counter reset"):
            test.memory_report((votes, raw), (dict(votes, ddr=0), raw), 10)

    def test_stale_ddr_probe(self):
        raw = "DDR Freq 200Mhz: CP IDX:1 count:1 Duration (ticks):0"
        with patch.object(test.subprocess, "run"), patch.object(test.time, "sleep"), \
                patch.object(test.subprocess, "check_output", return_value=raw) as read, \
                patch.object(window, "write") as write:
            with self.assertRaisesRegex(ValueError, "all zero"):
                test.probe_ddr()
            self.assertEqual(read.call_count, 2)
            write.assert_not_called()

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

    def test_load_check(self):
        for bus, val in zip(window.BUSES, ("4224000000", "1066000000", "100")):
            (bus / "cur_freq").write_text(val + "\n")
        freqs = load_check.read_bus_freqs()
        self.assertEqual(freqs, {"ddr": 4224, "llcc": 1066, "ddr-qos": 100})
        src = bytearray(b"\x5a") * 4096
        dst = bytearray(4096)
        with patch.object(load_check, "mailbox_cpu0", side_effect=[100, 140]), \
                patch.object(load_check, "read_cpu_freqs", return_value={0: 2515, 4: 3206, 8: 4012}):
            row = load_check.measure_load(0.05, 1, src=src, dst=dst)
        self.assertGreater(row["gb_s"], 0)
        self.assertGreater(row["burst_gb_s"], 0)
        self.assertGreater(len(row["per_sec"]), 0)
        self.assertGreater(row["irq_s"], 0)
        self.assertEqual(row["cpu_mhz"], {0: 2515, 4: 3206, 8: 4012})
        self.assertEqual(row["first"], {"ddr": 4224, "llcc": 1066, "ddr-qos": 100})
        self.assertEqual(row["last"], {"ddr": 4224, "llcc": 1066, "ddr-qos": 100})
        self.assertEqual(row["ddr_mhz"], 4224)
        self.assertEqual(row["llcc_mhz"], 1066)
        self.assertEqual(row["ddr_qos"], 100)


if __name__ == "__main__":
    unittest.main()
