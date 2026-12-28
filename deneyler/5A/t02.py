"""T02 sensory branch. CPU only. python t02.py T02"""
import t01 as prev
from nursery import *
import sensor02,resource
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
from statistics import fmean
P=BASE/'T02'
PLAN='37d93eab1ec16b8bbb3a8709201d89f89d74daf280b202e4bb36d26e08caec0f'
TRAIN=('grow','fixed1','fixed4','rand','zero','bit','count')
ARMS02=TRAIN+('parent','direct_titan','recent8')
SCENES=('fast','slow','partial','lure','noise')
MODES=('natural','shuffle','iid','missing')
def tape(seed,n,scene):
    r=np.random.default_rng(seed)
    change=int(r.integers(n//3,n//2+1))
    side=int(r.integers(2))
    rate=dict(train=.14,fast=.24,slow=.04,partial=.12,lure=.24,noise=.24)[scene]
    transitions=r.random((n,2))<rate
    transitions[0]=r.integers(2,size=2)
    if scene=='partial':
        transitions[change:,side]=False
        transitions[change,side]=True
    latent=(np.cumsum(transitions,axis=0)%2).astype(bool)
    img=np.logical_xor(latent,r.random((n,2))<.2)
    water=r.random((n,2))<(.16+.68*latent)
    if scene=='noise':
        img=r.random((n,2))<.5
        water=r.random((n,2))<.5
    if scene=='lure':img[change:change+12]=~img[change:change+12]
    iid=r.integers(2,size=(n,2))
    swap=r.integers(2,size=n)
    alt=img.copy()
    alt[swap==1]=img[swap==1,::-1]
    rnd=r.random((n,2))
    return dict(natural=img.astype(int).tolist(),shuffle=alt.astype(int).tolist(),iid=iid.tolist(),
                missing=[(None,None)]*n),water.astype(int).tolist(),rnd.tolist(),change

def sigmoid(x):return 1/(1+math.exp(-max(-40.,min(40.,x))))
def logodds(p):return math.log(max(p,1e-12)/max(1-p,1e-12))
def dot(a,b):return sum(u*v for u,v in zip(a,b))
def features(i,k):
    if k=='zero':return np.zeros((9,2,4)).tolist()
    if k=='bit':return [[[-1.,0.,0.,0.],[1.,0.,0.,0.]] for _ in range(9)]
    f=sensor02.make(820301+i,random=k=='rand')
    u=(f[:,1]-f[:,0])/2
    u=u/np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1.e-8)
    return np.stack([-u,u],axis=1).tolist()

class Ring:
    def __init__(self,index,k):
        self.k=k
        self.seed=SEEDS[index]
        self.b,self.tbl=prev.restore(read_state(BASE/'T01'/f'accepted{self.seed}.json.gz'))
        self.f=features(index,k)
        self.n=0; self.err=[];self.shadow=None;self.gain=[];self.edits=[];self.proposed=0
        self.count=[[1,2],[1,2]]
        self.nodes=[]
        for z in np.random.default_rng(820401+index).normal(0,.5,size=({'fixed1':1,'fixed4':4}.get(k,0),4)):
            self.nodes.append([z.tolist(),0.])
    def state(self):
        return deepcopy(dict(version='R2',base=prev.snapshot(self.b,self.tbl,'sym'),
              **{k:v for k,v in vars(self).items() if k not in ('b','tbl')}))
    @classmethod
    def restore(cls,d):
        assert d['version']=='R2'
        a=cls.__new__(cls)
        a.b,a.tbl=prev.restore(d['base'])
        vars(a).update(deepcopy({k:v for k,v in d.items() if k not in ('version','base')}))
        return a
    def reset(self):self.b.reset()
    def score(self,j,w,c):
        x=self.b.features(j,w,self.tbl[w]); p=self.b.model.predict(x)
        m=self.b.memory[j]
        if self.k=='direct_titan':p=m.p
        if self.k=='recent8':p=(sum(m.last)+1)/(2+len(m.last))
        if c is None:return p,x,None
        if self.k=='count':return self.count[c][0]/self.count[c][1],x,None
        z=self.f[w][c]
        if self.nodes:p=sigmoid(logodds(p)+sum(v*math.tanh(dot(z,a)) for a,v in self.nodes))
        return p,x,z
    def choose(self,cue,rnd):
        w=max(0,self.b.water-1)
        pred=[self.score(j,w,cue[j]) for j in (0,1)]
        explore=.04+.18*(w/8)*sum(m.bored() for m in self.b.memory)/2
        j=int(rnd[1]<.5) if rnd[0]<explore or pred[0][0]==pred[1][0] else int(pred[1][0]>pred[0][0])
        p,x,z=pred[j]
        return j,p,x,w,z,cue[j]
    def learn(self,z,c,p,y):
        self.n+=1
        if self.k=='count':
            self.count[c][0]+=y;self.count[c][1]+=1;return
        if self.k not in TRAIN:return
        if self.shadow is not None:
            a,v=self.shadow
            other=sigmoid(logodds(p)+v*math.tanh(dot(a,z)))
            self.gain.append((p-y)**2-(other-y)**2)
        e=y-p
        for node in self.nodes:
            a,v=node
            h=math.tanh(dot(a,z))
            node[0]=[w+.035*e*v*(1-h*h)*s for w,s in zip(a,z)]
            node[1]=v+.055*e*h
        if self.k.startswith('fixed'):return
        if self.n%128 in range(1,65):self.err.append([e*s for s in z])
        if self.n%128==64:
            g=np.mean(self.err,axis=0);scale=float(np.linalg.norm(g))
            if len(self.nodes)<4 and scale>.042:
                self.shadow=[(g/scale).tolist(),min(1.6,5*scale)]
                self.proposed+=1
            self.err=[]
        if self.n%128==0 and self.shadow is not None:
            g=np.asarray(self.gain)
            assert len(g)==64
            if g.mean()>max(.003,1.5*g.std()/8) and min(g[:32].mean(),g[32:].mean())>0:
                self.nodes.append(self.shadow)
                self.edits.append([self.n,len(self.nodes),float(g.mean())])
            self.shadow=None;self.gain=[]
    def observe(self,d,y,learn):
        j,p,x,w,z,c=d
        after=min(9,w+2*y)
        obs,err=self.b.observe((j,p,x,w),after,False)
        if learn:self.learn(z,c,p,obs)
        return [j,p,obs,err,after,int(after==0)]
def train(i,k,cut=False):
    a=Ring(i,k)
    seed=820101+i;n=4096
    cues,taps,rand,_=tape(seed,n,'train')
    digest=hashlib.sha256()
    for t in range(n):
        if cut and t in (73,181,488,2112,4037):
            with TemporaryDirectory() as tmp:
                path=Path(tmp)/'s.gz'
                save_state(path,dict(seed=seed,n=n,t=t,state=a.state()))
                d=read_state(path)
                a=Ring.restore(d['state'])
                assert d['t']==t
                cues,taps,rand,_=tape(d['seed'],d['n'],'train')
        dec=a.choose(cues['natural'][t],rand[t])
        digest.update(dumps(dec[:2]).encode())
        a.observe(dec,taps[t][dec[0]],True)
    return a.state(),digest.hexdigest()
def play(a,data,mode,mirror):
    cues,taps,rand,change=data
    a.reset(); log=[]
    for img,bits,(u,v) in zip(cues[mode],taps,rand):
        d=a.choose(img[::-1] if mirror else img,(u,1-v if mirror else v))
        log.append(a.observe(d,bits[d[0]^mirror],False))
    arr=np.array(log)
    metrics=[float(z) for z in (arr[:,2].mean(),arr[:,3].mean(),arr[:,4].mean(),arr[:,5].mean(),
             arr[change:change+16,2].mean(),arr[change:change+64,2].mean())]
    return arr,metrics
def old(a,i):
    a.reset()
    b=prev.Child.restore(a.b.state())
    if a.k in ("direct_titan","recent8"):b=prev.Child(a.seed,a.k)
    scores=[]
    for scene in TEST[:3]:
        a.reset();b.reset()
        seed=28701+i
        t=Tape(seed,scene,512)
        lottery=np.random.default_rng(seed+300000).random((512,2))
        hits=0
        for j,r in enumerate(lottery):
            d=a.choose((None,None),r)
            e=b.choose(a.tbl,r)
            assert d[:4]==e
            w=t.apply(j,d[0],d[3])
            b.observe(e,w,False)
            y=int(w>d[3]);a.observe(d,y,False);hits+=y
        scores.append(hits/512)
    return fmean(scores)
def evaluate(d,i):
    a=Ring.restore(d)
    a.reset();start=dumps(a.state())
    retain=old(a,i)
    raw=[];viol=0;total=0
    for seed in range(840101+4*i,840105+4*i):
        logs={}
        for s in SCENES:
            data=tape(seed,256,s)
            for mode in (MODES if s in SCENES[:3] else ('natural',)):
                l,m=play(a,data,mode,0)
                r,v=play(a,data,mode,1)
                err=int(np.sum((l[:,0]+r[:,0]!=1)|np.any(l[:,1:]!=r[:,1:],axis=1)))
                viol+=err;total+=512
                if mode=='natural':logs[s]=l
                raw.append([seed,s,mode,m,v])
        end=tape(seed,256,'lure')[3]
        assert np.array_equal(logs['fast'][:end],logs['lure'][:end])
    a.reset()
    assert dumps(a.state())==start
    def agg(mode,scenes):
        return np.asarray([x for _,s,k,m,v in raw if k==mode and s in scenes for x in (m,v)]).mean(0).tolist()
    return dict(retain=retain,raw=raw,viol=viol,total=total,primary=agg('natural',SCENES[:3])[0],
        **{k:agg(k,SCENES[:3]) for k in MODES},**{s:agg('natural',[s]) for s in SCENES})
def one(pair):
    i,dest=pair
    rows={};bank={}
    for k in ARMS02:
        t=time.process_time()
        d,trace=train(i,k) if k in TRAIN else (Ring(i,k).state(),None)
        secs=time.process_time()-t
        if k=='grow':
            du,tr=train(i,k,True)
            assert d==du and trace==tr
        t=time.process_time()
        e=evaluate(d,i)
        us=(time.process_time()-t)*1e6/(e['total']+1536)
        bank[k]=d
        rows[k]=dict(test=e,trace=trace,sec=secs,us=us,bytes=len(dumps(d).encode()),nodes=len(d['nodes']),
                     proposals=d['proposed'],edits=d['edits'],params=29+5*len(d['nodes']))
    save_state(dest/f'bank{SEEDS[i]}.json.gz',bank)
    return dict(seed=SEEDS[i],arms=rows,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def decision(rows):
    summary={}
    def scores(k):return np.array([r['arms'][k]['test']['primary'] for r in rows])
    for k in ARMS02:
        group=[r['arms'][k] for r in rows]
        diff=scores('grow')-scores(k)
        summary[k]=dict(primary=float(scores(k).mean()),delta=100*float(diff.mean()),wins=int((diff>0).sum()),paired=(diff*100).tolist(),
          violations=sum(x['test']['viol'] for x in group),retention=fmean(x['test']['retain'] for x in group),
          **{f:fmean(x[f] for x in group) for f in ('us','sec','bytes','params')},
          **{f:[x[f] for x in group] for f in ('nodes','proposals')},
          **{sc:np.asarray([x['test'][sc] for x in group]).mean(0).tolist() for sc in (*SCENES,*MODES)})
    z=summary['grow']
    better={k:s['delta']>=2 and s['wins']>=7 for k,s in summary.items()}
    checks=dict(parent=better['parent'],zero=better['zero'],shuffle=z['primary']-z['shuffle'][0]>=.01,
                noise=abs(z['noise'][0]-.5)<=.03,old=z['retention']>=summary['parent']['retention']-.01,
                lead=bool(scores('grow')[0]>=scores('parent')[0]),mirror=z['violations']==0)
    return dict(summary=summary,checks=checks,accepted=all(checks.values()),superiority=better)
def run(dest):
    assert __debug__ and prev.sha(P/'PLAN.md')==PLAN and prev.sha(CORE)==CORE_SHA
    dest.mkdir(exist_ok=True)
    if list(dest.glob('bank*')):raise FileExistsError
    with ProcessPoolExecutor(4) as pool:rows=list(pool.map(one,[(i,dest) for i in range(8)]))
    v=decision(rows)
    for seed in SEEDS:
        bank=read_state(dest/f'bank{seed}.json.gz')
        save_state(dest/f'accepted{seed}.json.gz',bank['grow' if v['accepted'] else 'parent'])
    out=dict(rows=rows,plan=PLAN,version='02.1',numpy=np.__version__,python=sys.version,code=prev.sha(Path(__file__)),
        sensor=prev.sha(BASE/'sensor02.py'),metrics=['rise','brier','water','dry','first16','first64'],**v)
    (dest/'results.json').write_text(dumps(out))
    print(v['checks'])
    for k,z in v['summary'].items():
        print(k,*(round(z[t][0]*100,2) for t in (*MODES,*SCENES)),z['nodes'],z['wins'])
if __name__=='__main__':run(Path(sys.argv[1]))
