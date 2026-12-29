"""T141–T150. Kararları toplu veriden yeniden hesaplar. Yalnız standart Python."""
from pathlib import Path
from collections import Counter
import json

if not __debug__:
    raise SystemExit('Denetimler kapalı. Python -O kullanmayın.')
base=Path(__file__).resolve().parent/'sonuclar'
d={n:json.loads((base/f'T{n}.json').read_bytes()) for n in range(141,151)}
assert all(x['stage']==n for n,x in d.items())
s=d[141]['tekrar']
assert d[141]['ana']=='T90' and d[141]['baslangic']==16
assert (s['benzersiz_kayip'],s['iki_yon'],s['son_saglam'])==(69,76,80)
x=d[142]['secimler']['48']
assert d[142]['dunya']==512 and (x['kosullu'],x['fark'],x['genel'])==(510,512,218)
assert d[142]['gecti'] and d[143]['gecti'] and not d[144]['gecti']
assert d[143]['kollar']['kosullu']==d[144]['ortamlar']['ayri']
assert len(d[144]['ortamlar'])==8
for v in d[144]['ortamlar'].values():
    assert v['sabit']==v['degisen']==2560
    assert v['gecti']==(20*v['zarar']<=v['sabit'] and 10*v['iki_yon']>=7*v['degisen'])
assert d[144]['ortamlar']['devir']['zarar']==2542
for t in range(145,148):
    a=d[t]['ortamlar']
    assert len(a)==(1 if t==145 else 3)
    for x in a.values():
        z=x['temkin']
        assert x['cift']==z['sabit']==z['degisen']==512
        assert z['gecti']==all(z['hedef'].values())
        assert z['hedef']==dict(sabit=20*z['sabit_bozulan']<=z['sabit'],
            iki_yon=10*z['iki_yon']>=7*z['degisen'],
            sahte_donus=z['donus_son']>0 and 20*z['son_tekrar_hasar']<=z['donus_son'],
            kapsama=20*z['tum_sus']<=z['tum_olay'],
            baski=4*z['baski_hata']+2*z['baski_sus']<=z['baski_olay'])
    assert sum(x['temkin']['gecti'] for x in a.values())==d[t]['gecis']==int(t<147)
assert d[147]['ortamlar']['kopya']['ayni_girdi']==512
for t in range(148,151):
    x=d[t]
    n=x['baslangic']
    assert n==(24 if t==150 else 4) and x['ikiz_sayisi']==(0 if t==148 else n)
    assert len(x['toplam'])==(3 if t==148 else 6)
    assert x['karar']==480*n*len(x['toplam'])
    assert 0<x['boy_min']<=x['boy_max']<=8192
    karar={}
    for ad,v in x['toplam'].items():
        assert len(v)==(4 if t==148 else 8)
        for z in v.values():
            assert z['n']==480*n==z['web']+z['metin']+z['kamera']
            assert z['sabit']==z['degisen']==5*n and z['ilk_kayit']==400*n
            assert z['iki_yon']<=min(z['degisim'],z['donus'])
            assert z['suphe']==z['hata_fark']+z['yanlis_alarm']
            assert z['yazdi']==z['onarim']+z['zarar']+z['diger_yanlis']
            assert z['son']==z['eski']+z['onarim']-z['zarar']
            assert max(z['tum_kamera'],z.get('istenen',0))<=160*n
        z=v['uc']
        karar[ad]=dict(koruma=z['benzersiz_kayip']*20<=5*n,degisim=10*z['degisim']>=35*n,
            donus=10*z['donus']>=35*n,iki_yon=10*z['iki_yon']>=35*n,
            kota=max(z['tum_kamera'],z.get('istenen',0))<=160*n,boy=x['boy_max']<=8192)
    assert karar==x['kosullar']
    assert sum(all(v.values()) for v in karar.values())==x['gecti']==(3 if t==148 else 4)
    print(f"T{t} • {x['gecti']}/{len(karar)}")
a=sum((Counter(v['uc']) for v in x['toplam'].values()),Counter())
assert (a['n'],a['ilk'],a['eski'],a['son'],a['ilk_kayit'])==(69120,55109,55913,57211,57600)
assert (a['hata_fark'],a['onarim'],a['zarar'])==(9349,1417,119)
assert x['toplam']['seyrek']['uc']['iki_yon']==44
assert x['toplam']['tam']['uc']['benzersiz_kayip']==119
assert [x['ek']['t140'][m]['benzersiz_kayip'] for m in ('t140','uc','ayni')]==[69,0,74]
print('T141–T150 doğrulandı. Araştırma sürümü. Son kabul T90.')
