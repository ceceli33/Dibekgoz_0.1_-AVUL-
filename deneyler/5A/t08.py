from t07 import Agent as Base, SC,tape,x,h
from nursery import *
P=BASE/'T08'
PLAN='779159a9899a8b6ba76a09e4652cf9569c84fea3af4a87ddf1f0b867f3304f3a'
class Agent(Base):
 def reset(self):
  super().reset();self.cursor=0;self.done=False
 def decision(self,c,r):
  w=max(0,self.b.water-1)
  z=[self.score(j,w,c[j]) for j in [0,1]]
  i=int(r[1]<.5) if z[0][0]==z[1][0] else int(z[1][0]>z[0][0])
  hi,lo=z[i][0],z[1-i][0];m=self.b.memory[1-i]
  v=[1.,hi-lo,lo,w/8,math.tanh(m.age/8),m.bored(),m.slow-m.fast,abs(z[1-i][2][2]-z[1-i][2][3])]
  t=self.cursor%16
  if not t:self.done=False
  if self.policy=='parent':return self.choose(c,r),v,False
  if self.policy=='train':flip=r[0]<.125
  elif self.policy=='greedy':flip=False
  else:
   prob={'random':1/(16-t),'gap':float(hi-lo<.08),'grow':float(x.dot(v,self.coef)>=self.threshold)}[self.policy]
   flip=not self.done and (r[0]<prob or t==15)
  self.done|=flip;self.cursor+=1
  j=i^int(flip);p,f,k=z[j]
  return (j,p,f,w,k,c[j]),v,flip
def train(i,cut=False):
 a=Agent.restore(read_state(BASE/'T07'/f'accepted{i+8701}.json.gz'))
 a.policy='train';a.cursor=0;a.done=False
 rows=[]
 for j,(c,y,r) in enumerate(zip(*tape(8080001+i,8192,'train'))):
  if cut and j in [832,5007]:
   d,rows=json.loads(dumps([a.state(),rows]));a=Agent.restore(d)
  d,v,e=a.decision(c,r);obs=a.observe(d,y[d[0]],False);rows.append(v+[int(e),obs[2]]);a.total+=1
 m=np.asarray(rows);y=np.convolve(m[:,-1],np.ones(8)/8,'valid')
 X=m[:-7,:8];u=m[:-7,8]
 def reg(k):
  A=X[u==k];return np.linalg.solve(A.T@A+np.eye(8)*2,A.T@y[u==k])
 coef=reg(1)-reg(0);out={}
 for k in ['grow','random','parent','greedy','gap']:
  a.policy=k;a.coef=coef.tolist() if k=='grow' else [0.]*8;a.threshold=float(np.quantile(X@coef,.875)) if k=='grow' else 0.;a.params=29+len(a.nodes)*5+len(a.links)+2+9*(k=='grow')
  out[k]=a.state()
 return out
def run(a,data,m=0):
 a.reset();logs=[]
 for c,y,r in zip(*data):
  d,v,e=a.decision(c[::-1] if m else c,(r[0],1-r[1] if m else r[1]))
  logs.append(a.observe(d,y[d[0]^m],False)+[int(e),int(v[1]==0)])
 b=np.array(logs)
 if a.policy in ['grow','random','gap']:assert (b[:,6].reshape(-1,16).sum(1)==1).all()
 return b
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();start=dumps(a.state());rows=[]
 for seed in range(8081001+4*i,8081005+4*i):
  for s in SC:
   c,y,r=tape(seed,256,s);z=run(a,(c,y,r));l=run(a,(c,y,r),1)
   assert np.array_equal(z[:,1:],l[:,1:]) and (z[:,0]+l[:,0]==1).all()
   if s=='one':
    for j,b in zip(z[:,0],y):b[1-int(j)]^=1
    assert np.array_equal(z,run(a,(c,y,r)))
   rows.append([*z[:,2:6].mean(0),float(z[:,6]@z[:,2]/16),float((1-z[:,6])@z[:,2]/16),float(z[:,6]@z[:,7])])
 a.reset();assert dumps(a.state())==start
 return dict(raw=np.array(rows).tolist(),means=np.array(rows).reshape(4,8,7).mean(0).tolist(),old=old)
def decide(r):
 a={k:np.array([d['arms'][k]['metrics']['means'] for d in r]) for k in r[0]['arms']}
 m={k:v[:,:4,0].mean(1) for k,v in a.items()}
 u={k:m['grow']-v for k,v in m.items()};g=u['parent'];old=(a['grow'][:,4:7,0]-a['parent'][:,4:7,0]).mean()
 checks=[u['random'].mean()>=.005,g.mean()>=.003,(g>0).sum()>=6,g[0]>=0,old>=-.01,abs(a['grow'][:,7,0].mean()-.5)<=.03,all(d['arms']['grow']['metrics']['old']==d['arms']['parent']['metrics']['old'] for d in r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),old=float(old),summary={k:[float(v.mean()),int((u[k]>0).sum()),*a[k][:,:4,4:].mean((0,1)).tolist()] for k,v in m.items()})
def one(i):return h.worker(i,globals())
if __name__=='__main__':h.run(globals())
