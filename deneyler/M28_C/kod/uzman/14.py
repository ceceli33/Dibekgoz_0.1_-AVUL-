"""M28-C · 14 · Tek modelin kalıcı boyutu, tek çağrının belleği ve süresi."""
import gc
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import tracemalloc

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from egitim_veri import uret
from motor.ag import Motor

SINIR = 1_000_000


def tepe(cagir):
    gc.collect()
    tracemalloc.start()
    try:
        taban = tracemalloc.get_traced_memory()[0]
        sonuc = cagir()
        bayt = tracemalloc.get_traced_memory()[1] - taban
    finally:
        tracemalloc.stop()
    return kararlar(sonuc), bayt


def kararlar(sonuc):
    karar = np.stack((sonuc["ilk"], sonuc["son"])).copy()
    if karar.shape != (2, 14) or not np.isin(karar, [0, 1, 2]).all():
        raise ValueError("İki bakışta 14'er eylem bekleniyor")
    return karar


def olcum(agirlik, yol, veri):
    h, x, f = (v[0] for v in veri)
    motor = Motor(agirlik)
    for olay in h:
        motor.yaz(olay)
    motor.kaydet(yol)

    def cagir():
        return motor.calis(x, f)

    motor = Motor(agirlik, yol)
    ilk, soguk = tepe(cagir)
    tekrar, sicak = tepe(cagir)
    if not np.array_equal(tekrar, ilk) or not np.array_equal(motor.mem.rows(), h):
        raise ArithmeticError("İki bakışın kararları veya kayıttan açılan geçmiş tutarsız")

    motor = Motor(agirlik, yol)
    sure = []
    for _ in range(101):
        basla = perf_counter_ns()
        sonuc = cagir()
        sure.append((perf_counter_ns() - basla) / 1e6)
        if not np.array_equal(kararlar(sonuc), ilk):
            raise ArithmeticError("Süre ölçümünde kararlar değişti")
    p50, p95 = np.percentile(sure[1:], [50, 95])
    return dict(indis=0, ilk=ilk[0].tolist(), son=ilk[1].tolist(),
                durum_bayt=yol.stat().st_size, soguk_tepe_bayt=soguk,
                sicak_tepe_bayt=sicak, soguk_ms=sure[0],
                p50_ms=float(p50), p95_ms=float(p95))


def kontrol():
    kaynak = {str(p.relative_to(KOK)): p.stat().st_size
              for p in sorted((KOK / "motor").glob("*.py"))}
    veri, _ = uret(1, 0)
    tohumlar = {}
    with TemporaryDirectory() as dizin:
        yol = Path(dizin) / "durum.bin"
        for ad in ("C111", "C222", "C333"):
            agirlik = KOK / "egitim" / (ad + ".npz")
            ornekler = [olcum(agirlik, yol, veri)]
            durum = max(o["durum_bayt"] for o in ornekler)
            toplam = sum(kaynak.values()) + agirlik.stat().st_size + durum
            with np.load(agirlik, allow_pickle=False) as z:
                adet = sum(z[k].size for k in z.files)
            tohumlar[ad] = dict(
                kaynak_bayt=sum(kaynak.values()), agirlik_bayt=agirlik.stat().st_size,
                durum_bayt=durum, toplam_bayt=toplam, ok=toplam <= SINIR,
                parametre=adet,
                ornekler=ornekler,
            )
    return dict(
        uzman=14, ok=all(t["ok"] for t in tohumlar.values()), teslim="C111",
        toplam_bayt=tohumlar["C111"]["toplam_bayt"], parametre=tohumlar["C111"]["parametre"],
        kaynak=kaynak, tohumlar=tohumlar, sinir_bayt=SINIR,
        girdi="uret(1, 0) içindeki ilk dünya. Her çağrı iki bakışı birlikte içerir. "
              "Bu çağrılar doğruluk sınavına girmez.",
        bellek="Yüklemeden sonraki ilk ve ikinci Motor.calis çağrısının tracemalloc ile "
               "ölçülen ek tepe baytları. Toplam süreç belleği kapsam dışıdır.",
        sure="Ayrı yüklemeden sonra izleme kapalıyken ilk çağrı ve 100 sıcak çağrının "
             "ortancası ile 95. yüzdelik değeri (ms).",
    )


if __name__ == "__main__":
    sonuc = json.dumps(kontrol(), ensure_ascii=False, indent=2, allow_nan=False)
    Path(__file__).with_suffix(".json").write_text(sonuc + "\n", encoding="utf-8")
    print(sonuc)
