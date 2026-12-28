"""AVUL continuation T01. Pure CPU. Run from package root, new directory as argument."""
from nursery import *
from statistics import fmean
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from copy import deepcopy
import resource
from itertools import product
P=BASE/'T01'
TRAIN=('sym','raw','locked','eight','random4','zero','mean','noid')
METHODS=TRAIN+('parent','sym0','direct_titan','recent8','chance')
INVARIANT=('sym','locked','eight','random4','zero','mean','sym0')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(views,kind,seed):
    v=np.array(views,dtype=float)
    if kind=='random4':
        w=np.random.default_rng(seed+621400).normal(size=(3,4))/np.sqrt(3)
        v=np.array([[np.tanh(np.array([1.,i/4-1,2*a-1])@w) for a in [0,1]] for i in range(9)])
    if kind=='zero':return np.zeros((9,2,5)).tolist()
    if kind in INVARIANT:
        avg=(v[:,0]+v[:,1])/2
        mag=np.sqrt(np.mean(((v[:,0]-v[:,1])/2)**2,axis=1))
        if kind=='mean':mag[:]=0
        return np.repeat(np.column_stack((avg,mag))[:,None,:],2,axis=1).tolist()
    return [[list(v[i,a])+[0 if kind=='noid' else 2*a-1] for a in (0,1)] for i in range(9)]

class Child(Baby):
    def features(self,a,water,features):
        return features[a]+super().features(a,water,features)[6:]

def prepare(archive,seed,k,views):
    tbl=table(views,k,seed)
    if k in ('direct_titan','recent8','chance'):return Child(seed,k),tbl
    b=Child.restore(deepcopy(archive['fixed' if k=='eight' else 'dynamic']))
    model=b.model
    if k=='locked':model.adaptive=False
    assert model.pending is None and model.n==4096
    if k not in ('raw','parent'):
        for s in [*model.X,*model.anchors]:
            if abs(s[4])==1:
                s[:5]=tbl[round((s[5]+1)*4)][int(s[4]>0)]
    return b,tbl

def snapshot(b,tbl,k):
    return dict(schema='T01.1',kind=k,table=tbl,baby=b.state())

def restore(d):
    assert d['schema']=='T01.1'
    return Child.restore(deepcopy(d['baby'])),d['table']

def training(b,tbl,k,seed,resume=False):
    n=3072
    world=Tape(seed,'train',n)
    rng=np.random.default_rng(seed+300000)
    edits=[]
    trace=hashlib.sha256()
    t=0
    while t<n:
        if resume and t in (77,1024,2175):
            with TemporaryDirectory() as tmp:
                path=Path(tmp)/'s.gz'
                save_state(path,dict(model=snapshot(b,tbl,k),seed=seed,n=n,cursor=t,rng=rng.bit_generator.state))
                r=read_state(path)
                b,tbl=restore(r['model'])
                t=r['cursor']
                world=Tape(r['seed'],'train',r['n'])
                rng.bit_generator.state=r['rng']
        d=b.choose(tbl,rng.random(2))
        trace.update(dumps([d[0],d[1]]).encode())
        post=world.apply(t,d[0],d[3])
        b.observe(d,post,True)
        m=b.model
        if m.last_edit and m.last_edit[0]==m.n:edits.append([*m.last_edit,len(m.v)])
        t+=1
    return snapshot(b,tbl,k),edits,trace.hexdigest()

def frozen(b,tbl,seed,n,mir,old=False):
    lottery=np.random.default_rng(seed+300000).random((n,2))
    if mir:lottery[:,1]=1-lottery[:,1]
    out={}
    logs={}
    for scene in TEST:
        b.reset()
        world=Tape(seed,scene,n)
        rows=[]
        for t,pair in enumerate(lottery.tolist()):
            a,prob,x,w=b.choose(tbl,pair)
            z=world.apply(t,a^mir,w)
            y,e=b.observe((a,prob,x,w),z,False)
            rows.append([a,prob,y,e,int(z==0)])
        m=np.asarray(rows)
        logs[scene]=m
        h=world.flip
        out[scene]=[float(x) for x in (m[:,2].mean(),m[:,3].mean(),m[:,4].mean(),1-m[:,0].mean(),m[h:h+16,2].mean(),m[h:h+64,2].mean())]
    for aa,bb,end in [('stable','transient',world.flip),('transient','persistent',world.flip+world.lure)]:
        if not np.array_equal(logs[aa][:end],logs[bb][:end]): raise ValueError('future leak')
    return out,logs
