"""Paired offline diagnostics only. Run with T70 exported, python -B davranis.py > new.json"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from statistics import mean
import os, sys, json, hashlib
if not __debug__: raise SystemExit('Run without -O')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE = HERE.parent if (HERE.parent / 'adapter80.py').exists() else HERE.parent / 't80'
sys.path.insert(0,str(BASE))
from adapter80 import H, h, run, np, yaniltma

S, E, N = 5120, 5152, 5280
MODES = ('T70','greedy','independent','full')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(i):
    seed = 192800001+i
    tapes = {k:H.world(i,seed,k,8192) for k in ('never','reverse')}
    tapes['flash'] = yaniltma.make(H,i,seed,'flash')
    base=tapes['never']
    for k,t in tapes.items():
        assert all(np.array_equal(base[j],t[j]) for j in (0,1,3))
        assert np.array_equal(base[2][:S],t[2][:S])
    assert np.array_equal(base[2][E:],tapes['flash'][2][E:])
    assert not np.array_equal(base[2][S:E],tapes['flash'][2][S:E])
    tapes = {k:tuple(a[:N] for a in t) for k,t in tapes.items()}
    tapes['noise'] = H.world(i,seed+500,'null',1024)
    traces={}
    for mode in MODES:
        traces[mode]={k:run(i,t,mode)[1] for k,t in tapes.items()}
        assert all(np.array_equal(traces[mode][k][:S],traces[mode]['never'][:S]) for k in ('flash','reverse'))
    # Only scoring uses the simulator equation. No iteration of run() follows for this student.
    j,k=H.pairs[h.targetpair(i)]
    assert min(j,k)>=3
    x=np.asarray(base[0])[:N,:,0]
    v=np.asarray(base[1])[:N]
    neutral=.5+.18*(2*x-1)
    interaction=.24*v[:,:,j-3]*v[:,:,k-3]
    old=neutral+interaction
    new=neutral-interaction
    assert 0<new.min() and new.max()<1
    conflict=np.flatnonzero(((old[:,0]-old[:,1])*(new[:,0]-new[:,1]) < 0)[S:S+128])+S
    assert len(conflict)
    rev=np.arange(S,S+128)
    out={}
    for mode,tr in traces.items():
        act=tr['reverse'][:,0].astype(int)
        misses=act[conflict]!=np.argmax(new[conflict],axis=1)
        good=np.flatnonzero(~misses)
        before=int(good[0]) if len(good) else len(misses)
        after=int(misses[before+1:].sum())
        assert before+after==int(misses.sum())
        noise=tr['noise'][:,3].astype(int)
        row=dict(conflicts=len(conflict),before=before,after=after,n_after=max(0,len(conflict)-before-1),
                 no_hit=int(not len(good)),old=int(misses.sum()),
                 reverse_expected=float(new[rev,act[rev]].mean()),reverse_water=float(tr['reverse'][rev,1].mean()),
                 noise_flips=int(noise.sum()),noise_peak32=int(noise.reshape(-1,32).sum(1).max()))
        for end in (32,128):
            sl=np.arange(E,E+end)
            f,n=[tr[z][sl,0].astype(int) for z in ('flash','never')]
            row['diff'+str(end)]=int(sum(f!=n))
            row['extra'+str(end)]=int((tr['flash'][sl,3]-tr['never'][sl,3]).sum())
            row['delta'+str(end)]=float((neutral[sl,f]-neutral[sl,n]).mean())
        out[mode]=row
    return dict(i=i,seed=seed,noise_seed=seed+500,modes=out)
def summary(rows):
    a={}
    for mode in MODES:
        R=[r['modes'][mode] for r in rows]
        a[mode]={m:(mean if m.startswith(('delta','reverse','noise_peak')) else sum)(r[m] for r in R) for m in R[0]}
        q=a[mode]
        q['noise_rate']=q['noise_flips']/(1024*len(R))
        q['old_rate']=q['old']/q['conflicts']
        q['after_rate']=q['after']/q['n_after'] if q['n_after'] else None
    return a
if __name__=='__main__':
    code={p.name:sha(p) for p in (BASE/'loop80.py',BASE/'adapter80.py',Path(__file__))}
    H.t.lockcheck()
    with ProcessPoolExecutor(2,mp_context=get_context('fork')) as pool:
        rows=list(pool.map(check,range(4)))
    H.t.lockcheck()
    assert all(sha(p)==code[p.name] for p in (BASE/'loop80.py',BASE/'adapter80.py',Path(__file__)))
    print(json.dumps(dict(code=code,paired_prefix_and_tail=True,summary=summary(rows),rows=rows),allow_nan=False,sort_keys=True,indent=1))
