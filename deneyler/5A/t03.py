import t02 as x
from nursery import *
from scipy.optimize import least_squares
from copy import deepcopy
import resource
P=BASE/'T03'
def learn(i):
 d=read_state(BASE/'T02'/f'accepted{8701+i}.json.gz')
 a=x.Ring.restore(d)
 c,y,r,_=x.tape(3030001+i,2048,'train')
 z=[];t=[];log=[]
 for im,b,u in zip(c['natural'],y,r):
  j=a.choose(im,u)
  z.append(j[4]);t.append(sum(v*math.tanh(x.dot(j[4],w)) for w,v in a.nodes))
  log.append(a.observe(j,b[j[0]],False))
 b=a.state()
 X,n=np.unique(z,axis=0,return_counts=True)
 Y=np.array([t[z.index(v.tolist())] for v in X])
 def fit(v):return np.sqrt(n)*(np.tanh(X@v[:4])*v[4]-Y)
 first=a.nodes[0]
 res=least_squares(fit,first[0]+[sum(u[1] for u in a.nodes)],max_nfev=600)
 m=deepcopy(b)
 if len(a.nodes)>1:m['nodes']=[[res.x[:4].tolist(),float(res.x[4])]]
 fixed=x.Ring(i,'fixed1')
 for im,bits,u in zip(c['natural'],y,r):
  j=fixed.choose(im,u);fixed.observe(j,bits[j[0]],True)
 drop=deepcopy(b);drop['nodes']=drop['nodes'][:1]
 c,y,r,_=x.tape(3030101+i,512,'train')
 g=x.Ring.restore(m);diff=[];sw=0
 for im,bits,u in zip(c['natural'],y,r):
  p,q=a.choose(im,u),g.choose(im,u)
  for j in [0,1]:diff.append(abs(a.score(j,p[3],im[j])[0]-g.score(j,q[3],im[j])[0]))
  sw+=int(p[0]!=q[0])
  for h,dec in [(a,p),(g,q)]:h.observe(dec,bits[dec[0]],False)
 ok=not sw and max(diff)<.003
 # Persist the training endpoint only. Validation outcomes never enter saved state.
 restore=deepcopy(m);restore['nodes']=deepcopy(b['nodes'])
 assert restore==b and b['base']['baby']['model']==d['base']['baby']['model']
 return dict(parent=b,merge=m,candidate=m if ok else b,drop=drop,fixed=fixed.state()),dict(maxerr=max(diff),sw=sw,ok=ok,nfit=res.nfev,trace=hashlib.sha256(dumps(log).encode()).hexdigest())
def test(d,i):
 a=x.Ring.restore(d)
 old=x.old(a,i)
 r=[]
 for seed in range(3030201+i*4,3030205+i*4):
  for s in ['fast','slow','partial','noise']:
   data=x.tape(seed,256,s)
   l,v=x.play(a,data,'natural',0);h,q=x.play(a,data,'natural',1)
   assert np.array_equal(l[:,1:],h[:,1:]) and (l[:,0]+h[:,0]==1).all()
   r.append([seed,s,v])
 return dict(raw=r,main=np.mean([v for _,s,v in r if s!='noise'],axis=0).tolist(),noise=np.mean([v for _,s,v in r if s=='noise'],axis=0).tolist(),old=old,n=len(a.nodes),params=29+5*len(a.nodes),size=len(dumps(d)))
def one(i):
 t=time.process_time();bank,fit=learn(i);sec=time.process_time()-t
 k=8701+i
 for key,v in [('bank',bank),('candidate',bank['candidate'])]:
  path=P/f'{key}{k}.json.gz'
  save_state(path,v);assert read_state(path)==v
 t=time.process_time()
 res={j:test(d,i) for j,d in bank.items() if j!='merge'}
 return dict(seed=k,fit=fit,arms=res,train=sec,test=time.process_time()-t,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def decide(rows):
 def a(k):return np.array([r['arms'][k]['main'] for r in rows])
 def n(k):return sum(r['arms'][k]['n'] for r in rows)
 diff=a('candidate')-a('parent')
 return dict(means={k:a(k).mean(0).tolist() for k in rows[0]['arms']},counts={k:n(k) for k in rows[0]['arms']},diff=diff[:,0].tolist(),accept=bool(n('parent')-n('candidate')>=8 and min(diff[:,0])>=-.005 and diff[:,0].mean()>=-.002 and diff[:,1].mean()<=.001 and all(r['arms']['candidate']['old']==r['arms']['parent']['old'] for r in rows)))
if __name__=='__main__':
 assert __debug__ and x.prev.sha(P/'PLAN.md')=='459339da727f935373f87eb387b4c0ebef45cb39d0bcaf267f9ddcd7dc59ef7a' and x.prev.sha(CORE)==CORE_SHA
 if '--check' in sys.argv:
  doc=json.loads((P/'results.json').read_text());rows=doc['rows']
  assert decide(rows)==doc['decision']
  for i,k in enumerate(SEEDS):
   b=read_state(P/f'bank{k}.json.gz');d=read_state(P/f'accepted{k}.json.gz')
   assert d==(b['candidate'] if doc['decision']['accept'] else read_state(BASE/'T02'/f'accepted{k}.json.gz'))
   assert x.Ring.restore(d).state()==d and b['candidate']==read_state(P/f'candidate{k}.json.gz')
   if '--full' in sys.argv or not i:
    assert learn(i)==(b,rows[i]['fit'])
    assert test(b['candidate'],i)==rows[i]['arms']['candidate']
  print('T03 replay OK')
 else:
  assert not (P/'results.json').exists()
  with x.ProcessPoolExecutor(4) as pool:rows=list(pool.map(one,range(8)))
  val=decide(rows)
  for i,k in enumerate(SEEDS):
   save_state(P/f'accepted{k}.json.gz',read_state(P/f'candidate{k}.json.gz' if val['accept'] else BASE/'T02'/f'accepted{k}.json.gz'))
  (P/'results.json').write_text(dumps(dict(rows=rows,decision=val)))
  print(val,[r['fit']['maxerr'] for r in rows])
