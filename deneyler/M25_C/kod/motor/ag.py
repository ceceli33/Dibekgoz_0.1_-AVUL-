"""M25-C, tek skorlama ağı. Kayıtlar, ipuçları ve sonuçlar için paylaşılan ağırlıklar."""
from pathlib import Path
import numpy as np
from .bag import Net

def mm(x,w):
    return np.einsum('...d,dk->...k',x,w,optimize=False,order='C')
def prob(z):
    e=np.exp(z-z.max(-1,keepdims=True))
    return e/e.sum(-1,keepdims=True)

def feature(h,x):
    # Kısmi gözlemde sıfır konumu yok sayılır. Örnek veya kanal seçilmez.
    m=(x!=0)[:,None]
    v=x.astype('d')[:,None]/120
    a=h[:,:8,:3].astype('d')*m/120
    r=h[:,8:,:3].astype('d')/120
    dist=((a-v)**2).sum(-1)
    ab=(a*v).sum(-1)
    c=ab/np.sqrt((a*a).sum(-1)*(v*v).sum(-1)+1e-8)
    hist=((r[:,::2]-r[:,1::2])**2).sum(-1)
    f=np.empty(c.shape+(7,),'d')
    f[...,0]=c
    f[...,1]=dist
    f[...,2]=np.sqrt(dist)
    f[...,3]=m.mean(-1)
    f[...,4]=hist.mean(1)[:,None]
    f[...,5]=hist.std(1)[:,None]
    f[...,6]=((r[:,::2]*r[:,1::2]).sum(-1)).mean(1)[:,None]
    return f

def recall(p,h,x,o,trace=False):
    a=feature(h,x)
    u=np.tanh(mm(a,p['W'])+p['b'])
    t=mm(u,p['V'])[...,0]
    q=prob(t.sum(2))
    match=np.einsum('bnfd,bfkd->bnfk',h[:,:8,3:].astype('d')/120,o.astype('d')/120,optimize=False)
    # Öğrenilen benzerlik dönüşümü ve yumuşak olay dağılımı.
    z=np.tanh(match*p['scale']+p['bias'])
    logits=(q[:,:,None,None]*z).sum(1)*p['gain']
    y=prob(logits)
    if trace:return q,y,(a,u,t,match,z)
    return q,y

def values(p,h,q,y,cache,goal,trace=False):
    a,u,t,match,z=cache
    B=len(h)
    # Aday yer değiştirmesine duyarsız, tüm kanalları içeren özetler
    d=(z[...,0]-z[...,1])*.5
    mean=(d*q[:,:,None]).sum(1)
    da=d-mean[:,None]
    hist=h[:,:8,:3].astype('d')/120
    center=hist-hist.mean(1,keepdims=True)
    assoc=np.einsum('bncd,bnf->bcfd',center,d,optimize=False)/8
    post=np.einsum('bncd,bnf->bcfd',center,q[:,:,None]*da,optimize=False)
    w=goal[:,:2]
    def both(z):return (z*w[:,None]).sum(-1)
    def repeated(z):return np.broadcast_to(z[:,None],(B,3))
    fields=[both((assoc**2).sum(-1)),both((post**2).sum(-1)),
       repeated((np.abs(y[...,0]-y[...,1])*w).sum(1)),repeated((np.abs(mean)*w).sum(1)),
       repeated((q**2).sum(-1)),repeated(goal[:,2]),t.std(1)*.1,
       t.max(1)*.1,t.mean(1)*.1,(t*q[:,:,None]).sum(1)*.1]
    for i in (0,1,2):
        v=a[...,i]
        fields.extend([v.max(1),v.min(1),v.std(1),(v*q[:,:,None]).sum(1)])
    fields.extend(a[:,0,:,k] for k in range(3,7))
    local=np.stack(fields,axis=-1)
    glob=np.broadcast_to(local.mean(1,keepdims=True),local.shape)
    b=np.concatenate([local,glob],-1)
    j=np.tanh(mm(b,p['A'])+p['c'])
    k=np.tanh(mm(j,p['B'])+p['e'])
    l=mm(k,p['C'])+p['g']
    out=np.column_stack((l[...,0],l[...,1].mean(1)))
    if trace:return out,(b,j,k)
    return out

def forward(p,h,x,o,goal):
    q,y,cache=recall(p,h,x,o,True)
    v=values(p,h,q,y,cache,goal)
    return q,y,v,v.argmax(1)

class Motor:
    def __init__(self,weights=None,state=None):
        with np.load(weights or Path(__file__).with_name('agirlik.npz'),allow_pickle=False) as f:self.p=dict(f)
        self.mem=Net() if state is None else Net.load(state)
    def observe(self,row):
        self.mem.learn(row)
    def save(self,path):
        self.mem.save(path)
    def run(self,x,o,goal,measure):
        h=self.mem.rows()[None]
        if h.shape!=(1,16,5,28): raise ValueError('8 olay + 4 çift gerekli')
        for u,sh in ((x,(3,28)),(o,(2,2,28))):
            if u.dtype!=np.int8 or u.shape!=sh: raise ValueError('int8 boyutu')
        q,y,v,a=forward(self.p,h,x[None],o[None],np.asarray(goal,'d').reshape(1,3))
        act=int(a[0]);r=q;ans=y
        if act<3:
            fresh=measure(act)
            if fresh.dtype!=np.int8 or fresh.shape!=(28,):raise ValueError('tek ölçüm')
            xx=x.copy();xx[act]=fresh
            r,ans=recall(self.p,h,xx[None],o[None])
        return dict(before=q[0],first=y[0],values=v[0],action=act,after=r[0],answer=ans[0],
                    whole=h[0,r[0].argmax()].copy())
