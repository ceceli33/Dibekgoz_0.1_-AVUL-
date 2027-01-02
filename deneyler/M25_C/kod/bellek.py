"""Bağlarca 9 ile 16 olaylık geçmişleri ayrı ayrı yazıp geri oku."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

if __package__:
    from .motor.bag import Net
else:
    from motor.bag import Net


def tur(h):
    """Her dünyada yalnızca kaydedilen ağdan açılan olayları döndür."""
    if not isinstance(h, np.ndarray) or h.dtype != np.int8 or h.shape[1:] != (16, 5, 28):
        raise ValueError("Beklenen girdi int8[N,16,5,28]")
    if len(h) == 0:
        return h.copy()

    sonuc = []
    with TemporaryDirectory() as dizin:
        yol = Path(dizin) / "bag.bin"
        for i, gecmis in enumerate(h):
            ag = Net()
            for olay in gecmis:
                ag.learn(olay)
            ag.save(yol)
            okunan = Net.load(yol).rows()
            if okunan.dtype != np.int8 or not np.array_equal(okunan, gecmis):
                raise ArithmeticError(f"Dünya {i} için olay sırası veya bitler değişti")
            sonuc.append(okunan)
    return np.stack(sonuc)


if __name__ == "__main__":
    ornek = np.random.default_rng(2507).integers(-128, 128, (2, 16, 5, 28), dtype=np.int8)
    ornek[1, [1, 8, 15]] = ornek[1, 0]
    np.testing.assert_array_equal(tur(ornek), ornek, strict=True)

    with TemporaryDirectory() as dizin:
        yol = Path(dizin) / "bag.bin"
        ag = Net()
        for olay in ornek[1]:
            ag.learn(olay)
        ag.save(yol)
        veri = bytearray(yol.read_bytes())
        veri[len(veri) // 2] ^= 1
        yol.write_bytes(veri)
        try:
            Net.load(yol)
        except ValueError as hata:
            if "integrity" not in str(hata):
                raise
        else:
            raise AssertionError("Bozuk kayıt kabul edildi")
    print("2 × 16 olayda sıra, tekrarlar ve bitler korundu. Bozuk kayıt reddedildi.")
