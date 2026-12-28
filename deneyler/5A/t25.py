"""T25: real learned residual units; all training is on chosen outcomes."""
from t19 import *
import t19 as prev19, resource
from scipy.optimize import minimize
P=BASE/'T25'
D=6 # intercept, parent score, cue, 3 new raw sensory bits
CONDS=('static','move','novel','degraded','null')
ARMS=('grow','parent','linear','fixedmatch','fixed4','poly','ablate')
def sig(a):return 1/(1+np.exp(-np.clip(a,-40,40)))
def feature(q,bit,v):return np.array([1.,np.clip(x.logodds(q),-4,4)/4,2*bit-1,*v],float)
def poly(X):
 return np.column_stack([X,*[X[:,i]*X[:,j] for i in range(2,D) for j in range(i+1,D)],X[:,3]*X[:,4]*X[:,5]])
def predict(model,X):
 if model['kind']=='poly': return sig(poly(X)@np.asarray(model['b']))
 z=X@np.asarray(model['b'])
 for w,v in model['units']:z+=v*np.tanh(X@np.asarray(w))
 return sig(z)
def fitlin(X,Y,pol=False):
 A=poly(X) if pol else X
 w=t06.fit(A,np.zeros(len(X)),Y)
 return dict(kind='poly' if pol else 'net',b=w.tolist(),units=[])
def fitnet(X,Y,rng,n,base=None):
 # Train all incoming and outgoing weights of each new tanh; old residual units frozen.
 X=np.ascontiguousarray(X);Y=np.asarray(Y);N=len(Y)
 b=fitlin(X,Y) if base is None else deepcopy(base)
 offset=np.asarray(b['b'])@X.T
 for w,v in b['units']:offset+=v*np.tanh(X@np.asarray(w))
 if n==0:return b
 # Same objective for grow and fixed; fixed has trainable linear skip, grow preserves previous coefficients.
 linear=base is None
 def calc(p):
  a=p[:D] if linear else np.zeros(D); W=p[D:D+n*D].reshape(n,D);v=p[D+n*D:]
  H=np.tanh(X@W.T);z=offset+X@a+H@v;Q=sig(z);e=Q-Y
  loss=np.mean(np.logaddexp(0,z)-Y*z)+.0004*np.dot(p,p)
  grad=np.r_[(X.T@e/N if linear else np.zeros(D)),(((e[:,None]*v)*(1-H*H)).T@X/N).ravel(),H.T@e/N]+.0008*p
  return loss,grad
 best=None
 for _ in range(3):
  p0=np.r_[np.zeros(D),rng.normal(0,.8,n*D),rng.normal(0,.3,n)]
  r=minimize(calc,p0,jac=True,method='L-BFGS-B',options={'maxiter':90,'ftol':1e-10})
  if best is None or r.fun<best.fun:best=r
 z=best.x
 if linear:b['b']=(np.asarray(b['b'])+z[:D]).tolist()
 b['units'] += [[w.tolist(),float(v)] for w,v in zip(z[D:D+n*D].reshape(n,D),z[D+n*D:])]
 return b
class Agent(prev19.Agent):
 def score(self,j,w,c):
  q,f,z=super().score(j,w,c)
  if hasattr(self,'ctx25') and getattr(self,'model25',None) is not None:
   v=[1.,max(-4.,min(4.,x.logodds(q)))/4,2*c[0]-1,*self.ctx25[j]];m=self.model25
   if m['kind']=='poly':v += [v[i]*v[k] for i in range(2,D) for k in range(i+1,D)]+[v[3]*v[4]*v[5]]
   q=x.sigmoid(x.dot(m['b'],v)+sum(o*math.tanh(x.dot(w,v)) for w,o in m['units']))
  return q,f,z
 def choose25(self,c,v,r):
  assert not hasattr(self,'ctx25')
  self.ctx25=v
  try:return self.decision(c,r)[0]
  finally:del self.ctx25

