"""REV2 veri kaybı senaryoları. Yalnız geçici dosyalar, gerçek Drive ve eğitim yok."""
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from avul_s03 import kayit as K


class KayitRev(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.kok = Path(tmp.name)
        self.disk = self.kok / "sahte"

    def ac(self, yerel="vm1", drive=True, **kw):
        k = K.Kayit(self.kok / yerel, "r", "kim", self.disk if drive else None, oturum=yerel, **kw)
        self.addCleanup(k.kapat)
        k.basla("plan", {})
        return k

    @staticmethod
    def ornek(i):
        return dict(opt=dict(t=i, m={}, v={}), P=b"model", tur=i, paket=0)

    def test_yeni_vm(self):
        k = self.ac()
        k.yaz("agirlik/a.npz", b"a")
        k.durum(dict(biten=["egit:a:1"]))
        k.kontrol_yaz("a", self.ornek(1))
        k.kontrol_yaz("a", self.ornek(2))
        k.s02_yaz("s02", b"s02")
        k.kapat()
        y = self.ac("vm2")
        self.assertEqual((y.yerel / "agirlik/a.npz").read_bytes(), b"a")
        self.assertEqual(json.loads((y.yerel / "DURUM.json").read_text())["biten"], ["egit:a:1"])
        self.assertEqual(y.s02_oku("s02"), b"s02")
        self.assertEqual(y.kontrol_oku("a")[0]["tur"], 2)
        self.assertEqual(y.kontrol_yaz("a", self.ornek(3)), "ck_00003.npz")
        k = y.drive / "kurtarma/a"
        self.assertEqual(len(list(k.glob("*.npz"))), 2)
        self.assertTrue((y.yerel / "KIMLIK.json").exists())

    def test_kismi_tek_isaret(self):
        k = self.ac()
        k.yaz("a", b"ok")
        self.assertEqual(k.bitir(["a"], eksik_is=["b"])[0], "KISMI")
        for kok in k.kokler:
            self.assertTrue((kok / "KISMI.json").is_file())
            self.assertFalse((kok / "TAMAM.json").exists())
        y = self.ac()
        self.assertFalse(y.tamamlandi())
        self.assertEqual(y.bitir(["a"])[0], "TAMAM")
        self.assertFalse((k.drive / "KISMI.json").exists())

    def test_tamam_yazilamadi(self):
        k = self.ac()
        k.yaz("a", b"a")
        yaz = K.atomik_yaz

        def hedef(p, ham):
            if p == k.drive / "TAMAM.json":
                raise OSError("Drive dolu")
            return yaz(p, ham)
        with patch.object(K, "atomik_yaz", hedef), patch.object(K.time, "sleep"):
            self.assertEqual(k.bitir(["a"])[0], "KISMI")
        for kok in k.kokler:
            self.assertFalse((kok / "TAMAM.json").exists())
            self.assertTrue((kok / "KISMI.json").exists())

    def test_kuyruk_ve_kontrol_donusumu(self):
        k = self.ac()
        k.kontrol_yaz("a", self.ornek(1))
        yaz = K.atomik_yaz

        def ariza(p, ham):
            if k.drive in p.parents:
                raise OSError("Drive kesildi")
            return yaz(p, ham)
        with patch.object(K, "atomik_yaz", ariza), patch.object(K.time, "sleep"):
            for i in range(2, 6):
                k.kontrol_yaz("a", self.ornek(i))
            self.assertFalse(k.esitle())
            self.assertTrue((k.drive / "kurtarma/a/ck_00001.npz").exists())
        self.assertTrue(k.esitle())
        self.assertEqual(k.bekleyen, [])
        k.kapat()
        y = self.ac("vm2")
        self.assertEqual(y.kontrol_oku("a")[0]["tur"], 5)

    def test_yeni_surumu_sec_ve_bozuksa_geri_don(self):
        k = self.ac()
        k.kontrol_yaz("a", self.ornek(1))
        k.kontrol_yaz("a", self.ornek(2))
        ck = "kurtarma/a/ck_00002.npz"
        (k.yerel / ck).unlink()
        self.assertEqual(k.kontrol_oku("a")[0]["tur"], 2)
        for kok in k.kokler:
            (kok / ck).write_bytes(b"bozuk")
        self.assertEqual(k.kontrol_oku("a")[0]["tur"], 1)

    def test_h_sonra_e_ve_bozuk_rapor(self):
        k = self.ac(drive=False)
        k.yaz("sonuc/rapor.md", b"sonuc")
        k.bitir(["sonuc/rapor.md"])
        self.assertFalse(self.disk.exists())
        y = self.ac()
        self.assertTrue(y.tamamlandi())
        self.assertEqual((y.drive / "sonuc/rapor.md").read_bytes(), b"sonuc")
        y.kapat()
        (y.drive / "sonuc/rapor.md").write_bytes(b"bozuk")
        y = self.ac("vm2")
        self.assertFalse(y.tamamlandi())

    def test_nabiz(self):
        k = self.ac(nabiz_araligi=0.025)
        p = k.drive / "KILIT.json"
        ilk = p.read_bytes()
        for _ in range(60):
            if p.read_bytes() != ilk:
                break
            time.sleep(0.02)
        self.assertNotEqual(p.read_bytes(), ilk)
        with self.assertRaises(RuntimeError):
            self.ac("vm2", kilit_bekle=0.4)
        k.kapat()
        self.assertFalse(p.exists())

    def test_eski_oturum_yeni_kilidi_silemez(self):
        k = self.ac()
        y = self.ac("vm2", kilit_bekle=0)
        with self.assertRaises(RuntimeError):
            k.yaz("sonuc/a", b"eski")
        k.kapat()
        self.assertTrue((y.drive / "KILIT.json").is_file())
        self.assertFalse((y.drive / "sonuc/a").exists())

    def test_esit_ama_bozuk_kopyalar_tamam_sayilmaz(self):
        k = self.ac()
        k.yaz("sonuc/a", b"dogru")
        for kok in k.kokler:
            (kok / "sonuc/a").write_bytes(b"yanlis")
        sonuc, bilgi = k.bitir(["sonuc/a"])
        self.assertEqual(sonuc, "KISMI")
        self.assertIn("sonuc/a", bilgi["uyusmaz"])

    def test_kimliksiz_dizin_ve_kisayol(self):
        d = self.disk / "r"
        d.mkdir(parents=True)
        (d / "kisi.txt").write_text("x")
        with self.assertRaises(RuntimeError):
            self.ac()
        self.assertEqual(list(d.iterdir()), [d / "kisi.txt"])
        a = self.kok / "vm2"
        a.mkdir()
        (a / "r").symlink_to(d, target_is_directory=True)
        with self.assertRaises(RuntimeError):
            self.ac("vm2", drive=False)


if __name__ == "__main__":
    unittest.main()
