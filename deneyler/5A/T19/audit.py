from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t16 as t
from concurrent.futures import ProcessPoolExecutor
import numpy as np
PERIODS=(1,3,7,4,32)
def env(i,period):
 seed=19117001+i
 data=t.worlds(i,seed,48,'static')
 for j,(c,w) in enumerate(zip(data[0],data[1])):
  if j%32//period%2:
   c.reverse();w.reverse()
 if period==4:assert data==t.worlds(i,seed,48,'move')
 return data
def one(i):
 d=t.read_state(t.P/f'accepted{8701+i}.json.gz')
 b=t.read_state(t.P/f'bank{8701+i}.json.gz')
 assert d==b['grow'] and d['cells']==b['fixed']['cells']
 agents=[t.Agent.restore(q) for q in (d,b['fixed'])]
 for a in agents:a.reset()
 reference=[t.dumps(a.state()) for a in agents]
 out=[]
 for period in PERIODS:
  data=env(i,period)
  out.append([t.probe(a,data,32,period==3) for a in agents])
 for a,v in zip(agents,reference):
  a.reset();assert t.dumps(a.state())==v
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:v=np.asarray(list(pool.map(one,range(8))))
 for k,m in enumerate(PERIODS):
  p=v[:,k,:,0];delta=100*(p[:,0]-p[:,1])
  print(m,100*p.mean(0),delta.mean(),int((delta>0).sum()),v[:,k,:,4].mean(0))
