"""IEOR4511 p053 sponsor dashboard: managing momentum's crash risk, from backtest to implementation."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
NAVY = "#142C48"; MAROON = "#9B1C1C"; RED = "#D64545"; BLUE = "#285781"; SKY = "#7FB2E5"; GREY = "#9AA5B1"
FONT = "Inter, -apple-system, 'Helvetica Neue', Arial, sans-serif"
SELECTED = "DM2016, monthly rebalancing"; BASE = "WML constant 1x"; VOLM = "WML vol-matched"
MANAGED = "Managed WML"; PLAIN = "Static WML"
LIVE = ("2006-03", "2026-03"); LIVE_LABEL = "Mar 2006 – Mar 2026"; RECENT_LABEL = "Jan 2024 – Mar 2026"
TEAM = [("Jingyi Liao", "jl7629", "🐹", "#EEF3F7"), ("Haixin Shen", "hs3719", "🦊", "#F7EEEE"), ("Kathryn Lee", "yl6341", "🐰", "#EEF3F7"),
        ("Michael Wang", "zw3086", "🐼", "#F7EEEE"), ("Ruocheng Gu", "rg3797", "🐯", "#EEF3F7"), ("Xuanyu Wang", "xw3183", "🐨", "#F7EEEE"),
        ("Zhicheng Hu", "zh2759", "🐶", "#EEF3F7")]

st.set_page_config(page_title="p053 · Portfolio Hedging and Timing for Momentum Strategies", page_icon="📉", layout="wide")
st.markdown("<style>" + (HERE / "style.css").read_text() + "</style>", unsafe_allow_html=True)


# ---------- data ----------
@st.cache_data
def load(stamp):
    p = pd.read_parquet(DATA / "ledger.parquet")
    p["date"] = pd.to_datetime(p.date)
    return p, json.loads((DATA / "tables.json").read_text())


panel, TABLES = load(tuple((f.stat().st_mtime_ns, f.stat().st_size) for f in [DATA / "ledger.parquet", DATA / "tables.json"]))


def table(book, sheet):
    d = TABLES[book + ":" + sheet]
    frame = pd.DataFrame(d["data"], index=d["index"], columns=d["columns"])
    for col in frame:
        values = frame[col].dropna()
        if any(isinstance(v, str) for v in values) and any(not isinstance(v, str) for v in values):
            frame[col] = frame[col].map(lambda v: "" if pd.isna(v) else str(v))
    return frame


def series(name, col="net"):
    return panel.loc[panel.strategy.eq(name)].set_index("date")[col]


def sharpe(r):
    r = r.dropna()
    return r.mean() / r.std(ddof=1) * np.sqrt(252) if len(r) > 1 and r.std() > 0 else np.nan


def compound(r):
    return (1 + r.dropna()).prod() - 1


def drawdown(r):
    w = (1 + r.fillna(0)).cumprod()
    return w / w.cummax().clip(lower=1) - 1


def vol(r):
    return r.dropna().std() * np.sqrt(252)


@st.cache_data
def cost_curve(a, z):
    fees = np.arange(0, 125, 5)
    out = {}
    for name in [SELECTED, BASE]:
        x = panel.loc[panel.strategy.eq(name)].set_index("date").loc[a:z]
        out[name] = [sharpe((1 + x.gross) * (1 - f / 1e4 * x.traded) * (1 - x.hedge) - 1 - x.borrow - x.financing) for f in fees]
    return fees, out


# ---------- plotting helpers ----------
def layout(fig, height=380, dark=False, legend=True):
    fg = "#DCE6F0" if dark else NAVY
    grid = "rgba(255,255,255,.08)" if dark else "#EDF1F5"
    tick = "#9FB6CE" if dark else GREY
    fig.update_layout(height=height, font=dict(family=FONT, size=12, color=fg), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=8, r=16, t=36, b=12), showlegend=legend,
                      legend=dict(orientation="h", y=1.1, x=0, bgcolor="rgba(0,0,0,0)"), hovermode="x unified",
                      hoverlabel=dict(font_family=FONT, bgcolor="white", font_color=NAVY))
    axis = "#5B6B7D" if not dark else "#9FB6CE"
    common = dict(zeroline=False, automargin=True, tickfont=dict(color=tick), showline=True, linecolor=axis, linewidth=1,
                  ticks="outside", tickcolor=axis, ticklen=4, minor=dict(showgrid=False, ticks=""))
    fig.update_xaxes(showgrid=False, **common)
    fig.update_yaxes(gridcolor=grid, **common)
    return fig


def log_axis(fig, values, prefix="$"):
    """Log y-axis with evenly spaced 1-2-5 ticks instead of Plotly's crowded minor labels."""
    v = np.asarray(values, dtype=float); v = v[np.isfinite(v) & (v > 0)]
    lo, hi = v.min(), v.max()
    ticks = [m * 10.0 ** e for e in range(int(np.floor(np.log10(lo))) - 1, int(np.ceil(np.log10(hi))) + 1) for m in (1, 2, 5)]
    ticks = [t for t in ticks if lo / 1.6 <= t <= hi * 1.6]
    if len(ticks) > 8:
        ticks = [t for t in ticks if str(t).lstrip("0.").startswith("1")]
    def fmt(t):
        if t < 1: return f"{prefix}{t:.2f}"
        for div, suf in [(1e9, "B"), (1e6, "M"), (1e3, "K")]:
            if t >= div: return f"{prefix}{t / div:g}{suf}"
        return f"{prefix}{t:g}"
    text = [fmt(t) for t in ticks]
    fig.update_yaxes(type="log", tickvals=ticks, ticktext=text, range=[np.log10(lo / 1.15), np.log10(hi * 1.15)])
    return fig


