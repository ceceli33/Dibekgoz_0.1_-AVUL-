"""Independent T24 repeat on different seeds; preserves frozen training."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t24 as m
import numpy as np
from concurrent.futures import ProcessPoolExecutor
P=m.P
ARMS=['grow','uncertain','ucb','random','legacy','greedy','parent']
CONDS=m.conditions
def worker(i):
 k=8701+i
 b=m.read_state(P/f'bank{k}.json.gz')
 d=m.read_state(m.BASE/'T23'/f'accepted{k}.json.gz');q=m.Agent.restore(d);q.reset()
 assert q.state()==b['parent'] and d['cells']==b['grow']['cells']
 for k in ['legacy','random','uncertain','ucb','greedy']:
  assert b[k]['fit22']==b['grow']['fit22'] and b[k]['selected24']==b['grow']['selected24']
  assert b[k]['cells']==d['cells']
 assert b['grow']['params']==b['uncertain']['params']==b['ucb']['params']
 r={}
 for k in ARMS:
  z=m.test_seed(b[k],i,92180001,1024,True)
  if k!='greedy':assert all(z['detail'][s]['explore']==64 for s in CONDS)
  r[k]={'reward':[z[s][0] for s in CONDS],'detail':z['detail']}
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:rows=list(p.map(worker,range(8)))
 z={k:{'reward_pct':(100*np.mean([r[k]['reward'] for r in rows],axis=0)).tolist(),'noise_explore_count':float(np.mean([r[k]['detail']['mixednoise']['explore_noisy'] for r in rows]))} for k in ARMS}
 (P/'audit_result.json').write_text(m.dumps(dict(conditions=CONDS,rows=rows,summary=z,seed=[92180001,92180008])))
 print(z)
