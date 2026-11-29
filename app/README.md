# IEOR4511 p053 · presentation dashboard

A six-chapter, single-page sponsor presentation with expandable evidence. It uses a derived snapshot of the existing A–K results and does not change any research notebook or raw input.

## Open locally

From the repository root:

```sh
python -m pip install -r app/requirements.txt
python -m streamlit run app/dashboard.py --server.port 8503
```

Open http://localhost:8503. The default browser port is deliberately different from the IEOR4576 application.

Only `app/dashboard.py`, `app/requirements.txt`, `.streamlit/config.toml` and `app/data/` are needed to view this version. Raw CRSP files and the author package are not required to run the dashboard. Check authorized-data redistribution terms before publishing or sharing the derived bundle.

## Presentation order

1. Executive summary and sponsor objective: net wealth, selection statistics, drawdowns and recent limits.
2. Inherited foundation versus this semester's work: data/accounting/rules/implementation/validation.
3. Evidence: 14 gross/net strategies, conditional betas, decade comparisons, strategy/time explorer.
4. Failures and lessons: turnover, warning signals, crowding proxies, recent underperformance.
5. Next-semester work and implementation scenarios.
6. Sponsor requirements and conclusion.

The blue expanders are question-and-answer material. The red First visit guide explains the trade in plain English. The recent extension has already been observed and is not described as untouched.

## Refresh the snapshot

With the authorized local data available and notebooks A–K already completed:

```sh
python app/build_data.py
```

This rebuilds the small bundle using existing tables and notebook I's input/accounting cells only; it does not rerun strategy estimation notebooks or inference. It verifies that every reconstructed daily net-return series agrees with `results/I_net_returns_daily.csv` to 1e-10. Latest build agrees within approximately 1e-16. Source hashes and the build time are saved in `app/data/manifest.json`.

## What the simulators mean

- **Fees:** exact replay of notebook I's daily accounting with frozen historical positions. Trading costs and loser-leg borrow can change; winner-leg borrow remains 0.5%. Both comparison strategies use the same scenario. It is not an adaptive strategy retraining experiment. Pre-2006 underlying turnover is an ex-post proxy using the available 2006–2026 average.
- **Size:** notebook K's discrete precomputed scenarios for USD10/100/500m, 1/3/5 trading days and 5/10/20% ADV. This changes temporary impact and complete-order dollar feasibility. It does not claim an executable portfolio net Sharpe because timing P&L, alpha decay and borrow availability were not modeled.
- **Specification boundaries:** the selected rule is monthly DM after full costs; E's mechanism regressions, G's daily-rule/paper-convention robustness and J's daily gross diagnostics are labeled separately.
- **1932:** outside the real-time strategy's warm-up; no DM value is backfilled. Available rebound windows are 2009 and 2020.

This app is a presentation interface, not a replacement for the notebooks, paper or executable stock-level backtest.

## Technical review page (MT check-in)

```
python -m streamlit run app/mt_review.py --server.port 8504
```

Seven workstreams with method, results, issues and open questions. Set presenters in `OWNERS` at the top of `app/mt_review.py`. Both pages share `app/style.css`.
