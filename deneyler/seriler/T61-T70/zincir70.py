import os,sys,time,json,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
if not __debug__:raise SystemExit('Enable assertions')
import motor,guven,yaniltma,red70
from guven import H,h,np,SRC
from karar70 import decide,root,sha,code
def marks(z,A,obj,i):
    target=h.targetpair(i)
    origins=[x[1:] for x in z['births'] if x[0]<=3072 and x[1]==target and x[2]>0]
    dormant=[x for x in z['sleeps'] if 3072<x[0]<=5120 and x[1:] in origins]
    wakes=z['wakes'];s=obj['s37']
    def valid(a,w,cut):
        return (w[0]>cut and w[1:]==a[1:] and w[1:3] in s['bank']
                and not any(e[0]>w[0] and e[1]==target for e in z['sleeps']))
    lags=[w[0]-5120 for a in dormant for w in wakes if valid(a,w,5120)
          and not any(a[0]<e[0]<w[0] and e[1]==target for e in wakes)]
    M=dict(first128=float(A[5120:5248,1].mean()),early=any(l<=128 for l in lags),lag=min(lags,default=None),
           late=float(A[5120:8192,1].mean()),tail=float(A[5152:8192,1].mean()),first32=float(A[5120:5152,1].mean()),
           opened=sum(e[0]>3072 for e in wakes),after=sum(e[0]>5120 for e in wakes),
           after_pulse=sum(e[0]>5152 for e in wakes),stored=sum(e[0]>3072 and e[6] for e in s['wakes'] if len(e)>=8),
           negative=sum(5120<e[0]<=8192 and e[1]==target and e[2]<0 for e in wakes))
    if len(A)>8192:
        M['endwater']=float(A[10240:,1].mean())
        M['triple']=any(valid(a,w,10240) and any(5120<b[0]<=8192 and b[1]==target and b[2]<0 and
           any(b[0]<sl[0]<w[0] and sl[1:]==b[1:] for sl in z['sleeps']) for b in wakes)
           for a in dormant for w in wakes)
    T=z.get('tests',[])
    for name,lo,hi in [('gap',3072,8192),('first',5120,5248),('spill',5152,5280),('pulse',5120,5152),('tail',5152,8192)]:
        R=[e for e in T if lo<e[0]<=hi]
        M['rank_'+name]=sum(e[2] for e in R)
        M['offer_'+name]=sum(e[1] for e in R)
        M['trials_'+name]=len(R)
        M['gain_'+name]=sum(e[3] for e in R)
        M['weight_'+name]=sum(e[4] for e in R)
    return M
def job(args):
    k,g,i,t,arms=args
    idx=dict(mix=2,prior=3,stable=4,biased=5,weakadditive=6).get(t,0)
    seed=126000001+k*100000+g*10000+idx*100+i
    n=8192 if not idx else 2048 if idx in (2,6) else 1024
    if t in ('shortreverse','flash','weak'):tape=yaniltma.make(H,i,seed,t)
    elif t=='double':
        a=H.world(i,seed,'reverse',n);b=H.world(i,seed+100,'returnworld',n)
        tape=tuple(list(x)+list(y[3072:]) for x,y in zip(a,b));n=13312
    else:tape=H.world(i,seed,t,n)
    v={};acts={};off=(i+g+idx)%len(arms)
    for a in arms[off:]+arms[:off]:
        if a in ('base','fixed'):
            st=H.t.direct_modes(i)[1] if a=='base' else h.init(i,'fixedsignedctx')
            obj,B,z=h.rollout(st,i,seed,n,t)
            v[a]={m:float(z[m]) for m in ('water','brier','cpu')}
            acts[a]=B[:,0];continue
        if a in ('fusion','keep'):z,A,_,_,obj=H.run(i,tape,a)
        elif a=='strict':z,A,obj=motor.run(i,tape,'strict')
        else:z,A,obj=guven.run(i,tape,a)
        acts[a]=A[:,0]
        v[a]={key:z[key] for key in ('water','brier','cpu','starts','veto','child_reloads','alarms','updates','ticks_sleep') if key in z}
        if not idx:v[a].update(marks(z,A,obj,i))
    for a in acts:
        if a=='trust':continue
        d=acts[a]!=acts['trust']
        v[a]['diff_actions']=int(d.sum())
        if not idx:
            v[a].update(diff128=int(d[5120:5248].sum()),diff_gap=int(d[3072:8192].sum()),diff_tail=int(d[5152:8192].sum()))
    return dict(group='DAB'[g],task=t,n=n,seed=seed,i=i,v=v)
def chain(out,workers):
    out.mkdir()
    lock=code();prev=sha(root/'T60.json')
    assert prev=='3e0f440fae404e3cdf6dae62d3646aa0b28e1dc353283453f6c144c70295be53'
    assert sha(root/'motor.py')=='f0b502e596b0044e7af52629a015e02806c15942d227a7e52e30bc158a6150d0'
    def roots():return [sha(p) for p in sorted((SRC/'avul/T28').glob('accepted*.json.gz'))]
    before=roots();assert len(before)==8
    def commit(k,data):
        nonlocal prev
        H.t.lockcheck();assert roots()==before and lock==code()
        p=out/f'T{k}.json';tmp=p.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(stage=k,data=data,previous=prev,t28_ok=True,code=lock),indent=1,sort_keys=True,allow_nan=False))
        tmp.rename(p);prev=sha(p);print(time.strftime('%H:%M:%S'),k,prev[:12],flush=True)
    subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=SRC,check=True)
    inputs=json.loads((SRC/'results/S01.json').read_text())['data']['inputs']
    for p,b in inputs.items():
        if p.startswith(('avul/','QHM110/')) and p!='QHM110/skills100.c':assert sha(SRC/p)==b
    commit(61,dict(roots=8,world=yaniltma.check(H),T60=True))
    tests=red70.verify()
    tape=H.world(0,126111001,'returnworld',8192)
    a,A,O=motor.run(0,tape,'strict');b,B,P=guven.run(0,tape,'hold')
    assert np.array_equal(A,B) and O['side_hex']==P['side_hex'] and a['wakes']==b['wakes']
    tests['strict_replay']=True
    commit(62,tests)
    with ProcessPoolExecutor(workers,mp_context=get_context('fork')) as pool:
        def batch(k,pairs):
            jobs=[(k,g,i,t,a.split()) for g in ([1,2] if k==69 else [0]) for i in range(8) for t,a in pairs]
            commit(k,list(pool.map(job,jobs)))
        batch(63,[('returnworld','strict trust constant mute forget plain')])
        batch(64,[('never','strict trust constant mute loose')])
        batch(65,[(t,'strict trust constant mute') for t in ('flash','shortreverse')])
        batch(66,[('reverse','strict trust loose fusion'),('weak','strict trust constant')])
        batch(67,[(t,'strict trust base fixed') for t in ('prior','stable','biased','mix','weakadditive')])
        batch(68,[('double','strict trust constant forget')])
        batch(69,[('returnworld','strict trust constant mute fusion keep'),('never','strict trust constant mute'),
                  ('flash','strict trust constant'),('shortreverse','strict trust constant'),
                  ('reverse','strict trust fusion'),('mix','strict trust base fixed')])
    commit(70,decide(out))
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve();os.chdir(root);chain(out,int(sys.argv[2]) if len(sys.argv)>2 else 6)
