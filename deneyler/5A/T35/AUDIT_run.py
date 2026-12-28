"""Independent T35 prequential return/sleep audit. Requires the locked engine's SHA256 argument."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from copy import deepcopy
import hashlib,sys,json,time,resource
import numpy as np
P=Path(__file__).resolve().parent; BASE=P.parent
sys.path.insert(0,str(BASE))
import t34 as old, t35 as m
ORIG=old.env
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
dhash=lambda d:hashlib.sha256(old.dumps(d).encode()).hexdigest()
engine_sha=sha(BASE/'t35.py')
PLAN='be44f9bc5a3afaa2fb08493d60af51c1deedeb6f5875654137c2c0715e239083'
assert sha(P/'AUDIT_PLAN.md')==PLAN
def signals(i,seed,n,kind):
 rng=np.random.default_rng(np.random.SeedSequence([seed,3501]))
 V=rng.choice([-1,1],(n,2,3))
 target=old.targetpair(i);j,k=old.pairs[target]
 assert min(j,k)>=3
 raw=V[:,:,j-3]*V[:,:,k-3]
 t=np.arange(n);s=np.ones(n)
 if kind=='AuditNoise':
  pos=0;sgn=int(rng.choice([-1,1]))
  while pos<n:
   end=min(n,pos+int(rng.integers(48,129)));s[pos:end]=sgn;sgn=-sgn;pos=end
  cuts=(0,n);delta=np.zeros_like(raw);s*=.30
 else:
  lo,hi=[int(x)+int(rng.integers(-100,101)) for x in (1280,2816)]
  s*=.16
  active=(t<lo)|((t>=hi)&(kind=='AuditABA'))
  delta=.24*raw*active[:,None];cuts=(0,lo,hi,n)
 return V,s,delta,cuts,rng
def construct(i,seed,n,kind):
 (c,v,y,r),_,_=ORIG(i,seed,n,'null')
 V,s,delta,cuts,rng=signals(i,seed,n,kind)
 C=np.asarray(c)[:,:,0];assert ((C==0)|(C==1)).all()
 prob=.5+(2*C-1)*s[:,None]+delta
 assert (prob>0).all() and (prob<1).all()
 y=(rng.random((n,2))<prob).astype(int).tolist()
 return (c,V.tolist(),y,r),cuts,prob
def world(i,seed,n,kind):
 if kind not in ('AuditNoise','AuditABA','AuditABB'):return ORIG(i,seed,n,kind)
 return construct(i,seed,n,kind)[0],[0,n],[0]
old.env=m.env=world
def score_view(A,p=None):
 z={'n':len(A),'reward':float(A[:,2].mean()),'brier':float(A[:,3].mean()),'explore':int(A[:,4].sum())}
 if p is not None:
  chosen=p[np.arange(len(A)),A[:,0].astype(int)]
  z.update(mean_p=float(chosen.mean()),expected_gap=float((p.max(1)-chosen).mean()),advantageous=float((chosen>p[:,::-1][np.arange(len(A)),A[:,0].astype(int)]).mean()))
 return z
def summary(i,seed,kind,A,z,d):
 n=len(A);info={'all':score_view(A),'stats':z,'state_sha':dhash(d),'bytes_json':len(old.dumps(d).encode())}
 if kind.startswith('Audit'):
  (c,v,y,r),cuts,p=construct(i,seed,n,kind)
  assert np.array_equal(np.asarray(y)[np.arange(n),A[:,0].astype(int)],A[:,2])
  info['all']=score_view(A,p);info['cuts']=cuts
  if len(cuts)==4:
   _,lo,hi,_=cuts
   for name,(u,v) in zip(('first','away','return','first128','last'),[(0,lo),(lo,hi),(hi,n),(hi,hi+128),(hi+128,n)]):
    info[name]=score_view(A[u:v],p[u:v])
   info['return_blocks64']=[score_view(A[t:t+64],p[t:t+64]) for t in range(hi,n,64)]
  info['actions_sha']=hashlib.sha256(A[:,0].astype(np.uint8).tobytes()).hexdigest()
 return info
def cfg(arm):
 if arm=='T35':return m,'grow'
 if arm=='anchoronly':return m,'anchoronly'
 return old,{'T34':'grow','dense':'dense','T28':'parent'}[arm]
def one(i):
 assert sha(BASE/'t35.py')==engine_sha
 target=old.targetpair(i)
 result=dict(root=8701+i,target=target,ABA={},nuisance={},prior={},test_sha=sha(__file__),engine_sha=engine_sha,plan_sha=PLAN)
 seed=92731001+i;seednoise=92732001+i;seedprior=92733001+i
 result['seeds']=[seed,seednoise,seedprior]
 cut0,lo,hi,n=signals(i,seed,4096,'AuditABA')[3]
 arm_names=['T35','T34','dense','T28']
 if m.CONFIGS[m.CHOSEN]:arm_names.append('anchoronly')
 result['matched']='anchoronly' if m.CONFIGS[m.CHOSEN] else 'T34'
 for arm in arm_names:
  module,tag=cfg(arm);init=module.init(i,tag)
  assert target not in [j for j,w in init['s28']['bank']]
  d,A,z=module.rollout(init,i,seed,n,'AuditABA')
  result['ABA'][arm]=summary(i,seed,'AuditABA',A,z,d)
  if arm=='T35':
   ref=A.copy()
   assert d['s28']==init['s28'] and d['model25']==init['model25']
   result['checks']={'frozen_T28':True}
   if i==0:
    for mode,spec in [('mirror',dict(mirror=True)),('unchosen',dict(change=A[:,0]))]:
     d2,A2,_=m.rollout(init,i,seed,n,'AuditABA',**spec)
     result['checks'][mode]={'trace_exact':bool(np.array_equal(A,A2)),'full_state_exact':bool(d==d2)}
   alt,B,bz=m.rollout(init,i,seed,n,'AuditABB')
   result['ABB']=summary(i,seed,'AuditABB',B,bz,alt)
   result['checks']['counterfactual_prefix']=bool(np.array_equal(A[:hi],B[:hi]))
   assert result['checks']['counterfactual_prefix']
   result['lifecycle']=test_lifecycle(i,init,seed,lo,hi,target,d,A,alt)
  else:
   _,_,prob=construct(i,seed,n,'AuditABA')
   ra=ref[:,0].astype(int);rb=A[:,0].astype(int);t=np.arange(n)
   # Direction of expected action advantage conditioned on disagreement: external evaluator only.
   gain=prob[t,ra]-prob[t,rb];diff=ra!=rb
   result['ABA'][arm]['against_T35']={}
   for part,sl in [('first',slice(0,lo)),('away',slice(lo,hi)),('return',slice(hi,n)),('first128',slice(hi,hi+128))]:
    result['ABA'][arm]['against_T35'][part]=dict(n=int(diff[sl].sum()),T35_better=int((gain[sl]>0).sum()),tied=int((diff[sl]&(gain[sl]==0)).sum()),T35_worse=int((gain[sl]<0).sum()))
   if arm=='T34':
    live=np.full(n,len(init['s34']['bank']))
    for b in d['s34']['births']:live[b[0]:]+=1
    pending=A[:,6]-3-live
    assert np.isin(pending,[0,1]).all()
    z['raw_action_apps_reconstructed']=int(2*(live+(A[:,5]==-1)).sum())
    z['raw_selected_apps_reconstructed']=int((live+pending).sum())
  dp,Ap,zp=module.rollout(d,i,seedprior,1024,'prior')
  result['prior'][arm]=summary(i,seedprior,'prior',Ap,zp,dp)
  if arm=='T28':
   dp,Ap,zp=module.rollout(init,i,seedprior,1024,'prior')
   result['prior']['T28_fresh']=summary(i,seedprior,'prior',Ap,zp,dp)
  dn,An,zn=module.rollout(init,i,seednoise,2048,'AuditNoise')
  result['nuisance'][arm]=summary(i,seednoise,'AuditNoise',An,zn,dn)
 result['maxrss_KiB_worker']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 assert sha(BASE/'t35.py')==engine_sha
 (P/f'AUDIT_root{8701+i}.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
 return i
def main():
 if sys.argv[1]!=engine_sha:raise RuntimeError('Model lock mismatch')
 t0=time.monotonic()
 with ProcessPoolExecutor(2) as pool:
  for item in as_completed([pool.submit(one,i) for i in range(8)]):
   print('OK',item.result(),round(time.monotonic()-t0,2),flush=True)
 print('elapsed_seconds',round(time.monotonic()-t0,2),flush=True)
def token(j,w,r):return int(j),float(w).hex(),str(r)
def active(s):return {token(j,w,r) for (j,w),r in zip(s['bank'],s['routes'])}
def archived(s):return {token(a['id'],a['w'],a['route']) for a in s['archive']}
def wanted(t,target):return t[0]==target and float.fromhex(t[1])>0
def events(s,target,lo,hi):
 born=[(e[0],token(e[1],e[2],e[5])) for e in s['births']]
 sleeps=[(e[0],token(*e[1:4])) for e in s['sleeps']]
 wakes=[(e[0],token(*e[1:4])) for e in s['wakes']]
 first={v:t for t,v in born if t<=lo and wanted(v,target)}
 starts=[(t,v) for t,v in sleeps if lo<t<=hi and v in first and not any(t<u<=hi and v==x for u,x in wakes)]
 success=[(first[v],t,u,v) for t,v in starts for u,x in wakes if x==v and hi<u and not any(t<q<u and x==z for q,z in wakes)]
 return dict(first_target=bool(first),births=born,sleeps=sleeps,wakes=wakes,target_asleep_at_return=bool(starts),
             strict_success=bool(success),strict_events=success,delay=min((a[2]-hi for a in success),default=None),
             false_or_true_wake_after_hi=sum(u>hi for u,x in wakes),wake_target_after_hi=sum(u>hi and wanted(x,target) for u,x in wakes))
def test_lifecycle(i,init,seed,lo,hi,target,d,A,alt):
 # Independent state-by-state replay. State restored after real clock passage while sleeping.
 n=len(A);(c,v,y,r),_,_=world(i,seed,n,'AuditABA')
 ag=m.Agent.restore(deepcopy(init));ag.reset();s=ag.s35
 s['rows']=[];s['pending']=None;s['active']=0;m.reset_weights(s);s['sleep_stats']={}
 for ar in s['archive']:ar['proof']=None
 initial=active(s);assert not archived(s)
 stats={'choice':0,'update':0,'choice_terms':0,'update_terms':0,'choice_exclusions':0,'update_exclusions':0,
        'ticks_any_asleep':0,'ticks_target_asleep':0,'targets_dormant_A1_B_A2':[0,0,0],'target_after_A1':None,
        'same_asleep_action_probe':None,'restore_ticks':[],'mean_active_B':0,'archive_item_steps':0}
 original=m.t33.shared_bank_preds
 def guard(h,z,u,state,extra=None):
  # Every previsible bank forecast from the actual learner, excluding evaluator decision-only copies.
  if state is s:
   ac=active(s);ar=archived(s)
   assert ac.isdisjoint(ar)
   if extra:assert token(extra['id'],extra['w'],extra['route']) not in ar
   stats[stage]+=1;stats[stage+'_terms']+=len(ac)+int(extra is not None)
   stats[stage+'_exclusions']+=len(ar)
  return original(h,z,u,state,extra)
 # Exploratory diagnosis only. Recompute the actual removal upper bound at completed windows.
 old_sleep=m.dormancy
 stats['completed_windows']=[]
 def analyse(st,refs,h,z,u,cb,y,ps,q,prew):
  import math
  na=st['sleep_attempts'];pending=[]
  for ix in range(st['n_old'],len(ps)):
   j,w=st['bank'][ix];route=st['routes'][ix];kk=m.key(j,w,route)
   if kk not in st['sleep_stats']:continue
   n0,H,R,W=st['sleep_stats'][kk]
   if n0!=191:continue
   a=prew[ix];qm=(q-a*ps[ix])/(1-a);H+=(qm-y)**2-(q-y)**2;R+=4*(qm-q)**2
   na+=1;Z=math.log(80*na*(na+1))
   ub=min((H+b*R/8+Z/b)/192 for b in (10.,40.,160.,640.))
   pending.append(dict(tick=st['tick'],key=kk,target=bool(j==target and w>0),fully_in_B=bool(st['tick']-192>=lo and st['tick']<=hi),mean_harm=H/192,upper=ub,mean_mass=(W+a)/192,current_mass=a))
  before=st['sleep_attempts'];out=old_sleep(st,refs,h,z,u,cb,y,ps,q,prew)
  if st['sleep_attempts']>before:
   assert len(pending)==st['sleep_attempts']-before
   stats['completed_windows'].extend(pending)
  return out
 m.dormancy=analyse
 m.t33.shared_bank_preds=guard
 count=0;done=set();found=initial.copy()
 try:
  for tick,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
   if tick and tick%32==0:ag.reset()
   a0=active(s);z0=archived(s)
   assert initial<=a0 and a0.isdisjoint(z0) and len(a0)+len(z0)==len(m.known(s))
   if tick==lo:stats['target_after_A1']=any(wanted(u,target) for u in a0)
   if lo<=tick<hi:stats['mean_active_B']+=len(a0)/(hi-lo)
   if z0:
    stats['ticks_any_asleep']+=1;stats['archive_item_steps']+=len(z0)
    sleeping=[a for a in s['archive'] if a['id']==target and a['w']>0]
    if sleeping:
     stats['ticks_target_asleep']+=1;stats['targets_dormant_A1_B_A2'][int(tick>=lo)+int(tick>=hi)]+=1
    if len(done)<len(s['sleeps']) and any(a['sleep_tick'] not in done and tick>=a['sleep_tick']+7 for a in s['archive']):
     snap=json.loads(old.dumps(ag.state()));ag=m.Agent.restore(snap);s=ag.s35
     assert z0==archived(s) and a0==active(s)
     done|={a['sleep_tick'] for a in s['archive']};stats['restore_ticks'].append(tick)
     if stats['same_asleep_action_probe'] is None:
      fork=m.Agent.restore(deepcopy(snap));fork2=m.Agent.restore(deepcopy(snap))
      for rec in fork2.s35['archive']:rec['w']=-9*rec['w']
      p=fork.choose28(C,V,R);q=fork2.choose28(C,V,R)
      stats['same_asleep_action_probe']=bool(old.dumps(p)==old.dumps(q))
   j_alt=None
   if m.can_mix(s):
    fork=m.Agent.restore(deepcopy(ag.state()));fork.s35['pending']['eligible']=False
    j_alt=fork.choose28(C,V,R)[0][0]
   stage='choice';dec,f,e=ag.choose28(C,V,R);j=dec[0]
   if j_alt is not None:s['decision_divergence']+=int(j_alt!=j)
   if s['pending'] is not None:
    assert token(s['pending']['id'],s['pending']['w'],s['pending']['route']) not in z0
    stats['pending_active_selected']=stats.get('pending_active_selected',0)+1
   stage='update';o=ag.observe(dec,Y[j],False);ag.update35(f,Y[j])
   assert np.array_equal(np.asarray([j,o[1],o[2],o[3],e]),A[tick,:5])
   a1=active(s);z1=archived(s)
   # Archive entries remain immutable until the exact same triple goes live.
   assert z0-z1<=a1 and z1-z0<=a0 and initial<=a1 and (a0|z0)<=(a1|z1)
   for t in a1-a0:
    if t in found:assert t in z0
    found.add(t)
   count+=1
 finally:m.t33.shared_bank_preds=original;m.dormancy=old_sleep
 assert ag.state()==d and count==n and stats['choice']>=n and stats['update']==n
 stats['trace_and_state_exact']=True;stats['checkpoint_exact']=True if done else None
 stats['probe_calls']=s['wake_probe_calls']
 stats['raw_choice_counter_checked']=stats['choice_terms']==s['raw_action_apps']
 stats['raw_selected_counter_checked']=stats['update_terms']+stats.get('pending_active_selected',0)==s['raw_selected_apps']
 assert stats['raw_choice_counter_checked'] and stats['raw_selected_counter_checked']
 stats['ABA']=events(s,target,lo,hi);stats['ABB']=events(alt['s35'],target,lo,hi)
 stats['archive_exact_verified']=True if stats['ticks_any_asleep'] else None
 stats['restore_equivalence_witnessed']=bool(stats['ABA']['strict_success'] and stats['restore_ticks'] and any(a[1]<=u<a[2] for a in stats['ABA']['strict_events'] for u in stats['restore_ticks']))
 return stats
if __name__=='__main__':main()
