"""Stable external API: see reader.py (A) and reason.py (B)."""
import numpy as np
import peer as reader,core as reason
def split(p):
    return [{k[2:]:v for k,v in p.items() if k.startswith(q)} for q in ('A_','B_')]
def join(a,b):
    return {'A_'+k:v for k,v in a.items()}|{'B_'+k:v for k,v in b.items()}
def init(seed):return join(reader.init(seed),reason.init(seed))
def forward(p,x,train=False,shared=False,replace=None):
    a,b=split(p)
    def read(h,state,t):return reader.read(a,x,h,state,t,train,shared,replace)
    return reason.forward(b,x,train,read)
def backward(p,cache,dy):
    a,b=split(p)
    ga={k:np.zeros_like(v) for k,v in a.items()}
    def back(ctx,dr,ds):
        dh,ds,g=reader.backward(a,ctx,dr,ds)
        for k,v in g.items(): ga[k]+=v
        return dh,ds
    gb=reason.backward(b,cache,dy,back)
    return join(ga,gb)
