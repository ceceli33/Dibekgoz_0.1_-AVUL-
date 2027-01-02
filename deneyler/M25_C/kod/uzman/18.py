"""M25-C · 18 · Kurulum boyutu ve ornek.py küpünde tekli Motor.run ölçümleri."""
import os

os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1",
                  VECLIB_MAXIMUM_THREADS="1", BLIS_NUM_THREADS="1")

import json
import sys
import tracemalloc
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from motor import bag
from motor.ag import Motor

ISINMA, N = 25, 200


def kup(dosya):
    rng = np.random.default_rng(2501)

    def simge(*boyut):
        return rng.choice(np.array([-23, 23], np.int8), size=(*boyut, 28))

    ipucu, aday = simge(3, 2), simge(2, 2)
    satirlar = [np.stack([ipucu[0, a], ipucu[1, b], ipucu[2, c], aday[0, a], aday[1, b]])
                for a, b, c in product((0, 1), repeat=3)]
    for _ in range(4):
        satirlar.extend([simge(5)] * 2)
    m = Motor()
    for satir in satirlar:
        m.observe(satir)
    m.save(dosya)
    np.testing.assert_array_equal(Motor(state=dosya).mem.rows(), np.stack(satirlar))
    temel = ipucu[np.arange(3), [1, 0, 1]]
    yeni = temel.copy()
    yeni[0] = simge()
    return temel, yeni, aday


def tamponlar(diziler):
    """Görünümlerde yalnız benzersiz ana tamponları bir kez say."""
    bellek = {}
    for a in diziler:
        while isinstance(a.base, np.ndarray):
            a = a.base
        bellek[id(a)] = a.nbytes
    return sum(bellek.values())


def tepe(islem):
    # Sadece bu çağrının yeni izlenebilir tahsisleri. Süre serisi bundan bağımsız.
    tracemalloc.start()
    try:
        sonuc = islem()
        _, en_cok = tracemalloc.get_traced_memory()
        return en_cok, sonuc
    finally:
        tracemalloc.stop()


def olc(agirlik, durum, temel, aday, x, amac):
    sayac = [0, 0, 0]

    def oku(i):
        sayac[i] += 1
        return temel[i].copy()

    args = (x, aday, amac, oku)
    motor = Motor(agirlik, durum)
    if motor.mem._cache is not None:
        raise ValueError("İlk çağrı öncesi Bağlarca önbelleği dolu")
    soguk, ilk = tepe(lambda: motor.run(*args))
    for _ in range(ISINMA):
        motor.run(*args)
    sayac[:] = [0, 0, 0]
    eylemler = [0, 0, 0, 0]
    sure = []
    for _ in range(N):
        bas = perf_counter_ns()
        sonuc = motor.run(*args)
        dt = perf_counter_ns() - bas
        sure.append(dt)
        eylemler[sonuc["action"]] += 1
        del sonuc
    okumalar = sayac.copy()
    sicak, son = tepe(lambda: motor.run(*args))
    yukle, acilis = tepe(lambda: Motor(agirlik, durum).run(*args))
    if (okumalar != eylemler[:3] or eylemler[ilk["action"]] != N
            or son["action"] != ilk["action"] or acilis["action"] != ilk["action"]):
        raise ArithmeticError("Karar veya kanal sayacı tutarsız")
    p50, p95 = np.percentile(sure, (50, 95))
    return dict(eylem=ilk["action"], olcum=sum(okumalar), kanal=okumalar,
                sure_ms=sum(sure) / 1e6, p50_us=float(p50 / 1e3), p95_us=float(p95 / 1e3),
                sicak_tepe=sicak, soguk_tepe=soguk, yukle_tepe=yukle, ns=sure)


def rapor(durum):
    try:
        from threadpoolctl import threadpool_info
    except ImportError:
        blas = None
    else:
        blas = [{k: d[k] for k in ("internal_api", "version", "num_threads")}
                for d in threadpool_info() if d["user_api"] == "blas"]
        if any(d["num_threads"] != 1 for d in blas):
            raise RuntimeError("BLAS tek iş parçacığı kullanmıyor")

    temel, yeni, aday = kup(durum)
    klasor = KOK / "motor"
    kaynak = {p.name: p.stat().st_size for p in sorted(klasor.glob("*.py"))}
    teslim = klasor / "agirlik.npz"
    if teslim.read_bytes() != (KOK / "egitim/C111.npz").read_bytes():
        raise ValueError("Teslim ağırlığı 111 ile uyuşmuyor")
    m = Motor(state=durum)
    m.mem.rows()
    kaynak_bayt, agirlik_bayt, durum_bayt = sum(kaynak.values()), teslim.stat().st_size, durum.stat().st_size
    toplam = kaynak_bayt + agirlik_bayt + durum_bayt
    d = dict(uzman=18, kaynak=kaynak, kaynak_bayt=kaynak_bayt, agirlik_bayt=agirlik_bayt,
             durum_bayt=durum_bayt, toplam_bayt=toplam, parametre=sum(a.size for a in m.p.values()),
             parametre_bayt=tamponlar(m.p.values()), durum_ram_bayt=tamponlar(
                 a for a in vars(m.mem).values() if isinstance(a, np.ndarray)),
             onbellek_bayt=tamponlar(m.mem._cache),
             onbellek_gorunum_bayt=sum(a.nbytes for a in m.mem._cache),
             sabit_ram_bayt=tamponlar((bag.R, *bag.T, *bag.F, *bag.E)),
             python=sys.version.split()[0], numpy=np.__version__, blas=blas, isinma=ISINMA, n=N,
             notlar=[
                 "Yalnız kaynak + tek NPZ + dolu Bağlarca dosyası boyut sınırına dahil.",
                 "RAM hesabı NumPy veri tamponları. Önbellek ilk çağrıda oluşur. Sabitler R, T, F, E.",
                 "Küp 2501, bedel 0,08. Yeni 1. ipucu. Kapalı hedef 1, açık hedef 2.",
                 "0–2 kanal, 3 dur. Ölçüm sayacı ve ns dizisi yalnız 200 süreli tekli çağrıya ait.",
                 "Bayt cinsinden tracemalloc tepe değerleri ayrı birer çağrıdan gelir, RSS değildir.",
                 "Soğuk ilk run, sıcak önbellekli run, yükle NPZ ve durumu açma ile ilk run toplamı."
             ], seed={})
    for s in (111, 222, 333):
        yol = KOK / "egitim" / f"C{s}.npz"
        p = Motor(yol).p
        if p.keys() != m.p.keys() or any((p[k].shape, p[k].dtype) != (m.p[k].shape, m.p[k].dtype)
                                         for k in p):
            raise ValueError(f"{s} parametre yapısı farklı")
        boyut = yol.stat().st_size
        t = {}
        d["seed"][str(s)] = dict(agirlik_bayt=boyut, toplam_bayt=kaynak_bayt + boyut + durum_bayt,
                                 test=t)
        for ad, x, hedef in (("temiz_1", temel, 1), ("temiz_2", temel, 2),
                             ("yeni_kapali", yeni, 1), ("yeni_acik", yeni, 2)):
            t[ad] = olc(yol, durum, temel, aday, x, (hedef == 1, hedef == 2, .08))
    d["ok"] = all(r["toplam_bayt"] <= 1_000_000 for r in d["seed"].values())
    return d


if __name__ == "__main__":
    with TemporaryDirectory() as dizin:
        veri = rapor(Path(dizin) / "durum.bin")
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(veri, allow_nan=False, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(veri["toplam_bayt"], veri["ok"])
    raise SystemExit(0 if veri["ok"] else 1)
