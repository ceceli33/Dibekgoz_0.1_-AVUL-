from t13 import *
import t13 as pre
P=BASE/'T14'
PLAN='e8407379271b82bf2df7c3aa8af82b0f3672392de71144261b438f4f81ea5114'
class Agent(pre.Agent):
 def score(self,j,w,c):
  if raw(c) and self.arm13!='parent':
   d,k=nearest(self.cells,c[1]-65536)
   if d>self.radius:return p.Agent.score(self,j,w,c[0])
  return super().score(j,w,c)
def gate(rows,seed,shuffle=False):
 cells=[];scores=[];births=[]
 if shuffle:
  rng=np.random.default_rng(seed+879578)
  rows=deepcopy(rows)
  for row,y in zip(rows,rng.permutation([r[2] for r in rows])):row[2]=int(y)
 for t,(v,bit,b,q) in enumerate(rows[:3072]):
  if update(cells,v,(2*bit-1)*(2*b-1),5):births.append(t)
 scores=[[] for c in cells]
 for v,bit,b,q in rows[3072:]:
  d,k=nearest(cells,v)
  if d<=2:scores[k].append([(q-b)**2,(x.sigmoid(logit(cells[k])*(2*bit-1))-b)**2])
 stats=[[len(z),float(min(.25,np.mean(z,axis=0)[0])-np.mean(z,axis=0)[1])] if z else [0,0.] for z in scores]
 return cells,[j for j,(n,u) in enumerate(stats) if n>=48 and u>.003],stats,births
def learn(i,cut,seed,radius):
 a=base(i,12,Agent);a.arm13='parent';a.rows14=[]
 for t,(c,y,r) in enumerate(zip(*scene(i,seed+i,160))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];b=y[j];v=c[j][1]-65536
  a.rows14.append([v,c[j][0],b,d[1]]);a.observe(d,b,False);a.total+=1
 rows=a.rows14;del a.rows14
 cells,keep,stats,births=gate(rows,seed+i)
 a.null14=len(gate(rows,seed+i,True)[1]);a.keep14=keep;a.births=births;a.stats14=stats
 fix=[];m=[]
 for v,bit,b,q in rows[:3072]:
  s=(2*bit-1)*(2*b-1);update(fix,v,s,-1);m.append(vec(v)+[(s+1)/2])
 m=np.array(m);w=t06.fit(m[:,:16],np.zeros(len(m)),m[:,16]).tolist()
 N=a.params;out={}
 for k in ['grow','fixed','linear','parent','unpruned']:
  a.arm13=k;a.lin13=w if k=='linear' else []
  a.cells={'grow':[cells[j] for j in keep],'fixed':fix,'unpruned':cells,'linear':[],'parent':[]}[k];a.radius=radius if k!='linear' else 17
  a.params=N+17*len(a.cells)+len(a.lin13);out[k]=a.state()
 assert out['grow']['cells']==[out['unpruned']['cells'][j] for j in keep]
 return out
def dev(i):
 a=Agent.restore(learn(i,False,14101001,2)['grow']);z=[]
 for radius in [2,3]:
  a.radius=radius;z.append([roll(a,scene(i,14102001+i,16,e))[:,2].mean() for e in [.06,.5]])
 return z
R=2
def train(i,cut=False):return learn(i,cut,14103001,R)
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,scene(i,14104001+i,48,e),32,s=='clean') for s,e in zip(conditions,[.06,.18,.5])}
 a.reset();assert before==dumps(a.state())
 return dict(old=old(a,i),n=len(a.cells),null=a.null14,proposed=len(a.births),**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,0,0]
 b=[d['arms']['grow']['metrics'] for d in r]
 checks=[g.mean()>=.015,(g>0).sum()>=7,g[0]>=0,v[:,1,0].mean()>=-.01,v[:,2,0].mean()>=-.01,np.mean([j['n'] for j in b])>=4,np.mean([j['null'] for j in b])<=1,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
