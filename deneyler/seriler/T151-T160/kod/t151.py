"""T151 • Önceki 144 yaşamda ne öğrendi? Olay olay yeniden denetim."""
import sys,csv,json
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent
PREC=P.parents[1]/'T141-T150'/'kod'
sys.path.insert(0,str(PREC))
from seri150 import hazirla,evren,kos,ORT
from ogrenci import Ogrenci
def denetle():
    assert __debug__
    c=Counter()
    with (PREC/'sonuc/t150.csv').open() as f:
        rows=csv.reader(f)
        next(rows)
        for n in range(15000,15024):
            b=hazirla(n)
            for ad in ORT:
                t=Ogrenci(b[0],n,'uc')
                nn=t.a.h.net.dump()
                link=t.a.h.alanlar()['bag']
                y,k,_,o,_=kos(n,ad,'uc',b,evren(n,ad,b[1]))
                for s in k:assert list(map(str,s))==next(rows)
                c.update(kosu=1,olay=len(k),puan=y['n'],dogru=y['son'],onarim=y['onarim'],zarar=y['zarar'],
                    ayni_ag=int(nn==o.a.h.net.dump()),ayni_bag=int(link==o.a.h.alanlar()['bag']),
                    degisen_guven=int(t.a.g.dump()!=o.a.g.dump()),ayni_tablo=int(t.a.tahmin==o.a.tahmin))
        assert next(rows,None) is None
    print(json.dumps(c,ensure_ascii=False,indent=1))
if __name__=='__main__':denetle()
