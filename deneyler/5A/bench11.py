from t10 import a8,x,h,roll,tape,deepcopy
from nursery import *
def base(i,turn,cls):
 return cls.restore(read_state(BASE/f'T{turn:02d}'/f'accepted{i+8701}.json.gz'))
def labels(i,offset=11100001):
 rng=np.random.default_rng(offset+i)
 return rng.permutation(16).tolist(),rng.permutation([0,1]*4).tolist()
def room(i,seed,n,kind='plain',L=32,offset=11100001):
 labels_,sig=labels(i,offset);rng=np.random.default_rng(seed+45678)
 c,y,r=tape(seed,n*L,'fast')
 for t in range(len(c)):
  if t%L==0:ids=rng.choice(8,2,replace=False).tolist()
  c[t]=[(v^sig[j]^int((kind=='lure' and 8<=t%L<16) or (kind=='reverse' and t%L>=8)),labels_[j+8*(kind=='new')]) for v,j in zip(c[t],ids)]
 return c,y,r
def probe(a,data,L,full=False):
 z=roll(a,data,L);assert (z[:,6].reshape(-1,16).sum(1)==1).all()
 if full:
  u=roll(a,data,L,1);assert np.array_equal(u[:,1:],z[:,1:]) and (z[:,0]+u[:,0]==1).all()
  y=deepcopy(data[1])
  for j,b in zip(z[:,0],y):b[1-int(j)]^=1
  assert np.array_equal(z,roll(a,(data[0],y,data[2]),L))
 v=z[:,2].reshape(-1,L)
 return [float(v.mean()),float(v[:,:8].mean()),float(v[:,8:16].mean()),float(v[:,16:].mean()),float(z[:,3].mean())]
def summary(r,keys):
 m={k:np.array([[d['arms'][k]['metrics'][s] for s in keys] for d in r]) for k in r[0]['arms']}
 return m,{k:[v.mean(0).tolist(),(m['grow'][:,:,0]>v[:,:,0]).sum(0).tolist()] for k,v in m.items()}
def checkold(r):
 return all(d['arms']['grow']['metrics']['old']==d['arms']['parent']['metrics']['old'] for d in r)
def start(a,cut,t):
 if cut and t in (99,1509,3030):a=type(a).restore(json.loads(dumps(a.state())))
 if t and t%32==0:a.reset()
 return a
