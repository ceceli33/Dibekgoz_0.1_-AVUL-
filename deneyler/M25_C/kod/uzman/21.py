"""Uzman 21. Yalnız yeni.uret() çıktılarının yapısal çapraz denetimi."""
import json
from pathlib import Path
import sys

import numpy as np

DIZIN = Path(__file__).resolve().parent
sys.path.insert(0, str(DIZIN.parent))
import yeni

B = np.arange(512)
K = np.arange(3)


def dogrula(ad, deger):
    if not np.all(deger):
        raise ValueError(f"{ad} uyuşmadı. İlk konum {np.argwhere(~np.asarray(deger))[:1]}")


def es(a, b):
    return (a == b).all(-1)


def ortak(ad, d):
    h, o, i = d["h"], d["o"], d["i"]
    dogrula(ad + " geçmiş", h.shape == (512, 16, 5, 28) and h.dtype == np.int8)
    dogrula(ad + " indis", (i >= 0) & (i < 8) & np.isin(d["f"], [0, 1]))
    dogrula(ad + " ipucu", d["true"] == h[B, i, :3])
    dogrula(ad + " sonuç", h[B, i, 3:] == o[B[:, None], np.arange(2), d["y"]])
    dogrula(ad + " adaylar", ~es(o[:, :, 0], o[:, :, 1]))


def tek(d):
    h, x = d["h"][:, :8, :3], d["x"]
    v = h.reshape(512, 24, 28)
    dogrula("U ayrı simge", es(v[:, :, None], v[:, None]).sum(-1) == 1)
    dogrula("U dolu", np.count_nonzero(x, axis=-1) == 14 * np.eye(3, dtype=int))
    ipucu = x[:, K, K][:, None]
    uyum = ((ipucu == h) | (ipucu == 0)).all(-1)
    dogrula("U tek doğru", uyum == (np.arange(8)[None, :, None] == d["i"][:, None, None]))
    return dict(dunya=512, tekil_sorgu=1536, dolu=14)


def cok(d, m):
    h, x, x2 = d["h"][:, :8, :3], d["x"], d["x2"]
    j = d["j"]
    dogrula("G görünür", x.any(-1) == (K == j[:, None]))
    uyum = es(h[B, :, j], x[B, j][:, None])
    dogrula("G sayı", uyum.sum(1) == m)
    dogrula("G üyeler", np.where(uyum)[1].reshape(512, m) == d["members"])
    dogrula("G doğru üye", uyum[B, d["i"]])
    yeni_kanal = ~es(x2, x)
    dogrula("G ikinci", (yeni_kanal.sum(-1) == 1) & ~yeni_kanal[B, j])
    k = yeni_kanal.argmax(1)
    dogrula("G tekil", es(h[B, :, k], x2[B, k][:, None]) ==
            (np.arange(8) == d["i"][:, None]))
    return dict(dunya=512, tam_uye_sayisi=m, ikinci_tekil=512)


def guven(veri):
    a, b = veri["T0"], veri["T1"]
    i, l, j, k = a["i"], b["i"], a["j"], b["j"]
    dogrula("T iki olay ve iki kaynak", (i != l) & (j != k))
    kalan = 3 - j - k
    h, x = a["h"][:, :8, :3], a["x"]
    for d, kaynak, olay in ((a, j, i), (b, k, l)):
        dogrula("T gösterge", es(h[B, :, kaynak], x[B, kaynak][:, None]) ==
                (np.arange(8) == olay[:, None]))
    dogrula("T ortak", es(h[B, :, kalan], x[B, kalan][:, None]) ==
            ((np.arange(8) == i[:, None]) | (np.arange(8) == l[:, None])))
    for ad, temel, iyi, kotu in (("T0", a, j, k), ("T1", b, k, j),
                                 ("T30", a, j, k), ("T31", b, k, j)):
        d = veri[ad]
        for alan in ("o", "x", "f"):
            dogrula(ad + alan, d[alan] == a[alan])
        for alan in ("i", "j"):
            dogrula(ad + alan, d[alan] == temel[alan])
        g = d["h"]
        dogrula(ad + " olay", g[:, :8] == a["h"][:, :8])
        dogrula(ad + " kontrol", g[:, 9::2] == a["h"][:, 9::2])
        beklenen = np.zeros((512, 4, 5), dtype=bool)
        beklenen[B, :, kotu] = True
        if ad.startswith("T3"):
            beklenen[B, 3, kotu] = False
            beklenen[B, 3, iyi] = True
            dogrula(ad + " ilk üç", g[:, 8:14] == temel["h"][:, 8:14])
        dogrula(ad + " hatalı kaynak", ~es(g[:, 8::2], g[:, 9::2]) == beklenen)
    u, v = (d["true"].astype(float) for d in (a, b))
    kos = (u * v).sum(-1) / (np.linalg.norm(u, axis=-1) * np.linalg.norm(v, axis=-1))
    yakin = np.maximum(kos[B, j], kos[B, k])
    esit = a["y"] == b["y"]
    return dict(cift=512, farkli_i=512, ayni_sorgu=512, T_iyi_kotu=[4, 0],
                T3_iyi_kotu=[3, 1], T3_son_ters=512,
                yakin_ayirt_edici_kosinus_min_med_maks=np.quantile(yakin, [0, .5, 1]).tolist(),
                ayni_iki_sonuc=int(esit.all(1).sum()), ayni_hedef_sonuc=int(esit[B, a["f"]].sum()))


