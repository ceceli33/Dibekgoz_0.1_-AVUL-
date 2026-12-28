"""Independent T21 audit; never fits or sets gates. Reserve 92030001+i."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t21 as t
import numpy as np
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
P=t.P
def one(i):
    seed=8701+i
    b=t.read_state(P/f'bank{seed}.json.gz')
    prior=t.read_state(t.BASE/'T20'/f'accepted{seed}.json.gz')
    # T20 is saved with the previous room's transient cursor, reset only for a new independent room.
    z=t.Agent.restore(prior);z.reset();reset_prior=z.state()
    assert b['parent']==reset_prior
    assert b['grow']['base']==reset_prior['base'] and b['grow']['cells']==prior['cells']
    assert b['grow']['params']==prior['params']+3 and b['fixed']['params']==b['grow']['params']
    assert b['grow']['selected21']==b['fixed']['selected21']==b['bayes_local']['selected21']
    assert b['grow']['total']==prior['total']+4096
    out={}
    for name in ['grow','parent','local','bayes_local','fixed','simple']:
        a=t.Agent.restore(b[name])
        a.reset()
        states=t.dumps(a.state())
        out[name]=[]
        for ix,s in enumerate(['new','reverse','one','flip']):
            data=t.stream(i,92030001+i+50*ix,40,s)
            # Same inputs, rewards for only chosen action. Mirror/unchosen-label tests.
            v=t.probe(a,data,32,True)
            out[name].append(v)
        a.reset()
        assert t.dumps(a.state())==states
        # Boundary handling is an explicit simulation feature; no claim to autonomous segmentation.
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p:rows=list(p.map(one,range(8)))
    names=rows[0].keys()
    report={}
    for k in names:
        z=np.array([r[k] for r in rows]);m=z.mean((0,1))
        report[k]={'reward_pct':100*float(m[0]),'early_pct':100*float(m[1]),'brier':float(m[-1]),'per_condition_pct':(100*z.mean(0)[:,0]).tolist()}
    (P/'audit_result.json').write_text(t.dumps(dict(conditions=['new','reverse','one','flip'],seeds=[92030001,92030008],rooms=40,rows=rows,summary=report)))
    print(report)
