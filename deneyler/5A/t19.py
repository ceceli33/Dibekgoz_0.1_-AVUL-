from t16 import *
import t16 as pre16
P=BASE/'T19'
PLAN='d8171195203cfb4d4334fafff1da1d942c0d1b4fc1417a421b9c9856b9d63e77'
conditions=['new','reverse','one','clean','move']
def extra(i,seed,n,err=.06):
 return scene(i,seed,n,err,19100001)
def merge(cells):
 cells=deepcopy(cells);n=0
 while True:
  z=min([((a[0]^b[0]).bit_count(),i,j) for i,a in enumerate(cells) for j,b in enumerate(cells) if j>i and a[3]*b[3]>0],default=(99,0,0))
  d,i,j=z
  if d>3:return cells,n
  a=cells[i];b=cells.pop(j);a[1]=[x+y for x,y in zip(a[1],b[1])]
  a[0]=sum(int(u>0 or (u==0 and a[0]>>i&1))<<i for i,u in enumerate(a[1]))
  a[2]+=b[2];a[3]+=b[3];n+=1
def form(rows,th,seed,null=False):
 cells=[];fixed=[];rng=np.random.default_rng(seed+22309)
 if null:rows=[(v,bit,b,q) for (v,bit,y,q),b in zip(rows,rng.integers(2,size=len(rows)).tolist())]
 for v,bit,b,q in rows[:3072]:
  if v<0:continue
  s=(2*bit-1)*(2*b-1);update(cells,v,s,th);update(fixed,v,s,-1)
 joined,n=merge(cells)
 def select(z):
  scr=[[] for _ in z]
  for v,bit,b,q in rows[3072:]:
   if v<0:continue
   d,k=nearest(z,v)
   if d<=2:scr[k].append([(q-b)**2,(x.sigmoid(logit(z[k])*(2*bit-1))-b)**2])
  return [a for a,s in zip(z,scr) if len(s)>=48 and min(.25,np.mean(s,axis=0)[0])-np.mean(s,axis=0)[1]>.003]
 return dict(grow=select(joined),single=select(cells),fixed=fixed,raw=cells,joined=joined,n=n)
class Agent(pre16.Agent):
 def lookup(self,c):
  v=c[1]-65536;d,j=nearest(self.cells[:self.orig],v)
  if d>2:
   d,j=nearest(self.cells[self.orig:],v);j+=self.orig
  if d>2:return None,0.
  u=logit(self.cells[j])
  if j>=self.orig and self.mode17=='sign':u=math.copysign(1.,u)
  return j,u*(2*c[0]-1)
 def score(self,j,w,c):
  if raw(c):
   k,u=self.lookup(c)
   if k is not None and k>=self.orig and self.mode17!='local':
    q,f,z=p.Agent.score(self,j,w,c[0]);l=sum(self.hist16[k]);g=sum(sum(b) for b in self.hist16[self.orig:])
    vote=g if self.mode17=='pool' else l+self.mix*(g-l)
    if abs(vote)<.5:return q,f,z
    return x.sigmoid(u if vote>0 else -u),f,z
  return super().score(j,w,c)
def learn(i,cut,seed,th):
 a=base(i,18,Agent);a.orig=len(a.cells);a.mode17='parent';a.m17=[];a.mix=.25
 for t,(c,y,r) in enumerate(zip(*extra(i,seed+i,160))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];b=y[j];v=c[j][1]-65536
  a.m17.append([v if nearest(a.cells,v)[0]>2 else -1,c[j][0],b,d[1]])
  a.observe(d,b,False);a.total+=1
 rows=a.m17;del a.m17
 z=form(rows,th,seed+i);a.null17=len(form(rows,th,seed+i,True)['grow'])
 a.proposals17=len(z['raw']);a.merge17=z['n'];a.back17=[z['raw'],z['joined']]
 assert merge(a.back17[0])==(a.back17[1],a.merge17)
 out={};N=a.params;initial=a.cells;hist=a.hist16
 for k in ['grow','local','fixed','pool','parent']:
  new=z['grow'] if k in ['local','pool'] else z.get(k,[]);a.cells=initial+new;a.hist16=hist+[[] for j in new];a.mode17=k
  a.params=N+17*len(new);out[k]=a.state()
 return out
def world19(i,seed,n,s):
 if s in ['clean','move']:return worlds(i,seed,n,s)
 rng=np.random.default_rng(seed+2116);a=rng.integers(2,size=n).tolist()
 data=extra(i,seed,n)
 for t,(c,y) in enumerate(zip(*data[:2])):
  for j,(v,k) in enumerate(c):c[j]=(v^int(s=='reverse' or (s=='one' and j==a[t//32])),k)
  if t%32//4%2:c.reverse();y.reverse()
 return data
def dev(i):
 a=Agent.restore(learn(i,False,19101001,3)['grow']);z=[]
 for th in [0.,.25,.5]:
  a.mix=th;z.append([roll(a,world19(i,19102001+i,16,s))[:,2].mean() for s in conditions[:3]])
 return z
MIX=0.
def train(i,cut=False):
 b=learn(i,cut,19103001,3)
 for d in b.values():d['mix']=MIX
 return b
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,world19(i,19104001+i,48,s),32,s=='one') for s in conditions}
 a.reset();assert before==dumps(a.state())
 return dict(old=old(a,i),n=len(a.cells)-a.orig,merged=a.merge17,proposed=a.proposals17,null=a.null17,**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,:3,0].mean(1)
 q=[a['arms']['grow']['metrics'] for a in r]
 checks=[g.mean()>=.02,(g>0).sum()>=7,v[:,:3,0].mean(0).min()>=-.01,v[:,3:,0].mean(0).min()>=-.005,v[0,:,0].mean()>=0,np.mean([j['n'] for j in q])>=4,np.mean([j['null'] for j in q])<=1,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
