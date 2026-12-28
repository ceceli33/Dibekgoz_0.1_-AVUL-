import t31 as t31
import t28 as p,t27 as a,t26 as m,t25 as t,t29 as prev,t30 as prev30
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T32'
ARMS=('grow','parent','signed','dense','linear','softsigned','ungated','ctxbase','softnoctx','nogrowctx','fixedsignedctx')
CONDS=t31.CONDS
env=t31.env
prod=t31.prod
predict=t31.predict
loglik=t31.loglik
shared_probs=t31.shared_probs
typ=t31.typ
family_count=t31.family_count
paired=t31.paired
loge=t31.loge
propose=t31.propose
# Development-locked configurations; only CHOSEN can change after the separate dev comparison.
CONFIGS={'A':(1.,.02,.97,.25),'B':(1.,.05,.97,.25),'C':(.5,.05,.99,.25),'D':(1.,.02,.99,.50)}
CHOSEN='C'
SOFT=('grow','softnoctx','nogrowctx','fixedsignedctx')
CTX=('grow','nogrowctx','fixedsignedctx','ctxbase')
GROW=('grow','softnoctx','ungated')
def can_mix(s):
 return s['kind'] in GROW and s['pending'] is not None and s['pending']['eligible']
def ctx_q(s,b):
 a,z=s['ctx_counts'][b]
 return a/(a+z)
def ctx_update(s,b,y):
 # Decay excess counts towards Beta(1,1); unselected bin does not update.
 a,z=s['ctx_counts'][b];l=1. if s['kind']=='ctxbase' else s['config'][2]
 s['ctx_counts'][b]=[1+l*(a-1)+y,1+l*(z-1)+(1-y)]
