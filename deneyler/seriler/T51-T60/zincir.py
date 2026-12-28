import hashlib,json,sys,os,subprocess,tempfile,time,statistics
from pathlib import Path
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
if not __debug__:raise SystemExit('No -O')
from motor import H,h,np,SRC,run,HERE
from karar import decide,hashfile,sources
def sub(script,*args,branch='joint'):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'out.json'
        subprocess.run([sys.executable,'-B',script,*args,p],check=True,env=dict(os.environ,BRANCH=branch),stdout=subprocess.DEVNULL)
        return json.loads(p.read_text())
def proof():
    tape=H.world(0,112000001+5300000,'returnworld',8192)
    s,A,o=run(0,tape,'strict')
    t,B,p=run(0,tape,'dense')
    assert np.array_equal(A,B) and t['extra_calls']==s['ticks_sleep']>0
    for obj in (o,p):
        for key in ('variant','extra_calls'):del obj['s37'][key]
    assert o==p
    return dict(extra_calls=t['extra_calls'],equal=True)
def events(i,z,O,A,kind,new):
    j=h.targetpair(i)
    births=z['births'];sleep=z['sleeps'];wake=z['wakes']
    s=O['s37']
    orig=[a for a in births if a[0]<=3072 and a[1]==j and a[2]>0]
    sl=[a for a in sleep if 3072<a[0]<=5120 and any(a[1:]==b[1:] for b in orig)]
    valid=[w[0]-5120 for a in sl for w in wake if w[0]>5120 and w[1:]==a[1:]
        and not any(a[0]<e[0]<w[0] and e[1]==j for e in wake)
        and not any(e[0]>w[0] and e[1]==j for e in sleep)
        and w[1:3] in s['bank']]
    res=dict(born=bool(orig),slept=bool(sl),latency=min(valid,default=None),early=any(x<=128 for x in valid),
       any_alarm=sum(w[0]>3072 for w in wake),target_alarm=sum(w[0]>3072 and w[1]==j for w in wake),
       positive=sum(w[0]>3072 and w[1]==j and w[2]>0 for w in wake),
       premature=sum(3072<w[0]<=5120 for w in wake),neg=sum(5120<w[0]<=8192 and w[1]==j and w[2]<0 for w in wake),
       first128=float(A[5120:5248,1].mean()),late=float(A[5120:8192,1].mean()))
    if new:
        res.update(reused=sum(r[0]>3072 and r[6] for r in s['wakes']),fresh=sum(r[0]>3072 and not r[6] for r in s['wakes']))
    if kind=='double':
        res['endwater']=float(A[10240:,1].mean())
        res['triple']=any(w[0]>10240 and w[1:]==a[1:] and w[1:3] in s['bank'] and
            not any(e[0]>w[0] and e[1]==j for e in sleep) and
            any(5120<b[0]<=8192 and b[1]==j and b[2]<0 and any(b[0]<e[0]<w[0] and e[1:]==b[1:] for e in sleep) for b in wake)
            for a in sl for w in wake)
    return res
def job(args):
    stage,g,i,task,arms=args
    code=dict(mix=2,prior=3,stable=4,biased=5,weakadditive=6).get(task,0)
    seed=112000001+stage*100000+g*10000+code*100+i
    n=8192 if code==0 else 2048 if code in (2,6) else 1024
    tape=H.world(i,seed,'reverse' if task=='double' else task,n)
    if task=='double':
        aux=H.world(i,seed+100,'returnworld',8192)
        tape=tuple(list(x)+list(y[3072:]) for x,y in zip(tape,aux));n=13312
    v={};off=(i+code+g)%len(arms)
    for arm in arms[off:]+arms[:off]:
        if arm in ('base','fixed'):
            st=H.t.direct_modes(i)[1] if arm=='base' else h.init(i,'fixedsignedctx')
            obj,X,m=h.rollout(st,i,seed,n,task)
            v[arm]={k:float(m[k]) for k in ['water','brier','cpu']}
            continue
        new=arm not in ('fusion','keep','t37')
        if new:z,A,O=run(i,tape,arm)
        else:z,A,_,_,O=H.run(i,tape,arm)
        v[arm]={k:x for k,x in z.items() if isinstance(x,(float,int))}
        if not code:v[arm].update(events(i,z,O,A,task,new))
    return dict(group='DAB'[g],i=i,seed=seed,task=task,n=n,v=v)
def chain(out,workers):
    out.mkdir()
    lock=sources();prev=None
    def roots():return [hashfile(x) for x in sorted((SRC/'avul/T28').glob('accepted*.json.gz'))]
    before=roots();assert len(before)==8
    def commit(k,data):
        nonlocal prev
        H.t.lockcheck()
        assert roots()==before and lock==sources()
        f=out/f'T{k}.json'
        tmp=f.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(stage=k,previous=prev,t28_ok=True,code=lock,data=data),sort_keys=True,indent=1,allow_nan=False))
        tmp.rename(f);prev=hashfile(f)
        print(time.strftime('%H:%M:%S'),k,prev[:12],flush=True)
    last=None
    for i in range(1,11):
        p=SRC/f'results/S{i:02d}.json';q=json.loads(p.read_text())
        if i>1:assert q['previous']==last
        last=hashfile(p)
    subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=SRC,check=True)
    commit(51,dict(previous_s10=last,roots=len(before)))
    commit(52,sub('uyku/run.py',SRC/'avul'))
    commit(53,dict(quick=sub('red60/test.py'),strict=sub('red60/test.py',branch='strict'),dense=proof()))
    with ProcessPoolExecutor(workers,mp_context=get_context('fork')) as pool:
        def batch(k,settings):
            jobs=[(k,g,i,t,a.split()) for g in ([1,2] if k==59 else [0]) for i in range(8) for t,a in settings]
            commit(k,list(pool.map(job,jobs)))
        batch(54,[('returnworld','fusion joint strict reset off linear sum keep')])
        batch(55,[('never','fusion joint strict'),('reverse','fusion joint strict one')])
        batch(56,[('double','fusion strict one reset')])
        batch(57,[('mix','base fixed fusion strict off noside sum')])
        batch(58,[(t,'base fusion strict') for t in ('stable','prior','biased','weakadditive')])
        batch(59,[('returnworld','fusion keep strict reset'),('never','strict fusion'),('reverse','strict fusion'),('mix','base fixed fusion strict sum')])
    commit(60,decide(out))
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve();os.chdir(HERE);chain(out,int(sys.argv[2]) if len(sys.argv)>2 else 6)
