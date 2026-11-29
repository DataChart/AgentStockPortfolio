#!/usr/bin/env python3
"""Strategy scorecard: where the book stands against its target and its guardrails.

Read-only. It replays the ledger and history the same way the engine does and
prints what the analyst needs at the start of every run:

  - return since inception against the S&P 500, and up/down capture
  - pace against the annual target (config "strategy"), from the target year's baseline
  - cash weight, position weights, stops and trailing stops, days held
  - realized win rate, turnover and fee drag
  - FLAGS: guardrails that need action on this run

Usage:
  scorecard.py            # text report
  scorecard.py --json     # the same numbers as JSON
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portfolio as pf  # noqa: E402

DEFAULTS = {
    "annual_return_target_pct": 16.0,
    "target_year": 2027,
    "max_cash_pct": 10.0,
    "deploy_cash_above_pct": 15.0,
    "core_weight_pct": [40.0, 60.0],
    "core_tickers": ["SPY", "VOO", "IVV", "VTI", "QQQ", "QQQM", "RSP", "IWM", "DIA"],
    "max_position_pct": 35.0,
    "max_positions": 7,
    "satellite_stop_pct": 15.0,
    "trail_after_gain_pct": 20.0,
    "trailing_stop_pct": 20.0,
    "min_hold_trading_days": 10,
    "max_trades_per_20_days": 8,
}


def rules(cfg: dict) -> dict:
    return {**DEFAULTS, **(cfg.get("strategy") or {})}


def pct(a: float, b: float) -> float | None:
    return round((a / b - 1) * 100, 2) if b else None


def open_since(txs: list[dict], ticker: str) -> str | None:
    """Date the current open position in `ticker` was first bought (after it was last flat)."""
    shares, start = 0.0, None
    for tx in txs:
        if tx["ticker"] != ticker:
            continue
        if tx["action"] == "BUY":
            if shares <= 1e-9:
                start = tx["date"]
            shares += tx["shares"]
        else:
            shares -= tx["shares"]
            if shares <= 1e-9:
                start = None
    return start


def capture(snaps: list[dict], bench: dict[str, float]) -> dict:
    """Sum of book daily returns over the sum of S&P daily returns, on up and down S&P days."""
    up = dn = bu = bd = 0.0
    for a, b in zip(snaps, snaps[1:]):
        if a["date"] not in bench or b["date"] not in bench:
            continue
        r = b["total_value"] / a["total_value"] - 1
        m = bench[b["date"]] / bench[a["date"]] - 1
        if m > 0:
            up, bu = up + r, bu + m
        elif m < 0:
            dn, bd = dn + r, bd + m
    return {"up_capture_pct": round(up / bu * 100, 1) if bu else None,
            "down_capture_pct": round(dn / bd * 100, 1) if bd else None}


def scorecard(cfg: dict, ledger: dict, history: dict, benchmark: dict) -> dict:
    R = rules(cfg)
    txs = ledger["transactions"]
    snaps = history["snapshots"]
    if not snaps:
        return {"error": "no snapshots yet"}
    last = snaps[-1]
    today = last["date"]
    total = last["total_value"]
    state = pf.replay(txs, cfg, upto_date=today)
    bench = {c["date"]: c["close"] for c in benchmark.get("closes", [])}
    dates = [s["date"] for s in snaps]
    flags: list[str] = []

    # --- returns vs the S&P since inception
    first_b = next((d for d in dates if d in bench), None)
    spx_since = pct(bench[today], bench[first_b]) if first_b and today in bench else None
    book_since = pct(total, cfg["starting_cash"])
    out = {
        "as_of": today,
        "total_value": total,
        "return_since_inception_pct": book_since,
        "sp500_since_inception_pct": spx_since,
        "excess_vs_sp500_pts": round(book_since - spx_since, 2) if spx_since is not None else None,
        **capture(snaps, bench),
    }
    recent = snaps[-21:]
    rc = capture(recent, bench)
    out["last_20_sessions"] = {
        "book_pct": pct(recent[-1]["total_value"], recent[0]["total_value"]),
        "sp500_pct": (pct(bench[recent[-1]["date"]], bench[recent[0]["date"]])
                      if recent[0]["date"] in bench and recent[-1]["date"] in bench else None),
        **rc,
    }

    # --- pace against the annual target
    year = int(R["target_year"])
    target = float(R["annual_return_target_pct"])
    base = [s for s in snaps if s["date"] < f"{year}-01-01"]
    pace = {"target_year": year, "target_pct": target}
    if today < f"{year}-01-01":
        pace["status"] = "pre-season"
        pace["note"] = (f"The {year} baseline is the last close before {year}-01-01. "
                        f"Be fully invested by then; a {target:.0f}% year needs about "
                        f"{((1 + target / 100) ** (1 / 12) - 1) * 100:.2f}% a month.")
    elif base:
        b0 = base[-1]
        elapsed = (dt.date.fromisoformat(today) - dt.date(year, 1, 1)).days + 1
        frac = min(elapsed / 365.0, 1.0)
        on_pace = b0["total_value"] * (1 + target / 100) ** frac
        ytd = pct(total, b0["total_value"])
        pace.update({
            "status": "in-season",
            "baseline_date": b0["date"],
            "baseline_value": b0["total_value"],
            "ytd_pct": ytd,
            "on_pace_value": round(on_pace, 2),
            "gap_to_pace_pct": pct(total, on_pace),
            "sp500_ytd_pct": (pct(bench[today], bench[b0["date"]])
                              if today in bench and b0["date"] in bench else None),
            "needed_rest_of_year_pct": (round(((b0["total_value"] * (1 + target / 100)) / total - 1) * 100, 2)
                                        if frac < 1 else None),
        })
        if pace["gap_to_pace_pct"] is not None and pace["gap_to_pace_pct"] < -5:
            flags.append(f"BEHIND_PACE: {pace['gap_to_pace_pct']:+.2f}% vs the {target:.0f}% path; "
                         "review what is not working, don't swing for it")
    out["pace"] = pace

    # --- cash and positions
    cash_pct = round(state["cash"] / total * 100, 2) if total else 0.0
    out["cash"] = state["cash"]
    out["cash_pct"] = cash_pct
    if cash_pct > R["deploy_cash_above_pct"]:
        flags.append(f"DEPLOY_CASH: cash is {cash_pct:.1f}% (> {R['deploy_cash_above_pct']:.0f}%); "
                     "today's buy is a core tranche unless a satellite qualifies")
    prices = last.get("prices", {})
    core = set(R["core_tickers"])
    positions = []
    core_pct = 0.0
    for t, pos in sorted(state["positions"].items()):
        price = prices.get(t, {}).get("price")
        value = pos["shares"] * price if price else pos["cost_basis"]
        weight = round(value / total * 100, 2)
        since = open_since(txs, t)
        held_snaps = [s for s in snaps if since and s["date"] >= since and t in s.get("prices", {})]
        high = max([s["prices"][t]["price"] for s in held_snaps] or [price or 0])
        avg = pos["cost_basis"] / pos["shares"]
        gain = pct(value, pos["cost_basis"])
        is_core = t in core
        p = {
            "ticker": t, "role": "core" if is_core else "satellite",
            "weight_pct": weight, "avg_cost": round(avg, 4), "last": price,
            "gain_pct": gain, "high_close": high,
            "off_high_pct": pct(price, high) if price and high else None,
            "open_since": since,
            "trading_days_held": len([d for d in dates if since and d > since]),
        }
        if is_core:
            core_pct += weight
        else:
            p["hard_stop"] = round(avg * (1 - R["satellite_stop_pct"] / 100), 4)
            if high >= avg * (1 + R["trail_after_gain_pct"] / 100):
                p["trailing_stop"] = round(high * (1 - R["trailing_stop_pct"] / 100), 4)
            if price is not None and price <= p["hard_stop"]:
                flags.append(f"STOP_HIT: {t} {price} <= stop {p['hard_stop']} ({R['satellite_stop_pct']:.0f}% below cost)")
            if price is not None and "trailing_stop" in p and price <= p["trailing_stop"]:
                flags.append(f"TRAIL_HIT: {t} {price} <= trailing stop {p['trailing_stop']}")
            p["sell_locked"] = p["trading_days_held"] < R["min_hold_trading_days"]
        if weight > R["max_position_pct"] + 5:
            flags.append(f"OVERWEIGHT: {t} is {weight:.1f}% (> {R['max_position_pct']:.0f}% + 5); trim")
        positions.append(p)
    out["positions"] = positions
    out["core_pct"] = round(core_pct, 2)
    lo, hi = R["core_weight_pct"]
    if core_pct < lo and cash_pct > R["max_cash_pct"]:
        flags.append(f"CORE_LIGHT: core is {core_pct:.1f}% (target {lo:.0f}-{hi:.0f}%)")
    if len(positions) > R["max_positions"]:
        flags.append(f"TOO_MANY_POSITIONS: {len(positions)} > {R['max_positions']}")

    # --- realized results, turnover and fees
    sells = [t for t in txs if t["action"] == "SELL" and "realized_pl" in t]
    wins = [t for t in sells if t["realized_pl"] > 0]
    out["realized"] = {
        "sells": len(sells), "winners": len(wins),
        "win_rate_pct": round(len(wins) / len(sells) * 100, 1) if sells else None,
        "total_pl": round(sum(t["realized_pl"] for t in sells), 2),
        "avg_winner": round(sum(t["realized_pl"] for t in wins) / len(wins), 2) if wins else None,
        "avg_loser": (round(sum(t["realized_pl"] for t in sells if t["realized_pl"] <= 0)
                            / (len(sells) - len(wins)), 2) if len(sells) > len(wins) else None),
    }
    window = dates[-20:]
    recent_tx = [t for t in txs if window and t["date"] >= window[0]]
    fees_20 = sum(t["commission"] + t["slippage_cost"] for t in recent_tx)
    out["turnover"] = {
        "trades_last_20_sessions": len(recent_tx),
        "fees_last_20_sessions": round(fees_20, 2),
        "fees_annualized_pct_of_value": round(fees_20 / total * 100 * 252 / max(len(window), 1), 2) if total else None,
        "fees_total": state["fees_paid"],
    }
    if len(recent_tx) > R["max_trades_per_20_days"]:
        flags.append(f"TURNOVER: {len(recent_tx)} trades in 20 sessions (> {R['max_trades_per_20_days']})")
    out["flags"] = flags
    return out


def render(sc: dict) -> str:
    if "error" in sc:
        return sc["error"]
    L = [f"Scorecard as of {sc['as_of']}: value ${sc['total_value']:,.2f}"]
    L.append(f"  Since inception: book {sc['return_since_inception_pct']:+.2f}%  "
             f"S&P {sc['sp500_since_inception_pct'] if sc['sp500_since_inception_pct'] is not None else 'n/a'}%  "
             f"excess {sc['excess_vs_sp500_pts']} pts")
    L.append(f"  Capture since inception: up {sc['up_capture_pct']}%  down {sc['down_capture_pct']}%  "
             f"(last 20: up {sc['last_20_sessions']['up_capture_pct']}%  down {sc['last_20_sessions']['down_capture_pct']}%)")
    p = sc["pace"]
    if p["status"] == "pre-season":
        L.append(f"  Target {p['target_pct']:.0f}% in {p['target_year']}: {p['note']}")
    else:
        L.append(f"  {p['target_year']} YTD {p['ytd_pct']:+.2f}% (S&P {p['sp500_ytd_pct']}%)  on-pace value "
                 f"${p['on_pace_value']:,.2f}  gap {p['gap_to_pace_pct']:+.2f}%")
    L.append(f"  Cash ${sc['cash']:,.2f} ({sc['cash_pct']:.1f}%)  core {sc['core_pct']:.1f}%")
    for q in sc["positions"]:
        extra = ""
        if q["role"] == "satellite":
            extra = f" stop {q['hard_stop']}"
            if "trailing_stop" in q:
                extra += f" trail {q['trailing_stop']}"
            if q["sell_locked"]:
                extra += " (min hold: sell only on a stop or broken thesis)"
        L.append(f"  {q['ticker']:6} {q['role']:9} {q['weight_pct']:5.1f}%  gain {q['gain_pct']:+.2f}%  "
                 f"off high {q['off_high_pct']}%  held {q['trading_days_held']}d{extra}")
    r, t = sc["realized"], sc["turnover"]
    L.append(f"  Realized: {r['winners']}/{r['sells']} winners, ${r['total_pl']:,.2f} "
             f"(avg win {r['avg_winner']}, avg loss {r['avg_loser']})")
    L.append(f"  Turnover: {t['trades_last_20_sessions']} trades / 20 sessions, fees ${t['fees_last_20_sessions']} "
             f"(~{t['fees_annualized_pct_of_value']}% a year)")
    L.append("FLAGS: " + ("none" if not sc["flags"] else ""))
    L += [f"  - {f}" for f in sc["flags"]]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    cfg = pf.load_config()
    sc = scorecard(cfg, pf.load_ledger(), pf.load_history(), pf.load_benchmark())
    print(json.dumps(sc, indent=2) if args.json else render(sc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
