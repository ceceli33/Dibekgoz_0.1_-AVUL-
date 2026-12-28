import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t15 as t
import numpy as np
from concurrent.futures import ProcessPoolExecutor

def one(i):
    seed=16117001+i
    rng=np.random.default_rng([seed,16])
    models=[t.base(i,14,t.prior.Agent),t.base(i,15,t.Agent),t.base(i,15,t.Agent)]
    models[2].w15[4]=0.
    data=t.scene(i,seed,512,err=0)
    outcomes=[]
    for c,y,r in zip(*(v[::32] for v in data)):
        flips=[rng.choice(16,2,replace=False) for _ in c]
        trials=[]
        for offset in range(3):
            masks=[sum(1<<int(b) for b in f[:offset]) for f in flips]
            for turn in range(2):
                cu=[(v^turn,k^m) for (v,k),m in zip(c,masks)]
                trial=[]
                for model in models:
                    model.reset()
                    d,_,e=model.decision(cu,r)
                    j,p=d[:2]
                    trial.append([y[j],(y[j]-p)**2,int(e)])
                trials.append(trial)
        outcomes.append(trials)
    return np.mean(outcomes,axis=0).reshape(3,2,3,3)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p:res=np.asarray(list(p.map(one,range(8))))
    print('offset x flip x (T14,T15,T15-no-d) x (water,Brier,probe)')
    print(res.mean(0).round(5))
    d=100*(res[:,2,:,:,0]-res[:,0,:,:,0])
    print('delta in points',d.mean(0),'wins',(d>0).sum(0))
    print('T15 only',d[:,:,1])
