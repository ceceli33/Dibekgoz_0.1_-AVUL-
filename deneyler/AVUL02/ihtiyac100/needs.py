"""Sanal enerji ve iki eylem için çevrimiçi, kısa vadeli bir öğrenici."""

import math


def init():
    """İki eylemin başlangıç tahmini aynı. Tüm durum JSON uyumludur."""
    return {"energy": 0.5, "q": [[0.0, 0.0], [0.0, 0.0]]}


def probability(s):
    """Sadece mevcut enerji ve geçmişte öğrenilen ağırlıkları kullanır."""
    x = 2.0 * s["energy"] - 1.0
    rest, seek = s["q"]
    d = seek[0] - rest[0] + x * (seek[1] - rest[1])
    return 0.05 + 0.90 / (1.0 + math.exp(-d / 0.03))


def choose(s, u):
    """Dışarıdan verilen tekdüze u ile 1 dene veya 0 dinlen seçer."""
    if not 0.0 <= u <= 1.0:
        raise ValueError("u 0 ile 1 arasında olmalı")
    return int(u < probability(s))


def feedback(s, act, bit, *, learn=True):
    """Enerjiyi değiştirir, yalnız seçilen eylemi günceller ve faydayı döndürür."""
    if act not in (0, 1) or (act == 0 and bit is not None) or (act == 1 and bit not in (0, 1)):
        raise ValueError("Dinlenmede None, denemede 0 veya 1 gerekir")
    e = float(s["energy"])
    if not 0.0 <= e <= 1.0:
        raise ValueError("Enerji sınır dışında")
    after = max(0.0, e - 0.06)
    if act and bit:
        after += 0.46 * (1.0 - after)
    payoff = (1.0 - e)**2 - 1.18 * (1.0 - after)**2 - 0.09 * int(act)
    if learn:
        x = 2.0 * e - 1.0
        q = s["q"][int(act)]
        error = payoff - (q[0] + q[1] * x)
        step = 0.15 * error / (1.0 + x*x)
        q[0] += step
        q[1] += step * x
    s["energy"] = after
    return payoff
