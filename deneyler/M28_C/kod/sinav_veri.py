"""M28-C. Ağırlık kilidinden sonraki dış sınav. Hedefler yalnız sayım içindir."""
from pathlib import Path
import runpy
import numpy as np
K=Path(__file__).resolve().parent
hedef=runpy.run_path(str(K/'uzman/10.py'))['hedef']
SIRA=('4+2','2+0','2+7','8+1','0+14','14+0','4+2 karşıt geçmiş','destek öncesi','ters öncesi','destek sonrası','ters sonrası')
def i8(x):
    assert int(x.min())>=-128 and int(x.max())<=127
    return x.astype('i1')
def dunya(ad,n=256,kok=280102):
    r=np.random.default_rng([kok,'AB'.index(ad)])
    sat=np.arange(n)
    def sir(k):return np.argsort(r.uniform(size=(n,k)),1)
    def hareket(b):
        yon=np.array([10,0] if ad=='A' else [6,8])
        c=r.integers(2,size=(*b,1))
        return yon[(c+np.array([0,1]))%2]*r.choice([-1,1],size=(*b,2))
    def temel():
        if ad=='A':return r.integers(-32,33,(n,14,2))
        t=np.pi*2*(r.uniform(size=(n,1))+np.arange(14)/14)
        return np.rint(np.stack([np.sin(t),np.cos(t)],2)*r.uniform(16,36,(n,1,2))).astype(int)
    tercih=r.choice([-1,1],(n,3))
    tur=(sir(8)%3+r.integers(3,size=(n,1)))%3
    eski=[]
    for j in range(8):
        har=hareket((n,7))
        indeks=sir(14)
        d=har[sat[:,None],indeks%7]
        tanik=np.where(indeks>=7,1,-1)
        e=np.zeros((n,3,14,2),int)
        e[sat,tur[:,j]]=tanik[...,None]*d+r.integers(-1,2,size=d.shape)
        sonuc=tanik==tercih[sat,tur[:,j],None]
        eski.append(np.concatenate([d[:,None],e,(d*sonuc[...,None])[:,None]],1))
    kayit=np.stack(eski,1)
    h=i8(kayit.reshape(n,8,5,28))
    ht=h.copy()
    ht[:,:,4]=h[:,:,0].astype(int)-h[:,:,4]
    assert np.array_equal(h[:,:,:4],ht[:,:,:4])
    def es(v):
        c=v[:,:,4].astype(int).reshape(n,8,14,2)
        return np.sort(c[...,0]*100+c[...,1],-1)
    assert np.array_equal(es(h),es(ht))
    xs=[];acts=[]
    for kur,koru in [(4,2),(2,0),(2,7),(8,1),(0,14),(14,0),(7,7)]:
        loc=sir(14)
        t=np.where(loc<koru,1,-1)
        d=hareket((n,14))*(loc<koru+kur)[...,None]
        b=temel()
        zayif=sir(14)<7
        z=r.integers(3,size=(n,14))
        uyum=np.repeat(t[:,None],3,axis=1)
        uyum[sat[:,None],z,np.arange(14)]*=np.where(zayif,-1,1)
        e=d[:,None]*(uyum*tercih[:,:,None])[...,None]+r.integers(-1,2,(n,3,14,2))
        xs.append(i8(np.concatenate([b[:,None],(b+d)[:,None],e],1).reshape(n,5,28)))
        acts.append(np.where(loc<koru+kur,np.where(t>0,1,2),0))
    k=r.integers(3,size=(n,14))
    ek=np.zeros((n,3,14,2),int)
    ek[sat[:,None],k,np.arange(14)]=2*d*(t*tercih[sat[:,None],k])[...,None]+r.integers(-1,2,d.shape)
    f=i8(np.stack([ek,-ek],1).reshape(n,2,3,28))
    x=np.stack(xs[:6]+[xs[0],xs[-1],xs[-1]],1)
    ters=np.where(acts[0]==0,0,3-acts[0])
    a=i8(np.stack(acts[:6]+[ters,acts[-1],acts[-1],acts[-1],np.where(zayif,3-acts[-1],acts[-1])],1))
    assert np.array_equal(x[:,0],x[:,6]) and np.array_equal(x[:,7],x[:,8])
    d=(x[:,:,1].astype(int)-x[:,:,0]).reshape(n,9,14,2)
    d=np.concatenate([d,d[:,7:]],1)
    y=hedef(d.reshape(n*11,14,2),a.reshape(n*11,14)).reshape(n,11,14,2)
    assert np.all((a[:,:9]>0)==(np.linalg.norm(d[:,:9],axis=-1)>0))
    return dict(x=x,f=f,h=h,ht=ht,a=a,d=i8(d),y=y,perm=sir(14))
