"""AVUL S03 · Tek E/H sorusu, Drive kaydı, sürümlü kontrol noktası, devam ve ZIP.

009 save9.py ve S02 taslağındaki akış korundu ve genişletildi:
  • E: eğitimden önce Drive bağlanır, yazma + geri okuma + özet denetimi yapılır.
    Başarısızsa uzun iş başlamaz; açık hata ve H ile yerel kurtarma önerilir.
  • H, boş yanıt veya hayır: Drive'a hiçbir şey yazılmaz, sonunda yerel ZIP.
  • Geçersiz yanıt E sayılmaz; üç denemeden sonra hiçbir şey başlamaz.
  • Her yazım: geçici ad → fsync → geri oku → özet → yerine koy. TAMAM.json en son.
  • Kontrol noktaları kurtarma/ altında; sınav süreci bu dizini görmez.
  • Önceden var olan S01, S02, deneme ve kişi dosyalarına dokunulmaz: yalnız
    kendi run_id dizinine yazılır, dizin varsa ve kimliği uyuşmuyorsa durulur.
Dosya sisteminden geri okuma, Google sunucusunun teyidi değildir. Sunucu teyidi
için sonda Drive ayrılıp yeniden bağlanarak okuma denenir ve ayrıca raporlanır.
"""
import hashlib
import io
import json
import os
import secrets
import shutil
import threading
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

DRIVE_GORELI = Path("AVUL") / "S03" / "gercek" / "REV2"
SORU = "Sonuçlar Drive’a kaydedilsin mi? (E/H) [boş = H]: "


def sha(b):
    return hashlib.sha256(b).hexdigest()


def jkod(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True, indent=1, default=str) + "\n").encode("utf-8")


def zaman():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sor(girdi=input):
    for _ in range(3):
        c = str(girdi(SORU)).strip().casefold()
        if c in ("e", "evet"):
            return True
        if c in ("", "h", "hayır", "hayir"):
            return False
        print("Yalnız E veya H yaz.")
    raise ValueError("Kayıt sorusu yanıtlanmadı. Hiçbir şey başlatılmadı.")


def atomik_yaz(yol, veri):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(yol.name + "." + secrets.token_hex(6) + ".tmp")
    try:
        with gecici.open("xb") as f:
            f.write(veri)
            f.flush()
            os.fsync(f.fileno())
        if sha(gecici.read_bytes()) != sha(veri):
            raise IOError("Geçici dosya doğrulanamadı: " + yol.name)
        os.replace(gecici, yol)
        if sha(yol.read_bytes()) != sha(veri):
            raise IOError("Geri okuma doğrulanamadı: " + yol.name)
    finally:
        if gecici.exists():
            gecici.unlink()
    return sha(veri)


def drive_hedef(disk):
    disk = Path(disk)
    if not disk.is_dir():
        raise IOError("Drive'ım açılamadı.")
    hedef = disk / DRIVE_GORELI
    if any(p.is_symlink() for p in (hedef, *hedef.parents)):
        raise IOError("Kısayol üzerinden yazılamaz.")
    gercek = os.path.realpath(hedef)
    if any(x in gercek for x in (".shortcut-targets-by-id", "Shareddrives", ".Encrypted")):
        raise IOError("Uygun olmayan Drive hedefi (paylaşılan veya kısayol).")
    return hedef


def drive_bagla(disk="/content/drive/MyDrive", baglayici=None):
    """Colab'da Drive'ı bağlar veya zaten bağlıysa doğrular. Test için baglayici verilebilir."""
    disk = Path(disk)
    gercek = baglayici is None
    if disk.is_dir() and (not gercek or os.path.ismount(disk.parent)):
        return disk, False
    if baglayici is None:
        from google.colab import drive as gdrive
        baglayici = gdrive.mount
    baglayici(str(disk.parent))
    if not disk.is_dir() or (gercek and not os.path.ismount(disk.parent)):
        raise IOError("Drive bağlandı görünmüyor.")
    return disk, True


_ISARET = {"TAMAM.json", "KISMI.json", "HATA.json", "KILIT.json", "DURUM.json", "gunluk.json"}