def chart(fig, key=None):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False, "scrollZoom": False, "displayModeBar": False}, key=key)


def section(anchor, kicker, title, lede):
    st.markdown(f'<div class="sec" id="{anchor}"><span class="kicker">{kicker}</span><h2>{title}</h2><p class="lede">{lede}</p></div>', unsafe_allow_html=True)


def html(text):
    st.markdown(text, unsafe_allow_html=True)


def takeaway(text):
    html(f'<div class="takeaway">{text}</div>')


def src(text):
    html(f'<div class="src">{text}</div>')


def ctitle(text, sub=""):
    html(f'<div class="ct">{text} <span>{sub}</span></div>')


# ---------- numbers used in the story ----------
h_full = table("I_summary.xlsx", "headline_1935-2023")
h_live = table("I_summary.xlsx", "headline_2006-2026")
h_recent = table("I_summary.xlsx", "headline_2024-2026")
cap = table("I_summary.xlsx", "capacity_candidates")
sel = table("I_summary.xlsx", "selection_bootstrap")
crash_a, crash_z = "2009-03-09", "2009-09-30"
crash_plain, crash_managed = compound(series(BASE).loc[crash_a:crash_z]), compound(series(SELECTED).loc[crash_a:crash_z])
w_now = series(SELECTED, "w").dropna()
signal_date, signal_value = w_now.index[-1], w_now.iloc[-1]
L = h_live.loc[SELECTED]; P = h_live.loc[BASE]
vol_ratio = P["Volatility %"] / L["Volatility %"]
cap_lo, cap_hi = cap.loc[SELECTED, "capacity low ($M, 1-day trading)"], cap.loc[SELECTED, "capacity high ($M, 5-day trading)"]

# ================= 1 · EXECUTIVE SUMMARY =================
NAV = [("start", "Background"), ("built", "Key findings"), ("failed", "Limitations"), ("next", "Next steps"), ("ask", "Recommendation")]
html('<div class="mast"></div><div class="course">Columbia University · IEOR4511</div>'
     '<div class="project"><b>p053</b> · Portfolio Hedging and Timing for Momentum Strategies</div>'
     '<div class="team">' + "".join(f'<div class="member"><div class="av" style="background:{bg}">{e}</div><div><b>{n}</b><span>{u}</span></div></div>' for n, u, e, bg in TEAM) + '</div>'
     '<div class="paper"><b>Selected paper:</b> Daniel, K. and Moskowitz, T. J. (2016), “Momentum Crashes,” <i>Journal of Financial Economics</i> 122(2), 221–247.</div>'
     '<nav class="nav">' + "".join(f'<a href="#{a}">{t}</a>' for a, t in NAV) + '</nav>'
     '<div class="hero-title">Managing momentum <em>crash risk</em></div>'
     '<div class="hero-deck">Monthly dynamic-weight overlay on the US momentum factor (WML). Performance shown net of transaction costs and borrow fees; '
     'capacity assessed under liquidity constraints; all figures reproducible from a single validation script.</div>'
     '<div class="kpis">'
     f'<div class="kpi"><div class="l">2009 rebound · Mar 9 – Sep 30</div><div class="v good">{crash_managed:+.0%}</div><div class="d">Static WML: <b>{crash_plain:+.0%}</b></div></div>'
     f'<div class="kpi"><div class="l">Max drawdown · {LIVE_LABEL}</div><div class="v">−{L["Max drawdown %"]:.0f}%</div><div class="d">Static WML: <b>−{P["Max drawdown %"]:.0f}%</b> at ~{vol_ratio:.0f}x the volatility</div></div>'
     f'<div class="kpi"><div class="l">Net Sharpe · {LIVE_LABEL}</div><div class="v">{L["Sharpe net"]:.2f}</div><div class="d">Static WML: <b>{P["Sharpe net"]:.2f}</b></div></div>'
     f'<div class="kpi"><div class="l">Capacity estimate</div><div class="v">${cap_lo:.0f}–{cap_hi:.0f}M</div><div class="d">Liquidity-based; 1- to 5-day execution</div></div>'
     "</div>")

win = pd.concat({PLAIN: series(BASE), MANAGED: series(SELECTED)}, axis=1).loc["2008-09":"2009-12"].dropna()
wealth = (1 + win).cumprod() * 100
at_end = wealth.loc[:crash_z].iloc[-1]
ctitle("Value of $100 invested", "· Sep 2008 – Dec 2009, net of costs")
f = go.Figure()
f.add_vrect(x0=crash_a, x1=crash_z, fillcolor="rgba(155,28,28,.06)", line_width=0)
f.add_annotation(x=crash_a, y=1, yref="paper", xanchor="left", yanchor="top", align="left", showarrow=False, xshift=8, yshift=-6,
                 text="<b>Mar 9 – Sep 30, 2009</b><br>Market rebound; loser portfolio rallies", font=dict(size=11, color=MAROON))
