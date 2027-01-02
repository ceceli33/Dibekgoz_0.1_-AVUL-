"""M24-C. Tek ortak ağ. Geçmiş, iki sonuç, üç ipucu."""
from pathlib import Path
import numpy as np
from .bag import Net

def mul(a,b):
    return np.einsum('...i,ij->...j',a,b,optimize=False,order='C')

def trunk(p,h,x,o):
    b,n=h.shape[:2]
    # İki alanın tamamı. Amaç veya seçilecek alana ilişkin bir argüman yok.
    f0=h[:,:,:3].astype('d')/120
    sim=np.einsum('bncd,bcd->bnc',f0,x.astype('d')/120)
    labels=h[:,:,3:].transpose(0,2,1,3).astype('d')/120
    target=np.einsum('bfnd,bfid->bfni',labels,o.astype('d')/120,optimize=False,order='C')
    delta=target[...,0]-target[...,1]
    mask=np.any(x!=0,axis=2).astype('d')
    f=np.empty((b,2,n,3,6),'d')
    f[...,0]=sim[:,None];f[...,1]=np.any(f0!=0,axis=-1)[:,None]
    f[...,2]=mask[:,None,None]
    f[...,3]=np.arange(n-1,-1,-1,dtype='d')[None,None,:,None]/8
    f[...,4]=abs(delta)[...,None];f[...,5]=target.sum(3)[...,None]
    t=np.tanh(mul(f.reshape(-1,6),p['W'])+p['b']).reshape(b,2,n,3,12)
    g=(t[...,::-1]+1)*.5
    r=np.zeros((b,2,3,12),'d');d=np.zeros_like(r)
    for i in range(n):
        r=r+g[:,:,i]*(t[:,:,i]-r)
        d=d+g[:,:,i]*(delta[:,:,i,None,None]*t[:,:,i]-d)
    u=np.concatenate([r,d,np.broadcast_to(mask[:,None,:,None],(b,2,3,1))],3)
    pair=np.stack([u,u],3);pair[:,:,:,1,12:24]*=-1
    j=np.tanh(mul(pair.reshape(-1,25),p['U'])+p['c']).reshape(b,2,3,2,24)
    m=np.concatenate((j,np.broadcast_to(j.mean(2,keepdims=True),j.shape)),4)
    q=np.tanh(mul(m.reshape(-1,48),p['V'])+p['d'])
    last=np.tanh(mul(q,p['L'])+p['j'])
    out=(mul(last,p['O'])+p['e']).reshape(b,2,3,2,4)
    cls=out[...,0].mean(2)
    pr=np.exp(cls-cls.max(2,keepdims=True));pr/=pr.sum(2,keepdims=True)
    y=last.reshape(b,2,3,2,24)

    return pr,(sim,delta,y,out,d)

def encode(p,h,x,o):
    # Sürekli iç çarpımlar. Yalnız sorgu ve yaşanmış olaylar.
    pr,(sim,delta,y,out,d)=trunk(p,h,x,o)
    b,n=h.shape[:2]
    def local(v):return np.broadcast_to(v[:,None,:],(b,2,3))
    def field(v):return np.broadcast_to(v[:,:,None],(b,2,3))
    if n:
        history=h[:,:,:3].astype('d')/120
        centered=history-history.mean(1,keepdims=True)
        lab=delta-delta.mean(2,keepdims=True)
        cov=np.einsum('bncd,bfn->bfcd',centered,lab,optimize=False)/n
        strength=np.sqrt((cov*cov).sum(-1))
        response=np.einsum('bfcd,bcd->bfc',cov,x.astype('d')/120-history.mean(1),optimize=False)
        align=response*response.mean(2,keepdims=True)
        disp=(centered**2).sum(-1).mean(1)
        features=[local(v) for v in (sim.max(1),sim.min(1),sim.mean(1),sim.std(1),sim[:,-1],disp)]
        features+=[field(delta.std(2)),strength,abs(response),align,abs(response.mean(2,keepdims=True)).repeat(3,axis=2)]
    else:features=[np.zeros((b,2,3))]*11
    features += [field(abs(pr[:,:,0]-pr[:,:,1])),out[...,1].mean(3)*.1,
                 out[...,2].mean(3),out[...,3].mean(3)]
    raw=np.stack(features,-1)
    context=np.broadcast_to(raw.mean(2,keepdims=True),raw.shape)
    # Aday ve konum değişimlerine simetrik temsil
    z=np.concatenate([raw,context,y.mean(3)*.25,abs(y[:,:,:,0]-y[:,:,:,1])*.25,abs(d)*.25],axis=3)
    return pr,z

def policy(p,z,keys,obj,trace=False):
    coords=np.einsum('bfd,bd->bf',keys.astype('d'),obj.astype('d'),optimize=False)/(110.*110.*.62)
    shape=z.shape[:3]
    a=np.concatenate([z,np.broadcast_to(coords[:,:2,None,None],shape+(1,)),
        np.broadcast_to(coords[:,2,None,None,None],shape+(1,))],axis=3).reshape(-1,92)
    x=np.tanh(mul(a,p['A1'])+p['b1'])
    y=np.tanh(mul(x,p['A2'])+p['b2'])
    out=(mul(y,p['A3'])+p['b3']).reshape(len(z),6,2)
    val=np.column_stack([out[...,0],out[...,1].mean(1)])
    if trace:return val,(a,x,y)
    return val,val.argmax(1)

def batch(p,h,x,o,keys,obj):
    pr,z=encode(p,h,x,o)
    value,a=policy(p,z,keys,obj)
    return pr,value,a

class Motor:
    def __init__(self,weights=None,state=None):
        with np.load(weights or Path(__file__).with_name('agirlik.npz'),allow_pickle=False) as f:self.p=dict(f)
        self.mem=Net() if state is None else Net.load(state)
    def observe(self,ev):self.mem.learn(ev)
    def save(self,path):self.mem.save(path)
    def inspect(self,x,opts,keys,objective):
        for v,sh in zip((x,opts,keys,objective),((3,28),(2,2,28),(3,28),(28,))):
            if v.shape!=sh or v.dtype!=np.int8:raise ValueError('int8 biçimi geçersiz')
        prob,value,a=batch(self.p,self.mem.rows()[None],x[None],opts[None],keys[None],objective[None])
        return prob[0],value[0],int(a[0])
    def run(self,x,opts,keys,objective,measure):
        y,v,a=self.inspect(x,opts,keys,objective)
        if a==6:return y,a,y.copy()
        z=x.copy();new=measure(a%3)
        if new.shape!=(28,) or new.dtype!=np.int8:raise ValueError('tek işaret gerekli')
        z[a%3]=new
        return y,a,self.inspect(z,opts,keys,objective)[0]
