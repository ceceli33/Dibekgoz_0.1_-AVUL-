"""Uçtan uca CPU provası (PyTorch, YAPAY sözlük, sahte Drive dizini). Bilimsel sonuç üretmez.
1) E kipinde eğitim ortasında kesinti → aynı çağrıyla kaldığı yerden devam → TAMAM
2) H kipinde ayrı iki kol → Drive'a hiçbir şey yazılmadan yerel ZIP
"""
import json, os, sys, time, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from avul_s03 import kosu

kok = Path(sys.argv[1]); kaynak = kok / "sentetik_tr.gz"
olcek = dict(cfg=dict(d=24, h=16, hq=6), egitim=dict(tur_sayisi=2, grup=32), tohum=[104729])
kollar = ["S03_ANA","S02_YENIDEN"] if "--kisa" in sys.argv else [ad for ad,v in kosu.PL.KOLLAR.items() if v[-1] == "birincil"]
bagla = lambda p: os.makedirs(p + "/MyDrive", exist_ok=True)
ortak = dict(arka="torch", kaynak=str(kaynak), baglayici=bagla, kollar=kollar, olcek=olcek, kisa_sinav=True, izin_cpu=True, havuz=300)
kayit = {}
t = time.time()
r1 = kosu.baslat(kayit_istegi=True, calisma=str(kok / "E"), drive_disk=str(kok / "sahte_drive/MyDrive"), indirme_kok=str(kok), kesinti=(1, 4), **ortak)
kayit["E_1"] = dict(durum=r1["durum"], run_id=r1["run_id"], sure_s=round(time.time() - t, 1))
t = time.time()
r2 = kosu.baslat(kayit_istegi=True, calisma=str(kok / "E2"), drive_disk=str(kok / "sahte_drive/MyDrive"), indirme_kok=str(kok), **ortak)
kayit["E_2_devam"] = dict(durum=r2["durum"], run_id=r2["run_id"], sure_s=round(time.time() - t, 1))
r3 = kosu.baslat(kayit_istegi=True, calisma=str(kok / "E3"), drive_disk=str(kok / "sahte_drive/MyDrive"), indirme_kok=str(kok), **ortak)
kayit["E_3_tekrar"] = dict(durum=r3["durum"])
t = time.time()
assert r1["durum"] == "kesildi" and r2["durum"] == "TAMAM" and r3["durum"] == "önceden tamam"
assert r1["run_id"] == r2["run_id"] == r3["run_id"]
ortak["kollar"] = ["S03_ANA", "S02_YENIDEN"]
r4 = kosu.baslat(kayit_istegi=False, calisma=str(kok / "H"), drive_disk=str(kok / "sahte_drive_H/MyDrive"), indirme_kok=str(kok), **ortak)
kayit["H"] = dict(durum=r4["durum"], run_id=r4["run_id"], sure_s=round(time.time() - t, 1),
                  drive_yazildi=(kok / "sahte_drive_H").exists(), zip=[p.name for p in kok.glob("AVUL_S03_*.zip")])
assert r4["durum"]=="TAMAM" and not kayit["H"]["drive_yazildi"] and kayit["H"]["zip"]
for kol in ortak["kollar"]:
    f = f"agirlik/{kol}_104729.npz"
    assert (r2["kayit"].yerel / f).read_bytes() == (r4["kayit"].yerel / f).read_bytes()
print("PROVA_OZET", json.dumps(kayit, ensure_ascii=False))
