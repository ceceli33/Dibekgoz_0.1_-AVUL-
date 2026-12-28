from t16 import *
import t16 as pre16
P=BASE/'T18'
PLAN='878db78bc16253d426e2c7f625a290eab3be1648fa2ff8eb429b264931c6e609'
conditions=['new','reverse','clean','move']
def extra(i,seed,n,err=.06):
 return scene(i,seed,n,err,18100001)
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
   if k is not None and k>=self.orig and (self.mode17=='direct' or sum(self.hist16[k])> -self.cut18):
    q,f,z=p.Agent.score(self,j,w,c[0])
    return x.sigmoid(u),f,z
  return super().score(j,w,c)
def learn(i,cut,seed,th):
 a=base(i,17,Agent);a.orig=len(a.cells);a.mode17='parent';a.m17=[];a.cut18=2
 for t,(c,y,r) in enumerate(zip(*extra(i,seed+i,160))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];b=y[j];v=c[j][1]-65536
  a.m17.append([v if nearest(a.cells,v)[0]>2 else -1,c[j][0],b,d[1]])
  a.observe(d,b,False);a.total+=1
 rows=a.m17;del a.m17
 z=form(rows,th,seed+i);a.null17=len(form(rows,th,seed+i,True)['grow'])
 a.proposals17=len(z['raw']);a.merge17=z['n'];a.back17=[z['raw'],z['joined']]
 assert merge(a.back17[0])==(a.back17[1],a.merge17)
 out={};N=a.params;initial=a.cells;hist=a.hist16
 for k in ['grow','direct','fixed','sign','parent']:
  new=z['grow'] if k in ['sign','direct'] else z.get(k,[]);a.cells=initial+new;a.hist16=hist+[[] for j in new];a.mode17=k
  a.params=N+17*len(new);out[k]=a.state()
 return out
def world18(i,seed,n,s):
 if s in ['clean','move']:return worlds(i,seed,n,s)
 return scene(i,seed,n,.06,18100001,change=lambda t,j:s=='reverse')
def dev(i):
 b=learn(i,False,18101001,3);z=[]
 for th in [1,2,4]:
  a=Agent.restore(b['grow']);a.cut18=th;z.append([roll(a,world18(i,18102001+i,24,s))[:,2].mean() for s in conditions[:2]])
 return z
CUT=1
def train(i,cut=False):
 b=learn(i,cut,18103001,3)
 for d in b.values():d['cut18']=CUT
 return b
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,world18(i,18104001+i,64,s),32,s=='new') for s in conditions}
 a.reset();assert before==dumps(a.state())
 return dict(old=old(a,i),n=len(a.cells)-a.orig,merged=a.merge17,proposed=a.proposals17,null=a.null17,**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,0,0]
 q=[a['arms']['grow']['metrics'] for a in r]
 checks=[g.mean()>=.01,(g>0).sum()>=7,v[:,1,0].mean()>=-.03,v[:,2,0].mean()>=-.005,v[:,3,0].mean()>=-.005,v[0,:,0].mean()>=0,np.mean([j['n'] for j in q])>=4,np.mean([j['null'] for j in q])<=1,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
