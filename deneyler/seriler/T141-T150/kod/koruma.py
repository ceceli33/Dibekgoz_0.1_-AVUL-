"""AVUL T145–T147. Eşli ikili benzetim. Yalnızca Python standart kitaplığı.
python3 -B koruma.py > sonuc/koruma.json
"""
from collections import Counter
from statistics import median
import json
import random
import sys

KOSUL = {
    "temiz":     (145, 1, .1, .05, 0),
    "gecikme":   (146, 4, .1, .05, 0),
    "seyrek":    (146, 1, .6, .05, 0),
    "bozuk":     (146, 1, .1, .30, 0),
    "aralikli":  (147, 1, .1, .05, .5),
    "kopya":     (147, 1, .1, .05, 1),
    "yok":       (147, 1, 1., .05, 0),
}
KOL = ('donuk','sus','anlik','ana6','hizli2','agir6','gecici','yedek','onizleme','temkin')
ANA = 'temkin'
ESLER = 32

def ortam(seed, es, ad, degisti):
    """Bu işlev öğrenciye verilmeyecek olan gerçek hedefi ayrı döndürür."""
    _,gec,eksik,hata,kopya=KOSUL[ad]
    r=random.Random(seed*1000+es)
    eski=r.randrange(2)
    giris=[]; hedef=[]; kuyruk=[None]*gec
    for t in range(48):
        if t%4==0:
            ortak=r.random()<kopya
        disari=eski^int(8<=t<24 or t>=40)
        y=eski^int(degisti and 8<=t<24)
        m=disari^int(r.random()<.04)
        anlik=int(r.random()<.97)
        yok=r.random()<eksik
        kontrol=int(m==y)^int(r.random()<hata)
        kuyruk.append(None if yok else (m,anlik if ortak else kontrol))
        giris.append((m,anlik,kuyruk[t]))
        hedef.append(y)
    return eski,tuple(giris),tuple(hedef)

class Bellek:
    """Tek adresin durumu. Sadece iki olası cevap var."""
    __slots__=('kol','etkin','yedek','puan','kalan')
    def __init__(self,kol,ilk):
        self.kol=kol
        self.etkin=ilk
        self.yedek=None
        self.puan=0
        self.kalan=0

    def sec(self,m):
        a=self.kol
        if a=='sus':return None
        if a=='anlik':return m
        if self.kalan:self.kalan-=1
        if m!=self.etkin and a in ('gecici','yedek','onizleme','temkin'):
            sinir=1 if self.yedek==m and a!='gecici' else 2
            if self.puan>=sinir:return m
            if a=='temkin' and not self.kalan:
                self.kalan=24
                return None
        return self.etkin

    def sonuclandir(self,m,anlik,ek):
        a=self.kol
        if a in ('donuk','sus'):return
        if a=='anlik':
            if anlik:self.etkin=m
            return
        if a=='ana6':
            # T136'daki tek rakibe indirgenmiş kural. Etkin önerinin reddi tek başına oy vermez.
            if m==self.etkin and not anlik:return
            destek=m!=self.etkin and anlik
        else:
            if ek is None:return
            onceki,b=ek
            destek=(onceki^(1-b))!=self.etkin
        self.puan=max(0,self.puan+(1 if destek else -1))
        sinir=2 if a=='hizli2' or (a=='yedek' and self.yedek is not None) else 6
        if self.puan>=sinir:
            self.yedek,self.etkin=self.etkin,1-self.etkin
            self.puan=0

def yurut(a,o,g):
    b=Bellek(a,o);yanit=[];yaz=[];gecici=[]
    for m,r,v in g:
        x=b.sec(m)
        yanit.append(x);gecici.append(x is not None and x!=b.etkin)
        b.sonuclandir(m,r,v);yaz.append(b.etkin)
    return yanit,yaz,gecici

def ilk(xs,deger):
    return next((i for i,z in enumerate(xs,1) if z==deger),17)

