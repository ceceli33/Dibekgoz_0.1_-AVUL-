"""M25 kırmızı takım 25. N'de hedef ipucunun tanıdık diğer değeriyle ikamesi."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

DOSYA = Path(__file__).resolve()
KOK = DOSYA.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(KOK))
import yeni
from motor.ag import Motor, Net


def motorlar():
    kilit = {ad: iz for iz, ad in (s.split() for s in (KOK / "DONDU.sha256").read_text().splitlines())}
    aglar = {}
    for s in ("111", "222", "333"):
        ad = f"egitim/C{s}.npz"
        if sha256((KOK / ad).read_bytes()).hexdigest() != kilit[ad]:
            raise ValueError(f"Ağırlık kilidi uyuşmuyor {s}")
        aglar[s] = Motor(KOK / ad)
    return aglar


def cagir(ag, x, o, amac, gercek):
    okuma = []

    def olc(k):
        okuma.append(k)
        return gercek[k].copy()

    cevap = ag.run(x, o, amac, olc)
    a = cevap["action"]
    if okuma != ([] if a == 3 else [a]):
        raise ValueError("Seçim ve ölçüm tutarsız")
    return cevap


def say(kararlar):
    a, dogru = np.array(kararlar).T
    dur = a == 3
    hata = dur & (dogru == 0)
    return dict(dur=int(dur.sum()), son_dogru=int(dogru.sum()),
                yanlis_dur=int(hata.sum()), yanlis_dur_yuzde=float(100 * hata.mean()))


def tani():
    d = yeni.uret()["N"]
    n = len(d["h"])
    aglar = motorlar()
    veriler = {s: dict(temiz=[], ikame=[], temiz_es=[]) for s in aglar}
    for w, h in enumerate(d["h"]):
        x, o, j, f = (d[k][w] for k in ("true", "o", "j", "f"))
        y = d["y"][w, f]
        amac = [int(f == 0), int(f == 1), 0.08]
        # Tam küpte yalnız j'de farklı tek olay, öteki temiz dünya.
        fark = (h[:8, :3] != x).any(axis=2)
        es, = np.flatnonzero(fark[:, j] & (fark.sum(axis=1) == 1))
        z = x.copy()
        z[j] = h[es, j]
        np.testing.assert_array_equal(z, h[es, :3])
        np.testing.assert_array_equal(h[es, 3 + f], o[f, 1 - y])
        np.testing.assert_array_equal(h[d["i"][w], 3 + f], o[f, y])
        np.testing.assert_array_equal(h[es, 4 - f], h[d["i"][w], 4 - f])
        bellek = Net()
        for satir in h:
            bellek.learn(satir)
        np.testing.assert_array_equal(bellek.rows(), h)
        for s, ag in aglar.items():
            ag.mem = bellek
            temiz = cagir(ag, x, o, amac, x)
            ikame = cagir(ag, z, o, amac, x)
            temiz_es = cagir(ag, h[es, :3], o, amac, h[es, :3])
            # Ölçüm öncesi bütün girdiler aynı. Doğrular ters.
            for k in ("before", "first", "values", "action"):
                np.testing.assert_array_equal(ikame[k], temiz_es[k])
            for k, c, etiket in (("temiz", temiz, y), ("ikame", ikame, y),
                                 ("temiz_es", temiz_es, 1 - y)):
                veriler[s][k].append((c["action"], c["answer"][f].argmax() == etiket))

    rapor = dict(resmi_karara_dahil=False, dunya=n, bedel=0.08,
                 aciklama="İkame ve temiz eş aynı görünür girdiye, ters hedefe sahip. "
                          "Yanlış durma paydası tüm dünyalar.", seed={})
    for s, v in veriler.items():
        t = {k: say(liste) for k, liste in v.items()}
        t["ayni_ilk_karar"] = n
        t["ikame_ve_temiz_es_ikisi_dogru"] = sum(
            int(a[1] and b[1]) for a, b in zip(v["ikame"], v["temiz_es"]))
        t["yanlis_dur_fark_puan"] = t["ikame"]["yanlis_dur_yuzde"] - t["temiz"]["yanlis_dur_yuzde"]
        rapor["seed"][s] = t
    return rapor


if __name__ == "__main__":
    sonuc = json.dumps(tani(), ensure_ascii=False, indent=2, allow_nan=False)
    DOSYA.with_suffix(".json").write_text(sonuc + "\n", encoding="utf-8")
    print(sonuc)
