"""Eğitim gerektirmeyen dosya ve toplu ölçüm denetimi."""
import hashlib
import json
from pathlib import Path

if not __debug__:
    raise SystemExit('Denetim için Python -O kullanmayın.')
K = Path(__file__).resolve().parent
kayit = set()
for satir in (K / 'SHA256SUMS').read_text().splitlines():
    beklenen, yol = satir.split('  ', 1)
    assert not Path(yol).is_absolute() and '..' not in Path(yol).parts
    assert hashlib.sha256((K / yol).read_bytes()).hexdigest() == beklenen, yol
    kayit.add(Path(yol).as_posix())

z = {}
for i in range(161, 171):
    ad = f'sonuclar/T{i}.json'
    assert ad in kayit
    z[i] = json.loads((K / ad).read_text())
    assert z[i]['stage'] == i
    assert f'<a name="t{i}"></a>' in (K / 'SONUC.md').read_text()
for ad in ('dogrula.py', 'SONUC.md', 'PLAN.md', 'tekrar.sh', 'requirements.txt', '.gitignore'):
    assert ad in kayit

assert [sum(v[k] for v in z[161]['ortam'].values()) for k in ('hasar', 'tek', 'sonunda')] == [215, 39, 0]
assert z[162]['normal']['canli']['hata_sabit'] == 1281
for ad, fark in [('seyrek', 1704), ('ters_kaynak', -6851)]:
    a = z[163]['cok_adimli'][ad]
    assert a['iz']['dogru'] - a['uzman']['dogru'] == fark
assert z[164]['ortam']['karisik']['ikisi'] == 31630
assert z[165]['ortam']['karisik']['sira'] == 32735
assert z[166]['sabit']['3']['tum']['hucre']['isabet'] > z[166]['sabit']['3']['tum']['ag']['isabet']
a = z[167]['ortak_odul']['2']['yerel_son']
assert a['odul'] > .96 and a['isabet'] < .62
assert z[168]['turev_kontrolu'] and z[168]['akis']['gelen'] == 8986
assert z[169]['esit']['en_cok_gecis'] == 0 and len(z[169]['koruma']['gecis']) == 4

d = z[170]
assert d['secim'] == z[169]['koruma']['secim'] == 39
assert d['ikiz'] == 24 and d['ust_kosu'] == 144 and d['bayt']['ust'] <= 8192
for kol in d['ana'].values():
    assert len(kol['ortam']) == 6
    for k, v in kol['toplam'].items():
        assert sum(r[k] for r in kol['ortam'].values()) == v, k
    assert set(kol['gecis']) == {ad for ad, r in kol['ortam'].items()
                                if r['hasar'] <= 6 and r['iki_yon'] >= 84}
x = d['ana']['canli']['toplam']
y = d['ana']['t160']['toplam']
assert len(d['ana']['canli']['gecis']) == 3
assert [x[k] for k in ('hasar', 'iki_yon', 'eylem', 'sekiz', 'sonunda')] == [119, 523, 63385, 524157, 0]
for k, v in d['fark_t160'].items():
    assert x[k] - y[k] == v['net']
s = d['denetim']
assert s['olay'] == 144 * 640 and s['puan'] == 144 * 480 and s['ret'] == s['ornek'] * 2
assert all(x[k] == v for k, v in s['satir'].items())
c = d['karsi_test']
assert all(x[k] == v for k, v in c['16_canli'].items())
assert [c[k]['hasar'] for k in ('kendi', 'baska')] == [198, 431]
e = d['dinamik_referans']
for k, og, kor in [('ilk', 114, 0), ('esnek', 120, 115)]:
    r = e[k]['ikinci_ani']['eskiye']
    assert (r['ogrendi'], r['korudu']) == (og, kor)
    assert len(e[k]['gecis']) == 3
    for ad in ('hasar', 'iki_yon', 'son'):
        assert sum(z[ad] for z in e[k]['ortam'].values()) == e[k]['toplam'][ad]
print('T161–T170 dosyaları ve toplu ölçümleri doğrulandı. T170 3/6 ortam geçti.')