def eksik(d):
    h, x, f, j = d["h"][:, :8], d["x"], d["f"], d["j"]
    # Kayıt çiftleri üzerinde eşitlik bölümlerini karşılaştır. Bitin adı ve yönü önemsiz.
    ayni = es(h[:, :, None], h[:, None])
    ip, sonuc = ayni[..., :3], ayni[..., 3:]
    dogrula("N iki değer", ip.sum(2) == 4)
    dogrula("N sekiz farklı üçlü", ip.all(-1).sum(2) == 1)
    bag = (ip[..., None] == sonuc[..., None, :]).all((1, 2))
    dogrula("N her sonuç tek kaynak", bag.sum(1) == 1)
    dogrula("N kaynaklar ayrı", bag.sum(2) <= 1)
    dogrula("N hedef j", bag[B, j, f])
    kenar = (ip.sum(-1) == 2) & np.triu(np.ones((8, 8), bool), 1)
    dogrula("N küp kenarı", kenar.sum((1, 2)) == 12)
    ikisi = int((kenar & ~sonuc.any(-1)).sum())
    fark = ~es(x, d["true"])
    dogrula("N bir bozuk", fark.sum(-1) == 1)
    bozuk = fark.argmax(1)
    gerekli = bozuk == j
    dogrula("N gereklilik", gerekli == d["need"])
    silme = ~x[B, bozuk].any(-1)
    dogrula("N yeni simge", ~es(h[B, :, bozuk], x[B, bozuk][:, None]))
    say = [[int((tur & durum).sum()) for durum in (gerekli, ~gerekli)]
           for tur in (silme, ~silme)]
    dogrula("N denge", np.array(say) == 128)
    ek = d["extra"]
    dogrula("N kısmi kanal", ~es(ek, d["true"]) == fark)
    dogrula("N kısmi yedi", np.count_nonzero(ek[B, bozuk], axis=-1) == 7)
    dogrula("N kısmi değer", (ek == 0) | (ek == d["true"]))
    return dict(tam_kup_8_8=512, hedefi_tek_basina_belirleyen_j=512,
                sonuc_basina_ayri_kaynak=512, tum_kaynak_sonuc_sayim=bag.sum(0).tolist(),
                hedef_f=np.bincount(f).tolist(), kaynak_j=np.bincount(j).tolist(),
                gerekli=int(gerekli.sum()), gereksiz=int((~gerekli).sum()),
                silme_gerekli_gereksiz=say[0], yenilik_gerekli_gereksiz=say[1],
                kismi_yedi=512, tek_kanal_degisen_kenar=int(kenar.sum()),
                iki_sonucu_birden_degistiren_kenar=ikisi,
                yorum="Her sonuç farklı bir kaynağa bağlı. Tek ipucunun iki sonucu birden değiştirmesi aranırsa bu düzen sağlamıyor.")


if __name__ == "__main__":
    veri = yeni.uret()
    for ad, d in veri.items():
        ortak(ad, d)
    rapor = dict(kok=yeni.KOK, U=tek(veri["U"]), G2=cok(veri["G2"], 2),
                 G4=cok(veri["G4"], 4), T=guven(veri), N=eksik(veri["N"]))
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(rapor, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
