# Analyst guidance

*Reset 2026-11-29 for the 2027 target, after 34 sessions (Oct 12 to Nov 27). The previous rulebook (34 KB, one rule added per lesson) is in git history at commit 94a1b98. Keep this file under 8,000 characters: when you add a rule, remove or merge one.*

**Mandate:** maximize ROI %, with a concrete bar: **+16% realized total return over calendar 2027**, measured from the Dec 31, 2026 close (`python3 scripts/scorecard.py`). A 16% year is about 1.24% a month. The S&P has averaged roughly 10%, so the book must own the market and add 5 to 6 points of selection.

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
**Hyperscaler funding (AMZN, MSFT, GOOGL, META, ORCL): not an entry condition** (dropped Dec 11). A hyperscaler that passes the three tests is screened and ranked like any other name. Funding news (a debt or share issue, capex outrunning cash flow) counts only through the tests (it shows up in trend and the consensus mean) or as a thesis break when the rationale names it.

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
Turnover cap: no discretionary trade that would leave more than 8 trades in the 20 sessions ending that day (scorecard window, trade day included); stops and thesis breaks always run. Old trades in the window: 6 Dec 29, 5 Dec 30, 4 Dec 31, 3 Jan 4, 2 Jan 5.

## Holdings
| Ticker | Role | Position | Lines |
|---|---|---|---|
| LLY | satellite | 1.142 sh, avg 1,278.98; 1,346.24 Dec 28 (+5.3%), 16.2% | Hard stop 1,087.13. Trailing arms above 1,534.77. Foundayo: FDA (T2D) Dec 11, EU Dec 16. Mean $1,485.92 (MarketBeat Dec 28) +10.4%; StockAnalysis $1,510 (Dec 10) +12.2%. |
| META | satellite | 1.9926 sh, avg 687.39; 729.11 Dec 28 (+6.1%), 15.3% | Hard stop 584.28. Trailing arms above 824.87. Min hold done. Thesis: 2027 revenue +22%, EPS +21%; breaks on an ad-growth guidance cut. Reports late Jan. Mean $830.65 (MarketBeat Dec 28) +13.9%. |
| XYZ | satellite | 18.1556 sh, avg 78.13; 74.79 Dec 28 (-4.3%), 14.3% | Hard stop 66.41. Thesis: 2026 guidance raised three times, 2027 outlook GP +15%, adj. op. income +30%; breaks on a guidance cut or withdrawn 2027 outlook. DOJ deal (accrued) and $150M insurer-paid derivative settlement (Dec 28) are not breaks. Reports Feb 25. Mean $101.50 (MarketBeat Dec 26) +35.7%. |
| SPY | core | 2.8705 sh, avg 734.96; 738.58 Dec 28, 22.3% | No stop. Band 40-60%, rebalance at most monthly. |
| QQQ | core | 3.9631 sh, avg 665.55; 678.67 Dec 28, 28.3% | No stop. Same rule. |

## Satellite ideas (not triggers; entry test plus a replacement case)
- **Hyperscalers** (META held): AMZN 274.04 Dec 28, 4.6% under its 287.20 high; mean $322.96 (MarketBeat Dec 28) +17.9%, $327.20 (StockAnalysis Dec 21) +19.4%. 50-day not confirmed. Only open replacement case (vs LLY); Dec 28 gap 7.5 pts (MarketBeat) or 7.2 (StockAnalysis), under the 9-pt bar. MSFT, GOOGL, ORCL fail trend.
- **Semis/AI** (NVDA, TSM, AVGO, MU): fail trend; MU -6.2% Dec 18 after its report.
- **Financials/fintech** (XYZ held): V, MA, ICE fail upside; JPM under its 50-day.
- **Healthcare** (LLY held): REGN, AMGN, ARGX, MRNA, BIIB, ABBV, ROIV fail upside; INSM 17% off its high.
- **Other**: COST, WAT, APD, WELL, CRWD, PANW, GE, DIS, UPS fail upside; GEV, CAT, PWR, UBER fail trend.

## Instructions for the next run (Tue Dec 29)
1. Scorecard and FLAGS. Window (Dec 1 to Dec 29) holds 6 old trades: a same-day swap (8) fits from today. Other sells only on STOP_HIT, TRAIL_HIT or a dated thesis break. Lines: LLY 1,087.13; META 584.28; XYZ 66.41.
2. **Replacement test, AMZN for LLY**, on Dec 29 closes. Re-fetch, dated, from **one aggregator for both** (MarketBeat; StockAnalysis as a check): LLY and AMZN consensus means; AMZN's 50-day average and 52-week high (cite the page). Swap only if all hold: (a) AMZN close above its 50-day; (b) within 15% of its 52-week high; (c) AMZN upside at least 15%; (d) AMZN upside minus LLY upside at least 9 pts on the same aggregator. Dec 28 preview: AMZN +17.9% vs LLY +10.4% = 7.5 pts, so (d) fails unless the means move. Any test failing or unconfirmed: hold. If all pass: sell all LLY, then buy AMZN with the proceeds at the Dec 29 close, numbers in the rationale.
3. No other trade; cash $357 (3.8%).
4. Calendar (NYSE): Jan 1 closed. Dec 31's close is the 2027 baseline: no trade may leave cash above 10% at that close.
5. Mark all holdings; record the S&P close.

## Lessons so far (keep at most 10, newest first; a lesson must change the playbook or be dropped)
- (2026-12-14) Fees are now $0.10 a trade, no slippage (owner); all trades re-priced. The turnover cap stays: churn lost money, not fees.
- (2026-11-29) A rule set that only filters entries ends in cash (Nov 27: up capture 1.8%, 1 winner in 10 sells, cash 83%). The fix is a permanent core and wider, slower satellite exits.
- (2026-11-29) Short-term relative strength flips day to day (XLI, XLU, WMT, DIA, AAPL, XLE reversed within days). Use multi-month trend and earnings revisions, not one or two closes.
- (2026-10-29) Holding a winner through its own report with a clear thesis paid (LLY +6.6% in a day). Selling half of it on Nov 19 on a 0.2% line break cost about $47 by Nov 27.
- (2026-10-22) After-hours moves reversed fully (META, MSFT, NVDA). Act on closes.
- (2026-10-22) When the market's main worry is exactly what a holding's report will reveal, cut before the report (META half-trim saved about $120).
