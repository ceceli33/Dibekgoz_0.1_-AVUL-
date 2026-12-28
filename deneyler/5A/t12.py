from bench11 import *
import t11 as p,t06
P=BASE/'T12'
PLAN='77645aaee8b784fdd18f4fbb28df299f51341fa01d701da44211aeae3713d7b0'
conditions=['plain','lure','reverse']
def feature(hist):
 return [1.]+hist[-8:]+[sum(hist)/24]
class Agent(p.Agent):
 def reset(self):
  super().reset();self.hist=[0.]*24
 def score(self,j,w,c):
  q,f,z=super().score(j,w,c)
  if isinstance(c,(list,tuple)) and str(c[1]) in self.store:
   if self.arm12=='simple':q=1-q if sum(self.hist[-8:])< -1 else q
   elif self.arm12!='parent':q=x.sigmoid(x.logodds(q)*x.dot(feature(self.hist),self.w12))
  return q,f,z
 def observe(self,d,y,learn):
  c=d[-1]
  if isinstance(c,(tuple,list)) and str(c[1]) in self.store:
   self.hist=self.hist[1:]+[int(math.copysign(1,self.store[str(c[1])])*(2*c[0]-1)*(2*y-1))]
  return super().observe(d,y,False)
def learn(i,cut,seed,long):
 a=base(i,11,Agent);a.hist=[0.]*24;a.arm12='parent';a.rows=[]
 rng=np.random.default_rng(seed+i+32132);mask=np.zeros((128,32),int)
 for b in mask:
  t=int(rng.integers(1,17));b[t:t+int(rng.choice([0,0,5,10,18,32]))]=1
 for t,(c,y,r) in enumerate(zip(*room(i,seed+i,128))):
  a=start(a,cut,t);c=[(int(v^mask.flat[t]),j) for v,j in c];d=a.decision(c,r)[0];b=y[d[0]]
  a.rows.append([u*x.logodds(d[1]) for u in feature(a.hist)]+[b]);a.observe(d,b,False);a.total+=1
 m=np.array(a.rows);del a.rows
 w=t06.fit(m[:,:10],np.zeros(len(m)),m[:,10]);s=t06.fit(m[:,:9],np.zeros(len(m)),m[:,10]);s=np.r_[s,0.]
 out={};N=a.params
 for k in ['grow','fixed','simple','parent','short']:
  a.arm12=k;a.w12=([0.]*10 if k in ('parent','simple') else (s if k=='short' or (not long and k=='grow') else w).tolist())
  a.params=N+(9 if k in ("short","grow") else 10 if k=="fixed" else 0);out[k]=a.state()
 return out
def dev(i):
 b=learn(i,False,12101001,True)
 return [[roll(Agent.restore(b[k]),room(i,12102001+i,24,s))[:,2].mean() for s in conditions] for k in ['grow','short','simple','parent']]
LONG=False
def train(i,cut=False):
 d=learn(i,cut,12103001,LONG);del d['short'];return d
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,room(i,12104001+i,64,s),32,s=='lure') for s in conditions}
 assert np.array_equal(*[roll(a,room(i,12104001+i,4,s))[:16] for s in conditions[1:]])
 a.reset();assert before==dumps(a.state())
 return dict(old=x.old(a,i),**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,2,3]
 checks=[g.mean()>=.06,(g>0).sum()>=7,v[:,1,2].mean()>=.01,v[:,0,0].mean()>=-.02,v[:,1,3].mean()>=-.03,v[0,:,0].mean()>=0,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0),np.mean(b,axis=(0,2)))
 else:h.run(globals())
