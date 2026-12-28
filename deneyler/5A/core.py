"""Dibekgoz 006B Ders 3 öğrencisi için donmuş NumPy okuması.

Kaynak: Mustafa Akbaş, ceceli33/Dibekgoz, okul/006B/Dibekgoz_006B_Ders3_T4.py
Git blob f9a472e2c747bed76a5efa9c87fb5385e97043da. govde, eski_oku,
ag_tam ve gecici_yap hesapları NumPy'ye uyarlanmıştır. Bu dosya eğitim
yapmaz, çevre üretmez, geçmiş bellekten yeni örnek etiketlemez. Craftax
Classic 1.7.0 simülasyonu ayrıca gerekir. Gözlem [B,1345], geçici [B,21].
"""
from pathlib import Path
from types import MappingProxyType
import hashlib
import io
import json
import numpy as np

CORE_SHA = 'f6765e856627d8516343648be301554b28cd3fac03de58a0101ddb8b4ce9fc0e'
CORE_BLOB = 'ccff4f296387f05a31311dc03db077272e328512'
WEIGHTS_SHA = '24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4'
SEED_SHA = '4ce7cc7adc776e46d98e8010f2cc45ec53dd1e35a7245d04865700888d732ccd'
PAIRS = np.triu_indices(8, 1)
NEEDS = slice(1335, 1339)


def _freeze(a):
    a.flags.writeable = False
    return a


def _check(a, shape):
    a = np.asarray(a, dtype=np.float32)
    if a.shape != shape or not np.isfinite(a).all():
        raise ValueError(f'Sonlu dizi ve {shape} biçimi bekleniyor, gelen biçim {a.shape}')
    return a


def _sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -40, 40)))


def _unit(x):
    return x / np.sqrt(np.sum(x*x, axis=1, keepdims=True) + 1.e-8)


def _weight_id(p):
    sig = hashlib.sha256()
    for key, value in sorted(p.items()):
        a = np.ascontiguousarray(value)
        blob = f'{a.dtype.str}{a.shape}'.encode() + a.tobytes()
        sig.update(key.encode())
        sig.update(hashlib.sha256(blob).hexdigest().encode())
    return sig.hexdigest()


def temporary_from_transition(actions, before, after, reset=None):
    """Ürettikten sonraki adımda kullan. 'after' sıfırlamadan önceki gözlemdir."""
    a = np.asarray(actions)
    if a.ndim != 1 or a.dtype.kind not in 'iu' or np.any((a < 0) | (a >= 17)):
        raise ValueError('Eylem dizisi [B], her eylem 0..16 arasında tamsayı olmalı')
    o1 = _check(before, (len(a), 1345))
    o2 = _check(after, (len(a), 1345))
    differences = np.rint((o2[:, NEEDS] - o1[:, NEEDS])*10) / 10
    temp = np.column_stack((np.eye(17, dtype=np.float32)[a], differences))
    if reset is not None:
        r = np.asarray(reset, dtype=bool)
        if r.shape != a.shape:
            raise ValueError('Sıfırlama dizisi [B] olmalı')
        temp[r] = 0
    return temp


class FrozenCore:
    """Sabit ders 3 ağı, aktarılan tehlike devresi ve 64 yuvalı belleği."""
    def __init__(self, path):
        raw = Path(path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != CORE_SHA:
            raise ValueError('Dibekgoz 006B/son.npz özet uyuşmazlığı')
        with np.load(io.BytesIO(raw), allow_pickle=False) as data:
            self.meta = json.loads(str(data['meta']))
            self.memory = MappingProxyType({k[7:]: _freeze(data[k]) for k in data if k.startswith('bellek/')})
            self.par = MappingProxyType({k[4:]: _freeze(data[k]) for k in data if k.startswith('par/')})
            seed = data['tohum_npz'].tobytes()
        if (self.meta['ogrenci'] != '005R-106-4-0' or self.meta['ders'] != 3
            or self.meta['agirlik'] != WEIGHTS_SHA or _weight_id(self.par) != WEIGHTS_SHA
            or hashlib.sha256(seed).hexdigest() != SEED_SHA):
            raise ValueError('Öğrenci, ağırlık veya 004 tohumu uyuşmuyor')
        with np.load(io.BytesIO(seed), allow_pickle=False) as prior:
            self.u, self.g, self.iz = (_freeze(np.array(prior[k][0], dtype=np.float32)) for k in ('u', 'g', 'iz'))
        self.param_count = sum(a.size for a in self.par.values())
        m = self.memory
        self.keys = _freeze(_unit(self._body(m['obs']) @ self.par['anahtar']))
        self.values = _freeze(np.column_stack((m['sonuc'], np.eye(17, dtype=np.float32)[m['eylem']])))

    def _body(self, obs):
        p = self.par
        cells = np.maximum(0, obs[:, :1323].reshape(-1, 63, 21) @ p['hucre_w'] + p['hucre_b'])
        return np.tanh(np.column_stack((cells.reshape(len(obs), -1), obs[:, 1323:]))
                       @ p['govde_w'] + p['govde_b'])

    def _alarm(self, bits):
        i, j = PAIRS
        z = np.column_stack((bits, bits[:, i]*bits[:, j], np.ones_like(bits[:, :1])))
        return np.column_stack((self.g * _sigmoid(z @ self.u), _sigmoid(z @ self.iz.T)))

    def forward(self, obs, temporary=None, mask=(1, 1, 1)):
        """mask = [004 alarm, 004 anılar, ders 3 belleği]. Ham logit ve risk döner."""
        n = len(obs)
        obs = _check(obs, (n, 1345))
        if not n:
            raise ValueError('En az bir gözlem gerekir')
        temp = np.zeros((n, 21), dtype=np.float32) if temporary is None else _check(temporary,(n, 21))
        mask = _check(mask, (3,))
        p = self.par
        h = self._body(obs)
        old = self._alarm(np.tanh(h @ p['duyu_w'] + p['duyu_b']))
        gates = _sigmoid(p['kapi_eski'])*mask[[0,1,1]]
        sim = np.exp(p['keskin']) * (_unit(h @ p['anahtar']) @ self.keys.T)
        sim[:, ~self.memory['dolu']] = -1.e9
        scores = np.column_stack((np.full((n, 1), p['bos'], dtype=np.float32), sim))
        scores -= scores.max(1, keepdims=True)
        scores = np.exp(scores)
        w = scores[:, 1:] / scores.sum(1, keepdims=True)
        new = w @ self.values
        x = np.column_stack((h, temp, gates*(2*old-1), _sigmoid(p['kapi_yeni'])*mask[2]*new))
        x = np.tanh(x @ p['orta_w'] + p['orta_b'])
        return dict(logits=x@p['eylem_w']+p['eylem_b'], risk=x@p['risk_w']+p['risk_b'],
                    value=(x@p['deger_w']+p['deger_b'])[:,0], weights=w,
                    h=h, x=x, eski=old, yeni=new)