def world(i,seed,n,kind):
 rng=np.random.default_rng(seed);cr=np.random.default_rng(19100001+i)
 if kind=='novel':cr=np.random.default_rng(seed+127)
 centers=cr.integers(0,65536,8).tolist();sign=cr.permutation([0,1]*4).tolist()
 lat=(np.cumsum(rng.random((n,8))<.17,axis=0)%2).astype(int)
 reward=(rng.random((n,8))<(.16+.68*lat)).astype(int)
 cue=(lat^(rng.random((n,8))<.20)).astype(int)
 first=rng.integers(0,2,(n,8));sense=(lat^(rng.random((n,8))<.10)).astype(int)
 second=(first^sense) if kind!='linear' else sense
 third=rng.integers(0,2,(n,8));ctx=2*np.stack([first,second,third],-1)-1
 if kind=='degraded':ctx*=1-2*(rng.random(ctx.shape)<.12).astype(int)
 if kind=='null':reward=rng.integers(0,2,(n,8))
 noise=((rng.random((n,2,16))<.06)@(2**np.arange(16))).tolist();r=rng.random((n,2)).tolist()
 c=[];v=[];y=[]
 for t in range(n):
  if t%32==0:ids=rng.choice(8,2,replace=False).tolist()
  j=ids[::-1] if kind!='static' and (t//3)%2 else ids
  c.append([(int(cue[t,k]^sign[k]),65536+(centers[k]^noise[t][l])) for l,k in enumerate(j)])
  v.append(ctx[t,j,:].tolist());y.append(reward[t,j].tolist())
 return c,v,y,r

def collect(i,seed,kind='train',cut=False,n=8192):
 a=Agent.restore(read_state(BASE/'T24'/f'accepted{8701+i}.json.gz'));a.reset();rows=[]
 for t,(c,v,y,r) in enumerate(zip(*world(i,seed,n,kind))):
  if t and t%32==0:a.reset()
  if cut and t in (117,2039,6101):a=Agent.restore(json.loads(dumps(a.state())))
  d=a.choose25(c,v,r);j=d[0];rows.append([*feature(d[1],c[j][0],v[j]),y[j]])
  a.observe(d,y[j],False);a.total+=1
 return a.state(),np.array(rows)
def grow(rows,seed):
 X,Y=rows[:,:D],rows[:,D];rng=np.random.default_rng(seed)
 m=fitlin(X[:2048],Y[:2048]);events=[];bank=[]
 for s in range(2048,8192,1536):
  end=s+1024;tail=s+1536
  new=fitnet(X[:end],Y[:end],rng,1,m)
  lin=fitlin(X[:end],Y[:end]);dl=(predict(m,X[:end])-Y[:end])**2-(predict(new,X[:end])-Y[:end])**2
  V,T=X[end:tail],Y[end:tail];p0=predict(m,V);p1=predict(new,V);p2=predict(lin,V)
  delta=(p0-T)**2-(p1-T)**2;gain2=np.mean((p2-T)**2-(p1-T)**2)
  ok=bool(dl.mean()>.004 and delta.mean()>.004 and delta.reshape(4,128).mean(1).min()>0 and gain2>.002)
  events.append(dict(step=tail,train_gain=float(dl.mean()),future_gain=float(delta.mean()),vs_linear=float(gain2),blocks=delta.reshape(4,128).mean(1).tolist(),accepted=ok))
  bank.append(new)
  if ok:m=new
 return m,events,bank

def train(i,seed,cut=False):
 t=time.process_time();state,rows=collect(i,seed,'train',cut);X,Y=rows[:,:D],rows[:,D]
 m,events,bank=grow(rows,seed+100)
 mods={'grow':m,'parent':None,'linear':fitlin(X,Y),'fixedmatch':fitnet(X,Y,np.random.default_rng(seed+201),len(m['units'])),'fixed4':fitnet(X,Y,np.random.default_rng(seed+202),4),'poly':fitlin(X,Y,True),'ablate':dict(kind='net',b=m['b'],units=[])}
 # separate noise and linear controls; identical proposal rules, no candidate uses their rewards
 _,noise=collect(i,seed+500,'null',n=8192);nm,ne,nb=grow(noise,seed+600)
 _,linear=collect(i,seed+700,'linear',n=8192);lm,le,lb=grow(linear,seed+800)
 return state,mods,dict(events=events,proposals=bank,noise_events=ne,linear_events=le,noise_model=nm,linear_model=lm,noise_n=len(nm['units']),linear_n=len(lm['units']),training_rows_sha=hashlib.sha256(rows.tobytes()).hexdigest(),cpu=time.process_time()-t)
def run(state,m,i,seed,kind,n=2048,mirror=False,cut=False,change=None):
 a=Agent.restore(deepcopy(state));a.model25=deepcopy(m);a.reset();initial=dumps(a.state());out=[];t0=time.process_time()
 c,v,y,r=world(i,seed,n,kind)
 if change is not None:
  for j,k in enumerate(change):y[j][1-k]^=1
 for t,(c,v,y,r) in enumerate(zip(c,v,y,r)):
  if t and t%32==0:a.reset()
  if cut and t in (119,1199):a=Agent.restore(json.loads(dumps(a.state())))
  if mirror:c=c[::-1];v=v[::-1];y=y[::-1];r=(r[0],1-r[1])
  d=a.choose25(c,v,r);j=d[0];z=a.observe(d,y[j],False)
  out.append([j^int(mirror),z[1],z[2],z[3]])
 a.reset();assert dumps(a.state())==initial
 A=np.asarray(out);return A,dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-t0)
