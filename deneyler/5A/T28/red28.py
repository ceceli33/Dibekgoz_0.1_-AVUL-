import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t28 as t
import numpy as np
from concurrent.futures import ProcessPoolExecutor
orig=t.env
def env(i,seed,n,kind):
 if kind=='low':
  (c,v,y,r),cuts,phase=orig(i,seed,n,'null');y=(np.random.default_rng(seed+9317).random((n,2))<.2).astype(int).tolist();return (c,v,y,r),cuts,phase
 return orig(i,seed,n,kind)
t.env=env

def one(i):
 p=t.init(i,'grow');out={}
 for j,k in enumerate(('low','null','biased','linear','switch')):
  d,A,z=t.rollout(p,i,92380001+i+100*j,2048,k);out[k]=z
 d=t.read_state(t.P/f'accepted{8701+i}.json.gz');assert d['s28']['kind']=='grow'
 for k in ('switch','stable'):
  f=t.deepcopy(d);f['s28']['kind']='fullbank';f['s28']['pending']=None;f['s28']['active']=0
  g=t.deepcopy(f);g['s28']['bank']=g['s28']['bank'][:1];g['s28']['loss']=g['s28']['loss'][:1]
  seed=92381001+i+100*(k=='stable');_,_,z=t.rollout(f,i,seed,2048,k);_,_,u=t.rollout(g,i,seed,2048,k)
  out['ablation_'+k]=[z,u]
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:r=list(p.map(one,range(8)))
 (t.P/'red_result.json').write_text(t.dumps(r))
 for k in ('low','null','biased','linear','switch'):print(k,'birth roots',sum(v[k]['births']>0 for v in r),'temp mean',np.mean([v[k]['temp_steps'] for v in r]),'water',np.mean([v[k]['water'] for v in r]))
 for k in ('switch','stable'):
  a=np.array([[z['water'] for z in v['ablation_'+k]] for v in r]);print(k,'ablation',a.mean(0),100*(a[:,0]-a[:,1]).mean(),(a[:,0]>a[:,1]).sum())
