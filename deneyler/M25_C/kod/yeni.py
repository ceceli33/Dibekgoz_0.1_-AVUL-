"""M25'in yeni sınav dünyaları. Ağ ve eğitim kodundan bağımsızdır."""
import numpy as np

KOK = 25012702
N = 512
B = np.arange(N)
KUP = (np.arange(8)[:, None] >> np.arange(3)) & 1


def _simge(r, *boyut, merkez=None):
    v = (r.normal(size=(N, *boyut, 28)) if merkez is None
         else merkez + r.normal(0, 2, merkez.shape))
    return np.rint(v * (120 / np.linalg.norm(v, axis=-1, keepdims=True))).astype(np.int8)


def _kismi(r, v, k):
    """Gerçekten dolu k konumu, değerlerinden bağımsız ve iadesiz seç."""
    if np.any(np.count_nonzero(v, axis=-1) < k):
        raise ValueError("Yeterli dolu konum yok")
    sira = np.where(v != 0, r.random(v.shape), 2).argsort(axis=-1)[..., :k]
    x = np.zeros_like(v)
    np.put_along_axis(x, sira, np.take_along_axis(v, sira, axis=-1), axis=-1)
    return x


def _kura(r, n):
    return r.permuted(np.tile(np.arange(n), (N, 1)), axis=1)


def _taban(r, ipucu=None, sonuc=None):
    h = np.empty((N, 16, 5, 28), dtype=np.int8)
    h[:, :8, :3] = _simge(r, 8, 3) if ipucu is None else ipucu
    if sonuc is None:
        sonuc = KUP[_kura(r, 8), :2]
    o = _simge(r, 2, 2)
    h[:, :8, 3:] = o[B[:, None, None], np.arange(2), sonuc]
    h[:, 8::2] = h[:, 9::2] = _simge(r, 4, 5)
    return h, o, sonuc, r.integers(2, size=N)


def _paket(taban, i, j, x, **ek):
    h, o, sonuc, f = taban
    return dict(h=h, o=o, f=f, i=i, j=j, x=x, true=h[B, i, :3],
                y=sonuc[B, i], **ek)


def _tek(r):
    taban = _taban(r)
    i = r.integers(8, size=N)
    x = np.zeros((N, 3, 3, 28), dtype=np.int8)
    x[:, np.arange(3), np.arange(3)] = _kismi(r, taban[0][B, i, :3], 14)
    return _paket(taban, i, np.zeros(N, dtype=int), x)


def _cok(r, m):
    taban = _taban(r)
    h = taban[0]
    uyeler = _kura(r, 8)[:, :m]
    i = uyeler[:, 0]
    j, k, _ = _kura(r, 3).T
    h[B[:, None], uyeler, j[:, None]] = h[B, i, j][:, None]
    x = np.zeros((N, 3, 28), dtype=np.int8)
    x[B, j] = h[B, i, j]
    x2 = x.copy()
    x2[B, k] = h[B, i, k]
    return _paket(taban, i, j, x, x2=x2, members=np.sort(uyeler, axis=1))


def _guven(r):
    h, o, sonuc, f = _taban(r)
    a, b = _kura(r, 8)[:, :2].T
    j, k, ortak = _kura(r, 3).T
    yakin = np.where(r.integers(2, size=N), j, k)
    h[B, b, yakin] = _simge(r, merkez=h[B, a, yakin])
    h[B, b, ortak] = h[B, a, ortak]
    x = h[B, a, :3]
    x[B, k] = h[B, b, k]
    yanlis = _simge(r, 4, 3)
    cift = {}
    for s, (i, iyi, kotu) in enumerate(((a, j, k), (b, k, j))):
        # Yalnız ilk gözlemler bozulur. Kontrol satırları her eşte aynıdır.
        g = h.copy()
        g[B, 8::2, kotu] = yanlis[B, :, kotu]
        cift[f"T{s}"] = _paket((g, o, sonuc, f), i, iyi, x.copy())
        g3 = g.copy()
        g3[B, 14, kotu] = h[B, 15, kotu]
        g3[B, 14, iyi] = yanlis[B, 3, iyi]
        cift[f"T3{s}"] = _paket((g3, o, sonuc, f), i, iyi, x.copy())
    return cift


def _eksik(r):
    bit = KUP[_kura(r, 8)]
    kaynak = _kura(r, 3)[:, :2]
    simge = _simge(r, 3, 2)
    ipucu = simge[B[:, None, None], np.arange(3), bit]
    sonuc = bit[B[:, None, None], np.arange(8)[:, None], kaynak[:, None, :]]
    sonuc ^= r.integers(2, size=(N, 1, 2))
    taban = _taban(r, ipucu, sonuc)
    i = r.integers(8, size=N)
    j = kaynak[B, taban[3]]
    # Çift sıralar silme, tek sıralar yenilik. Her iki grupta da tam yarı.
    need = r.permuted(np.tile(B[:N // 2, None] % 2 == 0, (1, 2)), axis=0).ravel()
    bozuk = np.where(need, j, (j + r.integers(1, 3, size=N)) % 3)
    x = ipucu[B, i]
    extra = x.copy()
    extra[B, bozuk] = _kismi(r, x[B, bozuk], 7)
    x[B, bozuk] = np.where(B[:, None] % 2, _simge(r), 0)
    return _paket(taban, i, j, x, need=need, extra=extra)


def uret():
    """Her koşul için 512 dünya. U'da x[:, d] yalnız d kanalını gösterir."""
    u, g2, g4, t, n = map(np.random.default_rng, np.random.SeedSequence(KOK).spawn(5))
    return {"U": _tek(u), "G2": _cok(g2, 2), "G4": _cok(g4, 4),
            **_guven(t), "N": _eksik(n)}
