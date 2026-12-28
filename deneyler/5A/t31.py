import t28 as p,t27 as a,t26 as m,t25 as t,t29 as prev,t30 as prev30
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T31'; ARMS=('grow','parent','signed','dense','linear','softsigned','ungated','ctxbase')
CONDS=('mix','linearworld','prior','stable','null','biased','lowbias','ctxaction')
def env(i,seed,n,kind):
 # Same T30 worlds; context-only null has true p(y|observed c0), no extra raw-bit signal.
 if kind!='ctxaction':return prev30.env(i,seed,n,kind)
 (c,v,y,r),cuts,phase=prev30.env(i,seed,n,'null')
 C=np.asarray([[a0[0] for a0 in row] for row in c],int)
 assert np.logical_or(C==0,C==1).all()
 y=(np.random.default_rng(seed+731).random((n,2))<(.2+.6*C)).astype(int).tolist()
 return (c,v,y,r),cuts,phase

def prod(v):return p.prod(v)+v[3:6]
def predict(h,u,k,w):return x.sigmoid(h+u[k]*w)
def loglik(y,q):
 q=min(1.-1e-12,max(1e-12,float(q)))
 return math.log(q if y else 1.-q)
def shared_probs(h,u,bank):
 # Exact cache keyed by identical weighted interaction, all bank arms.
 cache={};out=[]
 for j,w in bank:
  z=u[j]*w
  if z not in cache:cache[z]=x.sigmoid(h+z)
  out.append(cache[z])
 return out
def ll_mle(n,Y):
 if not n:return 0.
 q=Y/n;return (Y*math.log(q) if Y else 0.)+((n-Y)*math.log(1-q) if Y<n else 0.)

def loge(pend):
 n=len(pend['gains']);Y=pend['ys'];ll0=ll_mle(n,Y)
 llctx=sum(ll_mle(N,Yb) for Yb,N in pend['ctx'])
 return pend['ll']-max([ll0,llctx,*pend['bank_ll']])

def typ(j):return int(j>=6)
def can_mix(s):
 pend=s['pending']
 return bool(pend is not None and pend['eligible'] and (s['kind']=='ungated' or (s['kind']=='grow' and typ(pend['id'])==s['family'])))
def family_best(s,f):
 J=[k for k,(j,w) in enumerate(s['bank']) if typ(j)==f]
 return min(J,key=lambda k:(s['loss'][k],k)) if J else None
def family_count(s,f):return sum(typ(j)==f for j,w in s['bank'])

def paired(pend,tail=None):
 g=np.asarray(pend['gains'][-tail:] if tail else pend['gains'],float)
 return float(g.mean(0).min())

