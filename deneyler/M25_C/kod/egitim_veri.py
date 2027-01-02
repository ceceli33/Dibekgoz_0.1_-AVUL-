"""Sadece eğitim. 8 olay, 4 önce/sonra çifti, 3 işaret ve 2 sonuç."""
import numpy as np
from itertools import product
CUBE=np.array(list(product(range(2),repeat=3)))
def vec(r,*sh):
    x=r.normal(size=sh+(28,))
    return np.rint(x*120/np.linalg.norm(x,axis=-1,keepdims=True)).astype('i1')
def stream(t,k,b=64):
    r=np.random.default_rng([250110,t,k])
    I=np.arange(b);J=np.arange(3);F=np.arange(2)
    typ=([0,1,2,3,4,2,3,4,3,4]*2)[k]
    h=vec(r,b,16,5)
    h[:,9::2]=h[:,8::2]
    o=vec(r,b,2,2)
    label=r.integers(2,size=(b,8,2))
    target=r.integers(8,size=b)
    perm=r.permuted(np.tile(J,(b,1)),axis=1)
    def order(a):return np.take_along_axis(a,perm[:,:,None],axis=1)
    if typ in (3,4):
        bits=CUBE[r.permuted(np.tile(np.arange(8),(b,1)),axis=1)]
        h[:,:8,:3]=h[I[:,None,None],bits,J]
        label=bits[:,:,:2]^r.integers(2,size=(b,1,2))
    if typ==1:
        m=r.choice([2,4],size=b)
        h[:,:8,0]=h[I[:,None],np.arange(8)[None]//m[:,None]*m[:,None],0]
    if typ==2:
        h[:,1:8:2,2]=h[:,:8:2,2]
        near=h[:,:8:2,0]+r.normal(size=(b,4,28))*r.uniform(1,5,size=(b,1,1))
        h[:,1:8:2,0]=np.rint(near*120/np.linalg.norm(near,axis=-1,keepdims=True))
        bad=r.integers(2,size=b)
        wrong=np.broadcast_to(bad[:,None],(b,4)).copy()
        alter=r.random(b)<.5
        wrong[I[alter],r.integers(4,size=alter.sum())]^=1
        h[I[:,None],8+np.arange(4)*2,wrong]=vec(r,b,4)
    h[:,:8,3:]=o[I[:,None,None],F,label]
    true=h[I,target,:3].copy()
    x=true.copy()
    if typ==0:
        x[:,1:]=0
        mask=r.random((b,28))<r.uniform(.12,.56,size=(b,1))
        x[:,0][mask]=0
    elif typ==1:
        x[:,2]=0
        x[r.random(b)<.7,1]=0
    elif typ==2:
        x[I,bad]=h[I,target^1,bad]
    else:
        col=r.integers(3,size=b)
        drop=J[None]==col[:,None]
        if typ==4:
            drop=r.random((b,3))<r.uniform(0,1,size=(b,1))
        other=vec(r,b,3)
        other[r.random((b,3))<.32]=0
        x[drop]=other[drop]
    h[:,:,:3]=np.take_along_axis(h[:,:,:3],perm[:,None,:,None],axis=2)
    g=np.zeros((b,3))
    g[I,r.integers(2,size=b)]=1.
    blend=r.random(b)<.10;g[blend,:2]=.5
    g[:,2]=np.where(r.random(b)<.18,r.uniform(.4,1.25,b),r.uniform(.04,.14,b))
    return h,order(x),o,g,target,label[I,target],order(true)
