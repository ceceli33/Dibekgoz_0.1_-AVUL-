import t34 as t34
import t33 as t33
import t32 as t32,t31 as t31,t28 as p,t27 as a,t25 as t
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T35';ENV34=t34.env
ARMS=('grow','t34retrain','anchoronly','parent','fixedsignedctx','dense','densecue','nogrowctx','ctxbase','ctxdyn')
CONDS=t34.CONDS
NEW=('grow','anchoronly','nogrowctx')
CONFIGS={'A':False,'B':True,'C':False};CHOSEN='A'
prod=t34.prod;loglik=t34.loglik;typ=t34.typ;targetpair=t34.targetpair
fixedshare=t34.fixedshare;cue=t34.cue;update_cue=t34.update_cue;can_mix=t34.can_mix;previsible=t34.previsible
PROBE_ENDPOINTS=(96,192,384)
def env(i,seed,n,kind):
 if kind!='returnworld':return ENV34(i,seed,n,kind)
 assert n==8192,'returnworld continuous 3072/2048/3072'
 (c,v,y,r),_,_=ENV34(i,seed,n,'null')
 rng=np.random.default_rng(np.random.SeedSequence([seed,6471]));cc=np.asarray(c)[:,:,0]
 j,k=pairs[targetpair(i)];V=rng.choice([-1,1],(n,2,3));raw=V[:,:,j-3]*V[:,:,k-3];strength=np.full((n,1),.24);strength[3072:5120]=0
 prob=.5+.18*(2*cc-1)+strength*raw;y=(rng.random((n,2))<prob).astype(int).tolist()
 return (c,V.tolist(),y,r),[0,3072,5120,8192],[1,0,1]
