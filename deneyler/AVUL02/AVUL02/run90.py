"""Self-contained local AVUL 0.2 continuous course. No sharing or background jobs."""
from avul02 import *
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import plan90 as plan
def path(d,k,i):return d/f'M{k}'/f'{i}.json.gz'
def world(i,seed,t,n):
    if t!='triple':return make(i,seed,t,n)
    # From archived pair plus a third bit. Pair and phase never passed to the agent.
    c,v,_,r=make(i,seed,'null',n)
    key=H.t.direct_modes(i)[1]['s28']['bank'][0][0]
    a,b=[k-2 for k in H.pairs[key]]
    k=next(j for j in range(3,-1,-1) if j not in (a,b))
    X=np.concatenate([2*np.asarray(c)[:,:,:1]-1,np.asarray(v)],axis=2)
    p=.50+.13*X[:,:,0]+.29*X[:,:,a]*X[:,:,b]*X[:,:,k]
    rng=np.random.default_rng(np.random.SeedSequence([seed,81]))
    y=(rng.random(p.shape)<p).astype(int).tolist()
    return c,v,y,r
def verify(args):
    d,i=args;s=fresh(i)
    assert s['agent']['s28']['bank']==s['agent']['s37']['old_bank']
    save(path(d,81,i),s);s=load(path(d,81,i))
    t=world(i,plan.seed(81,i,'mix'),'mix',1024)
    _,A,p=roll(s,t,'legacy');_,B,obj,_=prev.run(i,t,'full')
    assert np.array_equal(A,B) and p['side']==obj.pop('side_hex') and p['agent']==obj
    z,A,p=roll(s,t,'base02');_,B,q=roll(s,t,'base02',cut=(1,15,32,119,415,783))
    assert p==q and np.array_equal(A,B)
    _,B,_=roll(s,t,'base02',mirror=True);assert np.array_equal(A,B)
    class Bit:
        def __init__(self,k,j,y):self.k=k;self.j=j;self.y=y;self.read=False
        def __getitem__(self,j):
            assert self.j==j and not self.read
            self.read=True;return self.y
    bits=[Bit(k,int(j),y[int(j)]) for k,(j,y) in enumerate(zip(A[:,0],t[2]))]
    _,B,q=roll(s,(t[0],t[1],bits,t[3]),'base02');assert np.array_equal(A,B) and q==p and all(b.read for b in bits)
    return dict(T80=True,reload=True,mirror=True,selected_only=True,learn=z['net_motion']>0)
def train(arg):
    d,k,i=arg;t,n,mode=plan.TRAIN[k];seed=plan.seed(k,i,t)
    st=load(path(d,k-1,i));tape=world(i,seed,t,n)
    z,A,out=roll(st,tape,mode)
    assert out['extra']['learned']==st['extra']['learned']+n and z['ticks']==st['agent']['s37']['tick']+n
    assert out['extra']['blocks']==z['ticks']//16
    if k in (83,85):z.update(early=float(A[5120:5248,1].mean()),late=float(A[5120:,1].mean()))
    z['seed']=seed;save(path(d,k,i),out)
    return z
def sample(arg):
    d,k,group,t,i,mode=arg;seed=plan.seed(k,i,t,group);n=plan.TASKS[t]
    st=load(path(d,87,i));s0=fresh(i);tape=world(i,seed,t,n)
    arms=plan.arms(k,t,mode)
    off=(i+group)%len(arms);out={};cache={};acts={}
    for name in arms[off:]+arms[:off]:
        a=mode if name=='chosen' else name
        if a not in cache:
            if a=='T28':
                _,B,z=h.rollout(H.t.direct_modes(i)[1],i,seed,n,t)
                z={x:float(z[x]) for x in ('cpu','brier','water')};A=B[:,[0,2,3,4]]
            else:
                s=s0 if a in ('cold','legacy','legacy_max') else st
                z,A,o=roll(s,tape,mode if a=='cold' else a)
                if n==8192:
                    z.update(early=float(A[5120:5248,1].mean()),late=float(A[5120:,1].mean()),tail=float(A[5152:,1].mean()),
                             after=sum(e[0]>s['agent']['s37']['tick']+5120 for e in o['agent']['s37']['wakes']))
                if t=='window':
                    slot=int(tape[0][0][0][0]);q=A[1024:,0]==slot
                    z.update(expect=.65+.25*float(q.mean()),probe=int(np.flatnonzero(q)[0])+1 if q.any() else 1025)
            cache[a]=(z,A[:,0].copy())
        out[name],acts[name]=cache[a]
    ref=acts['chosen' if k==89 else 'full']
    for a,z in out.items():z['changed']=int((ref!=acts[a]).sum())
    return dict(task=t,group=group,i=i,seed=seed,v=out,runs=len(cache))
def export(arg):
    d,i,mode=arg;s=load(path(d,87,i));s['mode']=mode;save(path(d,90,i),s)
    q=load(path(d,90,i));assert q==s
    m=Model(q);assert m.mode==mode and m.state()==q
    tape=world(i,plan.seed(90,i,'mix'),'mix',256)
    a,A,p=roll(q,tape,mode);b,B,r=roll(q,tape,mode,cut=(13,128))
    assert p==r and np.array_equal(A,B)
    return True
def run(d,workers):
    d.mkdir();roots=backup();code=plan.code();last=sha(ROOT/'T80.json')
    assert last=='c946fc7c8937448c22485ce70110fb80352b5781716ebdbd507df08757160721'
    def commit(k,x):
        nonlocal last
        assert backup()==roots and code==plan.code()
        if k in range(81,88) or k==90:x['out']=[sha(path(d,k,i)) for i in range(8)]
        p=d/f'T{k}.json'
        with p.open('x') as obj:json.dump(dict(stage=k,previous=last,data=x,code=code,backup_ok=True),obj,sort_keys=True,allow_nan=False,indent=1)
        last=sha(p);print(time.strftime('%H:%M:%S'),k,last[:12],x.get('mode'),flush=True)
    with ProcessPoolExecutor(workers,mp_context=get_context('fork')) as pool:
        commit(81,dict(checks=list(pool.map(verify,[(d,i) for i in range(8)])),roots=roots))
        for k,(t,n,mode) in plan.TRAIN.items():
            x=plan.read(d,k-1)['out']
            assert all(sha(path(d,k-1,i))==x[i] for i in range(8))
            z=list(pool.map(train,[(d,k,i) for i in range(8)]))
            data={'in':x,'task':t,'train':z,'mode':mode}
            if k==87:data['hip']=sha(ROOT/'hip90/hip90.json');data['nets']=sha(ROOT/'ag90/ablation80.json')
            commit(k,data)
        origin=plan.read(d,87)['out']
        mode='full'
        for k in (88,89):
            rows=list(pool.map(sample,[(d,k,g,t,i,mode) for g,t in plan.groups(k) for i in range(8)]))
            result={'rows':rows,'in':origin,'mode':mode}
            if k==88:result.update(plan.choose_dev(rows));mode=result['mode']
            assert all(sha(path(d,87,i))==origin[i] for i in range(8))
            commit(k,result)
        resumes=sum(pool.map(export,[(d,i,mode) for i in range(8)]))
        commit(90,{'in':origin,'mode':mode,'decision':plan.evaluate(rows),'resume':resumes})
    plan.audit(d)
if __name__=='__main__':run(Path(sys.argv[1]).resolve(),int(sys.argv[2]) if len(sys.argv)>2 else 6)
