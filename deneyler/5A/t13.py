from bench11 import *
import t12 as p,t06
P=BASE/'T13'
PLAN='32dd1895ad218041e96714bd438f3d31cf26098668f2364aafe232b5936b0250'
conditions=['clean','heavy','noise']
def scene(i,seed,n,err=.06,offset=13100001,count=8,change=None):
 rng=np.random.default_rng(offset+i);centers=rng.integers(0,65536,size=count).tolist();sig=rng.permutation([0,1]*(count//2)).tolist()
 c,y,r=tape(seed,n*32,'fast')
 rng=np.random.default_rng(seed+33543);noise=((rng.random((n*32,2,16))<err)@(2**np.arange(16))).tolist()
 for t in range(len(c)):
  if t%32==0:ids=rng.choice(count,2,replace=False).tolist()
  c[t]=[(v^sig[j]^int(bool(change and change(t,j))),65536+(centers[j]^b)) for v,j,b in zip(c[t],ids,noise[t])]
 return c,y,r
def raw(c):return isinstance(c,(list,tuple)) and c[1]>=65536
def vec(v):return [2*((v>>b)&1)-1 for b in range(16)]
def nearest(cells,v):
 return min((((q[0]^v).bit_count(),j) for j,q in enumerate(cells)),default=(17,-1))
def update(cells,v,s,th,limit=16):
 d,j=nearest(cells,v);born=False
 if len(cells)<limit and (d>th or not cells):
  j=len(cells);cells.append([v,[0]*16,0,0]);born=True
 q=cells[j];q[1]=[a+b for a,b in zip(q[1],vec(v))]
 q[0]=sum((int(b>0 or (b==0 and q[0]>>i&1))<<i) for i,b in enumerate(q[1]))
 q[2]+=1;q[3]+=s
 return born
def logit(q):return math.log((2+q[2]+q[3])/(2+q[2]-q[3]))
class Agent(p.Agent):
 def direction(self,v):
  if self.arm13=='linear':return x.dot(self.lin13,vec(v))
  if self.arm13=='shift':v=((v<<1)&65535)|(v>>15)
  return logit(self.cells[nearest(self.cells,v)[1]])
 def score(self,j,w,c):
  if not raw(c):return super().score(j,w,c)
  q,f,z=super().score(j,w,c[0])
  if self.arm13!='parent':q=x.sigmoid((2*c[0]-1)*self.direction(c[1]-65536))
  return q,f,z
def learn(i,cut,seed,th):
 a=base(i,12,Agent);a.arm13='parent';a.cells=[];a.fix13=[];a.rows13=[];a.births=[]
 for t,(c,y,r) in enumerate(zip(*scene(i,seed+i,128))):
  a=start(a,cut,t);d=a.decision(c,r)[0];j=d[0];b=y[j];v=c[j][1]-65536;s=(2*c[j][0]-1)*(2*b-1)
  a.rows13.append(vec(v)+[(s+1)/2])
  if update(a.cells,v,s,th):a.births.append(t)
  update(a.fix13,v,s,-1);a.observe(d,b,False);a.total+=1
 m=np.array(a.rows13);del a.rows13
 w=t06.fit(m[:,:16],np.zeros(len(m)),m[:,16]).tolist()
 fixed=a.fix13;del a.fix13
 out={};N=a.params;new=a.cells
 for k in ['grow','fixed','linear','shift','parent']:
  a.arm13=k;a.lin13=w if k=='linear' else [];a.cells=new if k in ('grow','shift') else fixed if k=='fixed' else []
  a.params=N+len(a.cells)*17+len(a.lin13);out[k]=a.state()
 return out
def old(a,i):
 out=x.old(a,i)
 for s in ['plain','lure','reverse']:
  data=room(i,13085001+i,4,s)
  assert np.array_equal(roll(a,data),roll(base(i,12,p.Agent),data))
 return out
def dev(i):
 b=[]
 for th in [3,5]:
  a=Agent.restore(learn(i,False,13101001,th)['grow']);b.append([len(a.cells),roll(a,scene(i,13102001+i,16))[:,2].mean()])
 return b
TH=5
def train(i,cut=False):return learn(i,cut,13103001,TH)
def test(d,i):
 a=Agent.restore(d);a.reset();before=dumps(a.state())
 out={s:probe(a,scene(i,13104001+i,32,e),32,s=='clean') for s,e in zip(conditions,[.06,.18,.5])}
 a.reset();assert before==dumps(a.state())
 return dict(old=old(a,i),n=len(a.cells),births=a.births,**out)
def decide(r):
 m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,0,0]
 checks=[g.mean()>=.04,(g>0).sum()>=7,g[0]>=0,(m['grow']-m['shift'])[:,0,0].mean()>=.03,v[:,1,0].mean()>=.01,abs(m['grow'][:,2,0].mean()-.5)<=.03,checkold(r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),summary=s)
def one(i):return h.worker(i,globals())
if __name__=='__main__':
 if '--dev' in sys.argv:
  with x.ProcessPoolExecutor(4) as pool:b=list(pool.map(dev,range(8)))
  (P/'dev.json').write_text(dumps(b));print(np.mean(b,axis=0))
 else:h.run(globals())
