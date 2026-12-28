import t35 as t35
import t34 as t34
import t33 as t33
import t32 as t32,t31 as t31,t28 as p,t27 as a,t25 as t
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T36';ENV35=t35.env
ARMS=('grow','t35retrain','t34retrain','noprune','parent','fixedsignedctx','dense','densecue','nogrowbase','ctxbase')
CONDS=t35.CONDS
NEW=('grow','noprune','nogrowbase')
CONFIGS={'A':32,'B':64};CHOSEN='A'
prod=t35.prod;loglik=t35.loglik;typ=t35.typ;targetpair=t35.targetpair
fixedshare=t35.fixedshare;cue=t35.cue;update_cue=t35.update_cue
env=ENV35
def known(s):return s['bank']+[[a['id'],a['w']] for a in s['archive']]
def target_present(d,j,active=False):
 s=d.get('s36',d.get('s35',d.get('s34',d.get('s33',d.get('s32',d['s28'])))))
 b=s['bank'] if active or 'archive' not in s else known(s)
 return any(k==j and w>0 for k,w in b)
def init(i,arm,config=None):
 assert (BASE/'T35'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 if arm=='t35retrain':return t35.init(i,'grow')
 if arm=='t34retrain':return t34.init(i,'grow')
 if arm not in NEW:return t35.init(i,arm)
 d=t34.init(i,'grow');s=d.pop('s34');old=s['bank'];s['old_bank']=old;s['bank']=[];s['routes']=[];s['base_w']=[1/(len(old)+1)]*(len(old)+1);s['mix_w']=[1.];s['active']=0;s['kind']=arm
 s.update(wake_min=CONFIGS[CHOSEN if config is None else config],sleep_enabled=(arm=='grow'),archive=[],sleeps=[],wakes=[],sleep_stats={},sleep_attempts=0,wake_attempts=0,wake_probe_calls=0,topology_cancels=[],max_archive=0,raw_action_apps=0,raw_selected_apps=0,old_action_apps=0,old_selected_apps=0,wake_temp_steps=0,wake_decision_divergence=0)
 d['s36']=s;return d
def reset_weights(s):
 s['base_w']=[1/(len(s['old_bank'])+1)]*(len(s['old_bank'])+1);s['mix_w']=[1/(len(s['bank'])+1)]*(len(s['bank'])+1)
def can_mix(s):return s['kind'] in ('grow','noprune') and s['pending'] is not None and s['pending']['eligible']
def revive(s):
 v=[a for a in s['archive'] if a['proof'] is not None and a['proof'].get('eligible',False)]
 return max(v,key=lambda a:(t34.proof_loge(a['proof']),-a['id'])) if v else None
def previsible(s,v,temporary=True):
 cb=int(v[2]>0);assert v[2] in (-1,1)
 qc,cps,sw=cue(s,cb);u=prod(v);h=x.dot(s['base'],v)
 oldps=t31.shared_probs(h,u,s['old_bank']);q0=sum(w*b for w,b in zip(s['base_w'],oldps+[qc]));z=t33.logistic(q0)
 ps=[x.sigmoid(z+u[j]*w) for j,w in s['bank']];q=sum(w*b for w,b in zip(s['mix_w'],ps+[q0]))
 a=revive(s) if temporary else None;pend=s['pending'] if temporary and can_mix(s) else None
 if a is not None:out=.75*q+.25*x.sigmoid(z+u[a['id']]*a['w']);mode='wake'
 elif pend is not None:out=.75*q+.25*x.sigmoid(z+u[pend['id']]*pend['w']);mode='new'
 else:out=q;mode=None
 return out,cb,qc,cps,sw,u,oldps,q0,z,ps,q,mode
def refs_for(oldps,cps,qc,q0,ps,q):return oldps+cps+[qc,q0]+ps+[q]
def proposal(s):
 A=np.asarray([r[0] for r in s['rows']]);Y=np.asarray([r[1] for r in s['rows']]);U=np.asarray([prod(v.tolist()) for v in A]);Z=np.asarray([r[2] for r in s['rows']]);R=np.asarray([r[3] for r in s['rows']]);ref=float(np.mean((R-Y[:,None])**2,axis=0).min())
 W=np.zeros(9)
 for _ in range(10):
  Q=t.sig(Z[:,None]+U*W);dw=(np.sum((Q-Y[:,None])*U,axis=0)+2*W)/(np.sum(Q*(1-Q)*U*U,axis=0)+2);W-=dw
  if np.max(np.abs(dw))<1e-8:break
 loss=np.mean((t.sig(Z[:,None]+U*W)-Y[:,None])**2,axis=0)
 full=s['old_bank']+known(s);ids={j for j,w in full}
 cand=[(ref-float(loss[j]),j,float(w)) for j,w in enumerate(W) if j not in ids and sum(typ(k)==typ(j) for k,b in full)<(4 if typ(j)==0 else 3)]
 if not cand:return
 gain,j,w=max(cand)
 if gain<=.012:return
 s['tries']+=1;p=proof(len(R[0]));p.update(id=j,w=w,route='R',eligible=False);s['pending']=p
def proof(n):
 return dict(n=0,gain_sum=[0.]*n,half_sums={},recent=[],ll=0.,ys=0,ctx=[[0,0],[0,0]],bank_ll=[0.]*n)
def cancel_topology(s):
 if s['pending'] is not None:
  p=s['pending'];s['topology_cancels'].append([s['tick'],p['id'],p['w'],'R',p['n']]);s['pending']=None
 s['rows']=[];s['sleep_stats']={}
 for a in s['archive']:a['proof']=None
def new_gate(s,refs,z,u,cb,y,used):
 p=s['pending'];q=x.sigmoid(z+u[p['id']]*p['w']);s['work']+=1
 if used:s['temporary_steps']+=1
 t34.proof_update(p,refs,q,cb,y);n=p['n'];s['max_pending_n']=max(n,s['max_pending_n'])
 if n%16:return
 le=t34.proof_loge(p);gain=min(p['gain_sum'])/n;p['eligible']=bool(le>=math.log(8) and gain>.01)
 if p['eligible']:s['eligible_age'].append(n)
 if n in (96,192,384):
  s['proof_endpoints'][str(n)]+=1;ok,le,gain=t34.endpoint_ok(p,s['tries']);rec=[s['tick'],p['id'],p['w'],le,gain,'R',n]
  if ok:
   assert p['id'] not in {j for j,w in s['old_bank']+known(s)}
   w=[.85*b for b in s['mix_w']];w.insert(len(s['bank']),.15);s['mix_w']=w;s['bank'].append([p['id'],p['w']]);s['routes'].append('R');s['births'].append(rec)
   s['pending']=None;cancel_topology(s);return
  if n==384:s['rejects'].append(rec);s['pending']=None;return
 if n>=64 and le<-6. and float(np.mean(np.asarray(p['recent']),axis=0).min())<-.015:
  s['aborts'].append([s['tick'],p['id'],p['w'],n,le,gain,'R']);s['pending']=None
def dormancy(s,z,u,cb,y,ps,q,q0,qc,prew,used):
 tp=time.process_time();refs=[q,q0,qc]
 for k,a in enumerate(s['archive']):
  p=a['proof']
  if p is None:
   s['wake_attempts']+=1;p=proof(len(refs));p.update(attempt=s['wake_attempts'],blend_sum=0.,eligible=False);a['proof']=p
  qa=x.sigmoid(z+u[a['id']]*a['w']);s['wake_probe_calls']+=1;t34.proof_update(p,refs,qa,cb,y)
  p['blend_sum']+=(q-y)**2-(.75*q+.25*qa-y)**2
  n=p['n']
  if n%16:continue
  le=t34.proof_loge(p);gain=min(p['gain_sum'])/n;p['eligible']=bool(n>=s['wake_min'] and le>=math.log(8) and gain>.01)
  if n in (96,192,384):
   ok,le,gain=t34.endpoint_ok(p,p['attempt'])
   if ok and p['blend_sum']/n>.001:
    w=[.85*b for b in s['mix_w']];w.insert(len(s['bank']),.15);s['mix_w']=w
    s['bank'].append([a['id'],a['w']]);s['routes'].append('R');s['wakes'].append([s['tick'],a['id'],a['w'],'R',n,le,gain,p['blend_sum']/n]);s['archive'].pop(k);cancel_topology(s);return time.process_time()-tp
   if n==384:a['proof']=None;continue
  if n>=64 and le<-6. and float(np.mean(np.asarray(p['recent']),axis=0).min())<-.015:a['proof']=None
 probe_cpu=time.process_time()-tp
 ok=[]
 for k,(j,w) in enumerate(s['bank']):
  wt=prew[k];qm=(q-wt*ps[k])/(1-wt);r=2*abs(qm-q);hv=(qm-y)**2-(q-y)**2;st=s['sleep_stats'].setdefault(str(j),[0,0.,0.,0.])
  st[0]+=1;st[1]+=hv;st[2]+=r*r;st[3]+=wt
  if st[0]<192:continue
  s['sleep_attempts']+=1;n=st[0];log_inv=math.log(20*s['sleep_attempts']*(s['sleep_attempts']+1)*4)
  ub=min((st[1]+lam*st[2]/8+log_inv/lam)/n for lam in (10.,40.,160.,640.));mass=st[3]/n
  if ub<.005 and mass<.15 and wt<.20:ok.append((ub,k,mass))
  s['sleep_stats'][str(j)]=[0,0.,0.,0.]
 if ok:
  ub,k,mass=min(ok);j,w=s['bank'].pop(k);s['routes'].pop(k);s['mix_w'].pop(k);Z=sum(s['mix_w']);s['mix_w']=[b/Z for b in s['mix_w']]
  s['archive'].append(dict(id=j,w=w,route='R',sleep_tick=s['tick'],proof=None));s['sleeps'].append([s['tick'],j,w,'R',ub,mass]);s['max_archive']=max(s['max_archive'],len(s['archive']));cancel_topology(s)
 return probe_cpu
class Agent(t35.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s36'):
   s=self.s36;s['raw_action_apps']+=len(s['bank'])+int(revive(s) is not None or can_mix(s));s['old_action_apps']+=len(s['old_bank'])
   q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);return previsible(s,v,True)[0],f,z
  return super().score(j,w,c)
 def update36(self,v,y):
  s=self.s36;s['tick']+=1;k=s['kind'];out,cb,qc,cps,sw,u,oldps,q0,z,ps,q,mode=previsible(s,v,True)
  s['raw_selected_apps']+=len(s['bank'])+int(s['pending'] is not None)+int(mode=='wake')+int(mode=='new') # actual extra selected previsible temp evaluation
  s['old_selected_apps']+=len(s['old_bank'])
  if mode=='wake':s['wake_temp_steps']+=1
  prew=s['mix_w'][:];old=s['active'];bw=s['base_w']
  s['ctx_mass']+=prew[-1]*bw[-1];s['main_mass']+=sum(w for w,(j,_) in zip(prew,s['bank']) if typ(j));s['c_route_mass']+=1-prew[-1]
  ref=refs_for(oldps,cps,qc,q0,ps,q);s['base_w']=fixedshare(bw,oldps+[qc],y);s['mix_w']=fixedshare(prew,ps+[q0],y);s['work']+=10+6+len(oldps)*2+len(ps)*2
  n=len(s['bank'])
  if k in ('grow','noprune'):
   s['rows']=(s['rows']+[[v,y,z,ref]])[-48:]
   if s['pending'] is not None:new_gate(s,ref,z,u,cb,y,mode=='new')
   elif len(s['old_bank'])+len(known(s))<7 and len(s['rows'])==48 and s['tick']%16==0:proposal(s)
  probe=0.
  if s['sleep_enabled'] and len(s['bank'])==n:probe=dormancy(s,z,u,cb,y,ps,q,q0,qc,prew,mode=='wake')
  update_cue(s,cb,y,cps,sw)
  w=s['mix_w'];s['active']=max(range(len(w)),key=lambda j:(w[j],-j));s['switches']+=int(old!=s['active'])
  ids=[j for j,b in s['old_bank']+known(s)];assert len(ids)==len(set(ids)) and len(ids)<=7 and sum(j<6 for j in ids)<=4 and sum(j>=6 for j in ids)<=3
  return probe
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 if 's36' not in d:
  prior=t35.env;t35.env=env
  try:return t35.rollout(d,i,seed,n,kind,cut,mirror,change)
  finally:t35.env=prior
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s36
 s['rows']=[];s['pending']=None;s['active']=0;reset_weights(s);s['sleep_stats']={}
 for ar in s['archive']:ar['proof']=None
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s['aborts']);E0=len(s['eligible_age']);D0=s['decision_divergence'];C0=s['ctx_mass'];M0=s['main_mass'];R0=s['c_route_mass'];EP0=s['proof_endpoints'].copy();WT0=s['wake_temp_steps'];WD0=s['wake_decision_divergence'];OA0=s['old_action_apps'];OS0=s['old_selected_apps'];S0=len(s['sleeps']);W0=len(s['wakes']);AP0=s['wake_probe_calls'];RA0=s['raw_action_apps'];RS0=s['raw_selected_apps'];TC0=len(s['topology_cancels']);out=[];probe=0.;wake_cpu=0.;tm=time.process_time()
 (c,v,y,r),cuts,phase=env(i,seed,n,kind);eval_target=targetpair(i) if kind=='returnworld' else None
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709,3503,5101,6307):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s36
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active']
  if j0>=len(s['bank']):
   ib=max(range(len(s['base_w'])),key=lambda j:(s['base_w'][j],-j));kid=s['old_bank'][ib][0] if ib<len(s['old_bank']) else -2
  else:kid=s['bank'][j0][0]
  rv=revive(s);mode='wake' if rv is not None else 'new' if can_mix(s) else None
  nlinks=len(s['old_bank'])+len(s['bank'])+3+int(s['pending'] is not None)+int(rv is not None)
  j_alt=None
  if mode:
   kid=-1;tp=time.process_time();copy=Agent.restore(deepcopy(ag.state()))
   if mode=='wake':
    for ar in copy.s36['archive']:
     if ar['proof'] is not None:ar['proof']['eligible']=False
   if copy.s36['pending'] is not None:copy.s36['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:
   if mode=='wake':s['wake_decision_divergence']+=int(j_alt!=j)
   else:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);wake_cpu+=ag.update36(f,Y[j]);rv2=revive(s);unscored=int(eval_target is not None and any(a['id']==eval_target and a['w']>0 for a in s['archive']) and (rv2 is None or rv2['id']!=eval_target));out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks,len(s['archive']),len(s['archive'])-int(rv2 is not None),unscored])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state()
 assert s['old_bank']==d['s36']['old_bank']
 assert ag.model25==d['model25'] and ag.s28==d['s28'] and getattr(ag,'s31',None)==d.get('s31') and getattr(ag,'s32',None)==d.get('s32') and getattr(ag,'s33',None)==d.get('s33') and getattr(ag,'s34',None)==d.get('s34') and getattr(ag,'s35',None)==d.get('s35')
 # 8 count scalars +2 amplitude +1 sign posterior +3 cue weights =14, plus fixed config hyperparameters separately.
 params=14+6+len(s['old_bank'])+len(s['base_w'])+len(s['bank'])+len(s['archive'])+len(s['mix_w'])
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()),work=(s['work']-W)/n,params=params,bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T+s['wake_temp_steps']-WT0,new_temp_steps=s['temporary_steps']-T,aborts=len(s['aborts'])-A0,eligible_count=len(s['eligible_age'])-E0,decision_divergences=s['decision_divergence']-D0+s['wake_decision_divergence']-WD0,new_decision_divergences=s['decision_divergence']-D0,probe_cpu=probe,ctx_mass=(s['ctx_mass']-C0)/n,main_mass=(s['main_mass']-M0)/n,c_route_mass=(s['c_route_mass']-R0)/n,residual_mass=(s['c_route_mass']-R0)/n,cue_state_scalars=14,mixture_weights=len(s['mix_w']),proof_endpoints={k:v-EP0[k] for k,v in s['proof_endpoints'].items()},max_pending_n=s['max_pending_n'],birth_ages=[r[-1] for r in s['births'][B:]],sleeps=len(s['sleeps'])-S0,wakes=len(s['wakes'])-W0,archived=len(s['archive']),mean_archived=float(A[:,7].mean()),mean_fully_dormant=float(A[:,8].mean()),wake_temp_steps=s['wake_temp_steps']-WT0,wake_decision_divergences=s['wake_decision_divergence']-WD0,old_action_apps=s['old_action_apps']-OA0,old_selected_apps=s['old_selected_apps']-OS0,active_bank=len(s['bank']),total_known=len(known(s)),wake_probe_calls=s['wake_probe_calls']-AP0,wake_probe_cpu=wake_cpu,raw_action_apps=s['raw_action_apps']-RA0,raw_selected_apps=s['raw_selected_apps']-RS0,topology_cancels=len(s['topology_cancels'])-TC0)
 scores['cpu_without_decision_probe']=scores['cpu']-probe
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores
def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92751001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92751001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction','cueflip')):
  _,_,z=rollout(p0,i,92752001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92760001),('audit',92770001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T35'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31') and g.get('s32')==orig.get('s32') and g.get('s33')==orig.get('s33') and g.get('s34')==orig.get('s34') and g.get('s35')==orig.get('s35')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 # Separate additive training, independent heldout, weights not carried to candidate.
 addstates={};addtrain={};addtest={};target=targetpair(i)
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92758001+i,3072,'additive');addstates[arm]=st;addtrain[arm]=z
 for phase,b in [('main',92763001),('audit',92773001)]:
  addtest[phase]={}
  for arm,st in addstates.items():
   _,_,z=rollout(st,i,b+i,2048,'additive');addtest[phase][arm]=z
 addg=addstates['grow']['s36'];add_target=target_present(addstates['grow'],target);add_active_target=target_present(addstates['grow'],target,True)
 add_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(addg['bank'],addg['routes']))
 # Separate weak additive copies (no inheritance from strong or main branches).
 weakstates={};weaktrain={};weaktest={}
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92758101+i,3072,'weakadditive');weakstates[arm]=st;weaktrain[arm]=z
 for phase,b in [('main',92763101),('audit',92773101)]:
  weaktest[phase]={}
  for arm,st in weakstates.items():
   _,_,z=rollout(st,i,b+i,2048,'weakadditive');weaktest[phase][arm]=z
 wg=weakstates['grow']['s36'];weak_target=target_present(weakstates['grow'],target);weak_active_target=target_present(weakstates['grow'],target,True)
 weak_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(wg['bank'],wg['routes']))
 # Continuous separate return/recovery path; no scripted prebirth.
 retmodels={};rettest={}
 for arm in ARMS:
  st,A,z=rollout(init(i,arm),i,92759001+i,8192,'returnworld');retmodels[arm]=st
  z.update(learn_water=float(A[:3072,2].mean()),absence_water=float(A[3072:5120,2].mean()),return_water=float(A[5120:,2].mean()))
  if arm=='grow':
   zz=st['s36'];ss=[e for e in zz['sleeps'] if 3072<e[0]<=5120 and e[1]==target and e[2]>0]
   ww=[e for e in zz['wakes'] if 5120<e[0]<=8192 and e[1]==target and e[2]>0]
   born=[e for e in zz['births'] if e[0]<=3072 and e[1]==target and e[2]>0]
   matched=[(a,b,c) for a in born for b in ss for c in ww if a[2]==b[2]==c[2] and a[5]==b[3]==c[3] and A[5119,9]==1 and not any(b[0]<w[0]<=5120 and w[1:4]==b[1:4] for w in zz['wakes'])]
   z.update(target_dormant=bool(born and ss and A[5119,9]==1),target_woke=bool(matched),sleep_latency=min([e[0]-3072 for e in ss],default=None),wake_latency=min([c[0]-5120 for _,_,c in matched],default=None),sleep_events=zz['sleeps'],wake_events=zz['wakes'],birth_events=zz['births'])
  rettest[arm]=z
 save_state(P/f'return_bank{k}.json.gz',dict(models=retmodels))
 save_state(P/f'weak_bank{k}.json.gz',dict(models=weakstates))
 save_state(P/f'additive_bank{k}.json.gz',dict(models=addstates))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s36']['bank']),train_ids=known(g['s36']),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,train_routes=g['s36']['routes'],addtrain=addtrain,addtest=addtest,add_target=add_target,add_c_target=add_c_target,add_bank=addg['bank'],add_routes=addg['routes'],target=target,weaktrain=weaktrain,weaktest=weaktest,weak_target=weak_target,weak_c_target=weak_c_target,weak_bank=wg['bank'],weak_routes=wg['routes'],add_active_target=add_active_target,weak_active_target=weak_active_target,returntest=rettest)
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
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res,return_rewards=returns,return_match=match)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(6,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T35'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
