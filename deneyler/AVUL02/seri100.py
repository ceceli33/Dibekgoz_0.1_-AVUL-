"""T91 -> T100. Automatic transitions, training and independent paired evaluations."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from agent100 import *
from scheduler100 import Navigator,ARMS,start
import duyu100 as sense
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from time import process_time
from statistics import mean
TRAIN={92:['mix'],93:['window','triple'],98:['returnworld','mix']}
TEST={'mix':2048,'window':2048,'triple':2048,'stable':1024,'returnworld':8192,'reverse':8192}
EVAL=[(group,t) for group in (1,2) for t in TEST if group==1 or t!='reverse']
# Written before evaluation. Research screen, no claim of statistical equivalence.
def verdict(rows):
    checks={}
    for g in (1,2):
        r=[x for x in rows if x['group']==g]
        def sums(a,key):return sum(x['arms'][a][key] for x in r)
        def mark(name,value,goal):
            checks[str(g)+'_'+name]=dict(actual=value,minimum=goal,ok=value>=goal)
        n=sums('learn','n')
        mark('wake_saving',1-sums('learn','wakes')/n,.25)
        mark('read_saving',1-sums('learn','reads')/n,.05)
        mark('cpu_saving',1-sums('learn','cpu')/sums('always','cpu'),.20)
        mark('matched_pp',100*(sums('learn','reward')-sums('matched','reward'))/n,.5)
        mark('matched_roots',sum(sum(x['arms']['learn']['reward']-x['arms']['matched']['reward']
                             for x in r if x['i']==i)>0 for i in range(8)),6)
        for t in ('mix','window','triple','stable','returnworld'):
            z=[x['arms'] for x in r if x['task']==t]
            mark(t+'_pp',100*mean((a['learn']['reward']-a['always']['reward'])/a['learn']['n'] for a in z),-1.)
    return dict(checks=checks,passed=sum(x['ok'] for x in checks.values()),total=len(checks),
                qualified=all(x['ok'] for x in checks.values()))
def seed(k,i,t='mix',group=0):return 490000001+k*100000+group*10000+100*list(TEST).index(t)+i
def path(d,k,i):return d/f'M{k}'/f'{i}.json.gz'
def code():
    return {p:sha(ROOT/p) for p in ('agent100.py','scheduler100.py','duyu100.py','seri100.py',
          'gorme100/vision.py','ses100/hearing.py','ihtiyac100/needs.py','AVUL02/SHA256SUMS')}
def play(s,tape,arm='learn',force=None,cut=()):
    m=Navigator(s,arm);arr=[];start_time=process_time()
    for k,(c,v,y,r) in enumerate(zip(*tape,strict=True)):
        if k in cut:m=Navigator(json.loads(dumps(m.state())),arm)
        if force is not None:m.forced=force[k]
        j,p,w=m.choose(c,v,r);read=m.route[0]
        bit=y[j];error=m.feedback(bit)
        arr.append((j,bit,error,read,w))
    elapsed=process_time()-start_time
    A=np.array(arr);out=m.state()
    u=int(A[:,3].sum());h=int(A[:,4].sum())
    assert out['gate']['clock']-s['gate']['clock']==len(A)
    assert out['selector']['reads']-s['selector']['reads']==u and out['gate']['active']-s['gate']['active']==h
    assert 0<=h<=u<=len(A) and np.isfinite(A).all()
    if force is not None:assert np.array_equal(force,A[:,3]+A[:,4])
    assert out['model']['agent']['s28']==s['model']['agent']['s28']
    z=dict(n=len(A),reads=u,wakes=h,reward=int(A[:,1].sum()),brier=float(A[:,2].mean()),cpu=elapsed)
    if len(A)==8192:z.update(return128=int(A[5120:5248,1].sum()),tail=int(A[5120:,1].sum()))
    return z,A,out
def sensory(s,i,seed_,n):
    p=s['perception']
    rows,z=sense.scenes(p,i,seed_,n,True);base=None
    for name in ('aligned','shuffled','silent'):
        t=list(zip(*sense.trials(p,rows,name,seed_)))
        r,A,_=play(s,t[:4])
        if name=='aligned':base=A[:,0]
        r.update(hits=int((A[:,0]==t[4]).sum()),changed=int((A[:,0]!=base).sum()))
        z[name]=r
    # Simple comparator: pick the unique match. Ties use the same random tie breaker.
    direct=[int(r[1]<.5) if c[0][0]==c[1][0] else int(c[1][0]>c[0][0]) for c,v,y,r,t in sense.trials(p,rows,'aligned',seed_)]
    z['simple']=sum(j==t[-1] for j,t in zip(direct,rows))
    return z
def task(args):
    d,k,i=args
    s=start(i) if k==91 else load(path(d,k-1,i))
    assert s['model']['i']==i
    h=seed(k,i);z={}
    if k==91:
        t=world(i,h,'mix',512)
        _,A,o=play(s,t,'always');_,B,b=old.roll(s['model'],t,'deep')
        assert np.array_equal(A[:,:3],B[:,:3]) and o['model']==b
        z=dict(same=True,n=len(B))
    elif k in TRAIN:
        for t in TRAIN[k]:
            z[t],_,s=play(s,world(i,seed(k,i,t),t,TEST[t]))
            z[t]['seed']=seed(k,i,t)
    elif k==94:s['perception'],z=sense.calibrate(h)
    elif k==95:z=sense.associate(s['perception'],i,h)
    elif k==96:
        m=Navigator(s);z=sense.feeding(m,i,h);s=m.state()
    elif k==97:z=sensory(s,i,h,512)
    elif k==99:z=sensory(s,i,h,384)
    elif k==100:
        t=world(i,h,'mix',512)
        _,A,o=play(s,t);_,B,b=play(s,t,cut=(1,13,193,360))
        assert o==b and np.array_equal(A,B)
        z=dict(resume=True,n=len(B),state_bytes=len(dumps(s).encode()),heavy_tick=s['model']['agent']['s37']['tick'])
    else:raise ValueError(k)
    save(path(d,k,i),s)
    assert Navigator(load(path(d,k,i))).state()==s
    return dict(i=i,seed=h,z=z,clock=s['gate']['clock'],active=s['gate']['active'],reads=s['selector']['reads'])
def test(args):
    d,i,g,t=args;h=seed(99,i,t,g);tape=world(i,h,t,TEST[t]);s=load(path(d,98,i))
    arms={};ref=None;off=(i+g)%6
    others=['direct','always','memory','rule','inner','frozen']
    order=others[off:]+others[:off]
    order[(i+g)%7:(i+g)%7]=['learn','matched']
    actions={}
    for a in order:
        z,A,_=play(s,tape,a,ref if a=='matched' else None)
        if a=='learn':
            ref=np.random.default_rng(h+89150000).permutation(A[:,3]+A[:,4]).astype(int).tolist()
        actions[a]=A[:,0];arms[a]=z
    for a in order:arms[a]['changed']=int((actions[a]!=actions['learn']).sum())
    return dict(i=i,group=g,seed=h,task=t,arms=arms)
def validate(d):
    from plan90 import audit
    audit(P/'seri')
    b=roots();last=T90;prev=b[8:]
    for k in range(91,101):
        p=d/f'T{k}.json';rec=json.loads(p.read_bytes())
        assert rec['stage']==k and rec['previous']==last and rec['code']==code()
        assert rec['roots']==b and rec['input']==prev
        assert rec['output']==[sha(path(d,k,i)) for i in range(8)]
        if k in (97,99,100):assert prev==rec['output']
        for i,z in enumerate(rec['students']):
            s=load(path(d,k,i))
            assert z['i']==i and z['seed']==seed(k,i) and s['model']['i']==i
            assert z['clock']==s['gate']['clock'] and z['reads']==s['selector']['reads'] and z['active']==s['gate']['active']
            assert z['active']+24576==s['model']['agent']['s37']['tick']
            if k==91:assert s==start(i) and z['z']['same']
            if k==100:assert z['z']['resume'] and Navigator(s).state()==s
        if k==99:
            rows=rec['tests']
            for x,(i,g,t) in zip(rows,[(i,g,t) for g,t in EVAL for i in range(8)],strict=True):
                assert (x['i'],x['group'],x['task'],x['seed'])==(i,g,t,seed(k,i,t,g))
                assert set(ARMS)==set(x['arms'])
                for a,y in x['arms'].items():
                    assert y['n']==TEST[t] and 0<=y['wakes']<=y['reads']<=y['n']
                    assert 0<=y['reward']<=y['n'] and 0<=y['brier']<=1 and y['cpu']>0
                for key in ('reads','wakes'):assert x['arms']['learn'][key]==x['arms']['matched'][key]
        if k==100:assert rec['decision']==verdict(rows)
        prev=rec['output'];last=sha(p)
    print('T91-T100 OK',last,'tests',len(rows),'arms',len(ARMS),'passed',rec['decision']['passed'],flush=True)
def run(d,workers=8):
    d.mkdir();b=roots();last=T90;prev=b[8:];frozen=code()
    from plan90 import audit
    audit(P/'seri')
    with ProcessPoolExecutor(workers,mp_context=get_context('fork')) as pool:
        for k in range(91,101):
            if k!=91:assert prev==[sha(path(d,k-1,i)) for i in range(8)]
            info=dict(previous=last,stage=k,roots=b,code=frozen,input=prev)
            info['students']=list(pool.map(task,[(d,k,i) for i in range(8)]))
            if k==99:
                print('T99 classic evaluations',flush=True)
                rows=list(pool.map(test,[(d,i,g,t) for g,t in EVAL for i in range(8)]))
                info['tests']=rows
            if k==100:info['decision']=verdict(rows)
            assert roots()==b and code()==frozen
            prev=info['output']=[sha(path(d,k,i)) for i in range(8)]
            p=d/f'T{k}.json'
            with p.open('x') as f:json.dump(info,f,sort_keys=True,indent=1,allow_nan=False)
            last=sha(p);print('T'+str(k),last[:14],sum(z['clock'] for z in info['students']),flush=True)
    validate(d)
if __name__=='__main__':
    if len(sys.argv)==1:validate(ROOT/'seri')
    else:run(Path(sys.argv[1]).resolve(),int(sys.argv[2]) if len(sys.argv)>2 else 8)