def init(i,arm,config=None):
 assert (BASE/'T34'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 if arm=='t34retrain':return t34.init(i,'grow')
 if arm not in NEW:return t34.init(i,arm)
 d=t34.init(i,'nogrowctx' if arm=='nogrowctx' else 'grow');s=d.pop('s34')
 cfg=CHOSEN if config is None else config;enabled=CONFIGS[cfg] if arm!='anchoronly' else True
 s.update(mode=arm,wake_blend_only=bool(cfg=='C' and arm=='grow'),wake_bounds=[],anchor_enabled=enabled,sleep_enabled=(arm=='grow'),n_old=len(s['bank']),anchor_mass=.75 if enabled else .5,
  archive=[],sleeps=[],wakes=[],sleep_stats={},sleep_attempts=0,wake_attempts=0,wake_probe_calls=0,topology_cancels=[],max_archive=0,raw_action_apps=0,raw_selected_apps=0)
 if enabled:reset_weights(s)
 d['s35']=s;return d
def reset_weights(s):
 n=s['n_old'];m=len(s['bank'])+1
 if s['anchor_enabled']:
  s['mix_w']=[.75/n]*n+[.25/(m-n)]*(m-n);s['anchor_mass']=.75
 else:s['mix_w']=[1/m]*m
def route_update(s,ps,y):
 w=s['mix_w']
 if not s['anchor_enabled']:s['mix_w']=fixedshare(w,ps,y);return
 n=s['n_old'];oldmass=sum(w[:n]);restmass=sum(w[n:])
 qo=sum(a*b for a,b in zip(w[:n],ps[:n]))/oldmass;qr=sum(a*b for a,b in zip(w[n:],ps[n:]))/restmass
 a=fixedshare([s['anchor_mass'],1-s['anchor_mass']],[qo,qr],y,eta=1.,share=.05)[0];s['anchor_mass']=a
 L=[z*(p if y else 1-p)**.5 for z,p in zip(w,ps)];Z=sum(L);m=len(w)
 prior=[a/n]*n+[(1-a)/(m-n)]*(m-n)
 s['mix_w']=[.95*z/Z+.05*b for z,b in zip(L,prior)]
def key(j,w,rt):return f'{j}:{int(w>0)}:{rt}'
def known(s):return s['bank']+ [[a['id'],a['w']] for a in s['archive']]
def target_present(d,j,active=False):
 s=d.get('s35',d.get('s34',d.get('s33',d.get('s32',d['s28']))))
 b=s['bank'] if active or 'archive' not in s else known(s)
 return any(k==j and w>0 for k,w in b)
def propose(s):
 # Candidate duplicate/capacity check includes the archive; fit references remain actual
 # active previsible forecasts. No allocated permanent relationship can be born twice.
 tmp=dict(s);tmp['bank']=known(s);tmp['routes']=s['routes']+[a['route'] for a in s['archive']]
 t34.propose(tmp);p=tmp['pending']
 if p is not None:
  m=len(s['bank'])+5;p['bank_ll']=[0.]*m;p['gain_sum']=[0.]*m
  s['pending']=p;s['tries']=tmp['tries']
def cancel_topology(s):
 if s['pending'] is not None:
  p=s['pending'];s['topology_cancels'].append([s['tick'],p['id'],p['w'],p['route'],p['n']]);s['pending']=None
 s['rows']=[];s['sleep_stats']={}
 for a in s['archive']:a['proof']=None
def new_wake_proof(s,refs):
 s['wake_attempts']+=1;m=len(refs)
 return dict(n=0,gain_sum=[0.]*m,half_sums={},recent=[],ll=0.,ys=0,ctx=[[0,0],[0,0]],bank_ll=[0.]*m,attempt=s['wake_attempts'],blend_sum=0.,blend_r2=0.)
def dormancy(s,refs,h,z,u,cb,y,ps,q,prew):
 # Archive probes use ONLY selected cue/features, never either action's choice
 # scoring or unselected outcome. No raw specialist is in active bank while asleep.
 tp=time.process_time()
 for k,a in enumerate(s['archive']):
  p=a['proof']
  if p is None:p=new_wake_proof(s,refs);a['proof']=p
  qa=x.sigmoid((h if a['route']=='L' else z)+u[a['id']]*a['w']);s['wake_probe_calls']+=1
  t34.proof_update(p,refs,qa,cb,y);qb=.75*q+.25*qa;p['blend_sum']+=(q-y)**2-(qb-y)**2;p['blend_r2']+=(2*abs(qb-q))**2
  n=p['n']
  if n%16:continue
  le=t34.proof_loge(p);gain=min(p['gain_sum'])/n
  if n in PROBE_ENDPOINTS:
   ok,le,gain=t34.endpoint_ok(p,p['attempt'])
   low=max((p['blend_sum']-lam*p['blend_r2']/8-math.log(20*p['attempt']*(p['attempt']+1)*4)/lam)/n for lam in (10.,40.,160.,640.))
   if s['wake_blend_only']:ok=low>.001
   if ok and p['blend_sum']/n>.001:
    w=[.85*b for b in s['mix_w']];w.insert(len(s['bank']),.15);s['mix_w']=w
    s['bank'].append([a['id'],a['w']]);s['routes'].append(a['route'])
    s['wakes'].append([s['tick'],a['id'],a['w'],a['route'],n,le,gain,p['blend_sum']/n]);s['wake_bounds'].append([s['tick'],a['id'],a['w'],n,low])
    s['archive'].pop(k);cancel_topology(s);return time.process_time()-tp
   if n==384:a['proof']=None;continue
  if s['wake_blend_only']:
   upper=min((p['blend_sum']+lam*p['blend_r2']/8+math.log(20*p['attempt']*(p['attempt']+1)*4)/lam)/n for lam in (10.,40.,160.,640.))
   if n>=64 and p['blend_sum']/n<-.01 and upper<0:a['proof']=None
  elif n>=64 and le<-6. and float(np.mean(np.asarray(p['recent']),axis=0).min())<-.015:a['proof']=None
 probe_cpu=time.process_time()-tp
 # Previsible paired removal noninferiority, using exactly actual old mix weights.
 # 192 selected observations, fixed λ bounds with spending across all test windows.
 eligible=[]
 for k in range(s['n_old'],len(ps)):
  j,w=s['bank'][k];rt=s['routes'][k];wt=prew[k];qm=(q-wt*ps[k])/(1-wt)
  r=2*abs(qm-q);hval=(qm-y)**2-(q-y)**2
  kk=key(j,w,rt);stat=s['sleep_stats'].setdefault(kk,[0,0.,0.,0.])
  stat[0]+=1;stat[1]+=hval;stat[2]+=r*r;stat[3]+=wt
  if stat[0]<192:continue
  s['sleep_attempts']+=1;attempt=s['sleep_attempts'];log_inv=math.log(20*attempt*(attempt+1)*4)
  ub=min((stat[1]+lam*stat[2]/8+log_inv/lam)/stat[0] for lam in (10.,40.,160.,640.))
  meanmass=stat[3]/stat[0]
  if ub<.005 and meanmass<.15 and wt<.20:eligible.append((ub,k,meanmass))
  s['sleep_stats'][kk]=[0,0.,0.,0.]
 if eligible:
  ub,k,meanmass=min(eligible);assert k>=s['n_old'];j,w=s['bank'].pop(k);rt=s['routes'].pop(k)
  s['mix_w'].pop(k);Z=sum(s['mix_w']);s['mix_w']=[b/Z for b in s['mix_w']]
  s['archive'].append(dict(id=j,w=w,route=rt,sleep_tick=s['tick'],proof=None))
  s['sleeps'].append([s['tick'],j,w,rt,ub,meanmass]);s['max_archive']=max(s['max_archive'],len(s['archive']))
  cancel_topology(s)
 return probe_cpu
class Agent(t34.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s35'):
   s=self.s35;s['raw_action_apps']+=len(s['bank'])+int(can_mix(s))
   q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);return previsible(s,v,True)[0],f,z
  return super().score(j,w,c)
 def update35(self,v,y):
  s=self.s35;s['tick']+=1;k=s['kind']
  s['raw_selected_apps']+=len(s['bank'])+int(k=='grow' and s['pending'] is not None)
  pr,cb,qc,cps,sw,h,z,u,ps,q=previsible(s,v)
  s['work']+=10 # local cue summary, not total flops
  if k=='ctxdyn':
   s['ctx_mass']+=1.;update_cue(s,cb,y,cps,sw);return
  if k=='densecue':
   s['dense_resid']=[w+.08*((y-pr)*b-.0005*w) for w,b in zip(s['dense_resid'],u)];s['ctx_mass']+=1.;s['work']+=len(u)
   update_cue(s,cb,y,cps,sw);return
  # All references are pre-y and pending-free. q is actual permanent mixture.
  refs=ps+cps+[qc,q];w=s['mix_w'];s['ctx_mass']+=w[-1]
  s['main_mass']+=sum(b for b,(j,_) in zip(w,s['bank']) if typ(j))
  s['c_route_mass']+=sum(b for b,r in zip(w,s['routes']) if r=='C')
  old=s['active'];prew=w[:];route_update(s,ps+[qc],y);s['work']+=6+len(ps)*2
  if k=='grow':
   s['rows']=(s['rows']+[[v,y,h,z,refs]])[-48:]
   if s['pending'] is not None:t34.gate(s,refs,h,z,u,cb,y)
   elif len(known(s))<7 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  probe=0.
  if s['sleep_enabled']:
   if len(s['bank'])!=len(ps):cancel_topology(s)
   else:probe=dormancy(s,refs,h,z,u,cb,y,ps,q,prew)
   assert len(known(s))<=7 and sum(j<6 for j,w in known(s))<=4 and sum(j>=6 for j,w in known(s))<=3
   assert not ({key(j,w,r) for (j,w),r in zip(s['bank'],s['routes'])}&{key(b['id'],b['w'],b['route']) for b in s['archive']})
  update_cue(s,cb,y,cps,sw)
  w=s['mix_w'];s['active']=max(range(len(w)),key=lambda j:(w[j],-j));s['switches']+=int(old!=s['active'])
  return probe
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 if 's35' not in d:
  prior=t34.env;t34.env=env
  try:return t34.rollout(d,i,seed,n,kind,cut,mirror,change)
  finally:t34.env=prior
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s35
 s['rows']=[];s['pending']=None;s['active']=0;reset_weights(s);s['sleep_stats']={}
 for ar in s['archive']:ar['proof']=None
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s['aborts']);E0=len(s['eligible_age']);D0=s['decision_divergence'];C0=s['ctx_mass'];M0=s['main_mass'];R0=s['c_route_mass'];EP0=s['proof_endpoints'].copy();S0=len(s['sleeps']);W0=len(s['wakes']);AP0=s['wake_probe_calls'];RA0=s['raw_action_apps'];RS0=s['raw_selected_apps'];TC0=len(s['topology_cancels']);out=[];probe=0.;wake_cpu=0.;tm=time.process_time()
 (c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709,3503,5101,6307):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s35
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=-2 if j0>=len(s['bank']) or s['kind'] in ('ctxdyn','densecue') else s['bank'][j0][0]
  nlinks=3 if s['kind']=='ctxdyn' else 12 if s['kind']=='densecue' else len(s['bank'])+3+int(s['pending'] is not None)
  j_alt=None
  if can_mix(s):
   kid=-1;tp=time.process_time();copy=Agent.restore(deepcopy(ag.state()));copy.s35['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);wake_cpu+=ag.update35(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks,len(s['archive'])])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state()
 assert s['bank'][:s['n_old']]==d['s35']['bank'][:s['n_old']] and s['routes'][:s['n_old']]==d['s35']['routes'][:s['n_old']]
 assert ag.model25==d['model25'] and ag.s28==d['s28'] and getattr(ag,'s31',None)==d.get('s31') and getattr(ag,'s32',None)==d.get('s32') and getattr(ag,'s33',None)==d.get('s33') and getattr(ag,'s34',None)==d.get('s34')
 # 8 count scalars +2 amplitude +1 sign posterior +3 cue weights =14, plus fixed config hyperparameters separately.
 params=14 if s['kind']=='ctxdyn' else 23 if s['kind']=='densecue' else 14+6+len(s['bank'])+len(s['archive'])+len(s['mix_w'])+int(s['anchor_enabled'])
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()),work=(s['work']-W)/n,params=params,bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T,aborts=len(s['aborts'])-A0,eligible_count=len(s['eligible_age'])-E0,decision_divergences=s['decision_divergence']-D0,probe_cpu=probe,ctx_mass=(s['ctx_mass']-C0)/n,main_mass=(s['main_mass']-M0)/n,c_route_mass=(s['c_route_mass']-R0)/n,cue_state_scalars=14,mixture_weights=len(s['mix_w']),proof_endpoints={k:v-EP0[k] for k,v in s['proof_endpoints'].items()},max_pending_n=s['max_pending_n'],birth_ages=[r[-1] for r in s['births'][B:]],sleeps=len(s['sleeps'])-S0,wakes=len(s['wakes'])-W0,archived=len(s['archive']),mean_archived=float(A[:,7].mean()),active_bank=len(s['bank']),total_known=len(known(s)),wake_probe_calls=s['wake_probe_calls']-AP0,wake_probe_cpu=wake_cpu,raw_action_apps=s['raw_action_apps']-RA0,raw_selected_apps=s['raw_selected_apps']-RS0,topology_cancels=len(s['topology_cancels'])-TC0)
 scores['cpu_without_decision_probe']=scores['cpu']-probe
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores
def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92701001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92701001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction','cueflip')):
  _,_,z=rollout(p0,i,92702001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92710001),('audit',92720001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T34'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31') and g.get('s32')==orig.get('s32') and g.get('s33')==orig.get('s33') and g.get('s34')==orig.get('s34')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 # Separate additive training, independent heldout, weights not carried to candidate.
 addstates={};addtrain={};addtest={};target=targetpair(i)
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92708001+i,3072,'additive');addstates[arm]=st;addtrain[arm]=z
 for phase,b in [('main',92713001),('audit',92723001)]:
  addtest[phase]={}
  for arm,st in addstates.items():
   _,_,z=rollout(st,i,b+i,2048,'additive');addtest[phase][arm]=z
 addg=addstates['grow']['s35'];add_target=target_present(addstates['grow'],target);add_active_target=target_present(addstates['grow'],target,True)
 add_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(addg['bank'],addg['routes']))
 # Separate weak additive copies (no inheritance from strong or main branches).
 weakstates={};weaktrain={};weaktest={}
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92708101+i,3072,'weakadditive');weakstates[arm]=st;weaktrain[arm]=z
 for phase,b in [('main',92713101),('audit',92723101)]:
  weaktest[phase]={}
  for arm,st in weakstates.items():
   _,_,z=rollout(st,i,b+i,2048,'weakadditive');weaktest[phase][arm]=z
 wg=weakstates['grow']['s35'];weak_target=target_present(weakstates['grow'],target);weak_active_target=target_present(weakstates['grow'],target,True)
 weak_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(wg['bank'],wg['routes']))
 # Continuous separate return/recovery path; no scripted prebirth.
 retmodels={};rettest={}
 for arm in ARMS:
  st,A,z=rollout(init(i,arm),i,92709001+i,8192,'returnworld');retmodels[arm]=st
  z.update(learn_water=float(A[:3072,2].mean()),absence_water=float(A[3072:5120,2].mean()),return_water=float(A[5120:,2].mean()))
  if arm=='grow':
   zz=st['s35'];ss=[e for e in zz['sleeps'] if 3072<e[0]<=5120 and e[1]==target and e[2]>0]
   ww=[e for e in zz['wakes'] if 5120<e[0]<=8192 and e[1]==target and e[2]>0]
   born=[e for e in zz['births'] if e[0]<=3072 and e[1]==target and e[2]>0]
   matched=[(a,b,c) for a in born for b in ss for c in ww if a[2]==b[2]==c[2] and a[5]==b[3]==c[3] and not any(b[0]<w[0]<=5120 and w[1:4]==b[1:4] for w in zz['wakes'])]
   z.update(target_dormant=bool(born and ss),target_woke=bool(matched),sleep_latency=min([e[0]-3072 for e in ss],default=None),wake_latency=min([c[0]-5120 for _,_,c in matched],default=None),sleep_events=zz['sleeps'],wake_events=zz['wakes'],birth_events=zz['births'])
  rettest[arm]=z
 save_state(P/f'return_bank{k}.json.gz',dict(models=retmodels))
 save_state(P/f'weak_bank{k}.json.gz',dict(models=weakstates))
 save_state(P/f'additive_bank{k}.json.gz',dict(models=addstates))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s35']['bank']),train_ids=known(g['s35']),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,train_routes=g['s35']['routes'],addtrain=addtrain,addtest=addtest,add_target=add_target,add_c_target=add_c_target,add_bank=addg['bank'],add_routes=addg['routes'],target=target,weaktrain=weaktrain,weaktest=weaktest,weak_target=weak_target,weak_c_target=weak_c_target,weak_bank=wg['bank'],weak_routes=wg['routes'],add_active_target=add_active_target,weak_active_target=weak_active_target,returntest=rettest)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,context=float((g['ctxaction']-M['ctxbase']['ctxaction']).mean())>=-.02,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  add={k:float(np.mean([r['addtest'][phase][k]['water'] for r in rows])) for k in ARMS}
  addbrier={k:float(np.mean([r['addtest'][phase][k]['brier'] for r in rows])) for k in ARMS}
  checks.update(additive_nogrowth=add['grow']-add['nogrowctx']>=.03,additive_dense=add['grow']-max(add['dense'],add['densecue'])>=-.015)
  weak={k:float(np.mean([r['weaktest'][phase][k]['water'] for r in rows])) for k in ARMS}
  weakbrier={k:float(np.mean([r['weaktest'][phase][k]['brier'] for r in rows])) for k in ARMS}
  checks.update(weak_nogrowth=weak['grow']-weak['nogrowctx']>=.01)
  res[phase]=dict(weak=weak,weak_brier=weakbrier,additive=add,additive_brier=addbrier,checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 match='anchoronly' if CONFIGS[CHOSEN] else 't34retrain'
 returns={k:float(np.mean([r['returntest'][k]['return_water'] for r in rows])) for k in ARMS}
 checks=dict(return_dormant=sum(r['returntest']['grow']['target_dormant'] for r in rows)>=4,return_woke=sum(r['returntest']['grow']['target_woke'] for r in rows)>=4,return_reward=returns['grow']-returns[match]>=-.01,weak_target=sum(r['weak_target'] for r in rows)>=4,additive_target=sum(r['add_target'] for r in rows)>=6,noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias','ctxaction','cueflip')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res,return_rewards=returns,return_match=match)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(6,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T34'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
