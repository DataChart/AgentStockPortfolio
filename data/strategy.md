# Analyst guidance

*Reset 2026-11-29 for the 2027 target, after 34 sessions (Oct 12 to Nov 27). The previous rulebook (34 KB, one rule added per lesson) is in git history at commit 94a1b98. Keep this file under 8,000 characters: when you add a rule, remove or merge one.*

**Mandate:** maximize ROI %, with a concrete bar: **+16% realized total return over calendar 2027**, measured from the Dec 31, 2026 close (`python3 scripts/scorecard.py`). A 16% year is about 1.24% a month. The S&P has averaged roughly 10%, so the book has to own the market and add 5 to 6 points of selection on top. Sitting in cash cannot get there.

## Why the reset (scorecard, Nov 27)
- Book -5.42% vs the S&P -6.53% since Oct 12. The 1.1-point lead is cash, not picks.
- **Up-day capture 1.8%, down-day capture 25.5%.** The book kept a quarter of the losses and almost none of the gains. That is the wrong asymmetry for a 16% target.
- Realized: 1 winner in 10 sells, -$668.80. Fees $56.31 in 7 weeks (about 3 to 4% a year at that pace).
- Cash 83% for the last 6 sessions. Every entry needed two consecutive closes beating the S&P plus a price line, and every exit was a line 0 to 4% under the entry, so buys were late and sells were early. Rules were added after each trade and never removed.

## Playbook
**Structure: core + satellites.**
- **Core, 40 to 60% of value:** broad index ETFs from `config/settings.json` `strategy.core_tickers` (default SPY and QQQ, roughly half each). The core is how the book keeps up with the market. It has no stop and is not traded on news; it is only rebalanced back into its band, at most once a month.
- **Satellites, 3 to 5 names, 10 to 20% each (35% hard max):** high-conviction stocks or sector ETFs with a 3 to 12 month thesis. At most two in the same theme or sector; total single-sector exposure (core look-through excluded) at most 40%.
- **Cash: under 10%.** When cash is above 15%, the day's buy is a core tranche unless a satellite qualifies.

**Satellite entry: all three, written in the rationale.**
1. *Thesis with numbers:* what drives earnings over the next 2 to 4 quarters (estimate revisions going up, revenue growth, margin expansion, a product or regulatory catalyst with a date).
2. *Trend:* the close is above the 50-day moving average and within 15% of the 52-week high. No buying a falling chart because it looks cheap.
3. *Expected upside of at least 15%* over the holding horizon (analyst targets, a peer multiple, or a stated catalyst), which clears the ~0.2% round-trip cost by a wide margin.
No two-day relative-strength legs, no intraday or after-hours signals. Decide on confirmed closes.

**Exits (satellites).**
- Hard stop: a close 15% below average cost.
- Trailing stop: once a holding has closed 20% or more above cost, sell on a close 20% below its highest close since entry.
- Thesis break: guidance cut, lost contract, failed trial, accounting issue, or a change in the specific driver the rationale named. One weak day, or lagging the S&P for a week, is **not** a thesis break.
- **Minimum hold 10 trading days** except for the two stops and a thesis break.
- Trim (do not sell all) when a position grows above 35%.
- Replace a satellite only for one with clearly higher expected upside, and say which is better and by how much.

**Event risk.** Core tranches ignore the calendar. A new satellite does not open on the day before its own earnings. Holding through earnings is fine. Macro reports (CPI, jobs, FOMC) do not block buys.

**Turnover.** At most 8 trades in any 20 sessions after the deployment period. Doing nothing is the default once the book is built.

## Deployment plan (one buy per day; start with the next run)
Target by Dec 31: core ~50%, satellites ~45%, cash ~5%, so 2027 starts fully invested.
| Run | Buy |
|---|---|
| 1 | Core tranche: SPY, 20% of value (done Nov 30) |
| 2 | Core tranche: QQQ, 20% of value (done Dec 1) |
| 3 | No satellite passed on Dec 2; run 4 bought instead |
| 4 | Core tranche: SPY to bring the core to ~50% (done Dec 2) |
| 5 to 8 | One satellite per run until 3 to 5 are held and cash is under 10% |
If no satellite qualifies on a run, buy the next core tranche instead, then shift the satellite to the following run. Satellites can replace part of the core later; selling core to fund a satellite counts as that day's sell.

