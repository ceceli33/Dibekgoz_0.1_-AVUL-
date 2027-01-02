"""Eğitim, sıfırdan veya T99'dan tekrar. Sınav modülleri içe aktarılmaz."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
from pathlib import Path
import hashlib,json,time,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from motor.ag import recall,values
from egitim_veri import stream
root=Path(__file__).resolve().parent
seeds=(111,222,333)
def digest(v):return hashlib.sha256(v).hexdigest()
def check(file):
    for l in (root/file).read_text().splitlines():
        a,k=l.split()
        if digest((root/k).read_bytes())!=a: raise ValueError(k)
def init(seed):
    rng=np.random.default_rng([2501,seed])
    def wt(a,b):return rng.normal(size=(a,b))/np.sqrt(a)
    p=dict(W=wt(7,16),b=np.zeros(16),V=wt(16,1),scale=np.array([1.]),bias=np.zeros(1),gain=np.array([2.]),
        A=wt(52,40),c=np.zeros(40),B=wt(40,20),e=np.zeros(20),C=wt(20,2),g=np.zeros(2))
    return (p,)+tuple({k:np.zeros_like(v) for k,v in p.items()} for _ in range(2))
def base(p,h,x,o,target,label):
    q,y,cache=recall(p,h,x,o,True)
    a,u,t,match,z=cache
    b=len(x);I=np.arange(b);J=np.arange(2)
    loss=-np.log(q[I,target]).mean()-np.log(y[I[:,None],J,label]).mean()
    # Ortak olay logitine hem kayıt hem sonuç kaybı geri yayılır.
    dy=y.copy();dy[I[:,None],J,label]-=1;dy/=(b*2)
    dq=(dy[:,None]*z).sum((2,3))*p['gain']
    ds=q*(dq-(dq*q).sum(1,keepdims=True))+q/b
    ds[I,target]-=1/b
    dz=dy[:,None]*q[:,:,None,None]*p['gain']*(1-z*z)
    d=(ds[:,:,None,None]*p['V'][:,0])*(1-u*u)
    G=dict(W=a.reshape(-1,7).T@d.reshape(-1,16),b=d.sum((0,1,2)),
        V=(u*ds[:,:,None,None]).sum((0,1,2))[:,None],
        gain=np.array([(dy[:,None]*q[:,:,None,None]*z).sum()]),
        scale=np.array([(dz*match).sum()]),bias=np.array([dz.sum()]))
    return loss,G,q,y,cache
def control(p,h,q,y,cache,goal,R):
    # Geri çağırma temsili üzerinde durdurulmuş türevle değer öğrenimi.
    v,(a,j,k)=values(p,h,q,y,cache,goal,True)
    diff=v-R;b=len(q)
    dr=2*diff/b;grad=np.zeros((b,3,2))
    grad[:,:,0]=dr[:,:3];grad[:,:,1]=dr[:,3,None]/3
    grad=grad.reshape(-1,2)
    G=dict(C=k.reshape(-1,20).T@grad,g=grad.sum(0))
    grad=(grad@p['C'].T)*(1-k.reshape(-1,20)**2)
    G.update(B=j.reshape(-1,40).T@grad,e=grad.sum(0))
    grad=(grad@p['B'].T)*(1-j.reshape(-1,40)**2)
    G.update(A=a.reshape(-1,52).T@grad,c=grad.sum(0))
    return (diff**2).sum()/b,G
def loss(p,data):
    h,x,o,goal,target,label,true=data
    first,G,q,y,c=base(p,h,x,o,target,label)
    b=len(x);I=np.arange(b);J=np.arange(2)
    def risk(y):
        return (((1-y[I[:,None],J,label])**2)*goal[:,:2]).sum(1)
    R=np.zeros((b,4))
    for i in range(3):
        xx=x.copy();xx[:,i]=true[:,i]
        R[:,i]=risk(y)-risk(recall(p,h,xx,o)[1])-goal[:,2]
    second,v=control(p,h,q,y,c,goal,R)
    G.update(v)
    return [float(first),float(second)],G
def update(state,j,data):
    p,m,v=state;L,G=loss(p,data)
    eta=(.00035+.004*(.5+.5*np.cos(np.pi*j/2000)))*np.sqrt(1-.999**j)/(1-.9**j)
    for k in p:
        m[k]*=.9;m[k]+=.1*G[k];v[k]*=.999;v[k]+=.001*G[k]**2
        p[k]-=eta*m[k]/(np.sqrt(v[k])+1e-8)
    if not np.isfinite(L).all():raise ArithmeticError(j)
    return L
def train(t,state):
    sh=hashlib.sha256();cost=[]
    for k in range(20):
        data=stream(t,k)
        for a in data:sh.update(a.tobytes())
        cost.append(update(state,(t-1)*20+k+1,data))
    return state,sh.hexdigest(),np.mean(cost,0).round(10).tolist()
def flatten(st):
    return {f'{s}_{j}_{k}':v for s,net in st.items() for j,part in enumerate(net) for k,v in part.items()}
def recover(f):
    with np.load(f,allow_pickle=False) as a:return {s:tuple({k:a[f'{s}_{i}_{k}'] for k in init(s)[0]} for i in range(3)) for s in seeds}
def run(out,resume=None):
    check('KILIT.sha256');check('BASLANGIC.sha256')
    out.mkdir(exist_ok=False);first=1
    prev=digest((root/'KABUL.md').read_bytes())
    st={s:init(s) for s in seeds}
    if resume is not None:
        first=100;st=recover(resume/'t99.npz')
        prev=json.loads((resume/'turlar.jsonl').read_text().splitlines()[98])['ozet']
    with ProcessPoolExecutor(3) as pool,(out/'turlar.jsonl').open('x') as log:
        start=time.perf_counter()
        for t in range(first,101):
            jobs={s:pool.submit(train,t,st[s]) for s in seeds}
            ids=set();cost={}
            for s in seeds:
                st[s],key,cost[s]=jobs[s].result();ids.add(key)
            assert len(ids)==1
            cp=flatten(st)
            rec=dict(t=t,once=prev,veri=ids.pop(),kayip={str(k):a for k,a in cost.items()},
              durum=digest(b''.join(cp[k].tobytes() for k in sorted(cp))))
            prev=rec['ozet']=digest(json.dumps(rec,sort_keys=True).encode())
            log.write(json.dumps(rec)+'\n');log.flush()
            if t in (1,20,40,60,80,99,100):np.savez(out/f't{t}.npz',**cp)
            if t==1 or t%10==0:print(t,round(time.perf_counter()-start,2),cost[111],flush=True)
        for s in seeds:np.savez(out/f'C{s}.npz',**st[s][0])
    check('BASLANGIC.sha256')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
