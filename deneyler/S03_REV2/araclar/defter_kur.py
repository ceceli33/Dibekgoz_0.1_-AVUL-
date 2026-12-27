"""Kaynak ZIP'ini (sabit sıra ve tarih) ve onu gömülü taşıyan T4 defterini kurar."""
import base64, hashlib, io, json, sys, zipfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
DAHIL = ["avul_s03/*.py", "testler/*.py", "araclar/*.py", "gereksinimler.txt", "KAYNAK.txt", "REPRODUCE.md", "karar.json"]


def paket():
    dosyalar = sorted({p for d in DAHIL for p in KOK.glob(d) if p.is_file() and "__pycache__" not in p.parts})
    satir = []
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in dosyalar:
            ad = str(p.relative_to(KOK))
            b = p.read_bytes()
            satir.append(f"{hashlib.sha256(b).hexdigest()}  {ad}")
            zi = zipfile.ZipInfo(ad, date_time=(2026, 12, 27, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, b)
        zi = zipfile.ZipInfo("SHA256SUMS", date_time=(2026, 12, 27, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(zi, "\n".join(satir) + "\n")
    return buf.getvalue(), len(dosyalar)


MD = """# AVUL S03 · REV2 · Sözlük pilotunu yeniden çalıştırma

Bu defter **S03 REV2** deneyine aittir. S04’ün keşif çalışmaları ayrı yürütülür.

- T4 GPU ile BAŞLAT hücresini çalıştırmak Kaikki Türkçe Vikisözlük dökümünü indirir ve özeti doğrulandıktan sonra sekiz turluk eğitimi başlatır. Sürüm değişirse işlem durur.
- Varsayılan plan 18 kol ve en çok 69 eğitim içerir. İkincil kollara başlama süresi sınırlıdır. Bütün koşu birkaç saat sürebilir ve kopya başına birkaç GB depolama gerektirir.
- **H** veya boş yanıtla yerel ZIP üretilir. **E** seçeneği kullanıcı izniyle Drive’a yazar. Devam etmek için aynı ortam ayarlarıyla aynı hücreyi yeniden çalıştırın.
- Sonuçlar `sonuc/rapor.md` içinde bulunur. `TAMAM.json` bitişi, `KISMI.json` eksik bir aşamayı gösterir. Yerel arşiv ağırlık ve özel kayıt içerebilir.
- İki bağlantının üç farklı dünyasında da doğru ilk tahmin aranır. Pilotun 256 grubundan 76’sı tam kapsamlıdır. Dört bağlantı bölümünde tüm girdilerde bilinmeyen birim bulunduğundan bu bölüm yorumlanamaz.
"""


BASLAT = '''#@title AVUL S03 · BAŞLAT  (bilerek çalıştırın)
import base64, hashlib, io, os, sys, tempfile, zipfile
from pathlib import Path
PAKET_SHA256 = "{sha}"
PAKET = "{b64}"
ham = base64.b64decode(PAKET)
if hashlib.sha256(ham).hexdigest() != PAKET_SHA256:
    raise SystemExit("Gömülü kaynak paketi bozuk. Hiçbir şey başlatılmadı.")
KOD = Path(tempfile.mkdtemp(prefix="avul_s03_rev2_"))
with zipfile.ZipFile(io.BytesIO(ham)) as paket:
    if any(Path(x).is_absolute() or ".." in Path(x).parts for x in paket.namelist()):
        raise SystemExit("Geçersiz paket yolu.")
    paket.extractall(KOD)
for mod in tuple(sys.modules):
    if mod == "avul_s03" or mod.startswith("avul_s03."):
        del sys.modules[mod]
sys.path.insert(0, str(KOD))
try:
    import torch
    GPU = torch.cuda.is_available()
except Exception:
    GPU = False
if not GPU:
    raise SystemExit("GPU bulunamadı. Çalışma zamanı türünü T4 GPU yapın ve hücreyi yeniden çalıştırın. CPU'ya geçilmedi.")
print("Kaynak paketi doğrulandı ·", PAKET_SHA256[:16], "· GPU:", torch.cuda.get_device_name(0))
from avul_s03 import kosu
if Path(kosu.__file__).resolve().parents[1] != KOD.resolve():
    raise SystemExit("Yanlış kod sürümü. Hücre durduruldu.")
SONUC = kosu.baslat(arka="torch")
print("Durum:", SONUC.get("durum"), "· run_id:", SONUC.get("run_id"))
'''

def defter(ham):
    b64 = base64.b64encode(ham).decode()
    sha = hashlib.sha256(ham).hexdigest()
    hucre = lambda tur, metin, **k: dict(cell_type=tur, metadata=k.get("meta", {}), source=metin.splitlines(True), **({"outputs": [], "execution_count": None} if tur == "code" else {}))
    nb = dict(nbformat=4, nbformat_minor=5, metadata=dict(accelerator="GPU", colab=dict(provenance=[], gpuType="T4", name="Avul_S03_T4_REV2.ipynb"),
              kernelspec=dict(name="python3", display_name="Python 3"), language_info=dict(name="python")),
              cells=[hucre("markdown", MD), hucre("code", BASLAT.replace("{sha}", sha).replace("{b64}", b64), meta=dict(cellView="form"))])
    for i, c in enumerate(nb["cells"]):
        c["id"] = f"avul-s03-{i}"
    return json.dumps(nb, ensure_ascii=False, indent=1).encode("utf-8"), sha


if __name__ == "__main__":
    cikis = Path(sys.argv[1]); cikis.mkdir(parents=True, exist_ok=True)
    ham, n = paket()
    (cikis / "Avul_S03_REV2.zip").write_bytes(ham)
    nb, sha = defter(ham)
    (cikis / "Avul_S03_T4_REV2.ipynb").write_bytes(nb)
    print(json.dumps(dict(dosya=n, zip_sha256=sha, zip_bayt=len(ham), defter_bayt=len(nb))))
