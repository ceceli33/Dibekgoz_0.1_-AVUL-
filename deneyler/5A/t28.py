import t27 as a,t26 as m,t25 as t
from t27 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,t06,D,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T28'; ARMS=('grow','parent','fullbank','signedbank','dense')
CONDS=('switch','stable','lure','reverse','null','biased','linear')
def env(i,seed,n,kind):
 if kind=='linear':return m.world(i,seed,n,'linear'),[0,n],[0]
 data,cuts,phase=a.env(i,seed,n,'switch' if kind=='reverse' else 'null' if kind=='biased' else kind)
 c,v,y,r=data
 if kind=='biased':y=(np.random.default_rng(seed+717).random((n,2))<.8).astype(int).tolist()
 if kind=='reverse':
  # The environment alone rotates channels, then negates one signal-bearing channel.
  old=int(read_state(BASE/'T27'/f'accepted{8701+i}.json.gz')['model25']['ids'][0]);bit=pairs[old][0]-3
  for l,h,k in zip(cuts,cuts[1:],phase):
   if k:
    for z in v[l:h]:
     for q in z:q[(bit+k)%3]*=-1
 return (c,v,y,r),cuts,phase

def prod(v):return [v[i]*v[j] for i,j in pairs]
def pred(z,u,w):return x.sigmoid(z+u*w)
def loglik(y,p):return math.log(max(1e-12,p if y else 1-p))
def state(a,arm):
 g=a.model25; j=g['ids'][0];w=g['b'][-1];keys=[[j,w]]
 if arm in ('fullbank','signedbank'):
  keys += [[k,w] for k in range(6) if k!=j]
  if arm=='signedbank':keys += [[k,-w] for k in range(6)]
 dense=g['b'][:6]+[0.]*7;dense[6+j]=w
 return dict(kind=arm,base=g['b'][:6],bank=keys,loss=[.25]*len(keys),active=0,pending=None,rows=[],tick=0,tries=0,births=[],rejects=[],switches=0,work=0,temporary_steps=0,w=dense)

def fit_scalar(Z,U,Y):
 w=0.
 for _ in range(10):
  q=t.sig(Z+w*U);d=(np.sum((q-Y)*U)+2*w)/(np.sum(q*(1-q)*U*U)+2);w-=d
  if abs(d)<1e-8:break
 return float(w)

def choose_proposal(s):
 A=np.asarray(s['rows']);X,Y=A[:,:6],A[:,6];Z=X@np.asarray(s['base']);U=np.asarray([prod(v) for v in X]);r=[]
 ref=min(float(np.mean((t.sig(Z+U[:,j]*w)-Y)**2)) for j,w in s['bank'])
 linear=m.fit(X,Y,[]);lp=m.pred(linear,X);ref=min(ref,float(np.mean((lp-Y)**2)))
 for j in range(6):
  w=fit_scalar(Z,U[:,j],Y)
  if any(k==j and w*b>0 for k,b in s['bank']):continue
  q=t.sig(Z+U[:,j]*w);gain=ref-float(np.mean((q-Y)**2));r.append((gain,j,w))
 if not r:return
 gain,j,w=max(r)
 if gain<=.012:return
 s['tries']+=1;s['pending']=dict(id=j,w=w,linear=linear['b'],loss=float(np.mean((t.sig(Z+U[:,j]*w)-Y)**2)),gains=[],ll=0.,ys=0)

