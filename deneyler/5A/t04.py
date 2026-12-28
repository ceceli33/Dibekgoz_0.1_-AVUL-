import t02 as x
from nursery import *
import resource
from copy import deepcopy
P=BASE/'T04'
ARMS4=['grow','fixed','linear','no_trace','parent','sign']
SC=['long','short','weak','noise','fast','slow','partial']
def tape(seed,n,scene):
 c,y,r,_=x.tape(seed,n,scene if scene in SC[3:] else 'fast')
 a=c['natural'];rng=np.random.default_rng(seed+123456)
 if scene not in SC[3:]:
  width={'short':32,'train':80}.get(scene,100)
  t=0;inv=int(rng.integers(2))
  while t<n:
   end=t+int(rng.integers(width,width*2+1))
   if inv:
    for h in range(t,min(n,end)):a[h]=[1-z for z in a[h]]
   inv^=1;t=end
  if scene=='weak':a=(np.array(a)^(rng.random((n,2))<.25)).tolist()
 return a,y,r
class Agent(x.Ring):
 def reset(self):super().reset();self.z=0.
 def score(self,j,w,c):
  p,f,_=super().score(j,w,c)
  if c==None:return p,f,None
  g=self.b.model.predict(f)
  s=x.logodds(p)-x.logodds(g)
  u=[s,s*self.z if self.mode!='no_trace' else 0.]
  if self.mode=='sign':p=x.sigmoid(x.logodds(g)+s*(1 if self.z>=0 else -1))
  if self.cell:
   a,v=self.cell;h=x.dot(a,u)
   p=x.sigmoid(x.logodds(p)+(h if self.mode=='linear' else v*math.tanh(h)))
  return p,f,[u,g]
 def observe(self,d,y,learn):
  j,p,f,w,h,c=d
  out=super().observe(d,y,False)
  if h is None:return out
  u,g=h
  self.z=.91*self.z+.09*(2*y-1)*u[0]
  if not learn:return out
  self.seen+=1
  if self.cell:
   a,v=self.cell;v0=x.dot(a,u);e=y-p;m=math.tanh(v0)
   self.cell=[[z+.06*e*b*(1 if self.mode=='linear' else v*(1-m*m)) for z,b in zip(a,u)],v if self.mode=='linear' else v+.06*e*m]
  elif self.mode in ('grow','no_trace'):
   t=(self.seen-1)%448
   if t<256:
    self.deltas.append([(y-p)*z for z in u])
    if t==255:
     a=np.mean(self.deltas,axis=0);norm=float(np.linalg.norm(a));self.deltas=[]
     if norm>.04:self.trial=[(a/norm).tolist(),min(1.8,6*norm)];self.tries+=1
   elif self.trial:
    a,v=self.trial;q=x.sigmoid(x.logodds(p)+v*math.tanh(x.dot(a,u)))
    self.eval4.append([(z-y)**2-(q-y)**2 for z in [p,g]])
    if t==447:
     e=np.array(self.eval4)
     if e.mean(0).min()>.003 and e.reshape(3,64,2).mean(1)[:,0].min()>0:
      self.cell=self.trial;self.birth4=self.seen
     self.trial=None;self.eval4=[]
  return out
def train(i,k,noise=False,cut=False):
 a=Agent.restore(read_state(BASE/'T03'/f'accepted{8701+i}.json.gz'))
 a.mode=k;a.tries=0;a.z=0.;a.seen=0;a.trial=None;a.eval4=[];a.deltas=[];a.birth4=None
 a.cell={'fixed':[[.1,.1],.1],'linear':[[0.,0.],1.]}.get(k)
 for t,(c,b,r) in enumerate(zip(*tape((4040201 if noise else 4040001)+i,4096,'noise' if noise else 'train'))):
  if cut and t in [89,307,901,3218]:a=Agent.restore(json.loads(dumps(a.state())))
  d=a.choose(c,r);a.observe(d,b[d[0]],True)
 return a.state()
