"""Independent T40 audit of the locked T37/T38/T39 agents."""
import hashlib,json,sys,time,resource,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from copy import deepcopy
import numpy as np
P=Path(__file__).resolve().parent; BASE=P.parent
sys.path.insert(0,str(BASE))
import t37 as old, t38 as mid, t39 as new
ORIG=old.env
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
dhash=lambda d:hashlib.sha256(old.dumps(d).encode()).hexdigest()
PLAN='c33442aaa8908440e66ac359f5c2de8955cf5bf1995a27fa9c861449e44bb29b'
LOCKS={'t37.py': '27c5766773b74a9d35d123594e5f892d29e9d34fb8ee4eba2cfab901440c8de3', 't38.py': '29bd13d8965333582c7d0cb04b49e03ab0749f4818315075d4bea7a2f66c6171', 't39.py': '4c76264650ca0d8918980beb5abff5309001881e63c141dacce8bc3a54b69b83'}
def locked():
 assert sha(P/'AUDIT_PLAN.md')==PLAN
 assert all(sha(BASE/p)==v for p,v in LOCKS.items())
locked()
LOCK=LOCKS['t39.py']
MODELS={'T37':old,'T38':mid,'T39':new}
ARMS=('T39','T37','T38','noSleep39','noSleep37','noSleep38','dense')
def targets(i):
 R=old.targetpair(i);j,k=old.pairs[R];l,={3,4,5}-{j,k}
 Q=old.pairs.index((2,l))
 return R,Q
def build(i,seed,n,kind,verify=False):
 (c,v,y,r),_,_=ORIG(i,seed,n,'null')
 rng=np.random.default_rng(np.random.SeedSequence([seed,4001]))
 V=rng.choice([-1,1],(n,2,3));C=2*np.asarray(c)[:,:,0]-1
 assert np.isin(C,[-1,1]).all()
 R,Q=targets(i);j,k=old.pairs[R];l=old.pairs[Q][1]
 rawR=V[:,:,j-3]*V[:,:,k-3];rawQ=C*V[:,:,l-3]
 S=np.ones(n,dtype=int)
 if kind.startswith('Audit'):
  start=0;sign=int(rng.choice([-1,1]))
  while start<n:
   end=min(n,start+int(rng.integers(48,129)));S[start:end]=sign;sign=-sign;start=end
 if kind=='AuditNoise':
  cuts=(0,n);b=.5+.30*S[:,None]*C;dr=np.zeros((n,2));dq=np.zeros_like(dr)
 else:
  lo,hi=[int(z)+int(rng.integers(-100,101)) for z in (1280,2816)];t=np.arange(n)
  hi=lo+640 if kind.endswith('Short') else hi
  cuts=(0,lo,hi,n);active=(t<lo)|((t>=hi)&(not kind.endswith('ABB')))
  dual=kind.startswith('AuditDual')
  b=.5+(.06)*S[:,None]*C
  dr=(.22)*rawR*active[:,None]
  dq=(.17 if dual else .0)*rawQ
 p=b+dr+dq
 assert (p>0).all() and (p<1).all()
 U=rng.random((n,2));y=(U<p).astype(int).tolist()
 if verify:return c,V,r,S,cuts,U,p,rawR,rawQ,dr,dq,y
 return (c,V.tolist(),y,r),cuts,p,(rawR,rawQ,b,dr,dq)
def world(i,seed,n,kind):
 if kind.startswith('Audit'):
  return build(i,seed,n,kind)[0],[0,n],[0]
 return ORIG(i,seed,n,kind)
old.env=mid.env=new.env=world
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
 isolatedR=(dr[:,0]!=dr[:,1])&(Q[:,0]==Q[:,1])&(b[:,0]==b[:,1])
 isolatedQ=(dq[:,0]!=dq[:,1])&(R[:,0]==R[:,1])&(b[:,0]==b[:,1])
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
    if not kind.endswith('ABB') and phase in ('first','away','return'):
     out[phase]['dual']=dual_view(A,p,extra,sl)
  out['actions_sha']=hashlib.sha256(A[:,0].astype(np.uint8).tobytes()).hexdigest()
 return out
def old_events(d,R,Q,cuts):
 s=d;_,lo,hi,n=cuts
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
 return dict(early_permanent_R=sum(1 for t,e,w in records if lo<t<=hi and e=='wakes' and trueR(w)),R_wakes_after_hi=sum(1 for t,e,w in records if t>hi and e=='wakes' and trueR(w)),events=sorted(records),first_R=bool((mask[:lo,0]>0).any()),first_Q=bool((mask[:lo,1]>0).any()),both_first=bool((mask[:lo,:]>0).all(1).any()),
  both_return=bool((mask[hi:,:]>0).all(1).any()),Q_all_B=bool((mask[lo:hi,1]>0).all()),complete_off=full_absent,
  recovered=bool(full_absent and wake is not None),delay=wake if full_absent else None,
  duplicate_R_steps=int((hasliveR>1).sum()))
