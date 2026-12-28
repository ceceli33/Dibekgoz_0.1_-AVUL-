import t38 as t38
import t37 as t37
import t36 as t36
import t35 as t35
import t34 as t34
import t33 as t33
import t32 as t32,t31 as t31,t28 as p,t27 as a,t25 as t
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T39';ENV38=t38.env
ARMS=('grow','t37retrain','t38retrain','noprune','parent','fixedsignedctx','dense','densecue','nogrowbase','ctxbase')
CONDS=t35.CONDS
NEW=('grow','noprune','nogrowbase')
CONFIGS={'A':True,'B':False};CHOSEN='B'
LAMBDAS=t37.LAMBDAS
prod=t35.prod;loglik=t35.loglik;typ=t35.typ;targetpair=t35.targetpair
fixedshare=t35.fixedshare;cue=t35.cue;update_cue=t35.update_cue
env=ENV38
def known(s):return s['bank']+[[a['id'],a['w']] for a in s['archive']]
def target_present(d,j,active=False):
 if 's39' not in d:return t38.target_present(d,j,active)
 s=d['s39'];return any(k==j and w>0 for k,w in (s['bank'] if active else known(s)))
def init(i,arm,config=None):
 assert (BASE/'T38'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 if arm=='t37retrain':return t37.init(i,'grow')
 if arm=='t38retrain':return t38.init(i,'grow')
 if arm not in NEW:return t38.init(i,arm)
 d=t38.init(i,'grow');s=d.pop('s38');s['kind']=arm;s['dual']=CONFIGS[CHOSEN if config is None else config];s['sleep_enabled']=(arm=='grow')
 # Inherited state carries zero-initialized generic counters and old bank only.
 for k in ('base_w','early_cfg','anchor_loss','anchor_active','anchor_switches','anchor_steps','anchor_mass','early_starts','early_temp_steps','early_decision_divergence','early_run','max_early_run'):s.pop(k,None)
 s.update(local_action_sigmoids=0,local_selected_sigmoids=0,joint_action_sigmoids=0,joint_selected_sigmoids=0,local_wake_sigmoids=0)
 reset_weights(s);d['s39']=s;return d
def local_routes(s,rt):return ('L','C') if s['dual'] else (rt,)
def nlocal(s):return len(s['bank'])*(2 if s['dual'] else 1)
def reset_weights(s):
 n=len(s['old_bank'])+1+nlocal(s)+int(bool(s['bank']))
 s['mix_w']=[1/n]*n;s['active']=0
def can_mix(s):return s['kind'] in ('grow','noprune') and s['pending'] is not None and s['pending']['eligible']
def revive(s):
 v=[a for a in s['archive'] if a['proof'] is not None and a['proof'].get('eligible',False)]
 return max(v,key=lambda a:(t34.proof_loge(a['proof']),-a['id'])) if v else None
def early_only(a):return False
def read_group(h,z,delta,rt):return x.sigmoid((h if rt=='L' else z)+delta)
def previsible(s,v,temporary=True):
 cb=int(v[2]>0);assert v[2] in (-1,1)
 qc,cps,sw=cue(s,cb);u=prod(v);h=x.dot(s['base'],v);z=t33.logistic(qc)
 oldps=t31.shared_probs(h,u,s['old_bank']);baseps=oldps+[qc];nb=len(baseps);w=s['mix_w']
 assert len(w)==nb+nlocal(s)+int(bool(s['bank']))
 bmass=sum(w[:nb]);q0=sum(b*q for b,q in zip(w,baseps))/bmass
 ds=[u[j]*b for j,b in s['bank']]
 ps=[read_group(h,z,delta,rt) for delta,primary in zip(ds,s['routes']) for rt in local_routes(s,primary)]
 qjoint=x.sigmoid(t33.logistic(q0)+sum(ds)) if ds else q0
 allps=baseps+ps+([qjoint] if ds else [])
 q=sum(b*q_ for b,q_ in zip(w,allps))
 a=revive(s) if temporary else None;pend=s['pending'] if temporary and can_mix(s) else None
 if a is not None:out=.75*q+.25*read_group(h,z,u[a['id']]*a['w'],a['route']);mode='wake'
 elif pend is not None:out=.75*q+.25*read_group(h,z,u[pend['id']]*pend['w'],pend['route']);mode='new'
 else:out=q;mode=None
 return out,cb,qc,cps,sw,u,oldps,q0,z,ds,q,mode,qjoint,h,ps,allps
def refs_for(allps,cps,q):return allps+cps+[q]
def proposal(s):
 A=np.asarray([r[0] for r in s['rows']]);Y=np.asarray([r[1] for r in s['rows']]);U=np.asarray([prod(v.tolist()) for v in A]);H=np.asarray([[r[2],r[3]] for r in s['rows']]);R=np.asarray([r[4] for r in s['rows']]);ref=float(np.mean((R-Y[:,None])**2,axis=0).min())
 full=s['old_bank']+known(s);ids={j for j,w in full};cand=[]
 for k,rt in enumerate(('L','C')):
  Z=H[:,k];W=np.zeros(9)
  for _ in range(10):
   Q=t.sig(Z[:,None]+U*W);dw=(np.sum((Q-Y[:,None])*U,axis=0)+2*W)/(np.sum(Q*(1-Q)*U*U,axis=0)+2);W-=dw
   if np.max(np.abs(dw))<1e-8:break
  loss=np.mean((t.sig(Z[:,None]+U*W)-Y[:,None])**2,axis=0)
  cand.extend((ref-float(loss[j]),j,float(w),rt) for j,w in enumerate(W) if j not in ids and sum(typ(b)==typ(j) for b,_ in full)<(4 if typ(j)==0 else 3))
 if not cand:return
 gain,j,w,rt=max(cand)
 if gain<=.012:return
 s['tries']+=1;p=proof(len(R[0]));p.update(id=j,w=w,route=rt,eligible=False);s['pending']=p
proof=t37.proof
def cancel_topology(s):
 if s['pending'] is not None:
  p=s['pending'];s['topology_cancels'].append([s['tick'],p['id'],p['w'],p['route'],p['n']]);s['pending']=None
 s['rows']=[];s['sleep_stats']={}
 for a in s['archive']:a['proof']=None
def add_group(s,j,b,route):
 # A group owns one coefficient independent of number of active readouts.
 assert j not in {k for k,w in s['old_bank']+known(s)}
 first=not s['bank'];w=s['mix_w'];L=len(local_routes(s,route))
 if first:s['mix_w']=[.82*x for x in w]+[.15/L]*L+[.03]
 else:s['mix_w']=[.85*x for x in w[:-1]]+[.15/L]*L+[.85*w[-1]]
 s['bank'].append([j,b]);s['routes'].append(route)
def remove_group(s,k):
 # Whole canonical identity: all L/C routes and its contribution to joint removed.
 n=len(s['old_bank'])+1;L=2 if s['dual'] else 1;lo=n+k*L;hi=lo+L
 keep=s['mix_w'][:lo]+s['mix_w'][hi:]
 if len(s['bank'])==1:keep=keep[:-1]
 total=sum(keep);s['mix_w']=[w/total for w in keep]
 return s['bank'].pop(k),s['routes'].pop(k)
def new_gate(s,refs,h,z,u,cb,y,used):
 p=s['pending'];q=read_group(h,z,u[p['id']]*p['w'],p['route']);s['work']+=1
 if used:s['temporary_steps']+=1
 t34.proof_update(p,refs,q,cb,y);n=p['n'];s['max_pending_n']=max(n,s['max_pending_n'])
 if n%16:return
 le=t34.proof_loge(p);gain=min(p['gain_sum'])/n;p['eligible']=bool(le>=math.log(8) and gain>.01)
 if p['eligible']:s['eligible_age'].append(n)
 if n in (96,192,384):
  s['proof_endpoints'][str(n)]+=1;ok,le,gain=t34.endpoint_ok(p,s['tries']);rec=[s['tick'],p['id'],p['w'],le,gain,p['route'],n]
  if ok:
   add_group(s,p['id'],p['w'],p['route']);s['births'].append(rec);s['pending']=None;cancel_topology(s);return
  if n==384:s['rejects'].append(rec);s['pending']=None;return
 if n>=64 and le<-6. and float(np.mean(np.asarray(p['recent']),axis=0).min())<-.015:
  s['aborts'].append([s['tick'],p['id'],p['w'],n,le,gain,p['route']]);s['pending']=None
def leave_one_out(s,k,ds,q,q0,allps,prew):
 # Remove the group's L/C path contributions and its shared delta from qJ.
 if len(ds)==1:return q0
 n=len(s['old_bank'])+1;L=2 if s['dual'] else 1;lo=n+k*L;hi=lo+L
 gone=sum(prew[lo:hi]);joint_minus=x.sigmoid(t33.logistic(q0)+sum(ds[:k]+ds[k+1:]))
 return (sum(w*p for w,p in zip(prew[:lo],allps[:lo]))+sum(w*p for w,p in zip(prew[hi:-1],allps[hi:-1]))+prew[-1]*joint_minus)/(1.-gone)
def dormancy(s,h,z,u,cb,y,ds,q,q0,qc,qjoint,allps,prew,used):
 tp=time.process_time();refs=[q,q0,qc,qjoint]
 for k,a in enumerate(s['archive']):
  p=a['proof']
  if p is None:
   s['wake_attempts']+=1;p=proof(len(refs));p.update(attempt=s['wake_attempts'],blend_sum=0.,eligible=False);a['proof']=p
  qa=read_group(h,z,u[a['id']]*a['w'],a['route']);s['wake_probe_calls']+=1;s['local_wake_sigmoids']+=1;t34.proof_update(p,refs,qa,cb,y)
  p['blend_sum']+=(q-y)**2-(.75*q+.25*qa-y)**2
  n=p['n']
  if n%16:continue
  le=t34.proof_loge(p);gain=min(p['gain_sum'])/n;p['eligible']=bool(n>=s['wake_min'] and le>=math.log(8) and gain>.01)
  if n in (96,192,384):
   ok,le,gain=t34.endpoint_ok(p,p['attempt'])
   if ok and p['blend_sum']/n>.001:
    ar=s['archive'].pop(k);add_group(s,ar['id'],ar['w'],ar['route']);s['wakes'].append([s['tick'],ar['id'],ar['w'],ar['route'],n,le,gain,p['blend_sum']/n]);cancel_topology(s);return time.process_time()-tp
   if n==384:a['proof']=None;continue
  if n>=64 and le<-6. and float(np.mean(np.asarray(p['recent']),axis=0).min())<-.015:a['proof']=None
 probe_cpu=time.process_time()-tp
 ok=[]
 for k,(j,w) in enumerate(s['bank']):
  s['ablation_apps']+=1;s['ablation_sigmoids']+=int(len(ds)>1)
  qm=leave_one_out(s,k,ds,q,q0,allps,prew);r=2*abs(qm-q);hv=(qm-y)**2-(q-y)**2
  if str(j) not in s['sleep_stats']:
   s['sleep_attempts']+=1;s['sleep_stats'][str(j)]=[0,0.,0.,s['sleep_attempts']]
  st=s['sleep_stats'][str(j)];st[0]+=1;st[1]+=hv;st[2]+=r*r
  n=st[0]
  if n not in (192,384,768,1024):continue
  s['sleep_looks']+=1;log_inv=math.log(20*st[3]*(st[3]+1)*len(LAMBDAS))
  ub=min((st[1]+lam*st[2]/8+log_inv/lam)/n for lam in LAMBDAS)
  if ub<.005:ok.append((ub,k,st[1]/n,n))
  if n==1024:s['sleep_stats'].pop(str(j))
 if ok:
  ub,k,mean,n=min(ok);(j,w),rt=remove_group(s,k)
  s['archive'].append(dict(id=j,w=w,route=rt,sleep_tick=s['tick'],proof=None));s['sleeps'].append([s['tick'],j,w,rt,ub,mean,n]);s['max_archive']=max(s['max_archive'],len(s['archive']));cancel_topology(s)
 return probe_cpu
def dominant_id(s):
 i=max(range(len(s['mix_w'])),key=lambda j:(s['mix_w'][j],-j));no=len(s['old_bank']);nb=no+1
 if i<no:return s['old_bank'][i][0]
 if i==no:return -2
 if i==len(s['mix_w'])-1:return -3
 L=2 if s['dual'] else 1
 return s['bank'][(i-nb)//L][0]
class Agent(t38.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s39'):
   s=self.s39;temp=int(revive(s) is not None or can_mix(s));s['raw_action_apps']+=len(s['bank'])+temp;s['local_action_sigmoids']+=nlocal(s)+temp;s['joint_action_sigmoids']+=int(bool(s['bank']));s['old_action_apps']+=len(s['old_bank'])
   q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);return previsible(s,v,True)[0],f,z
  return super().score(j,w,c)
 def update39(self,v,y):
  s=self.s39;s['tick']+=1;k=s['kind'];out,cb,qc,cps,sw,u,oldps,q0,z,ds,q,mode,qjoint,h,ps,allps=previsible(s,v,True)
  temp=int(mode is not None);pend=int(s['pending'] is not None);s['raw_selected_apps']+=len(s['bank'])+temp+pend;s['local_selected_sigmoids']+=nlocal(s)+temp+pend;s['joint_selected_sigmoids']+=int(bool(s['bank']));s['old_selected_apps']+=len(s['old_bank'])
  if mode=='wake':s['wake_temp_steps']+=1
  prew=s['mix_w'][:];old=s['active'];nb=len(s['old_bank'])+1;L=2 if s['dual'] else 1
  s['ctx_mass']+=prew[nb-1];s['main_mass']+=sum(prew[i] for i,(j,w) in enumerate(s['old_bank']) if typ(j))+sum(sum(prew[nb+L*i:nb+L*(i+1)]) for i,(j,w) in enumerate(s['bank']) if typ(j))+(prew[-1]*sum(typ(j) for j,w in s['bank'])/len(s['bank']) if s['bank'] else 0.)
  s['c_route_mass']+=sum(prew[nb+L*i+k] for i,rt0 in enumerate(s['routes']) for k,rt in enumerate(local_routes(s,rt0)) if rt=='C')
  s['gate_joint_mass']+=prew[-1] if s['bank'] else 0.;di=dominant_id(s);s['gate_joint_steps']+=int(di==-3);s['base_old_steps']+=int(di in {j for j,w in s['old_bank']})
  ref=refs_for(allps,cps,q);s['mix_w']=fixedshare(prew,allps,y);s['work']+=10+6+2*len(allps)+len(ds)
  n=len(s['bank'])
  if k in ('grow','noprune'):
   s['rows']=(s['rows']+[[v,y,h,z,ref]])[-48:]
   if s['pending'] is not None:new_gate(s,ref,h,z,u,cb,y,mode=='new')
   elif len(s['old_bank'])+len(known(s))<7 and len(s['rows'])==48 and s['tick']%16==0:proposal(s)
  probe=0.
  if s['sleep_enabled'] and len(s['bank'])==n:probe=dormancy(s,h,z,u,cb,y,ds,q,q0,qc,qjoint,allps,prew,mode=='wake')
  update_cue(s,cb,y,cps,sw)
  w=s['mix_w'];s['active']=max(range(len(w)),key=lambda j:(w[j],-j));s['switches']+=int(old!=s['active'])
  ids=[j for j,b in s['old_bank']+known(s)];assert len(ids)==len(set(ids)) and len(ids)<=7 and sum(j<6 for j in ids)<=4 and sum(j>=6 for j in ids)<=3
  assert len(w)==len(s['old_bank'])+1+nlocal(s)+int(bool(s['bank'])) and abs(sum(w)-1)<1e-10
  return probe
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 if 's39' not in d:
  prior=t38.env;t38.env=env
  try:return t38.rollout(d,i,seed,n,kind,cut,mirror,change)
  finally:t38.env=prior
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s39
 s['rows']=[];s['pending']=None;s['active']=0;reset_weights(s);s['sleep_stats']={}
 for ar in s['archive']:ar['proof']=None
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s['aborts']);E0=len(s['eligible_age']);D0=s['decision_divergence'];C0=s['ctx_mass'];M0=s['main_mass'];R0=s['c_route_mass'];EP0=s['proof_endpoints'].copy();LA0=s['local_action_sigmoids'];LS0=s['local_selected_sigmoids'];JA0=s['joint_action_sigmoids'];JS0=s['joint_selected_sigmoids'];LW0=s['local_wake_sigmoids'];WT0=s['wake_temp_steps'];WD0=s['wake_decision_divergence'];OA0=s['old_action_apps'];OS0=s['old_selected_apps'];S0=len(s['sleeps']);W0=len(s['wakes']);AP0=s['wake_probe_calls'];RA0=s['raw_action_apps'];RS0=s['raw_selected_apps'];TC0=len(s['topology_cancels']);AB0=s['ablation_apps'];AS0=s['ablation_sigmoids'];GJ0=s['gate_joint_steps'];BO0=s['base_old_steps'];SL0=s['sleep_looks'];GM0=s['gate_joint_mass'];out=[];probe=0.;wake_cpu=0.;tm=time.process_time()
 (c,v,y,r),cuts,phase=env(i,seed,n,kind);eval_target=targetpair(i) if kind=='returnworld' else None
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709,3503,5101,6307):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s39
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  kid=dominant_id(s);j0=max(range(len(s['mix_w'])),key=lambda j:(s['mix_w'][j],-j))
  rv=revive(s);mode='wake' if rv is not None else 'new' if can_mix(s) else None
  nlinks=len(s['old_bank'])+nlocal(s)+len(s['bank'])+3+int(s['pending'] is not None)+int(rv is not None)
  j_alt=None
  if mode:
   kid=-1;tp=time.process_time();copy=Agent.restore(ag.state())
   if mode in ('wake','early'):
    for ar in copy.s39['archive']:
     if ar['proof'] is not None:ar['proof']['eligible']=False
   if copy.s39['pending'] is not None:copy.s39['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:
   if mode in ('wake','early'):
    s['wake_decision_divergence']+=int(j_alt!=j)
   else:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);wake_cpu+=ag.update39(f,Y[j]);rv2=revive(s);unscored=int(eval_target is not None and any(a['id']==eval_target and a['w']>0 for a in s['archive']) and (rv2 is None or rv2['id']!=eval_target));out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks,len(s['archive']),len(s['archive'])-int(rv2 is not None),unscored,{None:0,'new':1,'wake':2,'early':3}[mode],-1 if j_alt is None else j_alt^int(mirror),j0])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state()
 assert s['old_bank']==d['s39']['old_bank']
 assert ag.model25==d['model25'] and ag.s28==d['s28'] and getattr(ag,'s31',None)==d.get('s31') and getattr(ag,'s32',None)==d.get('s32') and getattr(ag,'s33',None)==d.get('s33') and getattr(ag,'s34',None)==d.get('s34') and getattr(ag,'s35',None)==d.get('s35') and getattr(ag,'s36',None)==d.get('s36') and getattr(ag,'s37',None)==d.get('s37') and getattr(ag,'s38',None)==d.get('s38')
 # 8 count scalars +2 amplitude +1 sign posterior +3 cue weights =14, plus fixed config hyperparameters separately.
 params=14+6+len(s['old_bank'])+len(s['bank'])+len(s['archive'])+len(s['mix_w'])
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()),work=(s['work']-W)/n,params=params,bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T+s['wake_temp_steps']-WT0,new_temp_steps=s['temporary_steps']-T,aborts=len(s['aborts'])-A0,eligible_count=len(s['eligible_age'])-E0,decision_divergences=s['decision_divergence']-D0+s['wake_decision_divergence']-WD0,new_decision_divergences=s['decision_divergence']-D0,probe_cpu=probe,ctx_mass=(s['ctx_mass']-C0)/n,main_mass=(s['main_mass']-M0)/n,c_route_mass=(s['c_route_mass']-R0)/n,residual_mass=(s['c_route_mass']-R0)/n,cue_state_scalars=14,mixture_weights=len(s['mix_w']),proof_endpoints={k:v-EP0[k] for k,v in s['proof_endpoints'].items()},max_pending_n=s['max_pending_n'],birth_ages=[r[-1] for r in s['births'][B:]],sleeps=len(s['sleeps'])-S0,wakes=len(s['wakes'])-W0,archived=len(s['archive']),mean_archived=float(A[:,7].mean()),mean_fully_dormant=float(A[:,8].mean()),local_action_sigmoids=s['local_action_sigmoids']-LA0,local_selected_sigmoids=s['local_selected_sigmoids']-LS0,joint_action_sigmoids=s['joint_action_sigmoids']-JA0,joint_selected_sigmoids=s['joint_selected_sigmoids']-JS0,local_wake_sigmoids=s['local_wake_sigmoids']-LW0,early_temp_steps=0,early_decision_divergences=0,early_starts=0,max_early_run=0,wake_temp_steps=s['wake_temp_steps']-WT0,wake_decision_divergences=s['wake_decision_divergence']-WD0,old_action_apps=s['old_action_apps']-OA0,old_selected_apps=s['old_selected_apps']-OS0,active_bank=len(s['bank']),total_known=len(known(s)),wake_probe_calls=s['wake_probe_calls']-AP0,wake_probe_cpu=wake_cpu,raw_action_apps=s['raw_action_apps']-RA0,raw_selected_apps=s['raw_selected_apps']-RS0,topology_cancels=len(s['topology_cancels'])-TC0,ablation_apps=s['ablation_apps']-AB0,ablation_sigmoids=s['ablation_sigmoids']-AS0,gate_joint_steps=s['gate_joint_steps']-GJ0,base_old_steps=s['base_old_steps']-BO0,sleep_looks=s['sleep_looks']-SL0,gate_joint_mass=(s['gate_joint_mass']-GM0)/n)
 streak=best=0
 for val in A[:,10]:
  streak=streak+1 if val==3 else 0;best=max(best,streak)
 scores['max_early_run_current']=best
 scores['cpu_without_decision_probe']=scores['cpu']-probe
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores
def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92901001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92901001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction','cueflip')):
  _,_,z=rollout(p0,i,92902001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92910001),('audit',92920001)]:
  scores[phase]={}
  for arm,d in states.items():
   scores[phase][arm]={}
   for j,kind in enumerate(CONDS):
    n=2048 if kind=='mix' else 1024;seed=b+i+100*j;st,A,z=rollout(d,i,seed,n,kind)
    if arm=='grow' and kind=='mix':
     for args in [dict(cut=True),dict(mirror=True),dict(change=A[:,0])]:
      st2,B,_=rollout(d,i,seed,n,kind,**args);assert np.array_equal(A,B)
      if not args.get('mirror'):assert st==st2
    scores[phase][arm][kind]=z
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T38'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31') and g.get('s32')==orig.get('s32') and g.get('s33')==orig.get('s33') and g.get('s34')==orig.get('s34') and g.get('s35')==orig.get('s35') and g.get('s36')==orig.get('s36') and g.get('s37')==orig.get('s37') and g.get('s38')==orig.get('s38')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 # Separate additive training, independent heldout, weights not carried to candidate.
 addstates={};addtrain={};addtest={};target=targetpair(i)
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92908001+i,3072,'additive');addstates[arm]=st;addtrain[arm]=z
 for phase,b in [('main',92913001),('audit',92923001)]:
  addtest[phase]={}
  for arm,st in addstates.items():
   _,_,z=rollout(st,i,b+i,2048,'additive');addtest[phase][arm]=z
 addg=addstates['grow']['s39'];add_target=target_present(addstates['grow'],target);add_active_target=target_present(addstates['grow'],target,True)
 add_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(addg['bank'],addg['routes']))
 # Separate weak additive copies (no inheritance from strong or main branches).
 weakstates={};weaktrain={};weaktest={}
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92908101+i,3072,'weakadditive');weakstates[arm]=st;weaktrain[arm]=z
 for phase,b in [('main',92913101),('audit',92923101)]:
  weaktest[phase]={}
  for arm,st in weakstates.items():
   _,_,z=rollout(st,i,b+i,2048,'weakadditive');weaktest[phase][arm]=z
 wg=weakstates['grow']['s39'];weak_target=target_present(weakstates['grow'],target);weak_active_target=target_present(weakstates['grow'],target,True)
 weak_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(wg['bank'],wg['routes']))
 # Continuous separate return/recovery path; no scripted prebirth.
 retmodels={};rettest={}
 for arm in ARMS:
  st,A,z=rollout(init(i,arm),i,92909001+i,8192,'returnworld');retmodels[arm]=st
  z.update(learn_water=float(A[:3072,2].mean()),absence_water=float(A[3072:5120,2].mean()),return_water=float(A[5120:,2].mean()),first128_water=float(A[5120:5248,2].mean()))
  if arm=='grow':
   zz=st['s39'];ss=[e for e in zz['sleeps'] if 3072<e[0]<=5120 and e[1]==target and e[2]>0]
   ww=[e for e in zz['wakes'] if 5120<e[0]<=8192 and e[1]==target and e[2]>0]
   born=[e for e in zz['births'] if e[0]<=3072 and e[1]==target and e[2]>0]
   matched=[(a,b,c) for a in born for b in ss for c in ww if a[2]==b[2]==c[2] and a[5]==b[3]==c[3] and A[5119,9]==1 and not any(b[0]<w[0]<=5120 and w[1:4]==b[1:4] for w in zz['wakes'])]
   z.update(target_dormant=bool(born and ss and A[5119,9]==1),target_woke=bool(matched),sleep_latency=min([e[0]-3072 for e in ss],default=None),wake_latency=min([c[0]-5120 for _,_,c in matched],default=None),sleep_events=zz['sleeps'],wake_events=zz['wakes'],birth_events=zz['births'])
  rettest[arm]=z
 save_state(P/f'return_bank{k}.json.gz',dict(models=retmodels))
 save_state(P/f'weak_bank{k}.json.gz',dict(models=weakstates))
 save_state(P/f'additive_bank{k}.json.gz',dict(models=addstates))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s39']['bank']),train_ids=known(g['s39']),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,train_routes=g['s39']['routes'],addtrain=addtrain,addtest=addtest,add_target=add_target,add_c_target=add_c_target,add_bank=addg['bank'],add_routes=addg['routes'],target=target,weaktrain=weaktrain,weaktest=weaktest,weak_target=weak_target,weak_c_target=weak_c_target,weak_bank=wg['bank'],weak_routes=wg['routes'],add_active_target=add_active_target,weak_active_target=weak_active_target,returntest=rettest)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,context=float((g['ctxaction']-M['ctxbase']['ctxaction']).mean())>=-.02,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  add={k:float(np.mean([r['addtest'][phase][k]['water'] for r in rows])) for k in ARMS}
  addbrier={k:float(np.mean([r['addtest'][phase][k]['brier'] for r in rows])) for k in ARMS}
  checks.update(additive_nogrowth=add['grow']-add['nogrowbase']>=.03,additive_dense=add['grow']-max(add['dense'],add['densecue'])>=-.015)
  weak={k:float(np.mean([r['weaktest'][phase][k]['water'] for r in rows])) for k in ARMS}
  weakbrier={k:float(np.mean([r['weaktest'][phase][k]['brier'] for r in rows])) for k in ARMS}
  checks.update(weak_nogrowth=weak['grow']-weak['nogrowbase']>=.01)
  res[phase]=dict(weak=weak,weak_brier=weakbrier,additive=add,additive_brier=addbrier,checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 match='noprune'
 returns={k:float(np.mean([r['returntest'][k]['return_water'] for r in rows])) for k in ARMS}
 checks=dict(return_dormant=sum(r['returntest']['grow']['target_dormant'] for r in rows)>=4,return_woke=sum(r['returntest']['grow']['target_woke'] for r in rows)>=4,return_reward=returns['grow']-returns[match]>=-.01,weak_target=sum(r['weak_target'] for r in rows)>=4,additive_target=sum(r['add_target'] for r in rows)>=6,noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias','ctxaction','cueflip')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res,return_rewards=returns,return_match=match,return_first128={k:float(np.mean([r['returntest'][k]['first128_water'] for r in rows])) for k in ARMS})
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(6,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T38'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
