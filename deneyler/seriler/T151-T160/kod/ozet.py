"""Yalnız toplu ölçümleri seçer. Yerel deney dosyalarını değiştirmez."""
import json
from pathlib import Path

KOD = Path(__file__).resolve().parent


def alanlar(d, keys):
    return {k: d[k] for k in keys.split()}


def ozetler(yol):
    def oku(ad):
        return json.loads((yol/(ad+'.json')).read_bytes())

    kopru = oku('kopru')
    usta = oku('usta')
    son = oku('t160')
    d = {
        151: alanlar(oku('t151'), 'kosu olay puan dogru onarim zarar ayni_ag ayni_bag degisen_guven ayni_tablo'),
        152: dict(olcum=kopru['T152'], boy=kopru['boy']),
        153: dict(olcum=kopru['T153']),
        154: dict(olcum=kopru['T154'])
    }
    for tur, adlar in ((155, ('temiz',)), (156, ('karisik',)),
                       (157, ('degis', 'durgun', 'esit', 'gercek', 'kopya'))):
        olcum = {}
        for ad in adlar:
            k = usta['kosullar'][ad]
            olcum[ad] = {
                'toplam': {m: alanlar(v, 'dogru sabit_hata ayrilma donus') for m,v in k['toplam'].items()},
                'yerel_ayarli': k['yerel_karsilastir']['ayarli']
            }
        d[tur] = dict(karar=usta['karar'], hiz=usta['hiz'], olcum=olcum)
    for tur, bolum in ((158, ('tarama',)), (159, ('tarama', 'roller'))):
        x = oku(f't{tur}')
        d[tur] = alanlar(x, 'sabit gec' if tur == 158 else 'sec')
        for ad in bolum:
            d[tur][ad] = {m: alanlar(v, 'n dogru') for m,v in x[ad].items()}
    d[160] = alanlar(son, 'ana t150 t150_ayri boy gecis ust_degisimi ikiz')
    d[160]['ortam'] = {k: v['canli'] for k,v in son['ortam'].items()}
    d[160]['farklar'] = {k: alanlar(v, 'fark aralik arti eksi') for k,v in son['farklar'].items()}
    d[160]['denetim'] = oku('denetim')
    d[160]['ek'] = oku('ek_son')
    return {n: dict(stage=n, **v) for n,v in d.items()}


if __name__ == '__main__':
    for n, sonuc in ozetler(KOD/'sonuc').items():
        dosya = KOD.parent/'sonuclar'/f'T{n}.json'
        if json.loads(dosya.read_bytes()) != sonuc:
            raise SystemExit(f'T{n} toplu ölçümleri uyuşmadı.')
        print(f'T{n} toplu ölçümleri aynı.')
