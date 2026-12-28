"""Independent equal-input test, reference performance and saved-lineage checks."""
from t20 import *
def compare(i):
 k=8701+i
 a=Agent.restore(read_state(P/f'accepted{k}.json.gz'))
 d=read_state(BASE/f'T00/seed{k}.json.gz')['dynamic']
 v=compute_views();seed=91040001+i;out=[]
 for s in TEST:
  r=[]
  for b in (Baby.restore(d),Baby(k,'direct_titan')):
   b.reset();r.append(rollout(b,v,seed,s,512)[1]['water_rise'])
  a.reset();t=Tape(seed,s,512);y=[]
  for j,u in enumerate(np.random.default_rng(seed+300000).random((512,2))):
   g=a.choose([None,None],u)
   y.append(a.observe(g,int(t.apply(j,g[0],g[3])>g[3]),False)[2])
  out.append(r+[float(np.mean(y))])
 new=[]
 for s in conditions[:3]:
  data=blind(i,s)
  assert np.array_equal(roll(base(i,16,pre16.Agent),data),roll(Agent.restore(read_state(P/f'bank{k}.json.gz')['t16']),data))
  b=Baby.restore(d);res=[]
  for t,(_,y,r) in enumerate(zip(*data)):
   if t%32==0:b.reset()
   q=b.choose(v,r);res.append(b.observe(q,min(9,q[3]+2*y[q[0]]),False)[0])
  new.append(float(np.mean(res)))
 return out,new
if __name__=='__main__':
 assert x.prev.sha(CORE)==CORE_SHA
 with x.ProcessPoolExecutor(4) as pool: rows=list(pool.map(compare,range(8)))
 z=np.array([r[0] for r in rows]);m=z[:,:3].mean(1)
 print(z.mean(0),m.mean(0),(m[:,2]>m[:,0]).sum(),m[0],np.mean([r[1] for r in rows]))
 f=P/'comparison.json'
 if f.exists():assert dumps(rows)==f.read_text()
 else:f.write_text(dumps(rows))
