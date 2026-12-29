"""CSV'den öğrenme yararı ve zararı ile protokol sayımlarını ayrı hesaplar."""
from pathlib import Path
from ag04 import yukle,kaydet
import csv,json,random
from collections import Counter,defaultdict
P=Path(__file__).resolve().parent
s=P/'sonuc'
def denetle():
    if not __debug__:raise RuntimeError('Python -O kullanmayın')
    q=json.loads((s/'t160.json').read_bytes())
    dosya=(s/'ornek.av04').read_bytes()
    assert kaydet(*yukle(dosya))==dosya
    for i in range(len(dosya)):
        kotu=bytearray(dosya);kotu[i]^=1
        for p in (bytes(kotu),dosya[:i]):
            try:yukle(p)
            except ValueError:continue
            raise AssertionError('Hatalı kayıt kabul edildi')
    say=defaultdict(Counter);kayip=defaultdict(set);degisim={};an={}
    with (s/'t160.csv').open() as f:
        rr=csv.reader(f);assert next(rr)[15:]==q['adlar']
        for row in rr:
            seed=int(row[0]);ad=row[1];key=(seed,ad)
            no,t,k,m,y,j,ok,i,l,v,son,cam,ek,*a=map(int,row[2:])
            assert len(a)==8 and all(x in (-1,1) for x in a)
            assert i in (2,3,4) and l in (-1,0,1,2) and 0<=j<8
            z=say[key];z['olay']+=1;z['cam']+=int(i==4);z['istek']+=int(l!=-1)
            assert (no,cam,ek)==(z['olay'],z['cam'],z['istek'])
            assert max(cam,ek)<=no//4 and t==(no-1)//10+1
            if t<=16:continue
            z['n']+=1
            for h,e in zip(q['adlar'],a):z[h]+=int(e==ok)
            z['son']+=int(son==y)
            for ix,h in enumerate(q['adlar'][1:],1):
                if a[0]!=a[ix]:z[h+('_fayda' if a[0]==ok else '_zarar')]+=1
            if ad not in q['gecis']:continue
            if not m and k!=son:kayip[key].add(k)
            if m and t==48:degisim[seed,ad,k]=y==son
            if m and t==64:z['iki_yon']+=int(son==y and degisim[seed,ad,k])
    assert len(say)==192
    for t in q['ayrinti']:
        if t['ortam']=='ikiz':continue
        key=(t['n'],t['ortam']);z=say[key]
        assert z['olay']==640 and z['n']==480
        for m in q['adlar']:assert z[m]==t['z'][m]['dogru']
        g=t['z']['canli']
        assert all(z[k]==g[k] for k in ('son','cam','istek'))
        if key[1] in q['gecis']:
            assert z['iki_yon']==g['iki_yon'] and len(kayip[key])==g['hasar']
            assert g['ust'] and g['alt'] and g['w_son'] and t['son_theta']!=q['ayar']['theta']
    sumz=sum((z for (_,ad),z in say.items() if ad in q['gecis']),Counter())
    for h in q['adlar'][1:]:
        assert sumz['canli']-sumz[h]==sumz[h+'_fayda']-sumz[h+'_zarar']==q['farklar'][h]['fark']
    for isim in q['gecis']:
        assert sum(len(k) for (s0,a),k in kayip.items() if a==isim)==q['ortam'][isim]['canli']['hasar']
    def fark(a,b):
        x=[sum(z[a]-z[b] for (n,ad),z in say.items() if n==seed and ad in q['gecis']) for seed in range(16000,16024)]
        r=random.Random(290416)
        f=sorted(sum(r.choices(x,k=24)) for _ in range(10000))
        return [sum(x),f[249],f[9749]]
    sonuc=dict(ana=sumz,satir=sum(z['olay'] for z in say.values()),ret=2*len(dosya),
        aktar_ilk=fark('aktar','ilk'),sifirdan_ilk=fark('sifirdan','ilk'),canli_aktar=fark('canli','aktar'))
    assert sonuc['canli_aktar'][1:]==q['farklar']['aktar']['aralik']
    return sonuc
if __name__=='__main__':print(json.dumps(denetle(),indent=1,ensure_ascii=False))
