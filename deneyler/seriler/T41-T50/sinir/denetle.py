"""Reproduce with python -B denetle.py PATH_TO_5A [jobs] > sonuc.json.
Requires the actual T28 and T39 states; never writes to that tree.
"""
import os,sys,json,hashlib,math,time,multiprocessing as mp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
sys.dont_write_bytecode=True
import numpy as np

def logodds(p):
    p=min(.999999,max(.000001,p))
    return math.log(p/(1-p))

class Net:
    """A 4→4→1 residual; the original AVUL score is a fixed skip."""
    def __init__(self,seed):
        g=np.random.default_rng(seed)
        self.p=np.r_[g.normal(0,.55,20),g.normal(0,.16,4),0.]
    def project(self,x,p):
        u=np.asarray((*x,1.))
        h=np.tanh(self.p[:20].reshape(4,5)@u)
        z=.5*logodds(p)+self.p[20:24]@h+self.p[24]
        return 1/(1+math.exp(-z)),(h,u,z)
    def gradient(self,p,cache,y):
        h,u,_=cache
        d=np.empty(25)
        d[:20]=np.outer(self.p[20:24]*(1-h*h),u).ravel()
        d[20:24]=h
        d[24]=1
        return (p-y)*d
    def step(self,p,cache,y,mode='neural'):
        g=self.gradient(p,cache,y)
        if mode=='freeze':return
        if mode=='head':g[:20]=0.
        self.p-=.06*g
    def audit(self,p,cache,x,base,y):
        analytic=self.gradient(p,cache,y)
        def f():
            z=self.project(x,base)[1][-1]
            return np.logaddexp(0.,z)-y*z
        diffs=[]
        for i,old in enumerate(self.p.copy()):
            self.p[i]=old+1e-5
            a=f()
            self.p[i]=old-1e-5
            b=f()
            self.p[i]=old
            diffs.append(abs((a-b)/2.e-5-analytic[i]))
        q=Net(0);q.p=self.p.copy();q.step(p,cache,y)
        assert np.allclose(q.p,self.p-.06*analytic,rtol=0.,atol=1e-13)
        assert max(diffs)<1e-7 and np.linalg.norm(analytic[:20])>0 and np.linalg.norm(analytic[20:24])>0
        return float(max(diffs))

class Pair:
    def __init__(self):
        self.p=np.zeros(11)
    def project(self,x,p):
        f=np.asarray([1.,*x,*[x[j]*x[k] for j in range(4) for k in range(j)]])
        z=.5*logodds(p)+self.p@f
        return 1/(1+math.exp(-z)),f
    def step(self,p,cache,y,mode):
        self.p-=.06*(p-y)*cache

