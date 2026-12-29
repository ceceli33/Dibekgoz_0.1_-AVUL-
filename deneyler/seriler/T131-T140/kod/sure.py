"""T140 sonrasındaki keşif. Denetim sonuçlarına karışmayan ayrı, kapalı döngü."""
import json, statistics, random
from collections import Counter,defaultdict
from akis import Hat140, akim, egit, sunum, ac, S, ozetle
from gecici import Gecici

class Aralik(Gecici):
    def __init__(self,yontem):
        super().__init__()
        self.yontem=yontem
        self.son=[False]*10
        self.saat=[0]*10
        self.yas=[{} for _ in range(10)]
    def kanit(self,k,olay,yon):
        d=self._d[k]
        assert d.olay==olay and d.bekleyen in range(10)
        self.saat[k]+=1
        v=d.bekleyen
        destek=(yon==1 and v!=d.etkin)
        if self.yontem=='seyrek':
            if destek and self.son[k]:yon=0
            self.son[k]=destek and yon==1
        if self.yontem=='bekle' and destek:
            # Yalnızca altıncı oyu beklet. Aynı aday en az 9 ayrı ziyarete yayılmalı.
            p=next((x.puan for x in d.rakip if x.deger==v),0)
            if p>=5 and self.saat[k]-self.yas[k][v]<8:yon=0
        assert super().kanit(k,olay,yon)
        self.yas[k]={x.deger:self.yas[k].get(x.deger,self.saat[k]) for x in d.rakip}
        return True

def ortam(seed,uzun,tablo):
    r=random.Random(seed*1009)
    r.sample(range(10),5)
    alt={k:(k+r.randrange(1,10))%10 for k in range(10)}
    sonuc=[]
    for tur,k,c,m,y,ids,geri in akim(seed,'kopya',tablo):
        if not m and 33<=tur<=32+uzun:
            ids=[alt[k]]*5
            geri=[None if o is None else o^tablo[k][j]^tablo[alt[k]][j] for j,o in enumerate(geri)]
        sonuc.append((tur,k,c,m,y,ids,geri))
    if uzun==8:assert sonuc==akim(seed,'ortak',tablo)
    return sonuc

def dene(seed,b,ev,h,data):
    a=Hat140(h,seed*17+3,'ana')
    if b!='ana':a.b=Aralik(b)
    a.basla()
    satir=[];bul={}
    for t,k,c,m,y,ids,geri in ev:
        def olc(i):return data[i][ids[i]]
        def sor(j,eylem):return None if geri[j] is None else int(eylem==geri[j])
        eski,ilk,son,ek,j,x,odul,oy,sup,bil=a.isle(k,c,olc,sor)
        satir.append([seed,'sure',t,k,c,m,y,eski,ilk,son,ek,j,x,-1 if odul is None else odul,oy,sup,bil])
        if m and 33<=t<=48 and son==y:bul.setdefault(k,t-32)
    p=ozetle(satir)
    return dict(p),list(bul.values())+[17]*(5-len(bul))

def calis():
    kayit=[];top=defaultdict(lambda:defaultdict(Counter))
    sur=defaultdict(lambda:defaultdict(list))
    for seed in range(14080,14096):
        ag,gt,n=egit(seed,8)
        g=sunum(ag.h);data=[[ac(g[k][i])[1] for k in S] for i in range(5)]
        for u in (0,4,8,12,16,32):
            ev=ortam(seed,u,[gt[x] for x in S])
            for b in ('ana','seyrek','bekle'):
                z,gec=dene(seed,b,ev,ag.h,data)
                kayit.append(dict(kok=seed,sure=u,yontem=b,ozet=z,ilk_dogru=gec))
                top[u][b].update(z);sur[u][b].extend(gec)
    for u in top:
        for b in top[u]:
            top[u][b]['ortanca']=statistics.median(sur[u][b])
            top[u][b]['gecikme_17_dahil']=statistics.mean(sur[u][b])
    print(json.dumps(dict(kesif=True,bulunamadi=17,toplam=top,kayit=kayit),ensure_ascii=False,indent=1))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimler kapalı')
    calis()
