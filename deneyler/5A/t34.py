import t33 as t33
import t32 as t32,t31 as t31,t28 as p,t27 as a,t25 as t
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T34';ENV33=t33.env
ARMS=('grow','t33fixed')+tuple(k for k in t33.ARMS if k!='grow')
CONDS=t33.CONDS
NEW=t33.NEW
# Fixed T33 context algorithm B retained; only clear-harm early abort varies in dev.
CONFIGS={'A':(-6.,-.015),'B':(-10.,-.025)}
CHOSEN='A'
prod=t33.prod;loglik=t33.loglik;typ=t33.typ
targetpair=t33.targetpair
def env(i,seed,n,kind):
 if kind not in ('weak','weakadditive'):return ENV33(i,seed,n,kind)
 (c,v,y,r),cuts,phase=ENV33(i,seed,n,'null')
 rng=np.random.default_rng(np.random.SeedSequence([seed,5471]))
 cc=np.array(c)[:,:,0];j,k=pairs[targetpair(i)];V=rng.choice([-1,1],(n,2,3));v=V.tolist()
 prob=.5+.18*(2*cc-1)+.12*V[:,:,j-3]*V[:,:,k-3]
 assert (prob>=0).all() and (prob<=1).all()
 y=(rng.random((n,2))<prob).astype(int).tolist()
 return (c,v,y,r),cuts,phase
