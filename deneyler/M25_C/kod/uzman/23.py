"""Kırmızı takım 23. KABUL 3–5 için ham olay dağılımlarından bağımsız sayım."""
import json
from math import fsum
from pathlib import Path

import numpy as np


DOSYA = Path(__file__).resolve()
SONUC = DOSYA.parents[1] / "sonuc"
N = 512


def dagilim(ham, ad, *ek):
    q = ham[ad]
    if (q.shape != (N, *ek, 8) or not np.isfinite(q).all()
            or (q < 0).any() or (q > 1).any()
            or not np.allclose(q.sum(axis=-1), 1, rtol=0, atol=1e-12)):
        raise ValueError(f"Geçersiz olay dağılımı {ad}")
    return q.tolist()


def olaylar(d, ad):
    h, i = d[ad + "_h"], d[ad + "_i"]
    if (h.shape != (N, 16, 5, 28) or h.dtype != np.int8 or i.shape != (N,)
            or i.dtype.kind not in "iu" or (i < 0).any() or (i >= 8).any()):
        raise ValueError(f"Geçersiz dünya {ad}")
    return [[satir.tobytes() for satir in gecmis[:8]] for gecmis in h], i.tolist()


def dogru(kayit, hedef, puan):
    # max eşitlikte ilk indisi alır. Olayın beş kanalını birden karşılaştır.
    secim = max(range(8), key=puan.__getitem__)
    return kayit[secim] == kayit[hedef]


def say(d, ham):
    kayit, hedef = olaylar(d, "U")
    u = dagilim(ham, "u_q", 3)
    sayim = {"U": sum(all(dogru(kayit[w], hedef[w], p) for p in u[w])
                      for w in range(N))}

    for m in (2, 4):
        ad = f"G{m}"
        kayit, hedef = olaylar(d, ad)
        q = dagilim(ham, ad + "_q")
        q2 = dagilim(ham, ad + "_q2")
        uyeler = d[ad + "_members"].tolist()
        h, kanal, x = d[ad + "_h"], d[ad + "_j"], d[ad + "_x"]
        tam = ikinci = 0
        for w in range(N):
            j = kanal[w]
            grup = {k for k in range(8)
                    if h[w, k, j].tobytes() == x[w, j].tobytes()}
            if len(grup) != m or sorted(grup) != sorted(uyeler[w]) or hedef[w] not in grup:
                raise ValueError(f"{ad} dünya {w} üyeleri ortak işaretle tutarsız")
            p = q[w]
            ilk = sorted(range(8), key=p.__getitem__, reverse=True)[:m]
            kutle = [p[k] for k in grup]
            if set(ilk) == grup and fsum(kutle) >= 0.90 and min(kutle) >= 0.60 / m:
                tam += 1
            # İkinci işaret başarısının paydası da 512 dünyadır.
            ikinci += dogru(kayit[w], hedef[w], q2[w])
        sayim[ad] = tam
        sayim[ad + "_ikinci"] = ikinci

    for ad in ("T", "T3"):
        a, ia = olaylar(d, ad + "0")
        b, ib = olaylar(d, ad + "1")
        if (a != b or not np.array_equal(d[ad + "0_x"], d[ad + "1_x"])
                or any(a[w][ia[w]] == b[w][ib[w]] for w in range(N))):
            raise ValueError(f"{ad} için geçersiz dünya çifti")
        q = dagilim(ham, ad + "_q", 2)
        sayim[ad] = sum(dogru(a[w], ia[w], q[w][0]) and dogru(b[w], ib[w], q[w][1])
                        for w in range(N))
    return sayim


if __name__ == "__main__":
    rapor = {}
    with np.load(SONUC / "dunyalar.npz", allow_pickle=False) as d:
        for tohum in ("111", "222", "333"):
            with np.load(SONUC / f"ham{tohum}.npz", allow_pickle=False) as ham:
                rapor[tohum] = say(d, ham)
    DOSYA.with_suffix(".json").write_text(json.dumps(rapor, indent=2) + "\n", encoding="utf-8")
