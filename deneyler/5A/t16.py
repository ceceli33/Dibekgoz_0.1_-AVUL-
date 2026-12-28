from t15 import *
import t15 as pr
P=BASE/'T16'
PLAN='5267116dd1d4702488c802b17c2d1b6bbb554183684ccdd17f1cef45f95979d9'
conditions=['near','move','clean','turn']
def worlds(i,seed,n,kind):
 if kind not in ('train','move','static','movingok'):return world(i,seed,n,kind)
 data=scene(i,seed,n,0 if kind=='train' else .06)
 rng=np.random.default_rng(seed+324721)
 for t,(c,y) in enumerate(zip(*data[:2])):
  if t%32==0:
   z=int(rng.integers(2));flips=[z,1-z] if kind!='movingok' else [0,0];masks=[0,0];swap=kind!='static'
   if kind=='train':
    flips=(rng.random(2)<1/3).astype(int).tolist();swap=rng.random()<.65
    masks=[sum(1<<int(b) for b in rng.choice(16,int(rng.integers(3)),replace=False)) for j in range(2)]
  for j,(v,k) in enumerate(c):c[j]=(v^flips[j],k^masks[j])
  if swap and t%32//4%2:c.reverse();y.reverse()
 return data
def feat(z,u,ev,L):
 h=ev[-L:];s=sum(h);n=len(h)
 return [z,u,u*s/(n+2),u*math.tanh(s/2),u*n/12,u*sum(h[-3:])/3]
class Agent(pr.Agent):
 def reset(self):
  super().reset();self.hist16=[[] for q in self.cells];self.side16=[[],[]]
 def lookup(self,c):
  d,j=nearest(self.cells,c[1]-65536)
  return (j,logit(self.cells[j])*(2*c[0]-1)) if d<=2 else (None,0.)
 def score(self,j,w,c):
  if not raw(c) or self.r16=='parent':return super().score(j,w,c)
  q,f,z=p.Agent.score(self,j,w,c[0]);k,u=self.lookup(c)
  if k is not None:
   hist=self.side16[j] if self.r16=='fixed' else self.hist16[k]
   if self.r16=='simple':q=x.sigmoid(-u if sum(hist[-8:])<=-2 else u)
   elif self.r16=='t14':q=x.sigmoid(u)
   else:q=x.sigmoid(x.dot(self.w16,feat(x.logodds(q),u,hist,self.hlen)))
  return q,f,z
 def observe(self,d,y,learn):
  if self.r16=='parent':return super().observe(d,y,False)
  if raw(d[-1]):
   k,u=self.lookup(d[-1])
   if k is not None:
    for h16 in [self.hist16[k],self.side16[d[0]]]:
     h16.append(int(math.copysign(1,u)*(2*y-1)));del h16[:-24]
  return prior.Agent.observe(self,d,y,False)
def learn(i,cut,seed,L):
 a=base(i,15,Agent);a.r16='parent';a.hlen=L;a.hist16=[[] for b in a.cells];a.side16=[[],[]];a.m16=[]
 for t,(c,y,r) in enumerate(zip(*worlds(i,seed+i,128,'train'))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];k,u=a.lookup(c[j]);b=y[j]
  if k is not None:
   z=x.logodds(p.Agent.score(a,j,d[3],c[j][0])[0])
   row=[]
   for hist in [a.hist16[k],a.side16[j]]:
    row+=feat(z,u,hist,L);hist.append(int(math.copysign(1,u)*(2*b-1)));del hist[:-24]
   a.m16.append(row+[b])
  a.observe(d,b,False);a.total+=1
 m=np.array(a.m16);del a.m16
 out={};N=a.params
 for k in ['grow','fixed','simple','t14','parent']:
  j=6*int(k=='fixed');a.r16=k;a.w16=t06.fit(m[:,j:j+6],np.zeros(len(m)),m[:,-1]).tolist() if k in ['grow','fixed'] else []
  a.params=N+len(a.w16);out[k]=a.state()
 return out
def dev(i):
 return [[roll(Agent.restore(b['grow']),worlds(i,16102001+i,12,s))[:,2].mean() for s in conditions] for b in [learn(i,False,16101001,L) for L in (8,24)]]
LENGTH=24
def train(i,cut=False):return learn(i,cut,16103001,LENGTH)
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,worlds(i,16104001+i,32,s),32,s=='move') for s in conditions}
 a.reset();assert before==dumps(a.state())
 return dict(old=old(a,i),n=len(a.cells),**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,1,0];u=(m['grow']-m['fixed'])[:,1,0]
 checks=[v[:,0,0].mean()>=.04,g.mean()>=.02,(g>0).sum()>=7,v[:,2,0].mean()>=-.015,v[:,3,0].mean()>=-.05,v[0,:,0].mean()>=0,u.mean()>=.01,(u>0).sum()>=7,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
