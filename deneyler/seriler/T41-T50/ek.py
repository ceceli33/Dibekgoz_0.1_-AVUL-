"""Exploratory safety test; independent of the 10 stages and the final selection.
Run with python -B ek.py > ek.json. Same prefix in three outcome worlds.
"""
import os,sys
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,str(Path(__file__).resolve().parent/'avul'))
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import hybrid as h
import inspect,json,hashlib
# Alter ONLY the rule that admits repeated evidence. Require a separate
# (not sliding) next block; allow reverse evidence to free the feature id.
src=inspect.getsource(h.restore_only)
a="""        if sign>=16 and res>=10 and gain>=.64:
            candidates.append((gain,j,w,a['route'],a))"""
b="""        # One unambiguous trial, then 32 wholly new outcomes.
        if 'trial' in a:
            when,pol=a['trial']
            if s['tick']-when<32:continue
            del a['trial']
            if pol==1 and sign>=10 and res>=6 and gain>=.16:
                candidates.append((gain,j,w,a['route'],a))
            if pol==-1 and sign<=-10 and res<=-6:
                # Preserve the experiment log, vacate only in this disposable model.
                a['release']=True
                s.setdefault('release_log',[]).append([s['tick'],j,w])
        elif sign>=16 and res>=10 and gain>=.64:a['trial']=[s['tick'],1]
        elif allow_inverse and sign<=-16 and res<=-10:a['trial']=[s['tick'],-1]"""
assert a in src
code=src.replace(a,b).replace('    if candidates:',"""    s['archive']=[ar for ar in s['archive'] if not ar.get('release')]
    if candidates:""")
def variant(allow):
    ns=dict(vars(h),allow_inverse=allow)
    exec(code,ns)
    return ns['restore_only']
alg={'single':h.restore_only,'double':variant(False),'release':variant(True)}
def run(i):
    seed=98820001+i
    out=[]
    for label,fn in alg.items():
        h.restore_only=fn
        prefix=None
        for kind in ['returnworld','never','reverse']:
            if kind!='reverse' and label=='release':continue
            z,x,d,b,obj=h.run(i,h.world(i,seed,kind,8192),'fusion')
            if prefix is None:prefix=x[:5120].copy()
            assert h.np.array_equal(prefix,x[:5120])
            target=h.h.targetpair(i)
            ww=[r[0] for r in z['wakes'] if r[1]==target and r[2]>0]
            out.append(dict(seed=seed,method=label,task=kind,
                     premature=any(3072<w<=5120 for w in ww),wake=any(w>5120 for w in ww),
                     any_after_loss=any(w>3072 for w in ww),
                     first128=float(x[5120:5248,1].mean()),late=float(x[5120:,1].mean()),
                     releases=obj['s37'].get('release_log',[]),births=z['births']))
    return out
if __name__=='__main__':
    h.t.lockcheck()
    with ProcessPoolExecutor(3,mp_context=get_context('fork')) as p:
        rows=[v for vs in p.map(run,range(8)) for v in vs]
    h.t.lockcheck()
    print(json.dumps(dict(code=hashlib.sha256(code.encode()).hexdigest(),rows=rows),indent=1))
