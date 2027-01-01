"""Port B. Reference recurrent cell and readout. M14-C, width 88."""
import numpy as np
import avul
def init(seed):
    p={k:v for k,v in avul.init(seed).items() if k.split('_')[0] not in ('a','k','w')}
    p['r']=p['r'][:,:88].copy()
    p['r_b']=p['r_b'][:88].copy()
    p['o']=p['o'][:88].copy()
    return p
def forward(p,x,train,read):
    n=len(x)
    flat=x.reshape(-1,5)
    def dense(k,v):return v@p[k]+p[k+'_b']
    e,de=avul.act(dense('e',flat))
    h=dense('h',e)
    hist=[];state=None
    for t in range(12):
        r,state,ctx=read(h.reshape(n,9,40),state,t)
        hn=np.tanh(h)
        u=np.concatenate([hn,r.reshape(-1,16)],axis=1)
        z,dz=avul.act(dense('u',u))
        h=h+dense('v',z)
        if train:hist.append((ctx,hn,u,z,dz))
    last=h.reshape(n,9,40)[:,-1].copy()
    out,do=avul.act(dense('r',last))
    return dense('o',out),((flat,e,de,hist,last,out,do) if train else None)
def backward(p,cache,dy,back):
    flat,e,de,hist,last,out,do=cache
    g={k:np.zeros_like(v) for k,v in p.items()}
    def dl(k,x,d):
        g[k]+=x.T@d
        g[k+'_b']+=d.sum(0)
        return d@p[k].T
    dh=np.zeros((len(dy),9,40),dtype=dy.dtype)
    dh[:,-1]=dl('r',last,dl('o',out,dy)*do)
    dh=dh.reshape(-1,40)
    ds=None
    for ctx,hn,u,z,dz in hist[::-1]:
        du=dl('u',u,dl('v',z,dh)*dz)
        dh_mem,ds=back(ctx,du[:,40:].reshape(-1,9,16),ds)
        dh+=du[:,:40]*(1.-hn*hn)+dh_mem.reshape(-1,40)
    dl('e',flat,dl('h',e,dh)*de)
    return g
