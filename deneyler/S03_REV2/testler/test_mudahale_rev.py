"""S03 tanısı • yalnız yerel, rastgele ağırlıklı küçük örnekler."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from avul_s03 import model as M, puan as PU, sinav as S


def ornek():
    a, g, es = {}, [], []
    for i in range(2):
        e = {}
        for j, d in enumerate("abc"):
            k = f"k{i}{d}"
            e[d] = k
            a[k] = dict(grup=f"g{i}", aile="D2", dunya=j, cevap_id=3 + j, bilinmeyen=0)
            g.append(dict(id=k, s=[6 + i, 7, 3 + j, 9, 3 + ((j + 1) % 3), 3 + ((j + 2) % 3)]))
        es.append(e)
    return a, g, es


class Denetim(unittest.TestCase):
    def test_dislanan_yok(self):
        a, g, _ = ornek()
        a["k0a"]["bilinmeyen"] = 1
        a["k1b"]["cevap_id"] = 24
        aile, ok = PU.d_olcu([3, 4, 5, 3, 24, None], a, [x["id"] for x in g],
                             [x["s"] for x in g], np.arange(3, 16))
        self.assertEqual(ok.tolist(), [False, True, True, True, False, False])
        self.assertEqual(aile["D2"]["grup"].tolist(), [0, 0])

    def test_gecis(self):
        a, g, es = ornek()
        E = np.eye(8)
        # İlk örnek zaten eş cevabında. İkincisi gerçekten yön değiştirir.
        T = dict(taban=E[[[4, 4], [3, 4]]], oku0_es=E[[4, 4]])
        for ad in ("taban", "merkez_sabit", "merkez_rastgele", "merkez_havuz"):
            T["D2_ilk_" + ad] = np.array([[3, 4, 5], [3, 4, 5]])
        T["D2_ilk_merkez_sabit"][:, 2] = 4  # C yanlışsa tam grup yok
        def olc():
            return PU.mudahale_olcu(T, a, es, E, np.arange(3, 8), None)
        o = olc()
        self.assertEqual(o["oku0_es"]["es_yonune_gecis"], 1)
        self.assertEqual(o["d2_grup"]["taban"], [1, 1])
        self.assertEqual(o["d2_grup"]["merkez_sabit"], [0, 0])
        self.assertEqual(len(o["oku0_es"]["kayma_dizisi"]), 2)
        a["k1b"]["bilinmeyen"] = 2
        self.assertEqual(olc()["oku0_es"]["es_yonune_gecis"], 0)
        a["k0a"]["cevap_id"] = -1
        self.assertEqual(olc()["oku0_es"]["kayma_ci"], [None, None])
        self.assertEqual(olc()["d2_grup"]["taban"], [0, 0])
        del T["D2_ilk_merkez_sabit"]
        with self.assertRaises(ValueError):
            olc()

    def test_mudahale(self):
        for name in ("numpy", "torch"):
            with self.subTest(arka=name), tempfile.TemporaryDirectory() as d:
                B = S._arka(name)
                if name == "torch":
                    B.ayarla_cihaz("cpu")
                cfg = M.ayar(d=12, h=8, hq=4)
                P = {k: B.sabit(v) for k, v in M.baslat(cfg, 18, 194).items()}
                a, g, es = ornek()
                dz = Path(d)
                (dz / "es.json").write_text(json.dumps(es))
                aday = np.arange(3, 18)
                T = S.tani(dz, B, P, cfg, g, aday)
                m = PU.mudahale_olcu(T, a, es, B.np_(P["E"]), aday, None)
                self.assertEqual(len(m["d2_grup"]), 4)
                for key in m["d2_grup"]:
                    self.assertEqual(T["D2_ilk_" + key].shape, (2, 3))
                self.assertGreater(m["oku0_es"]["en_buyuk_fark"], 0)
                self.assertLess(m["oku0_geri"]["en_buyuk_fark"], 1e-5)
                self.assertEqual(m["oku0_ayni_dunya"]["en_buyuk_fark"], 0)
                ilk = S.tahmin(dz, B, P, cfg, g, aday)[2][:, 0]
                np.testing.assert_array_equal(ilk, T["D2_ilk_taban"].reshape(-1))


if __name__ == "__main__":
    unittest.main()
