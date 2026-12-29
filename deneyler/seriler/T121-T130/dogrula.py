"""T121–T130 toplu ölçümleri. Yalnızca standart kitaplık gerekir."""
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent / 'sonuclar'


def oku(n):
    q = json.loads((BASE / f'T{n}.json').read_text(encoding='utf-8'))
    assert type(q['stage']) is int and q['stage'] == n
    return q


def butce(g):
    say = Counter()
    ayrim = Counter()
    for ad, kollar in g['karsilastirma'].items():
        kaynak = ad.partition('_')[2]
        b, a = kollar['full'], kollar['tekrar']
        for x in (b,a):
            assert x['n'] == x['eski'] + x['uyumsuz'] + x['yabanci']
            assert 4*x['kare'] <= x['n']
        assert all(a[k] == b[k] for k in ('n','eski','uyumsuz','yabanci'))
        gecti = (20*(b['eski_dogru']-a['eski_dogru']) <= b['eski']
                 and 2*a['yanlis_cift'] <= b['yanlis_cift']
                 and 20*a['yeni_kabul'] < a['yabanci'])
        say[kaynak] += int(gecti)
        ayrim[kaynak] += 1
    for ad,t in g['kosul'].items():
        assert say[ad] == t['tekrar'] and ayrim[ad] == t['n']
    for ad,ozel in (('bozma',True),('ana',False)):
        sec = [a for a in ayrim if (a in ('yeni_olcum','tek_tur')) == ozel]
        assert sum(say[a] for a in sec) == g[ad]['tekrar']
        assert sum(ayrim[a] for a in sec) == g[ad]['n']


def bellek(r, n):
    assert r['baslangic'] == n and len(r['sonuclar']) == 5
    assert r['kayit']['bes_kanal'] == r['kayit']['geri_al'] == 10
    assert r['kayit']['devam'] == 1 and r['boyut'] <= 8192
    assert r['ikiz']['es'] == n*10
    for kosul in r['sonuclar'].values():
        assert len(kosul) == 8
        for kol, t in kosul.items():
            assert t['n'] == 100*n and t['saglam'] == t['degisim'] == 50*n
            assert t['yanlis_kaldi'] == 50*n-t['duzelen']+t['bozulan']
            assert 0 <= t['gecikmeli'] <= t['eylem'] <= t['en_cok']*t['n']
            if kol != 'dogrudan':
                assert t['geri_donus'] == t['duzelen']+t['bozulan']+t['yanlistan_yanlisa']
            assert t['gecti'] == (t['bozulan']*20 <= 50*n and t['duzelen'] >= 35*n and t['en_cok'] <= 12)
    assert sum(y['etkin']['gecti'] for y in r['sonuclar'].values()) == r['etkin_gecis'] == 2
    assert not r['uygun']
    return sum(x['n'] for y in r['sonuclar'].values() for x in y.values())


def kontrol():
    r = {i:oku(i) for i in range(121,131)}
    assert r[121]['karar_satiri'] == 4000 and len(r[121]['acik']) == 3
    x = r[122]
    assert x['dizi'] == sum(x['erken_durma'].values()) == 3**5
    assert x['ozdes_cift'] == x['ortak_sapmada_bozdu'] == x['gercek_degisimi_ogrendi'] == 128
    assert x['acik_adayda_zit_tekrar_red'] == 720
    for kol, adet in [('sayac',1024),('filtre',23)]:
        y = r[123][kol]
        assert y['kesik_red'] == y['bit_red'] == y['alan'] <= 1024
        assert y['geri_alindi'] == y['yeni_oneriyle_tekrar_ogrenildi'] == 10
        assert y['uzun']['tamam'] == adet
    x = r[124]['kosullar']
    assert r[124]['kayit'] == 6400 and sum(q['koru']['gecti'] for q in x.values()) == 3
    for kosul in x.values():
        for y in kosul.values():
            assert y['degisim'] == y['saglam'] == 640
            assert y['son_dogru'] == 640+y['ogrendi']-y['bozdu']
            assert y['gecti'] == (y['ogrendi'] >= 576 and y['bozdu'] <= 32)
    assert r[124]['birikim']['yeniden_ac']['sabit_bozulan_64'] == 838
    for ad,t in r[125]['dengeli'].items():
        b = r[126]['gelistirme']['karsilastirma'][ad]['full']
        assert t['gereken_fark'] == b['eski_dogru']-b['eski']//20-b['yanlis_cift']//2
        assert t['tek_tavan'] == t['hak']/2
        assert t['tekrar_tavan'] == t['iki_puan'] + t['bir_puan']/2
        assert t['tek_tavan_asildi'] == (t['gereken_fark'] > t['tek_tavan'])
    for ad,n in (('gelistirme',12),('ayri',9)):
        butce(r[126][ad])
        assert r[126][ad]['bozma']['tekrar'] == 0 and r[126][ad]['ana']['tekrar'] == n
    assert r[127]['ogrenen']['dogru'] == 325 and r[127]['ogrenen']['gecen_kisi'] == 3
    assert [r[128][ad]['bicim']['dogru'] for ad in ('uci','noto')] == [521,10]
    y = r[130]
    assert bellek(r[129],8) + bellek(y,16) == y['capraz_karar'] == 96000
    assert y['ek']['gurultu']['agirlik']['duzelen'] == 662
    assert y['yavas']['4_0_6']['erken_hata'] == 18
    assert y['ikiz']['degisimi_ogrendi'] == 158 and y['ikiz']['eskiyi_korudu'] == 2
    assert not (y['bellek'] or y['genelleme'] or y['gorsel_butce'])
    assert y['aktif_ana_surum'] == 'T90' and y['karar'] == 'ARASTIRMA_SURUMU'
    print('T121–T130 sayımları tutarlı. 96.000 karar, 2/5 ortam. Ana sürüm T90.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı.')
    kontrol()
