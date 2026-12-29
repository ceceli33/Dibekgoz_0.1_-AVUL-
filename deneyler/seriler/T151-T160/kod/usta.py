"""T155–T157. İkili eylem, öğrenen hız. Yalnız CPU ve Python standart kitaplığı."""
from math import exp,log
from pathlib import Path
from random import Random
from collections import Counter
import json

K,T,W=12,144,16
GEL=range(15500,15508)
SIN=range(15800,15832)
ILK=range(15700,15732)
KOSUL=('temiz','karisik','durgun','kopya','gercek','esit','degis')
IZ=('sabit','ilk','ayarli','ogren','ters','yerel','ters_yerel','aktar')

class Ag:
    """x tek sıcak adres. Eylem skorları w·x ve −w·x. Öğrenciye gizli durum verilmez."""
    def __init__(self,w,tip,hiz):
        self.w=w[:]
        self.tip=tip
        self.hiz=hiz
        self.son=[0]*K
        self.iz=[None]*K
        self.q=[[log(.2/.8),0.,0.] for _ in range(K if tip.endswith("yerel") else 1)]
        self.g=0
        self.d=0
        self.e=0

    def karar(self,k):return 1 if self.w[k]>0 else -1

    def ogren(self,k,a,odul):
        y=a if odul else -a
        w=self.w[k]
        if self.tip=='sabit':return
        if self.tip in ('ogren','ters','yerel','ters_yerel','aktar'):
            i=k if self.tip.endswith('yerel') else 0
            # Şimdiki geri bildirim, aynı adresin son güncellemesini değerlendirir.
            # θ için sadece bir adım geriye türev. Eski türev olay gerçekleşirken kaydedildi.
            z=self.iz[k]
            if z is not None and self.tip!='aktar':
                d=.35*(y-w)*(1 if not self.tip.startswith('ters') else -1)
                q=[max(-6.,min(6.,p+d*r)) for p,r in zip(self.q[i],z)]
                self.g+=int(q!=self.q[i])
                self.q[i]=q
            f=(1.,self.son[k]*y,w*y)
            v=sum(p*r for p,r in zip(self.q[i],f))
            h=1./(1.+exp(-v))
            self.iz[k]=tuple((y-w)*h*(1.-h)*r for r in f)
            self.son[k]=y
        else:
            h=.2 if self.tip=='ilk' else self.hiz
        self.w[k]+=h*(y-w)
        self.d+=int(self.w[k]!=w)
        self.e+=int(a!=self.karar(k))

def dunya(seed,ad):
    r=Random(seed)
    ilk=[r.choice((-1,1)) for _ in range(K)]
    hareket=set(r.sample(range(K),K//2))
    rows=[]
    for t in range(T):
        for k in r.sample(range(K),K):
            yer=(k in hareket) ^ (ad=='degis' and t>=5*W)
            deg=yer and t//W%2==1
            hedef=ilk[k]*(-1 if deg and ad not in ('durgun','kopya') else 1)
            p=0 if ad=='temiz' else (.25 if ad=='durgun' or (ad in ('karisik','degis') and not yer) else .08)
            if ad=='esit':p=.17
            # İki ortamda bütün görünen bilgiler eş. Gizli doğrular kimi olaylarda farklı.
            y=ilk[k]*(-1 if deg and ad!='durgun' else 1)*(-1 if r.random()<p else 1)
            rows.append((t,k,hedef,y,yer))
    return ilk,rows

def kos(ilk,rows,tip,hiz):
    net=Ag(ilk,tip,hiz)
    if tip=='aktar':net.q=[hiz[:]]
    z=Counter()
    ham=bytearray()
    for t,k,dogru,gorunen,yer in rows:
        a=net.karar(k)
        ham.append(int(a>0))
        if t>=W:
            z['dogru']+=int(a==dogru)
            if yer:
                z['ilk4' if t%W<4 else 'son12']+=int(a==dogru)
                z['donus' if t//W%2==0 else 'ayrilma']+=int(a==dogru)
            else:z['sabit_hata']+=int(a!=dogru)
        net.ogren(k,a,int(a==gorunen))
    z.update(w_deg=net.d,ust_deg=net.g,anlik_karar_deg=net.e)
    return z,ham[W*K:],net

def dene():
    gel=[dunya(s,'karisik') for s in GEL]
    deger={str(i/20):sum(kos(*d,'ayarli',i/20)[0]['dogru'] for d in gel) for i in range(21)}
    h=float(max(deger,key=deger.get))
    q=[v for d in gel for v in kos(*d,'yerel',h)[2].q]
    ort=[sum(v)/len(q) for v in zip(*q)]
    o=dict(k=K,t=T,isinma=W,gelistirme=[GEL.start,GEL.stop-1],sinama=[SIN.start,SIN.stop-1],
           ayar=deger,hiz=h,aktar=ort,karar=(T-W)*K*len(SIN),olay=T*K*len(SIN),kosullar={})
    o['kesif']={ad:{i:sum(kos(*dunya(s,ad),i,h)[0]['dogru'] for s in ILK)
                    for i in IZ[:5]} for ad in KOSUL[:5]}
    for ad in KOSUL:
        toplam={i:Counter() for i in IZ}
        c={i:Counter() for i in IZ if i!='yerel'}
        ayrinti=[]
        for s in SIN:
            d=dunya(s,ad)
            b={i:kos(*d,i,ort if i=='aktar' else h) for i in IZ}
            for i in IZ:toplam[i].update(b[i][0])
            for i in c:
                fark=b['yerel'][0]['dogru']-b[i][0]['dogru']
                deg=sum(a!=v for a,v in zip(b['yerel'][1],b[i][1]))
                assert (deg+fark)%2==0
                c[i].update(degisen=deg,yarar=(deg+fark)//2,zarar=(deg-fark)//2,
                            ustun=int(fark>0),esit=int(fark==0),geri=int(fark<0))
            if ad=='gercek':
                for i in ('yerel','ogren'):
                    a=kos(*dunya(s,'kopya'),i,h)
                    assert a[1]==b[i][1] and a[2].__dict__==b[i][2].__dict__
            ayrinti.append(dict(tohum=s,dogru={i:b[i][0]['dogru'] for i in IZ},
                               son_q0=[round(v,5) for v in b['yerel'][2].q[0]]))
        o['kosullar'][ad]=dict(toplam=toplam,yerel_karsilastir=c,ayrinti=ayrinti)
    return o

if __name__=='__main__':
    o=dene()
    metin=json.dumps(o,ensure_ascii=False,indent=1,sort_keys=True)+'\n'
    p=Path(__file__).resolve().parent/'sonuc'/'usta.json'
    if p.exists():
        if p.read_text(encoding='utf8')!=metin:raise RuntimeError('Ölçüm değişti')
    else:
        with p.open('x',encoding='utf8') as f:f.write(metin)
    print('T155–157 doğrulandı')
