"""Yerel tekrarın sayımlarını arşivdeki açık sonuçlarla karşılaştır."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent


def alanlar(row, *adlar):
    return {ad: row[ad] for ad in adlar}


def kayit(k):
    return {
        122: k["t122"],
        123: {ad: {**alanlar(a, 'alan','ara_kayit','kesik_red','bit_red','eski_kimlik_red',
                              'geri_alindi','yeni_oneriyle_tekrar_ogrenildi','alan_red'),
                   'uzun': alanlar(a['uzun'],'tur','tamam','oneride_red','onerildi','vazgecildi')}
              for ad, a in k['t123'].items()},
        124: {**k['t124'], 'ek_tani': k['ek_tani']},
    }


def gorsel(b):
    def say(kum, dizi):
        rec = alanlar(kum, 'ana', 'bozma', 'kosul')
        rec['karsilastirma'] = {
            akim: {kol: alanlar(r[kol], 'n', 'eski', 'uyumsuz', 'yabanci', 'eski_dogru',
                                 'yanlis_cift', 'yeni_kabul', 'kare')
                   for kol in ('full','tekrar')}
            for akim, r in kum[dizi].items()}
        return rec
    return {
        125: {'dengeli': b['T125']},
        126: {**alanlar(b, 'ek_bellek_bayt', 'onek_dogrulandi', 'degismeyen_ogrenci'),
              'gelistirme': say(b, 'T126'), 'ayri': say(b['ayri'], 'akimlar')},
    }


def algi(a):
    def say(row):
        return {m: {**alanlar(r['farkli'], 'n', 'dogru','esit','kod_eslesme','eski'),
                    **alanlar(r,'sinif_gecti','kod_gecti','eski_gecti'),
                    'bayt': r['bayt']['toplam']}
                for m, r in row.items()}
    return {
        127: a['T127']['toplam'],
        128: dict(uci=say(a['T128']['uci']), noto=say(a['T128']['noto']),
                  aday_bayt=a['aday_bayt'], birebir_gecti=a['birebir_gecti']),
    }


def bellek(q):
    return {**alanlar(q,'sonuclar','ikiz','kayit','boyut','etkin_gecis','uygun'),
            'baslangic':len(q['kokler']),
            'ogrenme_8_tam':sum(x['ogrenilen8']==80 for x in q['kokler'])}


def esle(n, row):
    dosya = ROOT / 'sonuclar' / f'T{n}.json'
    rapor = json.loads(dosya.read_text(encoding='utf-8'))
    if any(rapor[key]!=value for key,value in row.items()):
        raise ValueError(f'T{n} toplu ölçümü farklı')
    print(f'T{n} toplu ölçümü eşleşti.')


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--algila', action='store_true')
    p.add_argument('--bakis', action='store_true')
    args = p.parse_args()
    def oku(ad):
        return json.loads((args.dizin / (ad+'.json')).read_text(encoding='utf-8'))
    grup = kayit(oku('koru'))
    grup[124]['birikim'] = oku('birikim')['bagimsiz']
    if args.algila: grup.update(algi(oku('genelle')))
    if args.bakis: grup.update(gorsel(oku('bakis')))
    grup[129] = bellek(oku('t129'))
    grup[130] = {**bellek(oku('kor_sinama')), 'ek': oku('ek'), 'yavas': oku('yavas')}
    for n, sat in grup.items():
        esle(n, sat)
