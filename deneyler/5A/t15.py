from t14 import *
import t14 as prior
P=BASE/'T15'
PLAN='528bb20973b819852275e4f53fa9f100bf9518872e5c5429c090bfbde986bd8a'
conditions=['clean','turn','mixed','new']
def world(i,seed,n,kind,swap=False):
 rng=np.random.default_rng(seed+2378);data=scene(i,seed,n,.5 if kind=='new' else .06 if kind=='clean' else 0)
 for t,(c,y) in enumerate(zip(*data[:2])):
  if not t%32:
   mode=kind if kind!='train' else str(rng.choice(['plain','plain','mixed','turn']))
   masks=[sum(1<<int(b) for b in rng.choice(16,2,replace=False)) if mode in ('turn','mixed','near') else 0 for j in range(2)]
   flips=[int(mode=='turn' or (mode=='mixed' and rng.random()<.5)) for j in range(2)]
  for j,(v,k) in enumerate(c):c[j]=(v^flips[j],k^masks[j])
  if swap and t%32//4%2:c.reverse();y.reverse()
 return data
class Agent(prior.Agent):
 def reset(self):
  super().reset();self.ev=[[],[]]
 def feats(self,j,w,c):
  q=p.Agent.score(self,j,w,c[0])[0]
  d,k=nearest(self.cells,c[1]-65536)
  if d>2:return None
  u=logit(self.cells[k])*(2*c[0]-1);v=self.ev[j];s=sum(v)
  return [x.logodds(q),u,u*s/(len(v)+2),u*len(v)/12,u*(d/2),u*sum(v[-4:])/4]
 def score(self,j,w,c):
  q,f,z=super().score(j,w,c)
  if raw(c) and self.rule!='parent':
   v=self.feats(j,w,c)
   if self.rule=='bare' or (self.rule=='simple' and sum(self.ev[j])<=-2):q=p.Agent.score(self,j,w,c[0])[0]
   elif self.rule in ['grow','fixed'] and v:q=x.sigmoid(x.dot(v,self.w15))
  return q,f,z
 def observe(self,d,y,learn):
  j=d[0];c=d[-1]
  if raw(c):
   v=self.feats(j,d[3],c)
   if v:self.ev[j]=(self.ev[j]+[int(math.copysign(1,v[1])*(2*y-1))])[-12:]
  return super().observe(d,y,False)
def learn(i,cut,seed,th):
 a=base(i,14,Agent);a.rule='parent';a.ev=[[],[]];a.r15=[]
 for t,(c,y,r) in enumerate(zip(*world(i,seed+i,128,'train'))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];v=a.feats(j,d[3],c[j])
  if v:a.r15.append(v+[y[j]])
  a.observe(d,y[j],False);a.total+=1
 m=np.array(a.r15);del a.r15;w=t06.fit(m[:,:6],np.zeros(len(m)),m[:,6])
 use=np.abs(w)>th;g=np.zeros(6);g[use]=t06.fit(m[:,:6][:,use],np.zeros(len(m)),m[:,6])
 N=a.params;out={}
 for k in ['grow','fixed','simple','bare','parent']:
  a.rule=k;a.w15=(g if k=='grow' else w if k=='fixed' else np.zeros(6)).tolist();a.params=N+int(np.count_nonzero(a.w15));out[k]=a.state()
 return out
def dev(i):
 b=learn(i,False,15101001,.15)
 return [[roll(Agent.restore(b[k]),world(i,15102001+i,12,s))[:,2].mean() for s in conditions[:3]] for k in ['grow','fixed','simple','parent']]
TH=.15
def train(i,cut=False):return learn(i,cut,15103001,TH)
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,world(i,15104001+i,48,s),32,s=='mixed') for s in conditions}
 out['near']=probe(a,world(i,15105001+i,16,'near'),32);out['swap']=probe(a,world(i,15105001+i,16,'mixed',True),32)
 a.reset();assert before==dumps(a.state())
 return dict(old=old(a,i),n=int(np.count_nonzero(a.w15)),**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,1,0]
 checks=[g.mean()>=.05,(g>0).sum()>=7,v[:,2,0].mean()>=.01,v[:,0,0].mean()>=-.015,v[:,3,0].mean()>=-.01,v[0,:,0].mean()>=0,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
