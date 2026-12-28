"""Leader independent paired tests on new seeds; same fixed parameters, no live tuning."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t23 as m
import numpy as np
from concurrent.futures import ProcessPoolExecutor
P=m.P
ARMS=['grow','fixed','threshold','single','ewma','parent','local']
CONDS=['static','fast','mixed','lasting','burst','noise']
def worker(i):
 k=8701+i
 b=m.read_state(P/f'bank{k}.json.gz')
 d=m.read_state(m.BASE/'T22'/f'accepted{k}.json.gz');q=m.Agent.restore(d);q.reset()
 assert q.state()==b['parent'] and q.state()['base']==b['grow']['base']
 assert d['cells']==b['grow']['cells']
 assert b['grow']['params']==b['fixed']['params']==d['params']+4
 assert len({b[k]['selected23'] for k in ['grow','fixed','threshold','single','ewma']})==1
 r={}
 for k in ARMS:
  z=m.test_seed(b[k],i,92130001,1024,True)
  r[k]={'reward':[z[s][0] for s in CONDS],'early':[z[s][1] for s in CONDS],'events':[z['events'][s] for s in CONDS]}
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:rows=list(p.map(worker,range(8)))
 z={k:{'reward_pct':(100*np.mean([r[k]['reward'] for r in rows],axis=0)).tolist(),'early_pct':(100*np.mean([r[k]['early'] for r in rows],axis=0)).tolist(),'events':np.sum([r[k]['events'] for r in rows],axis=0).tolist()} for k in ARMS}
 (P/'audit_result.json').write_text(m.dumps(dict(conditions=CONDS,rows=rows,summary=z,seed=[92130001,92130008])))
 print(z)
