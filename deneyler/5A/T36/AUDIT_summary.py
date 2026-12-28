"""Independent T36 summaries, with root (not step) as replication unit."""
import hashlib,json,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[json.loads((P/f'AUDIT_root{8701+i}.json').read_text()) for i in range(8)]
assert all(r['test_sha']==sha(P/'AUDIT_run.py') and r['engine_sha']==sha(P.parent/'t36.py') for r in rows)
z=dict(engine_sha=rows[0]['engine_sha'],runner_sha=rows[0]['test_sha'],nroots=len(rows),rss_kib=max(r['maxrss_KiB_worker'] for r in rows),means={},paired={},events={},integrity={},diagnostics={},checks=[r['checks'] for r in rows])
def means(items):
 return {k:float(np.mean([x[k] for x in items])) for k in items[0] if isinstance(items[0][k],(int,float))}
def pair(x,y):
 d=np.array(x)-np.array(y)
 return dict(mean=d.mean(),median=np.median(d),se=d.std(ddof=1)/np.sqrt(len(d)),wins=int((d>0).sum()),losses=int((d<0).sum()),below_minus_1pp=int((d<-.01).sum()),data=d.tolist())
def dual_stats(cases,phase):
 values=[c[phase]['dual'] for c in cases]
 out=means(values)
 for var in ('available','chosen'):
  out[var]={k:np.mean([x[var][k] for x in values],axis=0).tolist() for k in ('cells','corr')}
 for var in ('R_decisions','Q_decisions'):
  out[var]={'mean_root_accuracy':float(np.mean([x[var]['good']/x[var]['n'] for x in values if x[var]['n']>0])),
            'decisions_total':sum(x[var]['n'] for x in values),'correct_total':sum(x[var]['good'] for x in values)}
 return out
for task in ('ABA','dual','nuisance','prior'):
 Z=z['means'][task]={};D=z['paired'][task]={};G=z['events'][task]={}
 baseline=[r[task]['T36'] for r in rows]
 for arm in rows[0][task]:
  cases=[r[task][arm] for r in rows];d=Z[arm]={};D[arm]={}
  for phase in (('all','first','away','return','first128','last') if task in ('ABA','dual') else ('all',)):
   d[phase]=means([c[phase] for c in cases])
   D[arm][phase]={k:pair([c[phase][k] for c in baseline],[c[phase][k] for c in cases]) for k in ('reward','brier','expected_gap') if k in cases[0][phase]}
   if task=='dual' and phase in ('first','away','return'):d[phase]['dual']=dual_stats(cases,phase)
  d['cost']=means([c['stats'] for c in cases]);d['births_total']=sum(c['stats']['births'] for c in cases)
  if task in ('ABA','dual') and arm!='dense':
   G[arm]={k:sum(int(c['events'][k]) for c in cases) for k in ('first_R','first_Q','both_first','both_return','Q_all_B','complete_off','recovered','duplicate_R_steps')}
   if arm=='T36':
    G[arm]['strict_recovery']=sum(c['events']['recovered'] and c['audit']['R_dormant_at_return'] for c in cases)
    G[arm]['quiet_at_return']=sum(c['audit']['R_dormant_at_return'] for c in cases)
    G[arm]['strict_checkpoint']=sum(c['audit']['R_dormant_at_return'] and c['events']['recovered'] and c['audit']['checkpoint_exact'] is True for c in cases)
    G[arm]['unwanted_births']=sum(c['events']['false_births' if task=='dual' else 'spurious_if_only_R'] for c in cases)
    G[arm]['R_attempts']=sum(sum(x[1]==r['R'] and x[2]>0 for x in c['audit']['admission_tests']) for r,c in zip(rows,cases))
    G[arm]['Q_attempts']=sum(sum(x[1]==r['Q'] and x[2]>0 for x in c['audit']['admission_tests']) for r,c in zip(rows,cases))
    G[arm]['by_root']=[dict(root=r['root'],cuts=c['cuts'],events=c['events']['events'],checkpoints=c['audit']['sleep_checkpoints'],delay=c['events']['delay'],
       first_temporary=c['audit']['first_return_temp_observation'],Q_trials=sum(x[1]==r['Q'] and x[2]>0 for x in c['audit']['admission_tests'])) for r,c in zip(rows,cases)]
  print(task,arm,'reward',*(round(100*d[p]['reward'],3) for p in ('all','first','away','return','first128','last') if p in d),'brier',round(d.get('return',d['all'])['brier'],5),'birth',d['births_total'])
for task in ('ABA','dual','nuisance','prior','ABB'):
 cases=[(r[task] if task=='ABB' else r[task]['T36']) for r in rows]
 aa=[c['audit'] for c in cases];stats=z['integrity'][task]={}
 for k in ('slots_archived','slots_quiet','temp_wake_steps','archive_choice_excluded','archive_update_excluded','normal_action_calls','normal_update_calls','choice_probe_changed','R_temp_before_B','R_temp_in_B','R_temp_after_B','R_full_off_before_return','wake_probe_calls','raw_action_apps','raw_selected_apps','old_action_apps','old_selected_apps'):
  stats[k]=sum(a[k] for a in aa)
 for k in ('no_duplicates','mutation_equal','checkpoint_exact','full_replay_exact'):stats[k]=sum(a[k] is True for a in aa)
 stats['quiet_observed']=sum(a['slots_quiet']>0 for a in aa)
 if task=='ABB':stats['wake_after_hi']=sum(c['events']['wake_after_hi'] for c in cases)
 if task in ('ABA','dual'):
  W=[ww for r,a in zip(rows,aa) for ww in a['threshold_windows'] if ww[1]==r['R']]
  z['diagnostics'][task]=dict(n=len(W),empirical_pass=sum(w[2]<.005 for w in W),bound_pass=sum(w[3]<.005 for w in W),mass_pass=sum(w[4]<.15 and w[5]<.2 for w in W),joint=sum(w[3]<.005 and w[4]<.15 and w[5]<.2 for w in W),median=np.median(W,axis=0).tolist() if W else None)
  print('events',task,{a:{k:v for k,v in b.items() if k!='by_root'} for a,b in z['events'][task].items()})
print('ABB false permanent wakes',z['integrity']['ABB']['wake_after_hi'])
print('return vs noSleep',z['paired']['ABA']['noSleep']['return']['reward'])
z['gate']=bool(z['events']['ABA']['T36']['strict_recovery']>=4 and z['paired']['ABA']['noSleep']['return']['reward']['mean']>=-.01 and z['events']['ABA']['T36']['strict_checkpoint']==z['events']['ABA']['T36']['strict_recovery'] and z['integrity']['ABA']['full_replay_exact']==8)
(P/'AUDIT_summary.json').write_text(json.dumps(z,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
