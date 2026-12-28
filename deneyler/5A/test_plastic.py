"""Independent CPU check. Run python test_plastic.py > plastic_metrics.json"""
import json
import numpy as np
from plastic import Plastic

TRAIN, BLIND = 2048, 512
SEEDS = list(range(501,517))


def data(seed,case,n):
    # Four binary cues and one independent continuous nuisance coordinate.
    # The first two bits cover the same discrete alphabet in both splits.
    # Distinct observations are novel, the underlying rules are not.
    rng=np.random.default_rng(seed)
    X=2.*rng.integers(2,size=(n,5))-1.
    X[:,4]=rng.uniform(-1.,1.,n)
    random=rng.integers(2,size=n)
    Y={'one_cue':X[:,0]>0,
       'two_cue':X[:,0]*X[:,1]>0,
       'coin':random}[case].astype(int)
    return X,Y


def frozen(model,X,Y):
    before=json.dumps(model.state(),sort_keys=True)
    p=np.array([model.predict(x) for x in X])
    assert before==json.dumps(model.state(),sort_keys=True)
    return dict(accuracy=float(np.mean((p>=.5)==Y)), brier=float(np.mean((p-Y)**2)))


def trial(seed,case):
    A=Plastic(5,seed)
    B=Plastic(5,seed,adaptive=False)
    X,Y=data(seed+10000,case,TRAIN)
    U,V=data(seed+20000,case,BLIND)
    assert not set(map(tuple,X)).intersection(map(tuple,U))
    assert np.array_equal(A.v,B.v) and np.array_equal(A.w,B.w)
    changes=[]
    for i,(x,y) in enumerate(zip(X,Y)):
        pa=A.update(x,y)
        pb=B.update(x,y)
        if i<128:
            assert pa==pb
        if A.last_edit is not None and A.last_edit[0]==i+1:
            changes.append(list(A.last_edit))
    a,b=frozen(A,U,V),frozen(B,U,V)
    s=A.stats()
    assert s['units']==8+s['grown']-s['merged']-s['pruned']
    return dict(seed=seed,case=case,adaptive=a,fixed=b,topology=s,edits=changes)


def resume_tests():
    X,Y=data(4212,'two_cue',889)
    m=Plastic(5,33)
    times=[0,64,76,127,128,257,509]
    snapshots={}
    scores=[]
    for i,(x,y) in enumerate(zip(X,Y)):
        if i in times:
            snapshots[i]=json.dumps(m.state(),allow_nan=False)
        before=m.predict(x)
        scores.append(m.update(x,y))
        assert before==scores[-1]
    for i,s in snapshots.items():
        r=Plastic.restore(json.loads(s))
        for j in range(i,len(scores)):
            assert r.update(X[j],Y[j])==scores[j]
        assert m.state()==r.state()
    return {'resume_points':times, 'with_pending':[t for t,s in snapshots.items()
               if json.loads(s)['pending'] is not None], 'n':len(X)}


def compare(rows):
    per={k:float(np.mean([r[k]['accuracy'] for r in rows])) for k in ('adaptive','fixed')}
    br={k:float(np.mean([r[k]['brier'] for r in rows])) for k in ('adaptive','fixed')}
    delta=[r['adaptive']['accuracy']-r['fixed']['accuracy'] for r in rows]
    totals={k:sum(r['topology'][k] for r in rows) for k in ('grown','pruned','merged','proposed')}
    return dict(accuracy=per,brier=br,
                wins_ties_losses=[sum(x>0 for x in delta),sum(x==0 for x in delta),sum(x<0 for x in delta)],
                edits=totals,mean_final_units=float(np.mean([r['topology']['units'] for r in rows])))


def posthoc_capacity():
    """Exploratory after the base run reached ceiling. No parameter changes."""
    raw = []
    for seed in SEEDS:
        # Same paired two-cue task, fresh independent streams and a smaller start.
        X,Y=data(seed+30000,'two_cue',TRAIN)
        U,V=data(seed+40000,'two_cue',BLIND)
        row={'seed':seed}
        for name,udim,adaptive in [('small',2,False),('grow',2,True),('wide',8,False)]:
            model=Plastic(5,seed,adaptive=adaptive,units=udim)
            units=0
            for x,y in zip(X,Y):
                units+=len(model.v)
                model.update(x,y)
            row[name]=dict(**frozen(model,U,V),**model.stats(),mean_units=units/TRAIN)
        raw.append(row)
    group={name:{key:float(np.mean([z[name][key] for z in raw]))
                 for key in ('accuracy','brier','mean_units','units','grown','merged','pruned')}
           for name in ('small','grow','wide')}
    return dict(summary=group,raw=raw)


if __name__=='__main__':
    traj=resume_tests()
    raw=[]; ag={}
    for case in ('one_cue','two_cue','coin'):
        rows=[trial(seed,case) for seed in SEEDS]
        ag[case]=compare(rows)
        raw+=rows
    print(json.dumps(dict(version=Plastic.VERSION,numpy=np.__version__,train_steps=TRAIN,
                          blind_steps=BLIND,resume=traj,summary=ag,runs=raw,
                          exploratory_posthoc_capacity=posthoc_capacity()),
                     indent=1,ensure_ascii=False,allow_nan=False))
