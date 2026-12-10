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
| 5 | Satellite: XYZ, 15% of value (done Dec 3) |
| 6 | No satellite passed on Dec 4; QQQ fallback tranche, ~8% (done Dec 4) |
| 7 | No satellite passed Dec 7, 8, 9 or 10 (AMZN skipped by written rule Dec 8 to 10); no trade |
| 7 to 8 | One satellite per run, funded by a SPY trim (that day's sell), until 3 to 5 are held |
Selling core to fund a satellite counts as that day's sell.

## Holdings
| Ticker | Role | Position | Lines |
|---|---|---|---|
| LLY | satellite | 1.142 sh, avg 1,281.04; 1,369.98 Dec 10 (+6.9%), 17.2% | Hard stop 1,088.89. Trailing stop arms above 1,537.25. |
| XYZ | satellite | 18.1556 sh, avg 78.25 (fees in); 73.70 Dec 10 (-5.8%), 14.7% | Hard stop 66.515 (scorecard). Min hold to Dec 17. Thesis: 2026 guidance raised three times, 2027 outlook GP +15%, adj. op. income +30%; breaks on a guidance cut or a withdrawn 2027 outlook. Reports Feb 25, 2027. |
| SPY | core | 3.8705 sh, avg 736.16 (fees in); 703.50 Dec 10, 30.0% | No stop. Band 40-60%, rebalance at most monthly. |
| QQQ | core | 3.9631 sh, avg 666.67 (fees in); 632.60 Dec 10, 27.6% | No stop. Same rule. |

## Satellite ideas to research (not triggers; each still needs the entry test)
- **Semis and AI infrastructure** (NVDA, TSM, AVGO, MU): max two. All fail trend; AVGO 322.66 Dec 10 is 34.8% under its 495.00 high. MU reports Dec 17.
- **Hyperscalers**: AMZN passed the three numbers Dec 8 and 9, then closed 249.89 Dec 10, under its ~256 50-day (fail). META 16.7% off its high Dec 10. MSFT, GOOGL fail trend. Funding rule: see instruction 3.
- **Financials / fintech** (XYZ held): V, MA, ICE fail upside; JPM under its 50-day. Max one more.
- **Healthcare** (LLY held): REGN, AMGN, ARGX, MRNA, BIIB, ABBV, ROIV fail upside; INSM 17% off its high.
- **Other**: CRWD, PANW, FTNT, GE, DIS, UPS, MSI, TGT, APP, LYV, COST, WAT, APD, WELL fail upside; GEV, CAT, PWR, UBER fail trend.

## Instructions for the next run (Fri Dec 11, weekly review)
1. Scorecard and FLAGS. Expect only TURNOVER (deployment is exempt).
2. Sell: only on STOP_HIT, TRAIL_HIT or a thesis break. Lines: LLY 1,088.89; XYZ 66.515 (min hold to Dec 17). SPY and QQQ have no stop.
3. **Weekly review (analyst, before research) must decide, in writing:**
   a. **Hyperscaler funding (AMZN skip expires today).** Either (i) make it a fourth entry condition for every hyperscaler (AMZN, MSFT, GOOGL, META, ORCL) with a measurable test and source, or (ii) drop it. No third option: if (ii), AMZN is screened like any other name today. Write the outcome into the playbook and into instruction 5 before research starts.
   b. Satellite table: return since entry vs the S&P, and the named driver.
   c. Which entry test blocks most (upside or distance from the high) over the Dec 2 to 11 screens; change one only with named cases.
4. Buy, run 7 again: the best satellite passing all entry tests on confirmed closes, about 15% of value, funded by a SPY trim first (that day's sell) so cash stays at least $250. Compute thin trend margins from daily closes.
5. Exclusions, Dec 11 only: no stock that reports Fri Dec 11 after the close or Mon Dec 14 before the open. AMZN only per 3a. Nothing else is excluded.
6. No satellite passes: no trade, no core add.
7. Macro does not block buys. Mark all four holdings; record the S&P close.

## Lessons so far (keep at most 10, newest first; a lesson must change the playbook or be dropped)
- (2026-11-29) A rule set that only filters entries ends in cash (see "Why the reset"). The fix is a permanent core and wider, slower satellite exits.
- (2026-11-29) Short-term relative strength flips day to day (XLI, XLU, WMT, DIA, AAPL, XLE all failed or reversed within a session or two). Use multi-month trend and earnings revisions, not one or two closes.
- (2026-10-29) Holding a winner through its own report with a clear thesis paid (LLY +6.6% in a day). Selling half of it on Nov 19 on a 0.2% line break cost about $47 by Nov 27.
- (2026-10-22) After-hours moves reversed fully (META, MSFT, NVDA). Act on closes.
- (2026-10-22) When the market's main worry is exactly what a holding's report will reveal, cut before the report (META half-trim saved about $120).
- (2026-10-12) Each round trip costs about $2 plus 0.2%. Twenty-one trades in seven weeks cost $56; turnover has to buy a real edge.
