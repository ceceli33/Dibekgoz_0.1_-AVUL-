"""Yalnız toplu sayaçları seçer. Yayındaki on dosyayı yeniden hesaplanan değerlerle karşılaştırır."""
import json
from pathlib import Path

K = Path(__file__).resolve().parent


def sec(d, alanlar):
    return {k: d[k] for k in alanlar.split()}


def derle(yol):
    def oku(ad):
        return json.loads((yol / (ad + '.json')).read_text(encoding='utf8'))

    def kollari_al(ortam, alanlar):
        return {ad: sec(d, alanlar) for ad, d in ortam.items()}

    def tarama(v):
        a = v['adaylar'][v['sec']]
        return dict(aday_sayisi=len(v['adaylar']), secim=v['sec'],
                    maliyet=v['egitim'][a['i']]['risk'] if 'i' in a else 1,
                    adim=int(a.get('adim', a.get('egitim'))), beta=a['beta'],
                    gecis=a['gecis'], en_cok_gecis=max(len(y['gecis']) for y in v['adaylar']),
                    toplam=sec(a['toplam'], 'hasar iki_yon sekiz son'))

    z = {i: dict(stage=i) for i in range(161, 171)}
    z[161]['ortam'] = oku('t161')['sure']
    k = oku('koru17')
    z[162].update(karar=51840, normal=kollari_al(k['T162']['normal'],
                  'dogru hata_sabit hata_degisim hasar_ilk hasar_ikinci'))
    z[163]['ilk'] = {ad: kollari_al(v, 'dogru hata_sabit hata_degisim') for ad, v in k['T163'].items()}
    z[163]['cok_adimli'] = {ad: kollari_al(v, 'dogru hata_sabit hata_degisim')
                            for ad, v in k['ek']['test'].items()}
    u = oku('uyku17')
    for tur, d in [(164, u), (165, u['ek'])]:
        z[tur].update(puan=u['puan'], prova=u['prova'], ortam={
            ad: {k: v['dogru'] for k, v in d[ad].items()}
            for ad in ('karisik', 'baski', 'sabit', 'kopya', 'degisim')})
    s = oku('soru17')
    for tur, ortam in [(166, ('sabit',)), (167, ('yerel_devir', 'ortak_odul', 'kilit'))]:
        z[tur].update(sec(s, 'tekrar bolum_uzunluk'))
        for ad in ortam:
            z[tur][ad] = {i: dict(tum=kollari_al(v['tum'], 'n dogru isabet odul'),
                                   yerel_son=sec(v['yerel_son']['ag'], 'n dogru isabet odul'))
                          for i, v in s['sonuclar'][ad].items()}
    a = oku('t168')
    z[168].update(akis=a['akis'], ilk_kayip=round(a['kayip'][0][1], 7),
                  son_kayip=round(a['kayip'][-1][1], 7), turev_kontrolu=a['gradyan_hata'] < 1e-7)
    z[169].update(esit=tarama(oku('t169')), koruma=tarama(oku('t169b')))
    t = oku('t170')
    d = z[170]
    d.update(sec(t, 'ikiz ust_kosu secim'))
    d['bayt'] = dict(alt=min(t['boy']), ust=max(t['boy']))
    d['denetim'] = oku('denetim')
    d['ana'] = {k: t['sayim'][k] for k in ('canli', 't160')}
    d['fark_t160'] = {k: sec(v, 'net aralik') for k, v in t['fark']['t160'].items()}
    d['kontrol'] = {k: sec(t['sayim'][k]['toplam'], 'hasar iki_yon son eylem sekiz ayiran')
                    for k in ('kilit', 'ters_ust', 'oynatma_yok', 'oynatma_sabit', 'sabit_aktar',
                              'karar_hizi', 'tek', 'donuk', 'esit_maliyet', 'rast')}
    d['ikinci_ani'] = {k: v['canli'] for k, v in t['ikinci'].items()}
    d['karsi_test'] = {k: sec(v['toplam'], 'hasar iki_yon son sekiz')
                       for k, v in oku('capraz17')['ozet'].items()}
    d['dinamik_referans'] = {k: dict(toplam=v['ana']['toplam'], gecis=v['ana']['gecis'],
                                     ortam=kollari_al(v['ana']['ortam'], 'hasar iki_yon son'),
                                     ikinci_ani=v['ek']) for k, v in oku('ek17').items()}
    return z


if __name__ == '__main__':
    for tur, sonuc in derle(K / 'sonuc').items():
        dosya = K.parent / 'sonuclar' / f'T{tur}.json'
        if sonuc != json.loads(dosya.read_text(encoding='utf8')):
            raise SystemExit(f'T{tur} toplu ölçümleri farklı')
        print(f'T{tur} toplu ölçümleri eşleşti.')
