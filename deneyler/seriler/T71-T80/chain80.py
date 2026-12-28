"""Finite CPU chain. No writes to source archives, no external services."""
from adapter80 import *
import plan80 as plan
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import time,json,subprocess,contextlib,io,red70

def make(i,seed,t,n):
    if t=='flash':return yaniltma.make(H,i,seed,t)
    if t!='window':return H.world(i,seed,t,n)
    # Two fixed-colour taps. Position random per stream, phase never supplied.
    c,v,y,r=H.world(i,seed,'null',n)
    rng=np.random.default_rng(np.random.SeedSequence([seed,8181]))
    slot=int(rng.integers(2));prob=np.full((n,2),.65)
    prob[:n//2,slot]=.30;prob[n//2:,slot]=.90
    c=[[(int(j!=slot),row[j][1]) for j in (0,1)] for row in c]
    return c,v,(rng.random((n,2))<prob).astype(int).tolist(),r

def job(item):
    (group,t,i,seed,n,arms),rate=item
    tape=make(i,seed,t,n)
    vals={};actions={}
    off=(i+ord(group))%len(arms)
    for a in arms[off:]+arms[:off]:
        if a in ('fixed','base'):
            st=H.t.direct_modes(i)[1] if a=='base' else h.init(i,'fixedsignedctx')
            obj,B,z=h.rollout(st,i,seed,n,t)
            vals[a]={m:float(z[m]) for m in ('water','brier','cpu')}
            actions[a]=B[:,0]
            continue
        z,A,obj,D=run(i,tape,a,rate=rate)
        actions[a]=A[:,0]
        v=vals[a]={k:z[k] for k in ('water','brier','cpu','bytes','starts','child_reloads')}
        flips=A[:,3].astype(int)
        v.update(flips=int(flips.sum()),max32=int(flips.reshape(-1,32).sum(1).max()),
                 quiet32=int((flips.reshape(-1,32).sum(1)==0).sum()),
                 longest=int(np.diff(np.r_[-1,np.flatnonzero(flips),n]).max()-1))
        if D is not None:
            v.update(mean_p=float(D[:,0].mean()),sd_p=float(D[:,0].std()))
            if D.shape[1]>3:
                s=obj['s37']['loop']
                assert np.isfinite(D).all() and D[:,3:].min()>=0 and D[:,3:].max()<=1
                v.update(statebytes=len(g.dumps(s).encode()),signals=D[:,3:].mean(0).tolist(),
                         motion=float(sum(abs(x-y) for x,y in zip(s['b'],l.BASE))))
                if a=='frozen':assert not v['motion']
        if n==8192:
            v.update(zincir70.marks(z,A,obj,i))
            if t=='returnworld':
                sl=np.arange(5120,5248);j,k=H.pairs[h.targetpair(i)];act=A[sl,0].astype(int)
                c=np.asarray(tape[0])[sl,act,0];u=np.asarray(tape[1])[sl,act,:]
                v['expected128']=float((.5+.18*(2*c-1)+.24*u[:,j-3]*u[:,k-3]).mean())
        if t=='window':
            slot=int(tape[0][0][0][0]);using=A[:,0]==slot
            pre,post=np.split(using,2)
            v.update(before_expected=.65-.35*float(pre.mean()),after_expected=.65+.25*float(post.mean()),
                     after_rate=float(post.mean()),before_rate=float(pre.mean()),postwater=float(A[n//2:,1].mean()),
                     first_probe=int(np.flatnonzero(post)[0])+1 if post.any() else n//2+1)
    for a in arms:vals[a]['changed']=int((actions[a]!=actions['full']).sum())
    return dict(group=group,i=i,task=t,n=n,seed=seed,v=vals)

def safeguards():
    i=0;n=8192;tape=make(i,162739501,'returnworld',n)
    z,A,obj,D=run(i,tape,'full')
    prior=red70.run
    red70.run=lambda i,t,arm,cut:run(i,t,'full',cut=cut)
    try:b,B,q,E,cuts=red70.guarded(tape,A[:,0])
    finally:red70.run=prior
    assert np.array_equal(A,B) and obj==q and np.array_equal(D,E)
    b,B,q,E=run(i,tape,'full',mirror=True)
    assert np.array_equal(A,B) and np.array_equal(D,E)
    n=1024;tape=make(i,162739502,'prior',n)
    zz,X,oo,_=run(i,tape,'T70');bb,B,qq,_=run(i,tape,'replica')
    assert np.array_equal(X,B) and oo==qq
    return dict(mirror=True,guarded=8192,restores=cuts,T70_replica=True)
def chain(out,workers):
    out.mkdir();code=plan.lock();prev=sha(P/'sonuclar/T70.json')
    assert prev==plan.T70HASH
    def roots():return [sha(f) for f in sorted((g.SRC/'avul/T28').glob('accepted*.json.gz'))]
    before=roots();assert len(before)==8
    def commit(k,data):
        nonlocal prev
        H.t.lockcheck();assert before==roots() and code==plan.lock()
        p=out/f'T{k}.json';tmp=p.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(stage=k,data=data,code=code,previous=prev,t28_ok=True),indent=1,sort_keys=True,allow_nan=False))
        tmp.rename(p);prev=sha(p);print(time.strftime('%H:%M:%S'),k,prev[:12],flush=True)
    with contextlib.redirect_stdout(io.StringIO()):karar70.audit(P/'sonuclar')
    subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=g.SRC,check=True)
    assert yaniltma.check(H)
    commit(71,dict(roots=8,T70=True,prior_passed=plan.read(P/'sonuclar',70)['passed']))
    v=json.loads(subprocess.check_output([sys.executable,'-B',str(HOME/'m71/loop_audit.py'),str(HOME/'loop80.py')]))
    assert v['q']<1;commit(72,v)
    commit(73,safeguards())
    with ProcessPoolExecutor(workers,mp_context=get_context('fork')) as pool:
        for k in range(74,80):
            rate=plan.rate(out) if k>74 else None
            commit(k,list(pool.map(job,[(row,rate) for row in plan.specs(k)])))
    commit(80,plan.decide(out));plan.audit(out)
if __name__=='__main__':chain(Path(sys.argv[1]).resolve(),int(sys.argv[2]) if len(sys.argv)>2 else 7)
