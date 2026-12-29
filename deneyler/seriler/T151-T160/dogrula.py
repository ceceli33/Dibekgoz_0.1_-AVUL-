"""T151–T160 toplu ölçümlerinden kararı denetler. Dosya yazmaz."""
import json
from pathlib import Path

if not __debug__:
    raise SystemExit('Denetimler kapalı. Python -O kullanmayın.')
base = Path(__file__).resolve().parent/'sonuclar'
d = {n: json.loads((base/f'T{n}.json').read_bytes()) for n in range(151,161)}
assert all(s['stage'] == n for n,s in d.items())
p = d[151]
assert p['kosu'] == p['ayni_ag'] == p['ayni_bag'] == p['degisen_guven'] == p['ayni_tablo'] == 144
assert p['olay'] == 640*p['kosu'] and p['puan'] == 480*p['kosu']
assert (p['dogru'], p['onarim'], p['zarar']) == (57211,1417,119)
x = d[152]['olcum']['48']
assert (x['n'], x['birlesik'], x['oy'], x['ses']) == (640,550,575,603)
x = d[153]['olcum']
assert (x['1']['birlesik'], x['1']['sekiz_acik'], x['2']['birlesik']) == (640,512,1)
x = d[154]['olcum']
assert x['tek_yalan']['uzlasi']['sabit_hasar'] == 0 and x['cift_yalan']['uzlasi']['sabit_hasar'] == 240
assert x['degisim']['uzlasi']['degisim_son'] == x['degisim']['uzlasi']['donus_son'] == 240
for n, ad, kol, fark in ((155,'temiz','ogren',1152), (156,'karisik','yerel',1046), (157,'degis','yerel',-678)):
    x = d[n]['olcum'][ad]['toplam']
    assert d[n]['karar'] == 49152 and x[kol]['dogru'] - x['ayarli']['dogru'] == fark
x = d[158]['tarama']
assert x['gec_0.6']['dogru'] > x['canli']['dogru'] > x['sabit_0.6']['dogru']
x = d[159]['tarama']
assert max(range(4),key=lambda i:x[str(i)]['dogru']) == d[159]['sec'] == 1
s = d[160]
a = s['ana']['canli']
b = s['denetim']['ana']
assert len(s['ana']) == 8 and s['ust_degisimi'] == 144 and s['ikiz'] == 24
assert a['n'] == 69120 and a['dogru'] == 63963 and a['hasar'] == 215 and a['iki_yon'] == 615
assert (a['alt'], a['ust'], s['boy']) == (43457,6738,3384)
ort = set(s['gecis'])
assert ort == {'olagan','sekiz','onalti','bir_kopya','seyrek','tam'}
for k in ('n','dogru','son','hasar','iki_yon','cam','istek','alt','ust'):
    assert sum(s['ortam'][m][k] for m in ort) == a[k]
for m,v in s['ana'].items():
    assert v['dogru'] == b[m] and v['n'] == a['n']
    if m != 'canli':
        fark = a['dogru'] - v['dogru']
        assert fark == b[m+'_fayda'] - b[m+'_zarar'] == s['farklar'][m]['fark']
assert s['denetim']['canli_aktar'] == [33,-47,109]
assert s['farklar']['aktar']['aralik'] == [-47,109]
assert a['sekiz'] - s['t150']['sekiz'] == s['farklar']['sekiz_t150']['fark']
assert a['son'] - s['t150']['son'] == s['farklar']['son_t150']['fark']

def gecer(v):
    return v['hasar'] <= 6 and v['iki_yon'] >= 84

assert s['gecis'] == {m: gecer(s['ortam'][m]) for m in ort}
assert not any(s['gecis'].values())
for v in s['ek'].values():
    assert set(v['gecis']) == {m for m in ort if gecer(v['ortam'][m])}
    for k,t in v['toplam'].items():
        assert t == sum(v['ortam'][m][k] for m in ort)
assert len(s['ek']['yavas']['gecis']) == 3
print('T151–T160 doğrulandı. İlk eylem 63.963/69.120. Bellek 0/6, ek sınama 3/6. Kabul T90.')
