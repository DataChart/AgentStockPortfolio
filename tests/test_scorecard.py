import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import portfolio as pf  # noqa: E402
import scorecard as sc  # noqa: E402
from test_portfolio import Base, SRC, TS  # noqa: E402


def bench(*pairs):
    return {"closes": [{"date": d, "close": c} for d, c in pairs]}


class ScorecardTests(Base):
    def mark(self, date, **px):
        pf.mark({t: {"price": p, "source": SRC, "timestamp": TS} for t, p in px.items()}, date, self.cfg)

    def card(self, b):
        return sc.scorecard(self.cfg, pf.load_ledger(), pf.load_history(), b)

    def test_high_cash_flags_deploy_and_light_core(self):
        self.buy("NVDA", price=100.0, shares=10, date="2026-10-13")
        self.mark("2026-10-13", NVDA=100.0)
        c = self.card(bench(("2026-10-13", 7000.0)))
        self.assertGreater(c["cash_pct"], 80)
        self.assertTrue(any(f.startswith("DEPLOY_CASH") for f in c["flags"]))
        self.assertTrue(any(f.startswith("CORE_LIGHT") for f in c["flags"]))
        self.assertEqual(c["pace"]["status"], "pre-season")

    def test_stop_and_trailing_stop(self):
        self.buy("AAA", price=100.0, amount=4000, date="2026-10-13")
        self.buy("SPY", price=500.0, amount=5500, date="2026-10-14")
        self.mark("2026-10-14", AAA=100.0, SPY=500.0)
        self.mark("2026-10-15", AAA=84.0, SPY=500.0)
        c = self.card(bench(("2026-10-14", 7000.0), ("2026-10-15", 7000.0)))
        self.assertTrue(any(f.startswith("STOP_HIT: AAA") for f in c["flags"]))
        self.assertFalse(any("DEPLOY_CASH" in f or "CORE_LIGHT" in f for f in c["flags"]))
        self.mark("2026-10-16", AAA=130.0, SPY=500.0)
        self.mark("2026-10-19", AAA=103.0, SPY=500.0)
        c = self.card(bench(("2026-10-19", 7000.0)))
        aaa = next(p for p in c["positions"] if p["ticker"] == "AAA")
        self.assertEqual(aaa["trailing_stop"], 104.0)
        self.assertTrue(any(f.startswith("TRAIL_HIT: AAA") for f in c["flags"]))
        spy = next(p for p in c["positions"] if p["ticker"] == "SPY")
        self.assertEqual(spy["role"], "core")
        self.assertNotIn("hard_stop", spy)

    def test_pace_in_target_year(self):
        self.buy("SPY", price=100.0, amount=9500, date="2026-12-31")
        self.mark("2026-12-31", SPY=100.0)
        self.mark("2027-07-02", SPY=104.0)
        c = self.card(bench(("2026-12-31", 7000.0), ("2027-07-02", 7100.0)))
        p = c["pace"]
        self.assertEqual(p["status"], "in-season")
        self.assertEqual(p["baseline_date"], "2026-12-31")
        self.assertLess(p["gap_to_pace_pct"], 0)  # +3.8% at mid-year is behind a 16% path
        self.assertGreater(p["needed_rest_of_year_pct"], 0)

    def test_capture(self):
        snaps = [{"date": "a", "total_value": 100.0}, {"date": "b", "total_value": 101.0},
                 {"date": "c", "total_value": 100.0}]
        b = {"a": 100.0, "b": 102.0, "c": 100.0}
        c = sc.capture(snaps, b)
        self.assertEqual(c["up_capture_pct"], 50.0)
        self.assertAlmostEqual(c["down_capture_pct"], 50.5, places=1)


class RepoScorecardTest(unittest.TestCase):
    def test_runs_on_committed_data(self):
        c = sc.scorecard(pf.load_config(), pf.load_ledger(), pf.load_history(), pf.load_benchmark())
        self.assertIn("flags", c)
        self.assertTrue(sc.render(c))


if __name__ == "__main__":
    unittest.main()