def safe_one(i):
 try:return one(i)
 except BaseException:
  import traceback
  traceback.print_exc();raise
def main():
 if sys.argv[1]!=LOCK:raise RuntimeError('Engine lock mismatch')
 t0=time.monotonic()
 with ProcessPoolExecutor(2) as pool:
  for item in as_completed([pool.submit(safe_one,i) for i in range(8)]):
   print('OK',item.result(),round(time.monotonic()-t0,2),flush=True)
 print('elapsed_seconds',round(time.monotonic()-t0,2),flush=True)
def verify_tapes(i,seed):
 views=[build(i,seed,4096,k,True) for k in ('AuditABA','AuditDual','AuditABB','AuditDualABB','AuditSingleShort','AuditDualShort')]
 first,dual,off,offdual,short,shortdual=views
 for v in views:
  for j in (0,1,2,3,5,7,8):assert np.array_equal(first[j],v[j])
 for l,h in [(first,dual),(off,offdual),(short,shortdual)]:
  assert l[4]==h[4]
  assert np.array_equal(l[9],h[9]) and (l[10]==0).all()
  assert np.array_equal(h[6],l[6]+.17*h[8])
  assert np.array_equal(h[10],.17*h[8])
 hi=first[4][2]
 for l,h in [(first,short),(dual,shortdual)]:
  assert h[4][1]==l[4][1] and h[4][2]==l[4][1]+640 and l[11][:h[4][2]]==h[11][:h[4][2]]
 for l,h in [(first,off),(dual,offdual)]:
  assert l[11][:hi]==h[11][:hi] and (h[9][hi:]==0).all()
 return dict(identical_features_schedules_randomness=True,only_Q_added=True,thresholds_sha=hashlib.sha256(first[5].tobytes()).hexdigest(),cuts=first[4])
def cfg(arm):
 if arm=='dense':return old,'dense'
 return MODELS['T'+arm[-2:]], 'grow' if arm in MODELS else 'noprune'
def lineage(s,R,Q,cuts,dual):
 events=old_events(s,R,Q,cuts)
 events['false_births']=sum(not (x[1] in ((R,Q) if dual else (R,)) and x[2]>0) for x in s['births'])
 return events
