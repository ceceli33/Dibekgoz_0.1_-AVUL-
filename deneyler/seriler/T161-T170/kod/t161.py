"""T161 • T160'ı yeniden puanla ve kısa bozulmayı kalıcı kayıptan ayır."""
from pathlib import Path
import sys,json,csv
from collections import Counter,defaultdict
K=Path(__file__).resolve().parent
ONCE=K.parents[1]/'T151-T160'/'kod'/'sonuc'
def calis():
    q=json.loads((ONCE/'t160.json').read_text())
    yer=defaultdict(list)
    for r in csv.DictReader((ONCE/'t160.csv').open()):
        if r['ortam'] in q['gecis'] and int(r['tur'])>16 and not int(r['hareket']):
            yer[r['ortam'],r['kok'],r['adres']].append(r['bellek']!=r['adres'])
    assert len(yer)==720
    o=defaultdict(Counter)
    for (ad,n,k),s in yer.items():
        assert len(s)==48
        z=o[ad]
        z['hasar']+=any(s);z['tek']+=sum(s)==1;z['sonunda']+=s[-1]
        z['yanlis_okuma']+=sum(s);z['yeni_baslayan']+=sum(v and not u for u,v in zip([False]+s,s))
    for ad,z in o.items():assert z['hasar']==q['ortam'][ad]['canli']['hasar']
    print(json.dumps(dict(sure=o),indent=1))
if __name__=='__main__':calis()

