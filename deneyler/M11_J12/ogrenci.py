"""Student process. No answer keys, family names or training data."""
import sys, json, time, resource, numpy as np
from pathlib import Path
import network
from predict import predict
def read(path):
    with np.load(path,allow_pickle=False) as f: return dict(f)
p=read('weights.npz')
early=read('at30.npz') if Path('at30.npz').exists() else None
for i,line in enumerate(sys.stdin):
    obs,q=json.loads(line)
    o=np.asarray(obs,'f')
    assert o.shape==(8,4) and np.shape(q)==(64,3)
    mixed=o.copy(); mixed[:,3]=np.roll(o[:,3],1)
    noisy=o.copy(); noisy[i%8,3]+=10 if i%2==0 else -10
    a={}
    if not i:predict(network,p,obs,q)
    for field,par,src in [('final',p,obs),('reversed',p,obs[::-1]),('shifted',p,mixed),('noise',p,noisy),('at30',early,obs)]:
        if par is None:continue
        t=time.process_time_ns()
        y=predict(network,par,src,q)
        if field=='final':a['ms']=(time.process_time_ns()-t)/1.e6
        assert y.shape==(64,) and np.isfinite(y).all()
        a[field]=y.tolist()
    a['KiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(a,allow_nan=False,separators=(',',':')))
