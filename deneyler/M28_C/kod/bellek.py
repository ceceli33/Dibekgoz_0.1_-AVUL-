"""Bağlarca 9 ile her dünyanın sekiz olayını ayrı bir ağa yazıp geri oku."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

if __package__:
    from .motor.bag import Net
else:
    from motor.bag import Net


def tur(h):
    """Yalnızca diske kaydedilip yeniden açılan ağın satırlarını döndür."""
    if not isinstance(h, np.ndarray) or h.dtype != np.int8 or h.shape[1:] != (8, 5, 28):
        raise ValueError("Beklenen girdi int8[N,8,5,28]")
    sonuc = np.empty(h.shape, dtype=np.int8)
    if len(h) == 0:
        return sonuc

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
            sonuc[i] = okunan
    return sonuc


if __name__ == "__main__":
    from time import perf_counter

    ornek = np.random.default_rng(2606).integers(-128, 128, (30, 8, 5, 28), dtype=np.int8)
    ornek[0, [1, 4, 7]] = ornek[0, 0]
    ornek[1, ::2] = -128
    ornek[1, 1::2] = 127
    ornek[2] = 0
    basla = perf_counter()
    acilan = tur(ornek)
    sure = perf_counter() - basla
    np.testing.assert_array_equal(acilan, ornek, strict=True)
    np.testing.assert_array_equal(tur(ornek[:0]), ornek[:0], strict=True)

    with TemporaryDirectory() as dizin:
        yol = Path(dizin) / "bag.bin"
        ag = Net()
        for olay in ornek[0]:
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
    print(f"30 × 8 olayda sıra, tekrarlar ve uç değerler korundu ({sure:.3f} sn). "
          "Bozuk kayıt reddedildi.")
