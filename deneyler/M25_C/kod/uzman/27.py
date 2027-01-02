"""M25-C uzman 27. Eski M24-C'yi D üzerinde arşiv tahmini kullanmadan çalıştır."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

DOSYA = Path(__file__).resolve()
KOK = DOSYA.parents[1]
BEDEL = 0.08
sys.dont_write_bytecode = True
sys.path.insert(0, str(KOK))
import kopru
from eski.ag import batch, trunk
from eski.sahne import goal


def olc(p, h, gorunen, aday, anahtar, amac, hedef, gercek):
    ilk, _, ham = batch(p, h, gorunen, aday, anahtar, amac)
    # M24-C'nin iki alt amacındaki kanal kodlarını tek fiziksel eyleme çevir.
    eylem = np.where(ham == 6, 3, ham % 3)
    son = ilk[:, hedef].copy()
    ix = np.flatnonzero(eylem < 3)
    if ix.size:
        k = eylem[ix]
        x = gorunen[ix].copy()
        x[np.arange(len(ix)), k] = gercek[ix, k]
        son[ix] = trunk(p, h[ix], x, aday[ix])[0][:, hedef]
    if not np.isfinite(ilk).all() or not np.isfinite(son).all():
        raise ValueError("Geçersiz tahmin")
    return eylem, ilk[:, hedef].argmax(1), son.argmax(1)


def say(s, b):
    with np.load(KOK / "eski" / f"C{s}.npz", allow_pickle=False) as f:
        p = dict(f)
    n = len(b["true"])
    i = np.arange(n)
    amaclar = [goal(b["keys"], np.broadcast_to(u, (n, 3)))
               for u in ((1, 0, BEDEL), (0, 1, BEDEL))]
    kayit = []
    for m in (0, 1):
        h = b[f"h{m}"][:, :8]
        assert h.shape == (512, 8, 5, 28)
        for j in (0, 1):
            sutun = b[f"j{m}"][:, j]
            x = b["true"].copy()
            x[i, sutun] = b["allnew"][i, sutun]
            for f, amac in enumerate(amaclar):
                a, ilk, son = olc(p, h, x, b["opts"], b["keys"], amac, f, b["true"])
                beklenen = sutun if f == j else np.full(n, 3)
                etiket = b[f"y{m}"][:, f]
                kayit.append((a, beklenen, ilk == etiket, son == etiket))
    a, gereken, ilk, son = (np.column_stack(t) for t in zip(*kayit))
    # Bağımsız değerlendirme ile resmî köprü aynı fiziksel kararları vermeli.
    np.testing.assert_array_equal(a, kopru.eski(s, b))
    bak = a != 3
    gerekli = gereken != 3
    assert a.shape == (512, 8) and gerekli.sum() == 2048
    olcum = dict(d_tam=(a == gereken).all(1), d_gerekli=a[gerekli] == gereken[gerekli],
                 d_gereksiz=bak[~gerekli], d_ilk=ilk, d_son=son, d_okuma=bak)
    oran = {k: float(100 * v.mean()) for k, v in olcum.items()}
    oran["d_net"] = float(100 * (son.mean() - BEDEL * bak.mean()))
    oran["sayim"] = {k: [int(v.sum()), int(v.size)] for k, v in olcum.items()}
    return oran


def tani():
    for satir in (KOK / "BASLANGIC.sha256").read_text().splitlines():
        iz, ad = satir.split()
        if ad.startswith("eski/") or ad == "kopru.py":
            if sha256((KOK / ad).read_bytes()).hexdigest() != iz:
                raise ValueError(f"Kilit uyuşmuyor {ad}")
    b = kopru.uret()
    for k in ("h0", "h1"):
        b[k] = b[k][:, :8]
    return dict(model="M24-C", sinav="D", resmi_karara_dahil=False, bedel=BEDEL,
                birim="Yüzde ve net puan. Sayım çiftleri pay ve paydadır.",
                seed={str(s): say(s, b) for s in (111, 222, 333)})


if __name__ == "__main__":
    sonuc = json.dumps(tani(), ensure_ascii=False, allow_nan=False, indent=2)
    DOSYA.with_suffix(".json").write_text(sonuc + "\n", encoding="utf-8")
    print(sonuc)
