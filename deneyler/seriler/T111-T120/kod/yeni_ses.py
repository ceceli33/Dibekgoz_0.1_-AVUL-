"""Dört zaman kesitinde sekiz mel bandının göreli enerjisi. Her kayda 16 bayt."""

import json
import random
from pathlib import Path

import numpy as np


def iz(x: np.ndarray) -> bytes:
    """8 kHz, tek kanal. Kaydın kendisi dışında hiçbir istatistik kullanılmaz."""
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 1 or not 256 <= len(a) <= 16384 or not np.all(np.isfinite(a)):
        raise ValueError("Tek kanallı, geçerli, sonlu örnekler bekleniyor.")
    peak = float(np.max(np.abs(a)))
    if np.ptp(a) < 1e-8:
        raise ValueError("Sessiz kaydın şekli yok.")
    a = a / peak
    n = max(200, len(a))
    a = np.pad(a, (0, n - len(a) + (200 - n) % 80))
    frames = np.lib.stride_tricks.sliding_window_view(a, 200)[::80]
    power = (frames ** 2).mean(axis=1)
    active = np.flatnonzero(power >= power.max() * 10**(-27/10))
    lo, hi = max(0, active[0]-2), min(len(frames), active[-1]+3)
    # Ön vurgulama ve 25 ms Hann penceresi, 10 ms adım.
    emph = a - 0.97 * np.r_[0, a[:-1]]
    v = np.lib.stride_tricks.sliding_window_view(emph, 200)[::80][lo:hi]
    spectrum = np.abs(np.fft.rfft(v * np.hanning(200), 256)) ** 2
    # Mel ölçeğinde eşit aralıklı 8 üçgen süzgeç. Her biri birim toplamlı.
    mel = np.log1p(np.fft.rfftfreq(256, 1/8000) / 700)
    cut = np.linspace(np.log1p(90/700), np.log1p(3850/700), 10)
    filt = np.maximum(0, 1 - np.abs(mel[:, None]-cut[1:-1]) / (cut[1]-cut[0]))
    energy = spectrum @ (filt / filt.sum(axis=0))
    db = 10*np.log10(np.maximum(energy, max(1e-15, energy.max() * 1e-6)))
    db -= db.mean(axis=1, keepdims=True)
    # Çeyrekler, kenar çerçevelerini örtüşme oranıyla paylaşır.
    t = np.arange(len(db))[:, None]
    borders = np.linspace(0, len(db), 5)
    share = np.maximum(0, np.minimum(t+1, borders[1:])-np.maximum(t, borders[:-1]))
    mean_db = (share.T @ db) / share.sum(axis=0)[:, None]
    q = np.clip(np.rint(7.5 + mean_db/3), 0, 15).astype(np.uint8).ravel()
    return ((q[::2] << 4) | q[1::2]).tobytes()


def _ac(code):
    if type(code) is not bytes or len(code) != 16:
        raise ValueError("16 baytlık ses izi bekleniyor.")
    y = np.frombuffer(code, dtype=np.uint8).astype(np.int16)
    return np.column_stack((y >> 4, y & 15)).reshape(4, 8)


def bul(q: bytes, galeri: list[bytes]) -> int:
    """Toplam mutlak farkı en küçük olan ilk galeri satırını seçer."""
    if not galeri:
        raise ValueError("Galeri boş.")
    z = _ac(q)
    return min(range(len(galeri)), key=lambda i: np.abs(z - _ac(galeri[i])).sum())
