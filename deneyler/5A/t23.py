"""T23 endogenous prequential change proposals; wholly transient, no neuron births."""
from t22 import *
import t22 as prev22
import hashlib,itertools
P=BASE/'T23'
TRAIN_SEED=92110001
BLIND_SEED=92120001
PLAN='f436b4676dd17d0d0154f71620c78989e4732aa55a6f74b1938ff231cedf3001'
conditions=['static','fast','mixed','lasting','burst','noise','clean','move']
EPS=1e-12
def clamp(v):return min(1-EPS,max(EPS,v))
def world23(i,seed,n,kind):
    if kind in ('clean','move'):
        return prev21.stream(i,seed,n//32,kind),[]
    rng0=np.random.default_rng(19100001+i)
    centers=rng0.integers(0,65536,size=8).tolist()
    sig=rng0.permutation([0,1]*4).tolist()
    c,y,r=tape(seed,n,'fast')
    rng=np.random.default_rng(seed+49161)
    noise=((rng.random((n,2,16))<.06)@(2**np.arange(16))).tolist()
    idrng=np.random.default_rng(seed+92613)
    # Environmental source-pair changes vary in time. Entire source observation/outcome move together.
    ids=[];swaps=[];end=0
    for t in range(n):
        if t==end:
            pair=idrng.choice(8,2,replace=False).tolist();end=t+int(idrng.integers(13,68))
        ids.append(pair[:]);swaps.append(bool(idrng.integers(2)))
    g=np.random.default_rng(seed+92501)
    flips=g.integers(2,size=8).tolist()
    schedule={}
    if kind in ('fast','mixed','train'):
        tt=int(g.integers(7,24))
        while tt<n:
            schedule[tt]=g.choice(8,int(g.choice([4,8])),replace=False).tolist()
            tt+=int(g.integers(7,24) if kind=='fast' or g.integers(2) else g.integers(50,138))
    elif kind=='lasting':
        tt=int(g.integers(n//4,n//2));schedule[tt]=g.choice(8,8,replace=False).tolist()
    elif kind=='burst':
        tt=int(g.integers(60,130))
        while tt+8<n:
            who=g.choice(8,int(g.choice([4,8])),replace=False).tolist()
            schedule[tt]=who;dt=int(g.integers(3,9));schedule[tt+dt]=who
            tt+=int(g.integers(70,170))
    rr=np.random.default_rng(seed+91745)
    random_bits=rr.integers(0,2,size=(n,2)).tolist() if kind=='noise' else None
    for t in range(n):
        for k in schedule.get(t,[]):flips[k]^=1
        b=c[t] if random_bits is None else random_bits[t]
        c[t]=[(int(v^sig[j]^flips[j]),int(65536+(centers[j]^e))) for v,j,e in zip(b,ids[t],noise[t])]
        if swaps[t]:c[t].reverse();y[t].reverse()
    return (c,y,r),sorted(schedule)
def step_scalar(row,t,u,y,coef,mode):
    # state [last, active posterior, shadow posterior, phase, count, wins, log-adv, surprise debt]
    last,A,B,phase,cnt,win,adv,debt=row
    h,scale,launch=coef[:3];accept=coef[3] if len(coef)>3 else 0.
    dt=t-last;decay=(1-2*h)**dt
    a=.5+(A-.5)*decay;b=.5+(B-.5)*decay
    ell=x.sigmoid(scale*u*(2*y-1))
    la=clf(ell,a);lb=clf(ell,b)
    ap=clamp(ell*a/la);bp=clamp(ell*b/lb)
    events=[0,0,0,0]   # launch commit reject rollback
    if phase==0:
        debt=max(0.,debt*.97**dt+math.log(.5/la))
        if debt>=launch:
            events[0]=1;debt=0.
            if mode=='threshold':
                ap=clamp(ell);events[1]=1
            else:
                bp=clamp(ell);phase=1;cnt=0;win=0;adv=0.
    else:
        cnt+=1;win+=int(lb>la);adv+=math.log(lb/la)
        if cnt>=2 and win>=2 and adv>=accept:
            ap,bp=bp,ap
            events[1 if phase==1 else 3]=1
            phase=2 if phase==1 else 0
            cnt=win=0;adv=debt=0.
        elif adv < -accept or cnt >= (8 if phase==1 else 6):
            if phase==1:events[2]=1
            phase=0;cnt=win=0;adv=debt=0.;bp=.5
    return [t,ap,bp,phase,cnt,win,adv,debt],events,la
def fitproposal(rows,nc,mode):
    # Parallel vectorized prequential grid; same observation sequence and objective for all arms.
    C=np.asarray(list(itertools.product([0.,.003,.012,.03],[.75,1.,1.35],[.06,.20,.50])) if mode=='threshold'
      else list(itertools.product([0.,.003,.012,.03],[.75,1.,1.35],[.06,.20,.50],[.05,.20,.60])))
    h,s,L=C[:,:3].T;accept=C[:,3] if C.shape[1]==4 else np.zeros(len(C))
    k=len(C);last=np.full(nc,-1,dtype=int)
    A=np.full((nc,k),.5);B=A.copy();adv=np.zeros_like(A);debt=np.zeros_like(A)
    phase=np.zeros((nc,k),int);cnt=phase.copy();win=phase.copy()
    loss=np.zeros(k)
    for t,j,u,y in rows:
        dt=t-last[j];last[j]=t
        decay=(1-2*h)**dt
        a=.5+(A[j]-.5)*decay;b=.5+(B[j]-.5)*decay
        ell=expit(s*u*(2*y-1))
        la=clf(ell,a);lb=clf(ell,b)
        ap=np.clip(ell*a/la,EPS,1-EPS);bp=np.clip(ell*b/lb,EPS,1-EPS)
        loss-=np.log(la)
        inactive=phase[j]==0;active=~inactive
        debt[j,inactive]=np.maximum(0.,debt[j,inactive]*.97**dt+np.log(.5/la[inactive]))
        launch=inactive & (debt[j]>=L)
        debt[j,launch]=0.
        if mode=='threshold':
            ap[launch]=ell[launch]
        else:
            cnt[j,active]+=1;win[j,active]+=(lb[active]>la[active])
            adv[j,active]+=np.log(lb[active]/la[active])
            take=active & (cnt[j]>=2) & (win[j]>=2) & (adv[j]>=accept)
            drop=active & ~take & ((adv[j]<-accept)|(cnt[j]>=np.where(phase[j]==1,8,6)))
            ap[take],bp[take]=bp[take].copy(),ap[take].copy()
            phase[j,take]=np.where(phase[j,take]==1,2,0)
            phase[j,drop]=0;bp[drop]=.5
            cnt[j,take|drop]=0;win[j,take|drop]=0;adv[j,take|drop]=0.;debt[j,take|drop]=0.
            phase[j,launch]=1;cnt[j,launch]=0;win[j,launch]=0;adv[j,launch]=0.;bp[launch]=ell[launch]
        A[j]=np.clip(ap,EPS,1-EPS);B[j]=np.clip(bp,EPS,1-EPS)
    assert np.isfinite(loss).all()
    ii=int(np.argmin(loss));co=C[ii].tolist()
    # Independent scalar recurrence match: selected row likelihood/objective.
    states=[[-1,.5,.5,0,0,0,0.,0.] for _ in range(nc)]
    ll=0.
    for t,j,u,y in rows:
        states[j],_,p0=step_scalar(states[j],t,u,y,co,mode);ll-=math.log(p0)
    assert abs(ll-loss[ii])<1e-7*max(1.,len(rows)),(ll,loss[ii])
    return co,float(loss[ii]/max(1,len(rows))),len(C)
class Agent(prev22.Agent):
    def reset(self):
        super().reset()
        if hasattr(self,'mode23'):
            nc=2 if self.mode23=='fixed' else len(self.cells)-self.orig
            self.trace23=[[-1,.5,.5,0,0,0,0.,0.] for _ in range(nc)]
            self.clock23=0;self.events23=[0,0,0,0]
    def key23(self,j,c):
        if not raw(c):return None,0.
        k,u=self.lookup(c)
        if k is None or k<self.orig:return None,0.
        return (j if self.mode23=='fixed' else k-self.orig),u
    def score(self,j,w,c):
        if not hasattr(self,'mode23'):return super().score(j,w,c)
        k,u=self.key23(j,c)
        if k is None:return super().score(j,w,c)
        q,f,z=p.Agent.score(self,j,w,c[0])
        last,a,*_=self.trace23[k]
        h,s=self.fit23[:2];a=.5+(a-.5)*(1-2*h)**(self.clock23-last)
        return clf(x.sigmoid(s*u),a),f,z
    def observe(self,d,y,learn):
        if hasattr(self,'mode23'):
            k,u=self.key23(d[0],d[-1])
            if k is not None:
                self.trace23[k],ev,_=step_scalar(self.trace23[k],self.clock23,u,y,self.fit23,self.mode23)
                self.events23=[a+b for a,b in zip(self.events23,ev)]
            self.clock23+=1
        return super().observe(d,y,False)
def learn(i,cut,seed):
    a=base(i,22,Agent);origin=a.state();assert origin==base(i,21,Agent).state()
    a.reset();rows=[];positions=[]
    for t,(c,y,r) in enumerate(zip(*world23(i,seed+i,4096,'train')[0])):
        if cut and t in (99,1509,3030):a=Agent.restore(json.loads(dumps(a.state())))
        d=a.decision(c,r)[0];j=d[0];k,u=a.lookup(c[j]);b=y[j]
        if k is not None and k>=a.orig:
            rows.append((t,k-a.orig,u,b));positions.append((t,j,u,b))
        a.observe(d,b,False);a.total+=1
    assert len(rows)==len(positions)
    nc=len(a.cells)-a.orig
    fitted={'grow':fitproposal(rows,nc,'grow'),'fixed':fitproposal(positions,2,'fixed'),
            'threshold':fitproposal(rows,nc,'threshold'),'single':fitgrid(rows,nc,'single'),'ewma':fitgrid(rows,nc,'ewma')}
    a.reset();out={}
    for k,(w,loss,n) in fitted.items():
        b=Agent.restore(a.state())
        if k in ('single','ewma'):b.mode22=k;b.fit22=w
        else:b.mode23=k;b.fit23=w
        b.params=a.params+len(w);b.loss23=loss;b.selected23=len(rows);b.grid23=n;b.reset();out[k]=b.state()
    bank=read_state(BASE/'T19'/f'bank{8701+i}.json.gz')
    for k in ['parent','local','pool']:
        b=Agent.restore(origin if k=='parent' else bank[k]);b.reset();out[k]=b.state()
    return out
def train(i,cut=False):return learn(i,cut,TRAIN_SEED)
def run(a,data,mirror=False,cut=False):
    a.reset();Z=[]
    for t,(c,y,r) in enumerate(zip(*data)):
        if cut and t==137:a=type(a).restore(json.loads(dumps(a.state())))
        d,_,e=a.decision(c[::-1] if mirror else c,(r[0],1-r[1]) if mirror else r)
        Z.append(a.observe(d,y[d[0]^int(mirror)],False)+[int(e)])
    return np.array(Z),getattr(a,'events23',[0,0,0,0])
def test_seed(d,i,seed,n=1536,checks=True):
    a=Agent.restore(d);a.reset();before=dumps(a.state());out={};events={}
    for k,s in enumerate(conditions):
        data,boundary=world23(i,seed+i+50*k,n,s)
        z,e=run(a,data);events[s]=e
        assert (z[:,6].reshape(-1,16).sum(1)==1).all()
        if checks and s in ('mixed','noise'):
            R,e2=run(a,data,True)
            assert np.array_equal(R[:,1:],z[:,1:]) and (z[:,0]+R[:,0]==1).all() and e==e2
            yy=deepcopy(data[1])
            for j,b in zip(z[:,0],yy):b[1-int(j)]^=1
            Z,e3=run(a,(data[0],yy,data[2]),cut=True)
            assert np.array_equal(z,Z) and e==e3
        v=z[:,2]
        if boundary:
            early=np.zeros(n,bool);middle=np.zeros(n,bool)
            for t in boundary:early[t:t+8]=True;middle[t:t+16]=True
            early8=float(v[early].mean());early16=float(v[middle].mean())
        else:early8=float(v[:8].mean());early16=float(v[:16].mean())
        out[s]=[float(v.mean()),early8,early16,float(v[-n//2:].mean()),float(z[:,3].mean())]
        if s=='noise':out['noise_conf']=float(abs(z[:,1]-.5).mean())
    a.reset();assert before==dumps(a.state())
    return dict(old=old(a,i),n=len(a.cells),params=d['params'],events=events,**out)
def test(d,i):return test_seed(d,i,BLIND_SEED)
def decide(r):
    m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,1:4,0].mean(1)
    dif={k:(m['grow']-z)[:,1:4,0].mean(1) for k,z in m.items()}
    strongest=max(['fixed','threshold','single','ewma'],key=lambda k:float(m[k][:,1:4,0].mean()));best=dif[strongest]
    names=['parent_plus2','parent_7of8','strongest_plus2','strongest_7of8','static_parent','static_strongest',
           'burst_noise','old_familiar','lead_no_loss','old_exact']
    checks=[g.mean()>=.02,(g>0).sum()>=7,best.mean()>=.02,(best>0).sum()>=7,v[:,0,0].mean()>=-.005,
        (m['grow']-m[strongest])[:,0,0].mean()>=-.005,v[:,4:6,0].mean(0).min()>=-.005,
        v[:,6:,0].mean(0).min()>=-.005,g[0]>=0,checkold(r)]
    return dict(accept=all(checks),checks=list(map(bool,checks)),gates=dict(zip(names,map(bool,checks))),summary=s,
        strongest=strongest,differences={k:[float(q.mean()),int((q>0).sum())] for k,q in dif.items()},
        noise_conf={k:float(np.mean([d['arms'][k]['metrics']['noise_conf'] for d in r])) for k in m},
        events={k:{s:np.sum([d['arms'][k]['metrics']['events'][s] for d in r],axis=0).tolist() for s in conditions} for k in m})
def one(i):return h.worker(i,globals())
def dev(i):
    b=learn(i,True,92102001)
    return {k:test_seed(d,i,92102501,1024,False) for k,d in b.items()},{k:d.get('fit23',d.get('fit22',[])) for k,d in b.items()},b['grow']['selected23']
if __name__=='__main__':
    if '--dev' in sys.argv:
        with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(dev,range(8)))
        (P/'engine_dev.json').write_text(dumps(r))
        for k in r[0][0]:
            z=np.array([[d[0][k][s][0] for s in conditions] for d in r])
            e=np.sum([d[0][k]['events']['noise'] for d in r],axis=0).tolist()
            print(k,np.round(z.mean(0)*100,3),np.round(z[:,1:4].mean()*100,3),e)
        print('fitted', [d[1] for d in r])
    else:
        assert PLAN and hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest()==PLAN
        h.run(globals())
