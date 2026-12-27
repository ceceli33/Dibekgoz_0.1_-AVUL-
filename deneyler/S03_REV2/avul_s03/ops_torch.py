"""AVUL S03 · PyTorch arka ucu. ops_np.py ile aynı adlar ve aynı anlam.

T4 defteri,
eğitimden önce eslik_denetimi() ile iki arka ucun aynı girdide aynı kaybı ve
gradyanı verdiğini sınar; uyuşmazlıkta eğitim başlamaz.
"""
import numpy as np
import torch
import torch.nn.functional as F

AD = "torch"
CIHAZ = torch.device("cuda" if torch.cuda.is_available() else "cpu")
DT = torch.float32
T = torch.Tensor


def ayarla_tur(dt):
    global DT
    DT = torch.float64 if dt == np.float64 else torch.float32


def ayarla_cihaz(c):
    global CIHAZ
    CIHAZ = torch.device(c)


def parametre(a):
    return torch.tensor(np.asarray(a), dtype=DT, device=CIHAZ, requires_grad=True)


def sabit(a, tur=None):
    if isinstance(a, torch.Tensor):
        return a.to(CIHAZ)
    return torch.as_tensor(np.asarray(a), dtype=DT if tur is None else tur, device=CIHAZ)


def tamsayi(a):
    return torch.as_tensor(np.asarray(a), dtype=torch.long, device=CIHAZ)


def np_(x):
    if isinstance(x, torch.Tensor):
        return x.detach().cpu().numpy()
    return np.asarray(x)


def ayir(x):
    return x.detach()


def topla(a, b): return a + b
def carp(a, b): return a * b
def bol(a, b): return a / b
def matmul(a, b): return a @ b
def tanh(x): return torch.tanh(x)
def sigmoid(x): return torch.sigmoid(x)
def exp(x): return torch.exp(x)
def log(x): return torch.log(x)
def sqrt(x): return torch.sqrt(x)


def topla_(x, eksen=None, kalsin=False):
    return x.sum() if eksen is None else x.sum(dim=eksen, keepdim=kalsin)


def ortalama(x, eksen=None, kalsin=False):
    return x.mean() if eksen is None else x.mean(dim=eksen, keepdim=kalsin)


def bicim(x, sekil): return x.reshape(sekil)
def takas(x, a, b): return x.transpose(a, b)
def birlestir(xs, eksen): return torch.cat(list(xs), dim=eksen)
def yigin(xs, eksen): return torch.stack(list(xs), dim=eksen)
def dilim(x, k): return x[k]


def gom(E, ids):
    if not isinstance(ids, torch.Tensor):
        ids = tamsayi(ids)
    return E[ids]


def logsumexp(x, eksen): return torch.logsumexp(x, dim=eksen)
def softmax(x, eksen): return torch.softmax(x, dim=eksen)


def katman_olcek(x, a, b, eps=1e-5):
    return F.layer_norm(x, (x.shape[-1],), a, b, eps)


def birim(x, eksen=-1, eps=1e-8):
    return x / torch.sqrt((x * x).sum(dim=eksen, keepdim=True) + eps)


def sec_ust(skor, k, eksen=-1):
    s = skor.detach()
    if k >= s.shape[eksen]:
        return torch.ones_like(s)
    # Kararlı sıralama: eşitlikte küçük indis önce gelir, NumPy ile aynı.
    sira = torch.sort(-s, dim=eksen, stable=True).indices
    m = torch.zeros_like(s)
    return m.scatter(eksen, sira.narrow(eksen, 0, k), 1.0)


def sifir(sekil):
    return torch.zeros(sekil, dtype=DT, device=CIHAZ)


def geri_yay(kayip):
    kayip.backward()


def gradyan(p):
    return p.grad


def gradyan_sifirla(ps):
    for p in ps:
        p.grad = None


def deger(p):
    return p.data


def yaz(p, a):
    with torch.no_grad():
        p.copy_(torch.as_tensor(a, dtype=p.dtype, device=p.device))


def zamanla_es():
    if torch.cuda.is_available():
        torch.cuda.synchronize()
