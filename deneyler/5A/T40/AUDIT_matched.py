"""Exploratory, post-hoc paired latency diagnostics only. No decisions depend on them."""
from pathlib import Path
from statistics import median,mean
import json
P=Path(__file__).resolve().parent
D=json.loads((P/'AUDIT_lifecycle.json').read_text())
assert len(D['single']['T39'])==8
roots=[json.loads(p.read_text()) for p in sorted(P.glob('AUDIT_root*.json'))]
def summary(v):
 return {'n':len(v),'mean':mean(v) if v else None,'median':median(v) if v else None,'earlier_or_lower':sum(x<0 for x in v),'later_or_higher':sum(x>0 for x in v),'data':v}
out={}
for task in ('single','dual','short_single','short_dual'):
 runs=out[task]={}
 for a,b in [('T38','T37'),('T39','T37'),('T39','T38')]:
  eligible= [(r,x,y) for r,x,y in zip(roots,D[task][a],D[task][b]) if x['R_quiet'] and y['R_quiet']]
  assert all(x['root']==r['root']==y['root'] for r,x,y in eligible)
  rec=runs[a+'-'+b]=dict(same_quiet=[r['root'] for r,x,y in eligible])
  for key in ['temporary','delay']:
   rec[key]=summary([x[key]-y[key] for r,x,y in eligible if x[key] is not None and y[key] is not None])
  for phase in ['first128','return']:
   for k in ['reward','mean_p']:
    rec[phase+'_'+k+'_pp']=summary([100*(r[task][a][phase][k]-r[task][b][phase][k]) for r,x,y in eligible])
  print(task,a,b,len(eligible),*[rec[k]['median'] for k in ('temporary','delay')],*[round(rec[k]['mean'],3) if rec[k]['mean'] is not None else None for k in ('first128_reward_pp','first128_mean_p_pp')])
(P/'AUDIT_matched.json').write_text(json.dumps(out,ensure_ascii=False,indent=1,sort_keys=True)+'\n')