def init(i,arm):
 assert (BASE/'T30'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 ag=Agent.restore(read_state(BASE/'T30'/f'accepted{8701+i}.json.gz'));ag.reset()
 if arm=='parent':return ag.state()
 old=ag.s28;bank=deepcopy(old['bank']);w=abs(ag.model25['b'][-1]);b=old['base'][:]
 if arm in ('signed','softsigned'):
  bank += [[j,s*w] for j in range(9) for s in (-1,1) if not any(k==j and s*z>0 for k,z in bank)]
 dense=b+[0.]*7
 for j,w in old['bank']:dense[6+j]=w/len(old['bank'])
 ag.s31=dict(kind=arm,base=b,bank=bank,loss=[.25]*len(bank),active=0,pending=None,rows=[],tick=0,tries=0,births=[],rejects=[],switches=0,work=0,temporary_steps=0,aborts=[],eligible_age=[],family=0,family_adv=0.,family_recent=[],family_switches=[],family_main_steps=0,decision_divergence=0,ctx_counts=[[1,2],[1,2]],w=dense if arm=='dense' else b[:])
 return ag.state()

def propose(s):
 A=np.asarray(s['rows']);X,Y=A[:,:6],A[:,6];Z=X@np.asarray(s['base']);U=np.asarray([prod(v.tolist()) for v in X]);ref=min(float(np.mean((t.sig(Z+U[:,j]*w)-Y)**2)) for j,w in s['bank'])
 # Simultaneous independent one-dimensional Newton solves, not a dense joint fit.
 W=np.zeros(9)
 for _ in range(10):
  Q=t.sig(Z[:,None]+U*W);d=(np.sum((Q-Y[:,None])*U,axis=0)+2*W)/(np.sum(Q*(1-Q)*U*U,axis=0)+2);W-=d
  if np.max(np.abs(d))<1e-8:break
 loss=np.mean((t.sig(Z[:,None]+U*W)-Y[:,None])**2,axis=0);cand=[(ref-float(loss[j]),j,float(w)) for j,w in enumerate(W) if family_count(s,typ(j))<(4 if typ(j)==0 else 3) and not any(k==j and z*w>0 for k,z in s['bank'])]
 if not cand:return
 gain,j,w=max(cand)
 if gain<=.012:return
 s['tries']+=1;s['pending']=dict(id=j,w=w,gains=[],ll=0.,ys=0,eligible=False,ctx=[[0,0],[0,0]],bank_ll=[0.]*len(s['bank']))

def bank_prediction(s,h,u):
 k=s['active'];b=s['bank'][k]
 if s['kind']=='softsigned':
  ii=sorted(range(len(s['bank'])),key=lambda j:(s['loss'][j],j))[:2]
  if len(ii)==2:
   j,k=ii;b1,b2=s['bank'][j],s['bank'][k]
   q=x.sigmoid(20*(s['loss'][k]-s['loss'][j]))
   p1,p2=shared_probs(h,u,[b1,b2]);return q*p1+(1-q)*p2
 elif s['kind'] in ('grow','ungated'):
  pend=s['pending']
  if can_mix(s):
   p0,p1=shared_probs(h,u,[b,[pend['id'],pend['w']]]);return .5*p0+.5*p1
 return predict(h,u,b[0],b[1])

class Agent(p.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s31'):
   s=self.s31;q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j])
   if s['kind']=='dense':return a.pfull(s['w'],v),f,z
   if s['kind']=='linear':return x.sigmoid(x.dot(s['w'],v)),f,z
   if s['kind']=='ctxbase':
    Y,N=s['ctx_counts'][int(c[0])];return Y/N,f,z
   h=x.dot(s['base'],v)
   return bank_prediction(s,h,prod(v)),f,z
  return super().score(j,w,c)
 def update31(self,v,y):
  if not hasattr(self,'s31'):return self.update28(v,y)
  s=self.s31;s['tick']+=1;k=s['kind']
  cb=int(v[2]>0);assert v[2] in (-1,1)
  if k=='ctxbase':
   z=s['ctx_counts'][cb];z[0]+=int(y);z[1]+=1;s['work']+=2;return
  if k in ('dense','linear'):
   F=a.fullfeat(v) if k=='dense' else v;pr=x.sigmoid(x.dot(s['w'],F));s['w']=[b+.08*((y-pr)*f-.0005*b) for b,f in zip(s['w'],F)];s['work']+=len(F);return
  u=prod(v);h=x.dot(s['base'],v);ps=shared_probs(h,u,s['bank']);s['work']+=6+len(ps);old=s['active']
  # Previsible specialists: use prior EWMA within family, then score same selected outcome.
  s['family_main_steps']+=int(typ(s['bank'][old][0])==1)
  if k=='grow':
   j0,j1=family_best(s,0),family_best(s,1);assert j0 is not None
   if j1 is not None:
    d=(ps[j0]-y)**2-(ps[j1]-y)**2
    s['family_adv']=.92*s['family_adv']+.08*d
    s['family_recent']=(s['family_recent']+[d])[-16:]
  s['loss']=[.92*b+.08*(q-y)**2 for b,q in zip(s['loss'],ps)]
  if k in ('grow','ungated'):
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
       assert family_count(s,0)<=4 and family_count(s,1)<=3
      else:s['rejects'].append(rec)
      s['pending']=None
   elif len(s['bank'])<7 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  L=s['loss']
  if k=='grow':
   prior=s['family']
   if prior==0 and len(s['family_recent'])>=16 and s['family_adv']>.012 and sum(s['family_recent'])>0:
    s['family']=1
   elif prior==1 and s['family_adv']<.004:s['family']=0
   j=family_best(s,s['family']);assert j is not None
   if prior!=s['family']:
    old=j;s['family_switches'].append([s['tick'],prior,s['family'],s['family_adv']])
   elif L[old]-L[j]>.008:old=j
   assert typ(s['bank'][old][0])==s['family']
  else:
   j=min(range(len(L)),key=lambda i:L[i])
   if k=='softsigned':old=j
   elif L[old]-L[j]>.008:old=j
  s['switches']+=int(s['active']!=old);s['active']=old

def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s31 if hasattr(ag,'s31') else ag.s28
 s['rows']=[];s['pending']=None;s['loss']=[.25]*len(s['bank']);s['active']=0
 if hasattr(ag,'s31'):s['family']=0;s['family_adv']=0.;s['family_recent']=[]
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s.get('aborts',[]));E0=len(s.get('eligible_age',[]));F0=len(s.get('family_switches',[]));F1=s.get('family_main_steps',0);D0=s.get('decision_divergence',0);probe_cpu=0.;out=[];tm=time.process_time();(c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s31 if hasattr(ag,'s31') else ag.s28
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=s['bank'][j0][0] if j0>=0 else s['pending']['id'];kid=-1 if hasattr(ag,'s31') and can_mix(s) else kid;nlinks=len(s['bank'])+int(s['pending'] is not None)
  # Counterfactual decision-only audit. The same state and random tape are copied,
  # temporary mixture is disabled, and no outcome is ever shown to the copy.
  j_alt=None
  if hasattr(ag,'s31') and can_mix(s):
   tp=time.process_time();copy=Agent.restore(deepcopy(ag.state()));copy.s31['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe_cpu+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);ag.update31(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state();assert ag.model25==d['model25']
 if 's31' in d:assert ag.s28==d['s28'] and getattr(ag,'s30',None)==d.get('s30')
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=2 if s['kind']=='ctxbase' else float(A[:,6].mean()) if s['kind'] not in ('dense','linear') else len(s['w']),work=(s['work']-W)/n,params=2 if s['kind']=='ctxbase' else len(s['w']) if s['kind'] in ('dense','linear') else 6+len(s['bank']),bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T,aborts=len(s.get('aborts',[]))-A0,eligible_count=len(s.get('eligible_age',[]))-E0,family_switches=len(s.get('family_switches',[]))-F0,family_main_steps=s.get('family_main_steps',0)-F1,decision_divergences=s.get('decision_divergence',0)-D0,probe_cpu=probe_cpu);scores['cpu_without_decision_probe']=scores['cpu']-probe_cpu
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores

def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92501001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92501001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction')):
  _,_,z=rollout(p0,i,92502001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92510001),('audit',92520001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T30'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s31']['bank']),train_ids=g['s31']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  res[phase]=dict(checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 checks=dict(noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias','ctxaction')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(4,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T30'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
