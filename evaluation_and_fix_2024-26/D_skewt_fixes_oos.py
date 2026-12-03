"""
D: Testing fixes to the Skew-t timing strategies.

Reads outputs already produced by Notebooks B2 and C (no re-filtering needed):
    B2_strategies_daily.csv  -> WML returns, market excess returns, bear indicator, benchmark positions
    C_skewt_daily.csv        -> daily mu, sigma, rho, skew, risk (row t = state at close of t)

Protocol: variants designed on 1935-2009, validated on 2010-2023, and the selected
variant (SELECTED) fixed before the single out-of-sample run on 2024-2026.
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(r"C:\Users\jdkwe\Downloads\4511")   # folder containing the B2 and C CSVs
W_MIN, W_MAX = -2.0, 4.0
MIN_HIST = 252 * 5
Z_WINDOW = 252 * 5          # trailing window for standardizing the signal
OOS_START = "2024-01-01"
SELECTED = "risk z-score | signed"   # chosen on design + validation, before the OOS run
RUN_OOS = True              # out-of-sample evaluation: run once, report everything

PERIODS = [("1935", "2009", "Design"), ("2010", "2023", "Validation")]


# ---------------------------------------------------------------- helpers (from B2)
def expanding_ols_forecast(x_all, y_all, i0):
    """Expanding OLS of y[s+1] on 1 + x[s]; forecast for t+1 uses data through t."""
    T = len(y_all)
    x, y = x_all[:-1], y_all[1:]
    ok = ~np.isnan(x)
    cs = lambda v: np.cumsum(np.where(ok, v, 0.0))
    n, sx, sy, sxx, sxy = np.cumsum(ok), cs(x), cs(y), cs(x * x), cs(x * y)
    mu = np.full(T, np.nan)
    for j in range(max(i0, 1), T):
        k = j - 1
        if n[k] < 2:
            continue
        den = n[k] * sxx[k] - sx[k] ** 2
        b1 = (n[k] * sxy[k] - sx[k] * sy[k]) / den if abs(den) > 1e-30 else 0.0
        mu[j] = (sy[k] - b1 * sx[k]) / n[k] + b1 * x_all[j - 1]
    return mu


def scale_realtime(W, wml, target):
    """Expanding-window volatility targeting with position limits (same as B2/C)."""
    mp = W.shift(1).mul(wml, axis=0)
    k = target.expanding(min_periods=MIN_HIST).std().values[:, None] / mp.expanding(min_periods=MIN_HIST).std()
    return (W * k).clip(W_MIN, W_MAX)


def perf(r, ann=252):
    r = r.dropna()
    down = np.sqrt((np.minimum(r, 0) ** 2).mean() * ann)
    return pd.Series({"Ann. return %": r.mean() * ann * 100,
                      "Ann. vol %": r.std() * np.sqrt(ann) * 100,
                      "Sharpe": r.mean() / r.std() * np.sqrt(ann),
                      "Sortino": r.mean() * ann / down})


# ---------------------------------------------------------------- data
BENCH = {  # display name -> (file, column)
    "WML (constant weight)": ("b2", "w_WML_realtime"),
    "BS2015": ("b2", "w_BS2015_realtime"),
    "cdVol": ("b2", "w_cdVol_realtime"),
    "DM2016 (benchmark)": ("b2", "w_DM2016_realtime"),
    "skt_k_risk": ("c", "w_skt_k_risk_realtime"),
    "skt_mu_risk": ("c", "w_skt_mu_risk_realtime"),
    "skt_risk_Ib (benchmark)": ("c", "w_skt_risk_Ib_realtime"),
}


def load():
    b2 = pd.read_csv(OUT / "B2_strategies_daily.csv", index_col=0, parse_dates=True)
    c = pd.read_csv(OUT / "C_skewt_daily.csv", index_col=0, parse_dates=True)
    df = b2[["WML_ret", "mkt_excess", "Ib_bear"]].join(
        c[["sigma", "rho", "skew", "risk"]], how="inner")
    for name, (src, col) in BENCH.items():
        df[name] = (b2 if src == "b2" else c)[col]
    df["rvwml"] = (np.log1p(df["WML_ret"]) ** 2).rolling(126).sum().shift(1) / 6
    return df

def zscore(s, window=None):
    window = window or Z_WINDOW
    m = s.rolling(window, min_periods=window).mean()
    sd = s.rolling(window, min_periods=window).std()
    return (s - m) / sd

# ---------------------------------------------------------------- variants
def build_signals(df):
    """Each entry: predictor x_t used in WML[t+1] ~ 1 + x_t. Add new variants here."""
    return {
        "risk (baseline)": df["risk"],
        "risk z-score": zscore(df["risk"]),
        "rho only": df["rho"],
        "rho z-score": zscore(df["rho"]),
    }


def build_positions(df):
    y = df["WML_ret"].values
    Ib = df["Ib_bear"].values
    i0 = np.argmax(df.index.year >= 1930) - 1
    W = {}
    for name, x in build_signals(df).items():
        F = expanding_ols_forecast(x.values.astype(float), y, i0)
        W[name] = F / df["rvwml"].values
        # Sign restriction: no shorting WML outside bear markets
        W[name + " | signed"] = np.where(Ib == 1, F, np.maximum(F, 0)) / df["rvwml"].values
    W = pd.DataFrame(W, index=df.index)
    return scale_realtime(W, df["WML_ret"], df["mkt_excess"])


# ---------------------------------------------------------------- in-sample evaluation
def evaluate(df, w):
    w = w.join(df[["DM2016 (benchmark)", "skt_risk_Ib (benchmark)"]])
    R = w.shift(1).mul(df["WML_ret"], axis=0)
    return {label: pd.concat({s: perf(R.loc[a:z, s]) for s in w.columns}, axis=1).T.round(2)
            for a, z, label in PERIODS}


# ---------------------------------------------------------------- out-of-sample evaluation
def evaluate_oos(df, w, start=OOS_START):
    """All strategies on the OOS window, ordered: benchmarks, original Skew-t, selected, other variants."""
    variants = [SELECTED] + [c for c in w.columns if c != SELECTED]
    allw = df[list(BENCH)].join(w[variants])
    R = allw.shift(1).mul(df["WML_ret"], axis=0).loc[start:]
    pos = allw.loc[start:]
    n_years = R.dropna(how="all").shape[0] / 252

    rows = {}
    for s in allw.columns:
        r = R[s].dropna()
        p = perf(r)
        cum = np.log1p(r).cumsum()
        p["Max DD %"] = (1 - np.exp(-(cum.cummax() - cum).max())) * 100
        p["Sharpe SE"] = np.sqrt((1 + 0.5 * p["Sharpe"] ** 2) / n_years)  # Lo (2002), iid
        p["Avg. pos."] = pos[s].mean()
        p["Days at limit %"] = ((pos[s] <= W_MIN) | (pos[s] >= W_MAX)).mean() * 100
        rows[s] = p
    tbl = pd.DataFrame(rows).T

    # Paired comparison of the selected variant with DM2016: daily return difference
    d = (R[SELECTED] - R["DM2016 (benchmark)"]).dropna()
    t_diff = d.mean() / d.std() * np.sqrt(len(d))
    info = {"days": len(R.dropna(how="all")), "years": n_years,
            "bear_days": int(df["Ib_bear"].loc[start:].sum()),
            "corr_sel_DM": R[[SELECTED, "DM2016 (benchmark)"]].corr().iloc[0, 1],
            "ann_diff_vs_DM_%": d.mean() * 252 * 100, "t_diff_vs_DM": t_diff}
    return tbl, info


LATEX_NAMES = {
    "WML (constant weight)": "WML (constant weight)",
    "BS2015": "Barroso--Santa-Clara (BS2015)",
    "cdVol": "Downside volatility (cdVol)",
    "DM2016 (benchmark)": "Daniel--Moskowitz (DM2016)",
    "skt_k_risk": r"\texttt{skt\_k\_risk}",
    "skt_mu_risk": r"\texttt{skt\_mu\_risk}",
    "skt_risk_Ib (benchmark)": r"\texttt{skt\_risk\_Ib}",
    "risk (baseline)": r"$\text{risk}_t$ (baseline)",
    "risk (baseline) | signed": r"$\text{risk}_t$, signed",
    "risk z-score": r"$\text{risk}_t$ $z$-score",
    "risk z-score | signed": r"$\text{risk}_t$ $z$-score, signed (selected)",
    "rho only": r"$\rho_t$",
    "rho only | signed": r"$\rho_t$, signed",
    "rho z-score": r"$\rho_t$ $z$-score",
    "rho z-score | signed": r"$\rho_t$ $z$-score, signed",
}


def to_latex(tbl, info, path):
    cols = ["Ann. return %", "Ann. vol %", "Sharpe", "Sortino", "Max DD %", "Avg. pos."]
    fmt = lambda v: f"${v:.2f}$" if v < 0 else f"{v:.2f}"
    n_bench = len(BENCH)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Repaired Skew-$t$ Variants Out-of-Sample (Daily, 2024-01 to 2026-03)}",
             r"\label{tab:oos_variants}", r"\vspace{2mm}", r"\resizebox{\linewidth}{!}{%",
             r"\begin{tabular}{lrrrrrr}", r"\toprule",
             r"\textbf{Strategy} & \textbf{Ann. Return (\%)} & \textbf{Ann. Vol (\%)} & \textbf{Sharpe} "
             r"& \textbf{Sortino} & \textbf{Max DD (\%)} & \textbf{Avg. Pos.} \\", r"\midrule"]
    for i, (name, row) in enumerate(tbl[cols].iterrows()):
        if i in (4, n_bench, n_bench + 1):
            lines.append(r"\midrule")
        cells = [fmt(row[c]) for c in cols]
        if name == SELECTED:
            cells = [r"\textbf{" + c + "}" for c in cells]
        lines.append(LATEX_NAMES.get(name, name) + " & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}}", r"\par\vspace{1mm}",
              r"\parbox{0.95\linewidth}{\footnotesize\textit{Notes:} "
              f"{info['days']} trading days. Real-time scaling and position limits as in "
              r"Table~\ref{tab:oos_perf}. The selected variant was fixed before this evaluation. "
              f"Approximate Sharpe-ratio standard error: {tbl['Sharpe SE'].median():.2f}." + "}",
              r"\end{table}"]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    df = load()
    w = build_positions(df)

    for label, tbl in evaluate(df, w).items():
        print(f"\n=== {label} ===")
        print(tbl.to_string())

    if RUN_OOS:
        oos, info = evaluate_oos(df, w)
        print(f"\n=== Out-of-sample {OOS_START} onward "
              f"({info['days']} days, {info['years']:.2f} years, {info['bear_days']} bear-market days) ===")
        print(oos.round(2).to_string())
        print(f"\nSelected vs DM2016: annualized return difference {info['ann_diff_vs_DM_%']:.2f}%, "
              f"t-stat {info['t_diff_vs_DM']:.2f}, daily return correlation {info['corr_sel_DM']:.2f}")
        oos.round(4).to_csv(OUT / "D_oos_performance.csv")
        to_latex(oos, info, OUT / "D_oos_table.tex")
        print(f"\nSaved D_oos_performance.csv and D_oos_table.tex to {OUT}")

    #w.to_csv(OUT / "D_variant_positions.csv")
    print("\n=== Robustness: z-score window (selected variant) ===")
    rows = {}
    for yrs in [1, 2, 3, 5, 7, 10]:
        Z_WINDOW = 252 * yrs                      # rebinds the global used by zscore()
        w_alt = build_positions(df)
        R_alt = w_alt["risk z-score | signed"].shift(1) * df["WML_ret"]
        rows[f"{yrs} yr"] = {
            "Design": perf(R_alt.loc["1935":"2009"])["Sharpe"],
            "Validation": perf(R_alt.loc["2010":"2023"])["Sharpe"],
            "OOS": perf(R_alt.loc[OOS_START:])["Sharpe"],
        }
    print(pd.DataFrame(rows).T.round(2).to_string())