for name, color, width in [(PLAIN, "#C0504D", 2), (MANAGED, NAVY, 2.6)]:
    f.add_trace(go.Scatter(x=wealth.index, y=wealth[name], name=name, line=dict(color=color, width=width), hovertemplate="$%{y:.0f}<extra>" + name + "</extra>"))
    f.add_annotation(x=wealth.index[-1], y=wealth[name].iloc[-1], text=f"<b>{name}</b>  ${wealth[name].iloc[-1]:.0f}", showarrow=False,
                     xanchor="left", xshift=8, font=dict(color=color, size=12))
    chg = crash_plain if name == PLAIN else crash_managed
    f.add_annotation(x=pd.Timestamp(crash_z), y=at_end[name], text=f"<b>{chg:+.0%}</b>", showarrow=True, arrowhead=0, arrowcolor=color,
                     ax=28, ay=22 if name == PLAIN else -22, font=dict(color=color, size=12), bgcolor="white")
f = layout(f, 300, legend=False)
f.update_layout(margin=dict(l=8, r=150, t=12, b=8))
f.update_xaxes(range=[wealth.index[0], wealth.index[-1]], dtick="M3", tickformat="%b %Y", showline=True, linecolor="#DCE3EA")
f.update_yaxes(tickprefix="$", rangemode="tozero")
chart(f, key="hero_chart")
html('<div class="hero-note">Note: Daily returns net of 10 bp per $ traded and borrow fees. Managed WML applies the Daniel–Moskowitz (2016) dynamic weight, '
     'rebalanced monthly using information available at each rebalance date; static WML holds constant 1x exposure. Percentages show the change over the shaded window. '
     'Part of the gap reflects lower average exposure. Source: CRSP, Kenneth French Data Library, team analysis.</div>')

html('<div class="tiles">'
     '<div class="tile"><div class="t">Strategy</div><div class="big">WML exposure scaled to forecast return-to-variance; rebalanced monthly</div>'
     '<p>Exposure is typically reduced after bear markets and in high-volatility regimes, when the short leg has historically carried the most rebound risk.</p></div>'
     f'<div class="tile"><div class="t">Implementation cost</div><div class="big">{L["Turnover x / yr"]:.0f}x annual turnover; {L["Cost drag % / yr"]:.1f}% p.a. cost and borrow drag</div>'
     f'<p>Breakeven trading cost of ~{L["Breakeven cost bp"]:.0f} bp per $ traded ({LIVE_LABEL}), vs. {P["Breakeven cost bp"]:.0f} bp for static WML.</p></div>'
     f'<div class="tile warn"><div class="t">Key risk</div><div class="big">Underperformed static WML over {RECENT_LABEL} (net Sharpe {h_recent.loc[SELECTED, "Sharpe net"]:.2f} vs. {h_recent.loc[BASE, "Sharpe net"]:.2f})</div>'
     '<p>Reduced exposure lagged in a low-volatility rally. A dated forward test is the recommended next step.</p></div></div>')

# ================= 2 · INHERITED WORK =================
section("start", "Background", "Scope extended from paper replication to an implementable strategy",
        "Starting inputs: Daniel and Moskowitz (2016) and the authors’ data through 2023. Blue: work completed this semester.")
audit = pd.read_csv(DATA / "key_metric_comparison.csv")
status = json.loads((DATA / "validation_status.json").read_text())
html('<div class="pipe">'
     '<div class="step given"><div class="n">Inherited</div><b>Paper + author data</b><span>Monthly momentum portfolios and the original dynamic rule.</span>'
     '<div class="stat">1927–2023<small>history covered</small></div></div>'
     '<div class="step"><div class="n">Data</div><b>Stock-level rebuild</b><span>Portfolios rebuilt from CRSP, delistings reconciled, extended to March 2026.</span>'
     '<div class="stat">0.982<small>daily correlation with the author series</small></div></div>'
     '<div class="step"><div class="n">Signals</div><b>Real-time rules</b><span>Signals lagged to use only information available at each trade date.</span>'
     f'<div class="stat">{len(h_full)}<small>candidate rules on one footing</small></div></div>'
     '<div class="step"><div class="n">Trading</div><b>Cost-aware ledger</b><span>Daily turnover, trading costs, borrow fees, hedges and capacity per strategy.</span>'
     f'<div class="stat">{len(panel)/1e3:,.0f}k<small>strategy-days of net P&amp;L</small></div></div>'
     '<div class="step"><div class="n">Governance</div><b>Fixed selection + audit</b><span>Pre-specified selection criteria; single-command validation of all reported figures.</span>'
     f'<div class="stat">{len(audit)}<small>metrics re-verified · {status["status"]}</small></div></div>'
     "</div>")
with st.expander("Replication accuracy vs. author data"):
    st.markdown("Author code reproduced to numerical precision. Independent CRSP reconstruction: daily correlation of ~0.982 with the author series.")
    st.dataframe(pd.read_csv(DATA / "A_author_comparison_12_2.csv"), width="stretch")
    st.dataframe(table("B2_summary.xlsx", "Replication check"), width="stretch")
    st.dataframe(audit, width="stretch", height=260)
    st.download_button("Download source fingerprints", (DATA / "manifest.json").read_bytes(), "dashboard_manifest.json", "application/json")

# ================= 3 · ACCOMPLISHMENTS =================
section("built", "Key findings", "Managed WML improves risk-adjusted returns net of costs",
        "Assessed on exposure behavior, drawdowns, transaction costs and capacity, under stated assumptions.")

