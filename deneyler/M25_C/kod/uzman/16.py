"""M25-C · 16 · Taze başlangıçlarda her parametre için merkezi fark denetimi."""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import EGIT as eg
import numpy as np


ADIM = 1e-5
ATOL, RTOL = 1e-8, 1e-5


def fark(p, gradyan, deger):
    """Her adımda sadece tek bir skaler değişir. Kayıp ileri ağdan hesaplanır."""
    alanlar = {}
    for ad, g in gradyan.items():
        a = p[ad]
        if g.shape != a.shape:
            raise ValueError(ad)
        sayisal = np.empty_like(a)
        deneme = dict(p)
        deneme[ad] = a.copy()
        for i in np.ndindex(a.shape):
            deneme[ad][i] = a[i] + ADIM
            yukari = deger(deneme)
            deneme[ad][i] = a[i] - ADIM
            asagi = deger(deneme)
            deneme[ad][i] = a[i]
            sayisal[i] = (yukari - asagi) / (2 * ADIM)
        hata = np.abs(g - sayisal)
        oran = hata / (ATOL + RTOL * np.abs(sayisal))
        alanlar[ad] = dict(n=a.size, en_buyuk_mutlak=float(hata.max()),
                           tolerans_orani=float(oran.max()))
    return dict(n=sum(r['n'] for r in alanlar.values()),
                ok=all(r['tolerans_orani'] <= 1 for r in alanlar.values()),
                en_buyuk_mutlak=max(r['en_buyuk_mutlak'] for r in alanlar.values()),
                alanlar=alanlar)


def denetle(tohum, veri):
    durum = eg.init(tohum)
    p, m, v = durum
    tekrar = eg.init(tohum)
    baslangic = (p.keys() == m.keys() == v.keys() and
                 all(np.isfinite(a[k]).all() and np.array_equal(a[k], b[k])
                     for a, b in zip(durum, tekrar) for k in p) and
                 all(a[k].shape == p[k].shape and not a[k].any()
                     for a in (m, v) for k in p))
    h, x, o, hedef, olay, etiket, dogru = veri
    i = np.arange(len(x))
    j = np.arange(2)
    ilk, gb, q, y, ara = eg.base(p, h, x, o, olay, etiket)

    def temel(pp):
        dagilim, yanit = eg.recall(pp, h, x, o)
        return -(np.log(dagilim[i, olay]).mean() +
                 np.log(yanit[i[:, None], j, etiket]).mean())

    def risk(yanit):
        isabet = yanit[i[:, None], j, etiket]
        return np.sum(hedef[:, :2] * (isabet - 1)**2, axis=1)

    # Hedefleri bir kez, başlangıç noktasında kur. Durmanın getirisi sıfır.
    R = np.zeros((len(x), 4))
    for kanal in range(3):
        yeni = x.copy()
        yeni[:, kanal] = dogru[:, kanal]
        R[:, kanal] = risk(y) - risk(eg.recall(p, h, yeni, o)[1]) - hedef[:, 2]
    for a in (q, y, *ara, R):
        a.flags.writeable = False
    ikinci, gc = eg.control(p, h, q, y, ara, hedef, R)

    def kontrol(pp):
        cikti = eg.values(pp, h, q, y, ara, hedef)
        return np.square(cikti - R).sum() / len(x)

    kayip, tumu = eg.loss(p, veri)
    birlesim = (not (gb.keys() & gc.keys()) and
                (gb.keys() | gc.keys()) == p.keys() == tumu.keys() and
                all(np.array_equal(g, tumu[k]) for k, g in {**gb, **gc}.items()) and
                np.allclose(kayip, [ilk, ikinci], atol=1e-14, rtol=0) and
                np.allclose(kayip, [temel(p), kontrol(p)], atol=1e-14, rtol=0))
    b = fark(p, gb, temel)
    c = fark(p, gc, kontrol)
    return dict(ok=bool(baslangic and birlesim and b['ok'] and c['ok']),
                init=bool(baslangic), loss=bool(birlesim), base=b, control=c)


if __name__ == '__main__':
    # İlk beş gerçek eğitim grubunun ilk ikişer sahnesi.
    veri = tuple(np.concatenate([a[:2] for a in grup])
                 for grup in zip(*(eg.stream(1, k) for k in range(5))))
    sonuc = {str(s): denetle(s, veri) for s in eg.seeds}
    rapor = dict(uzman=16, ok=all(r['ok'] for r in sonuc.values()),
                 yontem='Merkezi fark, control için q, y, cache ve R sabit',
                 egitim=dict(t=1, k=[0, 1, 2, 3, 4], indis=[0, 1]),
                 adim=ADIM, atol=ATOL, rtol=RTOL, sonuclar=sonuc)
    Path(__file__).with_suffix('.json').write_text(
        json.dumps(rapor, indent=2, ensure_ascii=False, allow_nan=False) + '\n',
        encoding='utf-8')
    for s, r in sonuc.items():
        print(s, r['ok'], [(r[t]['n'], r[t]['en_buyuk_mutlak']) for t in ('base', 'control')])
    raise SystemExit(0 if rapor['ok'] else 1)
