"""M25 ek tanısı. Sabit sorgularda dört doğrulama çiftinin etkisi."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

DOSYA = Path(__file__).resolve()
KOK = DOSYA.parents[1]
sys.path.insert(0, str(KOK))
from motor.ag import feature, recall
import yeni


def dogrula(liste, yol):
    satirlar = (KOK / liste).read_text().splitlines()
    ozet = {ad: sha for sha, ad in map(str.split, satirlar)}
    if hashlib.sha256((KOK / yol).read_bytes()).hexdigest() != ozet[yol]:
        raise ValueError(f"Dosya özeti farklı {yol}")


def olc():
    dogrula("SORU.sha256", "yeni.py")
    dogrula("BASLANGIC.sha256", "motor/ag.py")
    d = yeni.uret()
    a, b = d["T0"], d["T1"]
    x, o = a["x"], a["o"]
    n = len(x)
    w = np.arange(n)
    for ad in ("x", "o"):
        np.testing.assert_array_equal(a[ad], b[ad])
    np.testing.assert_array_equal(a["h"][:, :8], b["h"][:, :8])
    np.testing.assert_array_equal(a["h"][:, 9::2], b["h"][:, 9::2])
    olay = np.column_stack((a["i"], b["i"]))
    kanal = np.column_stack((a["j"], b["j"]))
    if n != 512 or np.any(a["i"] == b["i"]) or np.any(a["j"] == b["j"]):
        raise ValueError("Beklenen farklı olay ve kaynak çifti yok")
    # Her hedef bire bir tek bir 140 baytlık kayda karşılık gelsin.
    for t in (a, b):
        h = t["h"]
        tek = (h[:, :8] == h[w, t["i"]][:, None]).all(axis=(2, 3))
        np.testing.assert_array_equal(tek.sum(1), np.ones(n, dtype=int))
        np.testing.assert_array_equal(x[w, t["j"]], h[w, t["i"], t["j"]])

    rapor = dict(n=n, kok=yeni.KOK,
                 k="İlk k çift T0, kalan 4−k çift T1. İlk sekiz olay ve sorgu sabit.",
                 sira="Her çiftte gözlem ile doğrulamanın yeri değiştirilir.",
                 sonuclar={})
    for tohum in (111, 222, 333):
        yol = f"egitim/C{tohum}.npz"
        dogrula("DONDU.sha256", yol)
        with np.load(KOK / yol, allow_pickle=False) as dosya:
            p = dict(dosya)
        satirlar = []
        for k in range(5):
            h = b["h"].copy()
            h[:, 8:8+2*k] = a["h"][:, 8:8+2*k]
            # İki ana kaynaktaki bire bir doğrulama sayıları.
            ayni = (h[:, 8::2, :3] == h[:, 9::2, :3]).all(-1).sum(1)
            np.testing.assert_array_equal(ayni[w[:, None], kanal], np.tile([k, 4-k], (n, 1)))
            q = recall(p, h, x, o)[0]
            np.testing.assert_allclose(q.sum(1), 1, atol=1e-12, rtol=0)
            secim = q.argmax(1)
            say = (secim[:, None] == olay).sum(0)
            kutle = q[w[:, None], olay].mean(0)
            ters = h.copy()
            ters[:, 8::2], ters[:, 9::2] = h[:, 9::2], h[:, 8::2]
            qt = recall(p, ters, x, o)[0]
            satirlar.append(dict(
                k=k, T0=int(say[0]), T1=int(say[1]), diger=int(n-say.sum()),
                kutle_T0=float(kutle[0]), kutle_T1=float(kutle[1]),
                sira_secim_farki=int((secim != qt.argmax(1)).sum()),
                sira_en_buyuk_kutle_farki=float(np.abs(q-qt).max())))
            if k == 2:
                # İki eşit sayım eşit uzaklık demek değildir. Bunlar tanı
                # ölçüleridir, ağın seçimi ve olay kütleleri değişmez.
                f = feature(h, x)
                sapma = f[w[:, None], 0, kanal, 4]
                mesafe = f[w[:, None], olay, :, 1].sum(2)
                if np.any(sapma[:, 0] == sapma[:, 1]) or np.any(mesafe[:, 0] == mesafe[:, 1]):
                    raise ValueError("Uzaklıklarda eşitlik var")
                dusuk = olay[w, sapma.argmin(1)]
                yakin = olay[w, mesafe.argmin(1)]
                satirlar[-1]["ek"] = dict(
                    daha_dusuk_ortalama_kare_sapmali_kaynak_T0=int((dusuk == a["i"]).sum()),
                    o_kaynagi_destekleyen_olay_secildi=int((secim == dusuk).sum()),
                    gorunen_sorguya_daha_yakin_olay_secildi=int((secim == yakin).sum()))
        rapor["sonuclar"][str(tohum)] = satirlar
    return rapor


if __name__ == "__main__":
    DOSYA.with_suffix(".json").write_text(
        json.dumps(olc(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
