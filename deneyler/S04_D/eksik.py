"""Ek karşılaştırma. Sınavda hepsi yeni adlar. Kayıp olaylar rastgele seçilir.
Hangi kolların gözlenebildiği ancak puanlanırken kullanılır.
"""
from cesitlilik import *
from birliktelik import pairs

def fresh(n):
    g=np.random.default_rng(610271+n)
    ids,w,s,c,o=make(603061+n,n,False)
    free=g.integers(n,size=w.shape)
    a=anon((ids,w,s,c,o),np.random.default_rng(611111+n))
    b=anon((ids,free,s,c,o),np.random.default_rng(611111+n))
    assert np.array_equal(a[1],b[1])
    assert np.array_equal(a[0].reshape(N,-1,3)[:,:,:2],b[0].reshape(N,-1,3)[:,:,:2])
    x,q,y=b
    assert np.isin(x,SYMBOLS[16:32]).all()
    keep=g.random(o.shape).argsort(1)[:,:3*n]
    keep.sort(axis=1)
    ix=np.arange(N)
    seen=o[ix[:,None],keep]
    partial=x.reshape(N,-1,3)[ix[:,None],keep].reshape(N,-1)
    visible=np.ones(N,dtype=bool)
    for u,v in c.T,c[:,::-1].T:
        visible&=(seen==(n*u+s)[:,None]).any(1)
        visible&=(seen==(n*v+free[ix,u,s])[:,None]).any(1)
    return a,b,(partial,q,y),visible

def exam(args):
    d,s,a=args
    with np.load(d/f'{a}_{s}.npz',allow_pickle=False) as f:p=dict(f)
    for v in p.values():v.flags.writeable=False
    h=digest(p)
    row={'kol':a,'tohum':s}
    for n in [8,12]:
        one,many,partial,visible=fresh(n)
        stats={}
        for name,arr in [('birebir',one),('serbest',many),('eksik',partial)]:
            z=pred(p,arr)
            y=arr[-1]
            rev=np.roll(y,3,axis=1)
            distinct=y[:,0]!=rev[:,0]
            stats[name]={'normal':counts(z,y),'ters':counts(z,rev),
                'ayri_n':int(distinct.sum()),'ayri_normal':counts(z[distinct],y[distinct]),
                'ayri_ters':counts(z[distinct],rev[distinct])}
            if name in ('serbest','eksik'):
                stats[name].update(kapsam_n=int(visible.sum()),kapsam=counts(z[visible],y[visible]),
                    eksik_yol=counts(z[~visible],y[~visible]))
        row[str(n)]=stats
    assert h==digest(p)
    return row

if __name__=='__main__':
    d=Path(sys.argv[1])
    records=json.loads((d/'kayit.json').read_text())
    assert all(sha(d/f'{a}_{s}.npz')==h for a,s,k,x,h in records)
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        rows=list(pool.map(exam,[(d,s,a)for s in SERI for a in KOLLAR]))
    with open(sys.argv[3],'x') as f:
        json.dump({'esli':True,'kod':{n:sha(Path(n))for n in ['cesitlilik.py','eksik.py','birliktelik.py','yabanci.py']},'olcum':rows},f,indent=1)
