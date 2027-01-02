"""M25-C · 22 · D, E ve N ham kararlarının bağımsız sayımı."""
import json
from pathlib import Path

import numpy as np


def say(dosya):
    with np.load(dosya, allow_pickle=False) as ham:
        def oku(ad, boyut, sinir=None):
            x = ham[ad]
            if x.shape != (512, *boyut) or not np.isfinite(x).all():
                raise ValueError(f"{dosya}: {ad} boyutu veya değerleri geçersiz")
            if sinir is not None and not np.isin(x, range(sinir)).all():
                raise ValueError(f"{dosya}: {ad} indisleri geçersiz")
            return x

        d = oku("d_a", (8,), 4)
        istek = oku("d_req", (8,), 4)
        etiket = oku("d_label", (8,), 2)
        ilk = oku("d_first", (8, 2, 2))
        son = oku("d_end", (8, 2, 2))
        e = oku("e_a", (4,), 4)
        kanal = oku("e_req", (4,), 3)
        n = oku("n_act", (), 4)
        gerek = oku("n_need", (), 2)
        ara = oku("n_want", (), 3)
        cevap = oku("n_end", (2,))
        dogru = oku("n_y", (), 2)

    if np.count_nonzero(gerek) != 256:
        raise ValueError(f"{dosya}: N ihtiyaç sayısı yanlış")
    adet = dict(d_gerekli=0, d_gereksiz=0, d_tam=0, d_son=0,
                e_tam=0, n_gerekli=0, n_gereksiz=0, n_son=0)
    for i in range(512):
        tam = True
        for j in range(8):
            a, beklenen = d[i, j], istek[i, j]
            if (beklenen == 3) != (j % 4 in (1, 2)):
                raise ValueError(f"{dosya}: D istek sırası yanlış ({i}, {j})")
            if a != beklenen:
                tam = False
            if beklenen == 3:
                adet["d_gereksiz"] += int(a != 3)
            else:
                adet["d_gerekli"] += int(a == beklenen)
            if a == 3 and not np.array_equal(ilk[i, j], son[i, j]):
                raise ValueError(f"{dosya}: D duruşunda yanıt değişti ({i}, {j})")
            # İki aday eşitse ilk aday kazanır. Hedef en hızlı değişen indistir.
            p0, p1 = son[i, j, j % 2]
            adet["d_son"] += int(int(p1 > p0) == etiket[i, j])
        adet["d_tam"] += int(tam)
        adet["e_tam"] += int(all(e[i, j] == kanal[i, j] for j in range(4)))
        if gerek[i]:
            adet["n_gerekli"] += int(n[i] == ara[i])
        else:
            adet["n_gereksiz"] += int(n[i] != 3)
        adet["n_son"] += int(int(cevap[i, 1] > cevap[i, 0]) == dogru[i])
    return adet


if __name__ == "__main__":
    uzman = Path(__file__).resolve().parent
    sonuc = uzman.parent / "sonuc"
    rapor = {s: say(sonuc / f"ham{s}.npz") for s in ("111", "222", "333")}
    (uzman / "22.json").write_text(json.dumps(rapor, indent=2) + "\n", encoding="utf-8")
