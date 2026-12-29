"""AVUL deneyindeki sınırlı, çevrimiçi öğrenen sinir bağlantıları."""

import json
import random
from pathlib import Path
from operator import mul
from array import array
from zlib import crc32


def _esik(besli, isaret=0):
    """QHM 100'deki beş girişli nöronun tek örnek için eşdeğeri."""
    return 1 if (besli ^ isaret).bit_count() >= 3 else -1


def _esik_testi():
    # engine.h'deki mantık devresini tüm giriş ve işaretlerde karşılaştır.
    for x in range(32):
        for m in range(32):
            a, b, c, d, e = [(x >> i & 1) ^ (m >> i & 1) for i in range(5)]
            ab, cd, p, q = a & b, c & d, a | b, c | d
            sonuc = (ab & q) | (cd & p) | (e & (ab | cd | (p & q)))
            if sonuc != int(_esik(x, m) > 0):
                raise AssertionError((x, m))
    return 32 * 32


# Program parametreleri sabittir. Öğrenilen durum yalnızca bağlamlar ve iki
# eylemin işaretli, birer baytlık bağlantı ağırlıklarından oluşur.
_MODES = ("karma", "ham", "esik", "carpim")
_MAGIC = b"AGS1"


def _validate(bits):
    if type(bits) is not bytes or len(bits) != 16:
        raise ValueError("16 baytlık kod bekleniyor.")


def _features(key, mode):
    n = int.from_bytes(key, "little")
    ring = n | ((n & 15) << 128)
    if mode in ("karma", "ham", "carpim"):
        x = tuple(1 if (n >> i) & 1 else -1 for i in range(128))
    if mode in ("karma", "esik"):
        h = tuple(_esik((ring >> i) & 31) for i in range(128))
    if mode == "ham":
        return (1,) + x
    if mode == "esik":
        return (1,) + h
    if mode == "carpim":
        h = tuple(x[i - 1] * x[i] for i in range(128))
    return (1,) + x + h


def _dot(w, f):
    return sum(map(mul, w, f))


class Ag:
    """İki eylem, gözlenen bağlamla açılan sınırlı sayıda ağırlık kümesi.

    predict öğrenme yapmaz. learn yalnız seçilen eylemin puanını günceller.
    Bağlam kapasitesi dolunca ilk eklenen küme çıkar.
    """
    def __init__(self, capacity=4, mode="karma"):
        if type(capacity) is not int or not 1 <= capacity <= 8 or mode not in _MODES:
            raise ValueError("Kapasite 1–8, model karma, ham, esik ya da carpim olmalı.")
        self.capacity = capacity
        self.mode = mode
        self._d = 257 if mode in ("karma", "carpim") else 129
        self._weights = {}

    def predict(self, key: bytes, context: bytes) -> int | None:
        _validate(key)
        _validate(context)
        pair = self._weights.get(context)
        if pair is None:
            return None
        f = _features(key, self.mode)
        return int(_dot(pair[1], f) > _dot(pair[0], f))

    def learn(self, key: bytes, context: bytes, action: int, reward: float):
        _validate(key)
        _validate(context)
        if type(action) is not int or action not in (0, 1):
            raise ValueError("Eylem 0 veya 1 olmalı.")
        if type(reward) not in (bool, float, int) or reward not in (0, 1):
            raise ValueError("Ödül 0 veya 1 olmalı.")
        if context not in self._weights:
            if len(self._weights) == self.capacity:
                del self._weights[next(iter(self._weights))]
            self._weights[context] = tuple(array("b", [0])*self._d for _ in range(2))
        w = self._weights[context][action]
        f = _features(key, self.mode)
        direction = 1 if reward else -1
        if direction * _dot(w, f) < self._d // 2:
            for i, bit in enumerate(f):
                w[i] = max(-127, min(127, w[i] + direction * bit))

    def dump(self) -> bytes:
        data = bytearray(_MAGIC)
        data.extend((self.capacity, _MODES.index(self.mode), len(self._weights)))
        for context, (w0, w1) in self._weights.items():
            data.extend(context)
            data.extend(w0.tobytes())
            data.extend(w1.tobytes())
        return bytes(data) + crc32(data).to_bytes(4, "little")

    @classmethod
    def restore(cls, raw: bytes):
        if (type(raw) is not bytes or len(raw) < 11 or raw[:4] != _MAGIC or
                crc32(raw[:-4]) != int.from_bytes(raw[-4:], "little")):
            raise ValueError("Ağ kaydı bozuk.")
        cap, mode, count = raw[4:7]
        if mode >= len(_MODES) or count > cap:
            raise ValueError("Ağ başlığı geçersiz.")
        state = cls(cap, _MODES[mode])
        d = state._d
        if len(raw) != 11 + (16 + 2*d) * count:
            raise ValueError("Ağ uzunluğu geçersiz.")
        pos = 7
        for _ in range(count):
            ctx = raw[pos:pos+16]
            pos += 16
            weights = raw[pos:pos+2*d]
            pos += 2*d
            if ctx in state._weights or b"\x80" in weights:
                raise ValueError("Yinelenen bağlam veya geçersiz ağırlık.")
            state._weights[ctx] = (array("b", weights[:d]), array("b", weights[d:]))
        return state
