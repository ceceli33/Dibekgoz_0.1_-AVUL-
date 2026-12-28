"""T24: selected-outcome calibrated information gate, global exploration budget."""
from t23 import *
import t23 as prev23
import hashlib,bisect
P=BASE/'T24'
TRAIN_SEED=92160001
BLIND_SEED=92170001
PLAN='94901843162db22a0348aa2ebaf9fed20705f3aebfa9bde98dd5c29b784a412c'
conditions=['fast','mixed','lasting','absence','near','mixednoise','static','burst','noise','clean','move']
QLEVELS=np.linspace(0,1,17)
def world24(i,seed,n,kind):
    # Independent generator; external metadata is post-hoc measurement only.
    if kind in ('clean','move'):
        data=prev21.stream(i,seed,n//32,kind)
        return data,[],[[-1,-1] for _ in range(n)],[[False,False] for _ in range(n)]
    rr=np.random.default_rng(19100001+i)
    centers=rr.integers(0,65536,size=8).tolist();sig=rr.permutation([0,1]*4).tolist()
    c,y,r=tape(seed,n,'fast')
    rng=np.random.default_rng(seed+79161)
    err=((rng.random((n,2,16))<.06)@(2**np.arange(16))).tolist()
    idrng=np.random.default_rng(seed+28263);ids=[];swaps=[];end=0
    for t in range(n):
        if t>=end or (kind=='absence' and t in (n//4,n*3//4)):
            pool=range(8) if kind!='absence' else range(4,8) if n//4<=t<n*3//4 else range(4)
            pair=idrng.choice(list(pool),2,replace=False).tolist();end=t+int(idrng.integers(13,68))
        ids.append(pair[:]);swaps.append(bool(idrng.integers(2)))
    g=np.random.default_rng(seed+52501);flips=g.integers(2,size=8).tolist();schedule={}
    if kind in ('fast','mixed','train','mixednoise','near'):
        tt=int(g.integers(7,24))
        while tt<n:
            schedule[tt]=g.choice(8,int(g.choice([4,8])),replace=False).tolist()
            tt+=int(g.integers(7,24) if kind=='fast' or g.integers(2) else g.integers(50,138))
    elif kind=='lasting':schedule[int(g.integers(n//4,n//2))]=list(range(8))
    elif kind=='absence':schedule[n//2]=list(range(4))
    elif kind=='burst':
        tt=int(g.integers(60,130))
        while tt+8<n:
            a=g.choice(8,int(g.choice([4,8])),replace=False).tolist()
            schedule[tt]=a;schedule[tt+int(g.integers(3,9))]=a;tt+=int(g.integers(70,170))
    noisy=set(range(8)) if kind=='noise' else set(map(int,g.choice(8,4,replace=False))) if kind in ('mixednoise','train') else set()
    b0=np.random.default_rng(seed+41745).integers(0,2,size=(n,2)).tolist()
    offsets=[sum(1<<int(b) for b in g.choice(16,2,replace=False)) for _ in range(8)]
    labels=[];nmask=[]
    for t in range(n):
        for j in schedule.get(t,[]):flips[j]^=1
        mask=[j in noisy for j in ids[t]];out=[]
        for k,(v,j,e) in enumerate(zip(c[t],ids[t],err[t])):
            v=b0[t][k] if mask[k] else v
            if kind=='near' and n//3<=t<2*n//3:e^=offsets[j]
            out.append((int(v^sig[j]^flips[j]),int(65536+(centers[j]^e))))
        lab=ids[t][:]
        if swaps[t]:out.reverse();y[t].reverse();lab.reverse();mask.reverse()
        c[t]=out;labels.append(lab);nmask.append(mask)
    bounds=sorted(schedule)
    if kind=='absence':bounds.append(n*3//4) # measure return of previously absent source after change
    if kind=='near':bounds.extend([n//3,2*n//3])
    return (c,y,r),sorted(bounds),labels,nmask
def entropy(q):
    q=min(1-EPS,max(EPS,q));return -q*math.log(q)-(1-q)*math.log(1-q)
class Agent(prev23.Agent):
    def reset(self):
        super().reset()
        if hasattr(self,'mode24'):
            self.info24=[[-1,0.,0.] for _ in self.cells[self.orig:]]
            self.horizon24=0;self.left24=0;self.tick24=0
    def budget(self,n):
        assert n>0 and n%16==0
        self.horizon24=int(n);self.left24=int(n//16);self.tick24=0
    def stats24(self,j,c):
        if not raw(c):return [None,0.,0.,0.,0.]
        k,u=self.lookup(c)
        if k is None or k<self.orig:return [None,0.,0.,0.,0.]
        k-=self.orig
        h,s=self.fit22
        a,_,_,_=self.latent22(k)
        e=x.sigmoid(s*u);q=clf(e,a)
        ig=max(0.,entropy(q)-entropy(e))
        last,rel,count=self.info24[k];dt=self.clock22-last
        rel*=.975**dt;count*=.975**dt
        # Evidence of predictive usefulness relative to a fair, uninformative event.
        learnable=x.sigmoid(rel)
        usefulness=(1+min(1.,count/4.))*abs(2*e-1)
        return [k,ig*learnable*usefulness,ig,1/math.sqrt(1+count),q]
    def public24(self,c,r):
        w=max(0,self.b.water-1);z=[self.score(j,w,c[j]) for j in (0,1)]
        i=int(r[1]<.5) if z[0][0]==z[1][0] else int(z[1][0]>z[0][0])
        st=[self.stats24(j,c[j]) for j in (0,1)]
        gap=z[i][0]-z[1-i][0]
        # All are relative alternate-vs-greedy proposal scores. No true reward inputs.
        scores=[st[1-i][1]-st[i][1]-gap,st[1-i][2]-st[i][2],.2*(st[1-i][3]-st[i][3])-gap]
        return w,z,i,gap,st,scores
    def decision(self,c,r):
        if not hasattr(self,'mode24') or not self.horizon24:
            return super().decision(c,r)
        rem=self.horizon24-self.tick24;assert rem>0
        w,z,i,gap,st,scores=self.public24(c,r)
        j=i;flip=False;forced=False
        if self.mode24=='legacy':
            d,v,flip=super().decision(c,r);j=d[0]
            assert j==i^int(flip)
        elif self.mode24=='greedy':pass
        elif self.left24:
            forced=self.left24==rem
            if self.mode24=='random':flip=forced or r[0]<self.left24/rem
            else:
                k={'grow':0,'uncertain':1,'ucb':2}[self.mode24]
                knots=self.knots24
                # Calibrated empirical rank against the *remaining global* resource fraction.
                # It never resets on a room/phase boundary.
                cut=float(np.interp(1-self.left24/rem,QLEVELS,knots))
                flip=forced or scores[k]>cut
                # Discrete score ties are randomized with residual budget rate; no hidden label.
                if scores[k]==cut and not forced:flip=r[0]<self.left24/rem
            j=i^int(flip)
        assert not flip or self.left24>0
        self.left24-=int(flip);self.tick24+=1
        p0,f,trace=z[j]
        return (j,p0,f,w,trace,c[j]),[gap,st[j][1],st[j][2],st[j][0] is not None,forced],flip
    def observe(self,d,y,learn):
        if hasattr(self,'mode24'):
            k,_,_,_,q=self.stats24(d[0],d[-1])
            if k is not None:
                last,rel,count=self.info24[k];dt=self.clock22-last
                p0=q if y else 1-q
                self.info24[k]=[self.clock22,rel*.975**dt+math.log(max(EPS,2*p0)),count*.975**dt+1]
        return super().observe(d,y,False)
def learn(i,cut,seed):
    a=base(i,23,Agent);origin=a.state();assert origin==base(i,22,Agent).state()
    a.reset();rows=[];logs=[]
    for t,(c,y,r) in enumerate(zip(*world24(i,seed+i,4096,'train')[0])):
        if cut and t in (99,1509,3030):a=Agent.restore(json.loads(dumps(a.state())))
        d=a.decision(c,r)[0];j=d[0];k,u=a.lookup(c[j]);b=y[j]
        if k is not None and k>=a.orig:rows.append((t,k-a.orig,u,b))
        logs.append((c,r,j,b)) # the unchosen outcome is never saved
        a.observe(d,b,False);a.total+=1
    nc=len(a.cells)-a.orig
    w,loss,n=fitgrid(rows,nc,'single')
    # Public sensory replay + ONLY the observed behaviour-policy outcome.
    # This calibrates event frequency, not an off-policy counterfactual reward target.
    b=Agent.restore(origin);b.mode22='single';b.fit22=w;b.mode24='grow';b.reset()
    scores=[]
    for t,(c,r,j,y) in enumerate(logs):
        if cut and t in (99,1509,3030):b=Agent.restore(json.loads(dumps(b.state())))
        water,z,i0,gap,st,v=b.public24(c,r);scores.append(v)
        q,f,trace=z[j];b.observe((j,q,f,water,trace,c[j]),y,False);b.total+=1
    Knots=np.quantile(np.array(scores),QLEVELS,axis=0).T.tolist()
    assert np.isfinite(Knots).all()
    out={};b.reset()
    for k in ('grow','uncertain','ucb','random','legacy','greedy'):
        d=Agent.restore(b.state());d.mode24=k
        d.knots24=Knots[{'grow':0,'uncertain':1,'ucb':2}[k]] if k in ('grow','uncertain','ucb') else []
        d.params=origin['params']+2+len(d.knots24)
        d.selected24=len(rows);d.loss24=loss;d.reset();out[k]=d.state()
    d=Agent.restore(origin);d.reset();out['parent']=d.state()
    return out
def train(i,cut=False):return learn(i,cut,TRAIN_SEED)
def run(a,data,mirror=False,cut=False):
    a.reset();Z=[];aux=[]
    if hasattr(a,'mode24'):a.budget(len(data[0]))
    for t,(c,y,r) in enumerate(zip(*data)):
        if cut and t==137:a=type(a).restore(json.loads(dumps(a.state())))
        d,v,e=a.decision(c[::-1] if mirror else c,(r[0],1-r[1]) if mirror else r)
        Z.append(a.observe(d,y[d[0]^int(mirror)],False)+[int(e)])
        aux.append(v if hasattr(a,'mode24') else [v[1],0.,0.,False,False])
    Z=np.array(Z);aux=np.array(aux)
    want=0 if getattr(a,'mode24','parent')=='greedy' else len(data[0])//16
    assert Z[:,6].sum()==want,(getattr(a,'mode24','parent'),Z[:,6].sum(),want)
    if hasattr(a,'mode24') and a.mode24!='greedy':
        assert a.left24==0 and a.tick24==len(data[0])
    return Z,aux
def test_seed(d,i,seed,n=1536,checks=True):
    a=Agent.restore(d);a.reset();before=dumps(a.state());out={};detail={}
    for k,s in enumerate(conditions):
        data,boundary,labels,noise=world24(i,seed+i+35*k,n,s)
        z,v=run(a,data)
        if checks and s in ('mixed','mixednoise'):
            R,V=run(a,data,True)
            assert np.array_equal(R[:,1:],z[:,1:]) and (z[:,0]+R[:,0]==1).all()
            assert np.array_equal(v,V)
            yy=deepcopy(data[1])
            for j,b in zip(z[:,0],yy):b[1-int(j)]^=1
            X,Y=run(a,(data[0],yy,data[2]),cut=True)
            assert np.array_equal(z,X) and np.array_equal(v,Y)
        y=z[:,2]
        if boundary:
            early=np.zeros(n,bool);mid=np.zeros(n,bool)
            for t in boundary:early[t:t+8]=True;mid[t:t+16]=True
            early8=float(y[early].mean());early16=float(y[mid].mean())
        else:early8=float(y[:8].mean());early16=float(y[:16].mean())
        out[s]=[float(y.mean()),early8,early16,float(y[-n//2:].mean()),float(z[:,3].mean())]
        ix=z[:,0].astype(int);t=np.arange(n);e=z[:,6].astype(bool)
        bad=np.asarray(noise)[t,ix];lab=np.asarray(labels)[t,ix]
        detail[s]=dict(explore=int(e.sum()),forced=int(v[:,4].sum()),cost_pred=float(v[e,0].sum()),ig_est=float(v[e,2].sum()),
            explore_noisy=int((e&bad).sum()),informative=int((~bad & (lab>=0)).sum()),
            selected_by_source=np.bincount(lab[lab>=0],minlength=8).tolist(),confidence=float(abs(z[:,1]-.5).mean()))
    a.reset();assert before==dumps(a.state())
    return dict(old=old(a,i),n=len(a.cells),params=d['params'],detail=detail,**out)
def test(d,i):return test_seed(d,i,BLIND_SEED)
def decide(r):
    m,s=summary(r,conditions);v=m['grow']-m['legacy'];g=v[:,:6,0].mean(1)
    dif={k:(m['grow']-z)[:,:6,0].mean(1) for k,z in m.items()}
    strongest=max(['uncertain','ucb','random'],key=lambda k:float(m[k][:,:6,0].mean()));best=dif[strongest]
    names=['legacy_plus2','legacy_7of8','strongest_plus2','strongest_7of8','legacy_preserve','lead_no_loss','old_exact','equal_quota']
    checks=[g.mean()>=.02,(g>0).sum()>=7,best.mean()>=.02,(best>0).sum()>=7,v[:,6:,0].mean(0).min()>=-.005,
        g[0]>=0,checkold(r),all(row['arms'][k]['metrics']['detail'][s]['explore']==96 for row in r for k in ('grow','legacy','random','uncertain','ucb') for s in conditions)]
    detail={k:{s:{field:float(np.mean([d['arms'][k]['metrics']['detail'][s][field] for d in r])) for field in ('explore','forced','cost_pred','ig_est','explore_noisy','informative','confidence')} for s in conditions} for k in m}
    return dict(accept=all(checks),checks=list(map(bool,checks)),gates=dict(zip(names,map(bool,checks))),summary=s,
      strongest=strongest,differences={k:[float(q.mean()),int((q>0).sum())] for k,q in dif.items()},detail=detail)
def one(i):return h.worker(i,globals())
def dev(i):
    b=learn(i,True,92152001)
    return {k:test_seed(d,i,92152501,1024,False) for k,d in b.items()},b['grow']['fit22'],b['grow']['selected24']
if __name__=='__main__':
    if '--dev' in sys.argv:
        with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(dev,range(8)))
        (P/'engine_dev.json').write_text(dumps(r))
        for k in r[0][0]:
            z=np.array([[d[0][k][s][0] for s in conditions] for d in r])
            nn=np.mean([d[0][k]['detail']['mixednoise']['explore_noisy'] for d in r])
            print(k,np.round(z.mean(0)*100,3),np.round(z[:,:6].mean()*100,3),'mixed-noise exploratory',nn)
    else:
        assert PLAN and hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest()==PLAN
        h.run(globals())
