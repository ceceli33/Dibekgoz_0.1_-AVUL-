"""A paired single-decision intervention on an accepted T28 copy, including
greedy and exploration logic, without changing the actual state trajectory.
python -B etki.py PATH_TO_5A > etki.json
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import t40 as t
from t32 import Agent
import json,numpy as np
assert __debug__ and Agent.decision.__module__=='t08'
def measure(i):
    seed=77000101+i
    n=2048
    tape=t.m.env(i,seed,n,'mix')[0]
    _,d,_=t.direct_modes(i)
    ag=Agent.restore(d)
    ag.reset()
    ag.s28.update(rows=[],pending=None,loss=[.25]*len(ag.s28['bank']),active=0)
    model=ag.b.model
    assert model.n_in==12 and model.v.shape==(2,) and model.w.shape==(2,13)
    rows=[]
    changed=0
    explore=0
    for i0,(C,V,Y,R) in enumerate(zip(*tape)):
        if i0 and i0%32==0:ag.reset()
        saved=(ag.cursor,ag.done,model.v)
        try:
            model.v=np.zeros_like(model.v)
            alt,_,flip=ag.choose28(C,V,R)
        finally:
            ag.cursor,ag.done,model.v=saved
        dec,f,e=ag.choose28(C,V,R)
        changed+=int(alt[0]!=dec[0])
        explore+=int(flip!=e)
        y=Y[dec[0]]
        z=ag.observe(dec,y,False)
        ag.update32(f,y)
        rows.append([dec[0],z[1],z[2],z[3],e])
    end,X,_=t.rollout(d,i,seed,n,'mix')
    assert ag.state()==end and np.array_equal(X[:,:5],np.array(rows))
    return dict(seed=seed,n=n,changed_choices=changed,changed_exploration=explore,
                exact=True,plastic_size=[12,2,1],training_steps=int(model.n))
if __name__=='__main__':
    t.lockcheck()
    rows=[measure(i) for i in range(8)]
    print(json.dumps(dict(rows=rows,n=sum(r['n'] for r in rows),
                          changed_choices=sum(r['changed_choices'] for r in rows),
                          changed_exploration=sum(r['changed_exploration'] for r in rows)),indent=2))
