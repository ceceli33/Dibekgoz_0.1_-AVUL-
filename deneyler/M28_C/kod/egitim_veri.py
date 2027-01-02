"""Yalnız eğitim verisi ve denetimli hedefler. Motor burayı içe aktarmaz."""
import numpy as np
AD=16
BOY=48
def sakla(x):
    if x.min()<-128 or x.max()>127:raise ValueError('Kayıp dönüşüm')
    return x.astype('i1')
def yon(r,n,k):
    return np.array([[10,0],[0,-10],[0,10],[-10,0]])[r.integers(4,size=(n,k))]
def kar(r,n,k):
    return r.permuted(np.broadcast_to(np.arange(k),(n,k)),axis=1)
def gecmis(r,s):
    n=len(s)
    grup=kar(r,n,8)%3
    grup=(grup+r.integers(3,size=(n,1)))%3
    ar=np.arange(n*8)
    ind=kar(r,n*8,14)
    d=yon(r,n*8,7)[ar[:,None],ind%7]
    u=np.where(ind<7,1,-1)
    e=np.zeros((n*8,3,14,2),int)
    e[ar,grup.ravel()]=d*u[...,None]+r.integers(-1,2,size=d.shape)
    t=s[np.arange(n)[:,None],grup].reshape(-1,1)
    z=d*(u==t)[...,None]
    return sakla(np.concatenate((d[:,None],e,z[:,None]),1).reshape(n,8,5,28))
def uret(tur,adim,n=BOY):
    r=np.random.default_rng([280101,tur,adim])
    s=r.choice([-1,1],(n,3))
    h=gecmis(r,s)
    adet=r.choice([1,3,4,5,7,8,10,11,12,13,14],(n,1))
    ind=kar(r,n,14)
    etkin=ind<adet
    d=yon(r,n,14)*etkin[...,None]
    puan=np.where(ind<r.integers(adet+1),1,-1)
    tek=r.integers(0,4,(n,1,14))
    isaret=puan[:,None]*np.where(np.arange(3)[None,:,None]==tek,-1,1)
    e=d[:,None]*(isaret*s[:,:,None])[...,None]+r.integers(-1,2,(n,3,14,2))
    b=r.integers(-32,33,d.shape)
    x=sakla(np.concatenate((b[:,None],(b+d)[:,None],e),1).reshape(n,5,28))
    j=r.integers(3,size=(n,14))
    m=r.choice([-2,2],size=(n,14))
    f=np.zeros_like(e)
    f[np.arange(n)[:,None],j,np.arange(14)]=d*(m*s[np.arange(n)[:,None],j])[...,None]+r.integers(-1,2,d.shape)
    skor=isaret.sum(1)
    a=np.where(etkin[:,None],np.where(np.stack([skor,skor+m],1)>0,1,2),0)
    koru=(a==1)[...,None]
    o=(koru*d[:,None]).sum(2,keepdims=True)/np.maximum(1,koru.sum(2,keepdims=True))
    y=koru*d[:,None]+(a==2)[...,None]*o
    return (h,x,sakla(f.reshape(n,3,28))),(a,y)
