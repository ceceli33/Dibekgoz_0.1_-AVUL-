from pathlib import Path
import json,math,hashlib
import numpy as np
P=Path(__file__).resolve().parent
rows=[json.loads((P/f'AUDIT_root{8701+i}.json').read_text()) for i in range(8)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert all(r['test_sha']==sha(P/'AUDIT_run.py') and r['engine_sha']==sha(P.parent/'t38.py') for r in rows)
D=dict(engine_sha=rows[0]['engine_sha'],runner_sha=rows[0]['test_sha'],nroots=len(rows),rss_kib=max(r['maxrss_KiB_worker'] for r in rows),means={},paired={},events={},integrity={},checks=[r['checks'] for r in rows],gate={})
def means(items):
 return {k:float(np.mean([x[k] for x in items])) for k in items[0] if all(isinstance(x[k],(int,float)) for x in items)}
def totals(items):return {k:sum(int(x[k]) for x in items) for k in items[0] if k!='first_access' and all(isinstance(x[k],(int,bool)) for x in items)}
def pair(x,y):
 d=np.array(x)-np.array(y)
 return dict(mean=d.mean(),median=np.median(d),se=d.std(ddof=1)/np.sqrt(len(d)),wins=int((d>0).sum()),losses=int((d<0).sum()),below_minus_1pp=int((d<-.01).sum()),data=d.tolist())
def seq(cases,var):
 if var=='delay':return [c['events']['delay'] if c['observed']['quiet'] and c['events']['recovered'] else None for c in cases]
 return [c['observed']['after']['first_access'] if c['observed']['quiet'] else None for c in cases]
def typical(x):
 m=[b for b in x if b is not None]
 return float(np.median(m)) if m else None
def observations(cases):
 r=dict(quiet=sum(c['observed']['quiet'] for c in cases),short_quiet=sum(c['observed']['short_quiet'] for c in cases))
 for p in ('A1','B','after','early','short_after','short_early'):
  vals=[c['observed'][p] for c in cases]
  r[p]={**totals(vals),'gain':sum(x['gain'] for x in vals),'short_gain':sum(x['short_gain'] for x in vals)}
 return r
longtasks=('single','dual')
shorttasks=('short_single','short_dual')
controls=('ABB_single','ABB_dual')
for task in longtasks+shorttasks+controls+('nuisance','prior_single','prior_dual','additive_single','additive_dual','mix_single','mix_dual'):
 Z=D['means'][task]={};delta=D['paired'][task]={};G=D['events'][task]={};isaba=task in longtasks+shorttasks+controls
 baseline=[r[task]['T38'] for r in rows]
 for arm in rows[0][task]:
  cases=[r[task][arm] for r in rows];d=Z[arm]={};delta[arm]={}
  for phase in (('all','first','away','return','first128','last') if isaba else ('all',)):
   d[phase]=means([c[phase] for c in cases])
   delta[arm][phase]={k:pair([c[phase][k] for c in baseline],[c[phase][k] for c in cases]) for k in ('reward','brier','expected_gap') if k in cases[0][phase]}
   if isaba and 'dual' in cases[0][phase]:
    for name in ('R_decisions','Q_decisions'):
     xs=[c[phase]['dual'][name] for c in cases]
     ok=[x['good']/x['n'] for x in xs if x['n']]
     d[phase][name]=float(np.mean(ok)) if ok else None
  d['cost']=means([c['stats'] for c in cases]);d['births_total']=sum(c['stats']['births'] for c in cases)
  if isaba and arm in ('T37','T38'):
   ev=[c['events'] for c in cases];g=G[arm]=totals(ev)
   g['observed']=observations(cases)
   g['delays']=seq(cases,'delay');g['temporary']=seq(cases,'temp')
   g['strict']=sum(x is not None for x in g['delays'])
   g['retained_Q_wake_R']=sum(x is not None and c['events']['Q_all_B'] and c['events']['both_return'] for x,c in zip(g['delays'],cases))
   g['permanent_median']=typical(g['delays']);g['temporary_median']=typical(g['temporary'])
   if arm=='T38' and task in longtasks:
    au=[c['audit'] for c in cases]
    D['integrity'][task]=totals(au)
    g['strict_checkpoint']=sum(x is not None and c['audit']['checkpoint_exact'] is True for x,c in zip(g['delays'],cases))
    assert all(c['observed']['quiet']==c['audit']['R_dormant_at_return'] for c in cases)
  print(task,arm,'reward',*(round(100*d[p]['reward'],3) for p in ('all','first','away','return','first128','last') if p in d),'brier',round(d.get('return',d['all'])['brier'],5),'birth',d['births_total'])
 if task in longtasks:
  D['gate'][task]=bool(G['T38']['strict']>=4 and delta['noSleep']['return']['reward']['mean']>=-.01 and G['T38']['strict_checkpoint']==G['T38']['strict'])
print('gate',D['gate'])
(P/'AUDIT_summary.json').write_text(json.dumps(D,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
