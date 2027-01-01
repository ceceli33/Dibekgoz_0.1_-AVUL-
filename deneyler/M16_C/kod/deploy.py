"""One model only. Usage: python predict.py < input.json
Input {"obs":[[s,x,y,z],...8 rows...], "q":[[s,x,y],...]}
"""
import numpy as np
def encode(obs,query):
    a=np.empty((len(query),9,5),'f')
    a[:,:8,:4]=obs
    a[:,:8,4]=1.
    a[:,8,:3]=query
    a[:,8,3:]=0.
    a[:,:,:3]/=5.
    a[:,:,3]/=12.
    return a
def predict(net,p,obs,q):
    q=np.asarray(q,'f')
    if q.shape==(3,):q=q[None]
    if q.ndim!=2 or q.shape[1]!=3 or len(q)<1:raise ValueError('Need one or more triples')
    o=np.asarray(obs,'f')
    if o.shape!=(8,4) or not np.isfinite(o).all() or not np.isfinite(q).all():
        raise ValueError('Need eight observations and finite inputs')
    return (net.forward(p,encode(o,q))[0].reshape(-1)*12.).astype(float)
if __name__=='__main__':
    import sys, json, network
    from pathlib import Path
    with np.load(Path(__file__).with_name('weights.npz'),allow_pickle=False) as f:p=dict(f)
    d=json.load(sys.stdin)
    y=predict(network,p,d['obs'],d['q'])
    print(json.dumps(dict(raw=y.tolist(),integer=np.rint(y).astype(int).tolist()),allow_nan=False))
