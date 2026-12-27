"""AVUL S03 · otomatik denetimler (NumPy, CPU). PyTorch gerektiren eşlik denetimi T4'te koşar."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from avul_s03 import dunya as D, egitim as G, kayit as K, model as M, ops_np as B, puan as PU, veri as VR  # noqa: E402


def kucuk(**k):
    return M.ayar(d=12, h=8, hq=4, **k)


def sozluk_bolucu():
    bil = set(D.RENK) | set(D.AD) | set(D.SINAV["nesne"]) | set(D.GELISTIRME["nesne"]) | {"ne", "var", "hangi", "renk", "duruyor", "masa"} | set(D.DAGITICI_NESNE) | set(D.TARIF) | {w for t in D.TARIF.values() for w in t.split()}
    return bil, VR.Bolucu(bil, {}, "kok_ek")


class Harita(unittest.TestCase):
    def test_dunya_ozellikleri_ve_sizinti(self):
        bil, bol = sozluk_bolucu()
        m, r = D.uret("sinav", 3, bol, bil, bil, kisa=True)
        self.assertFalse(r["sorun"])
        bil.update(w for z in m for w in bol.dizi(z["metin"]))
        ix = {w: i + 3 for i, w in enumerate(sorted(bil))}
        g, a = D.mühürle(m, bol, ix, 1, 5)
        # girdi dosyası yalnız kimlik ve sayı
        for x in g:
            self.assertEqual(set(x), {"id", "s"})
            self.assertTrue(all(isinstance(v, int) for v in x["s"]))
        # eş planı cevap veya yön içermez
        es = D.es_plani(a)
        self.assertTrue(all(set(e) == {"a", "b", "c", "h"} for e in es))
        # geliştirme ve sınav nesneleri ayrık
        self.assertFalse(set(D.SINAV["nesne"]) & set(D.GELISTIRME["nesne"]))

    def test_programli_kestirmeler_tam_grup_alamaz(self):
        """Konumdan kopya, sıklık ve yalnız soru üç dünyanın üçünü birden çözemez; puanlayıcı doğru anahtarı 3/3 sayar."""
        bil, bol = sozluk_bolucu()
        m, _ = D.uret("sinav", 4, bol, bil, bil, kisa=True)
        bil.update(w for z in m for w in bol.dizi(z["metin"]))
        ix = {w: i + 3 for i, w in enumerate(sorted(bil))}
        g, a = D.mühürle(m, bol, ix, 1, 5)
        ids = [x["id"] for x in g]
        E = np.random.default_rng(0).standard_normal((len(ix) + 3, 8))
        aday = np.arange(3, len(ix) + 3)
        ks = PU.kisayollar(a, ids, [x["s"] for x in g], E, aday, 1)
        for ad, tahmin in ks.items():
            aile, _ = PU.d_olcu(tahmin, a, ids, [x["s"] for x in g])
            self.assertEqual(int(aile["D2"]["grup"].sum()), 0, ad)
        # puanlama pozitif kontrolü (anahtar öğrenciye verilmez)
        cozum = np.array([a[k]["cevap_id"] for k in ids])
        aile, _ = PU.d_olcu(cozum, a, ids, [x["s"] for x in g])
        self.assertEqual(int(aile["D2"]["grup"].sum()), len(aile["D2"]["grup"]))

    def test_bolucu_ek(self):
        b = VR.Bolucu({"kutu", "kitap"}, {"kitabı": "kitap"}, "kok_ek")
        self.assertEqual(b("kutuda"), ["kutu", "+da"])
        self.assertEqual(b("kitabı"), ["kitap", "+bı"])
        self.assertEqual(VR.Bolucu({"kutu"}, {}, "kok")("kutuda"), ["kutu"])


class Model(unittest.TestCase):
    def _P(self, cfg, V=40, t=1):
        return {k: B.parametre(v) for k, v in M.baslat(cfg, V, t).items()}

    def test_ornekler_arasi_bellek_yok(self):
        cfg = kucuk()
        P = self._P(cfg)
        g = np.random.default_rng(2)
        dizi = [list(g.integers(3, 40, n)) for n in (5, 9, 3)]
        X, uz = G.doldur(dizi)
        y, _ = M.ileri(B, P, X, uz, cfg)
        for i, s in enumerate(dizi):
            X1, u1 = G.doldur([s])
            y1, _ = M.ileri(B, P, X1, u1, cfg)
            self.assertLess(float(np.abs(B.np_(y)[i] - B.np_(y1)[0]).max()), 1e-5)

    def test_merkez_kestirmesi_yok(self):
        """Merkeze gelen mesajlar kesilince çıkış girdiden bağımsızdır: gizli yan yol yok."""
        for cfg in (kucuk(), kucuk(bag=False, pencere=3), kucuk(topoloji="yildiz")):
            P = self._P(cfg)
            X, uz = G.doldur([[3, 4, 5, 6], [9, 8, 7, 30], [11, 12]])
            y, _ = M.ileri(B, P, X, uz, cfg, mud={"merkez_girdi_kes": True})
            y = B.np_(y)
            self.assertLess(float(np.abs(y - y[0]).max()), 1e-6)

    def test_es_dunyalar_ayirt_edilebilir(self):
        bil, bol = sozluk_bolucu()
        m, _ = D.uret("sinav", 4, bol, bil, bil, kisa=True)
        bil.update(w for z in m for w in bol.dizi(z["metin"]))
        ix = {w: i + 3 for i, w in enumerate(sorted(bil))}
        g, a = D.mühürle(m, bol, ix, 1, 5)
        es = D.es_plani({k: v for k, v in a.items() if v["aile"] == "D2"})
        gx = {x["id"]: x["s"] for x in g}
        cfg = kucuk()
        P = self._P(cfg, V=len(ix) + 3)
        for e in es:
            X, uz = G.doldur([gx[e["a"]], gx[e["b"]]])
            y, _ = M.ileri(B, P, X, uz, cfg)
            self.assertGreater(float(np.abs(B.np_(y)[0] - B.np_(y)[1]).max()), 1e-4)
        # Ortalama havuzlama eş dünyaları ayıramaz (kör kontrol)
        cfgh = M.ayar(mimari="HAVUZ", d=12, h=8)
        Ph = self._P(cfgh, V=len(ix) + 3)
        X, uz = G.doldur([gx[es[0]["a"]], gx[es[0]["b"]]])
        y, _ = M.ileri(B, Ph, X, uz, cfgh)
        self.assertLess(float(np.abs(B.np_(y)[0] - B.np_(y)[1]).max()), 1e-5)

    def test_yeniden_numaralama_negatif_kontrol(self):
        """Bölgeleri tutarlı biçimde yeniden numaralamak ağı değiştirmemeli."""
        cfg = kucuk()
        Pn = M.baslat(cfg, 40, 3)
        N = M.komsuluk("uc_b")
        pi = np.random.default_rng(1).permutation(27)
        P1 = {k: B.parametre(v) for k, v in Pn.items()}
        Pn2 = dict(Pn)
        Pn2["W_a"] = Pn["W_a"][:, pi]
        P2 = {k: B.parametre(v) for k, v in Pn2.items()}
        N2 = N[:, pi][:, :, pi]
        X, uz = G.doldur([[3, 4, 5, 6, 7, 8], [9, 10, 11]])
        y1, _ = M.ileri(B, P1, X, uz, cfg, sabitler=N)
        y2, _ = M.ileri(B, P2, X, uz, cfg, sabitler=N2)
        self.assertLess(float(np.abs(B.np_(y1) - B.np_(y2)).max()), 1e-5)

    def test_sinir_hucresi_ve_kenar(self):
        N = M.komsuluk("uc_b")
        der = N.sum((0, 1))
        self.assertEqual(int(N.sum()), 108)
        self.assertEqual(sorted(set(der.astype(int))), [3, 4, 5, 6])
        self.assertEqual(int(M.komsuluk("iki_b").sum()), 108)
        self.assertEqual(int(M.komsuluk("rastgele").sum()), 108)
        self.assertEqual(int(M.komsuluk("yildiz").sum()), 0)

    def test_sessiz_ve_baglantisiz_ag(self):
        for cfg in (kucuk(), kucuk(topoloji="yildiz")):
            P = self._P(cfg)
            X = np.ones((2, 5), np.int64)   # tamamen bilinmeyen
            y, ek = M.ileri(B, P, X, np.array([5, 1]), cfg)
            self.assertTrue(np.isfinite(B.np_(y)).all())
        iz = {}
        cfg = kucuk(topoloji="yildiz")
        M.ileri(B, self._P(cfg), np.array([[3, 4, 5]]), np.array([3]), cfg, iz=iz)
        self.assertEqual(iz["mesaj"], [])

    def test_icerik_karistir_ve_geri_koyma(self):
        cfg = kucuk()
        P = self._P(cfg)
        X, uz = G.doldur([[3, 4, 5, 6, 7]])
        iz = {}
        y0, _ = M.ileri(B, P, X, uz, cfg, iz=iz)
        y1, _ = M.ileri(B, P, X, uz, cfg, mud={"oku_yama": (0, iz["oku"][0])})
        self.assertEqual(float(np.abs(B.np_(y0) - B.np_(y1)).max()), 0.0)


class Egitim(unittest.TestCase):
    def _veri(self, n=96, V=50, g=np.random.default_rng(0)):
        rows = [(int(g.integers(0, 20)), [int(x) for x in g.integers(3, V, int(g.integers(3, 9)))]) for _ in range(n)]
        return dict(rows=rows, n_aday=20, sozcuk=["s%d" % i for i in range(V)])

    def test_kesinti_ve_devam_birebir(self):
        cfg = kucuk(K=2)
        ka = dict(tur_sayisi=2, grup=16)
        v = self._veri()
        tam = G.Egitici(B, cfg, v, 7, ka=ka)
        tam.egit()
        with tempfile.TemporaryDirectory() as d:
            k = K.Kayit(d, "r", "kim")
            k.basla("p", {})
            e1 = G.Egitici(B, cfg, v, 7, ka=ka)
            self.assertEqual(e1.egit(dur_sonra=(1, 2)), "kesildi")
            k.kontrol_yaz("x", e1.durum())
            durum, _ = k.kontrol_oku("x")
            e2 = G.Egitici(B, cfg, v, 7, ka=ka)
            e2.yukle(durum)
            e2.egit()
        self.assertEqual(G.ozet_agirlik(B, tam.P), G.ozet_agirlik(B, e2.P))

    def test_nan_durur(self):
        cfg = kucuk(K=2)
        e = G.Egitici(B, cfg, self._veri(), 1, ka=dict(tur_sayisi=1, grup=16))
        B.deger(e.P["W_u"])[...] = np.nan
        with self.assertRaises(FloatingPointError):
            e.egit()

    def test_sozcuk_sabit_satirlari_sifir(self):
        cfg = kucuk(K=2)
        e = G.Egitici(B, cfg, self._veri(), 1, ka=dict(tur_sayisi=1, grup=16))
        e.egit()
        self.assertFalse(np.any(B.deger(e.P["E"])[:2]))


class Kayit(unittest.TestCase):
    def test_eh(self):
        self.assertTrue(K.sor(lambda s: "E"))
        self.assertFalse(K.sor(lambda s: ""))
        self.assertFalse(K.sor(lambda s: "hayır"))
        y = iter(["belki", "x", "?"])
        with self.assertRaises(ValueError):
            K.sor(lambda s: next(y))

    def test_bozuk_kontrol_noktasi_oncekine_duser(self):
        with tempfile.TemporaryDirectory() as d:
            k = K.Kayit(d, "r", "kim")
            k.basla("p", {})
            e = G.Egitici(B, kucuk(K=1), dict(rows=[(0, [3, 4, 5])] * 20, n_aday=5, sozcuk=["a"] * 10), 1, ka=dict(tur_sayisi=1, grup=8))
            k.kontrol_yaz("x", e.durum())
            e.egit()
            k.kontrol_yaz("x", e.durum())
            son = sorted((Path(d) / "r/kurtarma/x").glob("ck_*.npz"))[-1]
            son.write_bytes(son.read_bytes()[:-50] + b"bozuk" * 10)
            durum, ad = k.kontrol_oku("x")
            self.assertEqual(ad, "ck_00001.npz")
            self.assertEqual(durum["tur"], 0)

    def test_baska_kosu_dizinine_yazmaz_ve_kilit(self):
        with tempfile.TemporaryDirectory() as d:
            k = K.Kayit(d, "r", "kim1")
            k.basla("p", {})
            with self.assertRaises(RuntimeError):
                K.Kayit(d, "r", "kim2").basla("p", {})
            # başka oturumun durgun kilidi kısa beklemeden sonra devralınır
            K.Kayit(d, "r", "kim1", oturum="baska", kilit_bekle=0.2).basla("p", {})
            # canlı başka oturum (nabız değişiyor) durdurulur
            import threading, time as _t
            canli = K.Kayit(d, "r", "kim1", oturum="canli", kilit_bekle=0.2)
            canli.basla("p", {})
            dur = threading.Event()
            def at():
                while not dur.is_set():
                    canli.nabiz(); _t.sleep(0.02)
            th = threading.Thread(target=at); th.start()
            try:
                with self.assertRaises(RuntimeError):
                    K.Kayit(d, "r", "kim1", oturum="ucuncu", kilit_bekle=1.0).basla("p", {})
            finally:
                dur.set(); th.join()

    def test_eksik_kayit_kismi_ve_zip(self):
        with tempfile.TemporaryDirectory() as d:
            k = K.Kayit(Path(d) / "y", "r", "kim", drive_kok=Path(d) / "drive")
            k.basla("p", {})
            k.yaz("a.json", b"{}")
            durum, ic = k.bitir(["a.json", "b.json"])
            self.assertEqual(durum, "KISMI")
            z = k.zip(d)
            self.assertTrue(z.exists())

    def test_drive_sonradan_kopar(self):
        with tempfile.TemporaryDirectory() as d:
            k = K.Kayit(Path(d) / "y", "r", "kim", drive_kok=Path(d) / "drive")
            k.basla("p", {})
            shutil.rmtree(Path(d) / "drive")
            (Path(d) / "drive").write_text("artık dizin değil")   # yazılamaz hale getir
            import time as _t
            eski = _t.sleep
            _t.sleep = lambda s: None
            try:
                k.yaz("c.json", b"1")
            finally:
                _t.sleep = eski
            self.assertIn("c.json", k.bekleyen)
            self.assertTrue((Path(d) / "y/r/c.json").exists())
            durum, _ = k.bitir(["c.json"])
            self.assertEqual(durum, "KISMI")

    def test_baslangicta_drive_hatasi_uzun_isi_baslatmaz(self):
        from avul_s03 import kosu
        def bozuk(p):
            raise IOError("bağlanamadı")
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError) as c:
                kosu.baslat(kayit_istegi=True, arka="numpy", calisma=d, kaynak="/yok", drive_disk=str(Path(d) / "yok/MyDrive"),
                            baglayici=bozuk, izin_cpu=True)
            self.assertIn("Uzun iş başlatılmadı", str(c.exception))
            self.assertFalse(any(Path(d).rglob("BASLADI.json")))


class Puan(unittest.TestCase):
    def test_sifir_payda_ve_sahte_olumlu(self):
        f = PU.bootstrap_fark(np.zeros((4, 0)), np.zeros((4, 0)))
        self.assertIsNone(f["fark"])
        self.assertEqual(PU.karar_ana(f, False, dict(en_az_pozitif_tohum=3, anlamli_ustunluk=0.02)), "HESAPLANAMADI")
        g = np.random.default_rng(0)
        a = (g.random((4, 256)) < 0.05).astype(int)
        b = (g.random((4, 256)) < 0.05).astype(int)
        f = PU.bootstrap_fark(a, b)
        self.assertNotEqual(PU.karar_ana(f, False, dict(en_az_pozitif_tohum=3, anlamli_ustunluk=0.02)), "OLUMLU")
        self.assertTrue(PU.karar_ana(PU.bootstrap_fark(np.zeros((4, 9)), np.zeros((4, 9))), True, {}).startswith("GÖREV"))
        self.assertIsNone(PU.anlam_olcu(np.array([]), np.array([]), np.array([]), [], np.array([], bool), 5)["oran"])


class TemizSinav(unittest.TestCase):
    def test_surec_agsiz_ve_izinsiz_dosya(self):
        from avul_s03 import kosu
        with tempfile.TemporaryDirectory() as d:
            kod = kosu.temiz_kod_kopyasi(Path(d) / "kod")
            sd = Path(d) / "s"
            sd.mkdir()
            cfg = kucuk(K=2)
            Pn = M.baslat(cfg, 30, 1)
            buf = io.BytesIO(); np.savez(buf, **Pn)
            (sd / "agirlik.npz").write_bytes(buf.getvalue())
            (sd / "ayar.json").write_text(json.dumps(cfg))
            (sd / "girdi.json").write_text(json.dumps([dict(id="M0", s=[3, 4, 5]), dict(id="M1", s=[6, 7])]))
            (sd / "aday.json").write_text(json.dumps(list(range(3, 13))))
            m = kosu.surec(sd, "sinav", "numpy", kod)
            self.assertTrue(m["ayni"])
            self.assertEqual(m["yasak_modul"], [])
            (sd / "anahtar.json").write_text("{}")
            with self.assertRaises(RuntimeError):
                kosu.surec(sd, "sinav", "numpy", kod)
            # ağ kapalı mı?
            r = subprocess.run([sys.executable, "-E", "-s", "-c", "from avul_s03 import sinav; sinav._ag_kapat(); import socket\n"
                                "try:\n socket.create_connection(('example.com',80))\nexcept OSError as e: print('KAPALI', e)"],
                               cwd=kod, capture_output=True, text=True)
            self.assertIn("KAPALI", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