def one(i):
 locked()
 R,Q=targets(i);seed=94031001+i;sp=94033001+i;n=4096
 result=dict(root=i+8701,R=R,Q=Q,seeds=[seed,sp],single={},dual={},short_single={},short_dual={},ABB_single={},ABB_dual={},prior_single={},prior_dual={},checks=verify_tapes(i,seed),engine_sha=LOCKS,plan_sha=PLAN,test_sha=sha(__file__))
 _,lo,hi,_=result['checks']['cuts']
 for arm in ARMS:
  module,tag=cfg(arm);init=module.init(i,tag);sk='s'+arm[-2:]
  assert {R,Q}.isdisjoint({j for j,w in init['s28']['bank']})
  for key,kind in [('single','AuditABA'),('dual','AuditDual')]:
   for prefix,actual in [('',kind),('short_','Audit'+key.capitalize()+'Short'),('ABB_','Audit'+('Dual' if key=='dual' else '')+'ABB')]:
    if prefix=='ABB_' and arm not in MODELS:continue
    if arm in MODELS:d,A,z,trace=collect(module,arm,init,i,seed,n,actual)
    else:d,A,z=module.rollout(init,i,seed,n,actual)
    st=result[prefix+key][arm]=summarize(i,seed,actual,A,z,d)
    if arm!='dense':
     assert init['s28']==d['s28'] and init['model25']==d['model25']
     st['events']=lineage(d[sk],R,Q,st['cuts'],key=='dual')
    if arm in MODELS:
     st['observed']=measure(trace,st['cuts'],i,seed,n,actual,R,A,z)
    if prefix:
     end=lo+640 if prefix=='short_' else hi
     result['checks'][prefix+key+'_prefix_'+arm]=bool(np.array_equal(primary[:end],A[:end]))
     assert result['checks'][prefix+key+'_prefix_'+arm]
     continue
    primary=A.copy()
    if arm in MODELS:
     if i==0:
      for name,spec in [('mirror',dict(mirror=True)),('unchosen',dict(change=A[:,0]))]:
       d2,A2,_=module.rollout(init,i,seed,n,actual,**spec)
       result['checks'][key+'_'+arm+'_'+name]=dict(trace_exact=bool(np.array_equal(A,A2)),full_state_exact=bool(d==d2),active_state_exact=bool(d[sk]==d2[sk]),different_fields=[k for k in d if d[k]!=d2[k]])
     st['audit']=globals()['trace_replay'+arm[-2:]](init,i,seed,actual,R,Q,d,A,st['cuts'])
    dp,Ap,zp=module.rollout(d,i,sp,1024,'prior')
    result['prior_'+key][arm]=summarize(i,sp,'prior',Ap,zp,dp)
  print('root',i,arm,'done',flush=True)
 dp,Ap,zp=old.rollout(old.init(i,'parent'),i,sp,1024,'prior')
 for key in ('prior_single','prior_dual'):result[key]['T28_fresh']=summarize(i,sp,'prior',Ap,zp,dp)
 result['maxrss_KiB_worker']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 locked()
 (P/f'AUDIT_root{8701+i}.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
 return i
def collect(module,arm,init,i,seed,n,kind):
 # Only observation hooks, output logged after action selection. No target, cut, y or p fed back.
 key='s'+arm[-2:];cls=module.Agent;choose=cls.choose28
 calls={};extra=0.;native='choose28' in cls.__dict__
 def watch(self,C,V,R):
  nonlocal extra
  state=getattr(self,key);t=state['tick']
  if not state['archive']:return choose(self,C,V,R)
  start=time.process_time();rv=module.revive(state);ids=tuple(a['id'] for a in state['archive'])
  alt=calls[t][2] if t in calls else None
  if rv is not None and alt is None:
   fork=cls.restore(deepcopy(self.state()));f=getattr(fork,key)
   for a in f['archive']:
    if arm=='T38':a['early_on']=False
    if a['proof'] is not None:a['proof']['eligible']=False
   if f['pending'] is not None:f['pending']['eligible']=False
   alt=choose(fork,C,V,R)[0][0]
  extra+=time.process_time()-start
  out=choose(self,C,V,R)
  calls[t]=(ids,rv['id'] if rv is not None else -1,out[0][0],alt,bool(arm=='T38' and module.early_only(rv)))
  return out
 cls.choose28=watch
 try:d,A,z=module.rollout(init,i,seed,n,kind)
 finally:
  if native:cls.choose28=choose
  else:delattr(cls,'choose28')
 z['observer_cpu_upper']=extra
 return d,A,z,calls
def measure(trace,cuts,i,seed,n,kind,R,A,z):
 p=build(i,seed,n,kind)[2];_,lo,hi,_=cuts
 arch=np.zeros(n,dtype=int);wake=np.zeros(n,dtype=int);activated=np.zeros(n,dtype=int)
 different=np.zeros(n,dtype=int);change=np.zeros(n);signal=np.zeros(n,dtype=int)
 early=np.zeros(n,dtype=int)
 for t,(ids,rv,actual,without,isearly) in sorted(trace.items()):
  assert actual==int(A[t,0]);arch[t]=int(R in ids);activated[t]=int(rv>=0)
  if rv<0:continue
  assert without is not None and rv in ids
  if A.shape[1]>=13:assert A[t,11]==without and A[t,10]==(3 if isearly else 2)
  if rv==R:
   early[t]=int(isearly)
   wake[t]=1;different[t]=int(actual!=without);change[t]=float(p[t,actual]-p[t,without])
  signal[t]=int(actual!=without)
 assert int(activated.sum())==int(z['wake_temp_steps'])
 assert int(signal.sum())==int(z['wake_decision_divergences'])
 def piece(b,e):
  seq=range(b,e);sl=slice(b,e)
  return dict(R_in_archive=int(arch[sl].sum()),R_temp=int(wake[sl].sum()),short_evidence=int(early[sl].sum()),short_changed=int((early[sl]*different[sl]).sum()),short_gain=float((early[sl]*change[sl]).sum()),changed=int(different[sl].sum()),gain=float(change[sl].sum()),
        beneficial=int((change[sl]>0).sum()),unfavourable=int((change[sl]<0).sum()),first_access=next((t-b for t in seq if wake[t]),None))
 return dict(quiet=bool(arch[hi] and not wake[hi]),short_quiet=bool(arch[lo+640] and not wake[lo+640]),A1=piece(0,lo),B=piece(lo,hi),
  after=piece(hi,n),early=piece(hi,hi+128),short_after=piece(lo+640,n),short_early=piece(lo+640,lo+768))
def live37(s):return {(j,float(w).hex()) for j,w in s['bank']}
def asleep37(s):return {(a['id'],float(a['w']).hex()) for a in s['archive']}
def valid37(s):
 ids=[j for j,w in s['old_bank']+s['bank']]+[a['id'] for a in s['archive']]
 if s['pending'] is not None:ids.append(s['pending']['id'])
 assert len(ids)==len(set(ids)) and s['routes']==['R']*len(s['bank']) and all(a['route']=='R' for a in s['archive'])
def trace_replay37(init,i,seed,kind,Rid,Qid,d,A,cuts):
 m=MODELS["T37"]
 n=len(A);(c,v,y,r),_,_=world(i,seed,n,kind)
 ag=m.Agent.restore(deepcopy(init));ag.reset();s=ag.s37
 s['rows']=[];s['pending']=None;s['active']=0;m.reset_weights(s);s['sleep_stats']={}
 for a in s['archive']:a['proof']=None
 initial=s['old_bank'][:];baseline={k:s[k] for k in ('raw_action_apps','raw_selected_apps','old_action_apps','old_selected_apps','wake_probe_calls','ablation_apps','ablation_sigmoids')}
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
  out,cb,qc,cps,sw,u,oldps,q0,z,ps,q,mode,qjoint=p
  assert len(ps)==len(s['bank']) and len(oldps)==len(s['old_bank'])
  for (jj,w),qq in zip(s['bank'],ps):assert u[jj]*w==qq
  assert m.t33.logistic(q0)+sum(ps)==z and (m.x.sigmoid(z) if ps else q0)==qjoint
  assert (s['mix_w'][0]*q0+s['mix_w'][1]*qjoint if ps else q0)==q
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
 def remove(state,z,u,cb,y,ps,q,q0,qc,qjoint,prew,used):
  # Independent endpoint calculation. The learner receives no cut or target index.
  before=state['ablation_apps'];windows=[]
  for ix,(idx,w) in enumerate(state['bank']):
   b=state['sleep_stats'].get(str(idx))
   if b is None or b[0]+1 not in (192,384,768,1024):continue
   n0,H,T,k=b;N=n0+1
   qm=prew[0]*q0+prew[1]*m.x.sigmoid(m.t33.logistic(q0)+sum(ps[:ix]+ps[ix+1:])) if len(ps)>1 else q0
   H+=(qm-y)**2-(q-y)**2;T+=4*(qm-q)**2
   Z=math.log(20*k*(k+1)*len(m.LAMBDAS))
   ub=min((H+lam*T/8+Z/lam)/N for lam in m.LAMBDAS)
   windows.append(dict(tick=tick+1,id=idx,positive=bool(w>0),n=N,
        empirical=H/N,upper=ub,current_joint=prew[1],start=tick+1-N))
  out=origdormancy(state,z,u,cb,y,ps,q,q0,qc,qjoint,prew,used)
  if state['ablation_apps']>before:
   assert state['ablation_apps']-before==len(ps)
   stats['ablation_apps']+=len(ps);stats['ablation_sigmoids']+=len(ps) if len(ps)>1 else 0;stats['threshold_windows'].extend(windows)
  return out
 m.previsible=guard;m.new_gate=admission;m.dormancy=remove
 done=set();stage=None;valid37(s)
 try:
  for tick,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
   if tick and tick%32==0:ag.reset()
   a0=live37(s);z0=asleep37(s);rv=m.revive(s)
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
   if quiet and any((a['id'],float(a['w']).hex()) in quiet and a['sleep_tick'] not in done and s['tick']>=a['sleep_tick']+7 for a in s['archive']):
    snap=json.loads(old.dumps(ag.state()));ag=m.Agent.restore(snap);s=ag.s37
    assert a0==live37(s) and z0==asleep37(s)
    done|={a['sleep_tick'] for a in s['archive'] if (a['id'],float(a['w']).hex()) in quiet};stats['sleep_checkpoints'].append(tick)
    if stats['mutation_equal'] is None:
     f=m.Agent.restore(deepcopy(snap));g=m.Agent.restore(deepcopy(snap))
     for a in g.s37['archive']:
      if (a['id'],float(a['w']).hex()) in quiet:a['w']=-9*a['w']
     stats['mutation_equal']=old.dumps(f.choose28(C,V,R))==old.dumps(g.choose28(C,V,R))
   mode='wake' if rv else 'new' if m.can_mix(s) else None
   j_alt=None
   if mode:
    fork=m.Agent.restore(deepcopy(ag.state()))
    if mode=='wake':
     for a in fork.s37['archive']:
      if a['proof'] is not None:a['proof']['eligible']=False
    if fork.s37['pending'] is not None:fork.s37['pending']['eligible']=False
    j_alt=fork.choose28(C,V,R)[0][0]
   stage='choice';dec,f,e=ag.choose28(C,V,R);j=dec[0]
   if j_alt is not None:
    s['wake_decision_divergence' if mode=='wake' else 'decision_divergence']+=int(j_alt!=j)
    if mode=='wake':stats['choice_probe_changed']+=int(j_alt!=j)
   stage='update';obs=ag.observe(dec,Y[j],False);ag.update37(f,Y[j]);valid37(s)
   assert np.array_equal(np.asarray([j,obs[1],obs[2],obs[3],e]),A[tick,:5])
   a1=live37(s);z1=asleep37(s)
   assert s['old_bank']==initial and z0-z1<=a1 and z1-z0<=a0 and (a0|z0)<=(a1|z1)
 finally:m.previsible=original;m.new_gate=origgate;m.dormancy=origdormancy
 assert ag.state()==d
 stats['wake_probe_calls']=s['wake_probe_calls']-baseline['wake_probe_calls']
 for k in baseline:assert s[k]-baseline[k]==stats[k],(k,s[k]-baseline[k],stats[k])
 assert stats['normal_action_calls']==2*n and stats['normal_update_calls']==n
 assert stats['archive_choice_excluded']==2*stats['slots_quiet'] and stats['archive_update_excluded']==stats['slots_quiet']
 stats.update(no_duplicates=True,full_replay_exact=True,checkpoint_exact=True if done else None)
 return stats
def live38(s):return {(j,float(w).hex()) for j,w in s['bank']}
def asleep38(s):return {(a['id'],float(a['w']).hex()) for a in s['archive']}
def valid38(s):
 ids=[j for j,w in s['old_bank']+s['bank']]+[a['id'] for a in s['archive']]
 if s['pending'] is not None:ids.append(s['pending']['id'])
 assert len(ids)==len(set(ids)) and s['routes']==['R']*len(s['bank']) and all(a['route']=='R' for a in s['archive'])
def trace_replay38(init,i,seed,kind,Rid,Qid,d,A,cuts):
 m=MODELS["T38"]
 n=len(A);(c,v,y,r),_,_=world(i,seed,n,kind)
 ag=m.Agent.restore(deepcopy(init));ag.reset();s=ag.s38
 s['rows']=[];s['pending']=None;s['active']=0;m.reset_weights(s);s['sleep_stats']={}
 for a in s['archive']:a['proof']=None;a['early']=[];a['early_on']=False
 initial=s['old_bank'][:];baseline={k:s[k] for k in ('raw_action_apps','raw_selected_apps','old_action_apps','old_selected_apps','wake_probe_calls','ablation_apps','ablation_sigmoids')}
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
  out,cb,qc,cps,sw,u,oldps,q0,z,ps,q,mode,qjoint,qa=p
  assert len(ps)==len(s['bank']) and len(oldps)==len(s['old_bank'])
  for (jj,w),qq in zip(s['bank'],ps):assert u[jj]*w==qq
  assert m.t33.logistic(q0)+sum(ps)==z and (m.x.sigmoid(z) if ps else q0)==qjoint
  w=s['mix_w'];assert qa==oldps[s['anchor_active']]
  assert (w[0]*qa+w[1]*q0+w[2]*qjoint if ps else w[0]*qa+(w[1]+w[2])*q0)==q
  raw=len(ps)+int(mode is not None);rv=m.revive(s)
  if mode in ('wake','early'):assert rv is not None
  if mode=='new':assert rv is None and m.can_mix(s)
  cand=rv if mode in ('wake','early') else s['pending'] if mode=='new' else None
  expected=.75*q+.25*m.x.sigmoid(z+u[cand['id']]*cand['w']) if cand else q
  if mode in ('wake','early'):expected=.65*q+.35*m.x.sigmoid(z+u[cand['id']]*cand['w'])
  assert out==expected
  before=len(s['archive'])-int(mode in ('wake','early'))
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
 def remove(state,z,u,cb,y,ps,q,q0,qc,qjoint,qa,prew,used):
  # Independent endpoint calculation. The learner receives no cut or target index.
  before=state['ablation_apps'];windows=[]
  for ix,(idx,w) in enumerate(state['bank']):
   b=state['sleep_stats'].get(str(idx))
   if b is None or b[0]+1 not in (192,384,768,1024):continue
   n0,H,T,k=b;N=n0+1
   qm=prew[0]*qa+prew[1]*q0+prew[2]*m.x.sigmoid(m.t33.logistic(q0)+sum(ps[:ix]+ps[ix+1:])) if len(ps)>1 else prew[0]*qa+(prew[1]+prew[2])*q0
   H+=(qm-y)**2-(q-y)**2;T+=4*(qm-q)**2
   Z=math.log(20*k*(k+1)*len(m.LAMBDAS))
   ub=min((H+lam*T/8+Z/lam)/N for lam in m.LAMBDAS)
   windows.append(dict(tick=tick+1,id=idx,positive=bool(w>0),n=N,
        empirical=H/N,upper=ub,current_joint=prew[2],start=tick+1-N))
  out=origdormancy(state,z,u,cb,y,ps,q,q0,qc,qjoint,qa,prew,used)
  if state['ablation_apps']>before:
   assert state['ablation_apps']-before==len(ps)
   stats['ablation_apps']+=len(ps);stats['ablation_sigmoids']+=len(ps) if len(ps)>1 else 0;stats['threshold_windows'].extend(windows)
  return out
 m.previsible=guard;m.new_gate=admission;m.dormancy=remove
 done=set();stage=None;valid38(s)
 try:
  for tick,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
   if tick and tick%32==0:ag.reset()
   a0=live38(s);z0=asleep38(s);rv=m.revive(s)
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
   if quiet and any((a['id'],float(a['w']).hex()) in quiet and a['sleep_tick'] not in done and s['tick']>=a['sleep_tick']+7 for a in s['archive']):
    snap=json.loads(old.dumps(ag.state()));ag=m.Agent.restore(snap);s=ag.s38
    assert a0==live38(s) and z0==asleep38(s)
    done|={a['sleep_tick'] for a in s['archive'] if (a['id'],float(a['w']).hex()) in quiet};stats['sleep_checkpoints'].append(tick)
    if stats['mutation_equal'] is None:
     f=m.Agent.restore(deepcopy(snap));g=m.Agent.restore(deepcopy(snap))
     for a in g.s38['archive']:
      if (a['id'],float(a['w']).hex()) in quiet:a['w']=-9*a['w']
     stats['mutation_equal']=old.dumps(f.choose28(C,V,R))==old.dumps(g.choose28(C,V,R))
   mode=('early' if m.early_only(rv) else 'wake') if rv else 'new' if m.can_mix(s) else None
   j_alt=None
   if mode:
    fork=m.Agent.restore(ag.state())
    if mode in ('wake','early'):
     for a in fork.s38['archive']:
      a['early_on']=False
      if a['proof'] is not None:a['proof']['eligible']=False
    if fork.s38['pending'] is not None:fork.s38['pending']['eligible']=False
    j_alt=fork.choose28(C,V,R)[0][0]
   stage='choice';dec,f,e=ag.choose28(C,V,R);j=dec[0]
   if j_alt is not None:
    s['wake_decision_divergence' if mode in ('wake','early') else 'decision_divergence']+=int(j_alt!=j)
    if mode in ('wake','early'):stats['choice_probe_changed']+=int(j_alt!=j)
    if mode=='early':s['early_decision_divergence']+=int(j_alt!=j)
   stage='update';obs=ag.observe(dec,Y[j],False);ag.update38(f,Y[j]);valid38(s)
   assert np.array_equal(np.asarray([j,obs[1],obs[2],obs[3],e]),A[tick,:5])
   a1=live38(s);z1=asleep38(s)
   assert s['old_bank']==initial and z0-z1<=a1 and z1-z0<=a0 and (a0|z0)<=(a1|z1)
 finally:m.previsible=original;m.new_gate=origgate;m.dormancy=origdormancy
 assert ag.state()==d
 stats['wake_probe_calls']=s['wake_probe_calls']-baseline['wake_probe_calls']
 for k in baseline:assert s[k]-baseline[k]==stats[k],(k,s[k]-baseline[k],stats[k])
 assert stats['normal_action_calls']==2*n and stats['normal_update_calls']==n
 assert stats['archive_choice_excluded']==2*stats['slots_quiet'] and stats['archive_update_excluded']==stats['slots_quiet']
 stats.update(no_duplicates=True,full_replay_exact=True,checkpoint_exact=True if done else None)
 return stats
def live39(s):return {(j,float(w).hex(),rt) for (j,w),rt in zip(s['bank'],s['routes'])}
def asleep39(s):return {(a['id'],float(a['w']).hex(),a['route']) for a in s['archive']}
def valid39(s):
 ids=[j for j,w in s['old_bank']+s['bank']]+[a['id'] for a in s['archive']]
 if s['pending'] is not None:ids.append(s['pending']['id'])
 assert len(ids)==len(set(ids)) and len(s['routes'])==len(s['bank']) and set(s['routes'])<={'L','C'} and all(a['route'] in ('L','C') for a in s['archive'])
def trace_replay39(init,i,seed,kind,Rid,Qid,d,A,cuts):
 m=MODELS["T39"]
 n=len(A);(c,v,y,r),_,_=world(i,seed,n,kind)
 ag=m.Agent.restore(deepcopy(init));ag.reset();s=ag.s39
 s['rows']=[];s['pending']=None;s['active']=0;m.reset_weights(s);s['sleep_stats']={}
 for a in s['archive']:a['proof']=None
 initial=s['old_bank'][:];baseline={k:s[k] for k in ('raw_action_apps','raw_selected_apps','old_action_apps','old_selected_apps','wake_probe_calls','ablation_apps','ablation_sigmoids','local_action_sigmoids','local_selected_sigmoids','joint_action_sigmoids','joint_selected_sigmoids','local_wake_sigmoids')}
 stats={k:0 for k in baseline}
 stats.update(delta_checks=0,dual=s['dual'],max_leave_error=0.,single_removal=0,multiple_removal=0,local_paths_excluded=0,joint_contributions_excluded=0,steps=n,slots_archived=0,slots_quiet=0,temp_wake_steps=0,archive_choice_excluded=0,archive_update_excluded=0,
   normal_action_calls=0,normal_update_calls=0,choice_probe_changed=0,mutation_equal=None,sleep_checkpoints=[],R_temp_before_B=0,R_temp_in_B=0,R_temp_after_B=0,
   R_dormant_at_return=False,R_full_off_before_return=0,first_return_temp_observation=None,
   threshold_windows=[],admission_tests=[])
 lo,hi=cuts[1:3] if len(cuts)==4 else (n,n)
 original=m.previsible;origleave=m.leave_one_out
 def guard(state,features,temporary=True):
  p=original(state,features,temporary)
  if state is not s:return p
  out,cb,qc,cps,sw,u,oldps,q0,z,ds,q,mode,qj,h,loc,allps=p
  nloc=2 if s['dual'] else 1
  assert len(ds)==len(s['bank']) and len(oldps)==len(s['old_bank']) and len(loc)==len(ds)*nloc
  delta=[u[j]*w for j,w in s['bank']];assert ds==delta
  locals_=[m.x.sigmoid((h if rt=='L' else z)+x) for x,primary in zip(delta,s['routes']) for rt in (('L','C') if s['dual'] else (primary,))]
  assert loc==locals_ and qj==(m.x.sigmoid(m.t33.logistic(q0)+sum(delta)) if ds else q0)
  assert oldps+[qc]+locals_+([qj] if ds else [])==allps and len(allps)==len(s['mix_w'])
  assert q==sum(a*b for a,b in zip(s['mix_w'],allps))
  stats['delta_checks']+=len(ds)
  rv=m.revive(s);temp=int(mode is not None)
  cand=rv if mode=='wake' else s['pending'] if mode=='new' else None
  expected=.75*q+.25*m.x.sigmoid((h if cand['route']=='L' else z)+u[cand['id']]*cand['w']) if cand else q
  assert out==expected
  before=len(s['archive'])-int(mode=='wake')
  stats['local_paths_excluded']+=before*nloc
  stats['joint_contributions_excluded']+=before
  if stage=='choice':
   stats['normal_action_calls']+=1;stats['raw_action_apps']+=len(ds)+temp;stats['old_action_apps']+=len(oldps);stats['archive_choice_excluded']+=before
   stats['local_action_sigmoids']+=len(loc)+temp;stats['joint_action_sigmoids']+=int(bool(ds))
  if stage=='update':
   pending=int(s['pending'] is not None)
   stats['normal_update_calls']+=1;stats['raw_selected_apps']+=len(ds)+temp+pending;stats['old_selected_apps']+=len(oldps);stats['archive_update_excluded']+=before
   stats['local_selected_sigmoids']+=len(loc)+temp+pending;stats['joint_selected_sigmoids']+=int(bool(ds))
  return p
 def omit(state,k,ds,q,q0,allps,prew):
  # Rebuild with actual reduced bank and a renormalized vector. No response or target input.
  value=origleave(state,k,ds,q,q0,allps,prew)
  alt=dict(state);L=2 if state['dual'] else 1;start=len(state['old_bank'])+1+L*k
  alt['bank']=[a for i,a in enumerate(state['bank']) if i!=k]
  alt['routes']=[r for i,r in enumerate(state['routes']) if i!=k]
  keep=[w for i,w in enumerate(prew) if not start<=i<start+L and (alt['bank'] or i!=len(prew)-1)]
  Z=sum(keep);alt['mix_w']=[w/Z for w in keep]
  direct=original(alt,f,False)[0];err=abs(direct-value)
  assert err<1e-10,(err,value,direct)
  stats['max_leave_error']=max(stats['max_leave_error'],err)
  stats['ablation_apps']+=1;stats['ablation_sigmoids']+=int(bool(alt['bank']))
  stats['multiple_removal' if alt['bank'] else 'single_removal']+=1
  return value
 m.previsible=guard;m.leave_one_out=omit
 done=set();stage=None;valid39(s)
 try:
  for tick,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
   if tick and tick%32==0:ag.reset()
   a0=live39(s);z0=asleep39(s);rv=m.revive(s)
   quiet=z0-{(rv['id'],float(rv['w']).hex(),rv['route'])} if rv else z0
   stats['slots_archived']+=len(z0);stats['slots_quiet']+=len(quiet)
   dormant=any(j==Rid and float.fromhex(w)>0 for j,w,rt in quiet)
   if tick==hi:stats['R_dormant_at_return']=dormant
   if tick<hi and tick>=lo and dormant:stats['R_full_off_before_return']+=1
   if rv:
    stats['temp_wake_steps']+=1
    if rv['id']==Rid:
     stats['R_temp_before_B' if tick<lo else 'R_temp_in_B' if tick<hi else 'R_temp_after_B']+=1
     if tick>=hi and stats['first_return_temp_observation'] is None:stats['first_return_temp_observation']=tick-hi
   if quiet and any((a['id'],float(a['w']).hex(),a['route']) in quiet and a['sleep_tick'] not in done and s['tick']>=a['sleep_tick']+7 for a in s['archive']):
    snap=json.loads(old.dumps(ag.state()));ag=m.Agent.restore(snap);s=ag.s39
    assert a0==live39(s) and z0==asleep39(s)
    done|={a['sleep_tick'] for a in s['archive'] if (a['id'],float(a['w']).hex(),a['route']) in quiet};stats['sleep_checkpoints'].append(tick)
    if stats['mutation_equal'] is None:
     f=m.Agent.restore(deepcopy(snap));g=m.Agent.restore(deepcopy(snap))
     for a in g.s39['archive']:
      if (a['id'],float(a['w']).hex(),a['route']) in quiet:a['w']=-9*a['w']
     stats['mutation_equal']=old.dumps(f.choose28(C,V,R))==old.dumps(g.choose28(C,V,R))
   mode='wake' if rv else 'new' if m.can_mix(s) else None
   j_alt=None
   if mode:
    fork=m.Agent.restore(ag.state())
    if mode=='wake':
     for a in fork.s39['archive']:
      if a['proof'] is not None:a['proof']['eligible']=False
    if fork.s39['pending'] is not None:fork.s39['pending']['eligible']=False
    j_alt=fork.choose28(C,V,R)[0][0]
   stage='choice';dec,f,e=ag.choose28(C,V,R);j=dec[0]
   if j_alt is not None:
    s['wake_decision_divergence' if mode=='wake' else 'decision_divergence']+=int(j_alt!=j)
    if mode=='wake':stats['choice_probe_changed']+=int(j_alt!=j)
   stage='update';obs=ag.observe(dec,Y[j],False);ag.update39(f,Y[j]);valid39(s)
   assert np.array_equal(np.asarray([j,obs[1],obs[2],obs[3],e]),A[tick,:5])
   a1=live39(s);z1=asleep39(s)
   assert s['old_bank']==initial and z0-z1<=a1 and z1-z0<=a0 and (a0|z0)<=(a1|z1)
 finally:m.previsible=original;m.leave_one_out=origleave
 assert ag.state()==d
 stats['wake_probe_calls']=s['wake_probe_calls']-baseline['wake_probe_calls']
 stats['local_wake_sigmoids']=stats['wake_probe_calls']
 for k in baseline:assert s[k]-baseline[k]==stats[k],(k,s[k]-baseline[k],stats[k])
 assert stats['normal_action_calls']==2*n and stats['normal_update_calls']==n
 assert stats['archive_choice_excluded']==2*stats['slots_quiet'] and stats['archive_update_excluded']==stats['slots_quiet']
 stats.update(no_duplicates=True,full_replay_exact=True,checkpoint_exact=True if done else None)
 return stats
if __name__=='__main__':main()