class Agent(m.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s28'):
   s=self.s28;q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);u=prod(v)
   if s['kind']=='dense':return a.pfull(s['w'],v),f,z
   h=x.dot(s['base'],v);k=s['active'];b=s['bank'][k] if k>=0 else [s['pending']['id'],s['pending']['w']]
   return pred(h,u[b[0]],b[1]),f,z
  return super().score(j,w,c)
 def choose28(self,c,v,r):
  self.ctx25=v
  try:
   d,_,e=self.decision(c,r);j=d[0];q=t.prev19.Agent.score(self,j,d[3],c[j])[0]
   return d,a.vfeat(q,c[j],v[j]),int(e)
  finally:del self.ctx25
 def update28(self,v,y):
  s=self.s28;s['tick']+=1;k=s['kind'];u=prod(v);h=x.dot(s['base'],v)
  if k=='parent':return
  if k=='dense':
   F=a.fullfeat(v);p=x.sigmoid(x.dot(s['w'],F));s['w']=[b+.08*((y-p)*f-.0005*b) for b,f in zip(s['w'],F)];s['work']+=len(F);return
  ps=[pred(h,u[j],w) for j,w in s['bank']];s['work']+=6+len(ps)
  old=s['active'];ref=min(range(len(ps)),key=lambda i:s['loss'][i]);p0=ps[ref]
  s['loss']=[.92*b+.08*(p-y)**2 for b,p in zip(s['loss'],ps)]
  if k=='grow':
   s['rows']=(s['rows']+[v+[y]])[-48:];pend=s['pending']
   if pend is not None:
    q=pred(h,u[pend['id']],pend['w']);q0=x.sigmoid(x.dot(pend['linear'],v));s['work']+=7
    pend['loss']=.92*pend['loss']+.08*(q-y)**2;pend['gains'].append([(p0-y)**2-(q-y)**2,(q0-y)**2-(q-y)**2]);pend['ll']+=loglik(y,q);pend['ys']+=y
    if old==-1:s['temporary_steps']+=1
    if len(pend['gains'])==96:
     N=96;Y=pend['ys'];p=Y/N;ll0=Y*math.log(p) if Y else 0.;ll0+=(N-Y)*math.log(1-p) if Y<N else 0.;le=pend['ll']-ll0;g=np.asarray(pend['gains'])
     ok=bool(le>=math.log(20*s['tries']*(s['tries']+1)) and g.mean(0).min()>.006 and g.reshape(2,48,2).mean(1).min()>0)
     rec=[s['tick'],pend['id'],pend['w'],le,g.mean(0).tolist()]
     if ok:
      s['bank'].append([pend['id'],pend['w']]);s['loss'].append(pend['loss']);s['births'].append(rec)
     else:s['rejects'].append(rec)
     s['pending']=None
     if old==-1:old=min(range(len(s['bank'])),key=lambda i:s['loss'][i])
   elif len(s['bank'])<4 and len(s['rows'])==48 and s['tick']%16==0:choose_proposal(s)
  L=s['loss'];pend=s['pending'];j=min(range(len(L)),key=lambda i:L[i]);best=j
  if pend is not None and pend['loss']<L[j]:best=-1
  loss=lambda j:pend['loss'] if j==-1 else L[j]
  if loss(old)-loss(best)>.008 or (old==-1 and pend is None):old=best
  s['switches']+=int(s['active']!=old);s['active']=old

def init(i,arm):
 p=read_state(BASE/'T27'/f'accepted{8701+i}.json.gz');ag=Agent.restore(p);ag.reset();ag.s28=state(ag,arm);return ag.state()
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s28
 # At a new evaluation world, retain all permanent learned weights; clear short history.
 if s['tick'] and not cut:pass
 s['rows']=[];s['pending']=None;s['loss']=[.25]*len(s['bank']);s['active']=0
 startbirth=len(s['births']);startswitch=s['switches'];startwork=s['work'];starttemp=s['temporary_steps'];out=[];tm=time.process_time()
 (c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s28
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=s['bank'][j0][0] if j0>=0 else s['pending']['id'];nlinks=len(s['bank'])+int(s['pending'] is not None)
  dec,f,e=ag.choose28(C,V,R);j=dec[0];z=ag.observe(dec,Y[j],False);ag.update28(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state();assert ag.model25==d['model25']
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-startbirth,switches=s['switches']-startswitch,links=float(A[:,6].mean()) if s['kind']!='dense' else 7.,work=(s['work']-startwork)/n,params=len(s['w']) if s['kind']=='dense' else 6+len(s['bank']),bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-starttemp)
 if kind=='switch':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores

def worker(i):
 k=8701+i;states={};scores={};train={};p=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92351001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':
   b,B,_=rollout(p,i,92351001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','linear')):
  _,_,z=rollout(p,i,92352001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92360001),('audit',92370001)]:
  scores[phase]={}
  for arm,d in states.items():
   scores[phase][arm]={}
   for j,kind in enumerate(CONDS):
    n=2048 if kind in ('switch','reverse') else 1024;seed=b+i+100*j;st,A,z=rollout(d,i,seed,n,kind)
    if arm=='grow' and kind=='switch':
     for args in [dict(cut=True),dict(mirror=True),dict(change=A[:,0])]:
      st2,B,_=rollout(d,i,seed,n,kind,**args);assert np.array_equal(A,B)
      if not args.get('mirror'):assert st==st2
    scores[phase][arm][kind]=z
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T27'/f'accepted{k}.json.gz');assert all(g[x]==orig[x] for x in ('model25','cells','base')) or (g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'])
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(m.Agent.restore(orig),data))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s28']['bank']),train_ids=g['s28']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['switch']-v['switch'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['switch'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['switch']['links'] for r in rows])) for k in ARMS}
  efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['switch']['novel_water'] for r in rows])) for k in ARMS}
  recall=sum(r['scores'][phase]['grow']['switch']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,lure=float((g['lure']-M['parent']['lure']).mean())>=-.01,reverse=float((g['reverse']-M['parent']['reverse']).mean())>=0,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  res[phase]=dict(checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['switch']['cpu'] for r in rows])) for k in ARMS})
 checks=dict(noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','linear')),growth=sum(r['train_bank']>1 for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(4,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T27'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
