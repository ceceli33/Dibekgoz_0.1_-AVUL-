"""AVUL S03 · NumPy arka ucu.

Ters yönlü otomatik türev. Model kodu yalnız bu dosyadaki ve ops_torch.py
içindeki aynı adlı işlevleri kullanır. Böylece CPU provasında koşan model ile
T4'te koşan model aynı kaynak satırlarından oluşur.
"""
import numpy as np

AD = "numpy"
DT = np.float32


def ayarla_tur(dt):
    global DT
    DT = dt


class T:
    __slots__ = ("v", "g", "_ana", "_geri", "ister")
    __array_priority__ = 1000

    def __init__(self, v, ister=False, ana=(), geri=None):
        self.v = v
        self.g = None
        self.ister = ister
        self._ana = ana
        self._geri = geri

    @property
    def shape(self):
        return self.v.shape

    # İşleçler
    def __add__(s, o): return topla(s, o)
    def __radd__(s, o): return topla(o, s)
    def __sub__(s, o): return topla(s, carp(o, -1.0))
    def __rsub__(s, o): return topla(o, carp(s, -1.0))
    def __mul__(s, o): return carp(s, o)
    def __rmul__(s, o): return carp(o, s)
    def __truediv__(s, o): return bol(s, o)
    def __rtruediv__(s, o): return bol(o, s)
    def __neg__(s): return carp(s, -1.0)
    def __matmul__(s, o): return matmul(s, o)
    def __rmatmul__(s, o): return matmul(o, s)
    def __getitem__(s, k): return dilim(s, k)


def _t(x):
    if isinstance(x, T):
        return x
    return T(np.asarray(x, dtype=DT))


def _yeni(v, ana, geri):
    ister = any(a.ister for a in ana)
    return T(v, ister, ana if ister else (), geri if ister else None)


def _indir(g, sekil):
    """Yayınlanmış gradyanı özgün biçime geri toplar."""
    if g.shape == sekil:
        return g
    while g.ndim > len(sekil):
        g = g.sum(0)
    for i, n in enumerate(sekil):
        if n == 1 and g.shape[i] != 1:
            g = g.sum(i, keepdims=True)
    return g


def _ekle(t, g):
    if not t.ister:
        return
    t.g = g if t.g is None else t.g + g


def parametre(a):
    return T(np.array(a, dtype=DT), ister=True)


def sabit(a, tur=None):
    return T(np.asarray(a, dtype=DT if tur is None else tur))


def tamsayi(a):
    return np.asarray(a, dtype=np.int64)


def np_(x):
    return x.v if isinstance(x, T) else np.asarray(x)


def ayir(x):
    return T(_t(x).v)


def topla(a, b):
    a, b = _t(a), _t(b)
    v = a.v + b.v

    def geri(g):
        _ekle(a, _indir(g, a.v.shape))
        _ekle(b, _indir(g, b.v.shape))
    return _yeni(v, (a, b), geri)


def carp(a, b):
    a, b = _t(a), _t(b)
    v = a.v * b.v

    def geri(g):
        if a.ister:
            _ekle(a, _indir(g * b.v, a.v.shape))
        if b.ister:
            _ekle(b, _indir(g * a.v, b.v.shape))
    return _yeni(v, (a, b), geri)


def bol(a, b):
    a, b = _t(a), _t(b)
    v = a.v / b.v

    def geri(g):
        if a.ister:
            _ekle(a, _indir(g / b.v, a.v.shape))
        if b.ister:
            _ekle(b, _indir(-g * a.v / (b.v * b.v), b.v.shape))
    return _yeni(v, (a, b), geri)


def matmul(a, b):
    a, b = _t(a), _t(b)
    v = np.matmul(a.v, b.v)

    def geri(g):
        if a.ister:
            _ekle(a, _indir(np.matmul(g, np.swapaxes(b.v, -1, -2)), a.v.shape))
        if b.ister:
            _ekle(b, _indir(np.matmul(np.swapaxes(a.v, -1, -2), g), b.v.shape))
    return _yeni(v, (a, b), geri)


def _tekli(x, f, df):
    x = _t(x)
    v = f(x.v)

    def geri(g):
        _ekle(x, g * df(x.v, v))
    return _yeni(v, (x,), geri)


def tanh(x): return _tekli(x, np.tanh, lambda a, y: 1.0 - y * y)
def sigmoid(x): return _tekli(x, lambda a: 0.5 * (1.0 + np.tanh(0.5 * a)), lambda a, y: y * (1.0 - y))
def exp(x): return _tekli(x, np.exp, lambda a, y: y)
def log(x): return _tekli(x, np.log, lambda a, y: 1.0 / a)
def sqrt(x): return _tekli(x, np.sqrt, lambda a, y: 0.5 / y)


def topla_(x, eksen=None, kalsin=False):
    x = _t(x)
    v = x.v.sum(axis=eksen, keepdims=kalsin)

    def geri(g):
        if eksen is not None and not kalsin:
            g = np.expand_dims(g, eksen)
        _ekle(x, np.broadcast_to(g, x.v.shape).astype(x.v.dtype))
    return _yeni(np.asarray(v, dtype=x.v.dtype), (x,), geri)


def ortalama(x, eksen=None, kalsin=False):
    n = x.v.size if eksen is None else x.v.shape[eksen]
    return carp(topla_(x, eksen, kalsin), 1.0 / n)


