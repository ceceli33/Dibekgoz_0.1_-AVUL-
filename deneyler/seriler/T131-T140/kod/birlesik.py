"""T138–T140. Simülatöre ait hedefler ve kaynak grupları bu modüle girmez."""
import math,sys,struct,zlib
from pathlib import Path
from array import array
from guven import Guven
from ortak import Ortak
from gecici import Gecici

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'T121-T130'/'kod'))
from deney import S, Hat, paket, SES, WEB, MET, GOR, KAM, beklenti
TUR=(SES,GOR,WEB,MET,KAM)
KOLLAR=('ana','rastgele','sabit','esit','ortaksiz','duyu_rast','soru_rast','erisimsiz','hemen','donuk','guvensiz')
BAS=struct.Struct('<4sBIII4H16f10B')
class Hat140:
    def __init__(self,h,seed,kol='ana'):
        self.h=h
        self.kol=kol
        self.r=seed&0xffffffff
        self.g=Guven()
        self.o=Ortak()
        self.b=Gecici()
        self.hizli=list(range(10))
        self.t=0
        self.kamera=0
        self.erisim=array('f',[.75]*16)
        self.tahmin=[beklenti(h.net,[k],8)[k] for k in S]
        # Her kanalın kayıtlı galerisindeki bayt vektörünü T119 hat yoluyla bir kez çöz.
        # Sadece çalışma önbelleği. Deneme sırasında yalnız istenen kanalı oku.
        self.coz=[]
        for a in TUR:
            self.coz.append({x:S.index(h.oku(paket(a,x,0,0))) for x in h.g[GOR if a==KAM else a]})
    def rast(self):
        self.r=(1664525*self.r+1013904223)&0xffffffff
        return self.r/2**32
    def oku(self,k):
        if self.kol=='hemen':return self.hizli[k]
        if self.kol=='donuk':return k
        return self.b.oku(k)
    def basla(self):
        for k in range(10):self.b.basla(k,k)
    def isle(self,k,c,duyu,deneme):
        if k not in range(10) or c not in (0,1):raise ValueError('Girdi')
        if self.t>=2**32-1:raise OverflowError('Yeni kayıt gerekli')
        self.t+=1
        u,v,s,f,es,rnd=(self.rast() for _ in range(6))
        # Girdi sırası kararlaştırılmadan diğer kanallar okunmaz.
        once=self.oku(k)
        gecici=None if self.kol in ('hemen','donuk') else self.b.aday(k)
        temel={i:self.coz[i][duyu(i)] for i in (0,1)}
        hak=self.kamera<self.t//4
        sec=[2,3,4] if hak else [2,3]
        p=[self.g.olasilik(i,c) for i in range(5)] if self.kol not in ('esit','guvensiz') else [.75]*5
        def bag(i,j):
            if self.kol in ('ortaksiz','esit'):return 0.
            return self.o.bag(i,j,c)
        if self.kol=='sabit':a=4 if self.t%4==0 else 2+self.t%2
        elif self.kol in ('rastgele','duyu_rast') or u<.16:
            a=sec[int(v*len(sec))]
        else:
            def deger(i):
                # Öğrenilen uyum, ilk iki ölçüye bağımlılık ve kamera hakkının fırsat maliyeti.
                d=.5*(bag(i,0)+bag(i,1))
                tut=.065 if i==4 and temel[0]==temel[1] else 0.
                return p[i]-.24*d-tut+.012*((i+self.t)%3)
            a=max(sec,key=deger)
        self.kamera+=int(a==4)
        assert self.kamera<=self.t//4
        temel[a]=self.coz[a][duyu(a)]
        w={}
        for i,ad in temel.items():
            # Aynı adayı savunan iki hata bağımlıysa her bir oy daha az değer taşır.
            baski=sum(bag(i,j) for j,b in temel.items() if i!=j and b==ad)
            w[ad]=w.get(ad,0)+(.08+max(0,2*p[i]-1))/(1+baski)
        w[once]=w.get(once,0)+.13
        if gecici is not None:w[gecici]=w.get(gecici,0)+.055
        aday=max(w,key=w.get)
        ayrim=aday!=once
        t=self.tahmin
        # Erişilebilirlik ve mevcut aday kümesini bölme. İkinci olası soru seçilmez.
        if self.kol=='sabit':j=self.t%8
        elif self.kol in ('rastgele','soru_rast') or s<.08:
            j=int(f*8)
        else:
            tot=sum(w.values())
            def ayir(j):
                q=sum(w[m] for m in w if t[m][j])/tot
                ihtimal=self.erisim[8*c+j] if self.kol!='erisimsiz' else .75
                z=1 if ayrim and t[aday][j]!=t[once][j] else 0
                return ihtimal*(4*q*(1-q)+z*.75+.075)
            j=max(((i+int(es*8))%8 for i in range(8)),key=ayir)
        act=t[aday][j]
        sonuc=deneme(j,act)
        if sonuc not in (None,0,1):raise ValueError('Ödül')
        h=8*c+j
        self.erisim[h]+=.18*(float(sonuc is not None)-self.erisim[h])
        oy=0
        if sonuc is not None:
            uyum={i:int((t[ad][j]==act)==bool(sonuc)) for i,ad in temel.items()}
            for i,x in uyum.items():self.g.gozle(i,c,x)
            self.o.gozle(c,uyum)
            if not ayrim or t[once][j]!=act:oy=1 if sonuc else -1
        if self.kol=='hemen':
            if oy==1:self.hizli[k]=aday
        elif self.kol!='donuk':
            self.b.oner(k,aday,self.t)
            self.b.kanit(k,self.t,oy)
        return (once,aday,self.oku(k),a,j,act,sonuc,oy,
                int(sonuc is not None and t[once][j]!=act and sonuc==1),
                int(sonuc is not None and len({t[l][j] for l in w})>1))
    def dump(self):
        parts=(self.h.dump(),self.g.dump(),self.o.dump(),self.b.dump())
        data=BAS.pack(b'AV14',KOLLAR.index(self.kol),self.t,self.kamera,self.r,
                      *map(len,parts),*self.erisim,*self.hizli)+zlib.compress(b''.join(parts),9)
        return data+struct.pack('<I',zlib.crc32(data))
    @classmethod
    def restore(cls,raw):
        if type(raw)!=bytes or not BAS.size+4<len(raw)<=65536 or zlib.crc32(raw[:-4])!=int.from_bytes(raw[-4:],'little'):
            raise ValueError('Kayıt bütünlüğü')
        m,k,t,cam,r,*tail=BAS.unpack_from(raw)
        u=tail[:4]
        q=tail[4:20]
        fast=tail[20:]
        if m!=b'AV14' or k>=len(KOLLAR) or cam>t//4 or sum(u)>65536 or any(not 0<=x<=1 for x in q) or max(fast)>9:
            raise ValueError('Kayıt biçimi')
        z=zlib.decompressobj()
        try:buf=z.decompress(raw[BAS.size:-4],sum(u)+1)
        except zlib.error as e:raise ValueError('Bozuk veri') from e
        if len(buf)!=sum(u) or not z.eof or z.unused_data:raise ValueError('Boyut')
        views=[];pos=0
        for n in u:
            views.append(buf[pos:pos+n]);pos+=n
        y=cls(Hat.restore(views[0]),r,KOLLAR[k])
        y.g=Guven.restore(views[1])
        y.o=Ortak.restore(views[2])
        y.b=Gecici.restore(views[3])
        y.erisim=array('f',q);y.hizli=fast;y.t=t;y.kamera=cam
        for a in range(10):assert y.b.oku(a) in range(10)
        return y
