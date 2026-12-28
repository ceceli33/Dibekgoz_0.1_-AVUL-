"""T22 time-decayed two-timescale source sign confidence from selected feedback."""
from t21 import *
import t21 as prev21
import itertools,hashlib
P=BASE/'T22'
TRAIN_SEED=92060001
BLIND_SEED=92071001
PLAN='5e6302931364ea9b83cbced27b4148979a5c4ece61bcdfd6937ef2d873b5fe77'
conditions=['new','reverse','one','flip','clean','move','noise','long']
def expit(z):
    return 1/(1+np.exp(-np.clip(z,-40,40)))
def clf(ell,u):
    return (1-ell)*(1-u)+ell*u
def stream22(i,seed,n,s):
    if s not in ('train','long','flip'):return prev21.stream(i,seed,n,s)
    data=extra(i,seed,n,.06)
    rng=np.random.default_rng(seed+57349)
    for t,(c,y) in enumerate(zip(*data[:2])):
        if t%32==0:
            flips=([0,0] if s=='flip' else rng.integers(2,size=2).tolist())
            period=int(rng.choice([2,4,5,7,11]))
            changes=[]
            for j in range(2):
                k=1 if s=='flip' else int(rng.choice([0,0,1,1,2]))
                changes.append(sorted(rng.choice(np.arange(5,29),k,replace=False).tolist()))
        for j,(b,k) in enumerate(c):
            m=flips[j]^(sum(t%32>=q for q in changes[j])%2)
            c[j]=(b^m,k)
        if (t%32//period)%2:c.reverse();y.reverse()
    return data
def fitgrid(rows,nc,mode):
    """Vectorized discrete fit, prequential negative loglik assuming no hidden reset."""
    if mode=='ewma':
        cfg=np.asarray(list(itertools.product([.60,.75,.875,.94,.98,1.],[.65,1.,1.35])))
        a,s=cfg.T
    elif mode=='single':
        cfg=np.asarray(list(itertools.product([0.,.003,.012,.03,.06,.12,.22],[.65,1.,1.35])))
        h,s=cfg.T
    else:
        cfg=np.asarray(list(itertools.product([0.,.003,.012,.03],[.04,.10,.20],[.65,1.,1.35],[.85,.96,.995])))
        h,f,s,g=cfg.T
    k=len(cfg);last=np.full(nc,-1,dtype=int);A=np.zeros((nc,k));B=np.zeros_like(A);G=np.zeros_like(A)
    loss=np.zeros(k)
    for t,j,u,y in rows:
        dt=t-last[j];last[j]=t
        e=expit(s*u*(2*y-1))
        if mode=='ewma':
            z=A[j]*a**dt
            p=clf(e,expit(z));A[j]=z+s*u*(2*y-1)
        elif mode=='single':
            z=.5+(A[j]-.5)*(1-2*h)**dt
            # A is centered after initializer below; for first observation override
            if dt==t+1:z=np.full(k,.5)
            p=clf(e,z);A[j]=np.clip(e*z/p,1e-12,1-1e-12)
        else:
            p0=.5+(A[j]-.5)*(1-2*h)**dt;p1=.5+(B[j]-.5)*(1-2*f)**dt
            if dt==t+1:p0=np.full(k,.5);p1=np.full(k,.5)
            gg=G[j]*g**dt
            l0=clf(e,p0);l1=clf(e,p1);p=l0+expit(gg)*(l1-l0)
            A[j]=np.clip(e*p0/l0,1e-12,1-1e-12);B[j]=np.clip(e*p1/l1,1e-12,1-1e-12);G[j]=gg+np.log(l1/l0)
        loss-=np.log(np.clip(p,1e-12,1.))
    assert np.isfinite(loss).all()
    best=int(np.argmin(loss))
    return cfg[best].tolist(),float(loss[best]/max(1,len(rows))),int(len(cfg))
class Agent(prev21.Agent):
    def reset(self):
        super().reset()
        if hasattr(self,'mode22'):
            n=2 if self.mode22=='fixed' else len(self.cells)-self.orig
            # [last time, slow prob or EWMA log odds, fast prob, evidence log odds]
            self.trace22=[[-1,0. if self.mode22=='ewma' else .5,.5,0.] for _ in range(n)]
            self.clock22=0
    def latent22(self,k):
        last,a,b,g=self.trace22[k];dt=self.clock22-last
        if self.mode22=='ewma':
            decay,scale=self.fit22
            return a*decay**dt,0.,0.,scale
        if self.mode22=='single':
            h,scale=self.fit22
            return .5+(a-.5)*(1-2*h)**dt,0.,0.,scale
        h,f,scale,rho=self.fit22
        return .5+(a-.5)*(1-2*h)**dt,.5+(b-.5)*(1-2*f)**dt,g*rho**dt,scale
    def key22(self,j,c):
        if not raw(c):return None,0.
        k,u=self.lookup(c)
        if k is None or k<self.orig:return None,0.
        return (j if self.mode22=='fixed' else k-self.orig),u
    def score(self,j,w,c):
        if not hasattr(self,'mode22'):return super().score(j,w,c)
        k,u=self.key22(j,c)
        if k is None:return super().score(j,w,c)
        q,f,z=p.Agent.score(self,j,w,c[0])
        a,b,g,scale=self.latent22(k)
        wgt=x.sigmoid(a) if self.mode22=='ewma' else a if self.mode22=='single' else a+x.sigmoid(g)*(b-a)
        return clf(x.sigmoid(scale*u),wgt),f,z
    def observe(self,d,y,learn):
        if hasattr(self,'mode22'):
            k,u=self.key22(d[0],d[-1])
            if k is not None:
                a,b,g,scale=self.latent22(k);ll=x.sigmoid(scale*u*(2*y-1))
                if self.mode22=='ewma':
                    out=[self.clock22,a+scale*u*(2*y-1),.5,0.]
                elif self.mode22=='single':
                    la=clf(ll,a);out=[self.clock22,min(1-1e-12,max(1e-12,ll*a/la)),.5,0.]
                else:
                    la=clf(ll,a);lb=clf(ll,b);out=[self.clock22,min(1-1e-12,max(1e-12,ll*a/la)),min(1-1e-12,max(1e-12,ll*b/lb)),g+math.log(lb/la)]
                self.trace22[k]=out
            self.clock22+=1
        return super().observe(d,y,False)
def learn(i,cut,seed):
    a=base(i,21,Agent);origin=a.state();assert origin==base(i,20,Agent).state()
    a.reset();rows=[];positions=[]
    for t,(c,y,r) in enumerate(zip(*stream22(i,seed+i,128,'train'))):
        # No reset at synthetic, hidden boundaries.
        if cut and t in (99,1509,3030):a=Agent.restore(json.loads(dumps(a.state())))
        d=a.decision(c,r)[0];j=d[0];k,u=a.lookup(c[j]);b=y[j]
        if k is not None and k>=a.orig:
            rows.append((t,k-a.orig,u,b));positions.append((t,j,u,b))
        a.observe(d,b,False);a.total+=1
    assert len(rows)==len(positions)
    nc=len(a.cells)-a.orig
    fitted={'grow':fitgrid(rows,nc,'grow'),'fixed':fitgrid(positions,2,'fixed'),
            'single':fitgrid(rows,nc,'single'),'ewma':fitgrid(rows,nc,'ewma')}
    a.reset();out={}
    for k,(w,loss,n) in fitted.items():
        b=Agent.restore(a.state());b.mode22=k;b.fit22=w;b.params=a.params+len(w)
        b.loss22=loss;b.selected22=len(rows);b.grid22=n;b.reset();out[k]=b.state()
    bank=read_state(BASE/'T19'/f'bank{8701+i}.json.gz')
    for k in ['parent','local','pool']:
        b=Agent.restore(origin if k=='parent' else bank[k]);b.reset();out[k]=b.state()
    return out
def train(i,cut=False):return learn(i,cut,TRAIN_SEED)
def measures(z):
    v=z[:,2].reshape(-1,32)
    return [float(v.mean()),float(v[:,:8].mean()),float(v[:,8:16].mean()),float(v[:,16:].mean()),float(z[:,3].mean())]
def test_seed(d,i,seed,n=48,checks=True):
    a=Agent.restore(d);a.reset();before=dumps(a.state());out={}
    for k,s in enumerate(conditions):
        data=stream22(i,seed+i+50*k,n,s)
        L=32 if s!='long' else len(data[0])
        z=roll(a,data,L)
        assert (z[:,6].reshape(-1,16).sum(1)==1).all()
        if checks and s in ('one','long'):
            R=roll(a,data,L,1)
            assert np.array_equal(R[:,1:],z[:,1:]) and (z[:,0]+R[:,0]==1).all()
            yy=deepcopy(data[1])
            for j,b in zip(z[:,0],yy):b[1-int(j)]^=1
            assert np.array_equal(z,roll(a,(data[0],yy,data[2]),L))
        out[s]=measures(z)
        if s=='noise':
            out['noise_conf']=float(abs(z[:,1]-.5).mean())
    a.reset();assert before==dumps(a.state())
    if checks:
        data=stream22(i,seed+i+440,8,'long');n0=len(data[0]);z=roll(a,data,n0)
        b=Agent.restore(d);b.reset()
        for t,(c,y,r) in enumerate(zip(*data)):
            if t==137:b=Agent.restore(json.loads(dumps(b.state())))
            v,_,e=b.decision(c,r)
            assert list(z[t])==b.observe(v,y[v[0]],False)+[int(e)]
        a.reset()
    return dict(old=old(a,i),n=len(a.cells),params=d['params'],**out)
def test(d,i):return test_seed(d,i,BLIND_SEED)
def decide(r):
    m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,:4,0].mean(1)
    dif={k:(m['grow']-z)[:,:4,0].mean(1) for k,z in m.items()}
    strongest=max(['fixed','single','ewma'],key=lambda k:float(m[k][:,:4,0].mean()))
    best=dif[strongest]
    names=['parent_plus2','parent_7of8','strongest_plus2','strongest_7of8','flip_plus2','new_each','legacy_each','long_plus1','long_7of8','lead_no_loss','old_exact']
    checks=[g.mean()>=.02,(g>0).sum()>=7,best.mean()>=.02,(best>0).sum()>=7,v[:,3,0].mean()>=.02,
        v[:,:4,0].mean(0).min()>=-.01,min(v[:,0,0].mean(),v[:,4:7,0].mean(0).min())>=-.005,
        v[:,7,0].mean()>=.01,(v[:,7,0]>0).sum()>=7,v[0,:,0].mean()>=0,checkold(r)]
    return dict(accept=all(checks),checks=list(map(bool,checks)),gates=dict(zip(names,map(bool,checks))),
        summary=s,strongest=strongest,differences={k:[float(q.mean()),int((q>0).sum())] for k,q in dif.items()},
        noise_conf={k:float(np.mean([d['arms'][k]['metrics']['noise_conf'] for d in r])) for k in m})
def one(i):return h.worker(i,globals())
def dev(i):
    b=learn(i,True,92052001)
    return {k:test_seed(d,i,92052501,32,False) for k,d in b.items()},{k:d.get('fit22',[]) for k,d in b.items()},b['grow']['selected22']
if __name__=='__main__':
    if '--dev' in sys.argv:
        with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(dev,range(8)))
        (P/'engine_dev.json').write_text(dumps(r))
        for k in r[0][0]:
            z=np.array([[d[0][k][s][0] for s in conditions] for d in r])
            print(k,np.round(z.mean(0)*100,3),np.round(z[:,:4].mean()*100,3))
        print('fitted', [d[1] for d in r])
    else:
        assert PLAN and hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest()==PLAN
        h.run(globals())
