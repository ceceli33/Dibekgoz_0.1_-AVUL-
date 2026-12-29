"""Yalnızca yerel doğrulama. İlk karar, kalıcı anı ve yazımlar ayrı hesaplanır."""
import json,statistics,csv,sys
from collections import Counter,defaultdict
from ogrenci import P,Ogrenci
def veri(k):
    return json.loads((P/'sonuc'/(k+'.json')).read_bytes())

def ozet_kontrol(n):
    r=veri('t'+str(n))
    h=defaultdict(Counter);durum={};kayip=defaultdict(set)
    degisim={};gider=defaultdict(Counter)
    with (P/'sonuc'/f't{n}.csv').open() as f:
        for x in csv.DictReader(f):
            ad=x.pop('ortam')
            seed,t,k,c,m,y,e,v,s,i,j,a,od,oy,it,ay,yol,istek,kam=map(int,x.values())
            fkey=(seed,ad);addr=(*fkey,k)
            assert durum.get(addr,k)==e and 0<=v<10 and i in (2,3,4)
            durum[addr]=s
            q=gider[fkey];q.update(n=1,cam=int(i==4),ek=int(yol!=-1))
            assert (q['cam'],q['ek'])==(kam,istek) and max(kam,istek)<=q['n']//4
            assert (q['n']-1)//10==t-1
            if yol!=-1:assert yol in (0,1,2) and od==1 and oy==1 and v!=e
            if t<=16:continue
            z=h[ad]
            z['n']+=1;z['ilk']+=v==y;z['son']+=s==y;z['eski']+=e==y;z['ilk_kayit']+=k==y
            z['onarim']+=s!=e and s==y;z['zarar']+=s!=e and e==y;z['yazdi']+=s!=e
            z['hata_fark']+=it and e!=y;z['yanlis_alarm']+=it and e==y
            if not m:
                assert y==k
                if s!=k:kayip[ad].add(addr)
                if t==64:z['son_saglam']+=s==y
            elif t==48:
                z['degisim']+=s==y;degisim[addr]=s==y
            elif t==64:
                z['donus']+=s==k;z['iki_yon']+=s==k and degisim[addr]
    assert all(g['n']==640 for g in gider.values())
    assert len(gider)==r['baslangic']*len(r['toplam'])
    for ad,o in r['toplam'].items():
        z=h[ad];z['benzersiz_kayip']=len(kayip[ad])
        z['tum_kamera']=sum(g['cam'] for (_,a),g in gider.items() if ad==a)
        z['istenen']=sum(g['ek'] for (_,a),g in gider.items() if ad==a)
        assert all(u==o['uc'].get(k,0) for k,u in z.items())
        assert z['n']==480*r['baslangic']
        for y,q in o.items():
            vals=[g for g in r['kayit'] if g['ortam']==ad and g['kol']==y]
            assert len(vals)==len({v['kok'] for v in vals})==r['baslangic']
            toplam=sum((Counter(v['ozet']) for v in vals),Counter())
            toplam['ortanca']=statistics.median(m for v in vals for m in v['ilk_dogru'])
            assert Counter(q)==toplam
        u=5*r['baslangic']
        gec=z['benzersiz_kayip']<=.05*u and min(z[k] for k in ('degisim','donus','iki_yon'))>=.7*u
        assert gec==all(r['kosullar'][ad].values()) and r['boy_max']<=8192
    assert sum(all(k.values()) for k in r['kosullar'].values())==r['gecti']
    assert all(g['kayit_ayni'] and g['karar']==640 and g['ilk_degisim']<=g['ikinci_kayip']
               and g['ikinci_degisim']<=g['ilk_kayip'] for g in r['ikiz'])
    return dict(olay=len(gider)*640,puan=sum(z['n'] for z in h.values()),ortam=h,gecis=r['gecti'])

def kontrol():
    assert veri('t141')['tekrar']['benzersiz_kayip']==69
    ka=veri('kanit');ko=veri('koruma')['ayri']
    assert ka['T142'] and ka['T143'] and not ka['T144']
    assert sum(k['kol']['temkin']['gecti'] for k in ko.values())==2
    assert len(ko)==7 and ko['kopya']['ayni_girdi']==512
    s={str(n):ozet_kontrol(n) for n in range(148,151)}
    assert len(veri('t150')['ikiz'])==24
    assert s['150']['puan']==69120
    ek=veri('ek');assert len(ek['kayit'])==16*(5+4*3)
    for ad,x in ek['toplam'].items():
        for kol,z in x.items():
            vals=[r for r in ek['kayit'] if r['ortam']==ad and r['kol']==kol]
            assert len(vals)==16
            top=sum((Counter(r['sayim']) for r in vals),Counter())
            top['ortanca']=statistics.median(i for r in vals for i in r['ilk_dogru'])
            assert Counter(z)==top
    assert [ek['toplam']['t140'][x]['benzersiz_kayip'] for x in ('t140','uc','ayni')]==[69,0,74]
    buf=(P/'ornek.av15').read_bytes()
    o=Ogrenci.restore(buf)
    assert o.a.t==640 and o.dump()==buf and not o.istenen
    for i in range(len(buf)):
        for b in (buf[:i],buf[:i]+bytes([buf[i]^1])+buf[i+1:]):
            try:Ogrenci.restore(b)
            except ValueError:continue
            raise AssertionError('Bozuk veri kabul edildi')
    return dict(ana='T90',aday='T150',kayit_bayt=len(buf),ret=len(buf)*2,denetim=s)
if __name__=='__main__':
    if not __debug__:raise ValueError('Python -O kullanmayın')
    d=kontrol()
    if '--json' in sys.argv:print(json.dumps(d,ensure_ascii=False,indent=1))
    else:
        print('T141–T150 doğrulandı. 92.160 T150 olayı, 69.120 puanlı karar. T90 korunuyor.')
