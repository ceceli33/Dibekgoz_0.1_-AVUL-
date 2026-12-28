"""Independent T36 stress test. Execute only with frozen t36.py SHA256."""
import hashlib,json,sys,time,resource,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from copy import deepcopy
import numpy as np
P=Path(__file__).resolve().parent; BASE=P.parent
sys.path.insert(0,str(BASE))
import t35 as old, t36 as m
ORIG=old.env
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
dhash=lambda d:hashlib.sha256(old.dumps(d).encode()).hexdigest()
LOCK=sha(BASE/'t36.py');PLAN='c0c9c54c9d2d5fa3f87e5000101e4d9e574335becb7fe70e985e2546102a9a6a'
assert sha(P/'AUDIT_PLAN.md')==PLAN
ARMS=('T36','noSleep','T35','dense')
def targets(i):
 R=old.targetpair(i);j,k=old.pairs[R];l,={3,4,5}-{j,k}
 Q=old.pairs.index((2,l))
 return R,Q
def build(i,seed,n,kind):
 (c,v,y,r),_,_=ORIG(i,seed,n,'null')
 rng=np.random.default_rng(np.random.SeedSequence([seed,3601]))
 V=rng.choice([-1,1],(n,2,3));C=2*np.asarray(c)[:,:,0]-1
 assert np.isin(C,[-1,1]).all()
 R,Q=targets(i);j,k=old.pairs[R];l=old.pairs[Q][1]
 rawR=V[:,:,j-3]*V[:,:,k-3];rawQ=C*V[:,:,l-3]
 S=np.ones(n,dtype=int)
 if kind in ('AuditNoise','AuditDual'):
  start=0;sign=int(rng.choice([-1,1]))
  while start<n:
   end=min(n,start+int(rng.integers(48,129)));S[start:end]=sign;sign=-sign;start=end
 if kind=='AuditNoise':
  cuts=(0,n);b=.5+.30*S[:,None]*C;dr=np.zeros((n,2));dq=np.zeros_like(dr)
 else:
  lo,hi=[int(z)+int(rng.integers(-100,101)) for z in (1280,2816)];t=np.arange(n)
  cuts=(0,lo,hi,n);active=(t<lo)|((t>=hi)&(kind!='AuditABB'))
  dual=kind=='AuditDual'
  b=.5+(.06 if dual else .16)*S[:,None]*C
  dr=(.22 if dual else .24)*rawR*active[:,None]
  dq=(.17 if dual else .0)*rawQ
 p=b+dr+dq
 assert (p>0).all() and (p<1).all()
 y=(rng.random((n,2))<p).astype(int).tolist()
 return (c,V.tolist(),y,r),cuts,p,(rawR,rawQ,b,dr,dq)
def world(i,seed,n,kind):
 if kind in ('AuditABA','AuditABB','AuditNoise','AuditDual'):
  return build(i,seed,n,kind)[0],[0,n],[0]
 return ORIG(i,seed,n,kind)
old.env=m.env=world
def joint(x,y):
 x=x.flatten();y=y.flatten()
 c=[int(((x==a)&(y==b)).sum()) for a in (-1,1) for b in (-1,1)]
 return {'cells':c,'corr':float(np.corrcoef(x,y)[0,1]) if x.std()>0 and y.std()>0 else None}
def dual_view(A,p,extra,sl):
 R,Q,b,dr,dq=[x[sl] for x in extra];p=p[sl]
 ii=(np.arange(len(p)),A[sl,0].astype(int));r,q=R[ii],Q[ii]
 def gap(s):
  tie=np.isclose(s[:,0],s[:,1],atol=1e-12,rtol=0)
  value=np.where(tie,p.mean(1),p[np.arange(len(p)),s.argmax(1)])
  return float((p.max(1)-value).mean())
 # Evaluable synthetic contrasts, never called before either decision or update.
 isolatedR=(R[:,0]!=R[:,1])&(Q[:,0]==Q[:,1])&(b[:,0]==b[:,1])
 isolatedQ=(Q[:,0]!=Q[:,1])&(R[:,0]==R[:,1])&(b[:,0]==b[:,1])
 def isolated(z):return {'n':int(z.sum()),'good':int((p[ii][z]==p.max(1)[z]).sum())}
 return {'available':joint(R,Q),'chosen':joint(r,q),'gap_without_Q':gap(b+dr),'gap_without_R':gap(b+dq),'R_decisions':isolated(isolatedR),'Q_decisions':isolated(isolatedQ)}
