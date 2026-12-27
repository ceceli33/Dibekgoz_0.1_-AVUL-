"""NumPy arka ucunun türevleri sayısal türevle karşılaştırılır (float64)."""
import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from avul_s03 import ops_np as B, model as M, egitim as G


def sayisal(f, P, k, i, h=1e-5):
    w = B.deger(P[k]); eski = w.flat[i]
    w.flat[i] = eski + h; a = float(f())
    w.flat[i] = eski - h; b = float(f())
    w.flat[i] = eski
    return (a - b) / (2 * h)


class Turev(unittest.TestCase):
    def setUp(self):
        B.ayarla_tur(np.float64)

    def tearDown(self):
        B.ayarla_tur(np.float32)

    def _dene(self, cfg, adlar, bosluk=0.0):
        V = 40
        Pn = M.baslat(cfg, V, 3)
        P = {k: B.parametre(v.astype(np.float64)) for k, v in Pn.items()}
        g = np.random.default_rng(1)
        X = g.integers(3, V, (4, 7)); uz = np.array([7, 5, 6, 3])
        for i, u in enumerate(uz): X[i, u:] = 0
        hedef = np.array([1, 4, 2, 0]); aday = np.arange(3, 13)
        ka = dict(G.KAYIP_AYAR, lam_bosluk=bosluk)

        def f():
            k, _ = G.adim_kaybi(B, P, cfg, X, uz, hedef, aday, ka, np.random.default_rng(9), V)
            return B.np_(k)
        k, _ = G.adim_kaybi(B, P, cfg, X, uz, hedef, aday, ka, np.random.default_rng(9), V)
        B.geri_yay(k)
        for ad in adlar:
            gr = B.gradyan(P[ad])
            self.assertIsNotNone(gr, ad)
            for i in np.random.default_rng(2).choice(gr.size, min(3, gr.size), replace=False):
                s = sayisal(f, P, ad, int(i))
                self.assertAlmostEqual(float(gr.flat[i]), s, delta=1e-5 + 1e-3 * abs(s), msg=f"{ad}[{i}]")

    def test_s03_bag(self):
        cfg = M.ayar(d=8, h=6, hq=3, K=3)
        self._dene(cfg, ["E", "W_u", "W_a", "W_k", "W_v", "W_kq", "W_q", "U_q", "U_k", "D2", "g_q", "W_e", "w_s", "G_Wz", "w_dur", "W_y", "c0", "ln_a", "P_k", "beta"], bosluk=0.5)

    def test_s03_ozet_iki_b(self):
        cfg = M.ayar(d=8, h=6, hq=3, K=2, bag=False, topoloji="iki_b")
        self._dene(cfg, ["W_m", "D1", "W_hm", "W_zm", "W_o"])

    def test_s03_genis_pencere(self):
        cfg = M.ayar(d=8, h=6, hq=3, K=2, bag=False, pencere=3)
        self._dene(cfg, ["W_u", "W_a", "W_o"])

    def test_havuz_duz(self):
        self._dene(M.ayar(mimari="HAVUZ", d=8, h=4), ["W1", "W2", "E"])
        self._dene(M.ayar(mimari="DUZ", d=8, h=4), ["W_in", "G_Ur", "E", "W_u"])

    def test_s02_aktarim(self):
        self._dene(M.ayar(mimari="S02", d=8), ["E", "sira.weight", "iz.weight", "adres.weight", "yaz.weight", "komsu.weight", "yon", "gecit.weight", "oku.weight", "cikis.weight", "denge.weight"])


if __name__ == "__main__":
    unittest.main()
