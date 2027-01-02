"""Eğitim ortamı. Görev ve arıza kodları ağın girdileri arasında yok."""
import numpy as np
def draw(r,n):
    x=r.standard_normal((n,28))
    return np.rint(x*120/np.linalg.norm(x,axis=1,keepdims=True)).astype(np.int8)
def kind(t,k):
    # Her ders iki karma grup, sıradaki ders on ek grup.
    return [1,0,2,3,4,0,1,2,3,4][k] if k<10 else (t-1)//20
def stream(t,k,b=48):
    g=kind(t,k);r=np.random.default_rng([220196,t,k]);i=np.arange(b);C=np.arange(3)
    n=int(r.choice([8,10,12,14,16]));T=np.arange(n+1)
    codes=draw(r,b*20).reshape(b,5,4,28)
    field=r.integers(2,size=b)
    opts=codes[i,3+field,:2].copy()
    u=r.integers(2,size=(b,n+1,3))
    y=u[:,:,0].copy();alt=u[:,:,1].copy()
    if g==0:
        rel=r.integers(1,4,b)
        u=np.where((C[None,None,:]<rel[:,None,None]),y[:,:,None],u)
    elif g==1:
        y[:]=y[:,:1];alt[:]=alt[:,:1];u[:]=0
        count=r.integers(0,n+1,b)
        u[:,:,2]=T[None,:]>=n-count[:,None]
        if t==1 and k==0:u[:]=0
    elif g==2:
        # İlk ilişki, tek aykırılık veya kalıcı yeni ilişki.
        d=r.integers(0,10,b);span=r.integers(3,(n//2)+2,b)
        changed=(T[None,:]>=n-span[:,None])&(d[:,None]>=4)
        changed[(d>=2)&(d<4),n-1]=True
        y=np.where(changed,u[:,:,1],u[:,:,0])
        alt=u[:,:,2].copy()
    elif g==3:
        # Çeşitli iki sonuç alanı. Kanal kimlikleri her örnekte karışır.
        same=r.random(b)<.33
        u[same,:,2]=y[same]
    else:
        # Yeni bileşimler için bağımsız örnekler. Sınavın dengeli parite dizileri kullanılmaz.
        hide=r.random(b)<.34
        u[hide,:,2]=3
        if k%2==1:
            outside=r.random(b)<.5
            u[outside,-1,2]=2
    flip=r.integers(2,size=(b,1,3))
    u=np.where(u<2,u^flip,u)
    actual=u[:,n].copy()
    if g!=1:
        fresh=r.random(b)<.15
        actual[fresh,2]=2
    first=actual.copy()
    fault=r.random(b)<[.64,.39,.12,.35,.26][g]
    pos=r.integers(0,3,b)
    # En sık bilgi taşıyan kanalda da kalabalık, tanıdık ters okumalar oluşur.
    if g in [0,3,4]:pos=np.where(r.random(b)<.46,0,pos)
    if g==1:pos=np.where(r.random(b)<.7,2,pos)
    wrong=np.where((r.random(b)<(.85 if g==1 else .42))&(actual[i,pos]<2),2,1-(actual[i,pos]%2))
    first[i,pos]=np.where(fault&(actual[i,pos]!=3),wrong,actual[i,pos])
    if t==1 and k==0:
        first[:]=actual
        first[b//3:2*b//3,2]=2
        first[2*b//3:,0]=2
    perm=r.permuted(np.tile(C,(b,1)),axis=1)
    if t==1 and k==0:perm[:]=C
    first=np.take_along_axis(first,perm,1)
    actual=np.take_along_axis(actual,perm,1)
    u=np.take_along_axis(u,perm[:,None],2)
    h=np.empty((b,n,5,28),'i1')
    h[:,:,:3]=codes[i[:,None,None],C,u[:,:n]]
    h[:,:,:3][u[:,:n]==3]=0
    h[i,:,3+field]=codes[i[:,None],(3+field)[:,None],y[:,:n]]
    h[i,:,4-field]=codes[i[:,None],(4-field)[:,None],alt[:,:n]]
    old=(first[:,None,:]==u[:,:n]).any(1)&(first!=3)
    if g==4 and k%3==1:
        extra=draw(r,b*18*5).reshape(b,18,5,28)
        h=np.concatenate((h,extra),1)
    x=codes[i[:,None],C,first].copy();x[first==3]=0
    true=codes[i[:,None],C,actual].copy();true[actual==3]=0
    if k%4==3:
        noise=r.normal(0,1.6,x.shape)
        x=np.clip(x+np.rint(noise),-127,127).astype('i1');x[first==3]=0
        true=np.where((first==actual)[...,None],x,true)
    return tuple(a.copy() for a in (h,x,opts,field,y[:,n],old,true,first!=actual))