logistic=t33.logistic
fixedshare=t33.fixedshare
cue=t33.cue
update_cue=t33.update_cue
shared_bank_preds=t33.shared_bank_preds
can_mix=t33.can_mix
previsible=t33.previsible
def init(i,arm,config=None):
 assert (BASE/'T33'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 if arm=='t33fixed':return t33.init(i,'grow')
 if arm not in NEW:return t33.init(i,arm)
 d=t33.init(i,arm);s=d.pop('s33');s['proof_config']=list(CONFIGS[CHOSEN if config is None else config])
 s['proof_endpoints']={str(n):0 for n in (96,192,384)};s['max_pending_n']=0
 d['s34']=s;return d
def propose(s):
 t33.propose(s)
 if s['pending'] is None:return
 pend=s['pending'];m=len(pend['bank_ll'])
 assert not pend.pop('gains')
 pend.update(n=0,gain_sum=[0.]*m,half_sums={},recent=[])
def proof_loge(p):
 ll0=t31.ll_mle(p['n'],p['ys'])
 llctx=sum(t31.ll_mle(N,Y) for Y,N in p['ctx'])
 return p['ll']-max([ll0,llctx,*p['bank_ll']])
def proof_update(p,refs,q,cb,y):
 assert len(p['bank_ll'])==len(refs)
 g=[(b-y)**2-(q-y)**2 for b in refs]
 p['n']+=1;n=p['n'];p['gain_sum']=[a+b for a,b in zip(p['gain_sum'],g)]
 p['recent']=(p['recent']+[g])[-32:]
 if n in (48,96,192):p['half_sums'][str(n)]=p['gain_sum'][:]
 p['ll']+=loglik(y,q);p['ys']+=y
 p['bank_ll']=[ll+loglik(y,b) for ll,b in zip(p['bank_ll'],refs)];p['ctx'][cb][0]+=y;p['ctx'][cb][1]+=1
def endpoint_ok(p,tries):
 n=p['n'];h=p['half_sums'][str(n//2)];second=[a-b for a,b in zip(p['gain_sum'],h)];gain=min(p['gain_sum'])/n
 le=proof_loge(p)
 # Under a covered true previsible null, exp(loge_t) <= LR_t at every t.
 # Ville bounds any-time permanent threshold; no alpha re-use on refit.
 return bool(le>=math.log(20*tries*(tries+1)) and gain>.006 and min(min(h),min(second))>0),le,gain
def gate(s,refs,h,z,u,cb,y):
 pend=s['pending']
 if can_mix(s):s['temporary_steps']+=1
 q=x.sigmoid((h if pend['route']=='L' else z)+u[pend['id']]*pend['w']);s['work']+=1
 proof_update(pend,refs,q,cb,y);n=pend['n'];s['max_pending_n']=max(n,s['max_pending_n'])
 if n%16:return
 le=proof_loge(pend);gain=min(pend['gain_sum'])/n
 pend['eligible']=bool(le>=math.log(8) and gain>.01)
 if pend['eligible']:s['eligible_age'].append(n)
 if n in (96,192,384):
  s['proof_endpoints'][str(n)]+=1
  ok,le,gain=endpoint_ok(pend,s['tries'])
  rec=[s['tick'],pend['id'],pend['w'],le,gain,pend['route'],n]
  if ok:
   s['bank'].append([pend['id'],pend['w']]);s['routes'].append(pend['route'])
   w=[.85*b for b in s['mix_w']];w.insert(len(s['bank'])-1,.15);s['mix_w']=w
   assert sum(j<6 for j,w in s['bank'])<=4 and sum(j>=6 for j,w in s['bank'])<=3
   s['births'].append(rec);s['rows']=[];s['pending']=None;return
  if n==384:s['rejects'].append(rec);s['pending']=None;return
 log_floor,loss_floor=s['proof_config']
 if n>=64 and le<log_floor and float(np.mean(np.asarray(pend['recent']),axis=0).min())<loss_floor:
  s['aborts'].append([s['tick'],pend['id'],pend['w'],n,le,gain,pend['route']]);s['pending']=None
class Agent(t33.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s34'):
   q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);return previsible(self.s34,v,True)[0],f,z
  return super().score(j,w,c)
 def update34(self,v,y):
  s=self.s34;s['tick']+=1;k=s['kind']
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
  old=s['active'];s['mix_w']=fixedshare(w,ps+[qc],y);s['work']+=6+len(ps)*2
  if k=='grow':
   s['rows']=(s['rows']+[[v,y,h,z,refs]])[-48:]
   if s['pending'] is not None:gate(s,refs,h,z,u,cb,y)
   elif len(s['bank'])<7 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  update_cue(s,cb,y,cps,sw)
  w=s['mix_w'];s['active']=max(range(len(w)),key=lambda j:(w[j],-j));s['switches']+=int(old!=s['active'])
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 if 's34' not in d:
  prior=t33.env;t33.env=env
  try:return t33.rollout(d,i,seed,n,kind,cut,mirror,change)
  finally:t33.env=prior
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s34
 s['rows']=[];s['pending']=None;s['active']=0;s['mix_w']=[1./len(s['mix_w'])]*len(s['mix_w'])
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s['aborts']);E0=len(s['eligible_age']);D0=s['decision_divergence'];C0=s['ctx_mass'];M0=s['main_mass'];R0=s['c_route_mass'];EP0=s['proof_endpoints'].copy();out=[];probe=0.;tm=time.process_time()
 (c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s34
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=-2 if j0>=len(s['bank']) or s['kind'] in ('ctxdyn','densecue') else s['bank'][j0][0]
  nlinks=3 if s['kind']=='ctxdyn' else 12 if s['kind']=='densecue' else len(s['bank'])+3+int(s['pending'] is not None)
  j_alt=None
  if can_mix(s):
   kid=-1;tp=time.process_time();copy=Agent.restore(deepcopy(ag.state()));copy.s34['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);ag.update34(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state()
 assert ag.model25==d['model25'] and ag.s28==d['s28'] and getattr(ag,'s31',None)==d.get('s31') and getattr(ag,'s32',None)==d.get('s32') and getattr(ag,'s33',None)==d.get('s33')
 # 8 count scalars +2 amplitude +1 sign posterior +3 cue weights =14, plus fixed config hyperparameters separately.
 params=14 if s['kind']=='ctxdyn' else 23 if s['kind']=='densecue' else 14+6+len(s['bank'])+len(s['mix_w'])
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()),work=(s['work']-W)/n,params=params,bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T,aborts=len(s['aborts'])-A0,eligible_count=len(s['eligible_age'])-E0,decision_divergences=s['decision_divergence']-D0,probe_cpu=probe,ctx_mass=(s['ctx_mass']-C0)/n,main_mass=(s['main_mass']-M0)/n,c_route_mass=(s['c_route_mass']-R0)/n,cue_state_scalars=14,mixture_weights=len(s['mix_w']),proof_endpoints={k:v-EP0[k] for k,v in s['proof_endpoints'].items()},max_pending_n=s['max_pending_n'],birth_ages=[r[-1] for r in s['births'][B:]])
 scores['cpu_without_decision_probe']=scores['cpu']-probe
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores
def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92651001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92651001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction','cueflip')):
  _,_,z=rollout(p0,i,92652001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92660001),('audit',92670001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T33'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31') and g.get('s32')==orig.get('s32') and g.get('s33')==orig.get('s33')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 # Separate additive training, independent heldout, weights not carried to candidate.
 addstates={};addtrain={};addtest={};target=targetpair(i)
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92658001+i,3072,'additive');addstates[arm]=st;addtrain[arm]=z
 for phase,b in [('main',92663001),('audit',92673001)]:
  addtest[phase]={}
  for arm,st in addstates.items():
   _,_,z=rollout(st,i,b+i,2048,'additive');addtest[phase][arm]=z
 addg=addstates['grow']['s34'];add_target=any(j==target and w>0 for j,w in addg['bank'])
 add_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(addg['bank'],addg['routes']))
 # Separate weak additive copies (no inheritance from strong or main branches).
 weakstates={};weaktrain={};weaktest={}
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92658101+i,3072,'weakadditive');weakstates[arm]=st;weaktrain[arm]=z
 for phase,b in [('main',92663101),('audit',92673101)]:
  weaktest[phase]={}
  for arm,st in weakstates.items():
   _,_,z=rollout(st,i,b+i,2048,'weakadditive');weaktest[phase][arm]=z
 wg=weakstates['grow']['s34'];weak_target=any(j==target and w>0 for j,w in wg['bank'])
 weak_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(wg['bank'],wg['routes']))
 save_state(P/f'weak_bank{k}.json.gz',dict(models=weakstates))
 save_state(P/f'additive_bank{k}.json.gz',dict(models=addstates))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s34']['bank']),train_ids=g['s34']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,train_routes=g['s34']['routes'],addtrain=addtrain,addtest=addtest,add_target=add_target,add_c_target=add_c_target,add_bank=addg['bank'],add_routes=addg['routes'],target=target,weaktrain=weaktrain,weaktest=weaktest,weak_target=weak_target,weak_c_target=weak_c_target,weak_bank=wg['bank'],weak_routes=wg['routes'])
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
 checks=dict(weak_target=sum(r['weak_target'] for r in rows)>=4,additive_target=sum(r['add_target'] for r in rows)>=6,noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias','ctxaction','cueflip')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(6,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T33'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
