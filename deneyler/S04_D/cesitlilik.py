"""Ek mekanizma deneyi. Her kol aynı sorgu, kimlik ve olay dizilimini görür.
Bire bir hareket koşulunu eğitimde kaldırmanın etkisi. Girdi ve etiket ayrı.
"""
from sinav import *
from birliktelik import start,forward
from ogren import LR,STEPS,BATCH,update
from dunya import TRAIN
from yabanci import anon,pred,counts

SERI=(2003,2111,2203,2309,2411,2503,2609,2707)
KOLLAR=('birebir','serbest','ters','rastgele')

def data(g,r,arm):
    n,b=6,BATCH
    ids,w=worlds(g,b,n,False)
    free=g.integers(n,size=w.shape)
    if arm!='birebir':w=free
    x=observe(ids,w,g.random((b,4*n)).argsort(1)).reshape(b,-1)
    s=g.integers(n,size=b)
    c=TRAIN[g.integers(len(TRAIN),size=b)]
    q=question(ids,s,c,g.integers(3,size=b))
    y=ids[np.arange(b),move(w,s,c[:,::-1] if arm=='ters' else c)]
    ix=np.flatnonzero(g.random(b)<.5)
    y[ix]=ids[ix,move(w[ix],s[ix],c[ix,:1])]
    part=np.column_stack((ids[ix,s[ix]],SYMBOLS[32+c[ix,0]],np.full(len(ix),-1)))
    q[ix]=np.take_along_axis(part,g.random(part.shape).argsort(1),1)
    if arm=='rastgele':y=ids[np.arange(b),r.integers(n,size=b)]
    return x,q,y

def fit(args):
    d,s,a=args
    p=start(s)
    g=np.random.default_rng(791809+s)
    r=np.random.default_rng(880177+s)
    opt={}
    seq,all_x=hashlib.sha256(),hashlib.sha256()
    for i in range(1,STEPS+1):
        x,q,y=data(g,r,a)
        seq.update(x.reshape(BATCH,-1,3)[:,:,:2].tobytes()+q.tobytes())
        all_x.update(x.tobytes()+q.tobytes())
        loss,gr=forward(p,x,q,target=y)
        if not np.isfinite(loss):raise ValueError()
        update(p,opt,gr,i,LR)
    path=d/f'{a}_{s}.npz'
    np.savez(path,**p)
    return (a,s,seq.hexdigest(),all_x.hexdigest(),sha(path))

if __name__=='__main__':
    d=Path(sys.argv[1]);d.mkdir(exist_ok=False)
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        result=list(pool.map(fit,[(d,s,a) for s in SERI for a in KOLLAR]))
    for s in SERI:
        assert len({k for a,ss,k,x,h in result if ss==s})==1
        assert len({x for a,ss,k,x,h in result if ss==s and a!='birebir'})==1
    assert all(sha(d/f'{a}_{s}.npz')==h for a,s,k,x,h in result)
    with (d/'kayit.json').open('x') as f:json.dump(result,f)
