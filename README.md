# Agent Stock Portfolio

A paper-trading stock portfolio run entirely by Claude agents and managed in this repo.
Three agents run once per US trading day after the close, then push one commit to `main`;
GitHub Pages republishes the dashboard from that commit.

| Agent | Job | Instructions |
|---|---|---|
| Analyst | Reviews past trades and results, rewrites the strategy that guides future picks | [`agents/analyst.md`](agents/analyst.md) |
| Research | Searches the web and makes at most **one buy and one sell per day** | [`agents/research.md`](agents/research.md) |
| Fact checker | Replays every number from the $10,000 start and re-verifies prices from an independent source before marking a trade **Fact check cleared** | [`agents/fact_checker.md`](agents/fact_checker.md) |

The daily routine follows [`agents/RUNBOOK.md`](agents/RUNBOOK.md).

## Strategy
Target: **+16% total return over calendar 2027**, from the Dec 31, 2026 close. The book is a
core of broad index ETFs (40 to 60%) plus 3 to 5 high-conviction satellites (10 to 20% each)
with under 10% cash. Satellites need an earnings thesis, an uptrend and at least 15% expected
upside; they exit on a 15% stop, a 20% trailing stop once up 20%, or a broken thesis, after a
10-day minimum hold. The guardrail numbers live in `config/settings.json` under `strategy`,
the analyst's current playbook in `data/strategy.md`, and `scripts/scorecard.py` reports
where the book stands against both.

## Rules
- Starting cash **$10,000**, US stocks and ETFs, no margin or shorts.
- At most one buy and one sell per trading day. The one exception was the opening allocation on 2026-10-12, when the research agent could make up to 8 buys to build the starting portfolio.
- Fills at the day's closing price with a simulated cost of **$0.10 commission per trade**, with no percentage fee or slippage. Change it in [`config/settings.json`](config/settings.json) by adding a new fee schedule entry with a future `effective_from` date.
- Fee history: until 2026-12-14 the model was $1.00 per trade plus 0.10% slippage. At the owner's request the new fee was applied retroactively: every trade was kept (same dates, tickers and share counts) and re-priced by [`scripts/migrate_fees.py`](scripts/migrate_fees.py), which rebuilt the hash chain once and logged the old and new chain heads under `fee_migrations` in `data/ledger.json`. The pre-change ledger is in git history.

## Data
| File | What it is |
|---|---|
| `data/ledger.json` | Append-only transaction log. Each entry has the quote, source URL and timestamp, fees, cash after, rationale, a hash chained to the previous entry, and its fact-check result. |
| `data/history.json` | One mark-to-market snapshot per trading day (prices with sources), used for the chart. |
| `data/benchmark.json` | The S&P 500 close for each trading day (with source and fact check), drawn on the chart for comparison. |
| `data/portfolio.json` | Current holdings and returns, derived from the two files above. |
| `data/strategy.md` | The analyst's current guidance. |
| `data/journal/YYYY-MM-DD.md` | Each day's analyst review, research notes and fact-check report. |

## How returns are kept honest
- Trades only enter the ledger through `scripts/portfolio.py`, which enforces cash, holdings, daily limits and fees.
- `scripts/factcheck.py verify` replays the ledger from scratch and fails on any mismatch: an edited or deleted trade breaks the hash chain, and an inflated price, cash balance or total no longer adds up.
- Clearing a trade needs an independent price within 1% from a different source.
- CI runs the audit on every push and pull request; the Pages deploy only runs after it passes, so an unverified or inconsistent portfolio never reaches the dashboard.

## Commands
```
python3 scripts/portfolio.py status
python3 scripts/scorecard.py            # target pace, guardrails and FLAGS
python3 scripts/factcheck.py verify --require-reviewed
python3 -m unittest discover -s tests
bash scripts/build_site.sh && python3 -m http.server -d _site 8000   # preview the dashboard
```

Live dashboard: https://datachart.github.io/AgentStockPortfolio/

Paper trading only; nothing here is investment advice.
