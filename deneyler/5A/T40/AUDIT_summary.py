"""Analysis of independent paired T40 records. No model or environment import."""
from pathlib import Path
import numpy as np
import json,hashlib,math
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
models=['T37','T38','T39']
controls=['noSleep37','noSleep38','noSleep39','dense']
types=['single','dual']
tasks=types+['short_'+k for k in types]
rows=[json.loads(f.read_text()) for f in sorted(P.glob('AUDIT_root*.json'))]
n=len(rows)
assert n>0
roots=[x['root'] for x in rows]
assert len(set(roots))==n and all(8701<=v<=8708 for v in roots)
def save(name,obj):
 if n==8:(P/('AUDIT_'+name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=1,sort_keys=True)+'\n')
def mean(xs):return float(np.mean(xs)) if len(xs) else None
def med(xs):return float(np.median(xs)) if len(xs) else None
def avgs(xs):
 return {k:mean([q[k] for q in xs]) for k,v in xs[0].items() if isinstance(v,(float,int)) and all(isinstance(q[k],(float,int)) for q in xs)}
def sums(xs):
 return {k:sum(q[k] for q in xs) for k in xs[0] if all(isinstance(q.get(k),(int,float)) for q in xs)}
def contrast(A,B):
 d=[float(x-y) for x,y in zip(A,B)]
 return dict(data=d,mean=mean(d),median=med(d),win=sum(x>0 for x in d),loss=sum(x<0 for x in d),tie=d.count(0.),below_minus1pp=sum(x<-.01 for x in d),se=float(np.std(d,ddof=1)/math.sqrt(n)) if n>1 else None)
out=dict(n=n,roots=roots,engines=rows[0]['engine_sha'],test_sha=rows[0]['test_sha'],plan_sha=rows[0]['plan_sha'],gate={},means={},paired={},costs={},events={},controls={},integrity={},source={},checks={},max_worker_rss_kib=max(x['maxrss_KiB_worker'] for x in rows))
for row in rows:
 assert row['test_sha']==sha(P/'AUDIT_run.py') and row['plan_sha']==sha(P/'AUDIT_PLAN.md')
 assert all(sha(P.parent/f)==h for f,h in row['engine_sha'].items())
 assert row['seeds']==[v+row['root']-8701 for v in (94031001,94033001)]
 cs=row['checks']
 assert cs['identical_features_schedules_randomness'] and cs['only_Q_added']
 assert len([k for k in cs if '_prefix_' in k])==20 and all(v for k,v in cs.items() if '_prefix_' in k)
 if row['root']==8701:
  for k in types:
   for m in models:
    for cond in ['mirror','unchosen']:
     label=k+'_'+m+'_'+cond; t=cs[label]
     assert t['trace_exact'] and t['active_state_exact'] and (cond=='mirror' or t['full_state_exact'])
     out['checks'][label]=t
 p=P.parent/'T28'/f"accepted{row['root']}.json.gz"
 for t in (36,37,38,39):assert (P.parent/f'T{t}'/p.name).read_bytes()==p.read_bytes()
 out['source'][row['root']]=sha(p)
def report_cost(aa):
 c=avgs([x['stats'] for x in aa]);c['state_bytes']=mean([x['bytes_json'] for x in aa])
 c['net_including_observer']=c.get('cpu_without_decision_probe',c['cpu']-c.get('probe_cpu',0))
 return c
def lifecycle(r,task,m):
 a=r[task][m];o=a['observed'];events=a['events'];rec=events['events'];rid=r['R'];qid=r['Q']
 _,lo,hi,n=a['cuts']
 active={};sl={};first={};exact=True
 for t,e,v in rec:
  j,w,rt=v
  if e=='births':
   assert j not in active and j not in sl and j not in first
   active[j]=v;first[j]=v
  elif e=='sleeps':
   before=active.pop(j);assert j not in sl and before==v==first[j];sl[j]=v
  else:
   assert e=='wakes' and j not in active and sl.pop(j)==v==first[j];active[j]=v
 def stamps(kind,j):return [t for t,e,v in rec if e==kind and v[0]==j and float.fromhex(v[1])>0]
 born=stamps('births',rid);sleep=stamps('sleeps',rid);wake=stamps('wakes',rid)
 awake=any(t<=lo for t in born);removed=any(lo<t<=hi for t in sleep);back=any(t>hi for t in wake)
 strict=bool(awake and removed and o['quiet'] and back)
 assert strict==bool(o['quiet'] and events['recovered'])
 dd=events['delay'] if strict else None
 cp=None
 if 'audit' in a:
  audit=a['audit']
  assert audit['no_duplicates'] and audit['full_replay_exact'] and audit['R_dormant_at_return']==o['quiet']
  cp=bool(strict and audit['checkpoint_exact'] and any(t<q<u for t in sleep if lo<t<=hi for u in wake if u>hi for q in audit['sleep_checkpoints']))
 qbirth=stamps('births',qid);qsleep=stamps('sleeps',qid)
 return dict(root=r['root'],first_R=events['first_R'],first_Q=events['first_Q'],both_first=events['both_first'],Q_all_B=events['Q_all_B'],both_return=events['both_return'],false_births=events['false_births'],
  R_sleep_B=removed,R_wake_B=sum(lo<t<=hi for t in wake),R_quiet=o['quiet'],strict=strict,exact=exact,strict_cp=cp,
  R_restored_keep_Q=bool(strict and events['Q_all_B'] and events['both_return']),
  born=born,sleep=sleep,wake=wake,Qborn=qbirth,Qsleep=qsleep,delay=dd,temporary=o['after']['first_access'] if o['quiet'] else None,
  quiet_checkpoint_only=cp,prior_R_active_at_boundary=not o['quiet'] and not events['complete_off'] and events['first_R'])
