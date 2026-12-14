import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import factcheck as fc  # noqa: E402
import portfolio as pf  # noqa: E402

SRC = "https://example.com/quote"
SRC2 = "https://example.org/other-quote"
TS = "2026-10-13T20:00:00Z"
WHY = "Strong momentum after earnings beat; aggressive entry."


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self._saved = (pf.LEDGER_PATH, pf.HISTORY_PATH, pf.PORTFOLIO_PATH, pf.BENCHMARK_PATH)
        pf.LEDGER_PATH, pf.HISTORY_PATH, pf.PORTFOLIO_PATH, pf.BENCHMARK_PATH = (
            d / "l.json", d / "h.json", d / "p.json", d / "b.json")
        self.cfg = pf.load_config()

    def tearDown(self):
        pf.LEDGER_PATH, pf.HISTORY_PATH, pf.PORTFOLIO_PATH, pf.BENCHMARK_PATH = self._saved
        self.tmp.cleanup()

    def buy(self, ticker="NVDA", price=100.0, date="2026-10-13", **kw):
        if "shares" not in kw and "amount" not in kw:
            kw["shares"] = 10
        return pf.record_trade("BUY", ticker, price, SRC, TS, WHY, date, self.cfg, **kw)

    def sell(self, ticker="NVDA", price=110.0, date="2026-10-14", **kw):
        if "shares" not in kw and not kw.get("sell_all"):
            kw["shares"] = 10
        return pf.record_trade("SELL", ticker, price, SRC, TS, WHY, date, self.cfg, **kw)

    def audit(self):
        return fc.audit(self.cfg, pf.load_ledger(), pf.load_history(), pf.load_json(pf.PORTFOLIO_PATH, None))


class TradingTests(Base):
    def test_buy_pays_flat_commission_at_quote(self):
        tx = self.buy(price=100.0, shares=10)
        self.assertEqual(tx["exec_price"], 100.0)
        self.assertEqual(tx["gross"], 1000.0)
        self.assertEqual(tx["commission"], 0.1)
        self.assertEqual(tx["slippage_cost"], 0.0)
        self.assertEqual(tx["cash_after"], 10000 - 1000.1)

    def test_slippage_still_supported_by_schedule(self):
        self.cfg["fees"]["schedule"] = [
            {"effective_from": "2026-01-01", "commission_per_trade": 1.0, "slippage_pct": 0.1}]
        tx = self.buy(price=100.0, shares=10)
        self.assertEqual(tx["exec_price"], 100.1)
        self.assertEqual(tx["slippage_cost"], 1.0)
        self.assertEqual(tx["cash_after"], 10000 - 1002.0)

    def test_round_trip_realized_pl(self):
        self.buy(price=100.0, shares=10)
        tx = self.sell(price=110.0, shares=10)
        # 10 * 110 - 0.10 = 1099.90 received, 1000.10 paid
        self.assertEqual(tx["realized_pl"], 99.8)
        p = pf.rebuild(self.cfg)
        self.assertEqual(p["cash"], 10099.8)
        self.assertEqual(p["positions"], [])
        self.assertEqual(self.audit()[0], [])

    def test_amount_never_overspends(self):
        tx = self.buy(price=123.45, amount=10000)
        self.assertGreaterEqual(tx["cash_after"], 0)

    def test_overdraft_rejected(self):
        with self.assertRaises(pf.TradeError):
            self.buy(price=100.0, shares=200)

    def test_oversell_rejected(self):
        self.buy(shares=5)
        with self.assertRaises(pf.TradeError):
            self.sell(shares=6)

    def test_one_buy_and_one_sell_per_day(self):
        self.buy(ticker="AAA", shares=5)
        self.sell(ticker="AAA", shares=1, date="2026-10-13")
        with self.assertRaises(pf.TradeError):
            self.buy(ticker="BBB", shares=1)
        with self.assertRaises(pf.TradeError):
            self.sell(ticker="AAA", shares=1, date="2026-10-13")

    def test_opening_allocation_allows_several_buys_once(self):
        day = self.cfg["limits"]["opening_allocation"]["date"]
        cap = self.cfg["limits"]["opening_allocation"]["max_buys"]
        for i in range(cap):
            self.buy(ticker=f"T{i}", shares=1, price=10.0, date=day)
        with self.assertRaises(pf.TradeError):
            self.buy(ticker="EXTRA", shares=1, price=10.0, date=day)
        self.buy(ticker="NEXT", shares=1, price=10.0, date="2026-10-13")
        with self.assertRaises(pf.TradeError):
            self.buy(ticker="NEXT2", shares=1, price=10.0, date="2026-10-13")
        self.assertEqual(self.audit()[0], [])

    def test_reset_history_only_before_first_trade(self):
        pf.mark({}, "2026-10-13", self.cfg)
        pf.reset_history(self.cfg)
        self.assertEqual(pf.load_history()["snapshots"], [])
        self.buy(shares=1)
        with self.assertRaises(pf.TradeError):
            pf.reset_history(self.cfg)

    def test_weekend_rejected(self):
        with self.assertRaises(pf.TradeError):
            self.buy(date="2026-10-17")

    def test_ledger_is_append_only(self):
        self.buy(date="2026-10-14")
        with self.assertRaises(pf.TradeError):
            self.buy(ticker="X", date="2026-10-13")

    def test_mark_values_portfolio(self):
        self.buy(price=100.0, shares=10)
        snap = pf.mark({"nvda": {"price": 120.0, "source": SRC, "timestamp": TS}}, "2026-10-13", self.cfg)
        self.assertEqual(snap["total_value"], 8999.9 + 1200.0)
        self.assertEqual(snap["return_pct"], 2.0)
        self.assertEqual(self.audit()[0], [])

    def test_mark_requires_every_holding(self):
        self.buy()
        with self.assertRaises(pf.TradeError):
            pf.mark({}, "2026-10-13", self.cfg)