def has_context(s):return 'ctx_counts' in s and s['kind'] in CTX
def is_soft(s):return 'mix_w' in s and s['kind'] in SOFT
def init(i,arm,config=None):
 assert (BASE/'T31'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 ag=Agent.restore(read_state(BASE/'T31'/f'accepted{8701+i}.json.gz'));ag.reset()
 if arm=='parent':return ag.state()
 cfg=CONFIGS[CHOSEN if config is None else config]
 old=ag.s28;bank=deepcopy(old['bank']);w=abs(ag.model25['b'][-1]);b=old['base'][:]
 if arm in ('signed','softsigned','fixedsignedctx'):
  bank += [[j,s*w] for j in range(9) for s in (-1,1) if not any(k==j and s*z>0 for k,z in bank)]
 dense=b+[0.]*7
 for j,w in old['bank']:dense[6+j]=w/len(old['bank'])
 n=len(bank)+int(arm in CTX)
 ag.s32=dict(kind=arm,config=list(cfg),base=b,bank=bank,loss=[.25]*len(bank),active=0,pending=None,rows=[],tick=0,tries=0,births=[],rejects=[],switches=0,work=0,temporary_steps=0,aborts=[],eligible_age=[],family_switches=[],family_main_steps=0,decision_divergence=0,ctx_counts=[[1.,1.],[1.,1.]],mix_w=[1/n]*n,ctx_mass=0.,main_mass=0.,w=dense if arm=='dense' else b[:])
 return ag.state()
def fixed_share(s,probs,y):
 # Prediction uses the existing weights; update only after selected outcome.
 eta,share,_,_=s['config'];w=s['mix_w']
 vals=[a*(q if y else 1.-q)**eta for a,q in zip(w,probs)]
 assert len(vals)==len(w) and sum(vals)>0
 Z=sum(vals);n=len(vals)
 s['mix_w']=[(1.-share)*a/Z+share/n for a in vals]
 assert abs(sum(s['mix_w'])-1.)<1e-10
def add_expert(s):
 if s['kind'] not in SOFT:return
 # New expert joins AFTER passing the 96-step gate; old mass is conserved,
 # old coefficients are not updated. Context expert stays the final slot.
 w=[.85*a for a in s['mix_w']]
 w.insert(len(s['bank'])-1,.15)
 s['mix_w']=w
 assert abs(sum(w)-1.)<1e-10
def bank_prediction(s,h,u,cb):
 k=s['active']
 if s['kind'] in SOFT:
  bank=s['bank'];pend=s['pending']
  if can_mix(s):
   pp=shared_probs(h,u,bank+[[pend['id'],pend['w']]])
   ps=pp[:-1];qnew=pp[-1]
  else:ps=shared_probs(h,u,bank)
  if has_context(s):ps.append(ctx_q(s,cb))
  q=sum(w*p for w,p in zip(s['mix_w'],ps))
  assert len(s['mix_w'])==len(ps)
  if can_mix(s):
   cap=s['config'][3];q=(1.-cap)*q+cap*qnew
  return q
 b=s['bank'][k]
 if s['kind']=='softsigned':
  ii=sorted(range(len(s['bank'])),key=lambda j:(s['loss'][j],j))[:2]
  if len(ii)==2:
   j,k=ii;b1,b2=s['bank'][j],s['bank'][k]
   w=x.sigmoid(20*(s['loss'][k]-s['loss'][j]))
   p1,p2=shared_probs(h,u,[b1,b2]);return w*p1+(1-w)*p2
 elif s['kind']=='ungated' and can_mix(s):
  pend=s['pending'];p0,p1=shared_probs(h,u,[b,[pend['id'],pend['w']]])
  return .5*p0+.5*p1
 return predict(h,u,b[0],b[1])
class Agent(p.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s32'):
   s=self.s32;q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j])
   if s['kind']=='dense':return a.pfull(s['w'],v),f,z
   if s['kind']=='linear':return x.sigmoid(x.dot(s['w'],v)),f,z
   if s['kind']=='ctxbase':return ctx_q(s,int(c[0])),f,z
   h=x.dot(s['base'],v)
   return bank_prediction(s,h,prod(v),int(c[0])),f,z
  return super().score(j,w,c)
 def update32(self,v,y):
  if not hasattr(self,'s32'):return self.update28(v,y)
  s=self.s32;s['tick']+=1;k=s['kind']
  cb=int(v[2]>0);assert v[2] in (-1,1)
  if k=='ctxbase':
   ctx_update(s,cb,y);s['ctx_mass']+=1.;s['work']+=2;return
  if k in ('dense','linear'):
   F=a.fullfeat(v) if k=='dense' else v;pr=x.sigmoid(x.dot(s['w'],F));s['w']=[b+.08*((y-pr)*f-.0005*b) for b,f in zip(s['w'],F)];s['work']+=len(F);return
  u=prod(v);h=x.dot(s['base'],v);ps=shared_probs(h,u,s['bank']);s['work']+=6+len(ps);old=s['active']
  if k in SOFT:
   w=s['mix_w'];s['main_mass']+=sum(wt for wt,(j,_) in zip(w,s['bank']) if typ(j)==1)
   s['family_main_steps']+=int(old<len(s['bank']) and typ(s['bank'][old][0])==1)
   probs=ps
   if has_context(s):
    s['ctx_mass']+=w[-1];probs=ps+[ctx_q(s,cb)]
   fixed_share(s,probs,y);s['work']+=len(probs)
   if has_context(s):ctx_update(s,cb,y);s['work']+=2
  else:s['family_main_steps']+=int(typ(s['bank'][old][0])==1)
  s['loss']=[.92*b+.08*(q-y)**2 for b,q in zip(s['loss'],ps)]
  if k in GROW:
   s['rows']=(s['rows']+[v+[y]])[-48:];pend=s['pending']
   if pend is not None:
    if can_mix(s):s['temporary_steps']+=1
    q=predict(h,u,pend['id'],pend['w']);s['work']+=1
    assert len(pend['bank_ll'])==len(s['bank'])
    pend['gains'].append([(p0-y)**2-(q-y)**2 for p0 in ps])
    pend['ll']+=loglik(y,q);pend['ys']+=int(y);pend['bank_ll']=[z+loglik(y,p0) for z,p0 in zip(pend['bank_ll'],ps)]
    pend['ctx'][cb][0]+=int(y);pend['ctx'][cb][1]+=1
    n=len(pend['gains'])
    if n%16==0:
     le=loge(pend);gain=paired(pend)
     pend['eligible']=bool(le>=math.log(8) and gain>.01)
     if pend['eligible']:s['eligible_age'].append(n)
     if n>=32 and n<96 and paired(pend,32)<=0:
      s['aborts'].append([s['tick'],pend['id'],pend['w'],n,le,gain]);s['pending']=None
     elif n==96:
      g=np.asarray(pend['gains']);ok=bool(le>=math.log(20*s['tries']*(s['tries']+1)) and g.mean(0).min()>.006 and g.reshape(2,48,-1).mean(1).min()>0)
      rec=[s['tick'],pend['id'],pend['w'],le,gain]
      if ok:
       assert family_count(s,typ(pend['id']))<(4 if typ(pend['id'])==0 else 3)
       j=min(range(len(s['loss'])),key=lambda i:s['loss'][i]);weights=np.power(.92,np.arange(95,-1,-1));dg=float(np.dot(weights,g[:,j])/weights.sum())
       s['bank'].append([pend['id'],pend['w']]);s['loss'].append(float(np.clip(s['loss'][j]-dg,0,1)));s['births'].append(rec)
       add_expert(s)
       assert family_count(s,0)<=4 and family_count(s,1)<=3
      else:s['rejects'].append(rec)
      s['pending']=None
   elif len(s['bank'])<7 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  if k in SOFT:
   w=s['mix_w'];old=max(range(len(w)),key=lambda j:(w[j],-j))
  else:
   L=s['loss'];j=min(range(len(L)),key=lambda i:L[i])
   if k=='softsigned':old=j
   elif L[old]-L[j]>.008:old=j
  s['switches']+=int(s['active']!=old);s['active']=old
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s32 if hasattr(ag,'s32') else ag.s28
 s['rows']=[];s['pending']=None;s['loss']=[.25]*len(s['bank']);s['active']=0
 if hasattr(ag,'s32') and s['kind'] in SOFT:s['mix_w']=[1./len(s['mix_w'])]*len(s['mix_w'])
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s.get('aborts',[]));E0=len(s.get('eligible_age',[]));F0=len(s.get('family_switches',[]));F1=s.get('family_main_steps',0);D0=s.get('decision_divergence',0);C0=s.get('ctx_mass',0.);M0=s.get('main_mass',0.);probe_cpu=0.;out=[];tm=time.process_time();(c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s32 if hasattr(ag,'s32') else ag.s28
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=-2 if j0>=len(s['bank']) or s['kind']=='ctxbase' else s['bank'][j0][0] if j0>=0 else s['pending']['id']
  kid=-1 if hasattr(ag,'s32') and can_mix(s) else kid;nlinks=(1 if s['kind']=='ctxbase' else len(s['bank'])+int(s['pending'] is not None)+int(has_context(s)))
  # Counterfactual decision-only audit. The same state and random tape are copied,
  # temporary mixture is disabled, and no outcome is ever shown to the copy.
  j_alt=None
  if hasattr(ag,'s32') and can_mix(s):
   tp=time.process_time();copy=Agent.restore(deepcopy(ag.state()));copy.s32['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe_cpu+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);ag.update32(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state();assert ag.model25==d['model25']
 if 's32' in d:assert ag.s28==d['s28'] and getattr(ag,'s30',None)==d.get('s30') and getattr(ag,'s31',None)==d.get('s31')
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=1 if s['kind']=='ctxbase' else float(A[:,6].mean()) if s['kind'] not in ('dense','linear') else len(s['w']),work=(s['work']-W)/n,params=4 if s['kind']=='ctxbase' else len(s['w']) if s['kind'] in ('dense','linear') else 6+len(s['bank'])+(len(s['mix_w']) if is_soft(s) else 0)+(4 if has_context(s) else 0),bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T,aborts=len(s.get('aborts',[]))-A0,eligible_count=len(s.get('eligible_age',[]))-E0,family_switches=len(s.get('family_switches',[]))-F0,family_main_steps=s.get('family_main_steps',0)-F1,decision_divergences=s.get('decision_divergence',0)-D0,probe_cpu=probe_cpu,ctx_mass=(s.get('ctx_mass',0.)-C0)/n,main_mass=(s.get('main_mass',0.)-M0)/n,mixture_weights=len(s.get('mix_w',[])) if is_soft(s) else 0,ctx_counts=4 if has_context(s) else 0);scores['cpu_without_decision_probe']=scores['cpu']-probe_cpu
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores

def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92551001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92551001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction')):
  _,_,z=rollout(p0,i,92552001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92560001),('audit',92570001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T31'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s32']['bank']),train_ids=g['s32']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,context=float((g['ctxaction']-M['ctxbase']['ctxaction']).mean())>=-.02,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  res[phase]=dict(checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 checks=dict(noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias','ctxaction')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(4,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T31'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
