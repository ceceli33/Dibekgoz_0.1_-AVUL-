"""M28-C. Denetimli eğitim ve otomatik tur kaydı."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import numpy as np
from pathlib import Path
import sys,time,json,hashlib
from motor.ag import ilk_ozellik,baglam,oku as ileri,izd,ac
from egitim_veri import uret,AD
ROOT=Path(__file__).resolve().parent
SEEDS=(111,222,333)
SAVE=(1,20,40,60,80,99,100)
def sha(data):return hashlib.sha256(data).hexdigest()
def check(file):
    for line in (ROOT/file).read_text().splitlines():
        h,name=line.split()
        if sha((ROOT/name).read_bytes())!=h:raise ValueError(name)
def init(seed):
    r=np.random.default_rng([2801,seed])
    def w(a,b):return r.normal(size=(a,b))/np.sqrt(a)
    p=dict(H=w(3,12),h=np.zeros(12),M=w(12,8),m=np.zeros(8),G=r.normal(0,.3,8),
           L=w(9,24),l=np.zeros(24),P=w(24,4),p=np.zeros(4),C=w(3,2))
    return (p,)+tuple({k:np.zeros_like(a) for k,a in p.items()} for _ in range(2))
def loss(p,data):
    (h,x,f),(act,yer)=data
    t,d,e=ilk_ozellik(h,x)
    a,c=baglam(p,t)
    ef=izd(ac(f),d)
    b=e@c
    dif=ef@c
    k=np.stack([b,b+dif*p['G']],1)
    g,l,v,prob,att,havuz,katsayi,y=ileri(p,d,k,True)
    # Öğretmen sadece eğitimde. Geometri kaybı tüm ağ boyunca türevlenir.
    ref=np.eye(3)[act]
    ok=(act==1).astype('d')
    tar=np.concatenate([ok,(ok.sum(-1)==0)[...,None]],-1)
    tar/=tar.sum(-1,keepdims=True)
    err=y-yer/10
    w=.20
    n=act.size
    la=-(ref*np.log(prob)).sum()/n
    ly=(err**2).sum()/n+w*(tar*(np.log(tar+1e-30)-np.log(att))).sum()/(n/14)
    G={}
    def back(x,q,W,B=None):
        G[W]=x.reshape(-1,x.shape[-1]).T@q.reshape(-1,q.shape[-1])
        if B is not None:G[B]=q.reshape(-1,q.shape[-1]).sum(0)
        return q@p[W].T
    dy=2*err/n
    dcfs=np.stack([(dy*d[:,None]).sum(-1),(dy*havuz[:,:,None]).sum(-1)],-1)
    dp=back(prob,dcfs,'C')
    dv=prob*(dp-(prob*dp).sum(-1,keepdims=True))+(prob-ref)/n
    dpool=(dy*katsayi[...,1:]).sum(2)
    dat=np.zeros_like(att)
    dat[:,:,:14]=dpool@d.transpose(0,2,1)
    ds=att*(dat-(att*dat).sum(-1,keepdims=True))+w*(att-tar)/(n/14)
    dl=back(l,np.concatenate([dv,ds[:,:,:14,None]],-1),'P','p')
    dk=back(g,dl*(1-l*l),'L','l')[...,1:]
    G['G']=(dk[:,1]*dif).sum((0,1))
    dc=e.transpose(0,2,1)@dk.sum(1)+ef.transpose(0,2,1)@(dk[:,1]*p['G'])
    da=back(a,dc*(1-c*c),'M','m')
    back(t,da*(1-a*a),'H','h')
    return np.array([la,ly]),G
def update(st,data,n):
    p,m,v=st
    l,g=loss(p,data)
    lr=.009*(1-.85*n/(AD*100))
    for k,a in p.items():
        m[k]*=.9;m[k]+=.1*g[k]
        v[k]*=.999;v[k]+=.001*g[k]**2
        a-=lr*(m[k]/(1-.9**n))/(np.sqrt(v[k]/(1-.999**n))+1e-8)
    return l

def yaz(f,st):
    np.savez(f,**{str(i)+k:a for i,d in enumerate(st) for k,a in d.items()})
def oku(f):
    with np.load(f,allow_pickle=False) as z:
        return tuple({k[1:]:z[k] for k in z if k[0]==str(i)} for i in range(3))
def run(dizin,devam=None):
    for f in ['KILIT.sha256','BASLANGIC.sha256']:check(f)
    dizin.mkdir(parents=True,exist_ok=False)
    if devam:
        states=[oku(devam/f'T99_{s}.npz') for s in SEEDS]
        prev=json.loads((devam/'turlar.jsonl').read_text().splitlines()[98])['ozet']
    else:
        states=[init(s) for s in SEEDS]
        prev=sha((ROOT/'BASLANGIC.sha256').read_bytes())
    start=time.monotonic()
    with (dizin/'turlar.jsonl').open('w') as log:
        for t in range(100 if devam else 1,101):
            scores=np.zeros((3,2))
            line=dict(tur=t,onceki=prev,kayit=[])
            for i in range(AD):
                data=uret(t,i)
                for j,st in enumerate(states):scores[j]+=update(st,data,(t-1)*AD+i+1)
            if not np.isfinite(scores).all():raise ArithmeticError(t)
            for s,st,score in zip(SEEDS,states,scores):
                if t in SAVE:yaz(dizin/f'T{t}_{s}.npz',st)
                if t==100:np.savez(dizin/f'C{s}.npz',**st[0])
                line['kayit'].append(dict(tur=t,tohum=s,kayip=(score/AD).round(12).tolist(),ozet=sha(b''.join(a.tobytes() for d in st for a in d.values()))))
            prev=sha(json.dumps(line,sort_keys=True).encode())
            print(json.dumps(dict(**line,ozet=prev),sort_keys=True),file=log,flush=True)
            if t%10==0 or t==1:print(t,round(time.monotonic()-start,2),(scores/AD).round(5).tolist(),flush=True)
    check('BASLANGIC.sha256')
if __name__=='__main__':run(Path(sys.argv[1]))