class FactCheckTests(Base):
    def setUp(self):
        super().setUp()
        self.buy(price=100.0, shares=10)
        pf.mark({"NVDA": {"price": 105.0, "source": SRC, "timestamp": TS}}, "2026-10-13", self.cfg)

    def tampered(self, fn):
        ledger, history = pf.load_ledger(), pf.load_history()
        portfolio = pf.load_json(pf.PORTFOLIO_PATH, None)
        fn(ledger, history, portfolio)
        return fc.audit(self.cfg, ledger, history, portfolio)[0]

    def test_clean_state_passes(self):
        self.assertEqual(self.audit()[0], [])

    def test_inflated_snapshot_value_caught(self):
        errs = self.tampered(lambda l, h, p: h["snapshots"][0].update(total_value=20000))
        self.assertTrue(any("total_value" in e for e in errs))

    def test_inflated_price_with_consistent_math_caught_by_portfolio_summary(self):
        def bump(l, h, p):
            s = h["snapshots"][0]
            s["prices"]["NVDA"]["price"] = 500.0
            s["holdings_value"] = 5000.0
            s["total_value"] = 13998.0
        errs = self.tampered(bump)
        self.assertTrue(any("return_pct" in e or "portfolio.json" in e for e in errs))

    def test_edited_trade_caught_by_hash(self):
        errs = self.tampered(lambda l, h, p: l["transactions"][0].update(quote_price=50.0))
        self.assertTrue(any("hash" in e for e in errs))

    def test_deleted_trade_caught(self):
        self.sell(shares=5, date="2026-10-14")
        errs = self.tampered(lambda l, h, p: l["transactions"].pop(0))
        self.assertTrue(errs)

    def test_cash_edit_caught(self):
        errs = self.tampered(lambda l, h, p: p.update(cash=50000))
        self.assertTrue(any("cash" in e for e in errs))

    def test_clear_requires_independent_source_and_close_price(self):
        with self.assertRaises(pf.TradeError):
            fc.cmd_clear_trade("T0001", 100.0, SRC, "")
        with self.assertRaises(pf.TradeError):
            fc.cmd_clear_trade("T0001", 103.0, SRC2, "")
        r = fc.cmd_clear_trade("T0001", 100.4, SRC2, "matches close")
        self.assertEqual(r["status"], "cleared")
        self.assertEqual(self.audit()[0], [])

    def test_forged_clear_caught(self):
        fc.cmd_clear_trade("T0001", 100.4, SRC2, "")
        errs = self.tampered(lambda l, h, p: l["transactions"][0]["fact_check"].update(verified_price=150))
        self.assertTrue(any("cleared" in e for e in errs))

    def test_clear_snapshot(self):
        with self.assertRaises(pf.TradeError):
            fc.cmd_clear_snapshot("2026-10-13", {"NVDA": {"price": 120, "source": SRC2}}, "")
        r = fc.cmd_clear_snapshot("2026-10-13", {"NVDA": {"price": 105.2, "source": SRC2}}, "")
        self.assertEqual(r["status"], "cleared")
        self.assertEqual(fc.pending_items(pf.load_ledger(), pf.load_history()), ["T0001"])


