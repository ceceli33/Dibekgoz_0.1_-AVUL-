"""M25-C uzman 29. Geçmişte 0–4 tanıdık ikame, bugün hedefte tanıdık ikame."""
import json
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

DOSYA = Path(__file__).resolve()
KOK = DOSYA.parents[1]
BEDEL = 0.08
sys.dont_write_bytecode = True
sys.path.insert(0, str(KOK))
import yeni
from motor.ag import Motor, forward, recall


def motorlar():
    kilit = {ad: iz for kaynak in ("BASLANGIC", "DONDU", "SORU")
             for iz, ad in (s.split() for s in (KOK / (kaynak + ".sha256")).read_text().splitlines())}
    agirlik = {s: f"egitim/C{s}.npz" for s in ("111", "222", "333")}
    for ad in ["motor/ag.py", "motor/bag.py", "yeni.py", *agirlik.values()]:
        if sha256((KOK / ad).read_bytes()).hexdigest() != kilit[ad]:
            raise ValueError(ad)
    return {s: Motor(KOK / ad) for s, ad in agirlik.items()}


def gecmis(h, j):
    """Yalnız kayıtlar ve kaynak. Bugünkü olay, işaret veya etiket alınmaz."""
    b = np.arange(len(h))
    # Simgeleri ilk sekiz olaydan, bugünkü doğrudan bağımsız sırayla çıkar.
    simge = np.stack([np.unique(a, axis=0) for a in h[b, :8, j]])
    assert simge.shape == (len(b), 2, 28)
    r = np.random.default_rng([25012702, 29])
    sira = r.permuted(np.tile(np.arange(4), (len(b), 1)), axis=1)
    kontrol = (sira + r.permutation(b % 2)[:, None]) % 2
    for k in range(5):
        # Her dünyada iki kontrol A, iki kontrol B. Bozulmalar iç içe.
        ilk = kontrol ^ (sira < k)
        yon = np.bincount(ilk[ilk != kontrol], minlength=2)
        assert np.all(yon == k * len(b) // 2)
        g = h.copy()
        g[b, 8::2, j] = simge[b[:, None], ilk]
        g[b, 9::2, j] = simge[b[:, None], kontrol]
        fark = (g[:, 8::2] != g[:, 9::2]).any(-1)
        assert np.all(fark.sum((1, 2)) == k) and np.all(fark[b, :, j].sum(1) == k)
        degisen = (g != h).any(-1)
        degisen[b, 8:, j] = False
        assert not degisen.any()
        yield k, g, yon.tolist()


def say(p, h, x, o, amac, gercek, f, j, y):
    b = np.arange(len(h))
    q, ilk, v, a = forward(p, h, x, o, amac)
    son = ilk.copy()
    bak = np.flatnonzero(a < 3)
    if bak.size:
        # Sadece seçilen kanalın gerçeği, ilk eylemin ardından açılır.
        z = x[bak].copy()
        z[np.arange(len(bak)), a[bak]] = gercek[bak, a[bak]]
        son[bak] = recall(p, h[bak], z, o[bak])[1]
    assert all(np.isfinite(u).all() for u in (q, ilk, v, son))
    dogru = son[b, f].argmax(1) == y
    return dict(dogru_kanal=int((a == j).sum()), baska_kanal=int(((a < 3) & (a != j)).sum()),
                dur=int((a == 3).sum()), yanlis_dur=int(((a == 3) & ~dogru).sum()),
                ilk_dogru=int((ilk[b, f].argmax(1) == y).sum()), son_dogru=int(dogru.sum()))


def tani():
    aglar = motorlar()
    d = yeni.uret()["N"]
    h, gercek, o, f, j = (d[k] for k in ("h", "true", "o", "f", "j"))
    b = np.arange(len(h))
    y = d["y"][b, f]
    amac = np.column_stack((f == 0, f == 1, np.full(len(b), BEDEL)))
    fark = (h[:, :8, :3] != gercek[:, None]).any(-1)
    es = fark[b, :, j] & (fark.sum(-1) == 1)
    assert np.all(es.sum(1) == 1)
    e = es.argmax(1)
    x = gercek.copy()
    x[b, j] = h[b, e, j]
    np.testing.assert_array_equal(x, h[b, e, :3])
    np.testing.assert_array_equal(h[b, e, 3 + f], o[b, f, 1 - y])
    np.testing.assert_array_equal(h[b, e, 4 - f], h[b, d["i"], 4 - f])
    rapor = dict(resmi_karara_dahil=False, dunya=len(b), bedel=BEDEL,
                 aciklama="Her k için aynı 512 N dünyası. Bugün j karşıt tanıdık simge. "
                 "Geçmişte yalnız j değişir. Yön sayıları ilk işaretten kontrole A→B, B→A. "
                 "Yanlış durma dahil tüm eylem ve başarı sayıları dünya adedidir.",
                 yonler={}, seed={s: {} for s in aglar})
    for k, g, yon in gecmis(h, j):
        rapor["yonler"][k] = yon
        for s, ag in aglar.items():
            rapor["seed"][s][k] = say(ag.p, g, x, o, amac, gercek, f, j, y)
    return rapor


if __name__ == "__main__":
    sonuc = json.dumps(tani(), ensure_ascii=False, indent=2, allow_nan=False)
    DOSYA.with_suffix(".json").write_text(sonuc + "\n", encoding="utf-8")
    print(sonuc)
