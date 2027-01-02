"""M24-C. Ortam, makinenin bir sonraki eylemini bilmez."""
import numpy as np
from itertools import product
def draw(r,n):
    z=r.standard_normal((n,28))
    return np.rint(z*120/np.linalg.norm(z,axis=-1,keepdims=True)).astype('i1')
def axes(r,b):
    # Ortogonal üç farklı simge. Sütun işaretleri de kurayla değişir.
    q=np.linalg.qr(r.normal(size=(b,28,3)),mode='reduced')[0].transpose(0,2,1)
    return np.rint(q*110*r.choice([-1,1],size=(b,3,1))).astype('i1')
def goal(keys,utility):
    return np.rint(np.einsum('bij,bi->bj',keys.astype('d'),np.asarray(utility,dtype='d'))*.62).clip(-127,127).astype('i1')
cube=np.array(list(product(range(2),repeat=3)))
def kind(t,k):return (3,0,1,2,4,0,1,2,3,4)[k] if k<10 else (t-1)//20
def stream(t,k,b=64):
    r=np.random.default_rng([240110,t,k]);g=kind(t,k)
    n=int(r.choice([8,8,8,16,16,12]))
    z=draw(r,b*20).reshape(b,5,4,28)
    idx=np.arange(b);fields=np.arange(2);channels=np.arange(3)
    # 0 bağımsız iki sonuç, 1-3 tek değişkenin farklı sayıda tanığı, 4 sabit, 5 değişen ilişki
    probs=[[.62,.12,.08,.06,.09,.03],[.34,.20,.15,.14,.12,.05],[.53,.08,.09,.13,.07,.10],
           [.08,.09,.09,.30,.35,.09],[.58,.13,.09,.08,.05,.07]][g]
    typ=r.choice(6,b,p=probs)
    if t==1 and k==0:typ[:]=4
    u=cube[np.concatenate([r.permuted(np.tile(np.arange(8),(b,1)),axis=1) for _ in range(2)],axis=1)[:,:n]].copy()
    varied=r.random(b)<.26
    u[varied]=r.integers(2,size=(varied.sum(),n,3))
    q=r.integers(2,size=(b,3))
    for j in (2,3):
        m=typ==j;u[m,:,:j]=u[m,:,:1];q[m,:j]=q[m,:1]
    constant=typ==4
    q[constant]=0;u[constant]=0
    # Zamanla yalnız ortam da değişebilir.
    span=r.integers(0,n+1,size=b)
    change=constant&(r.random(b)<.5)
    u[change,:,2]=(np.arange(n)[None,:]>=n-span[change,None])
    q[change,2]=1
    old=u[:,:,:2].copy();y=q[:,:2].copy()
    shared=(typ>0)&(typ<5)
    old[shared,:,1]=old[shared,:,0];y[shared,1]=y[shared,0]
    # Geçmişin ilk kısmında başka bir bağıntı
    shift=(typ==5)[:,None]&(np.arange(n)<r.integers(1,n,size=(b,1)))
    old=np.where(shift[:,:,None],old[:,:,::-1],old)
    flip=r.integers(2,size=(b,2));old^=flip[:,None,:];y^=flip
    orient=r.integers(2,size=(b,3))
    u^=orient[:,None];q^=orient
    true=q.copy()
    # Daha önce görülmemiş gerçek bir işaret de olabilir. Aynı kaynaktan
    # gelen bağlı ipuçlarında bu değişim ortaktır.
    valid=r.random((b,3))<(.28 if g!=3 else .13)
    for j in (2,3):valid[typ==j,:j]=valid[typ==j,:1]
    valid[constant]=False
    true[valid]=2
    x=true.copy()
    # Arıza herhangi bir kanalı etkileyebilir, temiz yeni simgeden ayırt edilemez.
    pos=r.integers(3,size=b)
    damaged=r.random(b)<.62
    mask=damaged[:,None]&(channels==pos[:,None])
    multi=(r.random(b)<.26)&((typ==0)|(typ==5))
    mask[multi,:2]=True
    replacement=np.where(r.random((b,3))<.60,3,1-q)
    x[mask]=replacement[mask]
    perm=r.permuted(np.tile(channels,(b,1)),axis=1)
    if t==1 and k==0:
        perm[:]=channels;u[:]=0;true[:]=0;x[:]=0
        x[21:42,2]=3;x[42:,0]=3
    h=np.empty((b,n,5,28),'i1')
    h[:,:,:3]=np.take_along_axis(z[idx[:,None,None],channels,u],perm[:,None,:,None],axis=2)
    h[:,:,3:]=z[idx[:,None,None],3+fields,old]
    def signals(a):return np.take_along_axis(z[idx[:,None],channels,a],perm[:,:,None],axis=1)
    w=np.zeros((b,3));w[idx,r.integers(2,size=b)]=1
    mix=r.random(b)<(.55 if g==4 else .25)
    w[mix,:2]=.5
    soft=r.random(b)<.12
    w[soft,0]=r.uniform(.05,.95,soft.sum());w[soft,1]=1-w[soft,0]
    high=r.random(b)<(.4 if g==1 else .08)
    w[:,2]=np.where(high,r.uniform(.3,1.35,b),r.uniform(.025,.15,b))
    keys=axes(r,b)
    return h,signals(x),z[:,3:,:2].copy(),keys,goal(keys,w),signals(true),y,w
