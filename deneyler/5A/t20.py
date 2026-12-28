from t19 import *
import t19 as pr19
P=BASE/'T20'
PLAN='7d45adfddb16cc5c9811f893ae546beb7919e23ea568fd4a9e3bbff6c845df99'
conditions=['new','reverse','one','clean','move','noise']
class Agent(pr19.Agent):
 def f20(self,j,w,c):
  if not raw(c):return
  k,u=self.lookup(c)
  if k is None or k<self.orig:return
  q=p.Agent.score(self,j,w,c[0])[0];h=self.hist16[k]
  other=sum(sum(b) for b in self.hist16[self.orig:])-sum(h)
  return feat(x.logodds(q),u,h,24)+[u*math.tanh(other/4)]
 def score(self,j,w,c):
  q,f,z=super().score(j,w,c)
  if hasattr(self,'coef20'):
   row=self.f20(j,w,c)
   if row:q=x.sigmoid(x.dot(row,self.coef20))
  return q,f,z
def learn(i,cut,seed,th):
 a=base(i,19,Agent);a.rows20=[]
 data=extra(i,seed+i,128);rng=np.random.default_rng(seed+i+18543)
 for t,(c,y,r) in enumerate(zip(*data)):
  if t%32==0:flips=rng.integers(2,size=2).tolist()
  for j,(v,k) in enumerate(c):c[j]=(v^flips[j],k)
  if (t//4)%2:c.reverse();y.reverse()
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];row=a.f20(j,d[3],c[j])
  if row:a.rows20.append(row+[y[j]])
  a.observe(d,y[j],False);a.total+=1
 m=np.array(a.rows20);del a.rows20
 w=t06.fit(m[:,:7],np.zeros(len(m)),m[:,7]);use=np.abs(w)>th
 g=np.zeros(7);g[use]=t06.fit(m[:,:7][:,use],np.zeros(len(m)),m[:,7])
 z=read_state(BASE/'T19'/f'bank{8701+i}.json.gz')
 assert z['grow']==base(i,19,Agent).state()
 out={'parent':z['grow'],'local':z['local'],'pool':z['pool'],'budget':z['fixed'],'t16':z['parent']}
 N=a.params
 for k,y in [('grow',g),('fixed',w)]:
  a.coef20=y.tolist();a.params=N+int(np.count_nonzero(y));out[k]=a.state()
 return out
def dev(i):
 b=learn(i,False,91010001,.15)
 return [[roll(Agent.restore(b[k]),world19(i,91011001+i,16,s))[:,2].mean() for s in conditions[:3]] for k in ['grow','fixed','parent']]
TH=.15
def train(i,cut=False):return learn(i,cut,91020001,TH)
def blind(i,s):
 return extra(i,91030001+i,64,.50) if s=='noise' else world19(i,91030001+i,64,s)
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,blind(i,s),32,s=='one') for s in conditions}
 a.reset();assert before==dumps(a.state())
 if 'coef20' in d:
  data=blind(i,'reverse')
  z=roll(a,data)
  b=Agent.restore(d);b.reset()
  for t,(c,y,r) in enumerate(zip(*data)):
   if t%32==0:b.reset()
   if t==137:b=Agent.restore(json.loads(dumps(b.state())))
   v=b.decision(c,r)[0];assert list(z[t,:6])==b.observe(v,y[v[0]],False)
 return dict(old=old(a,i),n=len(a.cells),**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,:3,0].mean(1)
 checks=[g.mean()>=.01,(g>0).sum()>=7,v[:,:3,0].mean(0).min()>=-.01,v[:,3:,0].mean(0).min()>=-.005,v[0,:,0].mean()>=0,checkold(r)]
 chosen=m['grow'] if all(checks) else m['parent'];diff={k:(chosen-z)[:,:3,0].mean(1) for k,z in m.items()}
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s,final_vs={k:[float(d.mean()),int((d>0).sum())]for k,d in diff.items()})
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