def bicim(x, sekil):
    x = _t(x)
    eski = x.v.shape

    def geri(g):
        _ekle(x, g.reshape(eski))
    return _yeni(x.v.reshape(sekil), (x,), geri)


def takas(x, a, b):
    x = _t(x)

    def geri(g):
        _ekle(x, np.swapaxes(g, a, b))
    return _yeni(np.swapaxes(x.v, a, b), (x,), geri)


def birlestir(xs, eksen):
    xs = [_t(x) for x in xs]
    v = np.concatenate([x.v for x in xs], axis=eksen)
    sinir = np.cumsum([0] + [x.v.shape[eksen] for x in xs])

    def geri(g):
        for x, a, b in zip(xs, sinir[:-1], sinir[1:]):
            sl = [slice(None)] * g.ndim
            sl[eksen] = slice(a, b)
            _ekle(x, g[tuple(sl)])
    return _yeni(v, tuple(xs), geri)


def yigin(xs, eksen):
    return birlestir([bicim(x, x.v.shape[:eksen] + (1,) + x.v.shape[eksen:]) for x in map(_t, xs)], eksen)


def dilim(x, k):
    x = _t(x)
    v = x.v[k]

    def geri(g):
        z = np.zeros_like(x.v)
        np.add.at(z, k, g)
        _ekle(x, z)
    return _yeni(v, (x,), geri)


def gom(E, ids):
    """Satır seçimi. Gradyan yalnız kullanılan satırlara gider."""
    ids = np.asarray(ids)
    v = E.v[ids]

    def geri(g):
        z = np.zeros_like(E.v)
        np.add.at(z, ids.reshape(-1), g.reshape(-1, E.v.shape[-1]))
        _ekle(E, z)
    return _yeni(v, (E,), geri)


def logsumexp(x, eksen):
    x = _t(x)
    m = x.v.max(axis=eksen, keepdims=True)
    e = np.exp(x.v - m)
    s = e.sum(axis=eksen, keepdims=True)
    v = (np.log(s) + m).squeeze(eksen)

    def geri(g):
        _ekle(x, np.expand_dims(g, eksen) * e / s)
    return _yeni(v.astype(x.v.dtype), (x,), geri)


def softmax(x, eksen):
    x = _t(x)
    m = x.v.max(axis=eksen, keepdims=True)
    e = np.exp(x.v - m)
    y = e / e.sum(axis=eksen, keepdims=True)

    def geri(g):
        _ekle(x, y * (g - (g * y).sum(axis=eksen, keepdims=True)))
    return _yeni(y.astype(x.v.dtype), (x,), geri)


def katman_olcek(x, a, b, eps=1e-5):
    x = _t(x)
    mu = x.v.mean(-1, keepdims=True)
    xc = x.v - mu
    var = (xc * xc).mean(-1, keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xh = xc * inv
    v = xh * a.v + b.v

    def geri(g):
        if a.ister:
            _ekle(a, _indir(g * xh, a.v.shape))
        if b.ister:
            _ekle(b, _indir(g, b.v.shape))
        if x.ister:
            gx = g * a.v
            n = x.v.shape[-1]
            _ekle(x, inv * (gx - gx.mean(-1, keepdims=True) - xh * (gx * xh).mean(-1, keepdims=True)))
            del n
    return _yeni(v.astype(x.v.dtype), (x, a, b), geri)


def birim(x, eksen=-1, eps=1e-8):
    x = _t(x)
    n = np.sqrt((x.v * x.v).sum(axis=eksen, keepdims=True) + eps)
    y = x.v / n

    def geri(g):
        _ekle(x, (g - y * (g * y).sum(axis=eksen, keepdims=True)) / n)
    return _yeni(y.astype(x.v.dtype), (x,), geri)


def sec_ust(skor, k, eksen=-1):
    """En yüksek k elemanın maskesi. Gradyan geçmez, yalnız seçimi belirler."""
    s = np_(skor)
    if k >= s.shape[eksen]:
        return np.ones_like(s, dtype=DT)
    sira = np.argsort(-s, axis=eksen, kind="stable")
    m = np.zeros_like(s, dtype=DT)
    np.put_along_axis(m, np.take(sira, np.arange(k), axis=eksen), 1.0, axis=eksen)
    return m


def sifir(sekil):
    return T(np.zeros(sekil, dtype=DT))


def geri_yay(kayip):
    """kayip skaler olmalı. Bütün ataların gradyanını doldurur."""
    sira, gor = [], set()
    yigit = [(kayip, False)]
    while yigit:
        t, bitti = yigit.pop()
        if bitti:
            sira.append(t)
            continue
        if id(t) in gor:
            continue
        gor.add(id(t))
        yigit.append((t, True))
        for a in t._ana:
            if id(a) not in gor:
                yigit.append((a, False))
    kayip.g = np.ones_like(kayip.v)
    for t in reversed(sira):
        if t._geri is not None and t.g is not None:
            t._geri(t.g)
            t.g = None  # ara düğüm; yaprakların _geri işlevi yoktur


def gradyan(p):
    return p.g


def gradyan_sifirla(ps):
    for p in ps:
        p.g = None


def deger(p):
    return p.v


def yaz(p, a):
    p.v[...] = a


def zamanla_es():
    return None
