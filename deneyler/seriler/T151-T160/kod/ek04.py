"""Ek keşif. Ana t160 verisine yazmaz. Sabit sözlük ve yavaş okuma."""
from t160 import *
from array import array
from ag04 import sicak

def olay(n):
    b=baslat(n)
    s=[]
    for ad in ORT:
        g={'canli':modeller(b[2],H,A)['canli']}
        rows=akis(n,ad,b,g,ara=True)[1]
        s.append((ad,[tuple(row[k] for k in (3,4,5,6,12)) for row in rows]))
    return s

def oku(rows,hiz):
    bellek=[array('f',sicak(k)) for k in range(10)]
    z=Counter();sabit=set();orta={}
    for t,k,m,y,v in rows:
        w=bellek[k]
        for j in range(10):w[j]+=hiz*((j==v)-w[j])
        cevap=en(w)
        if t<=16:continue
        z['n']+=1;z['son']+=cevap==y
        if not m and cevap!=k:sabit.add(k)
        if m and t==48:orta[k]=cevap==y
        if m and t==64:z['iki_yon']+=orta[k] and cevap==y
    assert sum(len(b.tobytes()) for b in bellek)==400
    z['hasar']=len(sabit)
    return z

def test(iz,a):
    sonuc={ad:topla(oku(rows,a) for dunya in iz for d,rows in dunya if d==ad) for ad in ORT}
    gecti=[ad for ad,z in sonuc.items() if 20*z['hasar']<=5*len(iz) and 10*z['iki_yon']>=35*len(iz)]
    return dict(hiz=a,ortam=sonuc,gecis=gecti,toplam=topla(sonuc.values()))

if __name__=='__main__':
    assert __debug__
    with cf.ProcessPoolExecutor(4) as pool:
        gel=list(pool.map(olay,range(15900,15906)))
        ana=[test(gel,a) for a in (.04,.05,.06,.07,.08,.09,.1,.12,.14,.16,.18,.2,.3,.6)]
        sec=max(ana,key=lambda d:(len(d['gecis']),d['toplam']['son']))
        yaz('ek_ayar.json',dict(tarama=ana,hiz=sec['hiz']))
        print('Seçim',sec,flush=True)
        sin=list(pool.map(olay,range(26000,26024)))
        ek={t:test(sin,h) for t,h in [('ilk',1.),('sabit',0.),('yavas',sec['hiz'])]}
        yaz('ek_son.json',ek)
        print(ek)
