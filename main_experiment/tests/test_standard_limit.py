import unittest
import tempfile
from pathlib import Path
from main_experiment.common.standard_limit import StandardLimiter, StandardLimitError

class StandardLimitTests(unittest.TestCase):
    def test_restart_and_rolling_limits(self):
        with tempfile.TemporaryDirectory() as d:
            now=[100000.]
            path=Path(d)/"daily.json"
            lim=StandardLimiter(path,confirmed_idle=True,clock=lambda:now[0])
            for minute in range(5):
                for _ in range(10): lim.acquire(100)
                with self.assertRaises(StandardLimitError): lim.acquire(100)
                now[0]+=61
            lim=StandardLimiter(path,clock=lambda:now[0])
            self.assertEqual(lim.snapshot()["day_requests"],50)
            with self.assertRaises(StandardLimitError): lim.acquire(100)
            now[0]+=86401
            lim.acquire(60000)
            with self.assertRaises(StandardLimitError): lim.acquire(1)
    def test_missing_ledger_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            lim=StandardLimiter(Path(d)/"daily.json",clock=lambda:100000.)
            with self.assertRaises(StandardLimitError): lim.acquire(100)
