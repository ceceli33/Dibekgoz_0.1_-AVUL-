"""T142–T144 • Kaynak kimlikleri yerine eylemlerin ürettiği sonuçlardan öğrenen deneme seçimi."""
from collections import Counter
from pathlib import Path
from random import Random
import json
import sys

GEL=range(142000,142016)
KOR=range(144000,144512)
DENE=(3,6,12,24,48)
KOSUL=('ayri','kismi25','kismi50','kismi75','gizli','devir','tam','eski_basvuru')
KOL=('dondur','ana','ilk','rastgele','genel','fark','kosullu','tutumlu','temkinli','ideal')

class Sec:
    """Girdiler, üç başvurudan belleğe yazılmış eski beklenti ve gözlenen sonuçlar."""
    def __init__(self):
        self.n=0
        self.hata=0
        self.duzelt=[0]*3
        self.dogru=[0]*3
        self.fark=[0]*3

    def al(self,beklenen,ana,gozlem):
        self.n+=1
        self.hata+=ana!=beklenen
        for j,y in enumerate(gozlem):
            self.duzelt[j]+=int(ana!=beklenen and y==beklenen)
            self.dogru[j]+=int(y==beklenen)
            self.fark[j]+=int(y!=ana)

    def sec(self,ad):
        if ad=='ilk':return 0
        if ad=='genel':return self.dogru.index(max(self.dogru))
        if ad=='fark':return self.fark.index(max(self.fark))
        if ad not in ('kosullu','temkinli','tutumlu'):raise ValueError(ad)
        puan=[2*(a+1)/(self.hata+2)+(b+1)/(self.n+2)
              for a,b in zip(self.duzelt,self.dogru)]
        j=puan.index(max(puan))
        if ad=='temkinli':
            ikinci=max(self.duzelt[i] for i in range(3) if i!=j)
            if (self.hata<3 or 5*self.duzelt[j]<3*self.hata
                    or 5*(self.duzelt[j]-ikinci)<self.hata):return None
        return j

class Ikili:
    """Her işarette yalnız eldeki kayıt, ana cevap ve seçilen düğmenin cevabı görünür."""
    def __init__(self,eski):
        self.k=list(eski)
        self.p=[0]*len(eski)

    def isle(self,k,ana,ek):
        if ana==ek and ana!=self.k[k]:
            self.p[k]+=1
            if self.p[k]==6:self.k[k],self.p[k]=ana,0
        elif self.p[k]:
            self.p[k]-=1
        return self.k[k]

def oneri(tohum,kosul):
    # Ortamın bildiği sıra bir eylemin hangi gerçek düğmeye bağlandığıdır.
    r=Random(101*tohum+37)
    sira=r.sample(range(3),3)
    p={'kismi25':.25,'kismi50':.50,'kismi75':.75}.get(kosul,0.)
    bag=[(p,.80,.95)[i] for i in sira]
    # Ek sınamada 2 işareti bağımsız ters yolu kodlar. Öğrenci bu işareti görmez.
    if kosul=="ters_yol":bag=[(0.,.80,2.)[i] for i in sira]
    alisma=list(bag)
    if kosul=='gizli':alisma=[0.]*3
    if kosul=='tam':bag=alisma=[1.]*3
    if kosul=='devir':bag=[(.95,.80,0.)[i] for i in sira]
    return alisma,bag

def uret(r,gercek,ana,bag,hata):
    z=[]
    for p in bag:
        kopya=r.random()<p
        bagimsiz=gercek^(r.random()<hata)
        z.append(1-bagimsiz if p==2. else ana if kopya else bagimsiz)
    return z

def hazirla(seed,kosul,bag):
    r=Random(213*seed+53)
    eski=[r.randrange(2) for _ in range(3)]
    sec=Sec()
    o={}
    for i in range(max(DENE)):
        e=eski[i%3]
        y=e^int(kosul=='eski_basvuru' and i%3==0)
        ana=y^(r.random()<.20)
        sec.al(e,ana,uret(r,y,ana,bag,.20))
        if i+1 in DENE:
            o[i+1]={c:sec.sec(c) for c in ('ilk','genel','fark','kosullu','temkinli')}
    return sec,o

def hedefler(seed,bag):
    r=Random(341*seed+109)
    eski=[r.randrange(2) for _ in range(10)]
    hareket=set(r.sample(range(10),5))
    akis=[]
    for t in range(1,49):
        tum=[]
        for k,b in enumerate(eski):
            uyari=17<=t<=32
            y=b^int(uyari and k in hareket)
            ana=b^int(uyari)^(r.random()<.08)
            ek=uret(r,y,ana,bag,.15)
            tum.append((k,ana,ek,r.randrange(3)))
        akis.append(tum)
    return eski,hareket,akis

def ikiz(akis,eski,hareket):
    # Tam ortak hatada gizli dünya tersine çevrilse de gözlenen bütün bitler aynı.
    # Farklı gizli doğrular yalnız metrikleri etkiliyor.
    a,b=Ikili(eski),Ikili(eski)
    ayni=0
    for t,s in enumerate(akis,1):
        for k,ana,port,j in s:
            assert port==[ana]*3
            ya=eski[k]^int(17<=t<=32 and k in hareket)
            yb=eski[k]^int(17<=t<=32 and k not in hareket)
            x=a.isle(k,ana,port[j])
            z=b.isle(k,ana,ana)
            assert x==z and a.p==b.p
            if ya!=yb:
                assert int(x==ya)+int(z==yb)==1
                ayni+=1
    assert ayni==160
    return ayni