def phase_rows(items,phase):
 values=[x['observed'][phase] for x in items]
 z=sums([{k:v for k,v in d.items() if k!='first_access'} for d in values])
 return {**z,'exposed_roots':sum(x['R_temp']>0 for x in values),'changed_roots':sum(x['changed']>0 for x in values)}
details={}
for task in tasks+['prior_'+t for t in types]+['ABB_'+t for t in types]:
 prior=task.startswith('prior_');abb=task.startswith('ABB_');short=task.startswith('short_')
 a=out['means'][task]={};p=out['paired'][task]={};c=out['costs'][task]={}
 phases=['all'] if prior else ['all','first','away','first128','last','return']
 for arm in rows[0][task]:
  items=[x[task][arm] for x in rows]
  a[arm]={ph:avgs([v[ph] for v in items]) for ph in phases}
  c[arm]=report_cost(items)
 for m in models:
  p[m]={}
  for control in a:
   B=p[m][control]={}
   for ph in phases:
    B[ph]={v:contrast([r[task][m][ph][v] for r in rows],[r[task][control][ph][v] for r in rows]) for v in ['reward','brier','expected_gap'] if v in rows[0][task][m][ph]}
 if prior or abb:continue
 g=out['events'][task]={};f=out['controls'][task]={};details[task]={}
 if not short:out['integrity'][task]={};out['gate'][task]={}
 for m in models:
  cases=[x[task][m] for x in rows];h=details[task][m]=[lifecycle(x,task,m) for x in rows]
  e=g[m]=sums([{k:v for k,v in z.items() if isinstance(v,(int,bool)) and k not in ('root','delay','temporary')} for z in h])
  for kw in ['delay','temporary']:
   vals=[z[kw] for z in h if z[kw] is not None]
   e[kw+'_median']=med(vals);e[kw+'_n']=len(vals)
  e.update({ph:phase_rows(cases,ph) for ph in ['B','early','after']})
  shadow='ABB_'+task.removeprefix('short_')
  extension=[r[shadow][m] for r in rows]
  assert all(x['observed']['quiet']==y['observed']['short_quiet' if short else 'quiet'] for x,y in zip(cases,extension))
  if not short:assert all(x['observed']['B']==y['observed']['B'] for x,y in zip(cases,extension))
  f[m]={ph:phase_rows(extension,('short_' if short else '')+ph) for ph in ['early','after']}
  false_wakes=[[(t,v) for t,k,v in x['events']['events'] if k=='wakes' and t>y['cuts'][2] and v[0]==r['R']] for x,y,r in zip(extension,cases,rows)]
  f[m].update(false_R_wakes=sum(map(len,false_wakes)),false_R_wake_roots=sum(bool(v) for v in false_wakes),quiet_n=e['R_quiet'])
  if not short:
   au=[r[task][m]['audit'] for r in rows];au_sum=out['integrity'][task][m]=sums(au)
   au_sum['mutation_trial']=sum(x['mutation_equal'] is not None for x in au)
   au_sum['mutation_equal_n']=sum(x['mutation_equal'] is True for x in au)
   au_sum['checkpoint_n']=sum(x['checkpoint_exact'] is True for x in au)
   assert au_sum['mutation_trial']==au_sum['mutation_equal_n']==au_sum['checkpoint_n']
   assert au_sum['slots_archived']==au_sum['slots_quiet']+au_sum['temp_wake_steps']
   if m=='T39':
    au_sum['max_leave_error']=max(q['max_leave_error'] for q in au)
    assert au_sum['max_leave_error']<1e-10
    assert au_sum['ablation_apps']==au_sum['single_removal']+au_sum['multiple_removal']
    assert au_sum['ablation_sigmoids']==au_sum['multiple_removal']
    assert au_sum['joint_contributions_excluded']==au_sum['local_paths_excluded']==3*au_sum['slots_quiet']
   delta=p[m]['noSleep'+m[-2:]]['return']['reward']
   out['gate'][task][m]=bool(e['strict']>=4 and delta['mean']>=-.01 and e['strict']==e['strict_cp'])
  print(task,m,'quiet/strict/keepQ',e['R_quiet'],e['strict'],e['R_restored_keep_Q'],'delay',e['delay_median'],'reward',round(a[m]['return']['reward']*100,3),'delta vs pair',round(p[m]['noSleep'+m[-2:]]['return']['reward']['mean']*100,3),'ABB temp/false',f[m]['after']['R_temp'],f[m]['false_R_wakes'])
save('summary',out);save('lifecycle',details)
print('n',n,'gate',out['gate'])
