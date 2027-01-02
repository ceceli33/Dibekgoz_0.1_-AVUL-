"""Kırmızı takım 28. N dünyalarında eşlenik başlangıç ve değer başı denetimi."""
from pathlib import Path
import json
import sys

DOSYA = Path(__file__).resolve()
KOK = DOSYA.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(KOK))

import EGIT
import numpy as np
import yeni
from motor.ag import forward, recall

BAS = ("A", "B", "C", "c", "e", "g")


def dene(p, d):
    h, x, o, f = (d[k] for k in ("h", "x", "o", "f"))
    i = np.arange(len(f))
    amac = np.zeros((len(f), 3))
    amac[i, f] = 1
    amac[:, 2] = 0.08
    _, ilk, _, a = forward(p, h, x, o, amac)
    son = ilk.copy()
    # Yalnız istenen ölçümü al, durulan dünyaları yeniden değerlendirme.
    j = i[a != 3]
    if j.size:
        z = x[j].copy()
        z[np.arange(len(j)), a[j]] = d["true"][j, a[j]]
        son[j] = recall(p, h[j], z, o[j])[1]
    return a, ilk[i, f], son[i, f]


def say(sonuc, d, referans):
    a, ilk, son = sonuc
    gerekli = d["need"]
    hedef = d["y"][np.arange(len(a)), d["f"]]
    return dict(gerekli_dogru_kanal=int((a[gerekli] == d["j"][gerekli]).sum()),
                gereksiz_okuma=int((a[~gerekli] != 3).sum()),
                ilk_dogru=int((ilk.argmax(1) == hedef).sum()),
                son_dogru=int((son.argmax(1) == hedef).sum()),
                donmustan_farkli_karar=int((a != referans).sum()))


def tani():
    EGIT.check("DONDU.sha256")
    d = yeni.uret()["N"]
    rapor = dict(resmi_karara_dahil=False, duzen="N", bedel=0.08,
                 dunya=len(d["f"]), gerekli=int(d["need"].sum()),
                 gereksiz=int((~d["need"]).sum()), tazelenen=list(BAS), seed={})
    for s in EGIT.seeds:
        baslangic = EGIT.init(s)[0]
        with np.load(KOK / f"egitim/C{s}.npz", allow_pickle=False) as fp:
            donmus = dict(fp)
        taze = dict(donmus, **{k: baslangic[k] for k in BAS})
        for p in (donmus, baslangic):
            for v in p.values():
                v.flags.writeable = False
        sonuc = {ad: dene(p, d) for ad, p in (
            ("egitimsiz", baslangic), ("donmus", donmus), ("taze_deger_basi", taze))}
        # Karar öncesi cevapların tüm olasılıkları baş değişiminde korunmalı.
        np.testing.assert_array_equal(sonuc["donmus"][1], sonuc["taze_deger_basi"][1])
        with np.load(KOK / f"sonuc/ham{s}.npz", allow_pickle=False) as fp:
            for k, a in zip(("n_act", "n_before", "n_end"), sonuc["donmus"]):
                np.testing.assert_array_equal(a, fp[k])
        rapor["seed"][str(s)] = {ad: say(v, d, sonuc["donmus"][0]) for ad, v in sonuc.items()}
    return rapor


if __name__ == "__main__":
    metin = json.dumps(tani(), ensure_ascii=False, allow_nan=False, indent=2)
    DOSYA.with_suffix(".json").write_text(metin + "\n", encoding="utf-8")
    print(metin)
