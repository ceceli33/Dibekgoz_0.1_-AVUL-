"""Frozen-input probes plus matched, one-step interventions on held-out histories."""
import json, sys, math
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
base=next(d for d in (here.parent,here.parent/'t80',here.parent.parent) if (d/'loop80.py').is_file())
sys.path.insert(0,str(base))
import loop80 as l

def bench():
    # Fix the readout, keep every non-perturbed input at 0.5.
    snapshots=(1,16,128)
    doses=(0,.25,.5,.75,.9,.95,1)
    curves={}
    for i,name in enumerate(l.LABELS):
        rows={str(n):[] for n in snapshots}
        for x in doses:
            s=l.init();s['x']=[.5]*6
            u=[.5]*6;u[i]=x
            for n in range(1,129):
                p,_=l.choose(s,u,.05,.5,'full')
                if n in snapshots:rows[str(n)].append(p)
        curves[name]=rows
    # A second probe uses drive(), without learn(), to keep errors and previous action fixed.
    mask=[]
    for gap in (.05,.25,.45,.65):
        for w in (0,4,8):
            probs=[]
            for b in doses:
                s=l.init()
                for _ in range(128):
                    u=l.drive(s,w,gap,b,.5)
                    p,_=l.choose(s,u,gap,.5,'full')
                probs.append(p)
            mask.append(dict(water=w,gap=gap,prob=probs))
    return dict(doses=doses,curves=curves,mask=mask)

def batch():
    from adapter80 import H,run,np
    orig=l.choose
    rows=[]
    for i in range(8):
        seed=185710001+i
        tape=H.world(i,seed,'mix',2048)
        values=[]
        def wrapper(s,u,gap,age,mode):
            # choose replaces x and never mutates the old x or b. No cloned state persists.
            def intervention(q,arm='full'):
                return orig(dict(s),q,gap,age,arm)[0]
            lo=intervention([u[0],0.,*u[2:]])
            hi=intervention([u[0],1.,*u[2:]])
            off=intervention(u,'independent')
            p,feat=orig(s,u,gap,age,mode)
            values.append((gap,p,lo,hi,off))
            return p,feat
        l.choose=wrapper
        try:z,A,_,detail=run(i,tape,'full')
        finally:l.choose=orig
        gap,p,lo,hi,off=np.asarray(values).T
        r=np.asarray(tape[3])[:,0]
        assert (p==detail[:,0]).all() and np.array_equal((r<p).astype(int),A[:,3])
        def stats(m):
            return dict(n=int(m.sum()),flips=int((r[m]<p[m]).sum()),
                stale_shift_sum=float((hi[m]-lo[m]).sum()),
                stale_abs_change=int(((r[m]<hi[m])!=(r[m]<lo[m])).sum()),
                stale_reversed=int((hi[m]<lo[m]).sum()),
                link_abs_change=int(((r[m]<p[m])!=(r[m]<off[m])).sum()),
                link_shift_abs_sum=float(np.abs(p[m]-off[m]).sum()))
        rows.append(dict(i=i,seed=seed,all=stats(gap>=0),small=stats(gap<.1),large=stats(gap>=.4)))
    totals={k:{m:sum(r[k][m] for r in rows) for m in rows[0][k]} for k in ('all','small','large')}
    return dict(totals=totals,rows=rows)
if __name__=='__main__':
    out=bench()
    if '--bench' not in sys.argv:out['paired']=batch()
    print(json.dumps(out,indent=2,allow_nan=False))
