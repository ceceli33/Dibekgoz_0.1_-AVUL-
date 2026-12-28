import t25 as t
from t25 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,t06
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor
import hashlib,json,shutil,resource
P=BASE/'T26'; pairs=list(combinations(range(2,6),2)); D=6
CONDS=t.CONDS; ARMS=('grow','parent','linear','fixedpair','fixedtanh','poly','ablate')
original_world=t.world
original_agent=t.Agent

def world(i,seed,n,kind):
 c,v,y,r=original_world(i,seed,n,kind)
 perm=np.random.default_rng(92250000+i).permutation(3)
 return c,np.asarray(v)[:,:,perm].tolist(),y,r

def features(X,ids):return np.column_stack([X,*[X[:,pairs[j][0]]*X[:,pairs[j][1]] for j in ids]])
def fit(X,Y,ids):
 A=features(X,ids);w=t06.fit(A,np.zeros(len(X)),Y)
 return dict(kind='bilinear',b=w.tolist(),ids=list(ids))
def pred(m,X):return t.sig(features(X,m['ids'])@m['b'])
def grow(rows):
 X,Y=rows[:,:D],rows[:,D];m=fit(X[:4096],Y[:4096],[]);events=[]
 for start,end in [(4096,5120),(6144,7168)]:
  base=fit(X[:start],Y[:start],m['ids']);e=Y[:start]-pred(base,X[:start]);unused=[j for j in range(len(pairs)) if j not in m['ids']]
  j=max(unused,key=lambda j:abs(float(np.mean(e*X[:start,pairs[j][0]]*X[:start,pairs[j][1]]))))
  new=fit(X[:start],Y[:start],m['ids']+[j]);V,T=X[start:end],Y[start:end]
  delta=(pred(base,V)-T)**2-(pred(new,V)-T)**2
  ok=bool(delta.mean()>.004 and delta.reshape(4,-1).mean(1).min()>0)
  events.append(dict(pair=list(pairs[j]),gain=float(delta.mean()),blocks=delta.reshape(4,-1).mean(1).tolist(),accepted=ok))
  m=new if ok else base
 return fit(X,Y,m['ids']),events
class Agent(original_agent):
 def score(self,j,w,c):
  m=getattr(self,'model25',None)
  if hasattr(self,'ctx25') and m is not None and m['kind']=='bilinear':
   q,f,z=t.prev19.Agent.score(self,j,w,c)
   v=t.feature(q,c[0],self.ctx25[j]).tolist()
   q=x.sigmoid(x.dot(m['b'],v+[v[pairs[k][0]]*v[pairs[k][1]] for k in m['ids']]))
   return q,f,z
  return super().score(j,w,c)
# reuse the audited T25 interaction/restore interface; T24 and T25 parents byte-identical
# monkeypatch only in this process, original files immutable
t.Agent=Agent;t.world=world

