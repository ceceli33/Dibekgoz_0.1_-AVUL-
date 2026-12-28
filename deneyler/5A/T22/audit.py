"""Leader independent red-world repeat at different seeds, no hidden reset."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t22 as m
import red22_pair as env
import numpy as np
from concurrent.futures import ProcessPoolExecutor
P=m.P
ARMS=['grow','fixed','single','ewma','parent','local']
CONDS=['static','fast','mixed']
def one(i):
 k=8701+i;b=m.read_state(P/f'bank{k}.json.gz');p=m.read_state(m.BASE/'T21'/f'accepted{k}.json.gz')
 a=m.Agent.restore(p);a.reset();d=a.state()
 assert d==b['parent'] and d['base']==b['grow']['base'] and p['cells']==b['grow']['cells']
 assert b['grow']['params']==b['fixed']['params']==p['params']+4
 assert b['grow']['selected22']==b['fixed']['selected22']==b['single']['selected22']==b['ewma']['selected22']
 out={}
 for k in ARMS:
  a=m.Agent.restore(b[k]);out[k]=[]
  for j,s in enumerate(CONDS):
   data,bd,after=env.world(i,92080001+i+50*j,s)
   z=m.roll(a,data,len(data[0]));mir=m.roll(a,data,len(data[0]),1)
   assert np.array_equal(z[:,1:],mir[:,1:]) and (z[:,0]+mir[:,0]==1).all()
   assert z[:,6].sum()==len(z)//16
   y=m.deepcopy(data[1])
   for e,hits in zip(z[:,0],y):hits[1-int(e)]^=1
   assert np.array_equal(z,m.roll(a,(data[0],y,data[2]),len(data[0])))
   out[k].append([float(z[:,2].mean()),float(z[:,3].mean()),float(z[after==1,2].mean()),float(z[after==0,2].mean())])
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:rows=list(p.map(one,range(8)))
 report={k:np.array([r[k] for r in rows]).mean(0).tolist() for k in ARMS}
 (P/'audit_result.json').write_text(m.dumps(dict(conditions=CONDS,seeds=[92080001,92080008],metrics=['reward','brier','first8','rest'],rows=rows,summary=report)))
 print(report)