def loop(d,tape,arm,seed,flip=None,verify=False,short=False):
    from t32 import Agent
    ag=Agent.restore(d)
    ag.reset()
    s=ag.s28
    s.update(rows=[],pending=None,loss=[.25]*len(s['bank']),active=0)
    model=ag.b.model
    net=Pair() if arm=='pair' else Net(seed)
    init=net.p.copy()
    scores=[None,None]
    score=ag.score
    calls=0
    worst=0.
    pre_changed=0
    pre_max=0.
    def wrapper(j,w,c):
        nonlocal calls,pre_changed,pre_max
        p,f,z=score(j,w,c)
        if not hasattr(ag,'ctx25'):return p,f,z
        calls+=1
        if arm=='base' and verify:
            saved=model.v
            try:
                model.v=np.zeros_like(saved)
                muted=score(j,w,c)[0]
            finally:model.v=saved
            pre_changed+=int(abs(p-muted)>1.e-10)
            pre_max=max(pre_max,abs(p-muted))
        x=(2*c[0]-1,*ag.ctx25[j])
        a,cache=net.project(x,p)
        scores[j]=(a,cache,x,p)
        return (p if arm=='base' else a),f,z
    ag.score=wrapper
    steps=[]
    noise=np.random.default_rng(seed+313).integers(0,2,size=len(tape[0])).tolist()
    shuffled_err=[]
    t0=time.process_time()
    for i,(C,V,Y,R) in enumerate(zip(*tape)):
        if i and i%32==0:ag.reset()
        dec,f,e=ag.choose28(C,V,R)
        j=dec[0]
        if flip is not None:
            assert j==int(flip[i])
            Y=list(Y);Y[1-j]^=1
        y=Y[j]
        p,cache,x,base=scores[j]
        if arm=='neural':
            if verify and i in (0,95,255):
                worst=max(worst,net.audit(p,cache,x,base,y))
            # Counterfactual mismatch in hidden→output wiring, on exactly
            # the same chosen input, before learning. Never used by the policy.
            h,u,z=cache
            zp=z+net.p[20:24]@(h[[1,2,3,0]]-h)
            shuffled_err.append((1/(1+math.exp(-zp))-y)**2)
        z=ag.observe(dec,y,False)
        ag.update32(f,y)
        if arm!='base':
            net.step(p,cache,noise[i] if arm=='corrupt' else y,arm)
        assert abs(dec[1]-(p if arm!='base' else base))<1e-14
        steps.append((j,z[1],z[2],z[3],e))
        if short and i==255:break
    cpu=time.process_time()-t0
    assert calls==2*len(steps)
    del ag.score
    state=ag.state()
    assert state['base']['baby']['model']==d['base']['baby']['model']
    assert state['model25']==d['model25']
    A=np.array(steps)
    assert np.all(A[:,4].reshape(-1,16).sum(1)==1)
    assert np.isfinite(net.p).all()
    delta=net.p-init
    out=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=cpu,
             n=len(A),params=0 if arm=='base' else len(net.p))
    if arm not in ('base','pair'):
        out.update(change_W=float(np.linalg.norm(delta[:20])),change_v=float(np.linalg.norm(delta[20:24])))
        assert (out['change_W']>0)==(arm not in ('head','freeze'))
        assert (out['change_v']>0)==(arm!='freeze')
    if arm=='neural':
        out.update(shuffled_brier=float(np.mean(shuffled_err)))
        if verify:out['max_grad_error']=worst
    if arm=='base' and verify:
        out.update(plastic_sensitive=pre_changed,plastic_scores=calls,max_effect=float(pre_max))
    return out,A,state,net.p

ARMS=['base','neural','freeze','head','corrupt','pair']
TASKS=['mix','weakadditive','prior','biased']
def job(arg):
    import t40 as t
    i,kind=arg
    _,d,_=t.direct_modes(i)
    verify=kind=='mix'
    seed=77000101+100*TASKS.index(kind)+i
    n=2048 if kind in ('mix','weakadditive') else 1024
    tape=t.m.env(i,seed,n,kind)[0]
    r={}
    if verify:
        b,ref,_=t.rollout(d,i,seed,n,kind)
    for arm in ARMS:
        o,A,state,p=loop(d,tape,arm,774401+i,verify=verify)
        if verify and arm=='base':
            assert state==b and np.array_equal(A,ref[:,:5])
            o['base_exact']=True
        if verify and arm=='neural':
            _,X,w,q=loop(d,tape,arm,774401+i,flip=A[:,0])
            assert np.array_equal(X,A) and np.array_equal(q,p) and w==state
            o['unchosen_invariant']=True
        if arm=='base':base=A[:,0]
        o['changed']=float(np.mean(A[:,0]!=base))
        r[arm]=o
    return dict(student=i+8701,kind=kind,seed=seed,scores=r)

def run():
    import t40 as t
    assert __debug__
    def signatures():
        return [hashlib.sha256((t.BASE/f'T{stage}'/f'accepted{i}.json.gz').read_bytes()).hexdigest()
                for stage in [28,37,39] for i in range(8701,8709)]
    before=signatures()
    t.lockcheck()
    with ProcessPoolExecutor(max_workers=int(sys.argv[2]) if len(sys.argv)>2 else 2,mp_context=mp.get_context('fork')) as pool:
        rows=list(pool.map(job,[(i,kind) for kind in TASKS for i in range(8)]))
    assert len(rows)==32 and signatures()==before
    out={}
    for kind in TASKS:
        z=[row['scores'] for row in rows if row['kind']==kind]
        out[kind]={a:{k:float(np.mean([o[a][k] for o in z])) for k in z[0][a]} for a in ARMS}
        out[kind]['wins_neural']={a:sum(o['neural']['water']>o[a]['water'] for o in z) for a in ARMS if a!='neural'}
    print(json.dumps(dict(results=out,rows=rows,unchanged=True,sha256_T28=before[:8]),indent=2,allow_nan=False))

if __name__=='__main__':
    sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
    run()
