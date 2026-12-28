"""Pre-planned nuisance control. Compare T70 with same apparatus, all forced exploration disabled.
Run from this folder: python3 -B policy_check.py /path/to/prepared/T70 > policy.json
Never reads hidden rewards or env probabilities in the agent; uses 8 fresh mixed tapes.
"""
from pathlib import Path
import os,sys,hashlib,json
from statistics import mean
for t in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[t]='1'
assert __debug__
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import guven
from guven import h,H,np
import t08
assert h.Agent.decision is t08.Agent.decision
old=t08.Agent.decision
# The original T70 harness hardcodes one forced switch in every 16 steps.
# Keep it in the reference. Under the zero-switch policy require zero instead.
import inspect
src=inspect.getsource(guven.run)
check="assert (A[:,3].reshape(-1,16).sum(1)==1).all()"
assert src.count(check)==1
ns=dict(vars(guven))
exec(src.replace(check,"assert (A[:,3]==0).all()"),ns)
greedy_run=ns['run']
def greedy(self,c,r):
    policy=self.policy
    try:
        self.policy='greedy'
        return old(self,c,r)
    finally:self.policy=policy
def locks():return [hashlib.sha256((guven.SRC/'avul'/'T28'/f'accepted{8701+i}.json.gz').read_bytes()).hexdigest() for i in range(8)]
def one(i):
    n,seed=2048,154680001+i
    tape=H.world(i,seed,'mix',n)
    F={}
    for name in ('T70','greedy'):
        try:
            if name=='greedy':t08.Agent.decision=greedy
            z,X,_=(guven.run if name=='T70' else greedy_run)(i,tape)
            assert X[:,3].sum()==(128 if name=='T70' else 0)
            F[name]={'water':z['water'],'brier':z['brier'],'explorations':int(X[:,3].sum())}
        finally:t08.Agent.decision=old
    return dict(i=i,n=n,seed=seed,arms=F,gap_pp=100*(F['greedy']['water']-F['T70']['water']))
if __name__=='__main__':
    before=locks();H.t.lockcheck()
    rows=[one(i) for i in range(8)]
    H.t.lockcheck();assert locks()==before
    print(json.dumps(dict(rows=rows,T70=100*mean(r['arms']['T70']['water'] for r in rows),greedy=100*mean(r['arms']['greedy']['water'] for r in rows),wins=sum(r['gap_pp']>0 for r in rows),gap_pp=mean(r['gap_pp'] for r in rows)),indent=1))
