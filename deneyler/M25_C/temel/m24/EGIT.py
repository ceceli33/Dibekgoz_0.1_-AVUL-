import os
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json,hashlib,sys,time
import numpy as np
from motor.ag import trunk,encode,policy
from sahne import kind,stream
root=Path(__file__).resolve().parent
seeds=(111,222,333)
blocks=('A1','b1','A2','b2','A3','b3')
def digest(src):return hashlib.sha256(src).hexdigest()
def check(f):
    for row in (root/f).read_text().splitlines():
        h,k=row.split()
        if digest((root/k).read_bytes())!=h:raise ValueError(k)
def loss(p,z,keys,obj,returns):
    val,(a,x,y)=policy(p,z,keys,obj,True)
    b=len(z);res=val-returns
    dv=2*res/b
    grad=np.empty((b,6,2),val.dtype)
    grad[...,0]=dv[:,:6];grad[...,1]=dv[:,6,None]/6
    d=grad.reshape(-1,2)
    G=dict(A3=y.T@d,b3=d.sum(0))
    d=(d@p['A3'].T)*(1-y*y);G.update(A2=x.T@d,b2=d.sum(0))
    d=(d@p['A2'].T)*(1-x*x);G.update(A1=a.T@d,b1=d.sum(0))
    return float((res*res).sum()/b),G
def body(seed):
    with np.load(root/f'ref/V{seed}.npz',allow_pickle=False) as obj:return dict(obj)
def init(seed):
    r=np.random.default_rng([24001,seed])
    p={}
    for i,(n,d) in enumerate(((92,48),(48,24),(24,2)),1):
        p[f'A{i}']=(r.normal(size=(n,d))*np.sqrt(1/n)).astype('d')
        p[f'b{i}']=np.zeros(d,'d')
    return p,{k:np.zeros_like(v) for k,v in p.items()},{k:np.zeros_like(v) for k,v in p.items()}
def step(state,j,z,keys,obj,reward):
    p,m,v=state
    L,G=loss(p,z,keys,obj,reward)
    eta=(.00028+.0023*(.5+.5*np.cos(np.pi*j/2000)))*np.sqrt(1-.999**j)/(1-.9**j)
    for k in p:
        m[k]*=.9;m[k]+=.1*G[k];v[k]*=.999;v[k]+=.001*G[k]**2
        p[k]-=eta*m[k]/(v[k]**.5+1e-8)
    assert np.isfinite(L)
    return L
def make_reward(p,h,x,opts,good,y,w,first):
    out=np.zeros((len(x),7),'d')
    for j in range(3):
        q=x.copy();q[:,j]=good[:,j]
        final=trunk(p,h,q,opts)[0]
        gain=(final.argmax(-1)==y).astype('d')-(first.argmax(-1)==y).astype('d')
        out[:,[j,j+3]]=gain*w[:,:2]-w[:,2,None]
    bonus=np.any(x!=good,axis=2)
    c=out.copy()
    c[:,:6]+=.12*np.tile(bonus,(1,2))
    return c,out
def fit_seed(seed,states,t):
    p=body(seed);src=hashlib.sha256();pay=hashlib.sha256();losses=[]
    for k in range(20):
        inputs=stream(t,k)
        h,x,o,keys,obj,good,y,w=inputs
        for v in inputs:src.update(v.tobytes())
        first,z=encode(p,h,x,o)
        targets=make_reward(p,h,x,o,good,y,w,first)
        for reward in targets:pay.update(reward.tobytes())
        losses.append([step(states[a],(t-1)*20+k+1,z,keys,obj,reward) for a,reward in zip(('C','K'),targets)])
    return states,src.hexdigest(),pay.hexdigest(),np.mean(losses,0).round(9).tolist()
def checkpoint(states):
    return {f'{s}{a}_{i}_{k}':val for s,arms in states.items() for a,st in arms.items() for i,q in enumerate(st) for k,val in q.items()}
def recover(path):
    with np.load(path,allow_pickle=False) as fp:
        return {s:{a:tuple({k:fp[f'{s}{a}_{i}_{k}'] for k in blocks} for i in range(3)) for a in 'CK'} for s in seeds}
def one(states,t,prev,pool):
    tasks={s:pool.submit(fit_seed,s,states[s],t) for s in seeds}
    costs={};gains={};codes=set()
    for s in seeds:
        states[s],code,gains[str(s)],costs[str(s)]=tasks[s].result()
        codes.add(code)
    assert len(codes)==1
    cp=checkpoint(states)
    rec=dict(t=t,ders=[kind(t,k) for k in range(20)],once=prev,veri=codes.pop(),getiri=gains,kayip=costs,
             durum=digest(b''.join(cp[k].tobytes() for k in sorted(cp))))
    rec['ozet']=digest(json.dumps(rec,sort_keys=True).encode())
    return rec
def run(out):
    check('KILIT.sha256');check('BASLANGIC.sha256')
    out.mkdir(exist_ok=False);prev=digest((root/'KABUL.md').read_bytes())
    states={s:{a:init(s) for a in 'CK'} for s in seeds}
    started=time.perf_counter()
    with ProcessPoolExecutor(3) as pool,(out/'turlar.jsonl').open('x') as log:
        for t in range(1,101):
            rec=one(states,t,prev,pool);prev=rec['ozet']
            np.savez(out/'next.npz',**checkpoint(states));(out/'next.npz').replace(out/'son.npz')
            if t in (1,20,40,60,80,99):(out/f't{t}.npz').write_bytes((out/'son.npz').read_bytes())
            log.write(json.dumps(rec)+'\n');log.flush()
            if t%10==0 or t==1:print(t,round(time.perf_counter()-started,2),rec['kayip']['111'],flush=True)
    for s in seeds:
        for a in 'CK':np.savez(out/f'{a}{s}.npz',**body(s),**states[s][a][0])
    check('BASLANGIC.sha256')
if __name__=='__main__':run(Path(sys.argv[1]))
