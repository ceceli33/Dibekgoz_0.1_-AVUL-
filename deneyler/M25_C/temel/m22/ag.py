"""M22-C. Bütün kanallar ve iki aday aynı ağırlıklarla işlenir."""
from pathlib import Path
import numpy as np
from .bag import Net

def features(hist,x,options,field):
    # B,N,5,28. Geçmişin ilk üç kanalı gözlem, son ikisi yaşanan sonuç.
    b,n=hist.shape[:2]
    v=hist[:,:,:3].astype('f')/120
    mask=np.any(x!=0,axis=-1).astype('f')
    y=hist[np.arange(b),:,3+np.asarray(field)].astype('f')/120
    signal=np.einsum('bncd,bcd->bnc',v,x.astype('f')/120)
    label=y@(options.astype('f')/120).swapaxes(1,2)
    diff=label[:,:,0]-label[:,:,1]
    f=np.empty((b,n,3,6),'f')
    f[...,0]=signal
    f[...,1]=np.any(v!=0,axis=-1)
    f[...,2]=mask[:,None]
    f[...,3]=np.arange(n-1,-1,-1,dtype='f')[None,:,None]/8
    f[...,4]=abs(diff)[:,:,None]
    f[...,5]=label.sum(2)[:,:,None]
    return f,diff,mask

def forward(p,inp,trace=False,arm='C'):
    f,diff,mask=inp
    b,n,c=f.shape[:3]
    a=f.reshape(-1,6)
    h=np.tanh(a@p['W']+p['b'])
    # Even/odd features under candidate swap. No winner or filtering here.
    t=h.reshape(b,n,3,p['W'].shape[1])
    norm=np.float32(max(n,1)**-.5)
    rec_trace=None
    if arm=='V':
        # Sorudan ve zamanlı geçmişten ortak ağırlıklarla, olay sırasına göre.
        # Kapı için aynı W'nin ters sütun sırası kullanılır.
        g=(t[...,::-1]+1)*.5
        r=np.zeros((b,3,t.shape[-1]),t.dtype); d=np.zeros_like(r)
        if trace:prev=np.empty_like(t);pd=np.empty_like(t)
        for i in range(n):
            if trace:prev[:,i]=r;pd[:,i]=d
            r=r+g[:,i]*(t[:,i]-r)
            d=d+g[:,i]*(diff[:,i,None,None]*t[:,i]-d)
        if trace:rec_trace=(prev,pd,g)
    else:
        r=t.sum(1)*norm
        d=np.einsum('bn,bnck->bck',diff,t)*norm
    u=np.stack((np.concatenate([r,d,mask[...,None]],2),
                np.concatenate([r,-d,mask[...,None]],2)),2)
    u=u.reshape(b*6,-1)
    j=np.tanh(u@p['U']+p['c'])
    k=j.reshape(b,3,2,-1)
    m=np.concatenate((k,np.broadcast_to(k.mean(1,keepdims=True),k.shape)),3).reshape(b*6,-1)
    q=np.tanh(m@p['V']+p['d'])
    l=np.tanh(q@p['L']+p['j'])
    out=(l@p['O']+p['e']).reshape(b,3,2,4)
    cls=out[...,0].mean(1)
    pr=np.exp(cls-cls.max(1,keepdims=True));pr/=pr.sum(1,keepdims=True)
    rec=out[...,1].mean(2)
    seen=1/(1+np.exp(-np.clip(rec,-70,70)))
    value=np.column_stack([out[...,2].mean(2),out[...,3].mean((1,2))])
    cache=(a,h,n,norm,diff,u,j,m,q,l,rec_trace) if trace else None
    return pr,seen,value,cache

def scalar(hist,x,pr,values):
    # Eski formülün sadece sıralama kontrolü. Tüm adaylar aynı epsilona sahip.
    if hist.shape[1]:
        dd=hist[:,:,:3].astype('d')-x[:,None]
        dist=np.linalg.norm(dd,axis=-1).mean((1,2))
    else:dist=np.zeros(len(x))
    eps=.1+1.9*np.clip(dist[:,None]/240.,0.,1.)
    return (.87+.15+(pr.astype('d')-.5))*eps,(.87+.15+.5*np.tanh(values.astype('d')))*eps

def batch(p,hist,x,options,field,arm='C'):
    pr,seen,val,_=forward(p,features(hist,x,options,field),arm=arm)
    return pr,seen,val,(scalar(hist,x,pr,val)[1] if arm=='S' else val).argmax(1)

class Motor:
    def __init__(self,weights=None,state=None,arm='C'):
        if arm not in ('C','V','S') or (weights is None and arm!='C'):raise ValueError('Kol ve ağırlık belirtin')
        self.arm=arm
        with np.load(weights or Path(__file__).with_name('agirlik.npz'),allow_pickle=False) as a:self.p=dict(a)
        self.mem=Net() if state is None else Net.load(state)
    def observe(self,event):
        self.mem.learn(event)
    def save(self,path):
        self.mem.save(path)
    def inspect(self,signals,options,field=0):
        if field not in (0,1):raise ValueError('alan 0 veya 1')
        for a,sh in ((signals,(3,28)),(options,(2,28))):
            if a.shape!=sh or a.dtype!=np.int8:raise ValueError('işaret biçimi')
        y,h,v,a=batch(self.p,self.mem.rows()[None],signals[None],options[None],np.array([field]),self.arm)
        return y[0],h[0],v[0],int(a[0])
    def choice(self,signals,probs):
        if self.arm!='S':return int(probs.argmax())
        logits,_=scalar(self.mem.rows()[None],signals[None],probs[None],np.zeros((1,4)))
        return int(logits.argmax())
    def run(self,signals,options,field,measure):
        pr,seen,value,act=self.inspect(signals,options,field)
        if act==3:return pr,act,pr.copy()
        x=signals.copy()
        t=measure(act)
        if t.shape!=(28,) or t.dtype!=np.int8:raise ValueError('tek işaret gerekli')
        x[act]=t
        return pr,act,self.inspect(x,options,field)[0]
