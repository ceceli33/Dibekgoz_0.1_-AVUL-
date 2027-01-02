"""M28-C · Öğrenilen her dizide toplam kaybın merkezi fark denetimi."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import EGIT
import egitim_veri
import numpy as np

ADIM, TOL = 1e-5, 1e-6

def kontrol():
    veri = egitim_veri.uret(1, 0, n=5)
    kayit = {}
    for seed in (111, 222, 333):
        p, _, _ = EGIT.init(seed)
        kayip, g = EGIT.loss(p, veri)
        if set(p) != set(g) or not np.isfinite(kayip).all():
            raise ValueError("Eksik türev veya sonlu olmayan kayıp")
        rng = np.random.default_rng([2816, seed])
        satir = kayit[str(seed)] = {}
        for ad, a in p.items():
            if a.shape != g[ad].shape or not np.isfinite(g[ad]).all():
                raise ValueError(ad)
            indis = rng.choice(a.size, min(3, a.size), replace=False).tolist()
            hata = []
            for i in indis:
                eski = a.flat[i]
                try:
                    a.flat[i] = eski + ADIM
                    arti = np.sum(EGIT.loss(p, veri)[0])
                    a.flat[i] = eski - ADIM
                    eksi = np.sum(EGIT.loss(p, veri)[0])
                finally:
                    a.flat[i] = eski
                fark = (arti - eksi) / (2 * ADIM)
                if not np.isfinite(fark):
                    raise ArithmeticError(ad)
                hata.append(float(abs(fark - g[ad].flat[i])))
            satir[ad] = dict(indis=indis, hata=hata)
    hatalar = [v for s in kayit.values() for t in s.values() for v in t["hata"]]
    return dict(uzman=16, ok=max(hatalar)<TOL, count=len(hatalar),
                error=max(hatalar), olcu="En büyük mutlak türev farkı",
                adim=ADIM, tolerans=TOL, veri="uret(1, 0, n=5)", tohumlar=kayit)

if __name__ == "__main__":
    sonuc = kontrol()
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(sonuc, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
        encoding="utf-8")
    print({k:v for k,v in sonuc.items() if k != "tohumlar"})
    if not sonuc["ok"]:
        raise SystemExit(1)
