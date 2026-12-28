import t04 as u
from t04 import x,deepcopy,resource,SC,play
from nursery import *
P=BASE/'T05'
arms=['grow','fixed','no_trace','linear','parent','sign']
class Agent(x.Ring):
 def reset(self):
  super().reset();self.es=self.ey=self.eprod=0.
 def score(self,j,w,c):
  p,f,_=super().score(j,w,c)
  if c is None:return p,f,None
  g=self.b.model.predict(f)
  s=x.logodds(p)-x.logodds(g)
  z=self.eprod-self.es*self.ey
  v=[s,s*z if self.mode!='no_trace' else 0.,x.logodds(g)]
  if self.mode=='sign':q=x.sigmoid(x.logodds(g)+s*(1 if z>=0 else -1))
  elif self.cell:q=self.calc(v,p,self.cell)
  else:q=p
  return q,f,(v,p)
 def calc(self,v,p,l):
  a,b=l;h=x.dot(v,a)
  return x.sigmoid(x.logodds(p)+(h if self.mode=='linear' else b*math.tanh(h)))
 def observe(self,d,y,learn):
  out=super().observe(d,y,False)
  if d[4] is None:return out
  v,p=d[4];s=v[0];t=2*y-1
  self.es=.91*self.es+.09*s;self.ey=.91*self.ey+.09*t;self.eprod=.91*self.eprod+.09*t*s
  if not learn:return out
  self.steps+=1
  if self.mode in ['sign','parent'] or self.birth5:return out
  l=self.cell or self.trial
  a,b=l
  q=self.calc(v,p,l)
  i=(self.steps-1)%2048
  if i<1536:
   e=y-q;h=math.tanh(x.dot(a,v))
   step=.055*e/(1+.08*x.dot(v,v))
   for j in range(3):a[j]+=step*v[j]*(1 if self.mode=='linear' else b*(1-h*h))
   if self.mode!='linear':l[1]+=.055*e*h
  elif self.mode=='grow':
   ref=self.calc([v[0],0.,v[2]],p,l)
   self.benefit.append([(p-y)**2-(q-y)**2,(ref-y)**2-(q-y)**2])
   if i==2047:
    mat=np.array(self.benefit).reshape(4,128,2).mean(1)
    self.trials.append([deepcopy(l),mat.tolist()])
    if mat[:,0].mean()>.005 and mat[:,1].mean()>.003 and (mat[:,1]>0).sum()>=3:
     self.cell=self.trial;self.birth5=self.steps
    self.trial=None if self.cell else [[.0,.1,.0],.1]
    self.benefit=[]
  return out
def train(i,k,n=0,cut=False):
 a=Agent.restore(read_state(BASE/'T04'/f'accepted{8701+i}.json.gz'))
 a.es=a.ey=a.eprod=0.;a.steps=0;a.birth5=None;a.mode=k;a.cell=None;a.trial=None;a.trials=[];a.benefit=[]
 if k in ['fixed','no_trace','linear']:a.cell=[[0.,.1,0.],.1]
 if k=='grow':a.trial=[[0.,.1,0.],.1]
 seed=5050001+100*n+i
 c,y,r=u.tape(seed,4096,'noise' if n else 'train')
 if n:y=(np.random.default_rng(seed+900).random((4096,2))<[0,.16,.5,.84][n]).astype(int).tolist()
 for h,(im,b,coin) in enumerate(zip(c,y,r)):
  if cut and h in (91,1749,2678,4043):a=Agent.restore(json.loads(dumps(a.state())))
  d=a.choose(im,coin);a.observe(d,b[d[0]],True)
 return a.state()
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();before=dumps(a.state());r=[]
 for seed in range(5051001+i*4,5051005+i*4):
  for s in SC:
   data=u.tape(seed,256,s)
   l=play(a,data);v=play(a,data,1)
   assert np.array_equal(l[:,1:],v[:,1:]) and (l[:,0]+v[:,0]==1).all()
   r.append(l[:,2:].mean(0))
 a.reset();assert dumps(a.state())==before
 return dict(raw=np.array(r).tolist(),means=np.array(r).reshape(4,7,4).mean(0).tolist(),old=old)
def one(i):
 b={};r={}
 for k in arms:
  t=time.process_time();d=train(i,k);b[k]=d;sec=time.process_time()-t;t=time.process_time()
  r[k]=test(d,i);r[k].update(train=sec,test=time.process_time()-t,params=29+len(d['nodes'])*5+(0 if not d['cell'] else 3 if k=='linear' else 4),size=len(dumps(d)),birth=d['birth5'])
 assert train(i,'grow',cut=True)==b['grow']
 b['noise']=[train(i,'grow',n) for n in (1,2,3)]
 save_state(P/f'bank{8701+i}.json.gz',b);save_state(P/f'candidate{8701+i}.json.gz',b['grow'])
 return dict(arms=r,noise=[int(bool(q['birth5'])) for q in b['noise']],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def decide(r):
 m={k:np.array([d['arms'][k]['means'] for d in r]) for k in arms}
 main={k:v[:,:2,0].mean(1) for k,v in m.items()}
 dif=main['grow']-main['parent']
 old=(m['grow'][:,4:,0]-m['parent'][:,4:,0]).mean()
 n=np.sum([v['noise'] for v in r],0)
 g=sum(bool(v['arms']['grow']['birth']) for v in r)
 checks=[g>=6,n.max()<=1,dif.mean()>=.02,(dif>0).sum()>=7,dif[0]>=0,old>=-.01,all(v['arms']['grow']['old']==v['arms']['parent']['old'] for v in r)]
 return dict(accept=all(checks),checks=list(map(bool,checks)),g=g,noise=n.tolist(),old=float(old),summary={k:[float(v.mean()),int((main['grow']>v).sum()),m[k].mean(0).tolist()] for k,v in main.items()})
if __name__=='__main__':
 assert __debug__ and x.prev.sha(CORE)==CORE_SHA and x.prev.sha(P/'PLAN.md')=='a8fa858bf373634658b0a85f99a6cda0e8a5a9d4c68fa6e961391a84911d4ec6'
 if '--check' in sys.argv:
  doc=json.load(open(P/'results.json'));r=doc['rows'];v=decide(r);assert v==doc['decision']
  for i,k in enumerate(SEEDS):
   b=read_state(P/f'bank{k}.json.gz');d=read_state(P/f'accepted{k}.json.gz')
   assert d==(b['grow'] if v['accept'] else read_state(BASE/'T04'/f'accepted{k}.json.gz'))
   assert b['grow']==read_state(P/f'candidate{k}.json.gz') and Agent.restore(d).state()==d
   if not i or '--full' in sys.argv:
    assert train(i,'grow',cut=True)==b['grow']
    assert test(b['grow'],i)['raw']==r[i]['arms']['grow']['raw']
  print('05 replay OK')
 else:
  assert not (P/'results.json').exists()
  with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(one,range(8)))
  v=decide(r)
  for k in SEEDS:save_state(P/f'accepted{k}.json.gz',read_state(P/f'candidate{k}.json.gz' if v['accept'] else BASE/'T04'/f'accepted{k}.json.gz'))
  (P/'results.json').write_text(dumps(dict(rows=r,decision=v)))
  print({k:l for k,l in v.items() if k!='summary'})
  for k,(m,j,q) in v['summary'].items():print(k,round(m,5),j,[round(a[0],4) for a in q])
