"""T21: causally observed sign evidence, learned shared/local hypothesis mixture."""
from t19 import *
import t19 as pr19
from scipy.optimize import minimize
import hashlib
P=BASE/'T21'
# Main seeds are deliberately provided by independent leader before blind run.
TRAIN_SEED=92010001
BLIND_SEED=92020001
PLAN='52d3e2048e718cc3ca8f4840d5391deddcd9f50339197a8e454996f07c67140b'
conditions=['new','reverse','one','clean','move','noise','flip']
def sp(z):
    return max(0.,z)+math.log1p(math.exp(-abs(z)))
def lmix(a,b):
    return max(a,b)+math.log1p(math.exp(-abs(a-b)))
def mlog(e,logprior):
    return -sp(logprior)+sp(logprior+e)
def mixture(E,k,prior,logrho,mode):
    """Posterior probability of sign retained for source k. E are log LRs."""
    loc=x.sigmoid(prior+E[k])
    if mode=='bayes_local':return loc
    pooled=x.sigmoid(prior+sum(E))
    if mode=='bayes_pool':return pooled
    share=x.sigmoid(logrho+mlog(sum(E),prior)-sum(mlog(z,prior) for z in E))
    return loc+share*(pooled-loc)
class Agent(pr19.Agent):
    def reset(self):
        super().reset()
        if hasattr(self,'mode21'):self.side21=[[],[]]
    def score(self,j,w,c):
        if not hasattr(self,'mode21') or not raw(c):return super().score(j,w,c)
        k,u=self.lookup(c)
        if k is None or k<self.orig:return super().score(j,w,c)
        q,f,z=p.Agent.score(self,j,w,c[0])
        if self.mode21=='simple':
            # Competitor only: fixed sign of current local majority, default old direction.
            return x.sigmoid(u if sum(self.hist16[k])>=0 else -u),f,z
        prior,logrho,scale=self.fit21
        if self.mode21=='fixed':
            E=[scale*sum(h) for h in self.side21]
            kk=j
        else:
            E=[scale*abs(logit(cell))*sum(h) for cell,h in zip(self.cells[self.orig:],self.hist16[self.orig:])]
            kk=k-self.orig
        d=mixture(E,kk,prior,logrho,self.mode21)
        return (1-d)+(2*d-1)*x.sigmoid(scale*u),f,z
    def observe(self,d,y,learn):
        if hasattr(self,'mode21') and raw(d[-1]):
            k,u=self.lookup(d[-1])
            if k is not None and k>=self.orig:
                hs=self.side21[d[0]];hs.append(u*(2*y-1));del hs[:-24]
        return super().observe(d,y,False)
def stream(i,seed,n,kind):
    if kind in ('clean','move'):return worlds(i,seed,n,kind)
    data=extra(i,seed,n,.50 if kind=='noise' else .06)
    rng=np.random.default_rng(seed+38451)
    for t,(c,y) in enumerate(zip(*data[:2])):
        if t%32==0:
            if kind=='train':
                common=bool(rng.integers(2));f=int(rng.integers(2))
                flips=[f,f if common else int(rng.integers(2))]
            else:
                f=int(rng.integers(2));flips=[1,1] if kind=='reverse' else [f,1-f] if kind=='one' else [0,0]
            period=int(rng.choice([2,4,5,7,11]))
            change=int(rng.integers(9,24))
        for j,(b,k) in enumerate(c):
            m=flips[j]
            if kind=='flip' and t%32>=change:m^=1
            c[j]=(b^m,k)
        if t%32//period%2:c.reverse();y.reverse()
    return data
def calibrate(rows,n,ncells,mode="mixture"):
    E=np.zeros((n,ncells));signed=[]
    for ep,k,u,y in rows:
        v=u*(2*y-1);E[ep,k]+=v;signed.append(v)
    signed=np.asarray(signed)
    # Joint likelihood of all actually selected observations, relative to phase='reverse'.
    # An unobserved cell contributes a multiplicative factor of one.
    def loss(a):
        pi,rho,scale=a
        ll0=-np.logaddexp(0.,scale*signed).sum()
        llp=np.logaddexp(0.,pi+scale*E)-np.logaddexp(0.,pi)
        llshare=np.logaddexp(0.,pi+scale*E.sum(1))-np.logaddexp(0.,pi)
        ll=llp.sum(1) if mode=="local" else llshare if mode=="pool" else np.logaddexp(-np.logaddexp(0.,rho)+llp.sum(1),-np.logaddexp(0.,-rho)+llshare)
        return float(-(ll0+ll.sum())/max(1,len(rows)) + .0003*(pi*pi+rho*rho+(scale-1)**2))
    ans=minimize(loss,[0.,0.,1.],method='L-BFGS-B',bounds=[(-3,3),(-4,4),(.25,2.5)],
                 options={'maxiter':100,'ftol':1e-12})
    assert np.isfinite(ans.fun)
    return list(map(float,ans.x)),float(ans.fun),len(rows)