st.markdown("### 1. Exposure is reduced in high-risk regimes")
left, right = st.columns([3, 1.1], gap="large")
with left:
    span = st.radio("Window", ["Since 2000", "Full history · 1935–2026"], horizontal=True, label_visibility="collapsed", key="span")
    start = "2000" if span == "Since 2000" else "1935"
    pdd = drawdown(series(BASE).loc[start:]).resample("ME").min()
    wm = series(SELECTED, "w").loc[start:].resample("ME").last()
    f = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.45, .55], vertical_spacing=.07)
    f.add_trace(go.Scatter(x=pdd.index, y=pdd * 100, fill="tozeroy", name="Static WML · drawdown", line=dict(color=RED, width=1), fillcolor="rgba(214,69,69,.25)", hovertemplate="%{y:.0f}%"), 1, 1)
    f.add_trace(go.Scatter(x=wm.index, y=wm, fill="tozeroy", name="Managed · exposure", line=dict(color=BLUE, width=1.4), fillcolor="rgba(40,87,129,.22)", hovertemplate="%{y:.2f}×"), 2, 1)
    f.add_hline(y=1, line_dash="dot", line_color=GREY, row=2, col=1)
    f = layout(f, 340)
    f.update_yaxes(title_text="Drawdown, %", row=1, col=1); f.update_yaxes(title_text="Exposure, ×", row=2, col=1)
    chart(f, key="exposure")
with right:
    pct = max(0, min(signal_value / 2, 1)) * 100
    html(f'<div class="signal"><div class="l">Last observation in dataset</div><div class="dt">{signal_date:%B} {signal_date.day}, {signal_date:%Y}</div>'
         f'<div class="v">{signal_value:.2f}×</div><p>WML exposure per $1 of capital</p>'
         f'<div class="gauge"><i style="width:{pct:.0f}%"></i><b></b></div>'
         '<div class="scale"><span>0×</span><span>1× · static</span><span>2×</span></div>'
         '<p style="margin-top:1rem">Position at end of sample; not a live signal.</p></div>')
takeaway("Historically, exposure was low during the largest static-WML drawdowns. This reflects in-sample behavior and does not imply that crashes are forecastable.")

st.markdown("### 2. Lower drawdowns, partly driven by lower risk")
r = pd.concat({PLAIN: series(BASE), MANAGED: series(SELECTED)}, axis=1).loc["1935":].dropna()
dd = (r.apply(drawdown) * 100).resample("W").min()
f = go.Figure()
f.add_trace(go.Scatter(x=dd.index, y=dd[PLAIN], name=PLAIN, fill="tozeroy", line=dict(color="#D98A87", width=1), fillcolor="rgba(214,69,69,.16)", hovertemplate="%{y:.0f}%"))
f.add_trace(go.Scatter(x=dd.index, y=dd[MANAGED], name=MANAGED, line=dict(color=NAVY, width=1.6), hovertemplate="%{y:.0f}%"))
for lo_, hi_, label in [("1937", "1941", "1939"), ("2000", "2006", "2001–05"), ("2008", "2012", "2009")]:
    seg = dd[PLAIN].loc[lo_:hi_]; t = seg.idxmin(); v = seg.min()
    f.add_annotation(x=t, y=v, text=f"<b>{label}</b>  {v:.0f}%", showarrow=True, arrowhead=0, arrowcolor="#B8C2CC", ax=0, ay=26,
                     font=dict(size=11, color=MAROON), bgcolor="white", bordercolor="#E6DADA", borderpad=3)
f = layout(f, 300); f.update_yaxes(title="Loss from previous peak", ticksuffix="%", range=[-100, 3])
ctitle("Drawdown from peak", "· Jan 1935 – Mar 2026, net of costs")
chart(f, key="underwater")

lv = {n: series(n).loc[LIVE[0]:LIVE[1]].dropna() for n in [SELECTED, BASE, VOLM]}
k = vol(lv[SELECTED]) / vol(lv[BASE])
scaled = lv[BASE] * k
rows = [("Managed WML", "Monthly dynamic weight", lv[SELECTED], "hl"),
        ("Static WML", "Constant 1x exposure", lv[BASE], ""),
        ("Vol-targeted WML", "Existing vol-matched rule; higher volatility", lv[VOLM], ""),
        (f"Static WML at {k:.2f}x", "Scaled to managed volatility; ex-post", scaled, "")]
left, right = st.columns([1.35, 1], gap="large")
with left:
    ctitle("Risk-adjusted comparison", f"· {LIVE_LABEL}")
    body = "".join(f'<tr class="{c}"><td>{n}<small>{d}</small></td><td>{vol(x):.1%}</td><td>{drawdown(x).min():.0%}</td><td>{sharpe(x):.2f}</td></tr>'
                   for n, d, x, c in rows)
    html(f'<table class="cmp"><tr><th>Strategy</th><th>Volatility</th><th>Max drawdown</th><th>Net Sharpe</th></tr>{body}</table>')
