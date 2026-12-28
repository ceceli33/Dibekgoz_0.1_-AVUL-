import t26 as m,t25 as t
from t26 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,t06,D,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,hashlib,resource,sys
P=BASE/'T27';ARMS=('grow','parent','fullbank','randbank','dense','window')
CONDS=('switch','stable','lure','null')

def env(i,seed,n,kind):
 c,v,y,r=m.world(i,seed,n,'null' if kind=='null' else 'novel'); rng=np.random.default_rng(seed+789)
 if kind in ('train','switch'):
  # Partition jitter and schedules only in environment/metrics.
  cuts=[0]+[int(n*j/5+rng.integers(-32,33)) for j in range(1,5)]+[n];phase=[0,1,0,1 if kind=='train' else 2,0]
 elif kind=='lure':cuts=[0,n//3,n//3+12,2*n//3,2*n//3+12,n];phase=[0,1,0,2,0]
 else:cuts=[0,n];phase=[0]
 lab=np.zeros(n,int)
 for a,b,k in zip(cuts,cuts[1:],phase):lab[a:b]=k
 V=np.asarray(v)
 for k in (1,2):V[lab==k]=np.roll(V[lab==k],k,axis=-1)
 return (c,V.tolist(),y,r),cuts,phase

def newstate(a,kind,seed):
 g=deepcopy(a.model25);j=g['ids'][0];rng=np.random.default_rng(seed)
 if kind=='fullbank':ids=[j]+[k for k in range(6) if k!=j]
 elif kind=='randbank':ids=[j]+rng.choice([k for k in range(6) if k!=j],2,replace=False).tolist()
 else:ids=[j]
 bank=[dict(kind='bilinear',b=g['b'][:],ids=[k]) for k in ids]
 w=g['b'][:6]+[0.]*7;w[6+j]=g['b'][-1]
 return dict(kind=kind,bank=bank,active=0,loss=[.25]*len(bank),pending=None,rows=[],tick=0,births=[],switches=[],tries=0,w=w,spent=0,expert_work=0)

def vfeat(q,c,v):return [1.,max(-4.,min(4.,x.logodds(q)))/4,2*c[0]-1,*v]
def pmodel(b,v):return x.sigmoid(x.dot(b['b'][:6],v)+sum(b['b'][6+l]*v[pairs[k][0]]*v[pairs[k][1]] for l,k in enumerate(b['ids'])))
def pfull(w,v):return x.sigmoid(x.dot(w,fullfeat(v)))
def fullfeat(v):return v+[v[i]*v[j] for i,j in pairs]+[v[3]*v[4]*v[5]]

class Agent(m.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s27'):
   s=self.s27; q,f,z=t.prev19.Agent.score(self,j,w,c);v=vfeat(q,c,self.ctx25[j])
   p=pfull(s['w'],v) if s['kind'] in ('dense','window') else pmodel(s['bank'][s['active']],v)
   return p,f,z
  return super().score(j,w,c)
 def choose27(self,c,v,r):
  self.ctx25=v
  try:
   d,_,e=self.decision(c,r);j=d[0];q=t.prev19.Agent.score(self,j,d[3],c[j])[0]
   return d,vfeat(q,c[j],v[j]),int(e)
  finally:del self.ctx25
 def update27(self,v,y):
  s=self.s27;k=s['kind'];s['tick']+=1;s['spent']+=1
  if k=='parent':return
  if k in ('dense','window'):
   F=fullfeat(v);s['expert_work']+=len(F)
   if k=='dense':
    p=x.sigmoid(x.dot(s['w'],F));s['w']=[a+.08*((y-p)*b-.0005*a) for a,b in zip(s['w'],F)]
   else:
    s['rows']=(s['rows']+[v+[y]])[-96:]
    if len(s['rows'])==96 and s['tick']%32==0:
     a=np.asarray(s['rows']);s['w']=t.fitlin(a[:,:6],a[:,6],True)['b']
   return
  ps=[pmodel(b,v) for b in s['bank']];s['expert_work']+=7*len(ps)
  old=s['active'];p=ps[old]
  s['loss']=[.92*a+.08*(q-y)**2 for a,q in zip(s['loss'],ps)]
  j=min(range(len(ps)),key=lambda i:s['loss'][i])
  if s['loss'][old]-s['loss'][j]>.015:
   s['active']=j;s['switches'].append([s['tick'],old,j])
  if k!='grow':return
  s['rows']=(s['rows']+[v+[y]])[-96:]
  pend=s['pending']
  if pend is not None:
   q=pmodel(pend['model'],v);q0=pmodel(pend['linear'],v);s['expert_work']+=13
   pend['gains'].append([(p-y)**2-(q-y)**2,(q0-y)**2-(q-y)**2])
   if len(pend['gains'])==48:
    z=np.array(pend['gains']);ok=bool(z.mean(0).min()>.012 and z.reshape(2,24,2).mean(1).min()>0)
    if ok:
     s['bank'].append(pend['model']);s['loss'].append(float(np.mean((z[:,0]*0)))+max(0.,s['loss'][s['active']]-float(z[:,0].mean())));s['active']=len(s['bank'])-1
     s['births'].append([s['tick'],pend['model']['ids'][0],z.mean(0).tolist()])
    s['pending']=None
   return
  if len(s['bank'])>=4 or len(s['rows'])<96 or s['tick']%16:return
  ids=[j for j in range(len(pairs)) if j not in {b['ids'][0] for b in s['bank']}]
  if not ids:return
  A=np.asarray(s['rows']);X,Y=A[:,:6],A[:,6];p0=np.array([pmodel(s['bank'][s['active']],v.tolist()) for v in X]);e=Y-p0
  j=max(ids,key=lambda j:abs(float(np.mean(e*X[:,pairs[j][0]]*X[:,pairs[j][1]]))))
  if abs(float(np.mean(e*X[:,pairs[j][0]]*X[:,pairs[j][1]])))<=.08:return
  s['tries']+=1;s['pending']=dict(model=m.fit(X,Y,[j]),linear=m.fit(X,Y,[]),gains=[])

def init(i,kind):
 a=Agent.restore(read_state(BASE/'T26'/f'accepted{8701+i}.json.gz'));a.reset();a.s27=newstate(a,kind,92300001+i);return a

def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 a=Agent.restore(deepcopy(d));a.reset();s=a.s27;startbirth=len(s['births']);startswitch=len(s['switches']);a0=dumps(a.model25);out=[];tm=time.process_time()
 (c,v,y,r),cuts,phases=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:a.reset()
  if cut and k in (117,611,1709):a=Agent.restore(json.loads(dumps(a.state())));s=a.s27
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  dec,f,e=a.choose27(C,V,R);j=dec[0];z=a.observe(dec,Y[j],False);a.update27(f,Y[j])
  out.append([j^int(mirror),z[1],z[2],z[3],e,s['bank'][s['active']]['ids'][0],len(s['bank'])+int(s['pending'] is not None)])
 assert dumps(a.model25)==a0
 assert Agent.restore(a.state()).state()==a.state()
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all()
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-startbirth,switches=len(s['switches'])-startswitch,experts=float(A[:,6].mean()),active_work=(s['expert_work']-d['s27']['expert_work'])/n,params=len(s['w']) if s['kind'] in ('dense','window') else sum(len(b['b']) for b in s['bank']),bytes=len(dumps(a.state()).encode()))
 if kind=='switch':
  a1,b1=cuts[3:5];scores['novel_water']=float(A[a1:b1,2].mean());a0,b0=cuts[2:4];scores['return']=bool(np.mean(A[a0+64:b0,5]==d['model25']['ids'][0])>=.75)
 return a.state(),A,scores

def worker(i):
 k=8701+i;states={};scores={};train={}
 for arm in ARMS:
  base=init(i,arm).state();d,A,z=rollout(base,i,92301001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':
   b,B,_=rollout(base,i,92301001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
   nd,N,ns=rollout(base,i,92302001+i,2048,'null');nullbirth=ns['births']
 scores={}
 for phase,b in [('main',92310001),('audit',92320001)]:
  scores[phase]={}
  for arm,d in states.items():
   scores[phase][arm]={}
   for j,kind in enumerate(CONDS):
    n=2048 if kind=='switch' else 1024;seed=b+i+100*j;st,A,z=rollout(d,i,seed,n,kind)
    if arm=='grow' and kind=='switch':
     for args in [dict(cut=True),dict(mirror=True),dict(change=A[:,0])]:
      st2,B,_=rollout(d,i,seed,n,kind,**args);assert np.array_equal(A,B)
      if not args.get('mirror'):assert st==st2
    scores[phase][arm][kind]=z
 g=states['grow'];a=Agent.restore(g);a.reset();g=a.state();orig=read_state(BASE/'T26'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model']
 # Actual old behavior: both full state readers with no new sensory channel.
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(a,data),t.roll(m.Agent.restore(orig),data))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null_births=nullbirth,old_exact=True,train_bank=len(g['s27']['bank']),train_ids=[b['ids'][0] for b in g['s27']['bank']],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (P/f'row{k}.json').write_text(dumps(row));print(k, row['train_ids'],nullbirth,flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  metrics={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};a=metrics['grow'];d={k:a['switch']-v['switch'] for k,v in metrics.items()};best=max(ARMS[1:],key=lambda k:metrics[k]['switch'].mean());r=rows
  efficient=bool(best=='fullbank' and d[best].mean()>=-.005 and (d[best]>=-.01).sum()>=7 and np.mean([q['scores'][phase]['grow']['switch']['experts'] for q in r])<=.7*np.mean([q['scores'][phase]['fullbank']['switch']['experts'] for q in r]))
  better=lambda k:bool(d[k].mean()>=.02 and (d[k]>0).sum()>=7)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((a['stable']-metrics['parent']['stable']).mean())>=-.01,lure=float((a['lure']-metrics['parent']['lure']).mean())>=-.01,lead=bool(d['parent'][0]>=0),null=bool(abs(a['null'].mean()-.5)<=.03),novel=float(np.mean([q['scores'][phase]['grow']['switch']['novel_water']-q['scores'][phase]['parent']['switch']['novel_water'] for q in r]))>=.02,recall=sum(q['scores'][phase]['grow']['switch']['return'] for q in r)>=6)
  res[phase]=dict(checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in metrics.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in d.items()},novel={k:float(np.mean([q['scores'][phase][k]['switch']['novel_water'] for q in r])*100) for k in ARMS},expert_mean={k:float(np.mean([q['scores'][phase][k]['switch']['experts'] for q in r])) for k in ARMS},recall=sum(q['scores'][phase]['grow']['switch']['return'] for q in r))
 checks=dict(noise=sum(r['null_births']>0 for r in rows)<=1,growth=sum(r['train_bank']>1 for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 indices=list(map(int,sys.argv[1:])) or list(range(8));todo=[i for i in indices if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(4,len(todo))) as pool:list(pool.map(worker,todo))
 if all((P/f'row{k}.json').exists() for k in SEEDS):
  rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
  for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T26'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
  print(json.dumps(d,indent=2),flush=True)
