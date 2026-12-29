"""T131–T140 sayımlarından deney kararını yeniden hesaplar. Yalnız standart Python."""
from pathlib import Path
from collections import Counter
import json

if not __debug__:
    raise SystemExit('Denetimler kapalı. Python -O kullanmayın.')
base=Path(__file__).resolve().parent/'sonuclar'
d={n:json.loads((base/f'T{n}.json').read_bytes()) for n in range(131,141)}
assert all(s['stage']==n for n,s in d.items())
assert d[131]['onceki_karsilastirma']==96000 and d[131]['son_kabul']=='T90'
s=d[132]['olcum']['duragan_son512']
assert s['ag']['dogru']==7799 and s['sayac']['dogru']==7806
assert d[132]['gecti'] and not d[133]['gecti']
assert d[133]['olcum']['ortak_ters_son512']['ag']['dogru']==14
assert d[134]['olcum']['uc']['dogru_bag']==96 and not d[134]['olcum']['dis_sapma']['dogru_bag']
v=d[135]['olcum']['uc']
assert (v['esit'],v['ogrenilmis'],v['n'])==(12816,15407,16384)
assert d[136]['olcum']['dizi']==3**6 and d[136]['olcum']['erken']==0
assert d[137]['olcum']['kosullar']['dort_tur']['gecici']['sabit_bozulan_64']==263
all_counts=Counter()
for t in range(138,141):
    x=d[t]
    n=x['baslangic']
    assert x['ogrenme']==80*n-int(t==139) and x['reset_testi']==len(x['toplam'])
    y={}
    for ortam,v in x['toplam'].items():
        assert len(v)==(6 if t==138 else 11)
        for z in v.values():
            assert z['n']==480*n==z['web']+z['metin']+z['kamera']
            assert z['tam_kamera']<=160*n
            assert z['yazdi']==z['onarim']+z['zarar']+z['diger_yanlis']
            assert z['suphe']==z['hata_fark']+z['yanlis_alarm']
            assert z['degisen']==z['sabit']==5*n
            assert z['iki_yon']<=min(z['degisim'],z['donus'])
        z=v['ana']
        all_counts.update(z)
        y[ortam]=dict(ilk=50*(z['ilk']-v['rastgele']['ilk'])>=z['n'],
                    koruma=20*z['benzersiz_kayip']<=z['sabit'],
                    degisim=10*z['degisim']>=7*z['degisen'],
                    donus=10*z['donus']>=7*z['degisen'],butce=z['tam_kamera']<=160*n)
    assert y==x['kosul']
    assert sum(all(v.values()) for v in y.values())==x['gecis']
    assert x['uygun']==(x['boy_max']<=8192 and x['gecis']==len(y))
    print(f"T{t} • {x['gecis']}/{len(y)}")
assert not y['ortak']['koruma'] and not d[140]['uygun']
assert all(all_counts[k]==n for k,n in d[140]['capraz']['toplam'].items())
v=d[140]['toplam']
a=sum((Counter(s['ana']) for s in v.values()),Counter())
assert a['n']==38400 and d[140]['sabit_cevap']==32000
assert (a['ilk'],a['son'],a['zarar'],a['onarim'])==(33585,31768,69,833)
assert v['baski']['ana']['benzersiz_kayip']==0 and v['ortak']['ana']['benzersiz_kayip']==69
assert sum(z['guvensiz']['ilk'] for z in v.values())==34184
assert d[140]['ek_ikiz']==[5,5,1]
assert [d[140]['ek_sure'][u]['bekle']['benzersiz_kayip'] for u in ('8','12')]==[0,77]
print('T140 araştırma sürümü. Son kabul T90.')
