"""M25-C · 14 · Eğitimle ortak olan farklı 28 baytlık simgeleri say."""
from pathlib import Path
from runpy import run_path


def kontrol(test):
    """Sınav simgelerini değiştirmeden, eğitimi birer grup halinde tara."""
    if not isinstance(test, (set, frozenset)) or any(
        not isinstance(s, bytes) or len(s) != 28 for s in test
    ):
        raise ValueError("28 baytlık bytes değerlerinden oluşan bir küme gerekli")
    stream = run_path(str(Path(__file__).resolve().parents[1] / "egitim_veri.py"))["stream"]
    bos = bytes(28)
    ortak = set()
    for t in range(1, 101):
        for k in range(20):
            h, x, o, _, _, _, true = stream(t, k, 64)
            for alan in (h, x, o, true):
                # V28, simge sonundaki sıfır baytlarını da korur.
                simgeler = alan.reshape(-1, 28).view("V28").ravel().tolist()
                ortak.update(test.intersection(simgeler))
    ortak.discard(bos)
    return dict(ok=not ortak, match=len(ortak), ntest=len(test) - (bos in test))
