import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t29 as t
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
 for j,k in enumerate(('null','low','biased')):
  d,A,z=t.rollout(p,i,92430001+i+100*j,2048,k);out[k]=z
 d=t.read_state(t.P/f'candidate{8701+i}.json.gz');assert d['s29']['kind']=='grow'
 for j,k in enumerate(('mix','linearworld','stable')):
  f=t.deepcopy(d);f['s29']['kind']='signed';f['s29']['pending']=None;f['s29']['active']=0
  g=t.deepcopy(f);g['s29']['bank']=[(a,b) for a,b in g['s29']['bank'] if a<6];g['s29']['bank']=[list(z) for z in g['s29']['bank']];g['s29']['loss']=[.25]*len(g['s29']['bank'])
  seed=92431001+i+100*j;_,_,z=t.rollout(f,i,seed,2048,k);_,_,u=t.rollout(g,i,seed,2048,k)
  out['ablation_'+k]=[z,u]
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:r=list(p.map(one,range(8)))
 (t.P/'red_result.json').write_text(t.dumps(r))
 for k in ('null','low','biased'):print(k,'birth roots',sum(v[k]['births']>0 for v in r),'temp mean',np.mean([v[k]['temp_steps'] for v in r]),'water',np.mean([v[k]['water'] for v in r]))
 for k in ('mix','linearworld','stable'):
  a=np.array([[z['water'] for z in v['ablation_'+k]] for v in r]);print(k,'ablation',a.mean(0),100*(a[:,0]-a[:,1]).mean(),(a[:,0]>a[:,1]).sum())
