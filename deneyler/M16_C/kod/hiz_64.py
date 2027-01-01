"""Secondary red-team check. 64 distinct rules, six families. Same input for every model."""
from kontrol import *
def run64():
    old=os.sched_getaffinity(0);cpu=min(old)
    os.sched_setaffinity(0,{cpu})
    try:
        table={n:[model(n,s) for s in seeds] for n in names}
        times={n:[] for n in names};d=data('yeni.jsonl');sizes=[]
        for j in range(-12,120):
            sample=[d[2*((j+17*v)%216)+(j%2)] for v in range(64)]
            assert len(set(x['rule'] for x in sample))==64 and len(set(x['g'] for x in sample))==6
            x=np.stack([inference.encode(np.array(z['obs']),np.array(z['q'][v:v+1]))[0] for v,z in enumerate(sample)])
            start=j%len(names)
            for n in names[start:]+names[:start]:
                net,p=table[n][j%3]
                t=time.process_time_ns();y=net.forward(p,x)[0];t=time.process_time_ns()-t
                assert np.isfinite(y).all()
                if j>=0:times[n].append(t/1e6)
        return {n:dict(median=np.median(t),p95=np.percentile(t,95),ms=t,core=cpu) for n,t in times.items()}
    finally:os.sched_setaffinity(0,old)