def learn(i,cut,seed):
    a=base(i,20,Agent);origin=a.state();a.reset()
    rows=[];positions=[]
    for t,(c,y,r) in enumerate(zip(*stream(i,seed+i,128,'train'))):
        a=start(a,cut,t)
        d=a.decision(c,r)[0];j=d[0];k,u=a.lookup(c[j]);b=y[j]
        if k is not None and k>=a.orig:
            rows.append((t//32,k-a.orig,u,b));positions.append((t//32,j,u,b))
        a.observe(d,b,False);a.total+=1
    assert len(rows)==len(positions)
    # Fit controls independently, exactly same selected observations.
    nc=len(a.cells)-a.orig
    fitted={'grow':calibrate(rows,128,nc),'fixed':calibrate(positions,128,2),
            'bayes_local':calibrate(rows,128,nc,"local"),'bayes_pool':calibrate(rows,128,nc,"pool"),'simple':([0.,0.,1.],0.,len(rows))}
    a.reset()
    out={};bank=read_state(BASE/'T19'/f'bank{8701+i}.json.gz')
    assert origin==bank['grow']
    for k in ['grow','bayes_local','bayes_pool','fixed','simple']:
        w,loss,n=fitted[k]
        b=Agent.restore(a.state());b.mode21=k;b.fit21=w;b.params=a.params+{'grow':3,'fixed':3,'bayes_local':2,'bayes_pool':2,'simple':0}[k];b.loss21=loss;b.selected21=n;b.reset();out[k]=b.state()
    # Existing arms use the real original structure and historical learned coefficients.
    for k in ['parent','local','pool']:
        b=Agent.restore(origin if k=='parent' else bank[k]);b.reset();out[k]=b.state()
    return out
def train(i,cut=False):return learn(i,cut,TRAIN_SEED)
def test_seed(d,i,seed,n=48,checks=True):
    a=Agent.restore(d);a.reset();before=dumps(a.state())
    out={s:probe(a,stream(i,seed+i+50*k,n,s),32,checks and s=='one') for k,s in enumerate(conditions)}
    a.reset();assert before==dumps(a.state())
    if checks:
        # Exact restart with a live partially observed room (no reset at restart).
        data=stream(i,seed+i+350,8,'flip');z=roll(a,data)
        b=Agent.restore(d);b.reset()
        for t,(c,y,r) in enumerate(zip(*data)):
            if t%32==0:b.reset()
            if t==137:b=Agent.restore(json.loads(dumps(b.state())))
            v,_,e=b.decision(c,r)
            assert list(z[t])==b.observe(v,y[v[0]],False)+[int(e)]
        a.reset()
    return dict(old=old(a,i),n=len(a.cells),params=d['params'],**out)
def test(d,i):return test_seed(d,i,BLIND_SEED)
def decide(r):
    m,s=summary(r,conditions);v=m['grow']-m['parent'];g=v[:,:3,0].mean(1)
    d={k:(m['grow']-z)[:,:3,0].mean(1) for k,z in m.items()}
    rivals=['fixed','bayes_local','bayes_pool','simple']
    strongest=max(rivals,key=lambda k:float(m[k][:,:3,0].mean()))
    best=d[strongest]
    early=v[:,:3,1].mean(1)
    names=['parent_plus2','parent_7of8','strongest_plus2','strongest_7of8','early_plus2','new_each','legacy_each','flip','lead_no_loss','old_exact']
    checks=[g.mean()>=.02,(g>0).sum()>=7,best.mean()>=.02,(best>0).sum()>=7,early.mean()>=.02,v[:,:3,0].mean(0).min()>=-.01,
      v[:,3:6,0].mean(0).min()>=-.005,v[:,6,0].mean()>=-.01,v[0,:,0].mean()>=0,checkold(r)]
    return dict(accept=all(checks),checks=list(map(bool,checks)),gates=dict(zip(names,map(bool,checks))),summary=s,strongest=strongest,early_pp=float(100*early.mean()),
      differences={k:[float(q.mean()),int((q>0).sum())] for k,q in d.items()})
def one(i):return h.worker(i,globals())
def dev(i):
    b=learn(i,True,92002001)
    return {k:test_seed(d,i,92002501,32,False) for k,d in b.items()},b['grow']['fit21'],b['grow']['selected21']
if __name__=='__main__':
    if '--dev' in sys.argv:
        with x.ProcessPoolExecutor(4) as pool:r=list(pool.map(dev,range(8)))
        (P/'engine_dev.json').write_text(dumps(r))
        for k in r[0][0]:
            z=np.array([[d[0][k][s][0] for s in conditions] for d in r])
            print(k,np.round(z.mean(0)*100,3),np.round(z[:,:3].mean()*100,3))
        print('fitted [logprior, logrho, scale]',np.mean([d[1] for d in r],axis=0))
    else:
        assert PLAN and hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest()==PLAN
        h.run(globals())