class BenchmarkTests(Base):
    def bench_audit(self):
        return fc.audit_benchmark(self.cfg, pf.load_benchmark(), pf.load_history())

    def test_record_and_clear(self):
        pf.record_benchmark(7805.0, SRC, TS, "2026-10-13", self.cfg)
        pf.record_benchmark(7718.94, SRC, TS, "2026-10-14", self.cfg)
        self.assertEqual(self.bench_audit()[0], [])
        self.assertEqual(fc.pending_items(pf.load_ledger(), pf.load_history(), pf.load_benchmark()),
                         ["benchmark 2026-10-13", "benchmark 2026-10-14"])
        with self.assertRaises(pf.TradeError):
            fc.cmd_clear_benchmark("2026-10-13", 7805.0, SRC, "")
        with self.assertRaises(pf.TradeError):
            fc.cmd_clear_benchmark("2026-10-13", 7950.0, SRC2, "")
        self.assertEqual(fc.cmd_clear_benchmark("2026-10-13", 7804.5, SRC2, "")["status"], "cleared")
        self.assertEqual(self.bench_audit()[0], [])

    def test_append_only_and_trading_days(self):
        pf.record_benchmark(7805.0, SRC, TS, "2026-10-14", self.cfg)
        with self.assertRaises(pf.TradeError):
            pf.record_benchmark(7800.0, SRC, TS, "2026-10-13", self.cfg)
        with self.assertRaises(pf.TradeError):
            pf.record_benchmark(7800.0, SRC, TS, "2026-10-17", self.cfg)
        pf.record_benchmark(7718.94, SRC, TS, "2026-10-14", self.cfg)  # same-day redo replaces
        self.assertEqual([c["close"] for c in pf.load_benchmark()["closes"]], [7718.94])
        fc.cmd_clear_benchmark("2026-10-14", 7718.94, SRC2, "")
        with self.assertRaises(pf.TradeError):
            pf.record_benchmark(7000.0, SRC, TS, "2026-10-14", self.cfg)

    def test_tampered_benchmark_caught(self):
        pf.record_benchmark(7805.0, SRC, TS, "2026-10-13", self.cfg)
        fc.cmd_clear_benchmark("2026-10-13", 7805.0, SRC2, "")
        b = pf.load_benchmark()
        b["closes"][0]["close"] = 9000.0
        errs, _ = fc.audit_benchmark(self.cfg, b, pf.load_history())
        self.assertTrue(any("verified" in e for e in errs))

    def test_missing_close_warns(self):
        pf.record_benchmark(7805.0, SRC, TS, "2026-10-13", self.cfg)
        pf.mark({}, "2026-10-13", self.cfg)
        pf.mark({}, "2026-10-14", self.cfg)
        self.assertTrue(any("2026-10-14" in w for w in self.bench_audit()[1]))


