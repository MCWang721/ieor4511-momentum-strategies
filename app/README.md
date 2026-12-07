# IEOR4511 p053 · presentation dashboard

A six-part sponsor presentation with expandable evidence. The current version expands Notebook I's formal comparison from 14 to **15** strategies by adding **Dynamic half WML + half HML Devil**. The original sources remain in Git history. A local archived presentation under `provenance/selection15_20261206/before_14/` is optional and is not required by source-only checkouts. The dashboard reads a derived snapshot; viewing it does not rerun the research.

## Open locally

From the repository root:

```sh
python -m pip install -r app/requirements.txt
python -m streamlit run app/dashboard.py --server.port 8503
```

Open http://localhost:8503. The default browser port is deliberately different from the IEOR4576 application.

The entry point `app/dashboard.py` loads `app/dashboard15.py`. Viewing requires these files, `app/style.css`, `src/p053/final_comparison.py`, the app requirements and `app/data/`. Raw CRSP and the author package are not required to view the bundle.

## Presentation order

1. Executive summary and sponsor objective: net wealth, selection statistics, drawdowns and recent limits.
2. Inherited foundation versus this semester's work: data/accounting/rules/implementation/validation.
3. Evidence: all 15 gross/net strategies, joint bootstrap tests, turnover selection, wealth and drawdown comparisons.
4. Failures and lessons: turnover, warning signals, crowding proxies, recent underperformance.
5. Next-semester work and implementation scenarios.
6. Sponsor requirements and conclusion.

Expanders provide methods, diagnostic controls and audit evidence. The 2024–March 2026 extension has already been observed. The family expansion is retrospective, not preregistered.

## Refresh the snapshot

With the authorized local data available and notebooks A–K already completed:

```sh
python app/build_data.py
```

For a fresh expanded comparison first run `python run_all.py --only I`. Building the bundle uses I's input/accounting cells, without rerunning inference. It verifies every reconstructed daily net-return series against `results/I_net_returns_daily.csv` to 1e-10, including both value/momentum sleeves. Source hashes, selection metadata and build time are saved in `app/data/`.

Run `python validate_all.py --skip-pipeline` after building, then rebuild to refresh the dashboard's audit snapshot. Validation tests the current 15-strategy family and unchanged original daily ledgers. The 112 comparisons with the old 11.16 baseline remain a separate audit; differences are reported as `DIFF`. `--strict-legacy` additionally requires that obsolete reference to match and is expected to fail with the updated upstream data. The old baseline is never overwritten.

## What the simulators mean

- **Fees:** exact replay of I with frozen historical positions. Trading fees, WML loser borrow and value short borrow can change independently; negative WML uses 0.5% winner borrow. Value monthly internal turnover is assumed at 0.44 and borrow at 1.5% p.a. Default sliders reproduce the saved ledger. Pre-2006 WML turnover is an ex-post proxy using the 2006–2026 average.
- **Capacity:** full value-combination capacity is unavailable because value stock holdings and ADV are missing. K's tables describe the original DM/WML execution diagnostics and do not validate the added value sleeve.
- **Specification boundaries:** selection metadata determines the displayed choice. The current rule selects the value combination through the lowest-turnover tie rule; DM retains the highest long-sample net Sharpe and stronger modern all-adverse performance. Failure to reject a Sharpe difference does not establish equivalence.
- **1932:** outside the real-time strategy's warm-up; no DM value is backfilled. Available rebound windows are 2009 and 2020.

This app is a presentation interface, not a replacement for the notebooks, paper or executable stock-level backtest.

## Technical review page (MT check-in)

```
python -m streamlit run app/mt_review.py --server.port 8504
```

Seven workstreams with method, results, issues and open questions. Set presenters in `OWNERS` at the top of `app/mt_review.py`. Both pages share `app/style.css`.
