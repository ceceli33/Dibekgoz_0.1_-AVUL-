import t08 as a8,t06
from t08 import x,h,tape
from nursery import *
from copy import deepcopy
P=BASE/'T10'
PLAN='5bd7f4fdbd295b6f2bb2ca61220d4c17ea0e13340dfb83f62526abd709538828'
def tags(i):
 return np.random.default_rng(10100001+i).permutation([0,1]*4).tolist()
def room(i,seed,n,kind='plain',length=32):
 rng=np.random.default_rng(seed+190001);sig=tags(i)
 c,y,r=tape(seed,n*length,'fast')
 for t in range(len(c)):
  if t%length==0:ids=rng.choice(8,2,replace=False).tolist()
  c[t]=[(v^sig[j]^int(kind=='lure' and 8<=t%length<16),j+8*(kind=='new')) for v,j in zip(c[t],ids)]
 return c,y,r
class Agent(a8.Agent):
 def score(self,j,w,c):
  if not isinstance(c,(list,tuple)):return super().score(j,w,c)
  bit,key=c
  p,f,z=super().score(j,w,bit)
  if self.use=='shift' and key<8:key=(key+1)%8
  row=self.store.get(str(key))
  if row is not None:
   if self.use=='freq':p=row[bit]
   elif self.use=='id':p=row
   else:p=x.sigmoid(row[0]+row[1]*(2*bit-1))
  return p,f,z
def roll(a,data,L=32,mir=0):
 out=[]
 for t,(c,y,r) in enumerate(zip(*data)):
  if t%L==0:a.reset()
  d,_,e=a.decision(c[::-1] if mir else c,(r[0],1-r[1] if mir else r[1]))
  out.append(a.observe(d,y[d[0]^mir],False)+[int(e)])
 return np.array(out)
def train(i,cut=False):
 a=Agent.restore(read_state(BASE/'T09'/f'accepted{8701+i}.json.gz'));a.store={};a.use='parent';log=[]
 for t,(c,y,r) in enumerate(zip(*room(i,10101001+i,128))):
  if t and t%32==0:a.reset()
  if cut and t in (75,3711):
   d,log=json.loads(dumps([a.state(),log]));a=Agent.restore(d)
  d=a.decision(c,r)[0];bit,j=c[d[0]];b=y[d[0]];log.append([j,bit,b,d[1]])
  a.observe(d,b,False);a.total+=1
 fixed={};freq={};identity={};grow={}
 for k in range(8):
  j=str(k);A=np.array(log[:3072]);B=np.array(log[3072:]);A=A[A[:,0]==k];B=B[B[:,0]==k]
  X=np.column_stack([np.ones(len(A)),2*A[:,1]-1]);p=t06.fit(X,np.zeros(len(A)),A[:,2])
  fixed[j]=p.tolist();identity[j]=float((1+A[:,2].sum())/(2+len(A)));freq[j]=[]
  for bit in [0,1]:
   b=A[A[:,1]==bit,2];freq[j].append(float((b.sum()+1)/(len(b)+2)))
  q=1/(1+np.exp(-p[0]-p[1]*(2*B[:,1]-1)))
  if len(B)>=32 and np.mean((B[:,3]-B[:,2])**2-(q-B[:,2])**2)>.003:grow[j]=p.tolist()
 out={};n=a.params
 for k,b in zip(['grow','fixed','freq','id','shift','parent'],[grow,fixed,freq,identity,grow,{}]):
  a.store=b;a.use=k;a.params=n+len(b)*(1 if k=='id' else 2);out[k]=a.state()
 return out
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();before=dumps(a.state());out={}
 for k in ['plain','lure','new','none']:
  data=room(i,10102001+i,32,k)
  if k=='none':data=([[v for v,j in c] for c in data[0]],*data[1:])
  z=roll(a,data);r=roll(a,data,32,1)
  assert np.array_equal(z[:,1:],r[:,1:]) and (z[:,0]+r[:,0]==1).all()
  if k in ['none','new']:
   raw=([[v for v,j in c] for c in data[0]],*data[1:]) if k=='new' else data
   assert np.array_equal(z,roll(a8.Agent.restore(read_state(BASE/'T09'/f'accepted{8701+i}.json.gz')),raw))
  if k=='plain':
   for j,b in zip(z[:,0],data[1]):b[1-int(j)]^=1
   assert np.array_equal(z,roll(a,data))
   shadow=Agent.restore(d);shadow.store={str(7-int(j)):v for j,v in a.store.items()}
   if a.use!='shift':assert np.array_equal(z,roll(shadow,([[(v,7-j) for v,j in c] for c in data[0]],*data[1:])))
  out[k]=[float(z[:,2].mean()),float(z.reshape(32,32,7)[:,:8,2].mean()),float(z[::32,2].mean()),float(z[:,3].mean()),float(z[:,5].mean()),float(z.reshape(32,32,7)[:,8:16,2].mean())]
 a.reset();assert before==dumps(a.state())
 return dict(old=old,**out,n=len(a.store))
def decide(r):
 m={k:np.array([a['arms'][k]['metrics']['plain'] for a in r]) for k in r[0]['arms']}
 v=m['grow']-m['parent']
 checks=[v[:,0].mean()>=.02,(v[:,0]>0).sum()>=7,v[:,1].mean()>=.03,(m['grow']-m['shift'])[:,0].mean()>=.02,v[0,0]>=0]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary={k:[*q.mean(0)[:4].tolist(),int((m['grow'][:,0]>q[:,0]).sum())] for k,q in m.items()})
def one(i):return h.worker(i,globals())
if __name__=='__main__':h.run(globals())