class RandomizedReplayTests(Base):
    def test_many_random_trades_always_audit_clean(self):
        import datetime as dt
        import random
        rng = random.Random(7)
        px = {"AAA": 12.3456, "BBB": 87.91, "CCC": 431.07}
        held = set()
        d = dt.date(2026, 7, 1)
        for _ in range(120):
            d += dt.timedelta(days=1)
            if d.weekday() >= 5:
                continue
            for t in px:
                px[t] = round(px[t] * (1 + rng.gauss(0, 0.04)), 6)
            ds = d.isoformat()
            if held and rng.random() < 0.4:
                t = rng.choice(sorted(held))
                pf.record_trade("SELL", t, px[t], SRC, TS, WHY, ds, self.cfg, sell_all=True)
                held.discard(t)
            cash = pf.replay(pf.load_ledger()["transactions"], self.cfg)["cash"]
            if cash > 50 and rng.random() < 0.5:
                t = rng.choice(sorted(px))
                pf.record_trade("BUY", t, px[t], SRC, TS, WHY, ds, self.cfg, amount=cash * rng.uniform(0.2, 1))
                held.add(t)
            st = pf.replay(pf.load_ledger()["transactions"], self.cfg)
            pf.mark({t: {"price": px[t], "source": SRC, "timestamp": TS} for t in st["positions"]}, ds, self.cfg)
        errors, _ = self.audit()
        self.assertEqual(errors, [])
        self.assertGreater(len(pf.load_ledger()["transactions"]), 20)


class FeeMigrationTests(Base):
    OLD = [{"effective_from": "2026-01-01", "commission_per_trade": 1.0, "slippage_pct": 0.1}]

    def test_migration_keeps_trades_and_reprices(self):
        import migrate_fees as mf
        new_sched = self.cfg["fees"]["schedule"]
        self.cfg["fees"]["schedule"] = self.OLD
        self.buy(price=100.0, shares=10)
        self.sell(price=110.0, shares=4)
        pf.mark({"NVDA": {"price": 120.0, "source": SRC, "timestamp": TS}}, "2026-10-14", self.cfg)
        before = copy.deepcopy(pf.load_ledger()["transactions"])
        self.cfg["fees"]["schedule"] = new_sched
        self.assertNotEqual(self.audit()[0], [])  # old entries fail under the new fees
        ledger, history = pf.load_ledger(), pf.load_history()
        mf.migrate(self.cfg, ledger, history)
        pf.save_json(pf.LEDGER_PATH, ledger)
        pf.save_json(pf.HISTORY_PATH, history)
        pf.rebuild(self.cfg)
        self.assertEqual(self.audit()[0], [])
        after = pf.load_ledger()["transactions"]
        for a, b in zip(before, after):
            for k in ("id", "date", "action", "ticker", "shares", "quote_price", "rationale"):
                self.assertEqual(a[k], b[k])
        self.assertEqual(after[0]["cash_after"], 10000 - 1000.1)
        self.assertEqual(pf.load_history()["snapshots"][-1]["total_value"], 10000 - 1000.1 + 439.9 + 720.0)
        with self.assertRaises(pf.TradeError):
            mf.migrate(self.cfg, pf.load_ledger(), pf.load_history())


class RepoDataTests(unittest.TestCase):
    def test_committed_data_passes_audit(self):
        cfg = pf.load_config()
        errors, _ = fc.audit(cfg, pf.load_ledger(), pf.load_history(), pf.load_json(pf.PORTFOLIO_PATH, None))
        self.assertEqual(errors, [])
        self.assertEqual(fc.audit_benchmark(cfg, pf.load_benchmark(), pf.load_history())[0], [])


if __name__ == "__main__":
    unittest.main()
