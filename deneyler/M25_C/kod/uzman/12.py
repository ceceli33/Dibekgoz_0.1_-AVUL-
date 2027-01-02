"""M25-C · 12 · Eğitim günlüğünün 100 turunu KABUL.md'den başlayarak denetle."""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path


KOK = Path(__file__).resolve().parents[1]
HEX = re.compile(r"[0-9a-fA-F]{64}")


def tekil_nesne(ciftler):
    nesne = dict(ciftler)
    if len(nesne) != len(ciftler):
        raise ValueError("Yinelenen JSON anahtarı")
    return nesne


def denetle():
    rapor = dict(uzman=12, ok=False, satir=0, zincir_tur=0, veri_hex=0, durum_hex=0)
    try:
        once = sha256((KOK / "KABUL.md").read_bytes()).hexdigest()
        with (KOK / "egitim/turlar.jsonl").open(encoding="utf-8") as gunluk:
            for t, satir in enumerate(gunluk, 1):
                rapor["satir"] = t
                if t > 100:
                    raise ValueError("100 turdan fazla kayıt var")
                d = json.loads(satir, object_pairs_hook=tekil_nesne)
                if not isinstance(d, dict) or type(d.get("t")) is not int or d["t"] != t:
                    raise ValueError("Geçersiz tur numarası veya kayıt")
                if d.get("once") != once:
                    raise ValueError("Önceki özetle bağlantı kopuk")
                for ad in ("veri", "durum"):
                    if not isinstance(d.get(ad), str) or not HEX.fullmatch(d[ad]):
                        raise ValueError(f"{ad} geçerli SHA-256 biçiminde değil")
                    rapor[ad + "_hex"] += 1
                ozet = d.pop("ozet", None)
                once = sha256(json.dumps(d, sort_keys=True, allow_nan=False).encode()).hexdigest()
                if ozet != once:
                    raise ValueError("Tur özeti hesaplanan değerle uyuşmuyor")
                rapor["zincir_tur"] += 1
        if rapor["zincir_tur"] != 100:
            raise ValueError("100 tur tamamlanmamış")
        rapor["ok"] = True
    except (OSError, ValueError, RecursionError) as hata:
        print(f'Satır {rapor["satir"]} · {hata}', file=sys.stderr)
    return rapor


if __name__ == "__main__":
    sonuc = denetle()
    metin = json.dumps(sonuc, indent=2)
    Path(__file__).with_suffix(".json").write_text(metin + "\n", encoding="utf-8")
    print(metin)
    raise SystemExit(0 if sonuc["ok"] else 1)