def score(A,p=None):
 z=dict(n=len(A),reward=float(A[:,2].mean()),brier=float(A[:,3].mean()),explore=int(A[:,4].sum()))
 if p is not None:
  chosen=p[np.arange(len(A)),A[:,0].astype(int)]
  z.update(mean_p=float(chosen.mean()),expected_gap=float((p.max(1)-chosen).mean()))
 return z
def summarize(i,seed,kind,A,z,d):
 n=len(A);out=dict(all=score(A),stats=z,state_sha=dhash(d),bytes_json=len(old.dumps(d).encode()))
 if kind.startswith('Audit'):
  (c,v,y,r),cuts,p,extra=build(i,seed,n,kind)
  assert np.array_equal(np.asarray(y)[np.arange(n),A[:,0].astype(int)],A[:,2])
  out['cuts']=cuts;out['all']=score(A,p)
  if len(cuts)==4:
   _,lo,hi,_=cuts
   for phase,sl in [('first',slice(0,lo)),('away',slice(lo,hi)),('return',slice(hi,n)),('first128',slice(hi,hi+128)),('last',slice(hi+128,n))]:
    out[phase]=score(A[sl],p[sl])
    if kind=='AuditDual' and phase in ('first','away','return'):
     out[phase]['dual']=dual_view(A,p,extra,sl)
  out['actions_sha']=hashlib.sha256(A[:,0].astype(np.uint8).tobytes()).hexdigest()
 return out
def old_events(d,R,Q,cuts):
 s=d['s35'];_,lo,hi,n=cuts
 idx=lambda rec,p:(int(rec[1]),float(rec[2]).hex(),str(rec[p]))
 records=[]
 for kind,rt in [('births',5),('sleeps',3),('wakes',3)]:
  for e in s[kind]:records.append((int(e[0]),kind,idx(e,rt)))
 live=set();sleep=set();born=set();removed=set();full_absent=False
 trueR=lambda v:v[0]==R and float.fromhex(v[1])>0
 trueQ=lambda v:v[0]==Q and float.fromhex(v[1])>0
 mask=np.zeros((n,2),dtype=int);hasliveR=np.zeros(n,dtype=int)
 for t,event,idw in sorted(records):
  a=1 if event!='sleeps' else -1
  if trueR(idw):mask[t:,0]+=a
  if trueQ(idw):mask[t:,1]+=a
  if idw[0]==R:hasliveR[t:]+=a
  if t<=lo and event=='births' and trueR(idw):born.add(idw)
  if lo<t<=hi and event=='sleeps' and idw in born:removed.add(idw)
  if t<=hi and event=='wakes':removed.discard(idw)
 full_absent=bool(removed and hasliveR[hi]==0)
 wake=next((t-hi for t,e,w in sorted(records) if t>hi and e=='wakes' and w in removed and hasliveR[t-1]==0),None)
 return dict(events=sorted(records),first_R=bool((mask[:lo,0]>0).any()),first_Q=bool((mask[:lo,1]>0).any()),both_first=bool((mask[:lo,:]>0).all(1).any()),
  both_return=bool((mask[hi:,:]>0).all(1).any()),Q_all_B=bool((mask[lo:hi,1]>0).all()),complete_off=full_absent,
  recovered=bool(full_absent and wake is not None),delay=wake if full_absent else None,
  duplicate_R_steps=int((hasliveR>1).sum()))
