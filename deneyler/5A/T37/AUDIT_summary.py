import hashlib,json,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[json.loads((P/f'AUDIT_root{8701+i}.json').read_text()) for i in range(8)]
assert all(r['test_sha']==sha(P/'AUDIT_run.py') and r['engine_sha']==sha(P.parent/'t37.py') for r in rows)
D=dict(engine_sha=rows[0]['engine_sha'],runner_sha=rows[0]['test_sha'],nroots=len(rows),rss_kib=max(r['maxrss_KiB_worker'] for r in rows),means={},paired={},events={},integrity={},diagnostics={},checks=[r['checks'] for r in rows],matched={},gate={})
def means(items):
 return {k:float(np.mean([x[k] for x in items])) for k in items[0] if isinstance(items[0][k],(int,float))}
def pair(x,y):
 d=np.array(x)-np.array(y)
 return dict(mean=d.mean(),median=np.median(d),se=d.std(ddof=1)/np.sqrt(len(d)),wins=int((d>0).sum()),losses=int((d<0).sum()),below_minus_1pp=int((d<-.01).sum()),data=d.tolist())
def contrast(cases,phase):
 values=[c[phase]['dual'] for c in cases]
 out=means(values)
 for var in ('available','chosen'):
  out[var]={k:np.mean([x[var][k] for x in values],axis=0).tolist() for k in ('cells','corr')}
 for var in ('R_decisions','Q_decisions'):
  acc=[x[var]['good']/x[var]['n'] for x in values if x[var]['n']>0]
  out[var]={'accuracy':float(np.mean(acc)) if acc else None,'n':sum(x[var]['n'] for x in values),'good':sum(x[var]['good'] for x in values)}
 return out
def eventvals(c,arm):
 e=c['events']
 if arm=='T37':quiet=c['audit']['R_dormant_at_return']
 elif arm=='T36':quiet=e['fully_quiet_at_return']
 else:quiet=False
 return dict(first=e['first_R'],both_first=e['both_first'],Q_all_B=e['Q_all_B'],both_return=e['both_return'],quiet=quiet,strict=bool(quiet and e['recovered']),permanent_absent=e['complete_off'],false_births=e['false_births'],early_wake=e['early_permanent_R'],dup=e['duplicate_R_steps'])
for task in ('single','dual','nuisance','prior_single','prior_dual'):
 Z=D['means'][task]={};delta=D['paired'][task]={};G=D['events'][task]={};isaba=task in ('single','dual')
 baseline=[r[task]['T37'] for r in rows]
 for arm in rows[0][task]:
  cases=[r[task][arm] for r in rows];d=Z[arm]={};delta[arm]={}
  for phase in (('all','first','away','return','first128','last') if isaba else ('all',)):
   d[phase]=means([c[phase] for c in cases])
   delta[arm][phase]={k:pair([c[phase][k] for c in baseline],[c[phase][k] for c in cases]) for k in ('reward','brier','expected_gap') if k in cases[0][phase]}
   if isaba and phase in ('first','away','return'):d[phase]['contrast']=contrast(cases,phase)
  d['cost']=means([c['stats'] for c in cases]);d['births_total']=sum(c['stats']['births'] for c in cases)
  if isaba and arm!='dense':
   ev=[eventvals(c,arm) for c in cases];G[arm]={k:sum(int(h[k]) for h in ev) for k in ev[0]}
   if arm=='T36':G[arm]['unknown_wake_id']=sum(c['events']['unknown_wake_id'] for c in cases)
   if arm=='T37':
    G[arm]['delays']=[c['events']['delay'] if e['strict'] else None for c,e in zip(cases,ev)]
    G[arm]['checkpoint_ok']=sum(e['strict'] and c['audit']['checkpoint_exact'] is True for c,e in zip(cases,ev))
    G[arm]['maintained_Q_and_woke_R']=sum(e['strict'] and e['Q_all_B'] and e['both_return'] for e in ev)
  print(task,arm,'reward',*(round(100*d[p]['reward'],3) for p in ('all','first','away','return','first128','last') if p in d),'brier',round(d.get('return',d['all'])['brier'],5),'birth',d['births_total'])
 if isaba:
  print(task,G)
  D['gate'][task]=bool(G['T37']['strict']>=4 and delta['noSleep']['return']['reward']['mean']>=-.01 and G['T37']['checkpoint_ok']==G['T37']['strict'])
for arm in ('T37','T36'):
 E=D['matched'][arm]={}
 for met in ('first','quiet','strict'):
  pairs=[tuple(int(eventvals(r[t][arm],arm)[met]) for t in ('single','dual')) for r in rows]
  E[met]={k:pairs.count(k0) for k,k0 in [('neither',(0,0)),('single_only',(1,0)),('dual_only',(0,1)),('both',(1,1))]}
  E[met]['by_root']=pairs
print('Q matched',D['matched'])
for task in ('single','dual'):
 for off in (False,True):
  cases=[r['ABB'][task] if off else r[task]['T37'] for r in rows]
  aa=[c['audit'] for c in cases];key=task+('_ABB' if off else '')
  stats=D['integrity'][key]={}
  for k in ('slots_archived','slots_quiet','temp_wake_steps','archive_choice_excluded','archive_update_excluded','normal_action_calls','normal_update_calls','choice_probe_changed','R_temp_before_B','R_temp_in_B','R_temp_after_B','R_full_off_before_return','wake_probe_calls','raw_action_apps','raw_selected_apps','old_action_apps','old_selected_apps','ablation_apps','ablation_sigmoids'):
   stats[k]=sum(a[k] for a in aa)
  for k in ('no_duplicates','mutation_equal','checkpoint_exact','full_replay_exact','R_dormant_at_return'):stats[k]=sum(a[k] is True for a in aa)
  stats['quiet_observed']=sum(a['slots_quiet']>0 for a in aa)
  stats['early_permanent_R']=sum(c['events']['early_permanent_R'] for c in cases)
  stats['R_wakes_after_hi']=sum(c['events']['R_wakes_after_hi'] for c in cases)
  stats['R_first_temp_after_hi']=[a['first_return_temp_observation'] for a in aa]
  W=[w for r,a in zip(rows,aa) for w in a['threshold_windows'] if w['id']==r['R'] and w['positive'] and w['start']>=r['checks']['cuts'][1] and w['tick']<=r['checks']['cuts'][2]]
  D['diagnostics'][key]=dict(n=len(W),empirical_pass=sum(w['empirical']<.005 for w in W),bound_pass=sum(w['upper']<.005 for w in W),
   median_harm=float(np.median([w['empirical'] for w in W])) if W else None,median_upper=float(np.median([w['upper'] for w in W])) if W else None)
  print(key,'integrity',stats,'window_diagnosis',D['diagnostics'][key])
print('gate',D['gate'])
(P/'AUDIT_summary.json').write_text(json.dumps(D,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
