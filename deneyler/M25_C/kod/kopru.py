"""M24-C'nin sekiz birincil kararını dondurulmuş ağırlıklarla yeniden üretir."""
from pathlib import Path

import numpy as np

if __package__:
    from .eski.ag import encode, policy
    from .eski.dunya import N, scene
    from .eski.sahne import goal
else:
    from eski.ag import encode, policy
    from eski.dunya import N, scene
    from eski.sahne import goal


def uret():
    """Her dünyayı bir kez kurar. Aynı sahneler üç başlangıçta da kullanılır."""
    alanlar = ("h0", "h1", "opts", "keys", "true", "x", "allnew", "y0", "y1", "j0", "j1")
    sahneler = [scene(i) for i in range(N)]
    return {k: np.stack([satir[k] for satir in sahneler]) for k in alanlar}


def eski(s, b):
    """Sütun sırası (geçmiş, gizlenen alan, hedef). 0–2 kanal, 3 dur."""
    with np.load(Path(__file__).parent / "eski" / f"C{s}.npz", allow_pickle=False) as dosya:
        p = dict(dosya)
    keys = b["keys"]
    satir = np.arange(len(keys))
    amaclar = [goal(keys, np.broadcast_to(u, (len(keys), 3)))
               for u in ((1, 0, .08), (0, 1, .08))]
    eylemler = []
    for m in (0, 1):
        for j in (0, 1):
            kanal = b[f"j{m}"][:, j]
            x = b["true"].copy()
            x[satir, kanal] = b["allnew"][satir, kanal]
            _, z = encode(p, b[f"h{m}"], x, b["opts"])
            for amac in amaclar:
                _, a = policy(p, z, keys, amac)
                eylemler.append(np.where(a == 6, 3, a % 3))
    return np.stack(eylemler, axis=1)


if __name__ == "__main__":
    b = uret()
    # Yalnız gizlenen alan ile hedef farklıysa ek ölçüm gereksizdir.
    gereksiz = [j != f for m in (0, 1) for j in (0, 1) for f in (0, 1)]
    for s in (111, 222, 333):
        a = eski(s, b)
        assert a.shape == (512, 8)
        bakis = a[:, gereksiz] < 3
        assert bakis.sum() == bakis.size == 2048
        print(f"M24-C{s} gereksiz ölçüm {bakis.sum()}/{bakis.size}")
