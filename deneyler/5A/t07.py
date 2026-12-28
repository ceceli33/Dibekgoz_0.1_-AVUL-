import t06 as p,harness07 as h
from t06 import x,u,deepcopy
from nursery import *
P=BASE/'T07'
PLAN='0e6bfc6870d528d7372689b60cd7356c60fe2d31eff188641a961c0a9c556176'
SC=['opposite','one','long','short','fast','slow','partial','noise']
def tape(seed,n,s):
 c,y,r=u.tape(seed,n,'long' if s in ('opposite','one','train') else s)
 if s in ['opposite','one','train']:
  base=u.tape(seed,n,'fast')[0]
  rng=np.random.default_rng(seed+313131)
  j=int(rng.integers(2));k=0
  while k<n:
   mode=s if s!='train' else rng.choice(['long','one','opposite'])
   end=k+int(rng.integers(96,241))
   for t in range(k,min(n,end)):
    if mode=='one':c[t][j]=base[t][j]
    if mode=='opposite':c[t][j]^=1
   k=end
 return c,y,r
class Agent(p.Agent):
 def reset(self):
  super().reset();self.mem=[[0.]*3 for _ in range(2)];self.gain=0.
 def score(self,j,w,c):
  q,f,z=super().score(j,w,c)
  if z is None:return q,f,None
  es,ey,pr=self.mem[j];v,o=z
  loc=[v[0],v[0]*(pr-es*ey),v[2]]
  l=x.sigmoid(x.logodds(o)+sum(a*loc[b] for b,a in self.links))
  gate=x.sigmoid(self.route[0]+self.route[1]*self.gain)
  if self.side=='common':gate=0.
  if self.side=='local':gate=1.
  return q+gate*(l-q),f,(v,o,q,l)
 def observe(self,d,y,learn):
  j,q,f,w,z,c=d
  if z is None:return super().observe(d,y,False)
  v,o,g,l=z
  res=super().observe((j,q,f,w,(v,o),c),y,False)
  self.gain=.97*self.gain+(g-y)**2-(l-y)**2
  self.mem[j]=[.91*a+.09*b for a,b in zip(self.mem[j],[v[0],2*y-1,v[0]*(2*y-1)])]
  return res
def train(i,cut=False):
 a=Agent.restore(read_state(BASE/'T06'/f'accepted{8701+i}.json.gz'));a.route=[0.,0.];a.side='common';a.mem=[[0.]*3 for _ in range(2)];a.gain=0.
 log=[]
 for t,(c,b,r) in enumerate(zip(*tape(7070001+i,4096,'train'))):
  if cut and t in (71,2103):
   d,log=json.loads(dumps([a.state(),log]));a=Agent.restore(d)
  d=a.choose(c,r);y=b[d[0]];log.append([a.gain,*d[4][2:],y])
  a.observe(d,y,False);a.total+=1
 z,q,l,y=np.array(log).T
 out={}
 for k in ['grow','common','local','half','bias']:
  a.side=k;w=np.zeros(2)
  if k in ['grow','bias']:
   X=np.column_stack([np.ones_like(z),z if k=='grow' else z*0])
   for _ in range(180):
    v=1/(1+np.exp(-X@w));err=q+v*(l-q)-y
    w-=.25*(X.T@(err*v*(1-v)*(l-q))+.2*w)
  a.route=w.tolist();a.params=29+len(a.nodes)*5+len(a.links)+{'grow':2,'bias':1}.get(k,0)
  out[k]=a.state()
 return out
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();before=dumps(a.state());row=[]
 for seed in range(7071001+4*i,7071005+4*i):
  for s in SC:
   c,y,r=tape(seed,256,s)
   l=u.play(a,(c,y,r));q=u.play(a,(c,y,r),1)
   assert np.array_equal(l[:,1:],q[:,1:]) and (l[:,0]+q[:,0]==1).all()
   if s=='one':
    for j,b in zip(l[:,0],y):b[1-int(j)]^=1
    assert np.array_equal(l,u.play(a,(c,y,r)))
   row.append(l[:,2:].mean(0))
 a.reset();assert dumps(a.state())==before
 return dict(old=old,raw=np.array(row).tolist(),means=np.array(row).reshape(4,len(SC),4).mean(0).tolist())
def decide(r):
 m={k:np.array([a['arms'][k]['metrics']['means'] for a in r])[:,:,0] for k in r[0]['arms']}
 d={k:(m['grow']-v)[:,:2].mean(1) for k,v in m.items()};e=m['grow']-m['common'];v=d['common']
 checks=[v.mean()>=.015,(v>0).sum()>=7,v[0]>=0,e[:,2:4].mean()>=-.01,e[:,4:7].mean()>=-.01,abs(m['grow'][:,7].mean()-.5)<=.03,all(a['arms']['grow']['metrics']['old']==a['arms']['common']['metrics']['old'] for a in r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary={k:[float(a[:,:2].mean()),int((d[k]>0).sum()),float(a[:,2:4].mean()),float(a[:,4:7].mean()),float(a[:,7].mean())] for k,a in m.items()},delta=v.tolist())
def one(i):return h.worker(i,globals())
if __name__=='__main__':h.run(globals())
