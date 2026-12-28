from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t19 as t
import numpy as np
from concurrent.futures import ProcessPoolExecutor
PERIOD=(0,2,5,11)
def one(i):
    b=t.read_state(t.P/f'bank{8701+i}.json.gz')
    d=t.read_state(t.P/f'accepted{8701+i}.json.gz')
    assert b['grow']==d and b['local']['cells']==d['cells']
    agents=[t.Agent.restore(a) for a in [d,b['parent'],b['fixed'],b['local']]]
    for a in agents:a.reset()
    states=[t.dumps(a.state()) for a in agents]
    seed=91500001+i
    bits,water,rng=t.extra(i,seed,64)
    invert=np.random.default_rng(seed+2116).integers(2,size=64).tolist()
    results=[]
    for period in PERIOD:
        rows=[]
        for flip in range(3):
            c=[];y=[]
            for j,(pair,reward) in enumerate(zip(bits,water)):
                mov=period and (j%32//period)%2
                row=[(u^int(flip==2 or (flip==1 and k==invert[j//32])),v) for k,(u,v) in enumerate(pair)]
                c.append(row[::-1] if mov else row);y.append(reward[::-1] if mov else reward)
            rows.append([t.probe(a,(c,y,rng),32,period==5 and flip==1) for a in agents])
        results.append(rows)
    for a,s in zip(agents,states):
        a.reset();assert t.dumps(a.state())==s
    return results
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:r=np.array(list(pool.map(one,range(8))))
    m=r[...,0]*100
    print('T19, parent, fixed, local')
    print('direction x arm',m.mean((0,1)).round(4))
    for k,x in enumerate([*m.transpose(1,0,2,3),m.mean(1)]):
        v=x.mean(1)
        diff=v[:,0,None]-v[:,1:]
        print((PERIOD+('all',))[k],v.mean(0).round(4),diff.mean(0).round(4),(diff>0).sum(0))
        if k==4:print(diff.round(4))
    print('Brier',r[...,4].mean((0,1,2)).round(6))
