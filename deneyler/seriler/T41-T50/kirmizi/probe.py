"""Private red-team replay. python -B probe.py PATH_TO_DENeY > probe.json"""
import os,sys,math,json,hashlib
from pathlib import Path
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]='1'
if hasattr(os,'sched_setaffinity'):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
sys.dont_write_bytecode=True
root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root),str(root/'avul')]
import hybrid as b
from hybrid import h,np
def digest():
    return [hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((root/'avul/T28').glob('accepted*.json.gz'))]
orig=(b.restore_only,b.forward,h.previsible)
def wrong_sign(s,*args):
    start=len(s['sleeps'])
    dt=orig[0](s,*args)
    # Fault injection: change the archive and matching provenance immediately
    # after sleep, before first recall probe. No new feature or slot provided.
    for row in s['sleeps'][start:]:
        ar=next(a for a in s['archive'] if a['sleep_tick']==row[0] and a['id']==row[1])
        assert row[2]==ar['w']
        ar['w']*=-1;row[2]*=-1
    return dt
def inspect(ch,x,p,flat):
    q,meta=orig[1](ch,x,p,flat)
    u,a,r,v=meta
    assert abs(u)==1 and not flat
    # Algebraic collapse for ±1 signs in the tested environment. Same readout,
    # not a claim that gradient trajectories match another learning algorithm.
    q2=h.x.sigmoid(h.t33.logistic(p)+sum(math.tanh(ch['a'])*w*u*k for w,k in zip(ch['b'],v)))
    test['child_scores']+=1;test['collapse_max']=max(test['collapse_max'],abs(q2-q))
    return q,meta
def shadow(s,v,temporary=True):
    q=orig[2](s,v,temporary)
    if s['archive']:
        masked=dict(s,archive=[])
        q2=orig[2](masked,v,temporary)
        assert q==q2
        test['masked_checks']+=1
    return q
class Single:
    def __init__(self,j,val):self.j=j;self.val=val;self.used=False
    def __getitem__(self,key):
        assert not self.used and self.j==key
        self.used=True
        return self.val
def play(i,tape,corrupt=False):
    b.restore_only=wrong_sign if corrupt else orig[0]
    out,A,D,B,obj=b.run(i,tape,'fusion')
    j=h.targetpair(i)
    av=A[:,1]
    return dict(id=j,sleeps=out['sleeps'],wakes=out['wakes'],armed=any(r[0]==j and r[1]>0 for r in D[5119]),
                early=float(av[5120:5248].mean()),late=float(av[5120:].mean()),updates=out['updates'],
                reads=out['reads']),A
if __name__=='__main__':
    sd=digest();assert len(sd)==8
    b.forward=inspect;h.previsible=shadow
    results=[]
    for i in range(8):
        seed=98664001+i
        test=dict(i=i,seed=seed,masked_checks=0,child_scores=0,collapse_max=0.)
        tp=b.world(i,seed,'returnworld',8192)
        tn=b.world(i,seed,'never',8192)
        assert all((x[:5120]==y[:5120]) for x,y in zip(tp,tn))
        test['normal'],A=play(i,tp)
        test['never'],N=play(i,tn)
        assert np.array_equal(A[:5120],N[:5120])
        test['wrong'],W=play(i,tp,True)
        assert np.array_equal(A[:3072],W[:3072]) or test['normal']['sleeps'][0][0]<3072
        test['different128']=int(np.sum(W[5120:5248,0]!=A[5120:5248,0]))
        if i==0:
            masks=[Single(int(j),y[int(j)]) for j,y in zip(A[:,0],tp[2])]
            _,X=play(i,(tp[0],tp[1],masks,tp[3]))
            assert all(mask.used for mask in masks) and np.array_equal(X,A)
            test['restricted_y']=len(X)
        results.append(test)
        print(json.dumps(test),file=sys.stderr,flush=True)
    assert sd==digest()
    print(json.dumps(results,indent=2))
