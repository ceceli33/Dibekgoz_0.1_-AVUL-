"""T162–T163. Gecikmiş geri bildirimden sinaps yazma oranlarını öğrenme."""
import json
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent/'sonuc'/'koru17.json'
N, K, R, L = 24, 10, 6, 12
T = R*6*L
ORT = ('normal','rol','seyrek','yanlis_olay','kopya','ikiz','ters_kaynak')
H = 6
# Girdi/çıkış sapmalarıyla 8*6 + 6 + 6*2 + 2 = 68 öğrenilen katsayı.


def ortam(baslangic, n, kip):
    """Bu fonksiyonun çerçevesindeki hedef ve roller öğrenciye iletilmez."""
    a = np.empty((T,n,K))
    y = np.empty_like(a)
    rol = np.zeros_like(a, dtype=bool)
    hata = np.empty_like(a)
    gur = np.empty_like(a)
    var = np.empty_like(a)
    for j in range(n):
        r = np.random.default_rng(baslangic+j)
        p = r.choice([-1.,1.], size=K)
        sahibi = r.permutation(K) < K//2
        for t in range(T):
            faz = (t//L)%6
            don = (kip=='rol' and t >= T//2) ^ (kip=='ikiz')
            a[t,j] = p * (1 if faz%2 else -1)
            rol[t,j] = (sahibi^don) & (faz in (0,3))
            y[t,j] = np.where(rol[t,j],-a[t,j],a[t,j])
        hata[:,j] = np.where(r.random((T,K))<.08,-1.,1.)
        gur[:,j] = np.where(r.random((T,K))<.08,-1.,1.)
        var[:,j] = r.random((T,K))
    ilk = -a[0]
    x, z = a*hata, y*gur
    if kip=='ters_kaynak':
        x[T//2:], z[T//2:] = y[T//2:]*hata[T//2:], a[T//2:]*gur[T//2:]
    if kip in ('kopya','ikiz'):
        z = x.copy()
    if kip=='yanlis_olay':
        z = np.roll(z,1,axis=2)
    z = np.where(var < (.30 if kip=='seyrek' else .9), z, 0.)
    return ilk, x, z, y, rol


class UstAg:
    """Senkron on adreste birer sinaps. Her bağımsız yaşam kendi üst ağını taşır."""
    def __init__(self, ilk, mod):
        self.izli = mod.startswith("iz")
        self.adim = .85
        self.mod = mod
        self.m = ilk.copy()
        self.son = np.zeros_like(ilk)
        self.ses = np.zeros_like(ilk)
        self.gec = np.zeros_like(ilk)
        self.bellek = None
        self.sifirla()

    def sifirla(self):
        r = np.random.default_rng(16189)
        n = self.m.shape[0]
        def ata(w):
            return np.repeat(w[None],n,axis=0)
        self.u = ata(r.normal(0,.35,(8,H)))
        self.a = ata(np.zeros((1,H)))
        self.v = ata(r.normal(0,.25,(H,2)))
        self.b = ata(np.array([[-1.,-1.]]))
        self.bellek = None

    def sec(self):
        return np.where(self.m >= 0, 1., -1.)

    def yaz(self, secim, odul, onceki_secim, gec_odul):
        # İki eylem olduğundan bir bitlik ödülle kaynağın işareti geri elde edilir.
        x = secim*odul
        z = onceki_secim*gec_odul
        m = self.m
        if self.izli and self.bellek is not None and self.mod!='izdon':
            hata = (z-m)*abs(z)
            du, da, dv, db = [np.einsum('nk,nki->ni',hata,j)[:,None,:]/K
                              for j in self.bellek]
            self.u += self.adim*du.reshape(self.u.shape)
            self.a += self.adim*da
            self.v += self.adim*dv.reshape(self.v.shape)
            self.b += self.adim*db
        if not self.izli and self.bellek is not None and self.mod!='donuk_ust':
            f, h, izle, v = self.bellek
            # Önceki yazının hatası, o olayın yeni ulaşan gecikmeli ödülünden.
            # Gradyan önceki yazıdan daha eski adımlara yayılmaz.
            d = ((z-m)*abs(z))[...,None]*izle
            e = (d @ v.transpose(0,2,1))*(1-h*h)
            self.v += self.adim*(h.transpose(0,2,1) @ d)/K
            self.b += self.adim*d.mean(axis=1, keepdims=True)
            self.u += self.adim*(f.transpose(0,2,1) @ e)/K
            self.a += self.adim*e.mean(axis=1, keepdims=True)
        f = np.stack([x*m,z*m,x*z,x*self.son,x*self.ses,z*self.gec,
                      abs(m),abs(z)],axis=2)
        if self.mod in ('karisik','izkarisik'):
            f = np.roll(f,1,axis=1) # Aynı dağılım. Başka adresin girdisi.
        h = np.tanh(f @ self.u + self.a)
        q = np.exp(h @ self.v + self.b)
        katsayi = q/(1+q.sum(axis=2,keepdims=True))
        aday = np.stack([x,np.where(z==0,m,z)],axis=2)
        self.m = m+(katsayi*(aday-m[...,None])).sum(axis=2)
        iz = katsayi*(aday-self.m[...,None])
        if self.izli:
            # Önceki yazıların etkisini yerel saklama katsayısıyla sürdür.
            # Üst ağ girdilerinden geçmişe türev taşınmaz.
            e = (iz @ self.v.transpose(0,2,1))*(1-h*h)
            du = (f[:,:,:,None]*e[:,:,None,:]).reshape(len(m),K,-1)
            dv = (h[:,:,:,None]*iz[:,:,None,:]).reshape(len(m),K,-1)
            yeni = (du,e,dv,iz)
            if self.bellek is not None:
                kalan = 1-katsayi[:,:,0]-katsayi[:,:,1]*abs(z)
                yeni = tuple(d+kalan[...,None]*j for d,j in zip(yeni,self.bellek))
            self.bellek = yeni
        else:
            self.bellek = (f,h,iz,self.v.copy())
        self.son = x
        self.ses = self.ses*.75 + x*.25
        self.gec += abs(z)*.25*(z-self.gec)


def oyna(dunya, mod, adim=.85):
    ilk, x, z, _, _ = dunya
    b = UstAg(ilk,mod)
    b.adim = adim
    cevap = np.empty_like(x)
    s = np.ones_like(ilk)
    for t in range(T):
        if t==T//2 and mod=='sifir':
            b.sifirla()
        if t==T//2 and mod=='izaktar':
            b.mod = 'izdon'
        if t==T//2 and mod=='aktar':
            b.mod = 'donuk_ust'
        cevap[t] = b.sec()
        gec = s*z[t-1] if t else np.zeros_like(s)
        b.yaz(cevap[t], cevap[t]*x[t], s, gec)
        s = cevap[t]
    return cevap, np.concatenate([w.reshape(len(ilk),-1) for w in (b.u,b.a,b.v,b.b)],axis=1)


def sabit(dunya, hizlar):
    ilk,x,z,_,_ = dunya
    m = np.repeat(ilk[None],len(hizlar),axis=0)
    p = np.asarray(hizlar)[:,0,None,None]
    q = np.asarray(hizlar)[:,1,None,None]
    cevap = np.empty((len(hizlar),)+x.shape,dtype=np.int8)
    for t in range(T):
        cevap[:,t] = np.where(m>=0,1,-1)
        lag = z[t-1] if t else np.zeros_like(ilk)
        m = m + p*(x[t]-m)+q*abs(lag)*(lag-m)
    return cevap


def olc(y, rol, cevap):
    t = np.arange(T)[:,None,None]
    faz = (t//L)%6
    puan = t>=T//2
    s = (cevap != y) & puan
    degisim = ((faz==0)|(faz==3)) & (~rol) & puan
    gecis = (t%L < 3) & puan
    def kalici(f):
        maske = rol & (faz==f) & puan
        return int((s&maske).reshape(R*6,L,-1).any(axis=1).sum())
    return dict(dogru=int((~s&puan).sum()),hata_sabit=int((s&rol).sum()),
                hasar_ilk=kalici(0),hasar_ikinci=kalici(3),
                hata_degisim=int((s&degisim).sum()),
                degisim_sonu=int((~s&degisim&(t%L==L-1)).sum()),
                ilk_uc_hata=int((s&gecis).sum()),
                secim_sayilari=(~s&puan).sum(axis=(0,2)).tolist())


def deney():
    sec = ortam(16200,12,'normal')
    hizlar = [(i/20,j/20) for i in range(21) for j in range(21-i)]
    say = (sabit(sec,hizlar)[:,T//2:] == sec[3][T//2:]).sum(axis=(1,2,3))
    hiz = hizlar[int(np.argmax(say))]
    sonuc = dict(hiz=hiz, secim=int(max(say)), T162={}, T163={})
    for kip in ORT:
        d = ortam(16300,N,kip)
        y, rol = d[3:]
        s = {}
        tab = sabit(d,[hiz,(.025,.025),(0.,0.)])
        for ad, tahmin in zip(('ayarli','yavas','ilk'),tab):
            s[ad] = olc(y,rol,tahmin)
        for kol in ('canli','donuk_ust','karisik','aktar','sifir'):
            c, w = oyna(d,kol)
            s[kol] = olc(y,rol,c)
            if kol=='canli':
                if kip=='kopya':
                    ikiz = (c,w)
                if kip=='ikiz':
                    assert np.array_equal(c,ikiz[0]) and np.array_equal(w,ikiz[1])
                assert w.shape == (N,68) and np.isfinite(w).all()
                canli = w
            if kol=='aktar':
                s['canli']['ust_degisen'] = int((canli!=w).sum())
        for kontrol in ('ayarli','karisik','aktar'):
            net = np.subtract(s['canli']['secim_sayilari'], s[kontrol]['secim_sayilari'])
            s[kontrol]['canli_fark'] = [int(net.sum()), int((net>0).sum()), int((net==0).sum()), int((net<0).sum())]
        sonuc['T162' if kip=='normal' else 'T163'][kip] = s
    # Ana deneyden sonra eklenen keşif. Yeni tohumlar. Önceki sonuçlar korunur.
    ek = dict(secim={},test={})
    adimlar = (.2,.5,.85,1.5,2.5,4.,6.)
    for tip in ('canli','iz'):
        secimler = [olc(*sec[3:],oyna(sec,tip,r)[0])['dogru'] for r in adimlar]
        ek['secim'][tip] = dict(adimlar=adimlar, dogru=secimler,
                                  secilen=adimlar[int(np.argmax(secimler))])
    for kip in ('normal','rol','seyrek','ters_kaynak','kopya'):
        d = ortam(16350,N,kip)
        sec_k = ortam(16200,12,kip)
        sec_s = (sabit(sec_k,hizlar)[:,T//2:]==sec_k[3][T//2:]).sum(axis=(1,2,3))
        yerel = hizlar[int(np.argmax(sec_s))]
        sab, uy = sabit(d,[hiz,yerel])
        s = dict(ayarli=olc(*d[3:],sab),uzman=olc(*d[3:],uy))
        s['uzman']['hiz'] = yerel
        for mod in ('canli','iz','izkarisik','izaktar'):
            r = ek['secim']['iz' if mod.startswith('iz') else 'canli']['secilen']
            c, w = oyna(d,mod,r)
            s[mod] = olc(*d[3:],c)
        if ek['secim']['iz']['secilen'] == ek['secim']['canli']['secilen']:
            s['tek_esit'] = s['canli'].copy()
        else:
            c,_ = oyna(d,'canli',ek['secim']['iz']['secilen'])
            s['tek_esit'] = olc(*d[3:],c)
        for k in ('ayarli','canli','izkarisik','izaktar','tek_esit','uzman'):
            net = np.subtract(s['iz']['secim_sayilari'],s[k]['secim_sayilari'])
            s[k]['iz_fark'] = [int(net.sum()),int((net>0).sum()),int((net==0).sum()),int((net<0).sum())]
        ek['test'][kip] = s
    sonuc['ek'] = ek
    return sonuc


if __name__=='__main__':
    r = json.dumps(deney(),indent=1,sort_keys=True)+'\n'
    if P.exists():
        if P.read_text()!=r:
            raise RuntimeError('Sonuçlar farklı')
    else:
        P.write_text(r)
    print('T162–163 doğrulandı')