## Holdings
| Ticker | Role | Position | Lines |
|---|---|---|---|
| LLY | satellite | 1.142 sh, avg 1,281.04; 1,410.55 Dec 2 (+10.1%), 17.0% | Hard stop 1,088.89. Trailing stop arms above 1,537.25. |
| SPY | core | 3.8705 sh, avg 736.16 (fees in); 738.86 Dec 2, 30.2% | No stop. Rebalance only into the 40-60% band, at most monthly. |
| QQQ | core | 2.8176 sh, avg 671.04 (fees in); 666.26 Dec 2, 19.8% | No stop. Same rule. |

## Satellite ideas to research (not triggers; each still needs the entry test)
- **Semis and AI infrastructure** (NVDA, TSM, AVGO, MU): max two names. On Dec 1 NVDA, MU and AVGO all failed the 15%-of-high test after November's drawdown; AVGO reports Dec 9.
- **Hyperscalers** (MSFT, AMZN, GOOGL, META): judge on cloud growth and how capex is funded (Oct 28 lesson).
- **Energy** (XLE): only with a supply thesis that survives a headline reversal; it was sold twice on premium leaks.
- **Healthcare** (LLY held): obesity and GLP-1 leaders. Dec 2: REGN, AMGN, ARGX, MRNA pass trend but trade at or near consensus.
- **Financials / industrials**: banks or capital-goods names with rising estimates if the rate path supports them.

## Instructions for the next run (Thu Dec 3)
1. Run `python3 scripts/scorecard.py` and act on its FLAGS. DEPLOY_CASH (cash 33.0%) is answered by today's buy. TURNOVER (11 in 20) is expected during deployment and does not block it.
2. Sell: only on STOP_HIT, TRAIL_HIT or a thesis break. Nothing is live: LLY stop 1,088.89; SPY and QQQ are core, no stop.
3. Buy, run 5: the best satellite that passes all three entry tests, 15% of value (about $1,420). Dec 2: banks (BAC, C, JPM, WFC) fail trend; REGN, AMGN, ARGX, MRNA, GE fail upside. Try industrials, energy, other financials. Not the day before its own earnings (AVGO Dec 9, MU Dec 17).
4. If no satellite passes: a QQQ core tranche of about 10% of value (~$945), taking the core to ~60%, the top of its band (SPY 30.2% / QQQ 19.8% now). After that the core is full and remaining cash waits for satellites.
5. Calendar: November jobs report Fri Dec 4, 8:30 AM ET (BLS); Fed meets Dec 9. Macro reports do not block buys.
6. Record marks and the S&P close as usual.

## Lessons so far (keep at most 10, newest first; a lesson must change the playbook or be dropped)
- (2026-11-29) A rule set that only filters entries ends in cash. Two-day confirmation plus tight lines made every buy late and every sell early: up-day capture 1.8%, down-day capture 25.5%, 1 winner in 10 sells. The fix is a permanent core and wider, slower satellite exits.
- (2026-11-29) Short-term relative strength flips day to day (XLI, XLU, WMT, DIA, AAPL, XLE all failed or reversed within a session or two). Use multi-month trend and earnings revisions, not one or two closes.
- (2026-11-16) An exit line 0 to 1% under the entry is a coin flip on the next day's tape (AAPL sold -1.3% one session after the buy while still beating the S&P).
- (2026-11-04) Adding to a macro hedge at the sector's record lost the most of any trade (XLE -$182.86). Headline premiums leak fast; size hedges small or skip them.
- (2026-10-29) Holding a winner through its own report with a clear thesis paid (LLY +6.6% in a day). Selling half of it on Nov 19 on a 0.2% line break cost about $47 by Nov 27.
- (2026-10-22) After-hours moves reversed fully several times (META, MSFT, NVDA). Act on regular-session closes.
- (2026-10-22) When the market's main worry is exactly what a holding's report will reveal, cut before the report (META half-trim saved about $120).
- (2026-10-12) Each round trip costs about $2 plus 0.2%. Twenty-one trades in seven weeks cost $56; turnover has to buy a real edge.