def oldcheck(state,m,i):
 a=Agent.restore(deepcopy(state));a.model25=deepcopy(m);b=prev19.Agent.restore(read_state(BASE/'T24'/f'accepted{8701+i}.json.gz'))
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s)
  assert np.array_equal(roll(a,data),roll(b,data))
 assert old(a,i)==old(b,i)
 return True

def worker(i,seed,blind,n=2048):
 k=8701+i;state,mods,aux=train(i,seed+i)
 # exact chosen-outcome replay with actual restoration; no second fit required
 dup,rows=collect(i,seed+i,cut=True);assert state==dup and hashlib.sha256(rows.tobytes()).hexdigest()==aux['training_rows_sha']
 orig=read_state(BASE/'T24'/f'accepted{k}.json.gz');assert state['base']['baby']['model']==orig['base']['baby']['model'] and state['cells']==orig['cells']
 scores={}
 for arm,m in mods.items():
  scores[arm]={}
  for j,s in enumerate(CONDS):
   a,z=run(state,m,i,blind+i+100*j,s,n)
   if arm=='grow' and s=='move':
    assert np.array_equal(a,run(state,m,i,blind+i+100*j,s,n,mirror=True)[0]);assert np.array_equal(a,run(state,m,i,blind+i+100*j,s,n,cut=True)[0]);assert np.array_equal(a,run(state,m,i,blind+i+100*j,s,n,change=a[:,0].astype(int))[0])
   scores[arm][s]=z
 assert oldcheck(state,mods['grow'],i)
 candidate=deepcopy(state);candidate['model25']=mods['grow'];candidate['params']+=D+len(mods['grow']['units'])*(D+1)
 restored=Agent.restore(candidate);assert restored.state()==candidate
 # exact old accepted rollback is a separate immutable full state, not just removal of new weights
 assert Agent.restore(orig).state()==orig
 if blind==92220001:
  save_state(P/f'candidate{k}.json.gz',candidate);save_state(P/f'bank{k}.json.gz',dict(models=mods,aux=aux))
 return dict(seed=k,metrics=scores,events=aux['events'],noise_n=aux['noise_n'],linear_n=aux['linear_n'],units=len(mods['grow']['units']),params=candidate['params'],bytes=len(dumps(candidate).encode()),cpu=aux['cpu'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,old_exact=True)
def decide(r):
 M={k:np.array([[v['metrics'][k][s]['water'] for s in CONDS] for v in r]) for k in ARMS}
 primary={k:v[:,:4].mean(1) for k,v in M.items()};d={k:primary['grow']-v for k,v in primary.items()}
 best=max(('linear','fixedmatch','fixed4','poly'),key=lambda k:primary[k].mean())
 def better(k,threshold):return bool(d[k].mean()>=threshold and (d[k]>0).sum()>=7)
 checks=dict(parent=better('parent',.02),strong=better(best,.02),ablation=better('ablate',.01),lead=bool(d['parent'][0]>=0),growth=sum(v['units']>0 for v in r)>=4,null_growth=sum(v['noise_n']>0 for v in r)<=1,null_reward=bool(abs(M['grow'][:,4].mean()-.5)<=.03),old=all(v['old_exact'] for v in r))
 return dict(accept=all(checks.values()),checks=checks,best=best,means={k:(100*v.mean(0)).tolist() for k,v in M.items()},primary={k:float(100*v.mean()) for k,v in primary.items()},deltas={k:[float(100*v.mean()),int((v>0).sum())] for k,v in d.items()},units=[v['units'] for v in r],noise_units=[v['noise_n'] for v in r],linear_units=[v['linear_n'] for v in r])
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 import sys
 mode=sys.argv[1] if len(sys.argv)>1 else 'main'
 if mode=='dev':seed,blind,n=92201001,92203001,1024
 else:seed,blind,n=92210001,92220001,2048
 import functools
 with ProcessPoolExecutor(4) as pool:r=list(pool.map(functools.partial(worker,seed=seed,blind=blind,n=n),range(8)))
 d=decide(r);(P/('dev.json' if mode=='dev' else 'results.json')).write_text(dumps(dict(rows=r,decision=d)))
 if mode!='dev':
  import shutil
  for k in SEEDS:
   src=P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T24'/f'accepted{k}.json.gz'
   shutil.copyfile(src,P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