def one(i):
 assert sha(BASE/'t36.py')==LOCK
 R,Q=targets(i);seeds={k:v+i for k,v in [('ABA',92781001),('nuisance',92782001),('prior',92783001),('dual',92784001)]}
 result=dict(root=8701+i,R=R,Q=Q,seeds=seeds,ABA={},nuisance={},prior={},dual={},test_sha=sha(__file__),engine_sha=LOCK,plan_sha=PLAN,checks={})
 for arm in ARMS:
  module,tag=cfg(arm);init=module.init(i,tag)
  assert {R,Q}.isdisjoint({j for j,w in init['s28']['bank']})
  for key,kind,n in [('ABA','AuditABA',4096),('dual','AuditDual',4096),('nuisance','AuditNoise',2048)]:
   seed=seeds[key]
   d,A,z=module.rollout(init,i,seed,n,kind)
   st=result[key][arm]=summarize(i,seed,kind,A,z,d)
   if arm=='T35' and key!='nuisance':st['events']=old_events(d,R,Q,st['cuts'])
   if arm in ('T36','noSleep'):
    assert init['s28']==d['s28'] and init['model25']==d['model25']
    st['events']=events(d,R,Q,st['cuts'])
   if arm=='T36':
    if key=='ABA':
     if i==0:
      for name,spec in [('mirror',dict(mirror=True)),('unchosen',dict(change=A[:,0]))]:
       d2,A2,_=module.rollout(init,i,seed,n,kind,**spec)
       result['checks'][name]=dict(trace_exact=bool(np.array_equal(A,A2)),full_state_exact=bool(d==d2),s36_equal=bool(d['s36']==d2['s36']),different_fields=[k for k in d if d[k]!=d2[k]])
     b,B,bz=module.rollout(init,i,seed,n,'AuditABB')
     result['ABB']=summarize(i,seed,'AuditABB',B,bz,b)
     result['ABB']['events']=events(b,R,Q,st['cuts'])
     hi=st['cuts'][2];result['checks']['prefix']=bool(np.array_equal(A[:hi],B[:hi]));assert result['checks']['prefix']
     result['ABB']['audit']=trace_replay(init,i,seed,'AuditABB',R,Q,b,B,st['cuts'])
    st['audit']=trace_replay(init,i,seed,kind,R,Q,d,A,st['cuts'])
   if key=='ABA':
    sp=seeds['prior'];dp,Ap,zp=module.rollout(d,i,sp,1024,'prior')
    result['prior'][arm]=summarize(i,sp,'prior',Ap,zp,dp)
    if arm=='T36':result['prior'][arm]['audit']=trace_replay(d,i,sp,'prior',R,Q,dp,Ap,(0,1024))
 sp=seeds['prior'];dp,Ap,zp=old.rollout(old.init(i,'parent'),i,sp,1024,'prior')
 result['prior']['T28_fresh']=summarize(i,sp,'prior',Ap,zp,dp)
 result['maxrss_KiB_worker']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 assert sha(BASE/'t36.py')==LOCK
 (P/f'AUDIT_root{8701+i}.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
 return i
def main():
 if sys.argv[1]!=LOCK:raise RuntimeError('Engine lock mismatch')
 t0=time.monotonic()
 with ProcessPoolExecutor(2) as pool:
  for item in as_completed([pool.submit(one,i) for i in range(8)]):
   print('OK',item.result(),round(time.monotonic()-t0,2),flush=True)
 print('elapsed_seconds',round(time.monotonic()-t0,2),flush=True)
def cfg(arm):
 return {'T36':(m,'grow'),'noSleep':(m,'noprune'),'T35':(old,'grow'),'dense':(old,'dense')}[arm]
def events(d,R,Q,cuts):
 s=d['s36'];res={}
 if len(cuts)==4:res=old_events(dict(s35=s),R,Q,cuts)
 res['false_births']=sum(not (x[1] in ((R,Q) if len(cuts)==4 else ()) and x[2]>0) for x in s['births'])
 res['wake_count']=len(s['wakes']);res['birth_count']=len(s['births'])
 if len(cuts)==4:
  res['wake_after_hi']=sum(x[0]>cuts[2] for x in s['wakes'])
  res['spurious_if_only_R']=sum(not (x[1]==R and x[2]>0) for x in s['births'])
 return res
def live(s):return {(j,float(w).hex()) for j,w in s['bank']}
def asleep(s):return {(a['id'],float(a['w']).hex()) for a in s['archive']}
def valid(s):
 ids=[j for j,w in s['old_bank']+s['bank']]+[a['id'] for a in s['archive']]
 if s['pending'] is not None:ids.append(s['pending']['id'])
 assert len(ids)==len(set(ids)) and s['routes']==['R']*len(s['bank']) and all(a['route']=='R' for a in s['archive'])
def trace_replay(init,i,seed,kind,Rid,Qid,d,A,cuts):
 n=len(A);(c,v,y,r),_,_=world(i,seed,n,kind)
 ag=m.Agent.restore(deepcopy(init));ag.reset();s=ag.s36
 s['rows']=[];s['pending']=None;s['active']=0;m.reset_weights(s);s['sleep_stats']={}
 for a in s['archive']:a['proof']=None
 initial=s['old_bank'][:];baseline={k:s[k] for k in ('raw_action_apps','raw_selected_apps','old_action_apps','old_selected_apps','wake_probe_calls')}
 stats={k:0 for k in baseline}
 stats.update(steps=n,slots_archived=0,slots_quiet=0,temp_wake_steps=0,archive_choice_excluded=0,archive_update_excluded=0,
   normal_action_calls=0,normal_update_calls=0,choice_probe_changed=0,mutation_equal=None,sleep_checkpoints=[],R_temp_before_B=0,R_temp_in_B=0,R_temp_after_B=0,
   R_dormant_at_return=False,R_full_off_before_return=0,first_return_temp_observation=None,
   threshold_windows=[],admission_tests=[])
 lo,hi=cuts[1:3] if len(cuts)==4 else (n,n)
 original=m.previsible;origgate=m.new_gate;origdormancy=m.dormancy
 def guard(state,features,temporary=True):
  p=original(state,features,temporary)
  if state is not s:return p
  out,cb,qc,cps,sw,u,oldps,q0,z,ps,q,mode=p
  assert len(ps)==len(s['bank']) and len(oldps)==len(s['old_bank'])
  for (jj,w),qq in zip(s['bank'],ps):assert m.x.sigmoid(z+u[jj]*w)==qq
  raw=len(ps)+int(mode is not None);rv=m.revive(s)
  if mode=='wake':assert rv is not None
  if mode=='new':assert rv is None and m.can_mix(s)
  cand=rv if mode=='wake' else s['pending'] if mode=='new' else None
  expected=.75*q+.25*m.x.sigmoid(z+u[cand['id']]*cand['w']) if cand else q
  assert out==expected
  before=len(s['archive'])-int(mode=='wake')
  if stage=='choice':
   stats['normal_action_calls']+=1;stats['raw_action_apps']+=raw;stats['old_action_apps']+=len(oldps);stats['archive_choice_excluded']+=before
  if stage=='update':
   stats['normal_update_calls']+=1;stats['raw_selected_apps']+=raw+int(s['pending'] is not None);stats['old_selected_apps']+=len(oldps);stats['archive_update_excluded']+=before
  return p
 def admission(state,refs,z,u,cb,y,used):
  p=state['pending'];id0=p['id'];age=p['n']+1;weight=p['w']
  out=origgate(state,refs,z,u,cb,y,used)
  if state['pending'] is None or age in (96,192,384):
   stats['admission_tests'].append([tick+1,id0,weight,age,any(j==id0 for j,w in state['bank'])])
  return out
 def remove(state,z,u,cb,y,ps,q,q0,qc,prew,used):
  # Exploratory diagnostic, calculated only at the engine's actual test endpoints.
  before=state['sleep_attempts'];window=[]
  if lo<=tick<hi:
   for ix,(j,w) in enumerate(state['bank']):
    b=state['sleep_stats'].get(str(j))
    if b is None or b[0]!=191:continue
    _,H,R,W=b;mass=prew[ix];qm=(q-mass*ps[ix])/(1-mass)
    H+=(qm-y)**2-(q-y)**2;R+=4*(qm-q)**2
    na=before+len(window)+1;Z=math.log(80*na*(na+1))
    ub=min((H+b*R/8+Z/b)/192 for b in (10.,40.,160.,640.))
    window.append([tick+1,j,H/192,ub,(W+mass)/192,mass])
  out=origdormancy(state,z,u,cb,y,ps,q,q0,qc,prew,used)
  if state['sleep_attempts']>before:
   stats['threshold_windows'].extend(w for w in window if w[0]-192>=lo)
  return out
 m.previsible=guard;m.new_gate=admission;m.dormancy=remove
 done=set();stage=None;valid(s)
 try:
  for tick,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
   if tick and tick%32==0:ag.reset()
   a0=live(s);z0=asleep(s);rv=m.revive(s)
   quiet=z0-{(rv['id'],float(rv['w']).hex())} if rv else z0
   stats['slots_archived']+=len(z0);stats['slots_quiet']+=len(quiet)
   dormant=any(j==Rid and float.fromhex(w)>0 for j,w in quiet)
   if tick==hi:stats['R_dormant_at_return']=dormant
   if tick<hi and tick>=lo and dormant:stats['R_full_off_before_return']+=1
   if rv:
    stats['temp_wake_steps']+=1
    if rv['id']==Rid:
     stats['R_temp_before_B' if tick<lo else 'R_temp_in_B' if tick<hi else 'R_temp_after_B']+=1
     if tick>=hi and stats['first_return_temp_observation'] is None:stats['first_return_temp_observation']=tick-hi
   if quiet and any(a['sleep_tick'] not in done and s['tick']>=a['sleep_tick']+7 for a in s['archive']):
    snap=json.loads(old.dumps(ag.state()));ag=m.Agent.restore(snap);s=ag.s36
    assert a0==live(s) and z0==asleep(s)
    done|={a['sleep_tick'] for a in s['archive']};stats['sleep_checkpoints'].append(tick)
    if stats['mutation_equal'] is None:
     f=m.Agent.restore(deepcopy(snap));g=m.Agent.restore(deepcopy(snap))
     for a in g.s36['archive']:
      if (a['id'],float(a['w']).hex()) in quiet:a['w']=-9*a['w']
     stats['mutation_equal']=old.dumps(f.choose28(C,V,R))==old.dumps(g.choose28(C,V,R))
   mode='wake' if rv else 'new' if m.can_mix(s) else None
   j_alt=None
   if mode:
    fork=m.Agent.restore(deepcopy(ag.state()))
    if mode=='wake':
     for a in fork.s36['archive']:
      if a['proof'] is not None:a['proof']['eligible']=False
    if fork.s36['pending'] is not None:fork.s36['pending']['eligible']=False
    j_alt=fork.choose28(C,V,R)[0][0]
   stage='choice';dec,f,e=ag.choose28(C,V,R);j=dec[0]
   if j_alt is not None:
    s['wake_decision_divergence' if mode=='wake' else 'decision_divergence']+=int(j_alt!=j)
    if mode=='wake':stats['choice_probe_changed']+=int(j_alt!=j)
   stage='update';obs=ag.observe(dec,Y[j],False);ag.update36(f,Y[j]);valid(s)
   assert np.array_equal(np.asarray([j,obs[1],obs[2],obs[3],e]),A[tick,:5])
   a1=live(s);z1=asleep(s)
   assert s['old_bank']==initial and z0-z1<=a1 and z1-z0<=a0 and (a0|z0)<=(a1|z1)
 finally:m.previsible=original;m.new_gate=origgate;m.dormancy=origdormancy
 assert ag.state()==d
 stats['wake_probe_calls']=s['wake_probe_calls']-baseline['wake_probe_calls']
 for k in baseline:assert s[k]-baseline[k]==stats[k],(k,s[k]-baseline[k],stats[k])
 assert stats['normal_action_calls']==2*n and stats['normal_update_calls']==n
 assert stats['archive_choice_excluded']==2*stats['slots_quiet'] and stats['archive_update_excluded']==stats['slots_quiet']
 stats.update(no_duplicates=True,full_replay_exact=True,checkpoint_exact=True if done else None)
 return stats
if __name__=='__main__':main()