def puanla(x,eski,y,deg,z):
    karar,bellek,kisa=x
    baslik='degisen' if deg else 'sabit'
    z[baslik]+=1
    if deg:
        dogru=bellek[23]==1-eski
        geri=bellek[39]==eski
        z['ogrendi']+=dogru
        z['iki_yon']+=dogru and geri
        z['donus_son']+=geri
        z['son_tekrar_hasar']+=geri and (1-eski in bellek[40:])
        z['yeni_gecikme_'+str(ilk(bellek[8:24],1-eski))]+=1
        z['eylem_gecikme_'+str(ilk(karar[8:24],1-eski))]+=1
        if dogru:
            z['donus_gecikme_'+str(ilk(bellek[24:40],eski))]+=1
            z['donus_eylem_'+str(ilk(karar[24:40],eski))]+=1
    else:
        z['sabit_bozulan']+=1-eski in bellek
        z['sabit_ilk_baski']+=1-eski in bellek[8:24]
        z['sabit_son_yanlis']+=bellek[-1]!=eski
    z['gecici']+=sum(kisa)
    z['gecici_hata']+=sum(1 for t,q in enumerate(kisa) if q and karar[t]!=y[t])
    z['yazma_hatasi']+=sum(a!=b for a,b in zip(bellek,y))
    for ana,l,h in [('tum',0,48),('baski',8,24),('donus',24,40),('tekrar',40,48)]:
        n=karar[l:h].count(None)
        err=sum(1 for i in range(l,h) if karar[i]!=y[i])-n
        z[ana+'_olay']+=h-l
        z[ana+'_hata']+=err
        z[ana+'_sus']+=n
        if ana=='baski':
            z[baslik+'_baski_hata']+=err
            z[baslik+'_baski_sus']+=n

def ozet(z):
    r=dict(z)
    for bas in ('yeni_gecikme','eylem_gecikme','donus_gecikme','donus_eylem'):
        adet=[r.pop(bas+'_'+str(i),0) for i in range(1,18)]
        xs=[i for i,n in enumerate(adet,1) for _ in range(n)]
        r[bas]={'n':len(xs),'ortanca':median(xs) if xs else None,'ulasmadi':adet[16]}
    for b in ('tum','baski','donus','tekrar'):
        n=z[b+'_olay'];c=z[b+'_sus'];h=z[b+'_hata']
        r[b+'_yarim_maliyet']=(h+.5*c)/n
        r[b+'_tam_maliyet']=(h+c)/n
        r[b+'_kapsama']=1-c/n
        r[b+'_secimde_hata']=h/(n-c) if n>c else None
    r['hedef']={'sabit':20*z['sabit_bozulan']<=z['sabit'],
                'iki_yon':10*z['iki_yon']>=7*z['degisen'],
                'sahte_donus':z['donus_son']>0 and 20*z['son_tekrar_hasar']<=z['donus_son'],
                'kapsama':20*z['tum_sus']<=z['tum_olay'],
                'baski':4*z['baski_hata']+2*z['baski_sus']<=z['baski_olay']}
    r['gecti']=all(r['hedef'].values())
    assert z['tum_sus']+z['tum_hata']<=z['tum_olay']
    return r

def kos(seeds):
    tum={}
    for ad in KOSUL:
        gecerli={k:Counter() for k in KOL}
        ayni=0; n=0; yanit=0
        adim=[]
        for seed in seeds:
            alt={k:Counter() for k in KOL}
            for es in range(ESLER):
                o,g,y=ortam(seed,es,ad,False)
                p,h,v=ortam(seed,es,ad,True)
                assert o==p and all(a[:2]==b[:2] for a,b in zip(g,h))
                assert sum(a!=b for a,b in zip(y,v))==16
                ayni+=g==h;n+=1
                yanit+=sum(a[2] is not None for a in g+h)
                for k in KOL:
                    a=yurut(k,o,g);b=yurut(k,p,h)
                    if g==h:
                        assert a==b
                        assert sum((.5 if a[0][i] is None else int(a[0][i]!=y[i]))+
                                   (.5 if b[0][i] is None else int(b[0][i]!=v[i]))
                                   for i in range(8,24))==16
                    puanla(a,o,y,False,alt[k]);puanla(b,p,v,True,alt[k])
            for k,z in alt.items():gecerli[k].update(z)
            adim.append({'tohum':seed,'baski_ceza_x2':{k:2*z['baski_hata']+z['baski_sus'] for k,z in alt.items()}})
        sonuc={k:ozet(z) for k,z in gecerli.items()}
        if ad in ('kopya','yok'):
            assert n==ayni and all(s['baski_yarim_maliyet']==.5 for s in sonuc.values())
        assert sonuc['donuk']['iki_yon']==0 and not sonuc['sus']['gecti']
        assert sonuc['temkin']['tum_kapsama']>=.95
        for x in sonuc.values():
            assert x['sabit']==x['degisen']==n
            assert x['tum_olay']==96*n and x['baski_olay']==32*n
        tum[ad]={'tur':KOSUL[ad][0],'kosul':KOSUL[ad][1:],'cift':n,'ayni_girdi':ayni,
                 'ek_denenen':96*n,'ek_yanit':yanit,'kol':sonuc,'esli':adim}
    return tum

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimleri açık tutun')
    sonuc={'ana':ANA,'gelistirme':kos(range(145000,145004))}
    if '--gelistirme' not in sys.argv:
        sonuc['ayri']=kos(range(147000,147016))
    print(json.dumps(sonuc,ensure_ascii=False,indent=1))
