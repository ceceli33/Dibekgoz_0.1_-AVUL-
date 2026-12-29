"""Öğrenmeden bağımsız satır denetimi."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,json
K=Path(__file__).resolve().parent
def denetle():
    if not __debug__:raise RuntimeError('Python -O kullanmayın')
    q=json.loads((K/'sonuc/t170.json').read_bytes())
    g=defaultdict(Counter);bozuk=defaultdict(set);ok={};iz={}
    with (K/'sonuc/t170.csv').open() as f:
        for v in csv.DictReader(f):
            ad=v.pop('ortam')
            n,no,t,k,m,y,aday,kan,j,l,kam,ek,truth,a,r,e,s,h,eight=map(int,list(v.values())[:19])
            for a0 in ('onerme','hiz','aktarim','tekrar'):assert 0<=float(v[a0])<=1
            key=n,ad;adr=n,ad,k
            z=g[key];z['soru']+=1;z['kamera']+=kan==4;z['istenen']+=l>=0
            assert (no,kam,ek)==(z['soru'],z['kamera'],z['istenen']) and max(kam,ek)<=no//4
            assert iz.get(adr,k)==e and (no-1)//10+1==t
            assert 0<=j<8 and kan in (2,3,4) and l in (-1,0,1,2) and truth in (-1,1)
            iz[adr]=s
            if t<=16:continue
            z['eylem']+=truth==a;z['sekiz']+=eight;z['odul']+=a==r;z['mevcut']+=r!=0
            z['son']+=y==s;z['once']+=y==e;z['hizli']+=y==h
            if m:
                if t==48:ok[adr]=y==s;z['degisim']+=y==s
                if t==64:z['donus']+=y==s;z['iki_yon']+=y==s and ok[adr]
            else:
                if s!=k:bozuk[key].add(k);z['yanlis']+=1
                if t==64:z['sonunda']+=s!=k
    assert len(g)==144
    for r in q['ayrinti']['canli']:
        key=r['n'],r['ad'];z=g[key];z['hasar']=len(bozuk[key])
        assert z['soru']==640 and all(r[k]==v for k,v in z.items())
    for m,d in q['ayrinti'].items():
        t=q['sayim'][m]
        for ad,r in t['ortam'].items():
            assert len({x['n'] for x in d if x['ad']==ad})==24
            assert all(sum(x[k] for x in d if x['ad']==ad)==v for k,v in r.items())
            assert (ad in t['gecis'])==(r['hasar']<=6 and r['iki_yon']>=84)
        assert all(sum(r[k] for r in t['ortam'].values())==v for k,v in t['toplam'].items())
    assert q['ikiz']==24 and q['ust_kosu']==144 and max(q['boy'])<8193
    from t170 import yukle
    b=(K/'sonuc/ornek.ag17').read_bytes()
    _,p,o=yukle(b)
    assert all(len(w)==10 for w in p[3:])
    for i in range(len(b)):
        x=bytearray(b);x[i]^=1
        for v in (x,b[:i]):
            try:yukle(v)
            except ValueError:continue
            raise AssertionError(i)
    return dict(olay=144*640,puan=144*480,ret=2*len(b),satir=sum(g.values(),Counter()),ornek=len(b))
if __name__=='__main__':print(json.dumps(denetle(),indent=1))

