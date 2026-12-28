"""CPU-only independent probe of temporal binding. Standard library + NumPy."""
import hashlib, itertools, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in (HERE.parent,HERE.parent/'AVUL100') if (p/'agent100.py').exists())
sys.path.insert(0,str(ROOT))
from duyu100 import np,rng,calibrate,bind,see,hear,camera,sound,law

BASE=910780000
N=216
M=180
def rules():
    # Include each bijection at least once, avoid the T95 assignment per student.
    g=rng(BASE)
    choices=list(itertools.permutations(range(3)))
    while True:
        rs=g.permutation(choices+choices[:2]).tolist()
        if all(row!=law(i)[0] for i,row in enumerate(rs)):return rs
def student(i,rule):
    seed=BASE+1000*(1+i)
    p,cal=calibrate(seed)
    # Environment, color/size, and all observation noise independent of condition.
    g=rng(seed+1)
    shapes=g.integers(3,size=N+4)
    lags=dict(fixed=np.full(N,i%4),jitter=g.integers(4,size=N),outside=np.full(N,4))
    kinds={k:[rule[s] for s in shapes[np.arange(N)+4-d]] for k,d in lags.items()}
    kinds['independent']=g.integers(3,size=N).tolist()
    g=rng(seed+2)
    visual=[see(p,camera(g,s,g.integers(3),g.integers(2)))[0] for s in shapes[4:]]
    # Same new hard clips for every condition, balanced target labels.
    g=rng(seed+3)
    target=g.permutation(np.repeat(np.arange(3),M//3))
    controls=g.permutation(target)
    heard=[hear(p,sound(g,rule[s],g.integers(2),True)) for s in target]
    def score(b):
        prediction=np.asarray(b['match'])[heard]
        return dict(right=int((prediction==target).sum()),
                    independent_right=int((prediction==controls).sum()),
                    exact_map=all(b['match'][a]==s for s,a in enumerate(rule)))
    test_lag=rng(seed+4).integers(4,size=M)
    cases={}
    for case,events in kinds.items():
        g=rng(seed+5)
        audio=[hear(p,sound(g,a,g.integers(2))) for a in events]
        checks={}
        for n in [24,N]:
            b=bind(visual[:n],audio[:n])
            assert np.all(np.asarray(b['counts']).sum(axis=(1,2))==n-3)
            if case=='independent':timing_hits=None
            elif case=='jitter':timing_hits=int((test_lag==b['lag']).sum())
            else:timing_hits=M*int(b['lag']==lags[case][0])
            checks[str(n)]={**b,**score(b),'timing_hits':timing_hits}
        cases[case]=dict(train_heard=audio,train_true=events,checks=checks)
    # Conditional randomization reference. Same visual classes, same acoustic predictions.
    gp=rng(seed+6)
    shuffled=[]
    for k in range(64):
        b=bind(visual,gp.permutation(cases['fixed']['train_heard']))
        shuffled.append(dict(**score(b),lag=b['lag'],match=b['match']))
    return dict(i=i,seed=seed,rule=rule,cal=cal,shape=shapes.tolist(),observed=visual,
                fixed=i%4,jitter=lags['jitter'].tolist(),test_jitter=test_lag.tolist(),
                test_shape=target.tolist(),test_heard=heard,null_target=controls.tolist(),
                arms=cases,shuffled=shuffled)
def run():
    out=[student(i,r) for i,r in enumerate(rules())]
    stats={}
    for case in out[0]['arms']:
        stats[case]={}
        for n in ('24',str(N)):
            rows=[rec['arms'][case]['checks'][n] for rec in out]
            stats[case][n]=dict(right=sum(b['right'] for b in rows),
                independent_right=sum(b['independent_right'] for b in rows),
                exact=sum(b['exact_map'] for b in rows),
                timing_hits=None if case=='independent' else sum(b['timing_hits'] for b in rows),
                lag=[b['lag'] for b in rows])
    draws=[[rec['shuffled'][k] for rec in out] for k in range(64)]
    stats['permutation']=dict(right=[sum(b['right'] for b in row) for row in draws],
                             exact=[sum(b['exact_map'] for b in row) for row in draws])
    hashes={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
            for f in ('duyu100.py','gorme100/vision.py','ses100/hearing.py')}
    return dict(training=N,hard=M,base=BASE,hashes=hashes,rows=out,summary=stats)
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,sort_keys=True,allow_nan=False))