def evaluate(record,i):
    b,tbl=restore(record)
    before=dumps(b.model.state()) if b.model else ''
    old,_=frozen(b,tbl,28701+i,512,0,True)
    data=[]
    errors=0
    for seed in range(640101+4*i,640105+4*i):
        orig,A=frozen(b,tbl,seed,256,0)
        mirrored,B=frozen(b,tbl,seed,256,1)
        for s in TEST:
            errors+=int(np.sum((A[s][:,0]+B[s][:,0]!=1)|np.any(A[s][:,1:]!=B[s][:,1:],axis=1)))
        data.append(dict(seed=seed,orig=orig,mirror=mirrored))
    if b.model and before!=dumps(b.model.state()):raise RuntimeError("test changed model")
    avg=np.array([[z[m][s] for s in TEST] for z in data for m in ('orig','mirror')]).mean(0)
    return dict(primary=float(avg[:3,0].mean()),old=fmean(old[x][0] for x in TEST[:3]),
                coin=float(avg[3,0]),dry=float(avg[:3,2].mean()),brier=float(avg[:3,1].mean()),
                side_errors=errors,per_scene=avg.tolist(),raw=data,retention=old)
def perseed(arg):
    seed,dest=arg
    i=seed-8701
    src=BASE/'T00'/f'seed{seed}.json.gz'
    data=read_state(src)
    views=json.loads((BASE/'T00/results.json').read_text())['views']
    raw={}
    bank={}
    for k in METHODS:
        b,tbl=prepare(data,seed,k,views)
        if k in TRAIN:
            t=time.process_time()
            rec,changes,trace=training(b,tbl,k,620101+i)
            elapsed=time.process_time()-t
            if k=='sym':
                c,tab=prepare(data,seed,k,views)
                dup,ed,log=training(c,tab,k,620101+i,True)
                assert dumps(rec)==dumps(dup) and ed==changes and log==trace
            assert b.model.n==7168
        else:
            rec=snapshot(b,tbl,k)
            changes=[];trace=None;elapsed=0
        bank[k]=rec
        t=time.process_time()
        e=evaluate(rec,i)
        ms=(time.process_time()-t)*1e6/(4*512+4*2*4*256)
        raw[k]=dict(measure=e,train_s=elapsed,test_us=ms,edits=changes,trace=trace,
                    model=b.model.stats() if b.model else None,
                    state_bytes=len(dumps(rec).encode()),weights_bytes=(b.model.stats()['params']*8 if b.model else 0))
    save_state(dest/f'bank{seed}.json.gz',bank)
    return dict(seed=seed,parent=sha(src),arms=raw,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def decide(rows):
    summary={}
    def v(k,name):return np.array([r['arms'][k]['measure'][name] for r in rows])
    for k in METHODS:
        a=[r['arms'][k] for r in rows]
        d=v('sym','primary')-v(k,'primary')
        summary[k]={**{x:float(v(k,x).mean()) for x in ('primary','coin','old','dry','brier')},
          'violations':int(v(k,'side_errors').sum()),'delta_pp':float(100*d.mean()),'wins':int((d>0).sum()),
          'paired_pp':(100*d).tolist(),'topology':{x:sum(1 for t in a for e in t['edits'] if e[1]==x) for x in ('grow','merge','prune')},
          'units':[t['model']['units'] for t in a if t['model']],
          'params':[t['model']['params'] for t in a if t['model']],
          **{x:fmean(t[x] for t in a) for x in ('train_s','test_us','state_bytes','weights_bytes')}}
    def better(k):return summary[k]['delta_pp']>=2 and summary[k]['wins']>=7
    s=summary['sym']
    checks={'parent':better('parent'),'continued':better('raw'),'old':s['old']>=summary['parent']['old']-.01,
            'coin':abs(s['coin']-.5)<=.03,'mirror':s['violations']==0,
            'lead':bool(v('sym','primary')[0]>=v('parent','primary')[0])}
    return dict(summary=summary,criteria=checks,accept=all(checks.values()),superior={k:better(k) for k in METHODS if k!='sym'})
def run(dest):
    assert __debug__ and sha(P/'PLAN.md')=='2052773e8c6a1ce45e576a328826abf8b38720b0465c9e372250a87a1ed5f99c'
    dest.mkdir(exist_ok=True)
    if list(dest.glob('bank*.json.gz')) or (dest/'results.json').exists(): raise FileExistsError
    assert np.allclose(compute_views(),json.loads((BASE/'T00/results.json').read_text())['views'],atol=2e-5)
    with ProcessPoolExecutor(4) as pool:
        rows=list(pool.map(perseed,[(seed,dest) for seed in SEEDS]))
    decision=decide(rows)
    for seed in SEEDS:
        bank=read_state(dest/f'bank{seed}.json.gz')
        save_state(dest/f'accepted{seed}.json.gz',bank['sym' if decision['accept'] else 'parent'])
    info=dict(version='T01.1',plan=sha(P/'PLAN.md'),source=sha(Path(__file__)),cpu=sys.version,numpy=np.__version__,
        columns=['rise','brier','dry','left','first16','first64'],scenes=TEST,records=rows,**decision)
    (dest/'results.json').write_text(dumps(info))
    print(info['criteria'],info['accept'])
    for k,z in info['summary'].items(): print(k,*(round(100*z[x],3) for x in ('primary','old','coin')),z['wins'],z['violations'],z['topology'])
if __name__=='__main__':run(Path(sys.argv[1]))
