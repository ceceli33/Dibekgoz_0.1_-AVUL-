"""Dondurulmuş ağırlıklar için yalnız okuma, özet ve sayısal girdi."""
import hashlib
import io
import numpy as np


def doldur(diziler, uz=None):
    uz = np.array([len(x) for x in diziler]) if uz is None else uz
    X = np.zeros((len(diziler), max(1, int(uz.max()))), np.int64)
    for i, x in enumerate(diziler):
        X[i, :len(x)] = x
    return X, uz


def ozet_agirlik(B, P):
    h = hashlib.sha256()
    for k in sorted(P):
        h.update(k.encode())
        h.update(np.ascontiguousarray(B.np_(P[k]), dtype=np.float32).tobytes())
    return h.hexdigest()


def ac(B, ham):
    with np.load(io.BytesIO(ham), allow_pickle=False) as f:
        return {k: B.parametre(f[k]) for k in f.files}