with right:
    html(f'<div class="note"><b>Note:</b> Managed WML ran at ~1/3 of static WML volatility; part of the drawdown reduction reflects lower risk. '
         f'The vol-matched rule is not risk-equivalent ({vol(lv[VOLM]):.0%} volatility). Scaling static WML to equal volatility leaves its Sharpe unchanged; '
         f'managed WML retains a higher net Sharpe.</div>')
    src(f"Selection test (1935–2023): adjusted p-value of {sel.loc[SELECTED, 'p adjusted (21d)']:.3f} for managed vs. static WML net Sharpe across 14 candidate rules "
        "(21-day block bootstrap). Data from 2024 onward excluded from selection.")

st.markdown("### 3. Performance holds under stated cost assumptions")
left, right = st.columns(2, gap="large")
with left:
    ctitle("Gross vs. net Sharpe", "· 14 candidate rules, 1935–2023")
    h = h_full.sort_values("Sharpe net")
    xs, ys = [], []
    for s in h.index:
        xs += [h.loc[s, "Sharpe gross"], h.loc[s, "Sharpe net"], None]; ys += [s, s, None]
    f = go.Figure(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#CBD5DF", width=3), hoverinfo="skip", showlegend=False))
    f.add_trace(go.Scatter(x=h["Sharpe gross"], y=h.index, mode="markers", name="Gross", marker=dict(size=10, color="white", line=dict(color=GREY, width=2))))
    f.add_trace(go.Scatter(x=h["Sharpe net"], y=h.index, mode="markers", name="Net",
                           marker=dict(size=[16 if s == SELECTED else 11 for s in h.index], color=[MAROON if s == SELECTED else NAVY for s in h.index])))
    f = layout(f, 400); f.update_layout(hovermode="closest")
    f.update_yaxes(tickvals=list(h.index), ticktext=[f"<b>{s}</b>" if s == SELECTED else s for s in h.index], showgrid=False)
    f.update_xaxes(showgrid=True, gridcolor="#EDF1F5", title="Annualized Sharpe ratio")
    chart(f, key="dumbbell")
with right:
    ctitle("Net Sharpe sensitivity to trading cost", f"· {LIVE_LABEL}")
    fees, curves = cost_curve(*LIVE)
    f = go.Figure()
    for name, label, color in [(SELECTED, MANAGED, MAROON), (BASE, PLAIN, GREY)]:
        f.add_trace(go.Scatter(x=fees, y=curves[name], name=label, line=dict(color=color, width=3), hovertemplate="%{x} bp → %{y:.2f}<extra>" + label + "</extra>"))
    f.add_vline(x=10, line_dash="dot", line_color=BLUE)
    f.add_annotation(x=10, y=.98, yref="paper", text="Base case: 10 bp", showarrow=False, xanchor="left", xshift=6, font=dict(size=11, color=BLUE))
    f.add_hline(y=0, line_color=NAVY, line_width=1)
    f = layout(f, 400); f.update_layout(hovermode="closest")
    f.update_xaxes(title="Trading cost, bp per dollar traded", showgrid=True, gridcolor="#EDF1F5"); f.update_yaxes(title="Net Sharpe")
    chart(f, key="breakeven")
takeaway(f"Higher-frequency signals lose most of their gross advantage to turnover. Monthly rebalancing retains most of the daily rule’s net Sharpe; "
         f"breakeven cost of ~{L['Breakeven cost bp']:.0f} bp vs. {P['Breakeven cost bp']:.0f} bp for static WML. Costs are modeled, not observed fills.")

st.markdown("### 4. Implementation constraints")
left, right = st.columns([1.3, 1], gap="large")
with left:
    ctitle("Capacity estimate", "· 1-day to 5-day execution")
    cc = cap.loc[[BASE, "DM2016", SELECTED]]
    lo, hi = cc["capacity low ($M, 1-day trading)"], cc["capacity high ($M, 5-day trading)"]
    f = go.Figure(go.Bar(y=[PLAIN, "Managed · daily", MANAGED], x=hi - lo, base=lo, orientation="h", marker=dict(color=[GREY, SKY, MAROON]), width=.5,
                         text=[f"${a:.0f}M – ${b:.0f}M" for a, b in zip(lo, hi)], textposition="outside", cliponaxis=False, hoverinfo="skip"))
    f = layout(f, 220, legend=False); f.update_layout(margin=dict(l=8, r=90, t=20, b=12))
    f.update_xaxes(title="Fund size, $ million", range=[0, 230], showgrid=True, gridcolor="#EDF1F5")
    chart(f, key="capacity")
    src("Based on 95th-percentile position size; short (loser) leg is the binding constraint.")
with right:
    html('<div class="tile" style="margin-top:.6rem"><div class="t">In scope</div>'
         '<ul><li>Transaction cost and borrow fee sensitivity</li><li>Participation caps and market impact (Mar 2006 – Mar 2026)</li><li>Liquidity-based capacity</li></ul>'
         '<div class="t" style="margin-top:1rem;color:#9B1C1C">Not yet in scope</div>'
         '<ul><li>Borrow availability and recall risk</li><li>P&amp;L impact of execution delay</li><li>Realized fills (live or paper)</li></ul></div>')

tab1, tab2 = st.tabs(["Cost sensitivity: ledger replay", "Capacity: execution feasibility"])
with tab1:
    a, b, c = st.columns(3)
    fee = a.slider("Trading cost · bp per dollar traded", 0, 50, 10, 1)
    borrow = b.slider("Short-leg borrow fee · % per year", 0.0, 10.0, 1.5, .5)
    period = c.selectbox("Period", [LIVE_LABEL, "Jan 1935 – Dec 2023", RECENT_LABEL])
    pa, pz = {LIVE_LABEL: LIVE, "Jan 1935 – Dec 2023": ("1935", "2023"), RECENT_LABEL: ("2024", "2026-03")}[period]

    def replay(name):
        x = panel.loc[panel.strategy.eq(name)].set_index("date")
        wl = x.w.shift(1)
        bc = np.where(wl >= 0, borrow / 100, .005) * wl.abs() / 252
        return ((1 + x.gross) * (1 - fee / 1e4 * x.traded) * (1 - x.hedge) - 1 - bc - x.financing).loc[pa:pz]

    q = pd.concat({MANAGED: replay(SELECTED), PLAIN: replay(BASE)}, axis=1).dropna()
    g, m = st.columns([2.2, 1], gap="large")
    with g:
        w = (1 + q).cumprod()
        f = go.Figure([go.Scatter(x=w.index, y=w[c], name=c, line=dict(color=col, width=2.4)) for c, col in [(MANAGED, MAROON), (PLAIN, GREY)]])
        f = layout(f, 270); log_axis(f, w.values.ravel()); f.update_yaxes(title="Growth of $1 (log scale)")
        chart(f, key="sim")
    with m:
        st.metric("Managed · net Sharpe", f"{sharpe(q[MANAGED]):.2f}")
        st.metric("Static · net Sharpe", f"{sharpe(q[PLAIN]):.2f}")
        st.metric("Managed · max drawdown", f"{drawdown(q[MANAGED]).min():.0%}".replace("-", "−"))
        st.download_button("Download daily returns", q.to_csv().encode(), "momentum_cost_scenario.csv", "text/csv")
    src("Positions held constant; fee assumptions varied. Winner-leg borrow fixed at 0.5% p.a. when exposure is negative.")
with tab2:
    kk = pd.read_csv(DATA / "K_execution_cost_sensitivity.csv")
    a, b, c, d = st.columns(4)
    aum = a.select_slider("Capital · $ million", options=[10, 100, 500], value=100)
    days = b.select_slider("Execution horizon · trading days", options=[1, 3, 5], value=3)
    part = c.select_slider("Participation cap · % of daily volume", options=[5, 10, 20], value=10)
    eta = d.select_slider("Market-impact coefficient", options=[0.0, .25, .5, 1.0], value=.5)
    row = kk.loc[(kk.period == "2006-2026") & kk.aum_M.eq(aum) & kk.execution_days.eq(days) & kk.participation_limit.round(4).eq(part / 100) & kk.impact_coefficient.eq(eta)].iloc[0]
    g, m = st.columns([2.2, 1], gap="large")
    with g:
        f = go.Figure(go.Bar(x=["Trading cost (linear)", "Market impact"], y=[row.annual_linear_cost_bps_AUM_priced, row.annual_temporary_impact_bps_AUM_priced],
                             marker_color=[BLUE, MAROON], text=[f"{row.annual_linear_cost_bps_AUM_priced:.0f} bp", f"{row.annual_temporary_impact_bps_AUM_priced:.0f} bp"],
                             textposition="outside", cliponaxis=False, width=.45))
        f = layout(f, 250, legend=False); f.update_layout(hovermode="closest"); f.update_yaxes(title="bp of AUM per year")
        chart(f, key="impact")
    with m:
        st.metric("Order dollars fully executable", f"{row.complete_orders_within_limit_pct:.1f}%")
        st.metric("Total cost · bp of AUM per year", f"{row.annual_total_cost_bps_AUM_priced:.0f}")
    src(f"Same order basket, {LIVE_LABEL}. Impact coefficients are illustrative, not calibrated; strategy Sharpe is not re-estimated.")

with st.expander("Crash mechanism: short-leg beta in rebounds"):
    beta = table("E_summary.xlsx", "Conditional betas 1927-2023").loc[["WIN", "LOS"]]
    f = go.Figure()
    for col, color, label in [("Bear-market beta, down months", SKY, "Bear market · market falls"), ("Bear-market beta, up months", MAROON, "Bear market · market rebounds")]:
        f.add_trace(go.Bar(x=["Past winners (held long)", "Past losers (held short)"], y=beta[col], name=label, marker_color=color, text=beta[col].round(2), textposition="outside", cliponaxis=False))
    f = layout(f, 280); f.update_layout(barmode="group", hovermode="closest"); f.update_yaxes(title="Market beta")
    chart(f, key="beta")
    st.markdown("In bear-market rebound months (1927–2023), the loser portfolio’s market beta was ~2x, versus <1x for winners. "
                "The short leg therefore drives losses in sharp recoveries. Historical association; not a causal estimate.")

# ================= 4 · FAILURES =================
section("failed", "Limitations", "Seven approaches tested and not recommended",
        "These results define the scope of next semester’s work.")
fails = []
g1 = h_full.loc[["skt: mu+risk", "skt: k+risk", SELECTED]]
f1 = go.Figure([go.Bar(name="Gross", x=["Skew-t μ+risk", "Skew-t k+risk", "Managed (monthly)"], y=g1["Sharpe gross"], marker_color="#CBD5DF"),
                go.Bar(name="Net", x=["Skew-t μ+risk", "Skew-t k+risk", "Managed (monthly)"], y=g1["Sharpe net"], marker_color=[NAVY, NAVY, MAROON])])
f1.update_layout(barmode="group"); f1.update_yaxes(title="Sharpe, 1935–2023")
fails.append(("Higher-frequency skew-t signals", "Rejected", f"Gross Sharpe of {g1.iloc[0, 0]:.2f} falls to {g1.iloc[0, 1]:.2f} net of costs due to high turnover.",
              "Evaluate signals on a net-of-cost basis.", f1))
auc = table("H_summary.xlsx", "crash_model_auc_oos")["1950-2023"].loc[["M3: combined", "s2 (raw)", "WML vol (raw)"]]
f2 = go.Figure(go.Bar(x=auc.values, y=["Combined crash model", "Market variance alone", "Momentum volatility alone"], orientation="h",
                      marker_color=[MAROON, GREY, GREY], text=[f"{v:.2f}" for v in auc.values], textposition="outside", cliponaxis=False))
f2.update_xaxes(range=[.5, .85], title="Crash-month AUC · out of sample, 1950–2023")
fails.append(("Combined crash-prediction model", "No improvement", "Did not outperform market variance alone in ranking crash months.",
              "Retain simple risk inputs; add variables only with incremental power.", f2))
au = table("H_summary.xlsx", "auc_2006_2026")["AUC"].loc[["turnover crowding", "comomentum", "WML vol"]]
f3 = go.Figure(go.Bar(x=au.values, y=["Turnover crowding", "Comomentum", "Momentum volatility"], orientation="h",
                      marker_color=[MAROON, MAROON, GREY], text=[f"{v:.2f}" for v in au.values], textposition="outside", cliponaxis=False))
f3.add_vline(x=.5, line_dash="dot", line_color=GREY); f3.update_xaxes(range=[.4, .8], title=f"Crash-month AUC · {LIVE_LABEL} (0.5 = coin flip)")
fails.append(("Crowding measures from public data", "Insufficient signal", "Volume-based crowding performed at or below chance; WML volatility performed better.",
              "Requires positioning and securities-lending data.", f3))
rr = pd.concat({MANAGED: series(SELECTED), PLAIN: series(BASE)}, axis=1).loc["2024":"2026-03"].dropna()
rw = (1 + rr).cumprod()
f4 = go.Figure([go.Scatter(x=rw.index, y=rw[c], name=c, line=dict(color=col, width=2.4)) for c, col in [(MANAGED, MAROON), (PLAIN, GREY)]])
f4.update_yaxes(title="Growth of $1")
fails.append(("Recent period, Jan 2024 – Mar 2026", "Underperformed", f"Net Sharpe {h_recent.loc[SELECTED, 'Sharpe net']:.2f} vs. {h_recent.loc[BASE, 'Sharpe net']:.2f} for static WML; reduced exposure lagged a low-volatility rally.",
              "Establish a dated forward record.", f4))
na = pd.read_csv(DATA / "news_auc.csv").set_index("signal")
ns = ["mkt_neg_share", "mkt_sent", "los_sent_chg", "s2"]
nl = ["Negative-news share", "Market sentiment (low)", "Loser-leg sentiment shock", "Market variance (benchmark)"]
f5 = go.Figure(go.Bar(x=na.loc[ns, "AUC (expected direction)"], y=nl, orientation="h", marker_color=[NAVY, NAVY, MAROON, GREY],
                      text=[f"{v:.2f}" for v in na.loc[ns, "AUC (expected direction)"]], textposition="outside", cliponaxis=False))
f5.add_vline(x=.5, line_dash="dot", line_color=GREY); f5.update_xaxes(range=[.3, .85], title="Crash-month AUC · 2000–2026 (0.5 = coin flip)")
fails.append(("News sentiment (RavenPack)", "No gain over DM2016", "Market negative-news share carries some crash information (AUC 0.65), but less than market variance; adding news to the crash model lowers out-of-sample AUC.",
              "News helps untimed momentum, not the DM2016 rule; test event-level news next.", f5))
tcd = pd.read_csv(DATA / "turnover_control.csv")
tcd = tcd[(tcd.strategy == "DM2016 monthly") & tcd["sample"].isin(["design 2006-2015", "evaluation 2016-2026"])]
lam_ch = tcd[tcd["chosen on design"]].lam.iloc[0]
f6 = go.Figure([go.Bar(name=lbl, x=["Design 2006–15", "Evaluation 2016–26"], y=tcd[tcd.lam == lam]["Sharpe net 10bp"].values, marker_color=col)
                for lam, lbl, col in [(0.0, "Full monthly rebalancing", NAVY), (lam_ch, "Turnover-penalized", MAROON)]])
f6.update_layout(barmode="group"); f6.update_yaxes(title="DM2016 net Sharpe, 10 bp")
fails.append(("Turnover-penalized rebalancing", "Not robust", "A turnover penalty in portfolio construction (IEOR E4576 Week 12 optimizer) cuts trading but lowers 2016–26 net Sharpe from 0.82 to 0.63.",
              "Momentum decays fast: tracking the target matters more than saving trades.", f6))
na2 = pd.read_csv(DATA / "ns_auc.csv").set_index("signal")
s7 = ["vix", "credit", "lc_loser_share", "vol_losers_end", "rate_chg", "s2"]
l7 = ["VIX level", "Credit spread", "Mega-cap share of losers", "Loser month-end volume", "10-year yield rising", "Market variance (benchmark)"]
f7 = go.Figure(go.Bar(x=na2.loc[s7, "AUC (expected direction)"], y=l7, orientation="h", marker_color=[NAVY, NAVY, MAROON, SKY, NAVY, GREY],
                      text=[f"{v:.2f}" for v in na2.loc[s7, "AUC (expected direction)"]], textposition="outside", cliponaxis=False))
f7.add_vline(x=.5, line_dash="dot", line_color=GREY); f7.update_xaxes(range=[.3, .85], title="Crash-month AUC (0.5 = coin flip)")
fails.append(("Large-cap, volume and macro signals", "No gain over DM2016", "VIX and credit spreads repeat what market variance already says; volume and rate changes do not precede crashes; adding any group lowers out-of-sample AUC.",
              "One lead for next semester: crashes are worse when mega caps sit in the loser leg.", f7))
for pair in [fails[i:i + 2] for i in range(0, len(fails), 2)]:
    cols = st.columns(2, gap="medium")
    for col, (title, tag, obs, lesson, fig) in zip(cols, pair):
        with col, st.container(border=True):
            html(f'<div class="fh"><h4>{title}</h4><span class="tag">{tag}</span></div><p class="fx">{obs}</p>')
            fig = layout(fig, 210, legend=len(fig.data) > 1)
            fig.update_layout(hovermode="closest", margin=dict(l=8, r=40, t=34, b=8))
            chart(fig, key=f"fail_{title}")
            html(f'<div class="lesson"><b>Implication:</b> {lesson}</div>')

# ================= 5 · NEXT SEMESTER =================
section("next", "Next steps", "Proposed workplan, Spring 2027",
        "Three workstreams, prioritized by relevance to the allocation decision.")
lanes = [("Forward paper trading", "Live implementation", "p1", 2, 7, "Ex-ante signal log; paper-trading ledger; monthly cost reconciliation", "Priority 1"),
         ("Tail-risk controls", "Downside protection", "p2", 3, 6, "Pre-registered tail overlays vs. monthly rule, net of costs", "Priority 2"),
         ("Portability", "Generalization", "p3", 4, 7, "Same protocol on additional markets and universes, with liquidity checks", "Priority 3")]
road = '<div class="road"><div class="rrow rhead"><span></span>' + "".join(f"<span>{m} 2027</span>" for m in ["Jan", "Feb", "Mar", "Apr", "May"]) + "</div>"
for name, q, cls, a, z, text, prio in lanes:
    road += (f'<div class="rrow"><div class="rname"><b>{name}<span class="prio">{prio}</span></b><small>{q}</small></div>'
             f'<div class="bar {cls}" style="grid-column:{a}/{z}">{text}</div></div>')
html(road + "</div>")
html('<div class="tiles">'
     '<div class="tile"><div class="t">Deliverable 1</div><div class="big">Dated signal log and paper-trading ledger</div><p>Monthly weights recorded ex-ante; realized vs. assumed costs reconciled.</p></div>'
     '<div class="tile"><div class="t">Deliverable 2</div><div class="big">Pre-registered tail-control candidates</div><p>Specified before testing to avoid fitting to historical data.</p></div>'
     '<div class="tile"><div class="t">Deliverable 3</div><div class="big">Cross-market results</div><p>Net performance with data-source and liquidity checks for each universe.</p></div></div>')

# ================= 6 · CONTINUATION =================
html('<div class="sec" id="ask"></div>')
with st.container(key="ask"):
    html('<span class="kicker">Recommendation</span>'
         '<div class="ask-title">Proceed to a forward test of managed WML</div>'
         '<div class="ask-deck">Historical results support the strategy net of stated costs. A dated, out-of-sample record is required before any allocation decision. We request the following from the sponsor:</div>'
         '<div class="asks">'
         '<div class="ask"><div class="n">01</div><b>Securities-lending data</b><span>Availability, fees and recall history for hard-to-borrow names.</span></div>'
         '<div class="ask"><div class="n">02</div><b>Target fund profile</b><span>Target market, AUM, and loss and cost tolerances.</span></div>'
         '<div class="ask"><div class="n">03</div><b>Monthly review</b><span>Standing review of signals, execution and paper P&amp;L.</span></div></div>'
         f'<div class="handoff">Handover: <code>python validate_all.py</code> reproduces all results and validates {len(audit)} metrics against the frozen baseline.</div>')

with st.expander("Methodology, definitions and data"):
    st.markdown(f"""**Static WML:** long past 12–2 month winners, short past losers; constant 1x exposure. **Managed WML:** Daniel–Moskowitz (2016) dynamic weight, rebalanced monthly; set at the close and held from the next trading day.

**Net Sharpe:** mean daily net return over its standard deviation, × √252. **Costs:** 10 bp per $ traded plus stated borrow fees. **Capacity:** liquidity-based estimate; not a guaranteed investable size. **AUC:** ability to rank crash months above other months (0.5 = random).

**Limitations:** 1935–2023 used for selection among 14 rules; {RECENT_LABEL} is an observed extension, not a pristine holdout. Data end March 31, 2026. CRSP and author inputs are held locally; this dashboard reads a derived summary bundle.""")
    st.dataframe(h_full, width="stretch")
    st.json(json.loads((DATA / "manifest.json").read_text()))
st.caption("IEOR4511 · p053 · Portfolio Hedging and Timing for Momentum Strategies")
