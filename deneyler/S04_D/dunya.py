"""Geçişleri rastgele bir simülasyonun olay akışı. Öğrenciye yalnız
sayısal akış ile üç simge gider. Gelecek gözlem eğitim kaybında kullanılır."""
import numpy as np
A=4
TRAIN=np.array([(i,j) for i in range(A) for j in range(A) if i//2!=j//2])
HELD=np.array([(i,j) for i in range(A) for j in range(A) if i//2==j//2 and i!=j])
SYMBOLS=np.random.default_rng(149).permutation(36)
def worlds(g,b,n=6,fresh=False):
    pool=SYMBOLS[16:32] if fresh else SYMBOLS[:16]
    ids=pool[g.random((b,len(pool))).argsort(1)[:,:n]]
    graph=g.random((b,A,n)).argsort(2)
    return ids,graph

def observe(ids,graph,order):
    b,_,n=graph.shape
    x=np.stack([np.broadcast_to(ids[:,None,:],graph.shape),
                np.broadcast_to(SYMBOLS[32:36][None,:,None],graph.shape),
                ids[np.arange(b)[:,None,None],graph]],axis=-1)
    return x.reshape(b,-1,3)[np.arange(b)[:,None],order]


def question(ids,src,pair,place):
    b=len(src)
    result=np.empty((b,3),int)
    result[np.arange(b),place]=ids[np.arange(b),src]
    result[np.arange(3)[None,:]!=place[:,None]]=SYMBOLS[32+pair].ravel()
    return result

def move(graph,src,pair):
    at=src.copy()
    ix=np.arange(len(src))
    for slot in pair.T:
        at=graph[ix,slot,at]
    return at

def batch(g,b,n=6,fresh=False,pairs=TRAIN,reverse=False,short=0.):
    ids,w=worlds(g,b,n,fresh)
    seq=observe(ids,w,g.random((b,A*n)).argsort(1))
    src=g.integers(n,size=b)
    pair=pairs[g.integers(len(pairs),size=b)]
    q=question(ids,src,pair,g.integers(3,size=b))
    y=ids[np.arange(b),move(w,src,pair[:,::-1] if reverse else pair)]
    if short>0:
        loc=np.flatnonzero(g.random(b)<short)
        sels=pair[loc,:1]
        y[loc]=ids[loc,move(w[loc],src[loc],sels)]
        qi=np.column_stack([ids[loc,src[loc]],SYMBOLS[32+sels[:,0]],np.full(len(loc),-1)])
        q[loc]=np.take_along_axis(qi,g.random(qi.shape).argsort(1),1)
    return seq.reshape(b,-1),q,y