def play(a,data,mirror=0):
 a.reset();rows=[]
 for c,b,r in zip(*data):
  d=a.choose(c[::-1] if mirror else c,(r[0],1-r[1] if mirror else r[1]))
  rows.append(a.observe(d,b[d[0]^mirror],False))
 return np.array(rows)
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();before=dumps(a.state())
 rec=[]
 for seed in range(4040101+4*i,4040105+4*i):
  for s in SC:
   data=tape(seed,512,s)
   l=play(a,data);r=play(a,data,1)
   assert np.array_equal(l[:,1:],r[:,1:]) and (l[:,0]+r[:,0]==1).all()
   rec.append([seed,s,l[:,2:].mean(0).tolist()])
 a.reset();assert before==dumps(a.state())
 return dict(old=old,raw=rec,means={s:np.mean([v for _,q,v in rec if q==s],axis=0).tolist() for s in SC},size=len(before),params=29+len(a.nodes)*5+(0 if not a.cell else 2 if a.mode=='linear' else 3))
def one(i):
 b={};res={}
 for k in ARMS4:
  t=time.process_time();d=train(i,k);sec=time.process_time()-t
  b[k]=d;t=time.process_time();res[k]=test(d,i)
  res[k].update(train=sec,test=time.process_time()-t,birth=d['birth4'])
 b['noise']=train(i,'grow',True)
 assert train(i,'grow',cut=True)==b['grow']
 save_state(P/f'bank{8701+i}.json.gz',b);save_state(P/f'candidate{8701+i}.json.gz',b['grow'])
 return dict(arms=res,noise=b['noise']['birth4'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def decide(rows):
 v={k:np.array([[r['arms'][k]['means'][s] for s in SC] for r in rows]) for k in ARMS4}
 def main(k):return v[k][:,:2,0].mean(1)
 def delta(k):return main('grow')-main(k)
 dif=delta('parent')
 old=v['grow'][:,4:,0].mean()-v['parent'][:,4:,0].mean()
 checks=[dif.mean()>=.02,(dif>0).sum()>=7,dif[0]>=0,old>=-.01,abs(v['grow'][:,3,0].mean()-.5)<=.03,sum(bool(r['noise']) for r in rows)<=1,all(r['arms']['grow']['old']==r['arms']['parent']['old'] for r in rows)]
 return dict(checks=list(map(bool,checks)),accept=all(checks),old=float(old),summary={k:dict(main=float(main(k).mean()),wins=int((delta(k)>0).sum()),delta=delta(k).tolist(),by_scene=v[k].mean(0).tolist()) for k in ARMS4})
if __name__=='__main__':
 assert __debug__ and x.prev.sha(CORE)==CORE_SHA and x.prev.sha(P/'PLAN.md')=='f2fd00370599a0c44871210c2ae1fa63e0fb907fe47c0571dcd1dc0016a2bd6b'
 if '--check' in sys.argv:
  doc=json.load(open(P/'results.json'));r=doc['rows'];v=decide(r);assert v==doc['decision']
  for i,k in enumerate(SEEDS):
   b=read_state(P/f'bank{k}.json.gz')
   assert b['grow']==read_state(P/f'candidate{k}.json.gz')
   d=read_state(P/f'accepted{k}.json.gz')
   assert d==(b['grow'] if v['accept'] else read_state(BASE/'T03'/f'accepted{k}.json.gz'))
   assert Agent.restore(d).state()==d
   if not i or '--full' in sys.argv:
    assert train(i,'grow',cut=True)==b['grow']
    assert test(b['grow'],i)['raw']==r[i]['arms']['grow']['raw']
  print('04 replay OK')
 else:
  assert not (P/'results.json').exists()
  with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(one,range(8)))
  v=decide(r)
  for k in SEEDS:save_state(P/f'accepted{k}.json.gz',read_state(P/f'candidate{k}.json.gz' if v['accept'] else BASE/'T03'/f'accepted{k}.json.gz'))
  (P/'results.json').write_text(dumps(dict(rows=r,decision=v)))
  print(v['checks'],v['old'],[a['noise'] for a in r],[a['arms']['grow']['birth'] for a in r])
  for k,q in v['summary'].items():print(k,q['main'],q['wins'],[round(j[0],4) for j in q['by_scene']])
