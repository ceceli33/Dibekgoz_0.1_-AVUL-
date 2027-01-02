import os
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np,json,sys,hashlib
from pathlib import Path
from motor.ag import features,forward
from sahne import stream
root=Path(__file__).resolve().parent
seeds=(111,222,333)
def digest(src):return hashlib.sha256(src).hexdigest()
def check(f):
    for row in (root/f).read_text().splitlines():
        h,k=row.split()
        if digest((root/k).read_bytes())!=h:raise ValueError(k)
def init(s):
    r=np.random.default_rng(s)
    def w(n,m):return (r.normal(size=(n,m))*np.sqrt(2/(n+m))).astype('f')
    p=dict(W=w(6,12),b=np.zeros(12,'f'),U=w(25,24),c=np.zeros(24,'f'),V=w(48,32),
           d=np.zeros(32,'f'),L=w(32,24),j=np.zeros(24,'f'),O=w(24,4),e=np.zeros(4,'f'))
    return p,{k:np.zeros_like(v) for k,v in p.items()},{k:np.zeros_like(v) for k,v in p.items()}
def loss(p,inp,y,known,reward,arm="C"):
    prob,seen,val,(a,h,n,norm,diff,u,j,m,q,l,rt)=forward(p,inp,True,arm)
    b=len(prob)
    label=np.eye(2,dtype=prob.dtype)[y]
    dv=val-reward
    ll=-np.log(prob[np.arange(b),y]).mean()
    rec=-np.log(np.where(known,seen,1-seen)).mean()
    value=ll+.4*rec+(dv*dv).sum()/b
    dx=np.zeros((b,3,2,4),prob.dtype)
    dx[...,0]=(prob-label)[:,None,:]/(3*b)
    dx[...,1]=(seen-known.astype(prob.dtype))[:,:,None]*(.4/(6*b))
    dx[...,2]=dv[:,:3,None]/b;dx[...,3]=dv[:,3,None,None]/(3*b)
    d=dx.reshape(-1,4)
    G=dict(O=l.T@d,e=d.sum(0))
    d=(d@p['O'].T)*(1-l*l)
    G.update(L=q.T@d,j=d.sum(0))
    d=(d@p['L'].T)*(1-q*q)
    G.update(V=m.T@d,d=d.sum(0))
    ds,dt=np.split((d@p['V'].T).reshape(b,3,2,-1),2,axis=-1)
    dj=(ds+dt.mean(1,keepdims=True)).reshape(j.shape)*(1-j*j)
    G.update(U=u.T@dj,c=dj.sum(0))
    du=(dj@p['U'].T).reshape(b,3,2,-1)
    dr,dd=np.split(du[...,:-1],2,axis=3)
    dr=dr.sum(2);dd=dd[:,:,0]-dd[:,:,1]
    if rt is None:
        dh=norm*(dr[:,None]+diff[:,:,None,None]*dd[:,None])
    else:
        prev,pd,g=rt;t=h.reshape(b,n,3,-1)
        dh=np.empty_like(t)
        for i in range(n-1,-1,-1):
            delta=diff[:,i,None,None]
            dg=dr*(t[:,i]-prev[:,i])+dd*(delta*t[:,i]-pd[:,i])
            dh[:,i]=g[:,i]*(dr+delta*dd)+.5*dg[...,::-1]
            dr=dr*(1-g[:,i]);dd=dd*(1-g[:,i])
    dh=dh.reshape(h.shape)*(1-h*h)
    G.update(W=a.T@dh,b=dh.sum(0))
    return float(value),G,float((prob.argmax(1)==y).mean())
def step(state,i,f,y,g,v,arm):
    p,m,u=state
    l,G,acc=loss(p,f,y,g,v,arm)
    lr=.003*np.sqrt(1-.999**i)/(1-.9**i)
    for k,d in G.items():
        m[k]*=.9;m[k]+=.1*d;u[k]*=.999;u[k]+=.001*d*d
        p[k]-=lr*m[k]/(np.sqrt(u[k])+1e-8)
    if not np.isfinite(l):raise ArithmeticError('eğitim')
    return l,acc
from concurrent.futures import ProcessPoolExecutor
from time import process_time,perf_counter
from sahne import kind
names=[a+str(s) for a in 'CSV' for s in seeds]
def checkpoint(states):
    return {f'{s}_{i}_{k}':v for s,st in states.items() for i,row in enumerate(st) for k,v in row.items()}
def recover(path):
    with np.load(path,allow_pickle=False) as obj:
        return {s:tuple({k:obj[f'{s}_{i}_{k}'] for k in init(111)[0]} for i in range(3)) for s in names}
def train_one(name,state,t):
    start=process_time();hcode=hashlib.sha256();costs=[]
    arm=name[0]
    for k in range(20):
        h,x,c,f,y,g,actual,bad=stream(t,k)
        for ar in (h,x,c,f,y,g,actual,bad):hcode.update(ar.tobytes())
        inp=features(h,x,c,f)
        # Bir simge değişebilir. O simge okunursa karşılaştırma actual ile aynıdır.
        before=forward(state[0],inp,arm=arm)[0].argmax(1)==y
        after=forward(state[0],features(h,actual,c,f),arm=arm)[0].argmax(1)==y
        benefit=after.astype('f')-before.astype('f')
        value=np.column_stack([.5*bad.astype('f')*(1+benefit[:,None])-.20,np.zeros(len(y),'f')])
        costs.append(step(state,(t-1)*20+k+1,inp,y,g,value,arm))
    return state,hcode.hexdigest(),np.mean(costs,0).round(8).tolist(),process_time()-start
def one(states,t,prev,pool):
    tasks={s:pool.submit(train_one,s,states[s],t) for s in names}
    codes=set();costs={};elapsed={}
    for s,fut in tasks.items():
        states[s],data,costs[s],elapsed[s]=fut.result();codes.add(data)
    assert len(codes)==1
    cp=checkpoint(states)
    body=dict(t=t,ders=[kind(t,k) for k in range(20)],once=prev,veri=codes.pop(),olcum=costs,
       durum=digest(b''.join(cp[k].tobytes() for k in sorted(cp))))
    body['ozet']=digest(json.dumps(body,sort_keys=True).encode())
    return body,elapsed
def run(out):
    check('KILIT.sha256');check('BASLANGIC.sha256')
    out.mkdir(exist_ok=False);prev=digest((root/'KABUL.md').read_bytes())
    states={name:init(int(name[1:])) for name in names}
    tot={s:0. for s in names};wall=perf_counter()
    with ProcessPoolExecutor(9) as pool,(out/'turlar.jsonl').open('x') as fp:
        for t in range(1,101):
            b,elapsed=one(states,t,prev,pool);prev=b['ozet']
            for s in names:
                tot[s]+=elapsed[s]
                if tot[s]>600:raise TimeoutError(s)
            np.savez(out/'yaz.npz',**checkpoint(states));(out/'yaz.npz').replace(out/'son.npz')
            if t in (1,20,40,60,80,99):(out/f't{t}.npz').write_bytes((out/'son.npz').read_bytes())
            fp.write(json.dumps(b)+'\n');fp.flush()
            if t==1 or t%10==0:print(t,round(perf_counter()-wall,2),b['olcum']['C111'],b['olcum']['V111'],flush=True)
    for s in names:np.savez(out/f'{s}.npz',**states[s][0])
    for seed in seeds:assert (out/f'C{seed}.npz').read_bytes()==(out/f'S{seed}.npz').read_bytes()
    check('BASLANGIC.sha256')
    print('cpu',json.dumps(tot,sort_keys=True))
if __name__=='__main__':run(Path(sys.argv[1]))
