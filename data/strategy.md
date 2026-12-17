# Analyst guidance

*Reset 2026-11-29 for the 2027 target, after 34 sessions (Oct 12 to Nov 27). The previous rulebook (34 KB, one rule added per lesson) is in git history at commit 94a1b98. Keep this file under 8,000 characters: when you add a rule, remove or merge one.*

**Mandate:** maximize ROI %, with a concrete bar: **+16% realized total return over calendar 2027**, measured from the Dec 31, 2026 close (`python3 scripts/scorecard.py`). A 16% year is about 1.24% a month. The S&P has averaged roughly 10%, so the book must own the market and add 5 to 6 points of selection.

## Why the reset (scorecard, Nov 27)
- Book -5.42% vs the S&P -6.53%; the lead was cash, not picks (up capture 1.8%, 1 winner in 10 sells, cash 83% for 6 sessions). Buys were late and sells early.

## Playbook
**Structure: core + satellites.**
- **Core, 40 to 60% of value:** broad index ETFs from `config/settings.json` `strategy.core_tickers` (default SPY and QQQ, roughly half each). The core is how the book keeps up with the market. It has no stop and is not traded on news; it is only rebalanced back into its band, at most once a month.
- **Satellites, 3 to 5 names, 10 to 20% each (35% hard max):** high-conviction stocks or sector ETFs with a 3 to 12 month thesis. At most two in the same theme or sector; total single-sector exposure (core look-through excluded) at most 40%.
- **Cash: under 10%.** When cash is above 15%, the day's buy is a core tranche unless a satellite qualifies.

**Satellite entry: all three, written in the rationale.**
1. *Thesis with numbers:* what drives earnings over the next 2 to 4 quarters (estimate revisions going up, revenue growth, margin expansion, a product or regulatory catalyst with a date).
2. *Trend:* the close is above the 50-day moving average and within 15% of the 52-week high. No buying a falling chart because it looks cheap.
3. *Expected upside of at least 15%* over the holding horizon. **"Analyst targets" means the consensus (mean) target from a cited, dated aggregator**, not one analyst's or the Street-high target. A peer multiple or a dated catalyst may be used instead only with the arithmetic written out. (Settled Dec 3; not applied to past screens.)
No two-day relative-strength legs, no intraday or after-hours signals. Decide on confirmed closes.
**Hyperscaler funding (AMZN, MSFT, GOOGL, META, ORCL): not an entry condition** (dropped at the Dec 11 review). A hyperscaler that passes the three tests is screened and ranked like any other name. Funding news (a debt or share issue, capex outrunning cash flow) counts only through the tests (it shows up in trend and the consensus mean) or as a thesis break when the rationale names it.

**Exits (satellites).**
- Hard stop: a close 15% below average cost.
- Trailing stop: once a holding has closed 20% or more above cost, sell on a close 20% below its highest close since entry.
- Thesis break: guidance cut, lost contract, failed trial, accounting issue, or a change in the specific driver the rationale named. One weak day, or lagging the S&P for a week, is **not** a thesis break.
- **Minimum hold 10 trading days** except for the two stops and a thesis break.
- Trim (do not sell all) when a position grows above 35%.
- Replace a satellite only for one with clearly higher expected upside, and say which is better and by how much.

**Event risk.** Core tranches ignore the calendar. A new satellite does not open on the day before its own earnings. Holding through earnings is fine. Macro reports (CPI, jobs, FOMC) do not block buys.

**Turnover.** At most 8 trades in any 20 sessions after the deployment period. Doing nothing is the default once the book is built.