def worker(i):
 k=8701+i; state,rows=t.collect(i,92251001+i,'train');s2,r2=t.collect(i,92251001+i,'train',cut=True);assert state==s2 and np.array_equal(rows,r2)
 X,Y=rows[:,:D],rows[:,D];tm=time.process_time();g,events=grow(rows);gt=time.process_time()-tm
 tm=time.process_time();poly=t.fitlin(X,Y,True);pt=time.process_time()-tm
 m={'grow':g,'parent':None,'linear':fit(X,Y,[]),'fixedpair':fit(X,Y,np.random.default_rng(92255001+i).choice(len(pairs),len(g['ids']),replace=False).tolist()),'fixedtanh':t.fitnet(X,Y,np.random.default_rng(92256001+i),len(g['ids'])),'poly':poly,'ablate':dict(kind='bilinear',b=g['b'][:D],ids=[])}
 _,noise=t.collect(i,92252001+i,'null');ng,ne=grow(noise)
 _,linear=t.collect(i,92253001+i,'linear');lg,le=grow(linear)
 _,pr=t.collect(i,92254001+i,'linear',n=5120);px,py=pr[:,:D],pr[:,D]
 full=fit(px[:4096],py[:4096],g['ids']);short=fit(px[:4096],py[:4096],[])
 prune_gain=float(np.mean((pred(full,px[4096:])-py[4096:])**2-(pred(short,px[4096:])-py[4096:])**2));pruned=bool(g['ids'] and prune_gain>=-.001)
 recovery=json.loads(dumps(g));assert recovery==g
 orig=read_state(BASE/'T25'/f'accepted{k}.json.gz');assert state['cells']==orig['cells'] and state['base']['baby']['model']==orig['base']['baby']['model']
 candidate=deepcopy(state);candidate['model25']=g;candidate['params']+=len(g['b']);assert Agent.restore(candidate).state()==candidate
 assert t.oldcheck(candidate,g,i)
 scores={}
 for phase,b in [('main',92260001),('audit',92270001)]:
  scores[phase]={}
  for arm,model in m.items():
   scores[phase][arm]={}
   for j,kind in enumerate(CONDS):
    seed=b+i+j*100;a,z=t.run(state,model,i,seed,kind,n=1024)
    if arm=='grow' and kind=='move':
     assert np.array_equal(a,t.run(state,model,i,seed,kind,n=1024,mirror=True)[0]);assert np.array_equal(a,t.run(state,model,i,seed,kind,n=1024,cut=True)[0]);assert np.array_equal(a,t.run(state,model,i,seed,kind,n=1024,change=a[:,0].astype(int))[0]);assert np.array_equal(a,t.run(state,recovery,i,seed,kind,n=1024)[0])
    scores[phase][arm][kind]=z
 save_state(P/f'candidate{k}.json.gz',candidate);save_state(P/f'bank{k}.json.gz',dict(models=m,events=events,noise_events=ne,linear_events=le,pruned_model=short,prior=g,prune_full=full))
 row=dict(seed=k,scores=scores,events=events,ids=g['ids'],noise=len(ng['ids']),linear=len(lg['ids']),prune_gain=prune_gain,pruned=pruned,params=len(g['b']),bytes=len(dumps(candidate).encode()),fit_cpu=gt,poly_cpu=pt,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,old_exact=True)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'pairs',g['ids'],'prune',pruned,flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:np.array([[v['scores'][phase][k][s]['water'] for s in CONDS] for v in rows]) for k in ARMS}; B={k:np.array([[v['scores'][phase][k][s]['brier'] for s in CONDS] for v in rows]) for k in ARMS}
  m={k:v[:,:4].mean(1) for k,v in M.items()};d={k:m['grow']-v for k,v in m.items()};best=max(('linear','fixedpair','fixedtanh','poly'),key=lambda k:m[k].mean())
  better=lambda k,th:bool(d[k].mean()>=th and (d[k]>0).sum()>=7)
  efficient=bool(d[best].mean()>=-.005 and (d[best]>=-.01).sum()>=7 and np.mean([r['params'] for r in rows])<=.7*13 and (B['grow'][:,:4]-B['poly'][:,:4]).mean()<=.003 and m[best].mean()-m['poly'].mean()<=.005)
  checks=dict(parent=better('parent',.02),abl=better('ablate',.01),strong=better(best,.02) or efficient,lead=bool(d['parent'][0]>=0),null=bool(abs(M['grow'][:,4].mean()-.5)<=.03))
  res[phase]=dict(checks=checks,best=best,efficient=efficient,primary={k:float(v.mean()*100) for k,v in m.items()},brier={k:float(v[:,:4].mean()) for k,v in B.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in d.items()})
 checks=dict(noise=sum(r['noise']>0 for r in rows)<=1,linear=sum(r['linear']>0 for r in rows)<=1,prune=sum(r['pruned'] for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:rows=list(p.map(worker,range(8)))
 d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T25'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
