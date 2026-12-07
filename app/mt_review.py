"""IEOR4511 p053 technical progress review for the MT: seven workstreams, method, results, issues and open questions."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
NAVY = "#142C48"; MAROON = "#9B1C1C"; RED = "#C0504D"; BLUE = "#285781"; SKY = "#7FB2E5"; GREY = "#9AA5B1"
FONT = "Inter, -apple-system, 'Helvetica Neue', Arial, sans-serif"
TEAM = [("Jingyi Liao", "jl7629", "🐹", "#EEF3F7"), ("Haixin Shen", "hs3719", "🦊", "#F7EEEE"), ("Kathryn Lee", "yl6341", "🐰", "#EEF3F7"),
        ("Michael Wang", "zw3086", "🐼", "#F7EEEE"), ("Ruocheng Gu", "rg3797", "🐯", "#EEF3F7"), ("Xuanyu Wang", "xw3183", "🐨", "#F7EEEE"),
        ("Zhicheng Hu", "zh2759", "🐶", "#EEF3F7")]
# Presenter for each workstream. Fill in the team's agreed split; None shows "Presenter TBD".
OWNERS = {1: "Haixin Shen", 2: "Haixin Shen", 3: "Kathryn Lee", 4: "Michael Wang", 5: "Zhicheng Hu", 6: "Xuanyu Wang", 7: "Ruocheng Gu"}
MINUTES = {1: 1, 2: 2, 3: 3, 4: 2.5, 5: 2.5, 6: 2.5, 7: 2.5}
SEL = "DM2016, monthly rebalancing"; BASE = "WML constant 1x"

st.set_page_config(page_title="p053 · Technical review", page_icon="🧪", layout="wide")
st.markdown("<style>" + (HERE / "style.css").read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)

TABLES = json.loads((DATA / "tables.json").read_text(encoding="utf-8"))


def table(book, sheet):
    d = TABLES[book + ":" + sheet]
    return pd.DataFrame(d["data"], index=d["index"], columns=d["columns"])


def csv(name):
    return pd.read_csv(DATA / name)


def html(text):
    st.markdown(text, unsafe_allow_html=True)


def layout(fig, height=300, legend=True):
    fig.update_layout(height=height, font=dict(family=FONT, size=12, color=NAVY), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=8, r=16, t=34, b=10), showlegend=legend, legend=dict(orientation="h", y=1.12, x=0),
                      hovermode="closest", hoverlabel=dict(font_family=FONT, bgcolor="white"))
    common = dict(zeroline=False, automargin=True, tickfont=dict(color=GREY), showline=True, linecolor="#5B6B7D", linewidth=1,
                  ticks="outside", tickcolor="#5B6B7D", ticklen=4)
    fig.update_xaxes(showgrid=False, **common)
    fig.update_yaxes(gridcolor="#EDF1F5", **common)
    return fig


def chart(fig, key):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False, "displayModeBar": False}, key=key)


def src(text):
    html(f'<div class="src">{text}</div>')


def ctitle(text, sub=""):
    html(f'<div class="ct">{text} <span>{sub}</span></div>')


def bullets(items, cls="method"):
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def workstream(n, notebooks, status, title, question, kpis, approach):
    who = OWNERS.get(n)
    html(f'<div class="wsdiv" id="ws{n}"></div><div class="wskick"><span class="kicker">Workstream {n:02d}</span>'
         f'<span class="chip">{notebooks}</span><span class="chip {"ok" if status[1] else "ex"}">{status[0]}</span>'
         f'<span class="chip who">Presenter: {who or "TBD"}</span></div>'
         f'<div class="wstitle">{title}</div><div class="wsq">{question}</div>'
         '<div class="kpis k3">' + "".join(f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div><div class="d">{d}</div></div>' for l, v, d in kpis) + "</div>")
    left, right = st.columns([1, 1.5], gap="large")
    with left:
        html('<div class="appr"><div class="t">Approach</div><ol>' + "".join(f"<li>{a}</li>" for a in approach) + "</ol></div>")
    return right


def close(issues, discussion):
    body = "".join(f'<tr><td class="n">{i}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for i, (a, b, c) in enumerate(issues, 1))
    html('<div class="ct" style="margin-top:1rem">Issues identified and resolution</div>'
         f'<table class="it"><tr><th></th><th>Issue</th><th>Resolution</th><th>Impact</th></tr>{body}</table>'
         '<div class="disc"><div class="t">Discussion points for the MT</div><ol>' + "".join(f"<li>{q}</li>" for q in discussion) + "</ol></div>")


# ================= masthead =================
WS = [(1, "Data and WML construction"), (2, "Dynamic scaling rules"), (3, "Skew-t crash signal"), (4, "Costs, hedging and borrow"),
      (5, "Crash risk, crowding and warnings"), (6, "Selection framework"), (7, "Timing decay and execution")]
html('<div class="mast"></div><div class="course">Columbia University · IEOR4511</div>'
     '<div class="project"><b>p053</b> · Portfolio Hedging and Timing for Momentum Strategies</div>'
     '<div class="team">' + "".join(f'<div class="member"><div class="av" style="background:{bg}">{e}</div><div><b>{n}</b><span>{u}</span></div></div>' for n, u, e, bg in TEAM) + '</div>'
     '<div class="paper"><b>Technical progress review</b> · MT check-in with Ricky Shi (Occudo) · December 1, 2026. '
     'Base paper: Daniel and Moskowitz (2016), “Momentum Crashes,” <i>Journal of Financial Economics</i> 122(2), 221–247.</div>'
     '<nav class="nav">' + "".join(f'<a href="#ws{n}">{n:02d} {t}</a>' for n, t in WS) + "</nav>")

head = table("I_summary.xlsx", "headline_1935-2023")
audit = csv("key_metric_comparison.csv")
audit_matches = int(audit["within_1e-8"].eq(True).sum())
audit_changed = len(audit) - audit_matches
audit_label = f"Updated; {audit_changed}/{len(audit)} reference differences" if audit_changed else f"Frozen; {len(audit)} metrics"
sel = table("I_summary.xlsx", "selection_bootstrap")
selection_meta = json.loads((DATA / "selection_metadata.json").read_text(encoding="utf-8"))
FINAL_SEL = selection_meta["selected"]
VALUE = selection_meta["added_candidate"]
html('<div class="hero-title" style="font-size:1.9rem">Technical progress review: <em>seven workstreams</em></div>'
     '<div class="hero-deck">Scope: data construction through execution analysis (notebooks A–K). Each workstream covers approach, key results, '
     'issues identified with their resolution, and discussion points for the MT. Figures use recomputed outputs; the old-reference audit is shown separately.</div>')
html('<div class="pipe2"><span>A · CRSP build</span><i>→</i><span>B2 · scaling rules</span><i>→</i><span>C · skew-t</span><i>→</i>'
     '<span>D, G · costs, borrow</span><i>→</i><span>E, F, H · crash, crowding, alarms</span><i>→</i><span>I · selection</span><i>→</i><span>J, K · decay, execution</span></div>')
agenda = [(1, "A", "Daily WML correlation with author series", "0.982", "Validated"),
          (2, "B2", "Replication error vs. author code, 8 series", "0.0", "Validated"),
          (3, "C, D-fix", "Pre-selected skew-t fix, 2024 – Mar 2026 Sharpe", "−1.80 → +0.52", "Exploratory"),
          (4, "D, G", "DM2016 breakeven cost vs. WML, full convention", "~64 bp", "Assumption-based"),
          (5, "E, F, H", "Crash-model AUC, combined vs. market variance", "0.76 vs. 0.79", "Exploratory"),
          (6, "I", "Expanded 15-strategy selection, net Sharpe 1935–2023", f"{head.loc[FINAL_SEL, 'Sharpe net']:.2f}", "Updated; 15 candidates"),
          (7, "J, K", "DM2016 timing gain, pre- vs. post-2016", "+0.49 vs. +0.23", "Exploratory")]
rows = ('<tr><td><b>00</b>Opening: scope, pipeline, headline results<small>All notebooks</small></td><td>Jingyi Liao</td><td style="white-space:normal">Agenda and hand-offs</td><td></td><td></td><td>1.5 min</td></tr>'
        + "".join(f'<tr><td><b>{n:02d}</b>{dict(WS)[n]}<small>Notebook {nb}</small></td><td>{OWNERS[n] or "TBD"}</td><td style="white-space:normal">{k}</td><td>{v}</td><td>{s}</td><td>{MINUTES[n]} min</td></tr>'
                  for n, nb, k, v, s in agenda)
        + '<tr><td><b>08</b>Wrap-up: consolidated discussion points<small>Open questions from all workstreams</small></td><td>Jingyi Liao</td><td style="white-space:normal">MT guidance and next check-in</td><td></td><td></td><td>1 min</td></tr>')
html(f'<table class="cmp agenda"><tr><th>Agenda item</th><th>Presenter</th><th>Headline metric</th><th>Value</th><th>Status</th><th>Time</th></tr>{rows}</table>')
src("Total about 18 minutes. Presenters cover the title, the three figures and one chart; the issues table and discussion points are reference material for Q&amp;A.")

# ================= follow-ups to the December 1 review =================
lag = csv("execution_lag.csv"); qd = csv("quintiles_vs_deciles.csv"); lb = csv("skewt_lookback.csv")
g_rob = table("G_summary.xlsx", "Parameter robustness")
html('<div class="wsdiv" id="followups"></div><div class="wskick"><span class="kicker">Follow-ups</span><span class="chip">Since the December 1 review</span>'
     '<span class="chip ex">DM/WML diagnostics; value execution untested</span></div>'
     '<div class="wstitle">MT questions from December 1: execution timing has negligible effect; deciles retained; look-back choices tested</div>'
     '<div class="wsq">Script: scripts/mt_followups.py. Outputs: results/mt_followups/.</div>')
L = lag.set_index(["strategy", "sample"])
sel_full, sel_live = L.loc[(SEL, "1935-2023")], L.loc[(SEL, "2006-2026")]
mu = L.loc[("skt: mu+risk", "1935-2023")]
q = qd.set_index("construction")
dec, qui = q.iloc[0], q.iloc[1]
lbs = lb[lb.variant == "risk z-score | signed"].set_index("look-back (years)")
html('<div class="kpis">'
     f'<div class="kpi"><div class="l">One extra day of execution lag</div><div class="v">{sel_full["net Sharpe, base"]:.3f} → {sel_full["net Sharpe, +1 day"]:.3f}</div><div class="d">Monthly DM reference, net Sharpe 1935–2023; 2006–26: {sel_live["net Sharpe, base"]:.3f} → {sel_live["net Sharpe, +1 day"]:.3f}</div></div>'
     f'<div class="kpi"><div class="l">Quintiles vs. deciles, WML Sharpe</div><div class="v">{qui["Sharpe"]:.2f} vs. {dec["Sharpe"]:.2f}</div><div class="d">2006–26 monthly, gross; correlation {qui["correlation with deciles"]:.2f}</div></div>'
     f'<div class="kpi"><div class="l">Skew-t fix, validation by look-back</div><div class="v">{lbs["Sharpe, validation 2010-2023"].min():.2f}–{lbs["Sharpe, validation 2010-2023"].max():.2f}</div><div class="d">1, 2, 3, 5 years vs. 0.53 for DM2016</div></div>'
     f'<div class="kpi"><div class="l">DM2016 bear-indicator look-back</div><div class="v">{g_rob.iloc[[3, 15, 19]]["Sharpe 1945-2023"].min():.2f}–{g_rob.iloc[[3, 15, 19]]["Sharpe 1945-2023"].max():.2f}</div><div class="d">1, 2, 3 years; Sharpe 1945–2023, notebook G</div></div>'
     '</div>')
t1, t2, t3 = st.tabs(["Execution lag", "Quintiles vs. deciles", "Look-back windows"])
with t1:
    pick = [SEL, "DM2016", "BS2015", "cdVol", BASE, "skt: mu+risk"]
    d = L.xs("1935-2023", level="sample").loc[pick]
    rows = "".join(f'<tr class="{"hl" if s == SEL else ""}"><td>{s}</td><td>{r["net Sharpe, base"]:.3f}</td><td>{r["net Sharpe, +1 day"]:.3f}</td><td>{r["change"]:+.3f}</td></tr>' for s, r in d.iterrows())
    ctitle("Net Sharpe with one extra trading day before a new position earns", "· 1935–2023, full cost convention")
    html(f'<table class="cmp"><tr><th>Strategy</th><th>Base</th><th>+1 day</th><th>Change</th></tr>{rows}</table>')
    src("Base: weight set at the close of day t−1 earns day t. Lagged: the same weight first earns day t+1; trading costs, borrow and financing shift with it. "
        f"Fast skew-t μ+risk falls from {mu['net Sharpe, base']:.2f} to {mu['net Sharpe, +1 day']:.2f}; monthly DM2016 is unaffected.")
with t2:
    rows = "".join(f"<tr><td>{i}</td><td>{int(r['avg. stocks in the two legs']):,}</td><td>{r['annual mean %']:.1f}%</td><td>{r['annual vol %']:.1f}%</td><td>{r['Sharpe']:.2f}</td>"
                   f"<td>{r['max DD %']:.0f}%</td><td>{int(r['months below -10%'])}</td></tr>" for i, r in q.iterrows())
    ctitle("Value-weighted WML from our CRSP build", "· 242 months to Mar 2026, before costs")
    html(f'<table class="cmp"><tr><th>Construction</th><th>Stocks</th><th>Mean</th><th>Vol</th><th>Sharpe</th><th>Max DD</th><th>Months &lt; −10%</th></tr>{rows}</table>')
    src("Quintiles double the stock count and soften crashes, but halve the return spread: momentum is concentrated in the extreme deciles. Deciles follow Daniel and Moskowitz (2016).")
with t3:
    f = go.Figure([go.Bar(name=c.replace("Sharpe, ", ""), x=[f"{y}y" for y in lbs.index], y=lbs[c], marker_color=col)
                   for c, col in [("Sharpe, design 1935-2009", "#B8C6D4"), ("Sharpe, validation 2010-2023", NAVY), ("Sharpe, recent 2024-2026", MAROON)]])
    f.add_hline(y=0.534, line_dash="dot", line_color=GREY, annotation_text="DM2016 validation 0.53", annotation_position="top left")
    f.update_layout(barmode="group"); f = layout(f, 280); f.update_yaxes(title="Sharpe, gross"); f.update_xaxes(title="Z-score look-back of the selected skew-t fix")
    chart(f, "fu_lookback")
    src("No look-back closes the gap to DM2016 in validation. The 5-year window had the highest design-period Sharpe, the pre-set criterion.")

# ================= new research since December 1 =================
na = csv("news_auc.csv").set_index("signal"); nw = csv("news_walk_forward.csv"); tc = csv("turnover_control.csv")
NEWS_LABEL = {"mkt_sent": "Market sentiment (low)", "mkt_neg_share": "Market negative-news share", "mkt_sent_chg": "Market sentiment shock",
              "mkt_log_n_chg": "Market news-volume shock", "los_sent": "Loser-leg sentiment", "los_sent_chg": "Loser-leg sentiment shock",
              "los_minus_win_sent": "Loser minus winner sentiment", "los_stories_chg": "Loser-leg news-volume shock",
              "s2": "Market variance (benchmark)", "WML vol": "Momentum volatility (benchmark)"}
m2 = nw[(nw["forecasts from"] == "2008-01") & (nw.model == "M2: DM2016 states")]["out-of-sample AUC"].iloc[0]
m2n = nw[(nw["forecasts from"] == "2008-01") & (nw.model == "M2 + market news")]["out-of-sample AUC"].iloc[0]
tcx = tc.set_index(["strategy", "sample"])
dm_ch = tc[(tc.strategy == "DM2016 monthly") & tc["chosen on design"]].lam.iloc[0]
pick = lambda strat, lam, smp: tc[(tc.strategy == strat) & (tc.lam == lam) & (tc["sample"] == smp)].iloc[0]
d0, d1 = pick("DM2016 monthly", 0.0, "evaluation 2016-2026"), pick("DM2016 monthly", dm_ch, "evaluation 2016-2026")
html('<div class="wsdiv" id="newresearch"></div><div class="wskick"><span class="kicker">New research</span><span class="chip">Since the December 1 review</span>'
     '<span class="chip ex">DM/WML diagnostics; value execution untested</span></div>'
     '<div class="wstitle">Five new ideas tested: news, large caps, volume, macro and turnover control; none improves DM2016 out of sample</div>'
     '<div class="wsq">Response to the MT’s request for new information and new methods. Scripts: scripts/news/ (RavenPack via WRDS, after DataDrivenMethods/sentlib) '
     'scripts/new_signals/ (large caps, volume, FRED macro; ideas raised by the MT) and scripts/turnover_control.py (after the IEOR E4576 Week 12 turnover optimizer).</div>')
html('<div class="kpis">'
     f'<div class="kpi"><div class="l">Best news signal, crash AUC</div><div class="v">{na.loc["mkt_neg_share", "AUC (expected direction)"]:.2f}</div><div class="d">Market negative-news share vs. {na.loc["mkt_neg_share", "AUC of market variance, same months"]:.2f} for market variance, 2000–2026</div></div>'
     f'<div class="kpi"><div class="l">Crash model with news, out of sample</div><div class="v">{m2:.2f} → {m2n:.2f}</div><div class="d">DM2016 states vs. + market news, forecasts 2008–2026</div></div>'
     f'<div class="kpi"><div class="l">Turnover control on DM2016</div><div class="v">{d0["Sharpe net 10bp"]:.2f} → {d1["Sharpe net 10bp"]:.2f}</div><div class="d">Net Sharpe 2016–26, penalty chosen on 2006–15</div></div>'
     f'<div class="kpi"><div class="l">Turnover saved</div><div class="v">{d0["turnover x / yr"]:.1f}x → {d1["turnover x / yr"]:.1f}x</div><div class="d">Per year, 2016–26; slower tracking costs more alpha than it saves</div></div>'
     '</div>')
t1, t2, t4, t3 = st.tabs(["News sentiment: crash AUC", "News sentiment: models and rules", "Large caps, volume, macro", "Turnover-penalized rebalancing"])
with t1:
    order = ["mkt_neg_share", "mkt_sent", "mkt_log_n_chg", "mkt_sent_chg", "los_stories_chg", "los_minus_win_sent", "los_sent_chg", "los_sent", "WML vol", "s2"]
    v = na.loc[order, "AUC (expected direction)"]
    f = go.Figure(go.Bar(y=[NEWS_LABEL[i] for i in order], x=v.values, orientation="h", text=[f"{x:.2f}" for x in v.values], textposition="outside", cliponaxis=False,
                         marker_color=[GREY if i in ("s2", "WML vol") else (NAVY if i.startswith("mkt") else MAROON) for i in order]))
    f.add_vline(x=0.5, line_dash="dot", line_color=GREY)
    f = layout(f, 360, legend=False); f.update_xaxes(range=[0.3, 0.85], title="AUC for next-month WML crashes (direction fixed in advance; 0.5 = coin flip)")
    ctitle("RavenPack news signals vs. benchmarks", "· market signals 2000–2026, loser-leg signals 2006–2026")
    chart(f, "news_auc")
    src("Construction as in sentlib: relevance ≥ 90, detected and novel events, technical-analysis stories dropped, 15:30 New York cutoff, so news known at the month-end close only.")
with t2:
    rows = "".join(f"<tr><td>{r.model}<small>training from {r['training from']}</small></td><td>{r['forecasts from']}</td><td>{int(r['crash months'])}</td><td>{r['out-of-sample AUC']:.2f}</td></tr>" for _, r in nw.iterrows())
    ctitle("Walk-forward crash models, refit every January")
    html(f'<table class="cmp"><tr><th>Model</th><th>Forecasts from</th><th>Crash months</th><th>Out-of-sample AUC</th></tr>{rows}</table>')
    pr = csv("news_position_rules.csv")
    pr = pr[pr.rule == "mkt_neg_share"].set_index(pr.columns[0])
    rows = "".join(f"<tr><td>{i}</td><td>{r.Sharpe:.2f}</td><td>{r['Max drawdown %']:.0f}%</td><td>{r['Worst month %']:.0f}%</td></tr>" for i, r in pr.iterrows())
    ctitle("Halve exposure when market negative-news share is in its top third", "· monthly, before costs, 2000–2026")
    html(f'<table class="cmp"><tr><th>Strategy</th><th>Sharpe</th><th>Max DD</th><th>Worst month</th></tr>{rows}</table>')
    src("News helps untimed WML (Sharpe and drawdown improve) but not DM2016: its crash information is largely already in market variance and the bear indicator.")
with t4:
    na2 = csv("ns_auc.csv").set_index("signal"); nw2 = csv("ns_walk_forward.csv"); pr2 = csv("ns_position_rules.csv")
    LBL = {"lc_rebound": "Large losers minus large winners, last month", "lc_loser_share": "Mega-cap share of the loser leg",
           "vol_losers": "Loser abnormal dollar volume", "vol_market": "Market abnormal dollar volume", "vol_losers_end": "Loser month-end volume spike",
           "vix": "VIX level", "vix_chg": "VIX falling", "credit": "Credit spread level", "credit_chg": "Credit spread tightening",
           "rate_chg": "10-year yield rising", "fed_chg_3m": "Fed funds rising, 3 months", "s2": "Market variance (benchmark)", "WML vol": "Momentum volatility (benchmark)"}
    order = ["lc_loser_share", "lc_rebound", "vol_losers_end", "vol_market", "vol_losers", "vix", "credit", "vix_chg", "credit_chg", "rate_chg", "fed_chg_3m", "s2"]
    v = na2.loc[order, "AUC (expected direction)"]
    colmap = {"large caps": MAROON, "volume": SKY, "macro": NAVY, "benchmark": GREY}
    f = go.Figure(go.Bar(y=[LBL[i] for i in order], x=v.values, orientation="h", text=[f"{x:.2f}" for x in v.values], textposition="outside", cliponaxis=False,
                         marker_color=[colmap[na2.loc[i, "group"]] for i in order]))
    f.add_vline(x=0.5, line_dash="dot", line_color=GREY)
    f = layout(f, 400, legend=False); f.update_xaxes(range=[0.3, 0.85], title="AUC for next-month WML crashes (direction fixed in advance)")
    ctitle("MT-suggested signals", "· large caps and volume 2006–2026 (CRSP); macro from 1990 or earlier (FRED)")
    chart(f, "ns_auc")
    rows = "".join(f"<tr><td>{r.model}<small>{r.group}; training from {r['training from']}</small></td><td>{r['forecasts from']}</td><td>{int(r['crash months'])}</td><td>{r['out-of-sample AUC']:.2f}</td></tr>" for _, r in nw2.iterrows())
    html(f'<table class="cmp"><tr><th>Walk-forward model</th><th>Forecasts from</th><th>Crash months</th><th>Out-of-sample AUC</th></tr>{rows}</table>')
    p2 = pr2[(pr2.strategy == "DM2016") & (pr2.rule == "lc_loser_share")]
    src(f"VIX and credit spreads match market variance (AUC 0.75 and 0.72) and add nothing to DM2016; rate rises do not precede crashes. "
        f"The one encouraging result supports the MT’s large-cap intuition: halving DM2016 when mega caps are a large share of the loser leg lifts Sharpe "
        f"{p2.Sharpe.iloc[0]:.2f} → {p2.Sharpe.iloc[1]:.2f} and halves the worst month ({p2['Worst month %'].iloc[0]:.0f}% → {p2['Worst month %'].iloc[1]:.0f}%), 2006–2026, before costs; "
        "with 22 signal-strategy pairs tested, this is a hypothesis for next semester, not a finding.")
with t3:
    rows = ""
    for strat in ["WML", "DM2016 monthly"]:
        for lam in sorted(tc.lam.unique()):
            a, e = pick(strat, lam, "design 2006-2015"), pick(strat, lam, "evaluation 2016-2026")
            hl = "hl" if bool(a["chosen on design"]) else ""
            rows += (f'<tr class="{hl}"><td>{strat}<small>penalty {lam:g}{" · chosen on design" if hl else ""}</small></td><td>{a["Sharpe net 10bp"]:.2f}</td>'
                     f'<td>{e["Sharpe net 10bp"]:.2f}</td><td>{e["Sharpe net 30bp"]:.2f}</td><td>{e["turnover x / yr"]:.1f}x</td></tr>')
    ctitle("Net Sharpe by turnover penalty", "· monthly, stock level, trading costs only")
    html(f'<table class="cmp"><tr><th>Strategy</th><th>Design 2006–15, 10 bp</th><th>Eval. 2016–26, 10 bp</th><th>Eval., 30 bp</th><th>Turnover, eval.</th></tr>{rows}</table>')
    src("min ½‖x − target‖² + penalty·Σ|x − current| subject to dollar neutrality: the course optimizer with Σ = I. "
        "Closed form verified against the course OSQP solver (max difference 2.4e-6); penalty 0 reproduces our monthly WML exactly.")

# ================= 01 =================
right = workstream(1, "Notebook A · 01_build_momentum", ("Validated", True),
    "CRSP rebuild tracks author WML at 0.98 daily correlation; extended to March 2026",
    "Objective: reconstruct the momentum deciles from CRSP stock data and extend the series beyond the authors’ 2023 end date.",
    [("Daily WML correlation", "0.982", "WIN 0.994 · LOS 0.988 · 4,509 overlap days"),
     ("Extension", "27 months", "Jan 2024 – Mar 2026, our construction"),
     ("Delisting assumption, Sharpe impact", "≤ 0.001", "Total-loss vs. last-mark case, all strategies")],
    ["Monthly sort on 12–2 month past return into deciles; WML = decile 10 less decile 1.",
     "Eligibility tested at formation only (EQTY/COM/NS; exchanges N, A, Q; active; positive market cap; observed return).",
     "Holdings-and-cash ledger across all ten deciles; CIZ delisting returns applied once; proceeds held as cash to month-end.",
     "Author series retained through 2023; our construction appended from January 2024."])
with right:
    t1, t2 = st.tabs(["Agreement with author series", "Return by decile"])
    with t1:
        a = csv("A_author_comparison_12_2.csv")
        rows = "".join(f'<tr><td>{r.frequency.title()} {r.series}</td><td>{r.n:,}</td><td>{r.correlation:.3f}</td><td>{r.mean_ours*100:.2f}%</td><td>{r.mean_author*100:.2f}%</td></tr>' for r in a.itertuples())
        ctitle("Our CRSP build vs. author files", "· overlap period, 2006–2023")
        html(f'<table class="cmp"><tr><th>Series</th><th>Observations</th><th>Correlation</th><th>Mean (ours)</th><th>Mean (author)</th></tr>{rows}</table>')
    with t2:
        d = csv("A_figure_summary_monthly_12_2.csv"); d = d[d.portfolio.str.match(r"^D\d+$")]
        f = go.Figure(go.Bar(x=d.portfolio, y=d.annual_return * 100, marker_color=[MAROON if p in ("D1", "D10") else "#B8C6D4" for p in d.portfolio],
                             text=[f"{v*100:.1f}%" for v in d.annual_return], textposition="outside", cliponaxis=False))
        f = layout(f, 260, legend=False); f.update_yaxes(title="Annualized return", ticksuffix="%")
        ctitle("Annualized return by decile", "· our CRSP build, 242 months to Mar 2026; spread concentrated in D1 and D10")
        chart(f, "a_deciles")
close([("Missing ordinary returns on held securities", "Book value held flat and flagged", "Assumption; no return recovered"),
       ("Missing delisting returns", "Base case at last mark; separate total-loss case", "≤ 0.001 Sharpe, 2024–26"),
       ("Securities non-tradable at month-end", "Retained in original portfolio; reduce capital for next rebalance", "Capital drag, small"),
       ("Share-code fields insufficient for exact SHRCD 10/11 universe", "Approximate common-stock filter", "Correlation 0.982, not 1.0; monthly LOS mean 0.13% vs. 0.41%"),
       ("Author data end in 2023", "Spliced to our construction from Jan 2024; labeled in every comparison", "Construction break in 2024")],
      ["Is an approximate common-stock universe acceptable, or should share codes be sourced from another CRSP table?",
       "Which treatment of missing delisting returns does Occudo apply in production?"])

# ================= 02 =================
au, rt, oos = table("B2_summary.xlsx", "Daily - author"), table("B2_summary.xlsx", "Daily - real-time"), table("B2_summary.xlsx", "Daily - OOS")
right = workstream(2, "Notebook B2 · 02_strategies", ("Validated", True),
    "Author code replicated exactly; real-time scaling lowers DM2016 Sharpe modestly, from 1.40 to 1.33",
    "Objective: reproduce the four benchmark scaling rules and remove look-ahead from their volatility normalization.",
    [("Replication error", "0.0", "Max absolute error, 8 daily and monthly series"),
     ("DM2016 Sharpe, real-time", f"{rt.loc['Sharpe', 'DM2016']:.2f}", f"vs. {au.loc['Sharpe', 'DM2016']:.2f} with author scaling"),
     ("2024 – Mar 2026, DM2016 vs. WML", "p = 0.10", "Sharpe gap −0.14; not significant")],
    ["Python translation of ecoEvalDaily.m and ecoEvalMonthly.m: WML, BS2015 (1/126-day volatility), cdVol (1/downside volatility), DM2016 (forecast return / variance).",
     "Observation-level comparison with replication_data.xlsx, daily and monthly.",
     "Real-time variant: expanding-window normalization, position limits [−2, 4], five-year warm-up.",
     "Real-time rules evaluated on the Jan 2024 – Mar 2026 extension."])
with right:
    names = list(au.columns)
    f = go.Figure([go.Bar(name="Author scaling, 1927–2023", x=names, y=au.loc["Sharpe"], marker_color="#B8C6D4"),
                   go.Bar(name="Real-time, 1935–2023", x=names, y=rt.loc["Sharpe"], marker_color=NAVY),
                   go.Bar(name="Real-time, 2024 – Mar 2026", x=names, y=oos.loc["Sharpe"], marker_color=MAROON)])
    f.update_layout(barmode="group"); f = layout(f, 300); f.update_yaxes(title="Sharpe, daily, before costs")
    ctitle("Sharpe by scaling convention and period")
    chart(f, "b_sharpe")
close([("Author scaling uses full-sample volatility (look-ahead)", "Expanding-window estimates", "DM2016 Sharpe 1.40 to 1.33; ranking unchanged"),
       ("Real-time rules require a warm-up period", "Start 1935; 1932 not backfilled", "1932 crash outside real-time sample"),
       ("Monthly BS2015 and cdVol show extreme worst months (−75%, −83%)", "Reported; daily scaling preferred for volatility rules", "Tail risk of monthly vol scaling"),
       ("All timing rules trail WML in 2024 – Mar 2026", "Bootstrap test of Sharpe differences", "p = 0.08–0.18; not significant")],
      ["Should the benchmark be constant WML or volatility-matched WML?",
       "Are position limits of [−2, 4] consistent with Occudo’s gross-exposure limits?"])

# ================= 03 =================
rd = table("C_summary.xlsx", "Repair diagnosis")
oos = csv("D_oos_performance.csv").set_index("Unnamed: 0")
FIX = "risk z-score | signed"
right = workstream(3, "Notebook C · 03_skewt; scripts D_skewt_fixes", ("Replicated; fix exploratory", False),
    "Skew-t signal replicated exactly; a pre-selected fix restores a positive 2024–26 Sharpe but still trails DM2016",
    "Objective: test whether the Bianchi, De Polis and Petrella skew-t crash-risk signal adds to DM2016, diagnose its 2024–26 failure, and test a repair.",
    [("Selected fix, 2024 – Mar 2026", f"{oos.loc['risk (baseline)', 'Sharpe']:.2f} → {oos.loc[FIX, 'Sharpe']:+.2f}", "Sharpe, gross; baseline risk signal vs. z-score, signed"),
     ("DM2016, same window", f"{oos.loc['DM2016 (benchmark)', 'Sharpe']:.2f}", "Fix still trails the benchmark"),
     ("μ+risk Sharpe, gross vs. net", f"{head.loc['skt: mu+risk', 'Sharpe gross']:.2f} → {head.loc['skt: mu+risk', 'Sharpe net']:.2f}", "1935–2023; 86 position changes a year")],
    ["Python/numba port of sktFilter22.m and realTimeDaily.m; monthly re-estimation on 1,129 dates; exact replication of μ, σ, ρ and positions.",
     "Diagnosis of 2024–26 failure by signal component (σ, ρ, risk = σ × ρ).",
     "Eight variants: signal standardized to a 5-year trailing z-score; no short positions outside bear markets (“signed”); ρ only.",
     "Variant chosen on 1935–2009 design and 2010–2023 validation, before 2024–26 results were run; out-of-sample run once.",
     "Scripts D_skewt_fixes.py and D_skewt_fixes_oos.py; inputs B2_strategies_daily.csv and C_skewt_daily.csv; outputs D_oos_performance.csv, D_oos_table.tex, D_variant_positions.csv."])
with right:
    t1, t2, t3 = st.tabs(["2024–26 fix results", "Sharpe by subperiod", "Signal diagnosis"])
    with t1:
        order = ["risk (baseline)", "risk (baseline) | signed", "rho z-score", "rho only", "risk z-score", FIX, "skt_risk_Ib (benchmark)", "DM2016 (benchmark)"]
        o = oos.loc[order, "Sharpe"]
        colors = [RED if v < 0 else (MAROON if i == FIX else (NAVY if "DM2016" in i else "#B8C6D4")) for i, v in o.items()]
        f = go.Figure(go.Bar(y=[i.replace(" (benchmark)", "") for i in o.index], x=o.values, orientation="h", marker_color=colors,
                             text=[f"{v:+.2f}" for v in o.values], textposition="outside", cliponaxis=False))
        f.add_vline(x=0, line_color=GREY, line_width=1)
        f = layout(f, 300, legend=False); f.update_xaxes(title="Sharpe, Jan 2024 – Mar 2026, gross of costs", range=[-2.3, 1.2])
        ctitle("Skew-t variants vs. benchmarks", "· selected fix in maroon")
        chart(f, "c_fix")
    with t2:
        sp = table("C_summary.xlsx", "Subperiod Sharpe")
        f = go.Figure()
        for c, col, w in [("DM2016", NAVY, 3), ("skt_mu_risk", MAROON, 2), ("skt_k_risk", RED, 2), ("skt_risk_Ib", SKY, 2)]:
            f.add_trace(go.Scatter(x=sp.index, y=sp[c], name=c, mode="lines+markers", line=dict(color=col, width=w)))
        f.add_hline(y=0, line_color=GREY, line_width=1)
        f = layout(f, 290); f.update_yaxes(title="Sharpe, before costs")
        chart(f, "c_sub")
    with t3:
        rows = "".join(f"<tr><td>{i}</td><td>{r.iloc[0]:.0%}</td><td>{r.iloc[1]:.0%}</td><td>{r.iloc[2]:.0%}</td><td>{r.iloc[3]:.0%}</td><td>{r.iloc[4]:+.2f}</td></tr>" for i, r in rd.iterrows())
        ctitle("Signal components, historical percentile")
        html(f'<table class="cmp"><tr><th>Period</th><th>σ</th><th>ρ</th><th>Risk</th><th>Forecast &lt; 0</th><th>Avg. position</th></tr>{rows}</table>')
close([("Persistent false crash alarms in 2024–26", "σ trended up from around 2000; the two unconditional strategies sat near flat or short through momentum rallies", "k+risk Sharpe −1.83; average position −0.02"),
       ("Raw risk signal not comparable across regimes", "5-year trailing z-score; no shorting outside bear markets (the fix is therefore not market-neutral)", "Selected fix +0.52 vs. −1.80 baseline"),
       ("Risk of choosing the fix after seeing 2024–26", "Variant fixed on 1935–2009 and 2010–2023 before the single out-of-sample run", "Exploratory; timing of the choice not independently verifiable from the files; notebook I selection unchanged"),
       ("Fix still trails DM2016 (0.52 vs. 0.78)", "Skew-t rules excluded from the recommendation", "No change to selected strategy"),
       ("μ+risk trades 86 times a year", "Evaluated net of costs and with execution delay", "Net Sharpe 0.56; one-day delay cuts gross to 0.99")],
      ["Does the z-score fix warrant a cost-inclusive test, or should the skew-t workstream be closed given it trails DM2016?",
       "Is a recalibration of the skew-t filter for the post-2000 volatility regime known?"])

# ================= 04 =================
right = workstream(4, "Notebooks D, G · 04, 07", ("Assumption-based", False),
    "Full cost convention cuts DM2016 breakeven from ~250 bp to ~64 bp; ranking holds under borrow stress",
    "Objective: measure what survives realistic trading costs, borrow fees, execution delay and factor hedging.",
    [("DM2016 breakeven vs. WML", "~64 bp", "Full convention, 2006–26; ~250 bp paper convention"),
     ("DM2016 Sharpe, tiered borrow", "0.50", "2006–26; 0.44 under 2x fee stress"),
     ("WML in spring 2009, 3-factor hedged", "−58%", "vs. −76% unhedged")],
    ["Paper convention charges position changes only; full convention adds monthly re-sort turnover from the A ledger (2006 – Mar 2026).",
     "Signal decay: positions applied 1 to 21 trading days late.",
     "Market and Fama–French 3-factor hedges; attribution to average exposure vs. timing.",
     "Borrow: flat 0–5% (1935–2023); size-tiered 5% / 1.5% / 0.3% (2006–2026), 2x stress; wipe-out fee.",
     "Robustness: 9 parameter variants, 6 momentum definitions, by decade."])
with right:
    t1, t2, t3 = st.tabs(["Net Sharpe vs. cost", "Execution delay", "Hedging in crashes"])
    with t1:
        cf = table("D_summary.xlsx", "Costs full 2006-2026"); x = [int(c.replace("bp", "")) for c in cf.columns]
        f = go.Figure([go.Scatter(x=x, y=cf.loc[s], name=s, mode="lines+markers", line=dict(color=c, width=3 if s == "DM2016" else 1.8))
                       for s, c in [("DM2016", NAVY), ("BS2015", SKY), ("skt_risk_Ib", GREY), ("WML", RED), ("skt_mu_risk", MAROON)]])
        f.add_hline(y=0, line_color=GREY, line_width=1)
        f = layout(f, 290); f.update_xaxes(title="Cost, bp per $ traded (full convention)", tickvals=x); f.update_yaxes(title="Net Sharpe, 2006 – Mar 2026")
        chart(f, "d_cost")
    with t2:
        dc = table("D_summary.xlsx", "Signal decay 1935-2023"); x = [int(c.split()[1].rstrip("d")) for c in dc.columns]
        f = go.Figure([go.Scatter(x=x, y=dc.loc[s], name=s, mode="lines+markers", line=dict(color=c, width=3 if s == "DM2016" else 1.8))
                       for s, c in [("DM2016", NAVY), ("skt_mu_risk", MAROON), ("skt_k_risk", RED), ("BS2015", SKY), ("WML", GREY)]])
        f = layout(f, 290); f.update_xaxes(title="Execution delay, trading days", tickvals=x); f.update_yaxes(title="Sharpe, 1935–2023")
        chart(f, "d_decay")
    with t3:
        hc = table("D_summary.xlsx", "Hedge crash periods")
        f = go.Figure([go.Bar(name=c, x=hc.index, y=hc[c], marker_color=col, text=[f"{v:.0f}%" for v in hc[c]], textposition="outside", cliponaxis=False)
                       for c, col in [("unhedged", RED), ("market hedge", "#B8C6D4"), ("3-factor hedge", NAVY)]])
        f.update_layout(barmode="group"); f = layout(f, 290); f.update_yaxes(title="WML return in episode", ticksuffix="%")
        chart(f, "d_hedge")
close([("Paper convention omits decile re-sort turnover (~13x a year)", "Full convention from the A ledger", "Breakeven ~250 bp to ~64 bp"),
       ("No stock-level borrow fees", "Size-tiered assumptions from actual short-leg mix", "DM2016 0.56 to 0.50 (0.44 stress); wipe-out ~21% p.a."),
       ("No turnover data before 2006", "2006–2026 average applied pre-2006", "Cost proxy not point-in-time"),
       ("3-factor hedge softens WML crashes but not DM2016", "Kept as a separate candidate", "DM2016 Sharpe 1.33 to 1.32")],
      ["What trading-cost and borrow-fee ranges does Occudo observe on small-cap shorts?",
       "Would factor hedges be implemented with futures or ETFs?"])

# ================= 05 =================
ms = table("E_summary.xlsx", "WML by market state")
right = workstream(5, "Notebooks E, F, H · 05, 06, 08", ("Exploratory", False),
    "Crash risk concentrates in panic states; warning and crowding models add little beyond market variance",
    "Objective: identify the drivers of momentum crashes and test whether crowding or a combined model provides tradable early warning.",
    [("Crash frequency, panic vs. normal", f"{ms.iloc[0]['crash_months_pct']:.0f}% vs. {ms.iloc[3]['crash_months_pct']:.0f}%", "Months with WML below −10%, 1929–2023"),
     ("Crash-model AUC, out of sample", "0.76", "Combined model vs. 0.79 for market variance alone"),
     ("Turnover-crowding AUC", "0.47", "2006–2026; below a random ranking")],
    ["Conditional betas by leg in bear markets (Daniel–Moskowitz Table 2; Newey–West, 3 lags); panic regression on bear × market variance.",
     "Crowding: comomentum (Lou–Polk) from 3-factor residual correlations within each leg, 2006–2026; turnover-based alternative.",
     "Walk-forward logistic crash model, refit each January from 1950: M1 panic term, M2 DM2016 states, M3 all five signals.",
     "Trading tests: step-out on alarms, crowding rule, panic overlay, winner-only hedged momentum."])
with right:
    t1, t2, t3 = st.tabs(["Crash frequency by state", "Ten worst months", "Crowding terciles"])
    with t1:
        f = go.Figure(go.Bar(x=[i.replace(" (panic)", "<br>(panic)") for i in ms.index], y=ms["crash_months_pct"], marker_color=[MAROON, "#B8C6D4", "#B8C6D4", "#B8C6D4"],
                             text=[f"{v:.0f}%" for v in ms["crash_months_pct"]], textposition="outside", cliponaxis=False,
                             customdata=ms["months"], hovertemplate="%{x}: %{y:.1f}% of %{customdata} months<extra></extra>"))
        f = layout(f, 290, legend=False); f.update_yaxes(title="Months with WML below −10%", ticksuffix="%")
        chart(f, "e_state")
    with t2:
        w10 = table("H_summary.xlsx", "worst10_flagged")
        w10.index = pd.to_datetime(w10.index.astype("int64"), unit="ms").strftime("%b %Y")
        mark = lambda v: "●" if v else "○"
        rows = "".join(f"<tr><td>{i}</td><td>{r['WML %']:.1f}%</td><td>{r['M3 probability']:.2f}</td><td>{mark(r['M3 alarm'])}</td><td>{mark(r['M2 alarm'])}</td><td>{mark(r['panic state'])}</td></tr>" for i, r in w10.iterrows())
        ctitle("Ten worst WML months and model alarms", "· ● flagged, ○ not flagged")
        html(f'<table class="cmp"><tr><th>Month</th><th>WML</th><th>M3 prob.</th><th>M3</th><th>M2</th><th>Panic</th></tr>{rows}</table>')
    with t3:
        ct = table("F_summary.xlsx", "WML by crowding tercile")
        f = go.Figure([go.Bar(name="Mean monthly WML", x=ct.index, y=ct["mean_monthly_pct"], marker_color=NAVY),
                       go.Bar(name="Share of crash months", x=ct.index, y=ct["crash_months_pct"], marker_color=MAROON)])
        f.update_layout(barmode="group"); f = layout(f, 290); f.update_yaxes(title="%"); f.update_xaxes(title="Comomentum tercile, 2006–2026 (~80 months each)")
        chart(f, "f_crowd")
close([("Panic interaction not significant in our sample (coefficient −37.3, t = −1.52)", "Reported as estimated", "State-level crash frequency still 23% vs. 3%"),
       ("Combined model does not beat market variance", "Trading test on top of DM2016", "Sharpe 1.170 to 1.171; not adopted"),
       ("Worst month in sample (Jan 2001, −49%) flagged by no model", "Shown explicitly", "Warnings are partial"),
       ("Crowding requires stock-level data (2006–2026 only)", "Labeled exploratory", "Crowding rule 0.52 vs. vol rule 0.45; short sample"),
       ("Notebook H depends on a supplied share-turnover file", "Read from original archive; SHA-256 recorded; run stops if missing", "Provenance fixed")],
      ["Can Occudo provide short-interest, securities-lending or holdings-based crowding data?",
       "Is a binary step-out rule usable in practice, or are graded exposure cuts preferred?"])

# ================= 06 =================
sens = table("I_summary.xlsx", "sensitivity_2006-2026")
right = workstream(6, "Notebook I · 09_final_framework", ("Updated; 15 candidates", False),
    f"Expanded rule selects {FINAL_SEL}: lower turnover, while DM2016 retains the highest net Sharpe",
    "Objective: apply the original historical selection rule to an expanded 15-candidate family, net of trading costs and borrow fees. This expansion is retrospective.",
    [("Selected · net Sharpe, 1935–2023", f"{head.loc[FINAL_SEL, 'Sharpe net']:.3f}", f"monthly DM reference: {head.loc[SEL, 'Sharpe net']:.3f}"),
     ("Selected · adjusted p vs. WML", f"{sel.loc[FINAL_SEL, 'p adjusted (21d)']:.4f}", "15 candidates; 21-day joint block bootstrap"),
     ("Selected · turnover per year", f"{head.loc[FINAL_SEL, 'Turnover x / yr']:.1f}x", f"monthly DM: {head.loc[SEL, 'Turnover x / yr']:.1f}x")],
    ["Same 23,126 daily observations, 1935–2023, for all 15 candidates; original 14 daily return books unchanged.",
     "Main criterion: net Sharpe after 10 bp per dollar traded and borrow fees; value internal turnover and borrow are assumed proxies.",
     "Must beat constant WML with adjusted p < 0.05 and no deeper drawdown. Joint resampling: 21-, 63-, 252-day blocks; 2,000 draws each.",
     "Among eligible candidates with p > 0.10 against the highest-Sharpe candidate, select the lowest turnover. Not rejecting a difference does not prove equivalence.",
     "Value combination: q/2 raw WML plus q/2 HML Devil; q=1 normally, formation-close hedged-WML DM weight in an M3 alarm month. No FF3 hedge is traded."])
with right:
    t1, t2 = st.tabs(["All 15 formal candidates", "Cost sensitivity"])
    with t1:
        order = head.sort_values("Sharpe net", ascending=False).index.tolist()
        padj = sel["p adjusted (21d)"]
        rows = "".join(f'<tr class="{"hl" if s == FINAL_SEL else ""}"><td>{s}</td><td>{head.loc[s, "Sharpe net"]:.3f}</td>'
                       f'<td>{"n/a" if pd.isna(padj[s]) else f"{padj[s]:.4f}"}</td><td>{head.loc[s, "Turnover x / yr"]:.1f}x</td><td>{head.loc[s, "Max drawdown %"]:.1f}%</td></tr>' for s in order)
        ctitle("Final family by net Sharpe", "· 1935–2023; selected row highlighted")
        html(f'<table class="cmp"><tr><th>Candidate</th><th>Net SR</th><th>Adj. p</th><th>Turnover</th><th>Max DD</th></tr>{rows}</table>')
        src(f"Selected candidate vs highest-Sharpe candidate: p={sel.loc[FINAL_SEL, 'p vs best (21d)']:.3f}. The lowest-turnover tie rule, not the highest point estimate, determines selection.")
    with t2:
        pick = list(dict.fromkeys([FINAL_SEL, SEL, "DM2016", "BS2015", BASE]))
        f = go.Figure([go.Bar(name=c, x=pick, y=sens.loc[pick, c], marker_color=col) for c, col in [("base", NAVY), ("borrow x2", SKY), ("20 bp", "#B8C6D4"), ("all adverse", MAROON)]])
        f.update_layout(barmode="group"); f = layout(f, 350); f.update_yaxes(title="Net Sharpe, Mar 2006 – Mar 2026")
        chart(f, "i_sens")
        src(f"All adverse: selected {sens.loc[FINAL_SEL, 'all adverse']:.3f}, monthly DM {sens.loc[SEL, 'all adverse']:.3f}. The selected combination does not dominate every window or cost scenario.")
close([("Value candidate added after inspecting its results", "Expanded family jointly bootstrapped; old 14 version preserved", "Retrospective comparison; no preregistration claim"),
       ("Selected Sharpe is below DM's highest point estimate", "p > 0.10 tie rule followed by lowest turnover", "Selection is not proof of equal performance"),
       ("Value holdings, realized turnover and ADV unavailable", "Label value costs as proxies; capacity unavailable", "Cannot claim executable full-portfolio capacity"),
       ("2024–Mar 2026 was already inspected", "Reported as an observed extension", "No clean holdout until a forward test"),
       ("J/K and execution follow-ups cover DM/WML", "Keep their scope labels", "No value execution validation inferred")],
      ["Should a lower-turnover statistical tie outweigh monthly DM's higher historical Sharpe and stronger modern cost stress?",
       "Can Occudo supply value holdings and lending data to test the combined strategy's implementability?"])

# ================= 07 =================
k = csv("K_execution_cost_sensitivity.csv")
k = k[(k.period == "2006-2026") & (k.aum_M == 100) & (k.participation_limit.round(3) == .1) & (k.impact_coefficient == .5)].sort_values("execution_days")
right = workstream(7, "Notebooks J, K · 10, 11", ("Exploratory", False),
    "Post-2016 decline in timing gain is not significant; slicing over five days cuts modeled execution cost by ~40%",
    "Objective: test for decay in timing value after the 2016 publication, locate where timing earns, and estimate execution cost at scale.",
    [("DM2016 timing gain", "+0.49 → +0.23", "1935–2015 vs. 2016 – Mar 2026; p = 0.28"),
     ("DM2016 vs. WML in rebound months", "+3.1 pp", "Per month; −2.9 pp in falling bear months"),
     ("Execution cost, 1-day vs. 5-day", f"{k.iloc[0].annual_total_cost_bps_AUM_priced:.0f} → {k.iloc[-1].annual_total_cost_bps_AUM_priced:.0f} bp", "p.a. of AUM; $100M, 10% ADV, η = 0.5")],
    ["Timing gain = rule Sharpe less real-time vol-scaled WML Sharpe; 21-day block bootstrap, 2,000 draws; break-date scan.",
     "Monthly states known at month start (bull, bear); bear months split ex-post into falling and rebound for attribution only.",
     "Execution: participation 5 / 10 / 20% of ADV; 1-day vs. 3- and 5-day slicing; cost = 10 bp + η·σ·√(q / D·ADV).",
     "Protocol recorded before results were inspected; zero-impact control rules out spurious savings."])
with right:
    t1, t2, t3, t4 = st.tabs(["Gain before vs. after 2016", "By market state", "Execution schedule", "Execution theory"])
    with t1:
        g = csv("J_gain_change.csv"); g = g[g["Later period"] == "2016-2026"].set_index("Strategy")
        f = go.Figure([go.Bar(name="1935–2015", x=g.index, y=g["Gain before"], marker_color="#B8C6D4"),
                       go.Bar(name="2016 – Mar 2026", x=g.index, y=g["Gain after"], marker_color=NAVY,
                              customdata=g["p-value"], hovertemplate="%{x}: %{y:.2f}<br>p(change) = %{customdata:.3f}<extra></extra>")])
        f.add_hline(y=0, line_color=GREY, line_width=1)
        f.update_layout(barmode="group"); f = layout(f, 290); f.update_yaxes(title="Sharpe gain vs. vol-scaled WML")
        chart(f, "j_gain")
    with t2:
        js = csv("J_by_state.csv"); js = js[js.Strategy.isin(["WML", "DM2016"])]
        f = go.Figure([go.Bar(name=s, x=js[js.Strategy == s].State, y=js[js.Strategy == s]["Mean %/month"], marker_color=c,
                              text=[f"{v:.1f}" for v in js[js.Strategy == s]["Mean %/month"]], textposition="outside", cliponaxis=False)
                       for s, c in [("WML", RED), ("DM2016", NAVY)]])
        f.update_layout(barmode="group"); f = layout(f, 290); f.update_yaxes(title="Mean return, % per month")
        chart(f, "j_state")
    with t3:
        rows = "".join(f"<tr><td>{int(r.execution_days)} day{'s' if r.execution_days > 1 else ''}</td><td>{r.annual_linear_cost_bps_AUM_priced:.0f}</td><td>{r.annual_temporary_impact_bps_AUM_priced:.0f}</td>"
                       f"<td>{r.annual_total_cost_bps_AUM_priced:.0f}</td><td>{r.complete_orders_within_limit_pct:.1f}%</td></tr>" for r in k.itertuples())
        ctitle("$100M AUM, 10% ADV cap, η = 0.5", "· bp of AUM p.a., 2006 – Mar 2026")
        html(f'<table class="cmp"><tr><th>Schedule</th><th>Flat 10 bp</th><th>Temp. impact</th><th>Total</th><th>Completed within cap</th></tr>{rows}</table>')
        src("Capacity at 10% ADV: $31M (1 day), $94M (3 days), $157M (5 days); loser leg binds.")
    with t4:
        kk = k.set_index("execution_days")
        imp = kk.annual_temporary_impact_bps_AUM_priced
        dd = np.linspace(1, 5, 50)
        f = go.Figure([go.Scatter(x=dd, y=imp.loc[1] / np.sqrt(dd), name="Theory: impact ∝ 1/√days (risk-neutral, equal slices)", line=dict(color=GREY, dash="dot")),
                       go.Scatter(x=imp.index, y=imp.values, name="Notebook K estimate", mode="markers+text", marker=dict(size=11, color=MAROON),
                                  text=[f"{v:.0f}" for v in imp.values], textposition="top center")])
        f = layout(f, 260); f.update_xaxes(title="Execution horizon, trading days", tickvals=[1, 3, 5]); f.update_yaxes(title="Temporary impact, bp of AUM p.a.", rangemode="tozero")
        ctitle("K’s impact savings follow the square-root law exactly")
        chart(f, "k_theory")
        src("Almgren–Chriss: for a risk-neutral trader with temporary impact that is convex in trading rate, equal slicing (TWAP) is optimal, so K’s schedules are the "
            "risk-neutral optimum. Risk aversion front-loads the schedule; Obizhaeva–Wang adds blocks at the start and end when the order book refills slowly. "
            "See report/K_execution_theory.md.")
close([("Post-2016 decline not significant (DM2016 p = 0.28)", "Reported with confidence intervals", "No decay claim"),
       ("Break date sensitive to 2009 (−0.09 at 2009 vs. −0.46 at 2010)", "Both splits re-run excluding 2009", "About −0.34 in both cases"),
       ("2024 construction change overlaps the post-2016 window", "Re-tested on 2016–2023 author series", "Change −0.15, p = 0.59"),
       ("Only 5 rebound months since 2016", "State attribution reported descriptively", "Low statistical power"),
       ("Average-position statistic misaligned with the position earning each day’s P&amp;L", "Fixed in PR #2", "Reporting correction"),
       ("Impact coefficient uncalibrated; delay P&amp;L not modeled", "Scenario grid; zero-impact control; schedules justified by Almgren–Chriss and Obizhaeva–Wang", "Exploratory; calibration from TAQ or closing-auction data is next")],
      ["What participation rate and slicing horizon does Occudo use for small-cap rebalances?",
       "Is an in-house market-impact estimate available to replace the scenario coefficients?"])

st.caption("IEOR4511 · p053 · Technical progress review. Source: CRSP, Kenneth French Data Library, author replication files, team analysis.")
