#!/usr/bin/env python3
"""One-off fee migration, requested by the portfolio owner on 2026-12-14.

The owner replaced the original fee model ($1.00 commission plus 0.10% slippage
per trade) with a flat $0.10 per trade and no percentage fee, applied
retroactively. Every existing trade is kept: same id, date, action, ticker,
share count, quoted price, sources, rationale and fact-check result. Only the
fields the fee model produces are recomputed (fill price, gross, commission,
slippage, cash change, cash after, realized P/L), so the hash chain is rebuilt
once. Daily snapshots keep their prices and share counts; their cash, total
value and return are recomputed from the re-priced ledger.

The run is recorded in data/ledger.json under "fee_migrations" with the old
and new chain heads, so the change is visible and the previous ledger can be
recovered from git. It refuses to run twice for the same migration id.

Usage: migrate_fees.py [--dry-run]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portfolio as pf  # noqa: E402

MIGRATION_ID = "2026-12-14-flat-10c"


def migrate(cfg: dict, ledger: dict, history: dict) -> dict:
    txs = ledger["transactions"]
    if any(m.get("id") == MIGRATION_ID for m in ledger.get("fee_migrations", [])):
        raise pf.TradeError(f"migration {MIGRATION_ID} already applied")
    old_head = txs[-1]["hash"] if txs else pf.GENESIS_HASH
    old_fees = pf.money(sum(t["commission"] + t["slippage_cost"] for t in txs))

    prev_hash = pf.GENESIS_HASH
    for i, tx in enumerate(txs):
        f = pf.fill(tx["action"], tx["quote_price"], tx["shares"], cfg, tx["date"])
        for k in ("exec_price", "gross", "commission", "slippage_cost", "cash_delta"):
            tx[k] = f[k]
        before = pf.replay(txs[:i], cfg)
        after = pf.replay(txs[: i + 1], cfg)
        tx["cash_after"] = after["cash"]
        if tx["action"] == "SELL":
            tx["realized_pl"] = pf.money(after["realized_pl"] - before["realized_pl"])
        tx["prev_hash"] = prev_hash
        tx["hash"] = pf.tx_hash(tx)
        prev_hash = tx["hash"]

    for s in history["snapshots"]:
        state = pf.replay(txs, cfg, upto_date=s["date"])
        s["cash"] = state["cash"]
        s["total_value"] = pf.money(state["cash"] + s["holdings_value"])
        s["return_pct"] = round((s["total_value"] / cfg["starting_cash"] - 1) * 100, 2)

    new_fees = pf.money(sum(t["commission"] + t["slippage_cost"] for t in txs))
    record = {
        "id": MIGRATION_ID,
        "date": "2026-12-14",
        "requested_by": "portfolio owner",
        "request": "Reduce the fees to 10 cents per trade with no percentage fee; keep all existing "
                   "trades but adjust the return, valuation and strategy to reflect the change.",
        "old_fee_model": {"commission_per_trade": 1.0, "slippage_pct": 0.1},
        "new_fee_model": {"commission_per_trade": 0.1, "slippage_pct": 0.0},
        "trades_repriced": len(txs),
        "snapshots_revalued": len(history["snapshots"]),
        "fees_before": old_fees,
        "fees_after": new_fees,
        "old_head_hash": old_head,
        "new_head_hash": prev_hash,
        "unchanged": "ids, dates, actions, tickers, share counts, quoted prices, price sources, "
                     "rationales and fact-check results",
    }
    ledger.setdefault("fee_migrations", []).append(record)
    return record


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    cfg = pf.load_config()
    ledger, history = pf.load_ledger(), pf.load_history()
    try:
        rec = migrate(cfg, ledger, history)
    except pf.TradeError as e:
        print(f"REJECTED: {e}", file=sys.stderr)
        return 1
    print(f"re-priced {rec['trades_repriced']} trades and {rec['snapshots_revalued']} snapshots; "
          f"fees ${rec['fees_before']:,.2f} -> ${rec['fees_after']:,.2f}")
    if args.dry_run:
        return 0
    pf.save_json(pf.LEDGER_PATH, ledger)
    pf.save_json(pf.HISTORY_PATH, history)
    p = pf.rebuild(cfg)
    print(f"value ${p['total_value']:,.2f} ({p['return_pct']:+.2f}%), cash ${p['cash']:,.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
