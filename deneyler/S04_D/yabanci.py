"""Ek keşif. dogrula.py ile aynı sekiz eğitim akışı. Sınavda bütün semboller yeni."""
from sinav import *
from dogrula import FRESH
from birliktelik import start,forward
from ogren import LR,STEPS,BATCH,update
from dunya import batch

def train_extra(args):
    d,seed=args
    g=np.random.default_rng(71011+seed)
    p=start(seed)
    opt={}
    for i in range(1,STEPS+1):
        x,q,y=batch(g,BATCH,short=.5)
        loss,gr=forward(p,x,q,target=y)
        if not np.isfinite(loss):raise ValueError()
        update(p,opt,gr,i,LR)
    file=d/f'association_{seed}.npz'
    np.savez(file,**p)
    return sha(file)

def anon(z,g):
    ids,w,s,c,o=z
    x,q,y=test_set(z)
    remap=np.tile(np.arange(D),(N,1))
    for i in range(N):
        unused=np.setdiff1d(SYMBOLS[16:32],ids[i])
        remap[i,SYMBOLS[32:]]=g.choice(unused,4,replace=False)
    ix=np.arange(N)
    xa=remap[ix[:,None],x]
    qa=remap[ix[:,None,None],q]
    assert np.isin(xa,SYMBOLS[16:32]).all() and np.isin(qa,SYMBOLS[16:32]).all()
    return xa,qa,y

def pred(p,arr,cond='normal'):
    x,q,y=arr
    a=np.concatenate([forward(p,np.repeat(x[i:i+16],6,0),q[i:i+16].reshape(-1,3),condition=cond).argmax(1).reshape(-1,6)
                      for i in range(0,len(x),16)])
    return a

def counts(a,y):
    return [int((a==y).sum()),int((a==y).all(1).sum())]

def test_extra(args):
    d,d2,seed=args
    g=np.random.default_rng(303407)
    z=make(303401,8)
    new=anon(z,g)
    ordinary=test_set(z)
    with np.load(d/f'association_{seed}.npz',allow_pickle=False) as f:p=dict(f)
    with np.load(d2/f'mixed_{seed}.npz',allow_pickle=False) as f:ref=dict(f)
    h=digest(p)
    results={'tohum':seed}
    base=pred(p,ordinary)
    alien=pred(p,new)
    results['ilk']=counts(base,new[-1])
    results['tum_adlar_yeni']=counts(alien,new[-1])
    results['degisen']=int((base!=alien).sum())
    results['dogrusal']=panel(ref,'linear',new)[0]
    results['esit_siklik']=bool(all(np.all(np.unique(r,return_counts=True)[1]==8) for r in new[0]))
    for c in ('no_control','rotate','misbind'):
        results[c]=counts(pred(p,new,c),new[-1])
    results['egitimsiz']=counts(pred(start(seed),new),new[-1])
    ids,w,s,c,o=make(303403,8,False)
    # Yalnız bir hedefe çok sayıda kaynağın bağlanabildiği ayrı panel.
    free=(ids,g.integers(8,size=w.shape),s,c,o)
    many=anon(free,g)
    results['birlesen']=counts(pred(p,many),many[-1])
    assert h==digest(p)
    return results

if __name__=='__main__':
    d=Path(sys.argv[1]);d.mkdir(exist_ok=False)
    d2=Path(sys.argv[2])
    with ProcessPoolExecutor(max_workers=int(sys.argv[3])) as pool:
        hashes=list(pool.map(train_extra,[(d,s)for s in FRESH]))
    assert all(sha(d/f'association_{s}.npz')==v for s,v in zip(FRESH,hashes))
    with ProcessPoolExecutor(max_workers=int(sys.argv[3])) as pool:
        vals=list(pool.map(test_extra,[(d,d2,s)for s in FRESH]))
    with open(sys.argv[4],'x') as f:json.dump(vals,f,indent=1)
