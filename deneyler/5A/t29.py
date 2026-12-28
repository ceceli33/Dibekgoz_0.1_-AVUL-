import t28 as p,t27 as a,t26 as m,t25 as t
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T29'; ARMS=('grow','parent','signed','dense','linear')
CONDS=('mix','linearworld','prior','stable','null','biased')
def env(i,seed,n,kind):
 if kind=='prior':return p.env(i,seed,n,'switch')
 if kind in ('stable','null','biased'):return p.env(i,seed,n,kind)
 # The hidden environment transforms the latent-associated parity into a main-effect cue.
 c,v,y,r=m.world(i,seed,n,'novel');rng=np.random.default_rng(seed+17177)
 g=read_state(BASE/'T28'/f'accepted{8701+i}.json.gz')['model25'];old=g['ids'][0];j,k=pairs[old];j-=3;k-=3
 if kind in ('train','mix'):
  cuts=[0]+[int(n*z/5+rng.integers(-16,17)) for z in range(1,5)]+[n];phase=[0,1,0,1 if kind=='train' else 2,0]
 else:cuts=[0,n];phase=[2]
 V=np.asarray(v);parity=V[:,:,j]*V[:,:,k];L1=(i+1)%3;L2=(i+2)%3
 for lo,hi,b in zip(cuts,cuts[1:],phase):
  if b:
   V[lo:hi]=rng.choice([-1,1],(hi-lo,2,3));V[lo:hi,:,L1 if b==1 else L2]=parity[lo:hi]*(1 if b==1 else -1)
 return (c,V.tolist(),y,r),cuts,phase

def prod(v):return p.prod(v)+v[3:6]
def predict(h,u,k,w):return x.sigmoid(h+u[k]*w)
def loge(pend):
 n=len(pend['gains']);Y=pend['ys'];q=Y/n;ll0=Y*math.log(q) if Y else 0.;ll0+=(n-Y)*math.log(1-q) if Y<n else 0.;return pend['ll']-ll0

def init(i,arm):
 ag=Agent.restore(read_state(BASE/'T28'/f'accepted{8701+i}.json.gz'));ag.reset()
 if arm=='parent':return ag.state()
 old=ag.s28;bank=deepcopy(old['bank']);w=abs(ag.model25['b'][-1]);b=old['base'][:]
 if arm=='signed':
  bank += [[j,s*w] for j in range(9) for s in (-1,1) if not any(k==j and s*z>0 for k,z in bank)]
 dense=b+[0.]*7
 for j,w in old['bank']:dense[6+j]=w/len(old['bank'])
 ag.s29=dict(kind=arm,base=b,bank=bank,loss=[.25]*len(bank),active=0,pending=None,rows=[],tick=0,tries=0,births=[],rejects=[],switches=0,work=0,temporary_steps=0,w=dense if arm=='dense' else b[:])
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
 s['tries']+=1;s['pending']=dict(id=j,w=w,loss=float(loss[j]),gains=[],ll=0.,ys=0,eligible=False)

class Agent(p.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s29'):
   s=self.s29;q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);h=x.dot(s['base'],v)
   if s['kind']=='dense':return a.pfull(s['w'],v),f,z
   if s['kind']=='linear':return x.sigmoid(x.dot(s['w'],v)),f,z
   k=s['active'];b=s['bank'][k] if k>=0 else [s['pending']['id'],s['pending']['w']];return predict(h,prod(v),b[0],b[1]),f,z
  return super().score(j,w,c)
 def update29(self,v,y):
  if not hasattr(self,'s29'):return self.update28(v,y)
  s=self.s29;s['tick']+=1;k=s['kind'];u=prod(v);h=x.dot(s['base'],v)
  if k in ('dense','linear'):
   F=a.fullfeat(v) if k=='dense' else v;pr=x.sigmoid(x.dot(s['w'],F));s['w']=[b+.08*((y-pr)*f-.0005*b) for b,f in zip(s['w'],F)];s['work']+=len(F);return
  ps=[predict(h,u,j,w) for j,w in s['bank']];s['work']+=6+len(ps);old=s['active'];ref=min(range(len(ps)),key=lambda i:s['loss'][i]);p0=ps[ref]
  s['loss']=[.92*b+.08*(q-y)**2 for b,q in zip(s['loss'],ps)]
  if k=='grow':
   s['rows']=(s['rows']+[v+[y]])[-48:];pend=s['pending']
   if pend is not None:
    q=predict(h,u,pend['id'],pend['w']);s['work']+=1;pend['loss']=.92*pend['loss']+.08*(q-y)**2;pend['gains'].append((p0-y)**2-(q-y)**2);pend['ll']+=p.loglik(y,q);pend['ys']+=y
    if old==-1:s['temporary_steps']+=1
    n=len(pend['gains'])
    if n%16==0:pend['eligible']=bool(loge(pend)>=math.log(8) and np.mean(pend['gains'])>.01)
    if n==96:
     le=loge(pend);g=np.asarray(pend['gains']);ok=bool(le>=math.log(20*s['tries']*(s['tries']+1)) and g.mean()>.006 and g.reshape(2,48).mean(1).min()>0);rec=[s['tick'],pend['id'],pend['w'],le,float(g.mean())]
     if ok:s['bank'].append([pend['id'],pend['w']]);s['loss'].append(pend['loss']);s['births'].append(rec)
     else:s['rejects'].append(rec)
     s['pending']=None
   elif len(s['bank'])<5 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  L=s['loss'];pend=s['pending'];j=min(range(len(L)),key=lambda i:L[i]);best=j
  if pend is not None and pend['eligible'] and pend['loss']<L[j]:best=-1
  if old==-1 and not(pend is not None and pend['eligible']):old=j
  loss=lambda j:pend['loss'] if j==-1 else L[j]
  if loss(old)-loss(best)>.008:old=best
  s['switches']+=int(s['active']!=old);s['active']=old

def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s29 if hasattr(ag,'s29') else ag.s28
 s['rows']=[];s['pending']=None;s['loss']=[.25]*len(s['bank']);s['active']=0
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];out=[];tm=time.process_time();(c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s29 if hasattr(ag,'s29') else ag.s28
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=s['bank'][j0][0] if j0>=0 else s['pending']['id'];nlinks=len(s['bank'])+int(s['pending'] is not None)
  dec,f,e=ag.choose28(C,V,R);j=dec[0];z=ag.observe(dec,Y[j],False);ag.update29(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state();assert ag.model25==d['model25']
 if 's29' in d:assert ag.s28==d['s28']
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()) if s['kind'] not in ('dense','linear') else len(s['w']),work=(s['work']-W)/n,params=len(s['w']) if s['kind'] in ('dense','linear') else 6+len(s['bank']),bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T)
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores

def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92401001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92401001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased')):
  _,_,z=rollout(p0,i,92402001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92410001),('audit',92420001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T28'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28']
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s29']['bank']),train_ids=g['s29']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  res[phase]=dict(checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 checks=dict(noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(4,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T28'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
