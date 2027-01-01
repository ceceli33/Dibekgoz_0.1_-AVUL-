"""Arşiv denetimlerinin yeniden çalıştırılabilen bölümü."""
from common import *
import inference, tracemalloc

def finite():
    result={}
    for n in names:
        net=importlib.import_module(n);r=np.random.default_rng(528)
        p={k:a.astype('d') for k,a in net.init(111).items()}
        x=r.normal(size=(4,9,5));v=r.normal(size=(4,1))
        y,c=net.forward(p,x,True);g=net.backward(p,c,v)
        assert p.keys()==g.keys() and np.isfinite(y).all()
        dif={}
        for k,t in p.items():
            w=r.normal(size=t.shape);w/=np.linalg.norm(w);eps=1e-5
            p[k]=t+w*eps;yp=net.forward(p,x)[0]
            p[k]=t-w*eps;ym=net.forward(p,x)[0];p[k]=t
            exact=np.sum(g[k]*w);num=np.sum((yp-ym)*v)/(2*eps)
            dif[k]=abs(num-exact)/(1+abs(exact))
            assert np.isfinite(g[k]).all() and np.isfinite(dif[k]) and dif[k]<1e-5,(n,k,dif[k])
        result[n]=dif
    return result

def invariance(n):
    d=data('yeni.jsonl')[::36];rng=np.random.default_rng(15151);x=np.concatenate([inference.batch(d,k)[::64] for k in ['obs','bad','distractor']])
    perm=rng.permutation(len(x));new=x.copy()
    for row in new:row[:8]=row[rng.permutation(8)]
    out={}
    for s in seeds:
        net,p=model(n,s)
        prev={k:v.copy() for k,v in p.items()}
        def f(z):return net.forward(p,z)[0]*12
        y=f(x);delta=lambda a:abs(a-y).max()
        out[s]=dict(batch=delta(np.concatenate([f(a[None]) for a in x])),
                    order=delta(f(x[perm])[np.argsort(perm)]),permute=delta(f(new)),reset=delta(f(x)))
        assert all(np.array_equal(v,p[k]) for k,v in prev.items())
    return out

def bench(size=64,group=names,count=120,mix=False):
    old=os.sched_getaffinity(0);cpu=min(old);os.sched_setaffinity(0,{cpu})
    try:
        table={n:[model(n,s) for s in seeds] for n in group}
        times={n:[] for n in group};rss={}
        d=data('yeni.jsonl')
        for j in range(-12,count):
            x=inference.batch([d[(j*7)%len(d)]],'obs')[:size]
            if mix:
                x=np.stack([inference.encode(np.array(d[(j+v)%len(d)]['obs']),np.array(d[(j+v)%len(d)]['q'][v:v+1]))[0] for v in range(size)])
            start=j%len(group)
            for n in group[start:]+group[:start]:
                net,p=table[n][j%3]
                t=time.process_time_ns();y=net.forward(p,x)[0];t=time.process_time_ns()-t
                assert np.isfinite(y).all()
                if j>=0:times[n].append(t/1e6)
        for n in group:
            net,p=table[n][0];tracemalloc.start();y=net.forward(p,x)[0]
            rss[n]=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
        return {n:dict(median=np.median(t),p95=np.percentile(t,95),ms=t,core=cpu,peak_bytes=rss[n]) for n,t in times.items()}
    finally:os.sched_setaffinity(0,old)
