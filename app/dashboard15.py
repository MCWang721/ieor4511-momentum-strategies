"""Six-part sponsor dashboard for the expanded, retrospectively selected family."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

HERE = Path(__file__).resolve().parent
DATA = HERE/'data'
sys.path.insert(0, str(HERE.parent/'src'))
from p053.final_comparison import VALUE_MOMENTUM, MONTHLY_DM, BENCHMARK, replay_costs

NAVY, RED, BLUE, GREY = '#142C48', '#9B1C1C', '#285781', '#9AA5B1'
COLORS = {VALUE_MOMENTUM: RED, MONTHLY_DM: BLUE, 'DM2016': '#7FB2E5', BENCHMARK: GREY}
PERIODS = {'1935–2023 · selection': ('1935','2023'),
           'Mar 2006 – Mar 2026': ('2006-03','2026-03'),
           'Jan 2024 – Mar 2026 · observed extension': ('2024','2026-03')}


@st.cache_data
def load(stamp):
    p = pd.read_parquet(DATA/'ledger.parquet')
    p['date'] = pd.to_datetime(p.date)
    return p, json.loads((DATA/'tables.json').read_text(encoding='utf-8')), json.loads((DATA/'selection_metadata.json').read_text(encoding='utf-8'))


def sharpe(x):
    x=x.dropna()
    return np.sqrt(252)*x.mean()/x.std(ddof=1)


def drawdown(x):
    w=(1+x).cumprod()
    return w/w.cummax().clip(lower=1)-1


def plot(fig, key, height=365):
    fig.update_layout(height=height, font=dict(family='Inter, Arial',color=NAVY,size=12),
                      paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
                      margin=dict(l=10,r=20,t=38,b=15), hovermode='closest',
                      legend=dict(orientation='h',y=1.12,x=0))
    fig.update_xaxes(zeroline=False,showgrid=False,automargin=True)
    fig.update_yaxes(gridcolor='#EDF1F5',zeroline=False,automargin=True)
    st.plotly_chart(fig,width='stretch',theme=None,config={'displaylogo':False},key=key)


def main():
    st.set_page_config(page_title='p053 · Final comparison · 15 strategies',page_icon='📊',layout='wide')
    st.markdown('<style>'+(HERE/'style.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)
    stamp=tuple((DATA/f).stat().st_mtime_ns for f in ['ledger.parquet','tables.json','selection_metadata.json'])
    panel,tables,meta=load(stamp)

    def table(sheet,book='I_summary.xlsx'):
        d=tables[book+':'+sheet]
        return pd.DataFrame(d['data'],index=d['index'],columns=d['columns'])

    def ledger(name):
        return panel.loc[panel.strategy.eq(name)].set_index('date')

    def returns(names,a='1935',z='2023'):
        return pd.DataFrame({n:ledger(n).net.loc[a:z] for n in names}).dropna()

    full,live,recent=(table('headline_'+p) for p in ['1935-2023','2006-2026','2024-2026'])
    sig=table('selection_bootstrap'); selected=meta['selected']; n=meta['candidate_count']
    assert len(full)==n==len(panel.strategy.unique())==15, 'Rebuild app/data after rerunning Notebook I.'
    focus=list(dict.fromkeys([selected,MONTHLY_DM,'DM2016',BENCHMARK]))
    s=full.loc[selected]; dm=full.loc[MONTHLY_DM]

    st.markdown('<div class="mast"></div><div class="course">Columbia University · IEOR4511 · p053</div>',unsafe_allow_html=True)
    st.title('Momentum, value and the final selection')
    st.caption('Updated December 6, 2026 · formal family expanded from 14 to 15 · Notebook I · Dashboard 8503')
    st.link_button('Original 14-strategy dashboard · archived research evidence','?view=legacy14')
    st.info(f'Current historical rule selects **{selected}**. **{meta["highest_net_sharpe"]}** has the highest net Sharpe. '
            'Selection favors lower turnover among candidates that pass the benchmark test and are not statistically distinguishable from the highest-Sharpe candidate.')

    st.header('1. Executive summary')
    cols=st.columns(4)
    cols[0].metric('Selected · net Sharpe · 1935–2023',f'{s["Sharpe net"]:.3f}',help='Computed from daily net returns, annualized by √252.')
    cols[1].metric('Selected · maximum drawdown',f'−{s["Max drawdown %"]:.2f}%',help='Drawdown from compounded daily net wealth; a lower-risk allocation also reduces drawdown.')
    cols[2].metric('Selected · annual turnover',f'{s["Turnover x / yr"]:.2f}×',help='Dollars traded per dollar of capital per year, including the assumed internal value re-sort.')
    cols[3].metric('Selected · adjusted p vs WML',f'{sig.loc[selected,"p adjusted (21d)"]:.4f}',help='Joint maximum-statistic adjustment across the expanded family; 2,000 circular block bootstrap draws.')
    st.write(f'The selected combination has a net Sharpe of {s["Sharpe net"]:.3f}, versus {dm["Sharpe net"]:.3f} for monthly DM2016. '
             f'Its turnover is {s["Turnover x / yr"]:.1f}× versus {dm["Turnover x / yr"]:.1f}×, and maximum drawdown is '
             f'{s["Max drawdown %"]:.1f}% versus {dm["Max drawdown %"]:.1f}%. '
             f'The test against the highest-Sharpe strategy gives p={sig.loc[selected,"p vs best (21d)"]:.3f}; this is a failure to reject a difference, not proof of equivalence.')
    st.caption(f'Adjusted p-value sensitivity for the selected combination: 21-day {sig.loc[selected,"p adjusted (21d)"]:.4f}; '
               f'63-day {sig.loc[selected,"p adjusted (63d)"]:.4f}; 252-day {sig.loc[selected,"p adjusted (252d)"]:.4f}. '
               'The longest-block result is close to the 5% threshold; these are finite 2,000-draw estimates.')

    st.header('2. Inherited work and the added strategy')
    st.write('The original WML benchmark is value-weighted past winners minus past losers, with monthly constituent re-sorts and constant outer exposure q=1. '
             'The original 14 strategies and their daily returns are preserved. The added candidate uses AQR’s USA HML Devil daily factor return alongside raw WML.')
    with st.expander('Dynamic half WML + half HML Devil: formation, timing and costs'):
        st.markdown('''At each formation close, the next month’s M3 forecast determines the regime:

- **Normal month:** q = 1.
- **M3 alarm month:** q is the formation-close DM2016 weight estimated on the three-factor-hedged WML series.
- **Allocations:** q/2 in raw WML and q/2 in HML Devil, held from the next trading session until the next formation update. Both allocations can reverse if q is negative.
- **No traded FF3 hedge:** the hedged series supplies the sizing signal; the traded sleeves are raw WML and HML Devil.
- **Base costs:** 10 bp per dollar traded. WML short-loser borrow 1.5% p.a.; short-winner borrow 0.5% when q is negative. The value sleeve assumes 1.5% p.a. short-side borrow and 0.44 internal monthly turnover per unit exposure.

These are factor allocations rather than equal risk weights. The value portfolio is supplied as daily factor returns; its stock holdings, actual turnover and borrow availability are not reconstructed.''')
        controls=table('value_momentum_1935_2023')
        st.dataframe(controls,width='stretch',height=245)
        st.caption('The half-WML and M3+FF3 books remain diagnostic controls outside the formal 15. Improvements relative to a control are descriptive, not a causal M3 test.')

    st.header('3. Results and the final selection')
    st.caption(f'{meta["selection_start"]} to {meta["selection_end"]} · {meta["common_trading_days"]:,} common daily observations · net of costs')
    h=full.sort_values('Sharpe net')
    f=go.Figure()
    f.add_trace(go.Scatter(x=h['Sharpe gross'],y=h.index,mode='markers',name='Gross',marker=dict(size=10,color='white',line=dict(color=GREY,width=2))))
    f.add_trace(go.Scatter(x=h['Sharpe net'],y=h.index,mode='markers',name='Net',
                          marker=dict(size=[15 if x==selected else 10 for x in h.index],color=[COLORS.get(x,NAVY) for x in h.index])))
    for name in h.index:
        f.add_shape(type='line',x0=h.loc[name,'Sharpe net'],x1=h.loc[name,'Sharpe gross'],y0=name,y1=name,line=dict(color='#CCD5DF',width=1),layer='below')
    f.update_xaxes(title='Annualized daily Sharpe ratio')
    st.subheader('All 15 formal strategies: gross vs. net Sharpe')
    plot(f,'formal_15',550)

    a,b=st.columns([1.35,1])
    with a:
        view=full[['Sharpe net','Net return % / yr','Volatility %','Max drawdown %','Worst month %','Turnover x / yr']].join(
            sig[['p adjusted (21d)','p adjusted (63d)','p adjusted (252d)','p vs best (21d)','passes rule 3','tie with best (rule 4)']])
        st.dataframe(view.sort_values('Sharpe net',ascending=False),width='stretch',height=420)
        st.download_button('Download full final comparison',view.to_csv().encode(),'final_comparison_15.csv','text/csv')
    with b:
        st.markdown('''**Unchanged selection rule**

1. Use real-time candidates and net Sharpe over 1935–2023.
2. Require an adjusted p-value < 0.05 against constant WML, positive Sharpe improvement, and no deeper drawdown.
3. Among qualifying candidates with p > 0.10 against the highest-Sharpe strategy, select the lowest turnover.

All strategies share the same days in each circular block bootstrap draw. Block lengths are 21, 63 and 252 trading days, with 2,000 draws each. The 21-day test governs selection; longer blocks are sensitivity checks.''')
        st.warning('The rule and candidate expansion are retrospective. Adding the value strategy after viewing its results does not create a preregistered or out-of-sample test.')

    window=st.selectbox('Comparison window',list(PERIODS),key='history_window')
    pa,pz=PERIODS[window]
    rr=returns(focus,pa,pz)
    a,b=st.columns(2)
    with a:
        f=go.Figure([go.Scatter(x=rr.index,y=(1+rr[c]).cumprod(),name=c,line=dict(color=COLORS.get(c,NAVY))) for c in rr])
        f.update_yaxes(type='log',title='Growth of $1 · log scale')
        st.subheader('Net cumulative wealth'); plot(f,'wealth')
    with b:
        f=go.Figure([go.Scatter(x=rr.index,y=100*drawdown(rr[c]),name=c,line=dict(color=COLORS.get(c,NAVY))) for c in rr])
        f.update_yaxes(title='Drawdown, %')
        st.subheader('Net drawdowns'); plot(f,'drawdown')
    st.caption('The new combination has substantially lower historical volatility than DM2016. Lower drawdown alone does not establish superior risk-adjusted performance.')

    st.header('4. Cost stress, recent performance and implementation limits')
    sens=table('sensitivity_2006-2026')
    picks=list(dict.fromkeys([selected,MONTHLY_DM,'DM2016','BS2015',BENCHMARK]))
    f=go.Figure([go.Bar(name=c,x=picks,y=sens.loc[picks,c],marker_color=col) for c,col in [('base',NAVY),('borrow x2','#7FB2E5'),('20 bp','#B8C6D4'),('all adverse',RED)]])
    f.update_layout(barmode='group'); f.update_yaxes(title='Net Sharpe · Mar 2006 – Mar 2026')
    plot(f,'adverse',390)
    st.write(f'In Mar 2006–Mar 2026 the selected combination has net Sharpe {live.loc[selected,"Sharpe net"]:.3f} versus '
             f'{live.loc[MONTHLY_DM,"Sharpe net"]:.3f} for monthly DM. Under all adverse assumptions it falls to '
             f'{sens.loc[selected,"all adverse"]:.3f}, versus {sens.loc[MONTHLY_DM,"all adverse"]:.3f} for monthly DM. '
             'The long-sample selection rule therefore does not imply dominance across windows or costs.')
    with st.expander('Cost assumptions and full 15-candidate sensitivity tables'):
        st.write('All adverse: 20 bp stock trading cost; borrow fees doubled; pre-March-2006 internal re-sort proxies multiplied by 1.5; '
                 '1% annual financing spread on |q| above 1; market hedge 1 bp, SMB/HML hedges 5 bp and 0.5% ETF short borrow for strategies that actually trade those hedges. '
                 'The value combination has no traded hedge. Its 0.44 monthly value turnover is an assumed proxy, not measured stock trading. '
                 'Observed outer resizing is not multiplied by the pre-2006 proxy stress.')
        st.dataframe(sens,width='stretch')
        st.dataframe(table('sensitivity_1935-2023'),width='stretch')

    st.subheader('Observed extension: Jan 2024 – Mar 2026')
    st.dataframe(recent.loc[focus,['Sharpe net','Net return % / yr','Volatility %','Max drawdown %','Turnover x / yr']],width='stretch')
    st.caption('This extension was already inspected during project development. It is not an untouched holdout, and higher recent Sharpe does not remove the value strategy’s larger recent drawdown than monthly DM.')

    st.subheader('Interactive fee replay · frozen positions')
    a,b,c,d=st.columns(4)
    fee=a.slider('Trading cost · bp per dollar traded',0,50,10,1)
    los=b.slider('WML loser borrow · % per year',0.,10.,1.5,.5)
    vb=c.slider('Value short borrow · % per year',0.,10.,1.5,.5)
    period=d.selectbox('Fee replay window',list(PERIODS),index=1)
    pa,pz=PERIODS[period]
    q=pd.DataFrame({name:replay_costs(ledger(name),stock_bp=fee,loser_borrow=los/100,value_borrow=vb/100).loc[pa:pz]
                    for name in [selected,MONTHLY_DM,BENCHMARK]}).dropna()
    cards=st.columns(len(q.columns))
    for card,name in zip(cards,q): card.metric(name+' · replay net Sharpe',f'{sharpe(q[name]):.3f}')
    f=go.Figure([go.Scatter(x=q.index,y=(1+q[c]).cumprod(),name=c,line=dict(color=COLORS.get(c,NAVY))) for c in q])
    f.update_yaxes(type='log',title='Net growth of $1')
    plot(f,'cost_replay',300)
    st.caption('Default settings reproduce the saved base ledger. Negative WML exposure uses 0.5% winner borrow; value short borrow applies in either direction. No signal is refitted by these sliders.')
    st.download_button('Download fee-scenario daily returns',q.to_csv().encode(),'selection15_cost_scenario.csv','text/csv')

    with st.expander('Capacity and execution evidence: scope boundary'):
        cap=table('capacity_candidates')
        st.dataframe(cap.loc[focus],width='stretch')
        st.warning('Full-portfolio capacity for Dynamic half WML + half HML Devil is unavailable: AQR factor returns do not provide the required value holdings and ADV. WML-only capacity must not be presented as the value combination’s capacity.')
        st.caption('Notebook J/K, execution delay, market impact and turnover-penalty studies retain their original DM2016/WML scope. They have not been rerun for executable value holdings.')
        st.dataframe(pd.read_csv(DATA/'K_execution_cost_sensitivity.csv').head(12),width='stretch')
        st.dataframe(table('qmmm_scenarios'),width='stretch')

    st.header('5. Next steps')
    st.markdown('''- Freeze the expanded candidate set and record a forward paper-trading ledger.
- Obtain HML Devil stock holdings, measured turnover, ADV and securities-lending information.
- Compare the value combination and monthly DM under an explicit target volatility, tail-loss tolerance and implementation budget.
- Validate M3’s incremental contribution against the half-WML and static value/momentum controls before attributing diversification gains to warning skill.''')

    st.header('6. Updated recommendation and audit')
    st.success(f'Historical rule output: {selected}. Retain monthly DM2016 as a comparison: it has higher long-sample Sharpe and stronger all-adverse performance in the modern window.')
    st.write('The result is a research selection under cost proxies. The incomplete value execution and capacity evidence must be resolved before describing the combination as implementation-ready.')
    with st.expander('Reproduction commands, source fingerprints and legacy audit'):
        st.code('python run_all.py --only I\npython app/build_data.py\npython validate_all.py --skip-pipeline\npython -m streamlit run app/dashboard.py --server.port 8503',language='bash')
        st.caption('After validation, rebuild app/data once more to refresh its audit snapshot. The expanded validation checks 15-strategy accounting and unchanged original daily returns; it does not relabel old-baseline differences as matches.')
        if (DATA/'validation_status.json').is_file(): st.json(json.loads((DATA/'validation_status.json').read_text(encoding='utf-8')))
        if (DATA/'key_metric_comparison.csv').is_file(): st.dataframe(pd.read_csv(DATA/'key_metric_comparison.csv'),width='stretch',height=220)
        st.json(meta)
        st.download_button('Download manifest',(DATA/'manifest.json').read_bytes(),'selection15_manifest.json','application/json')
    st.caption('IEOR4511 · p053 · strategy family 15 · value factor costs and capacity limitations explicitly stated')