def _yol(kok, goreli):
    ad = Path(goreli)
    if ad.is_absolute() or not ad.parts or ".." in ad.parts:
        raise ValueError("Geçersiz göreli dosya adı")
    yol = kok / ad
    if any(p.is_symlink() for p in (yol, *yol.parents)):
        raise RuntimeError("Kısayol üzerinden okunamaz veya yazılamaz")
    return yol


def _json(p):
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (FileNotFoundError, ValueError):
        return {}


def _saglam(p, h):
    try:
        return p.is_file() and sha(p.read_bytes()) == h
    except OSError:
        return False


class Kayit:
    def __init__(self, yerel_kok, run_id, kimlik, drive_kok=None, oturum=None,
                 kilit_sure=900, kilit_bekle=180, nabiz_araligi=60):
        if not run_id or Path(run_id).name != run_id or run_id == "..":
            raise ValueError("Geçersiz koşu kimliği")
        self.run_id = run_id
        self.yerel = Path(yerel_kok) / run_id
        self.drive = (Path(drive_kok) / run_id) if drive_kok else None
        self.kokler = [self.yerel] + ([self.drive] if self.drive else [])
        self.kimlik = kimlik
        self.oturum = oturum or oturum_kimligi()
        self.kilit_sure = kilit_sure
        self.kilit_bekle = kilit_bekle
        self._sahip = secrets.token_hex(12)
        self._devral = {}
        self._dur = threading.Event()
        self._es = threading.RLock()
        self._aralik = nabiz_araligi
        self._is = None
        self._kayip = False
        self._tamam = False
        self.bekleyen = []
        self.gunluk = []
        self.ozetler = {}
        self.drive_hatasi = None

    def basla(self, plan_ozeti, ek):
        for kok in self.kokler:
            kim = _yol(kok, "KIMLIK.json")
            if kim.exists():
                d = _json(kim)
                if d.get("kimlik") != self.kimlik or d.get("run_id") != self.run_id:
                    raise RuntimeError(f"{kok} başka bir koşuya ait. Hiçbir şey yazılmadı.")
            elif kok.exists() and any(kok.iterdir()):
                raise RuntimeError(f"{kok} dolu ve kimliği belirsiz. Hiçbir şey yazılmadı.")
        self._kilit_denetle()
        for kok in self.kokler:
            kok.mkdir(parents=True, exist_ok=True)
            if not (kok / "KIMLIK.json").exists():
                atomik_yaz(kok / "KIMLIK.json", jkod(dict(kimlik=self.kimlik, run_id=self.run_id)))
        try:
            self._kilit_yaz(ilk=True)
            self._is = threading.Thread(target=self._nabiz_dongusu, daemon=True)
            self._is.start()
            onceki = next((_yol(k, "BASLADI.json") for k in self.kokler
                           if _yol(k, "BASLADI.json").is_file()), None)
            if onceki:
                kayit = _json(onceki)
                if kayit.get("plan_ozeti") != plan_ozeti or kayit.get("run_id") != self.run_id:
                    raise RuntimeError("Başlangıç kaydı planla uyuşmuyor.")
            else:
                kayit = dict(run_id=self.run_id, zaman=zaman(), plan_ozeti=plan_ozeti, **ek)
            self.yaz("BASLADI.json", jkod(kayit), sessiz=True)
            if self.bekleyen:
                raise IOError("Drive başlangıç kaydı yazılamadı.")
            self._devam()
            return onceki is not None
        except BaseException:
            self.kapat()
            raise

    def _devam(self):
        """DURUM yalnız sağlam dosyaları işaretler. Yeni VM aynı dosyaları geri alır."""
        durumlar = [_json(_yol(k, "DURUM.json")) for k in self.kokler]
        d = max((v for v in durumlar if v.get("run_id") == self.run_id),
                key=lambda v: v.get("sira", 0), default={})
        tamam = {}
        for k in self.kokler:
            t = _json(_yol(k, "TAMAM.json"))
            if (t.get("durum") == "TAMAM" and t.get("run_id") == self.run_id
                    and t.get("kimlik") == self.kimlik and not t.get("eksik_is")
                    and not t.get("eksik") and not t.get("uyusmaz")
                    and isinstance(t.get("dosyalar"), dict) and t["dosyalar"]):
                tamam = t
                break
        ozet = dict(d.get("ozetler", {}))
        ozet.update(tamam.get("dosyalar", {}))
        for g, h in ozet.items():
            if g in _ISARET or g.startswith("kurtarma/"):
                continue
            self.ozetler[g] = h
            if not self.geri_al(g, h):
                self.gunluk.append(dict(zaman=zaman(), uyari="Kayıp veya bozuk dosya", dosya=g))
                tamam = {}
                continue
            if self.drive and not _saglam(_yol(self.drive, g), h):
                self._drive_yaz(g, _yol(self.yerel, g).read_bytes())
        if d:
            self.durum(d)
        if tamam and not self.bekleyen:
            if bool(self.drive) != tamam.get("drive"):
                tamam.update(drive=bool(self.drive), drive_geri_okuma="yapıldı" if self.drive else "yok (H)",
                             sunucu_teyidi="yapılmadı")
            self._tamam = self._tamam_yaz(tamam)
        if not self._tamam:
            self._sil("TAMAM.json")

    def tamamlandi(self):
        return self._tamam

    def geri_al(self, goreli, sha256=None):
        g = str(goreli)
        h = sha256 or self.ozetler.get(g)
        yer = _yol(self.yerel, g)
        if yer.is_file() and (not h or _saglam(yer, h)):
            return True
        if self.drive and h:
            p = _yol(self.drive, g)
            if p.is_file():
                ham = p.read_bytes()
                if sha(ham) == h:
                    atomik_yaz(yer, ham)
                    return True
        return False

    def _kilit_denetle(self):
        for kok in self.kokler:
            k = _yol(kok, "KILIT.json")
            if not k.exists():
                continue
            d = _json(k)
            self._devral[k] = d
            if time.time() - float(d.get("nabiz", 0)) > self.kilit_sure:
                continue
            print(f"Başka oturumun kilidi en çok {self.kilit_bekle} sn izleniyor ...", flush=True)
            bas = time.monotonic()
            while time.monotonic() - bas < self.kilit_bekle:
                time.sleep(min(20, max(0.01, self.kilit_bekle / 9)))
                if not k.exists():
                    break
                if _json(k) != d:
                    raise RuntimeError("Aynı koşu başka bir oturumda canlı olarak çalışıyor.")
            else:
                self.gunluk.append(dict(zaman=zaman(), uyari="durgun kilit devralındı", eski_oturum=d.get("oturum")))

    def _sahiplik(self, kok):
        k = _yol(kok, "KILIT.json")
        if k.exists() and _json(k).get("sahip") != self._sahip:
            self._kayip = True
            raise RuntimeError("Koşu kilidini başka oturum aldı. Yazma durduruldu.")
        return k

    def _kilit_yaz(self, ilk=False):
        with self._es:
            if self._dur.is_set():
                return
            veri = jkod(dict(oturum=self.oturum, sahip=self._sahip, nabiz=time.time(), zaman=zaman()))
            for kok in self.kokler:
                if not kok.is_dir():
                    raise IOError("Koşu klasörüne erişilemiyor")
                k = _yol(kok, "KILIT.json") if ilk else self._sahiplik(kok)
                if ilk:
                    if k.exists():
                        if self._devral.get(k) != _json(k):
                            raise RuntimeError("Kilit başka bir oturumca yenilendi.")
                        k.unlink()
                    # Boş kilide aynı anda iki oturumun girmesini önle.
                    try:
                        with k.open("xb") as f:
                            f.write(veri)
                            f.flush()
                            os.fsync(f.fileno())
                    except FileExistsError as e:
                        raise RuntimeError("Koşu başka bir oturumda başladı.") from e
                    if k.read_bytes() != veri:
                        raise IOError("Kilit doğrulanamadı.")
                else:
                    atomik_yaz(k, veri)

    def _nabiz_dongusu(self):
        while not self._dur.wait(self._aralik):
            try:
                self.nabiz()
            except Exception as h:
                self._kayip = True
                self.gunluk.append(dict(zaman=zaman(), uyari=str(h)))
                return

    def nabiz(self):
        try:
            self._kilit_yaz()
        except OSError as h:
            self.drive_hatasi = str(h)

    def kapat(self):
        self._dur.set()
        if self._is:
            self._is.join()
        for kok in self.kokler:
            try:
                k = _yol(kok, "KILIT.json")
                if _json(k).get("sahip") == self._sahip:
                    k.unlink(missing_ok=True)
            except (OSError, RuntimeError):
                pass

    def yaz(self, goreli, veri, sessiz=False):
        g = str(goreli)
        if self._kayip:
            raise RuntimeError("Kilit kaybedildi.")
        self._sahiplik(self.yerel)
        h = atomik_yaz(_yol(self.yerel, g), veri)
        if g not in _ISARET and not g.startswith("kurtarma/"):
            self.ozetler[g] = h
        if self.drive:
            self._drive_yaz(g, veri)
        if not sessiz:
            self.gunluk.append(dict(zaman=zaman(), dosya=g, sha=h[:16]))
        return h

    def _drive_yaz(self, goreli, veri, deneme=3):
        g = str(goreli)
        for i in range(deneme):
            try:
                if not self.drive.is_dir():
                    raise IOError("Drive koşu klasörü bulunamadı")
                self._sahiplik(self.drive)
                atomik_yaz(_yol(self.drive, g), veri)
                if g in self.bekleyen:
                    self.bekleyen.remove(g)
                return True
            except OSError as h:
                self.drive_hatasi = f"{type(h).__name__}: {h}"
                if i + 1 < deneme:
                    time.sleep(2 ** i)
        if g not in self.bekleyen:
            self.bekleyen.append(g)
        return False

    def esitle(self):
        if not self.drive:
            return True
        oncelik = lambda g: 2 if g.endswith("SON.json") else int(g.endswith(".sha256"))
        for g in sorted(self.bekleyen, key=oncelik):
            yer = _yol(self.yerel, g)
            if yer.is_file() and (g not in self.ozetler or _saglam(yer, self.ozetler[g])):
                self._drive_yaz(g, yer.read_bytes(), deneme=2)
        return not self.bekleyen

    def durum(self, d):
        d = dict(d, zaman=zaman(), sira=time.time_ns(), run_id=self.run_id, ozetler=self.ozetler,
                 drive_bekleyen=self.bekleyen, drive_hatasi=self.drive_hatasi)
        self.yaz("DURUM.json", jkod(d), sessiz=True)
        self.yaz("gunluk.json", jkod(self.gunluk[-2000:]), sessiz=True)

    def _surumler(self, dizin, uzanti):
        bulunan = []
        for kok in self.kokler:
            try:
                for p in _yol(kok, dizin).glob("ck_*." + uzanti):
                    if p.stem[3:].isdigit() and not p.is_symlink():
                        bulunan.append((int(p.stem[3:]), p))
            except OSError as h:
                self.drive_hatasi = str(h)
        return sorted(bulunan, key=lambda c: c[0], reverse=True)

    @staticmethod
    def _ham(p):
        s = p.with_name(p.name + ".sha256")
        if s.is_symlink() or not s.is_file():
            return None
        ham = p.read_bytes()
        return ham if sha(ham) == s.read_text().strip() else None

    def _kontrol_yaz(self, anahtar, ham, uzanti, **konum):
        dizin = Path("kurtarma") / anahtar
        surumler = self._surumler(dizin, uzanti)
        n = 1 + (surumler[0][0] if surumler else 0)
        ad = f"ck_{n:05d}.{uzanti}"
        h = self.yaz(dizin / ad, ham, sessiz=True)
        self.yaz(dizin / (ad + ".sha256"), (h + "\n").encode(), sessiz=True)
        self.yaz(dizin / "SON.json", jkod(dict(dosya=ad, sha=h, zaman=zaman(), **konum)), sessiz=True)
        # Her hedef kendi doğrulanmış iki sürümünü korur. Drive kesintisinde de
        # yereldeki süresi dolmuş kopyalar bekleyenler listesinden çıkartılır.
        hepsi = self._surumler(dizin, uzanti)
        for kok in self.kokler:
            saglam = 0
            for _, p in hepsi:
                if p.parent != kok / dizin:
                    continue
                try:
                    if saglam < 2:
                        if self._ham(p) is not None:
                            saglam += 1
                        continue
                    self._sahiplik(kok)
                    for q in (p, p.with_name(p.name + ".sha256")):
                        q.unlink(missing_ok=True)
                        g = str(q.relative_to(kok))
                        if kok == self.yerel and g in self.bekleyen:
                            self.bekleyen.remove(g)
                except (OSError, UnicodeError) as h:
                    self.gunluk.append(dict(zaman=zaman(), uyari=str(h)))
        return ad

    def _kontrol_oku(self, anahtar, uzanti):
        dizin = Path("kurtarma") / anahtar
        for _, p in self._surumler(dizin, uzanti):
            try:
                ham = self._ham(p)
                if ham is None:
                    raise ValueError("kontrol noktası özeti eşleşmedi")
                sonuc = kontrol_coz(ham) if uzanti == "npz" else ham
            except Exception as h:
                self.gunluk.append(dict(zaman=zaman(), uyari=f"Okunamadı {p.name}: {h}"))
                continue
            if p.parent != self.yerel / dizin:
                atomik_yaz(_yol(self.yerel, dizin / p.name), ham)
                atomik_yaz(_yol(self.yerel, dizin / (p.name + ".sha256")), (sha(ham) + "\n").encode())
            return sonuc, p.name
        return None, None

    def kontrol_yaz(self, anahtar, durum):
        return self._kontrol_yaz(anahtar, kontrol_kodla(durum), "npz", tur=durum["tur"], paket=durum["paket"])

    def kontrol_oku(self, anahtar):
        return self._kontrol_oku(anahtar, "npz")

    def s02_yaz(self, anahtar, ham):
        return self._kontrol_yaz(anahtar, ham, "pt")

    def s02_oku(self, anahtar):
        return self._kontrol_oku(anahtar, "pt")[0]

    def _sil(self, g):
        if g in self.bekleyen:
            self.bekleyen.remove(g)
        for kok in self.kokler:
            try:
                self._sahiplik(kok)
                _yol(kok, g).unlink(missing_ok=True)
            except OSError as h:
                if kok == self.yerel:
                    raise
                self.drive_hatasi = str(h)

    def _tamam_yaz(self, icerik):
        self._sil("KISMI.json")
        self._sil("HATA.json")
        ham = jkod(icerik)
        if self.drive and not self._drive_yaz("TAMAM.json", ham):
            self._sil("TAMAM.json")
            return False
        atomik_yaz(_yol(self.yerel, "TAMAM.json"), ham)
        return True

    def bitir(self, beklenen, sunucu_teyidi=None, eksik_is=()):
        """Ancak tüm işler ve dosyalar doğrulandıktan sonra tek bitiş işareti bırak."""
        eksik, uyusmaz, ozet = [], [], {}
        self.esitle()
        for g in sorted(set(map(str, beklenen)) - _ISARET):
            if g.startswith("kurtarma/") or g.endswith(".tmp"):
                continue
            y = _yol(self.yerel, g)
            if not y.is_file():
                eksik.append(g)
                continue
            h = sha(y.read_bytes())
            ozet[g] = h
            if self.ozetler.get(g, h) != h:
                uyusmaz.append(g)
            if self.drive:
                try:
                    d = _yol(self.drive, g)
                    if not d.is_file():
                        eksik.append("drive:" + g)
                    elif not _saglam(d, h):
                        uyusmaz.append("drive:" + g)
                except OSError as e:
                    eksik.append("drive:" + g)
                    self.drive_hatasi = str(e)
        if not ozet:
            eksik.append("dosya listesi boş")
        if sunucu_teyidi and "eşleşmedi" in sunucu_teyidi:
            uyusmaz.append("Drive yeniden bağlama")
        icerik = dict(durum="TAMAM", run_id=self.run_id, kimlik=self.kimlik, zaman=zaman(),
                      dosyalar=ozet, eksik=eksik, eksik_is=list(eksik_is), uyusmaz=uyusmaz,
                      drive=bool(self.drive), drive_geri_okuma="yapıldı" if self.drive else "yok (H)",
                      sunucu_teyidi=sunucu_teyidi or "yapılmadı")
        self._tamam = not (eksik or uyusmaz or eksik_is or self.bekleyen) and self._tamam_yaz(icerik)
        if not self._tamam:
            self._sil("TAMAM.json")
            icerik.update(durum="KISMI", drive_hatasi=self.drive_hatasi, drive_bekleyen=list(self.bekleyen))
            self.yaz("KISMI.json", jkod(icerik))
        self.kapat()
        return icerik["durum"], icerik

    def hata(self, mesaj):
        try:
            self.yaz("HATA.json", jkod(dict(zaman=zaman(), mesaj=str(mesaj)[:4000], run_id=self.run_id)))
        except Exception:
            atomik_yaz(self.yerel / "HATA.json", jkod(dict(zaman=zaman(), mesaj=str(mesaj)[:4000])))

    def zip(self, hedef_dizin, icerme=("kurtarma",)):
        hedef = Path(hedef_dizin) / f"AVUL_S03_{self.run_id}.zip"
        if hedef.exists():
            hedef = hedef.with_name(hedef.stem + "_" + secrets.token_hex(3) + ".zip")
        with zipfile.ZipFile(hedef, "x", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(self.yerel.rglob("*")):
                if not p.is_symlink() and p.is_file() and not p.name.endswith(".tmp") and not any(part in icerme for part in p.relative_to(self.yerel).parts[:1]) and p.name != "KILIT.json":
                    z.write(p, f"{self.run_id}/{p.relative_to(self.yerel)}")
        with zipfile.ZipFile(hedef) as z:
            for n in z.namelist():
                if sha(z.read(n)) != sha((self.yerel / n.split("/", 1)[1]).read_bytes()):
                    raise IOError("Yerel ZIP doğrulanamadı: " + n)
        return hedef


def oturum_kimligi(yol="/tmp/avul_s03_oturum.txt"):
    """Aynı Colab makinesinde sabit, yeni makinede farklı."""
    p = Path(yol)
    try:
        if p.exists():
            return p.read_text().strip()
        k = secrets.token_hex(6)
        p.write_text(k)
        return k
    except Exception:
        return secrets.token_hex(6)


def kontrol_kodla(d):
    """Eğitici durumunu pickle kullanmadan tek npz dosyasına yazar."""
    diz = {}
    for k, v in d["opt"]["m"].items():
        diz["m/" + k] = np.asarray(v, np.float32)
    for k, v in d["opt"]["v"].items():
        diz["v/" + k] = np.asarray(v, np.float32)
    diz["P"] = np.frombuffer(d["P"], np.uint8)
    meta = {k: v for k, v in d.items() if k not in ("opt", "P")}
    meta["opt_t"] = d["opt"]["t"]
    diz["meta"] = np.frombuffer(json.dumps(meta, default=_jsonla).encode("utf-8"), np.uint8)
    buf = io.BytesIO()
    np.savez(buf, **diz)
    return buf.getvalue()


def _jsonla(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def kontrol_coz(ham):
    with np.load(io.BytesIO(ham), allow_pickle=False) as f:
        meta = json.loads(bytes(f["meta"]).decode("utf-8"))
        m = {k[2:]: f[k] for k in f.files if k.startswith("m/")}
        v = {k[2:]: f[k] for k in f.files if k.startswith("v/")}
        P = bytes(f["P"])
    d = dict(meta)
    d["opt"] = dict(t=meta.pop("opt_t") if "opt_t" in meta else d.pop("opt_t"), m=m, v=v)
    d.pop("opt_t", None)
    d["P"] = P
    return d


def run_kimligi(kod_ozeti, plan_ozeti, veri_ozeti, tohumlar, kip):
    k = sha(json.dumps(dict(kod=kod_ozeti, plan=plan_ozeti, veri=veri_ozeti, tohum=tohumlar, kip=kip), sort_keys=True).encode())
    return k[:12], k


def temizle_gecici(dizin):
    """Yalnız bizim oluşturduğumuz geçici dizinleri siler."""
    d = Path(dizin)
    if d.exists() and (d / ".avul_s03_gecici").exists():
        shutil.rmtree(d)
