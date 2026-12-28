import t05 as w
from t05 import u,x,resource,SC,deepcopy
from nursery import *
P=BASE/'T06'
arms=['grow','fixed','no_trace','parent','sign']
class Agent(w.Agent):
 def score(self,j,water,c):
  p,f,h=super().score(j,water,c)
  if h is not None and self.links:p=x.sigmoid(x.logodds(p)+sum(k*h[0][i] for i,k in self.links))
  return p,f,h
def fit(A,B,Y):
 # Batch damped Newton updates, weak L2 on corrections
 wt=np.zeros(A.shape[1])
 for _ in range(16):
  p=1/(1+np.exp(-np.clip(B+A@wt,-30,30)))
  h=A.T@((p*(1-p))[:,None]*A)+np.eye(len(wt))*2
  move=np.linalg.solve(h,A.T@(p-Y)+2*wt)
  wt-=move/max(1.,np.linalg.norm(move)/2)
  if np.linalg.norm(move)<1e-9:break
 return wt
def train(i,n=0,cut=False):
 a=Agent.restore(read_state(BASE/'T05'/f'accepted{8701+i}.json.gz'))
 a.mode='pass';a.links=[];a.cell=None;a.es=a.ey=a.eprod=0.;a.total=13312
 seed=6060001+100*n+i
 c,y,r=u.tape(seed,4096,'noise' if n else 'train')
 if n:y=(np.random.default_rng(6064001+100*n+i).random((4096,2))<[0,.16,.5,.84][n]).astype(int).tolist()
 data=[]
 for t,(im,b,v) in enumerate(zip(c,y,r)):
  if cut and t in (95,1924,3072,3981):
   st,data=json.loads(dumps([a.state(),data]));a=Agent.restore(st)
  d=a.choose(im,v);y0=b[d[0]];data.append([*d[4][0],x.logodds(d[1]),y0])
  a.observe(d,y0,False);a.total+=1
 X=np.array(data);B=X[:,3];Y=X[:,4]
 models={};loss=[]
 for mask in range(8):
  ix=[j for j in range(3) if mask&(1<<j)]
  A=X[:,ix]
  wt=fit(A[:3072],B[:3072],Y[:3072])
  models[mask]=[[j,float(v)] for j,v in zip(ix,wt)]
  loss.append(((1/(1+np.exp(-B[3072:]-A[3072:]@wt))-Y[3072:])**2).reshape(4,-1).mean(1))
 L=np.array(loss);M=L.mean(1);base=min([0,1,4,5],key=lambda j:M[j])
 best=min([j for j in models if M[j]<=min(M)+.0005],key=lambda j:(len(models[j]),M[j]))
 take=bool(best&2 and M[0]-M[best]>.005 and M[base]-M[best]>.002 and (L[base]>L[best]).sum()>=3)
 bank={}
 for k,mask in zip(arms,[best if take else 0,7,5,0,0]):
  a.links=models[mask];a.mode='sign' if k=='sign' else 'pass'
  bank[k]=a.state()
 return bank,dict(loss=L.tolist(),models=list(models.values()),best=best,base=base,take=take)
def test(d,i):
 a=Agent.restore(d);old=x.old(a,i);a.reset();start=dumps(a.state());r=[]
 for seed in range(6061001+4*i,6061005+4*i):
  for s in SC:
   c,y,v=u.tape(seed,256,s)
   z=u.play(a,(c,y,v));h=u.play(a,(c,y,v),1)
   assert np.array_equal(z[:,1:],h[:,1:]) and (z[:,0]+h[:,0]==1).all()
   if s=='short':
    for j,b in zip(z[:,0],y):b[1-int(j)]^=1
    assert np.array_equal(z,u.play(a,(c,y,v)))
   r.append(z[:,2:].mean(0))
 a.reset();assert dumps(a.state())==start
 return dict(old=old,raw=np.array(r).tolist(),means=np.array(r).reshape(4,7,4).mean(0).tolist())
def one(i):
 t=time.process_time();bank,h=train(i);sec=time.process_time()-t
 assert (bank,h)==train(i,cut=True)
 res={}
 for k,d in bank.items():
  t=time.process_time();res[k]=test(d,i);res[k].update(test=time.process_time()-t,params=29+len(d['nodes'])*5+len(d['links']),size=len(dumps(d)),birth=bool(d['links']))
 noise=[train(i,n) for n in (1,2,3)]
 bank['noise']=[[b['grow'],q] for b,q in noise]
 save_state(P/f'bank{8701+i}.json.gz',bank);save_state(P/f'candidate{8701+i}.json.gz',bank['grow'])
 return dict(arms=res,fit=h,train=sec,noise=[int(q['take']) for b,q in noise],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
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
 assert __debug__ and x.prev.sha(CORE)==CORE_SHA and x.prev.sha(P/'PLAN.md')=='bc8e9eec7d50fefb79e77fe486e75a5ba7b3583ec8fbee4f26337a2945bfd2ce'
 if '--check' in sys.argv:
  doc=json.load(open(P/'results.json'));r=doc['rows'];v=decide(r);assert v==doc['decision']
  for i,k in enumerate(SEEDS):
   b=read_state(P/f'bank{k}.json.gz');d=read_state(P/f'accepted{k}.json.gz')
   assert d==(b['grow'] if v['accept'] else read_state(BASE/'T05'/f'accepted{k}.json.gz'))
   assert b['grow']==read_state(P/f'candidate{k}.json.gz') and Agent.restore(d).state()==d
   if not i or '--full' in sys.argv:
    assert train(i,cut=True)[0]['grow']==b['grow']
    assert test(b['grow'],i)['raw']==r[i]['arms']['grow']['raw']
  print('06 replay OK')
 else:
  assert not (P/'results.json').exists()
  with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(one,range(8)))
  v=decide(r)
  for k in SEEDS:save_state(P/f'accepted{k}.json.gz',read_state(P/f'candidate{k}.json.gz' if v['accept'] else BASE/'T05'/f'accepted{k}.json.gz'))
  (P/'results.json').write_text(dumps(dict(rows=r,decision=v)))
  print({k:l for k,l in v.items() if k!='summary'})
  for k,(m,j,q) in v['summary'].items():print(k,round(m,5),j,[round(a[0],4) for a in q])
