"""Ana sonuçlara dahil edilmeyen iki ek ölçüm. Önceki T140 akışları ve seyrek cevaplar."""
from ogrenci import P,Ogrenci
import seri150 as deney
from collections import Counter,defaultdict
import statistics,json,concurrent.futures

class Esnek(Ogrenci):
    def adim(self,k,c,duyu,eylem):
        sonuc,istek=super().adim(k,c,duyu,eylem)
        eski,v,son,ek,j,act,r,oy,sup,ay=sonuc
        s=self.haf[k]
        if (eski==son and v!=eski and v==s[0] and oy==1 and s[1]>=6
            and min(s[2:5])>=0 and sum(q>0 for q in s[2:5])>=2):
            self.a.b.etkinlestir(k,v)
            self.haf[k]=self.bos()
            sonuc=(eski,v,v,ek,j,act,r,oy,sup,ay)
        # Aynı olayda zaten gönderilmiş istekler bütçeden düşülür.
        return sonuc,istek

def kos(seed):
    bilgi=deney.hazirla(seed);liste=[]
    if seed<15000:
        ortamlar={'t140':deney.evren(seed,'sekiz',bilgi[1])}
        kollar=['t140','uc','ayni','iki','tek']
    else:
        ortak=deney.evren(seed,'bir_kopya',bilgi[1])
        seyrek=deney.evren(seed,'seyrek',bilgi[1])
        ortamlar={'yogun':deney.evren(seed,'onalti',bilgi[1]),'seyrek':seyrek}
        for ad,n in [('seyrek_kopya',1),('iki_kopya',2)]:
            ev=[]
            for e,f in zip(seyrek,ortak):
                assert e[:-1]==f[:-1]
                yollar=[(bek,var,hata,bor[3] if n==1 else i<2)
                    for i,((bek,var,hata,_),bor) in enumerate(zip(e[-1],f[-1]))]
                ev.append((*e[:-1],yollar))
            ortamlar[ad]=ev
        kollar=['uc','iki','esnek']
    for ad,ev in ortamlar.items():
        for kol in kollar:
            deney.Ogrenci=Esnek if kol=='esnek' else Ogrenci
            z,_,_,_,s=deney.kos(seed,ad,kol if kol!='esnek' else 'uc',bilgi,ev)
            liste.append(dict(kok=seed,ortam=ad,kol=kol,sayim=dict(z),ilk_dogru=s))
    deney.Ogrenci=Ogrenci
    return liste

def run():
    toplam=defaultdict(lambda:defaultdict(Counter));gec=defaultdict(lambda:defaultdict(list))
    with concurrent.futures.ProcessPoolExecutor(max_workers=2) as havuz:
        kayit=[d for gr in havuz.map(kos,[*range(14000,14016),*range(15080,15096)]) for d in gr]
    for d in kayit:
        a,b=d['ortam'],d['kol']
        toplam[a][b].update(d['sayim']);gec[a][b].extend(d['ilk_dogru'])
    once=json.loads((P.parents[1]/'T131-T140/sonuclar/T140.json').read_bytes())['toplam']['ortak']['ana']
    a=toplam['t140']['t140']
    for k,v in once.items():assert a['tum_kamera' if k=='tam_kamera' else k]==v,k
    for ad,x in toplam.items():
        for kol,z in x.items():
            z['ortanca']=statistics.median(gec[ad][kol])
            print(ad,kol,*[z[k] for k in ['benzersiz_kayip','iki_yon','istenen','ortanca','son']])
    (P/'sonuc/ek.json').write_text(json.dumps(dict(ek=True,toplam=toplam,kayit=kayit),ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetim gerekli')
    run()
