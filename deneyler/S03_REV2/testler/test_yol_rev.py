"""S03 · Bağ belleği ve yerel güncelleme için küçük yapay örnekler."""
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from avul_s03 import model as M, ops_np

ARKALAR = [ops_np]
if find_spec("torch") is not None:
    from avul_s03 import ops_torch
    ARKALAR.append(ops_torch)


class Yol(unittest.TestCase):
    def setUp(self):
        self.cfg = M.ayar(d=12, h=8, hq=4, K=2, k_adres=1, k_oku=1, merkez="sabit")
        self.x = np.array([[3, 4, 5, 6], [7, 0, 0, 0]])
        self.uz = np.array([4, 1])
        self.p = M.baslat(self.cfg, 20, 5)
        self.p["W_a"].fill(0)   # eşitlikte her sözcük yalnız 0. bölgeye yazılır

    def test_yol_paylari_ve_turev(self):
        for B in ARKALAR:
            with self.subTest(arka=B.AD):
                # İlk alıcının iki geçerli yolu var. İkincinin hiç yolu yok.
                skor = B.parametre([[[0., 3.], [0., -5.], [100., 1.]]])
                pay = B.parametre([[[.25, 0.], [.75, 0.], [0., 0.]]])
                w = M._bag_agirlik(B, skor, pay)
                np.testing.assert_allclose(B.np_(w), B.np_(pay), atol=1e-7)
                B.geri_yay(B.topla_(w * B.sabit([[[1.], [0.], [2.]]])))
                for p, beklenen in ((pay, [.75, -.25, 0.]), (skor, [.1875, -.1875, 0.])):
                    g = B.np_(B.gradyan(p))
                    np.testing.assert_allclose(g[0, :, 0], beklenen, atol=1e-6)
                    np.testing.assert_array_equal(g[0, :, 1], 0.)

    def test_bos_komsu_ve_bos_merkez(self):
        # Durum vektörlerinin katkısını sıfırla, yalnız bağ okumalarını incele.
        self.p["W_o"].fill(0)
        self.p["W_m"].fill(0)
        N = M.komsuluk("uc_b")
        erisir = N[:, 0].sum(0) > 0
        for B in ARKALAR:
            with self.subTest(arka=B.AD):
                P = {k: B.parametre(v) for k, v in self.p.items()}
                iz, bos = {}, {}
                M.ileri(B, P, self.x, self.uz, self.cfg, iz=iz)
                M.ileri(B, P, self.x, self.uz, self.cfg, iz=bos,
                        mud={"alfa_perm": np.roll(np.arange(self.cfg["R"]), 1)})
                self.assertGreater(np.linalg.norm(iz["oku"][0][0]), 1e-5)
                self.assertGreater(np.linalg.norm(iz["mesaj"][0][0, erisir]), 1e-5)
                np.testing.assert_array_equal(bos["oku"], 0.)
                for oku, msg in zip(iz["oku"], iz["mesaj"]):
                    np.testing.assert_array_equal(msg[0, ~erisir], 0.)
                    # Tek sözcük ve sağında dolgu bulunan örnekte geçerli bağ yok.
                    np.testing.assert_array_equal(oku[1], 0.)
                    np.testing.assert_array_equal(msg[1], 0.)

    def test_mesaj_kesilince_yerel_guncelleme_surer(self):
        for B in ARKALAR:
            with self.subTest(arka=B.AD):
                P = {k: B.parametre(v) for k, v in self.p.items()}
                kes, yildiz, sabit = {}, {}, {}
                y, _ = M.ileri(B, P, self.x, self.uz, self.cfg, iz=kes,
                               mud={"bolge_bolge_kes": True})
                z, _ = M.ileri(B, P, self.x, self.uz, dict(self.cfg, topoloji="yildiz"), iz=yildiz)
                M.ileri(B, P, self.x, self.uz, self.cfg, iz=sabit,
                        mud={"bolge_bolge_kes": True, "bolge_ic_kes": True})
                self.assertEqual(len(kes["mesaj"]), self.cfg["K"])
                np.testing.assert_array_equal(kes["mesaj"], 0.)
                self.assertEqual(len(kes["hr"]), self.cfg["K"] + 1)
                self.assertGreater(np.linalg.norm(kes["hr"][1] - kes["hr"][0]), 1e-5)
                np.testing.assert_array_equal(sabit["hr"][-1], sabit["hr"][0])
                np.testing.assert_allclose(kes["hr"], yildiz["hr"], atol=1e-6)
                np.testing.assert_allclose(B.np_(y), B.np_(z), atol=1e-6)
                B.geri_yay(B.topla_(y * y))
                self.assertGreater(np.linalg.norm(B.np_(B.gradyan(P["W_h"]))), 1e-7)


if __name__ == "__main__":
    unittest.main()