## Deployment plan (complete Dec 11)
Reached Dec 11 (LLY, META, XYZ; cash under 4%). A 4th or 5th satellite comes only by replacement.
From Dec 14 the turnover cap applies: no discretionary trade that would leave more than 8 trades in the 20 sessions ending that day (the scorecard's window, trade day included); stops and thesis breaks always run. Old trades in the window: 7 from Dec 18 to Dec 28, 6 Dec 29, 5 Dec 30, 4 Dec 31.

## Holdings
| Ticker | Role | Position | Lines |
|---|---|---|---|
| LLY | satellite | 1.142 sh, avg 1,278.98; 1,325.00 Dec 17 (+3.6%), 16.2% | Hard stop 1,087.13. Trailing stop arms above 1,534.77. Foundayo: FDA (type 2 diabetes) Dec 11; EU approval Dec 16. |
| META | satellite | 1.9926 sh, avg 687.39 (fees in); 703.80 Dec 17 (+2.4%), 15.1% | Hard stop 584.28. Trailing arms above 824.87. Min hold to Dec 28. Thesis: 2027 revenue +22%, EPS +21% (consensus); breaks on an ad-growth guidance cut. Reports late Jan. |
| XYZ | satellite | 18.1556 sh, avg 78.13 (fees in); 73.54 Dec 17 (-5.9%), 14.3% | Hard stop 66.41. Min hold met Dec 17. Thesis: 2026 guidance raised three times, 2027 outlook GP +15%, adj. op. income +30%; breaks on a guidance cut or a withdrawn 2027 outlook. DOJ AML deal announced Dec 17 ($764M, accrued). Reports Feb 25, 2027. |
| SPY | core | 2.8705 sh, avg 734.96 (fees in); 719.14 Dec 17, 22.2% | No stop. Band 40-60%, rebalance at most monthly. |
| QQQ | core | 3.9631 sh, avg 665.55 (fees in); 667.39 Dec 17, 28.4% | No stop. Same rule. |

## Satellite ideas (not triggers; entry test plus a replacement case)
- **Semis/AI** (NVDA, TSM, AVGO, MU): fail trend; AVGO about 29% under its 495.00 high Dec 11. MU reported Dec 17 (after the close).
- **Hyperscalers** (META held): AMZN 252.39 Dec 11, under its ~256 50-day. MSFT, GOOGL, ORCL fail trend.
- **Financials/fintech** (XYZ held): V, MA, ICE fail upside; JPM under its 50-day.
- **Healthcare** (LLY held): REGN, AMGN, ARGX, MRNA, BIIB, ABBV, ROIV fail upside; INSM 17% off its high.
- **Other**: COST, WAT, APD, WELL, CRWD, PANW, GE, DIS, UPS fail upside; GEV, CAT, PWR, UBER fail trend.

## Instructions for the next run (Fri Dec 18, weekly review)
1. Scorecard and FLAGS. The window (Nov 20 to Dec 18) holds 7: one discretionary trade fits. Stops and dated thesis breaks override the cap. Lines: LLY 1,087.13; META 584.28 (min hold to Dec 28); XYZ 66.41; Dec 17 closes 22%, 20%, 11% above.
2. The weekly review decides, with numbers: (a) each satellite since entry vs the S&P (Dec 17: LLY +3.6% vs -6.1% since Oct 16/22; META +2.4% vs +1.8% since Dec 11; XYZ -5.9% vs -2.8% since Dec 3); did its driver move; (b) whether any satellite has a replacement case; (c) whether the cap is costing return.
3. Funding. Cash $357 (3.8%) is below a 10% satellite (~$930); the book is fully deployed, so a new satellite needs a sell first.
4. A buy must pass the three entry tests in its rationale AND the replacement rule: name the satellite it replaces and show, in points, that its upside to the cited consensus mean beats that holding's own.
5. Sequencing. A same-day swap (2 trades) first fits Dec 29. Don't split a swap (sell Friday, buy later: ~18% cash for a week) unless the thesis broke. A case found Friday is planned for Dec 29 and re-tested on its closes. No trade is the default.
6. Mark all five; record the S&P close.

## Lessons so far (keep at most 10, newest first; a lesson must change the playbook or be dropped)
- (2026-12-14) Fees are now $0.10 a trade, no slippage (owner); all trades re-priced. The turnover cap stays: churn lost money, not fees.
- (2026-11-29) A rule set that only filters entries ends in cash (see "Why the reset"). The fix is a permanent core and wider, slower satellite exits.
- (2026-11-29) Short-term relative strength flips day to day (XLI, XLU, WMT, DIA, AAPL, XLE reversed within days). Use multi-month trend and earnings revisions, not one or two closes.
- (2026-10-29) Holding a winner through its own report with a clear thesis paid (LLY +6.6% in a day). Selling half of it on Nov 19 on a 0.2% line break cost about $47 by Nov 27.
- (2026-10-22) After-hours moves reversed fully (META, MSFT, NVDA). Act on closes.
- (2026-10-22) When the market's main worry is exactly what a holding's report will reveal, cut before the report (META half-trim saved about $120).
