import t08 as a8
from t08 import h,x,tape
from nursery import *
P=BASE/'T09'
PLAN='7e164df28d43e0dd9183bb9704d9f7d99d3232b600925cec252dca4685fe6058'
SC=['lasting','brief','opposite','long','fast']
def env(seed,n,s):
 rng=np.random.default_rng(seed+31819)
 t=int(rng.integers(72,112))
 c,y,r=tape(seed,n,'fast' if s in ['lasting','brief','train'] else s)
 if s=='train':
  j=t
  while j<n:
   for l in range(j,min(n,j+int(rng.choice([8,96])))):c[l]=[1-k for k in c[l]]
   j+=int(rng.integers(152,237))
 if s in ['lasting','brief']:
  for l in range(t,n if s=='lasting' else t+8):c[l]=[1-k for k in c[l]]
 return (c,y,r),t
def regress(log):
 z,p,q,y=np.array(log).T
 X=np.column_stack((np.ones_like(z),z));b=np.zeros(2)
 for _ in range(100):
  v=1/(1+np.exp(-X@b))
  b-=.25*(X.T@((p+v*(q-p)-y)*v*(1-v)*(q-p))+.25*b)
 return b.tolist()
class Agent(a8.Agent):
 def reset(self):
  super().reset();self.tau=[[0.]*3 for _ in range(2)];self.prog=0.
 def score(self,j,w,c):
  p,f,z=super().score(j,w,c)
  if not z:return p,f,z
  v,o,g,l=z;est=[]
  m=x.sigmoid(self.route[0]+self.route[1]*self.gain)
  for b,d,e in self.tau:
   feat=[v[0],v[0]*(e-b*d),v[2]]
   u=x.sigmoid(x.logodds(o)+sum(t*feat[i] for i,t in self.links))
   est.append(u+m*(l-u))
  fast,slow=est
  gate=x.sigmoid(self.delay[0]+self.delay[1]*self.prog)
  q={'fast':fast,'slow':slow,'parent':p,'half':(fast+slow)/2,'grow':slow+gate*(fast-slow)}[self.arm9]
  return q,f,(*z,slow,fast)
 def observe(self,d,y,learn):
  j,q,f,w,z,c=d
  if not z:return super().observe(d,y,False)
  res=super().observe((j,q,f,w,z[:4],c),y,False)
  self.prog=.94*self.prog+(z[4]-y)**2-(z[5]-y)**2
  s=z[0][0];v=2*y-1
  for k,r in enumerate([.22,.035]):self.tau[k]=[(1-r)*b+r*t for b,t in zip(self.tau[k],[s,v,s*v])]
  return res
def train(i,cut=False):
 a=Agent.restore(read_state(BASE/'T08'/f'accepted{8701+i}.json.gz'))
 a.tau=[[a.es,a.ey,a.eprod] for _ in range(2)];a.prog=0.;a.delay=[0.,0.];a.arm9='parent';log=[]
 for t,(c,y,r) in enumerate(zip(*env(9090001+i,4096,'train')[0])):
  if cut and t in [71,2946]:
   d,log=json.loads(dumps([a.state(),log]));a=Agent.restore(d)
  d=a.decision(c,r)[0];b=y[d[0]];log.append([a.prog,*d[4][-2:],b]);a.observe(d,b,False);a.total+=1
 out={}
 for k in ['grow','fast','slow','half','parent']:
  a.arm9=k;a.delay=regress(log) if k=='grow' else [0.,0.]
  a.params=29+len(a.nodes)*5+len(a.links)+2+9+2*(k=='grow');out[k]=a.state()
 return out
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();before=dumps(a.state());rows=[]
 for seed in range(9091001+i*4,9091005+i*4):
  for s in SC:
   data,t=env(seed,256,s)
   L=a8.run(a,data);R=a8.run(a,data,1)
   assert np.array_equal(L[:,1:],R[:,1:]) and (L[:,0]+R[:,0]==1).all()
   if s=='lasting':prefix=L[:t+8]
   if s=='brief':
    assert np.array_equal(prefix,L[:t+8])
    for j,b in zip(L[:,0],data[1]):b[1-int(j)]^=1
    assert np.array_equal(L,a8.run(a,data))
   rows.append([L[t:t+32,2].mean(),L[t:t+8,2].mean(),L[t+8:t+24,2].mean(),*L[:,2:6].mean(0)])
 a.reset();assert dumps(a.state())==before
 return dict(old=old,raw=np.array(rows).tolist(),means=np.array(rows).reshape(4,5,7).mean(0).tolist())
def decide(r):
 m={k:np.array([a['arms'][k]['metrics']['means'] for a in r]) for k in r[0]['arms']}
 s={k:v[:,:2,0].mean(1) for k,v in m.items()}
 v=s['grow']-s['parent'];e=(m['grow']-m['parent']).mean(0)
 checks=[v.mean()>=.01,(v>0).sum()>=6,e[:2,0].min()>=-.01,v[0]>=0,e[:2,3].mean()>=-.01,e[2:,3].mean()>=-.01,all(a['arms']['grow']['metrics']['old']==a['arms']['parent']['metrics']['old'] for a in r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary={k:[float(q.mean()),int((s['grow']>q).sum()),*m[k][:,:2,0].mean(0).tolist(),float(m[k][:,2:,3].mean())] for k,q in s.items()},delta=v.tolist())
def one(i):return h.worker(i,globals())
if __name__=='__main__':h.run(globals())