def calistir(ad,j,eski,hareket,akis):
    model=Ikili(eski)
    zarar=set()
    deg=set()
    don=set()
    port=[0]*3
    kapali=ad=='dondur' or (ad=='temkinli' and j is None)
    ilk_es=0
    toplam=0
    for t,grup in enumerate(akis,1):
        for k,ana,sec,rast in grup:
            if kapali:
                karar=model.k[k]
            else:
                if ad=='ana' or (ad=='tutumlu' and ana==model.k[k]):
                    ek=ana
                else:
                    hangisi=rast if ad=='rastgele' else j
                    port[hangisi]+=1
                    ek=sec[hangisi]
                karar=model.isle(k,ana,ek)
            y=eski[k]^int(17<=t<=32 and k in hareket)
            toplam+=karar==y
            if k not in hareket:
                if karar!=y:zarar.add(k)
                if t==48:ilk_es+=karar==y
            elif t==32 and karar==y:deg.add(k)
            elif t==48 and karar==y:don.add(k)
    ref=0 if ad in ('ana','dondur') else 48
    return dict(zarar=len(zarar),degisim=len(deg),donus=len(don),
                iki_yon=len(deg&don),son_saglam=ilk_es,kalici_dogru=toplam,
                kapali=int(kapali),sabit=5,degisen=5,olay=480,
                ana=480+ref,ref_olay=ref,ek=sum(port),dugme0=port[0]+ref,
                dugme1=port[1]+ref,dugme2=port[2]+ref,toplam=480+4*ref+sum(port))

def aralik(birim,den):
    # Yeniden örnekleme birimi aynı dünyadaki 10 adresin tamamı.
    n=len(birim)
    r=Random(144874)
    say=1000
    yuzde=100/(den*n)
    z=sorted(sum(birim[r.randrange(n)] for _ in range(n))*yuzde for _ in range(say))
    return [round(x,4) for x in (z[24],sum(birim)*yuzde,z[974])]

def kos(kokler,kosul):
    tum={a:Counter() for a in KOL}
    dogru={n:Counter() for n in DENE}
    kapali={n:0 for n in DENE}
    fark={i:[] for i in ('zarar','iki_yon','zarar_eksi_genel','iki_yon_eksi_genel')}
    birimler=[]
    es=0
    for seed in kokler:
        alis,bag=oneri(seed,kosul)
        sec,o=hazirla(seed,kosul,alis)
        ideal=bag.index(min(bag))
        for n in DENE:
            for c,j in o[n].items():
                if kosul!='tam':dogru[n][c]+=int(j==ideal)
            kapali[n]+=int(o[n]['temkinli'] is None)
        eski,hareket,akis=hedefler(seed,bag)
        if kosul=='tam':es+=ikiz(akis,eski,hareket)
        sat={}
        for c in KOL:
            j=ideal if c=='ideal' else sec.sec(c) if c not in ('dondur','ana','rastgele') else None
            m=calistir(c,j,eski,hareket,akis)
            assert m['ana']+sum(m['dugme'+str(i)] for i in range(3))==m['toplam']
            if c in ('genel','kosullu','fark','ilk','rastgele','ideal'):assert m['toplam']==1152
            tum[c].update(m)
            sat[c]=m
        for k in ('zarar','degisim','donus','iki_yon','kalici_dogru','son_saglam'):
            assert sat['tutumlu'][k]==sat['kosullu'][k]
        for k in ('zarar','iki_yon'):
            fark[k].append(sat['kosullu'][k])
            fark[k+'_eksi_genel'].append(sat['kosullu'][k]-sat['genel'][k])
        birimler.append([seed,*[sat[c][k] for c in ('kosullu','genel','fark','temkinli') for k in ('zarar','iki_yon')]])
    n=len(kokler)
    for c,m in tum.items():
        m['koruma']=20*m['zarar']<=m['sabit']
        m['uyum']=10*m['iki_yon']>=7*m['degisen']
        m['gecti']=m['koruma'] and m['uyum']
        m['olay_basina_okuma']=round(m['toplam']/m['olay'],5)
    return dict(dunya=n,basvuruda_secim=dogru,temkinli_kapali=kapali,
                kollar=tum,ikiz_ayni=es,esli_aralik={i:aralik(x,5) for i,x in fark.items()},
                kokler=birimler)

def sonuc():
    gel=kos(GEL,'ayri')
    d={ad:kos(KOR,ad) for ad in KOSUL}
    z=d['ayri']['basvuruda_secim'][48]
    n=len(KOR)
    t142=z['kosullu']>=.9*n and z['kosullu']-z['genel']>=.2*n
    gates={k:v['kollar']['kosullu']['gecti'] for k,v in d.items()}
    return dict(T142=t142,T143=gates['ayri'],T144=all(gates.values()),gecis=gates,
                gelistirme=gel,sinama=d,
                ek_ters_yol=kos(range(144600,145112),"ters_yol"),
                kok_sirasi=['tohum']+[c+'_'+k for c in ('kosullu','genel','fark','temkinli')
                                     for k in ('zarar','iki_yon')])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimler gerekli')
    if sys.argv[1:]==['--gelistirme']:
        s=kos(GEL,'ayri')
        print(s['basvuruda_secim'])
        print({c:(m['zarar'],m['iki_yon']) for c,m in s['kollar'].items()})
    else:
        o=sonuc()
        text=json.dumps(o,ensure_ascii=False,separators=(',',':'))+'\n'
        hedef=Path(__file__).resolve().parent/'sonuc'/'kanit.json'
        if hedef.exists():assert hedef.read_text(encoding='utf-8')==text
        else:
            hedef.parent.mkdir(exist_ok=True)
            with hedef.open('x',encoding='utf-8') as f:f.write(text)
        print(o['T142'],o['T143'],o['T144'])
        for ad,k in o['sinama'].items():
            print(ad,{c:(m['zarar'],m['iki_yon']) for c,m in k['kollar'].items()})
