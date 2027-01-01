"""M11. A small shared-weight network with task-local associative memory.
Only dense maps, generic activations, residual connections and latent memory writes.
The training API takes 8 context rows and one unlabelled query per batch item.
"""
import numpy as np
ROUNDS=3
def init(seed):
    rng=np.random.default_rng(seed)
    p={}
    for name,n,d,gain in [('a',3,64,1.5),('k',64,16,1.15),('e',5,64,1.4),('h',64,40,1.),('w',40,16,.90),('u',56,88,1.),('v',88,40,.60),('r',40,92,1.),('o',92,1,.65)]:
        p[name]=(rng.standard_normal((n,d))*(gain/np.sqrt(n))).astype('f')
        p[name+'_b']=np.zeros(d,'f')
    return p

def act(x):
    # SiLU via a bounded sigmoid
    s=np.tanh(.5*x)*.5+.5
    return x*s, s*(1+x*(1.-s))
def forward(p,x,train=False):
    n=x.shape[0]
    flat=x.reshape(-1,5)
    def dense(v,k):return v@p[k]+p[k+'_b']
    a,da=act(dense(flat[:,:3],'a'))
    key=np.tanh(dense(a,'k')).reshape(n,9,16)
    e,de=act(dense(flat,'e'))
    h=dense(e,'h')
    history=[]
    for _ in range(ROUNDS):
        norm=np.tanh(h)
        msg=dense(norm.reshape(n,9,-1)[:,:8].reshape(-1,40),'w').reshape(n,8,16)
        # A fresh 16 x 16 synaptic state. No access to any other task.
        mem=(key[:,:8].swapaxes(1,2)@msg)*.125
        read=(key@mem).reshape(-1,16)
        all_in=np.concatenate([norm,read],axis=1)
        z,dz=act(dense(all_in,'u'))
        h=h+dense(z,'v')
        if train:history.append((norm,msg,mem,all_in,z,dz))
    last=h.reshape(n,9,40)[:,-1].copy()
    out,do=act(dense(last,'r'))
    return dense(out,'o'),((flat,a,da,key,e,de,history,last,out,do) if train else None)

def backward(p,cache,dy):
    flat,a,da,key,e,de,history,last,out,do=cache
    n=len(dy)
    g={k:np.zeros_like(v) for k,v in p.items()}
    def dlin(k,x,d):
        g[k]+=x.T@d
        g[k+'_b']+=d.sum(axis=0)
        return d@p[k].T
    dh=np.zeros((n,9,40),dtype=dy.dtype)
    dh[:,-1]=dlin('r',last,dlin('o',out,dy)*do)
    dh=dh.reshape(-1,40)
    dk=np.zeros_like(key)
    for norm,msg,mem,all_in,z,dz in history[::-1]:
        d=dlin('u',all_in,dlin('v',z,dh)*dz)
        dn=d[:,:40]
        dr=d[:,40:].reshape(n,9,16)
        dk+=dr@mem.swapaxes(1,2)
        dm=(key.swapaxes(1,2)@dr)*.125
        dk[:,:8]+=msg@dm.swapaxes(1,2)
        dw=key[:,:8]@dm
        dn.reshape(n,9,40)[:,:8]+=dlin('w',norm.reshape(n,9,40)[:,:8].reshape(-1,40),dw.reshape(-1,16)).reshape(n,8,40)
        dh+=dn*(1.-norm*norm)
    dlin('e',flat,dlin('h',e,dh)*de)
    dlin('a',flat[:,:3],dlin('k',a,(dk*(1.-key*key)).reshape(-1,16))*da)
    return g
