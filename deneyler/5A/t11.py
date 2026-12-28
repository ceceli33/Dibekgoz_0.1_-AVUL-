from bench11 import *
P=BASE/'T11'
PLAN='0b44144b3b70b6296976d8134fdee298f35aa56ad6844703dae996e5517d7c21'
class Agent(a8.Agent):
 def score(self,j,w,c):
  if not isinstance(c,(list,tuple)):return super().score(j,w,c)
  bit,key=c;p,f,z=super().score(j,w,bit)
  b=self.store.get(str(key))
  if b is not None:p=x.sigmoid(b*(2*bit-1))
  return p,f,z
def learn(i,cut,seed,scale):
 a=base(i,10,Agent);a.store={};a.counts={}
 for t,(c,y,r) in enumerate(zip(*room(i,seed+i,128))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];v,k=c[j]
  a.counts.setdefault(str(k),[1,1])[int(v==y[j])]+=1
  a.observe(d,y[j],False);a.total+=1
 b={k:math.log(y/n) for k,(n,y) in a.counts.items()};del a.counts
 keys=sorted(b);out={};N=a.params
 for k in ['grow','fixed','sign','shift','parent']:
  a.store={}
  for j,v in b.items():
   if k=='parent' or (k in ('grow','shift') and abs(v)<=.25):continue
   key=keys[(keys.index(j)+1)%len(keys)] if k=='shift' else j
   a.store[key]=math.copysign(1,v) if k=='sign' else v*scale
  a.params=N+len(a.store);out[k]=a.state()
 return out
def dev(i):
 d=learn(i,False,11101001,1)['grow'];z=[]
 for scale in [1.,.5]:
  a=Agent.restore(d);a.store={k:v*scale for k,v in a.store.items()}
  z.append([roll(a,room(i,11102001+i,24,s))[:,2].mean() for s in ['plain','lure']])
 return z
def train(i,cut=False):return learn(i,cut,11103001,SCALE)
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,room(i,11104001+i,64,s),32,s=='plain') for s in ['plain','lure']}
 c,y,r=room(i,11104001+i,8,'new');bare=([[v for v,j in b] for b in c],y,r)
 assert np.array_equal(roll(a,(c,y,r)),roll(base(i,10,a8.Agent),bare))
 a.reset();assert before==dumps(a.state())
 return dict(old=x.old(a,i),**out)
def decide(r):
 m,s=summary(r,['plain','lure']);v=m['grow']-m['parent'];g=v[:,0,0]
 checks=[g.mean()>=.015,(g>0).sum()>=7,g[0]>=0,v[:,0,1].mean()>=.03,(m['grow']-m['shift'])[:,0,0].mean()>=.03,v[:,1,0].mean()>=-.01,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
SCALE=1.
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=(0,2)))
 else:h.run(globals())
