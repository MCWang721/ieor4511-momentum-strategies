"""Build a small presentation bundle from existing results; never rerun research notebooks."""
from pathlib import Path
import json, hashlib, os, sys
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'app/data'
OUT.mkdir(exist_ok=True)
# Reuse only notebook I's existing input/ledger cells, stopping before inference or exports.
nb=next((ROOT/'notebooks').glob('09*'))
n=json.loads(nb.read_text())
ns={}
sys.path.insert(0,str(ROOT/'src'))
old=Path.cwd()
try:
 os.chdir(ROOT/'notebooks')
 for c in n['cells']:
  if c['cell_type']!='code': continue
  s=''.join(c['source'])
  if 'L = {k: legs(*v)' in s:
   s=s.split('L = {k: legs(*v)')[0]+'L = {k: legs(*v) for k, v in CAND.items()}\n'
   exec(compile(s,str(nb),'exec'),ns);break
  exec(compile(s,str(nb),'exec'),ns)
finally: os.chdir(old)
ledgers=ns['L']
expected=pd.read_csv(ROOT/'results/I_net_returns_daily.csv',index_col=0,parse_dates=True)
errors={}
for name,d in ledgers.items():
 errors[name]=float((d.net-expected[name]).abs().max())
 if errors[name]>1e-10: raise ValueError((name,errors[name]))
# Long panel supports exact original-ledger cost replay, not a new signal backtest.
panel=pd.concat(ledgers,names=['strategy','date']).reset_index()
panel.to_parquet(OUT/'ledger.parquet',index=False)
tables={}
for file in ['I_summary.xlsx','E_summary.xlsx','G_summary.xlsx','H_summary.xlsx','F_summary.xlsx','B2_summary.xlsx','C_summary.xlsx','D_summary.xlsx']:
 for sheet,d in pd.read_excel(ROOT/'results'/file,sheet_name=None,index_col=0).items():
  if sheet=='qmmm_scenarios':
   d=pd.read_excel(ROOT/'results'/file,sheet_name=sheet,header=[0,1],index_col=0)
   d.columns=[' · '.join(c) for c in d.columns]
  tables[file+':'+sheet]=json.loads(d.to_json(orient='split',default_handler=str))
(OUT/'tables.json').write_text(json.dumps(tables,indent=1))
for name in ['J_by_state.csv','J_gain_change.csv','J_sharpe_by_period.csv','K_execution_cost_sensitivity.csv','K_capacity_sensitivity.csv','A_author_comparison_12_2.csv','A_figure_summary_monthly_12_2.csv']:
 pd.read_csv(ROOT/'results'/name).to_csv(OUT/name,index=False)
for name in ['auc','walk_forward','position_rules']:
 (OUT/f'ns_{name}.csv').write_bytes((ROOT/'results/new_signals'/f'{name}.csv').read_bytes())
for sub,name in [('news','news_auc.csv'),('news','news_walk_forward.csv'),('news','news_position_rules.csv'),('turnover','turnover_control.csv')]:
 (OUT/name).write_bytes((ROOT/'results'/sub/name).read_bytes())
for name in ['execution_lag.csv','quintiles_vs_deciles.csv','skewt_lookback.csv']:
 (OUT/name).write_bytes((ROOT/'results/mt_followups'/name).read_bytes())
(OUT/'D_oos_performance.csv').write_bytes((ROOT/'results/exploratory_skewt_repair/D_oos_performance.csv').read_bytes())
for name in ['validation_status.json','key_metric_comparison.csv']:
 (OUT/name).write_bytes((ROOT/'results/validation'/name).read_bytes())
files=[nb,ROOT/'src/p053/strategy_core.py',ROOT/'results/I_net_returns_daily.csv']+[p for p in (ROOT/'results').glob('*summary.xlsx') if not p.name.startswith('._')]
manifest={'built_utc':pd.Timestamp.now(tz='UTC').isoformat(),'ledger_max_abs_error':max(errors.values()),'sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Verified ledger replay:',max(errors.values()),'; rows:',len(panel))
