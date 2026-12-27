"""Ad ezberi denetimi. 279 skaler, önceki merkezle aynı okuma ve kayıp.
Parametre hesabı • 9 + 3 x (9 x 9 + 9) = 279. Simgelerin rolünü ağa vermeyiz.
"""
import numpy as np
from merkez import I,R,D,S,soft,dsoft,DT

def start(seed):
    g=np.random.default_rng(seed)
    return dict(F=g.normal(0,.025,(3,3)),A=g.normal(0,.02,(3,9,9)),
                bias=g.normal(0,.05,(3,9)))

def pairs(stream,q):
    # Akış içindeki bütün bitişik gözlemler. Olay sınırları bilinmiyor.
    same=(stream[:,:,None]==q[:,None,:]).astype(DT)
    return (same[:,:-1].transpose(0,2,1)@same[:,1:]).reshape(len(q),9)

def forward(p,stream,query,target=None,condition='normal'):
    b=len(query)
    X=I[np.lib.stride_tricks.sliding_window_view(stream,3,axis=1)]
    Q=I[query]*(query>=0)[:,:,None]
    F=soft(p['F'])
    K,L,V=np.einsum('ij,bnjd->ibnd',F,X)
    flat=pairs(stream,query)
    if condition!='normal':
        if target is not None:raise ValueError()
        if condition=='no_control':flat=flat*0
        elif condition=='rotate':
            flat=pairs(stream,np.roll(query,1,axis=1))
        elif condition=='misbind':V=np.roll(V,V.shape[1]//2,axis=1)
        else:raise ValueError()
    h=np.zeros((b,D),DT)
    cache=[]
    for t in range(R):
        a=flat@p['A'][t]+p['bias'][t]
        mix=soft(a[:,:-1].reshape(b,2,S+1))
        gate=1/(1+np.exp(-a[:,-1:]))
        mem=np.concatenate([Q,h[:,None,:]],axis=1)
        u,v=np.swapaxes(mix@mem,0,1)
        x=np.einsum('bnd,bd->bn',K,u)
        y=np.einsum('bnd,bd->bn',L,v)
        w=x*y
        m=np.einsum('bn,bnd->bd',w,V)
        raw=(1-gate)*h+gate*m
        scale=np.sqrt((raw**2).sum(-1,keepdims=True)+.0004)
        nxt=raw/scale
        if target is not None:
            cache.append((mix,gate,mem,h,u,v,x,y,w,m,scale,nxt))
        h=nxt
    scores=10*h
    if target is None:return scores
    pr=soft(scores)
    loss=-np.log(pr[np.arange(b),target]).mean()
    pr[np.arange(b),target]-=1
    dh=pr*(10/b)
    grad={k:np.zeros_like(v) for k,v in p.items()}
    dK,dL,dV=[np.zeros_like(V) for _ in range(3)]
    for t in reversed(range(R)):
        mix,gate,mem,old,u,v,x,y,w,m,scale,nxt=cache[t]
        dr=(dh-(dh*nxt).sum(-1,keepdims=True)*nxt)/scale
        dg=(dr*(m-old)).sum(-1,keepdims=True)*gate*(1-gate)
        dm=dr*gate
        dh=dr*(1-gate)
        dw=np.einsum('bd,bnd->bn',dm,V)
        dV+=w[:,:,None]*dm[:,None,:]
        dx=dw*y
        dy=dw*x
        dK+=dx[:,:,None]*u[:,None,:]
        dL+=dy[:,:,None]*v[:,None,:]
        dUV=np.stack([np.einsum('bn,bnd->bd',dx,K),np.einsum('bn,bnd->bd',dy,L)],axis=1)
        dh+=np.einsum('bi,bid->bd',mix[:,:,-1],dUV)
        da=dsoft(mix,dUV@mem.transpose(0,2,1)).reshape(b,-1)
        da=np.concatenate([da,dg],axis=1)
        grad['A'][t]=flat.T@da
        grad['bias'][t]=da.sum(0)
    grad['F']=dsoft(F,np.einsum('ibnd,bnjd->ij',np.stack([dK,dL,dV]),X))
    return loss,grad
