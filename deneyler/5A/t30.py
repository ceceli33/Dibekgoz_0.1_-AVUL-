import t28 as p,t27 as a,t26 as m,t25 as t,t29 as prev
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T30'; ARMS=('grow','parent','signed','dense','linear','softsigned')
CONDS=('mix','linearworld','prior','stable','null','biased','lowbias')
def env(i,seed,n,kind):
 # Identical T29 worlds; explicit biased-low extra null, used only as a control.
 if kind!='lowbias':return prev.env(i,seed,n,kind)
 (c,v,y,r),cuts,phase=prev.env(i,seed,n,'null')
 y=(np.random.default_rng(seed+719).random((n,2))<.2).astype(int).tolist()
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
def loge(pend):
 n=len(pend['gains']);Y=pend['ys'];q=Y/n
 ll0=Y*math.log(q) if Y else 0.
 ll0+=(n-Y)*math.log(1-q) if Y<n else 0.
 return pend['ll']-max([ll0,*pend['bank_ll']])

def paired(pend,tail=None):
 g=np.asarray(pend['gains'][-tail:] if tail else pend['gains'],float)
 return float(g.mean(0).min())

def init(i,arm):
 assert (BASE/'T29'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 ag=Agent.restore(read_state(BASE/'T29'/f'accepted{8701+i}.json.gz'));ag.reset()
 if arm=='parent':return ag.state()
 old=ag.s28;bank=deepcopy(old['bank']);w=abs(ag.model25['b'][-1]);b=old['base'][:]
 if arm in ('signed','softsigned'):
  bank += [[j,s*w] for j in range(9) for s in (-1,1) if not any(k==j and s*z>0 for k,z in bank)]
 dense=b+[0.]*7
 for j,w in old['bank']:dense[6+j]=w/len(old['bank'])
 ag.s30=dict(kind=arm,base=b,bank=bank,loss=[.25]*len(bank),active=0,pending=None,rows=[],tick=0,tries=0,births=[],rejects=[],switches=0,work=0,temporary_steps=0,aborts=[],eligible_age=[],w=dense if arm=='dense' else b[:])
 return ag.state()

def propose(s):
 A=np.asarray(s['rows']);X,Y=A[:,:6],A[:,6];Z=X@np.asarray(s['base']);U=np.asarray([prod(v.tolist()) for v in X]);ref=min(float(np.mean((t.sig(Z+U[:,j]*w)-Y)**2)) for j,w in s['bank'])
 # Simultaneous independent one-dimensional Newton solves, not a dense joint fit.
 W=np.zeros(9)
 for _ in range(10):
  Q=t.sig(Z[:,None]+U*W);d=(np.sum((Q-Y[:,None])*U,axis=0)+2*W)/(np.sum(Q*(1-Q)*U*U,axis=0)+2);W-=d
  if np.max(np.abs(d))<1e-8:break
 loss=np.mean((t.sig(Z[:,None]+U*W)-Y[:,None])**2,axis=0);cand=[(ref-float(loss[j]),j,float(w)) for j,w in enumerate(W) if not any(k==j and z*w>0 for k,z in s['bank'])]
 if not cand:return
 gain,j,w=max(cand)
 if gain<=.012:return
 s['tries']+=1;s['pending']=dict(id=j,w=w,gains=[],ll=0.,ys=0,eligible=False,bank_ll=[0.]*len(s['bank']))

def bank_prediction(s,h,u):
 k=s['active'];b=s['bank'][k];p0=predict(h,u,b[0],b[1])
 if s['kind']=='softsigned':
  ii=sorted(range(len(s['bank'])),key=lambda j:(s['loss'][j],j))[:2]
  if len(ii)==2:
   j,k=ii;b1,b2=s['bank'][j],s['bank'][k]
   q=x.sigmoid(20*(s['loss'][k]-s['loss'][j]))
   return q*predict(h,u,b1[0],b1[1])+(1-q)*predict(h,u,b2[0],b2[1])
 elif s['kind']=='grow':
  pend=s['pending']
  if pend is not None and pend['eligible']:
   return .5*p0+.5*predict(h,u,pend['id'],pend['w'])
 return p0

class Agent(p.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s30'):
   s=self.s30;q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);h=x.dot(s['base'],v)
   if s['kind']=='dense':return a.pfull(s['w'],v),f,z
   if s['kind']=='linear':return x.sigmoid(x.dot(s['w'],v)),f,z
   return bank_prediction(s,h,prod(v)),f,z
  return super().score(j,w,c)
 def update30(self,v,y):
  if not hasattr(self,'s30'):return self.update28(v,y)
  s=self.s30;s['tick']+=1;k=s['kind'];u=prod(v);h=x.dot(s['base'],v)
  if k in ('dense','linear'):
   F=a.fullfeat(v) if k=='dense' else v;pr=x.sigmoid(x.dot(s['w'],F));s['w']=[b+.08*((y-pr)*f-.0005*b) for b,f in zip(s['w'],F)];s['work']+=len(F);return
  ps=shared_probs(h,u,s['bank']);s['work']+=6+len(ps);old=s['active']
  s['loss']=[.92*b+.08*(q-y)**2 for b,q in zip(s['loss'],ps)]
  if k=='grow':
   s['rows']=(s['rows']+[v+[y]])[-48:];pend=s['pending']
   if pend is not None:
    if pend['eligible']:s['temporary_steps']+=1
    q=predict(h,u,pend['id'],pend['w']);s['work']+=1
    assert len(pend['bank_ll'])==len(s['bank'])
    pend['gains'].append([(p0-y)**2-(q-y)**2 for p0 in ps])
    pend['ll']+=loglik(y,q);pend['ys']+=int(y);pend['bank_ll']=[z+loglik(y,p0) for z,p0 in zip(pend['bank_ll'],ps)]
    n=len(pend['gains'])
    if n%16==0:
     le=loge(pend);gain=paired(pend)
     pend['eligible']=bool(le>=math.log(8) and gain>.01)
     if pend['eligible']:s['eligible_age'].append(n)
     if n>=32 and n<96 and paired(pend,32)<=0:
      # Harm or stale fit: no permanent entry, release slot immediately.
      s['aborts'].append([s['tick'],pend['id'],pend['w'],n,le,gain]);s['pending']=None
     elif n==96:
      g=np.asarray(pend['gains']);ok=bool(le>=math.log(20*s['tries']*(s['tries']+1)) and g.mean(0).min()>.006 and g.reshape(2,48,-1).mean(1).min()>0)
      rec=[s['tick'],pend['id'],pend['w'],le,gain]
      if ok:
       # Align forwarded candidate loss to the active bank's EWMA using exactly the paired 96 observations, not discovery fit loss.
       j=min(range(len(s['loss'])),key=lambda i:s['loss'][i]);weights=np.power(.92,np.arange(95,-1,-1));dg=float(np.dot(weights,g[:,j])/weights.sum())
       s['bank'].append([pend['id'],pend['w']]);s['loss'].append(float(np.clip(s['loss'][j]-dg,0,1)));s['births'].append(rec)
      else:s['rejects'].append(rec)
      s['pending']=None
   elif len(s['bank'])<5 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  # Main adaptive candidate and signed comparator use hard EWMA selection with hysteresis.
  L=s['loss'];j=min(range(len(L)),key=lambda i:L[i])
  if k=='softsigned':old=j
  elif L[old]-L[j]>.008:old=j
  s['switches']+=int(s['active']!=old);s['active']=old

def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s30 if hasattr(ag,'s30') else ag.s28
 s['rows']=[];s['pending']=None;s['loss']=[.25]*len(s['bank']);s['active']=0
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s.get('aborts',[]));E0=len(s.get('eligible_age',[]));out=[];tm=time.process_time();(c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s30 if hasattr(ag,'s30') else ag.s28
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=s['bank'][j0][0] if j0>=0 else s['pending']['id'];kid=-1 if hasattr(ag,'s30') and s['kind']=='grow' and s['pending'] is not None and s['pending']['eligible'] else kid;nlinks=len(s['bank'])+int(s['pending'] is not None)
  dec,f,e=ag.choose28(C,V,R);j=dec[0];z=ag.observe(dec,Y[j],False);ag.update30(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state();assert ag.model25==d['model25']
 if 's30' in d:assert ag.s28==d['s28']
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()) if s['kind'] not in ('dense','linear') else len(s['w']),work=(s['work']-W)/n,params=len(s['w']) if s['kind'] in ('dense','linear') else 6+len(s['bank']),bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T,aborts=len(s.get('aborts',[]))-A0,eligible_count=len(s.get('eligible_age',[]))-E0)
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores

def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92451001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92451001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias')):
  _,_,z=rollout(p0,i,92452001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92460001),('audit',92470001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T29'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28']
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s30']['bank']),train_ids=g['s30']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  res[phase]=dict(checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 checks=dict(noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(4,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T29'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
