"""AVUL 0.4, T164–T165. Eş yaşlı kısa kayıtlardan öğrenilen sinaptik aktarım."""
import json
from pathlib import Path
import numpy as np

N,K,T,BAS=12,3,112,16
KOLLAR=('donuk','rast','hiz','sira','ikisi','ters','karistir','kaymis','kisa','sonuc')
ORT=('karisik','baski','sabit','kopya','degisim')
GEL=tuple(range(16400,16408))
TEST=tuple(range(16500,16532))

def ortam(seed,ad):
    r=np.random.default_rng(seed)
    ilk=r.choice([-1.,1.],N)
    grup=r.permutation(N)
    dalga=(np.arange(T)[:,None]//16)%2
    deg=grup>=6
    if ad=='sabit':deg=np.zeros(N,bool)
    if ad=='degisim':deg=np.ones(N,bool)
    tuzak=(grup<3) if ad=='baski' else ((grup<6) if ad=='kopya' else np.zeros(N,bool))
    hedef=ilk*(1-2*dalga*deg)
    p=np.where(deg,.08,.22) if ad in ('karisik','sabit') else .08
    y=ilk*(1-2*dalga*(deg|tuzak))*np.where(r.random((T,N))<p,-1.,1.)
    v=hedef*np.where(r.random((T,N))<.08,-1.,1.)
    if ad in ('kopya','degisim'):v=y.copy()
    return ilk,deg,tuzak,hedef,y,v,r.gumbel(size=(T,N)),r.random((T,N)).argsort(axis=-1)

def carp(f,q):
    return (f*q[:,:,None,:]).sum(-1)

class Ag:
    """Bütün yöntemler aynı hesapları yapar. Her örnek ayrı ağ, ortak eğitim yok."""
    def __init__(self,ilk,kol,h):
        m=len(kol)
        self.kol=kol
        self.h=h
        self.w=np.repeat(ilk[None,:,:],m,axis=0)
        self.z=self.w.copy()
        self.son=self.w.copy()
        self.uyum=0.*self.w
        self.q=np.zeros((*self.w.shape[:2],7))
        self.u=0.*self.q
        self.sec=lambda *ad:np.array([i in ad for i in kol])[:,None,None]
        self.hiz=self.sec('hiz','ikisi','ters','karistir','kaymis')
        self.oncelik=self.sec('sira','ikisi','ters','karistir','kaymis')
        self.kapali=self.sec('donuk','kisa','sonuc')
        self.son_id=-1

    def karar(self):
        sec=self.sec
        x=np.where(sec('kisa'),self.z,np.where(sec('sonuc'),self.son,self.w))
        return np.where(x>0,1.,-1.)

    def prova(self,t,a,odul,gumbel,perm):
        # Bir sahnenin 12 gözlemi toplu işlenir. Aynı kayıt üzerinde ikinci prova yok.
        if t!=self.son_id+1:raise ValueError('Olay sırası')
        y=a*odul
        w=self.w
        i=w*y
        g=self.uyum
        f=np.stack([np.ones_like(y),i,self.z*y,self.son*y,g,i*g,i*self.z*y],-1)
        h=self.h
        ham=1/(1+np.exp(-np.clip(carp(f,self.q)+np.log(h/(1-h)),-12,12)))
        alfa=np.where(self.hiz,ham,h)
        tahmin=carp(f,self.u)
        on=np.where(self.sec('ters'),-tahmin,tahmin)
        on=np.where(self.sec('karistir'),np.take_along_axis(tahmin,perm[None],axis=-1),on)
        puan=gumbel[None]*.10+np.where(self.oncelik,on,0.)
        s=np.zeros_like(y,dtype=bool)
        np.put_along_axis(s,np.argsort(puan,axis=-1)[...,-K:],True,axis=-1)
        # Her adayın olası aktarımını hesapla. Yalnızca seçilenler kalıcı olur.
        aday=w+alfa*(y-w)
        self.w=np.where(s & ~self.kapali,aday,w)
        self.z=.5*(self.z+y)
        self.iz=(t,f,y,w,aday,alfa,tahmin)
        return s,self.w!=w

    def degerlendir(self,t,a,odul):
        # Gecikmiş bağımsız ölçüm, sonraki sahnenin kararından önce gelir.
        if t==self.son_id:return None
        eski,f,y,w,aday,alfa,tahmin=self.iz
        if t!=eski:raise ValueError('Geçersiz kimlik')
        v=a*odul
        v=np.where(self.sec('kaymis'),np.roll(v,1,-1),v)
        # Bütün kısa izler için gözlenebilir tek adımlı zarar farkı ve hız türevi.
        kazanc=((v-w)**2-(v-aday)**2)/4.
        hata=(v-aday)*(y-w)*alfa*(1.-alfa)
        q=np.clip(self.q+.8*(f*hata[...,None]).mean(-2),-4.,4.)
        u=np.clip(self.u+.18*(f*(kazanc-tahmin)[...,None]).mean(-2),-2.,2.)
        q=np.where(self.hiz,q,self.q)
        u=np.where(self.oncelik,u,self.u)
        sonuc=(q!=self.q).any(-1),(u!=self.u).any(-1)
        self.q,self.u=q,u
        self.son=v
        self.uyum=.75*self.uyum+.25*y*v
        self.son_id=t
        self.iz=None
        return sonuc

def kos(ad,seeds,h,kol=KOLLAR):
    ilk,deg,tuzak,hedef,y,v,e,p=map(np.stack,zip(*(ortam(s,ad) for s in seeds)))
    net=Ag(ilk,kol,h)
    isim=('dogru','sabit_hata','degisen_dogru','geri_dogru','tuzak_hata','yanlis_prova',
          'yanlis_aktar','w_olay','hiz_sahne','sira_sahne','karar_farki','tuzak_prova','sabit_kayip')
    a=np.zeros((len(isim),len(kol),len(seeds)),dtype=np.int64)
    kayip=np.zeros_like(net.w,bool)
    cev=[]
    for t in range(T):
        c=net.karar()
        cev.append(c>0)
        ok=c==hedef[:,t]
        s,d=net.prova(t,c,c*y[:,t],e[:,t],p[:,t])
        assert (s.sum(-1)==K).all()
        q,u=net.degerlendir(t,c,c*v[:,t])
        assert net.degerlendir(t,c,c*v[:,t]) is None
        a[7]+=d.sum(-1)
        a[8]+=q
        a[9]+=u
        a[10]+=(net.karar()!=c).sum(-1)
        if t<BAS:continue
        kayip|=~deg & ~ok
        yanlis=y[:,t]!=hedef[:,t]
        for j,say in enumerate((ok,~deg & ~ok,deg & ok,deg & ok & (t//16%2==0),
                                  tuzak & ~ok,s & yanlis,d & yanlis)):
            a[j]+=say.sum(-1)
        a[11]+=(s & tuzak).sum(-1)
    a[12]=kayip.sum(-1)
    rapor={}
    for i,m in enumerate(kol):
        d={k:int(a[j,i].sum()) for j,k in enumerate(isim)}
        d['tohum_dogru']=a[0,i].tolist()
        if 'ikisi' in kol:
            fark=a[0,kol.index('ikisi')]-a[0,i]
            d['ikisi_ustun_esit_geri']=[int(f(fark,0).sum()) for f in (np.greater,np.equal,np.less)]
        rapor[m]=d
    return rapor, (np.stack(cev),net.w,net.z,net.q,net.u,net.son,net.uyum)

def deney():
    tarama={str(h):kos('karisik',GEL,h,('rast',))[0]['rast']['dogru']
            for h in (.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95)}
    hiz=float(max(tarama,key=tarama.get))
    out=dict(tarama=tarama,hiz=hiz,gelistirme=GEL,tohum=TEST,aday=N,butce=K,
             puan=(T-BAS)*N*len(TEST),prova=(T-BAS)*K*len(TEST),tur=T,isinma=BAS)
    for ad in ORT:
        d,k=kos(ad,TEST,hiz)
        out[ad]=d
        if ad=='kopya':ikiz=k
        if ad=='degisim':assert all(np.array_equal(x,b) for x,b in zip(k,ikiz))
    # İlk incelemeden sonra eklendi. Her kola kendi başlangıç hızını seçme olanağı ver.
    yeni=tuple(range(16540,16572))
    aday=('rast','hiz','sira','ikisi','sonuc')
    den={str(h):kos('karisik',GEL,float(h),aday)[0] for h in tarama}
    oran={m:float(max(den,key=lambda h:den[h][m]['dogru'])) for m in aday}
    out['ek']=dict(hizlar=oran,tohum=yeni,
                   tarama={h:{m:row[m]['dogru'] for m in aday} for h,row in den.items()})
    for ad in ORT:
        d={m:kos(ad,yeni,oran[m],(m,))[0][m] for m in aday}
        for m in aday:
            a=d[m]
            fark=np.array(d['ikisi']['tohum_dogru'])-a['tohum_dogru']
            a['ikisi_ustun_esit_geri']=[int(f(fark,0).sum()) for f in (np.greater,np.equal,np.less)]
        out['ek'][ad]=d
    return out

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimleri açın')
    z=deney()
    t=json.dumps(z,ensure_ascii=False,sort_keys=True,indent=1)+'\n'
    p=Path(__file__).resolve().parent/'sonuc'/'uyku17.json'
    if p.exists():
        if p.read_text(encoding='utf8')!=t:raise RuntimeError('Farklı sonuç')
    else:
        with p.open('x',encoding='utf8') as f:f.write(t)
    print(z['tarama'],z['hiz'])
    for ad in ORT:print(ad,{k:d['dogru'] for k,d in z[ad].items()})
