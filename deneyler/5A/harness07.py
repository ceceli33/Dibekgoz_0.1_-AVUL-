from nursery import *
import resource,t02 as x
def run(g):
 P,A,train,test,decide,plan=(g[k] for k in ('P','Agent','train','test','decide','PLAN'))
 prev=BASE/f'T{int(P.name[1:])-1:02d}'
 assert __debug__ and x.prev.sha(CORE)==CORE_SHA and x.prev.sha(P/'PLAN.md')==plan
 def origin(k):return read_state(prev/f'accepted{k}.json.gz')
 if '--check' in sys.argv:
  doc=json.load(open(P/'results.json'));r=doc['rows'];v=decide(r);assert v==doc['decision']
  for i,k in enumerate(SEEDS):
   b=read_state(P/f'bank{k}.json.gz');d=read_state(P/f'accepted{k}.json.gz')
   assert d==(b['grow'] if v['accept'] else origin(k))
   assert b['grow']==read_state(P/f'candidate{k}.json.gz') and A.restore(d).state()==d
   if not i or '--full' in sys.argv:
    assert train(i,True)==b
    assert test(b['grow'],i)==r[i]['arms']['grow']['metrics']
  print(P.name,'replay OK')
 else:
  assert not (P/'results.json').exists()
  with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(g['one'],range(8)))
  v=decide(r)
  for k in SEEDS:save_state(P/f'accepted{k}.json.gz',read_state(P/f'candidate{k}.json.gz') if v['accept'] else origin(k))
  (P/'results.json').write_text(dumps(dict(plan=plan,rows=r,decision=v)))
  print(v)
def worker(i,g):
 P,train,test=(g[k] for k in ('P','train','test'))
 t=time.process_time();b=train(i);sec=time.process_time()-t
 assert train(i,True)==b
 save_state(P/f'bank{8701+i}.json.gz',b);save_state(P/f'candidate{8701+i}.json.gz',b['grow'])
 r={}
 for k,d in b.items():
  t=time.process_time();m=test(d,i)
  r[k]=dict(metrics=m,time=time.process_time()-t,bytes=len(dumps(d)),params=d['params'])
 return dict(arms=r,train=sec,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
