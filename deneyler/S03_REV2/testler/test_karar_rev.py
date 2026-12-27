"""REV2 denetimi. Sınav ve gerçek eğitim verisi gerektirmez."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from avul_s03 import kosu as K, dunya as D, veri as V, model as M
from araclar import sentetik_sozluk as sentetik

class Karar(unittest.TestCase):
    def test_eslesen_tohum(self):
        m=np.array([[0,1],[1,1],[0,0]])
        p=K.esli_fark(m,m[[2,0]],[1,2,3],[3,1])
        self.assertEqual(p["tohumlar"],[1,3])
        self.assertEqual(p["ci"],[0.,0.])

    def test_her_orneklemede_en_iyi(self):
        z=np.array([[1,0,1,0]])
        p=K.en_guclu_fark(z,z,1-z)
        self.assertEqual(p["fark"],0)
        self.assertLess(p["ci"][0],0)
        self.assertEqual(p["ci"][1],0)

    def test_havuz_disina_gore_soru_secme_yok(self):
        b=V.Bolucu(set(D.AD),{},"kok_ek")
        tum=set(D.SINAV["nesne"])|set(D.GELISTIRME["nesne"])|set(D.TARIF)|set(D.RENK)
        p,r=D.uret("sinav",23,b,tum,tum,kisa=True)
        q,s=D.uret("sinav",23,b,tum,set(),kisa=True)
        self.assertEqual(p,q)
        self.assertEqual(s["havuz_disi_grup"]["D2"],6)
        self.assertEqual(r["aile"]["D2"],6)

    def test_sinavda_egitim_kodu_yok(self):
        with TemporaryDirectory() as t:
            f=K.temiz_kod_kopyasi(Path(t)/"okuyucu")/"avul_s03"
            self.assertTrue((f/"okuyucu.py").is_file())
            self.assertFalse(any((f/(n+".py")).exists() for n in ("egitim","puan","dunya","veri","kosu","kayit")))

    def test_birincil_hata_kismi(self):
        with TemporaryDirectory() as t:
            p=Path(t)
            sentetik.uret(p/"s.gz")
            with patch.object(K,"egit_kol",side_effect=FloatingPointError("kontrol")):
                r=K.baslat(kayit_istegi=False, arka="numpy", calisma=t,kaynak=p/"s.gz",indirme_kok=t,
                    kollar=["S03_ANA"],kisa_sinav=True,havuz=100,olcek=dict(tohum=[104729],cfg=dict(d=12,h=8,hq=4)))
            self.assertEqual(r["durum"],"KISMI")
            self.assertTrue(list(p.rglob("KISMI.json")))
            self.assertFalse(list(p.rglob("TAMAM.json")))
            self.assertFalse(list(p.rglob("rapor.md")))
if __name__=="__main__":
    unittest.main()
