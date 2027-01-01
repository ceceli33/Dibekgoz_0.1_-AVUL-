"""CPU only. Launch one independent process per condition. No exam loader."""
import numpy as np,hashlib,time,math,sys,importlib,json
from pathlib import Path
from predict import encode
def clean(seed):
    with np.load('trainpool.npz',allow_pickle=False) as data:G,Z,g=(data[k] for k in ('grid','y','g'))
    pool=[np.flatnonzero(g==a) for a in range(4)]
    rng=np.random.default_rng(928000+seed)
    while True:
        rows=np.array([v for a in pool for v in rng.choice(a,16)])
        idx=rng.integers(len(G),size=(64,9))
        while True:
            bad=np.any(np.diff(np.sort(idx,axis=1),axis=1)==0,axis=1)
            if not bad.any():break
            idx[bad]=rng.integers(len(G),size=(bad.sum(),9))
        pts=G[idx]; y=Z[rows[:,None],idx]
        yield encode(np.concatenate([pts[:,:8],y[:,:8,None]],axis=-1),pts[:,8]),y[:,8:].astype('f')/12.
def samples(seed):
    noise=np.random.default_rng(8193000+seed)
    for x,y in clean(seed):
        rows=np.flatnonzero(noise.random(len(x))<.25)
        where=noise.integers(8,size=len(rows))
        shift=noise.choice([-1,1],size=len(rows))*noise.integers(3,16,size=len(rows))
        x[rows,where,3]=(np.rint(x[rows,where,3]*12).astype('i')+shift).astype('f')/12
        yield x,y
def train(name,seed,mode='runs',steps=4000):
    net=importlib.import_module(name)
    p=net.init(seed)
    assert sum(a.size for a in p.values())<=17377
    root=Path(mode)/(name+'_'+str(seed)); root.mkdir(parents=True,exist_ok=True)
    z={k:np.zeros_like(v) for k,v in p.items()};v={k:np.zeros_like(val) for k,val in p.items()}
    data=(clean if mode=='cleanruns' else samples)(seed)
    digest=hashlib.sha256()
    start=time.process_time()
    loss=0.;N=steps
    with (root/'steps.jsonl').open('w') as log:
        for t in range(1,N+1):
            x,y=next(data);digest.update(x.tobytes());digest.update(y.tobytes())
            a,cache=net.forward(p,x,True)
            delta=a-y;loss+=float(np.mean(delta**2))
            grads=net.backward(p,cache,delta*(2./64.))
            norm=math.sqrt(sum(float((u*u).sum()) for u in grads.values()))
            if not math.isfinite(norm):raise ValueError('diverged')
            clip=1./max(1.,norm)
            lr=.0015*min(1.,t/500)*(.08+.92*.5*(1+math.cos(math.pi*t/N)))
            rate=lr*math.sqrt(1-.999**t)/(1-.9**t)
            for k,w in p.items():
                d=grads[k]*clip
                z[k]*=.9;z[k]+=.1*d
                v[k]*=.999;v[k]+=.001*d*d
                w-=rate*z[k]/(np.sqrt(v[k])+1e-8*math.sqrt(1-.999**t))
            if t%200==0:
                cpu=time.process_time()-start
                row=dict(step=t,cpu_s=cpu,rmse=math.sqrt(loss/200)*12,sha256=digest.hexdigest())
                print(json.dumps(row),file=log,flush=True)
                if cpu<=30:np.savez(root/'at30.npz',**p)
                if t%2000==0:print(name,seed,t,round(cpu,2),round(row['rmse'],3),flush=True)
                loss=0.
    np.savez(root/'final.npz',**p)
if __name__=='__main__':train(sys.argv[1],int(sys.argv[2]),*sys.argv[3:])
