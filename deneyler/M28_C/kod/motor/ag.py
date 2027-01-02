"""M28-C. Bağlarca geçmişi, ilk hareket ve yeni kanıt için tek ortak ağ."""
from pathlib import Path
import numpy as np
from .hafiza import VerimliNet

def ac(v):return v.astype('d').reshape(*v.shape[:-1],14,2)/10.
def izd(e,d):return np.einsum('...cip,...ip->...ic',e,d)
def ilk_ozellik(h,x):
    v=ac(h)
    g=izd(v[:,:,1:4],v[:,:,0])
    z=izd(v[:,:,1:4],v[:,:,4])
    t=np.stack([g.mean((1,2)),z.mean((1,2)),np.abs(g).mean((1,2))],-1)*3.
    u=ac(x)
    d=u[:,1]-u[:,0]
    return t,d,izd(u[:,2:],d)
def baglam(p,t):
    a=np.tanh(t@p['H']+p['h'])
    return a,np.tanh(a@p['M']+p['m'])
def soft(x,axis):
    q=np.exp(x-x.max(axis,keepdims=True))
    return q/q.sum(axis,keepdims=True)
def oku(p,d,k,iz=False):
    # k [N,bakış,14,gizil]. Ağırlıklar iki bakışta ortaktır.
    uzun=(d*d).sum(-1)[:,None,:,None]
    g=np.concatenate([np.broadcast_to(uzun,k.shape[:-1]+(1,)),k],-1)
    l=np.tanh(g@p['L']+p['l'])
    v=l@p['P']+p['p']
    prob=soft(v[...,:3],-1)
    att=soft(np.concatenate([v[...,3],np.zeros(v.shape[:2]+(1,))],-1),-1)
    havuz=att[...,:14]@d
    katsayi=prob@p['C']
    y=katsayi[...,:1]*d[:,None]+katsayi[...,1:]*havuz[:,:,None]
    if iz:return g,l,v,prob,att,havuz,katsayi,y
    return v[...,:3],y*10.
def basla(p,h,x):
    t,d,e=ilk_ozellik(h,x)
    a,c=baglam(p,t)
    durum=e@c
    v,y=oku(p,d,durum[:,None])
    return v[:,0],y[:,0],(d,c,durum)
def gozden_gecir(p,durum,f):
    d,c,b=durum
    k=b+(izd(ac(f),d)@c)*p['G']
    v,y=oku(p,d,k[:,None])
    return v[:,0],y[:,0]
class Motor:
    def __init__(self,agirlik=None,durum=None):
        with np.load(agirlik or Path(__file__).with_name('agirlik.npz'),allow_pickle=False) as z:self.p=dict(z)
        self.mem=VerimliNet() if durum is None else VerimliNet.load(durum)
    def yaz(self,olay):self.mem.learn(olay)
    def kaydet(self,yol):self.mem.save(yol)
    def calis(self,x,f=None):
        if x.shape!=(5,28) or x.dtype!=np.int8:raise ValueError('5 x 28 int8 gerekli')
        h=self.mem.rows()
        if len(h)!=8:raise ValueError('Sekiz geçmiş olay bekleniyor')
        r=x[0].astype('d').reshape(14,2)
        u,y,b=basla(self.p,h[None],x[None])
        out=dict(ilk=u[0].argmax(-1),puan=u[0],yer=r+y[0])
        if f is not None:
            if callable(f):f=f()
            if f.shape!=(3,28) or f.dtype!=np.int8:raise ValueError('3 x 28 int8 gerekli')
            v,z=gozden_gecir(self.p,b,f[None])
            out.update(son=v[0].argmax(-1),son_puan=v[0],son_yer=r+z[0])
        return out
