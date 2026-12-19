import unittest
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch
from newton_usage import parse_snapshot, query_limits, drop, FIVE, WEEK


class Tests(unittest.TestCase):
    def test_reading(self):
        b = {"primary": {"usedPercent": 25, "windowDurationMins": WEEK, "resetsAt": 900},
             "secondary": {"usedPercent": 8, "windowDurationMins": FIVE, "resetsAt": 800}}
        self.assertEqual(parse_snapshot({"rateLimits": b})[WEEK]["remaining"], 75)
        self.assertEqual(parse_snapshot({"rateLimits": b})[FIVE]["remaining"], 92)
    def test_unknown_window(self):
        with self.assertRaises(ValueError):
            parse_snapshot({"rateLimits": {"primary": {"windowDurationMins": 15, "usedPercent": 25}}})
    def test_week_only(self):
        a = parse_snapshot({"rateLimits": {"primary": {"windowDurationMins": WEEK, "usedPercent": 4}}})
        self.assertNotIn(FIVE, a)
    def test_bad_percent(self):
        with self.assertRaises(ValueError):
            parse_snapshot({"rateLimits": {"primary": {"windowDurationMins": WEEK, "usedPercent": 130}}})
    def test_drop(self):
        self.assertEqual(drop({WEEK: {"remaining": 95, "reset": 100}},
                              {WEEK: {"remaining": 75, "reset": 100}}), 20)
        self.assertIsNone(drop({WEEK: {"remaining": 25, "reset": 100}},
                               {WEEK: {"remaining": 99, "reset": 100000}}))
    def test_protocol(self):
        real_popen = subprocess.Popen
        fake = Path(__file__).with_name("mock_server.py")
        def popen(*args, **kwargs):
            return real_popen([sys.executable, str(fake)], **kwargs)
        with patch("newton_usage.subprocess.Popen", side_effect=popen):
            result = query_limits("mock", timeout=5)
        self.assertEqual(result[WEEK]["remaining"], 75)
        self.assertEqual(result[FIVE]["remaining"], 92)


if __name__ == "__main__":
    unittest.main()
