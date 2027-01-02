"""M28-C · Eğitim kodunu çağırmadan kayıt zincirini ve ağırlıkları denetle."""
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
TOHUMLAR = (111, 222, 333)
TURLAR = (1, 20, 40, 60, 80, 99, 100)
# Özet, her gruptaki parametreleri ağın kuruluş sırasıyla içerir.
BOYUT = dict(H=(3, 12), h=(12,), M=(12, 8), m=(8,), G=(8,),
             L=(9, 24), l=(24,), P=(24, 4), p=(4,), C=(3, 2))


def dogrula(kosul, mesaj):
    if not kosul:
        raise ValueError(mesaj)


def diziler(yol, gruplar):
    beklenen = {g + k: boyut for g in gruplar for k, boyut in BOYUT.items()}
    with np.load(yol, allow_pickle=False) as z:
        dogrula(sorted(z.files) == sorted(beklenen), f"{yol.name} alanları")
        for ad, boyut in beklenen.items():
            a = z[ad]
            dogrula(a.dtype == np.float64 and a.shape == boyut and np.isfinite(a).all(),
                    f"{yol.name} geçersiz dizi {ad}")
            yield ad, a.tobytes()


def denetle(say):
    dizin = KOK / "egitim"
    onceki = hashlib.sha256((KOK / "BASLANGIC.sha256").read_bytes()).hexdigest()
    satirlar = (dizin / "turlar.jsonl").read_text(encoding="utf-8").splitlines()
    say["satir"] = len(satirlar)
    dogrula(len(satirlar) == 100, "Tam 100 tur bekleniyor")
    for tur, satir in enumerate(satirlar, 1):
        veri = json.loads(satir)
        dogrula(json.dumps(veri, sort_keys=True) == satir, f"T{tur} kayıt biçimi")
        ozet = veri.pop("ozet")
        dogrula(set(veri) == {"tur", "onceki", "kayit"} and veri["tur"] == tur
                and veri["onceki"] == onceki, f"T{tur} sıra veya bağlantı")
        onceki = hashlib.sha256(json.dumps(veri, sort_keys=True).encode()).hexdigest()
        dogrula(onceki == ozet, f"T{tur} satır özeti")
        say["bag"] += 1
        dogrula(len(veri["kayit"]) == len(TOHUMLAR), f"T{tur} kayıt sayısı")
        for s, kayit in zip(TOHUMLAR, veri["kayit"]):
            ad = f"T{tur}_{s}"
            dogrula(set(kayit) == {"tur", "tohum", "kayip", "ozet"}
                    and kayit["tur"] == tur and kayit["tohum"] == s
                    and re.fullmatch("[0-9a-f]{64}", kayit["ozet"]), f"{ad} kayıt")
            kayip = kayit["kayip"]
            dogrula(isinstance(kayip, list) and len(kayip) == 2 and
                    all(type(x) in (int, float) and math.isfinite(x) for x in kayip),
                    f"{ad} kayıp")
            say["kayit"] += 1
            say["sonlu_kayip"] += len(kayip)
            if tur not in TURLAR:
                continue
            durum = dict(diziler(dizin / f"{ad}.npz", ("0", "1", "2")))
            hesap = hashlib.sha256(b"".join(durum.values())).hexdigest()
            dogrula(hesap == kayit["ozet"], f"{ad} durum özeti")
            say["kontrol_noktasi"] += 1
            if tur == 100:
                for k, ham in diziler(dizin / f"C{s}.npz", ("",)):
                    dogrula(ham == durum["0" + k], f"C{s} ile {ad} farklı dizi {k}")
                    say["eslesen_dizi"] += 1
                say["eslesen_model"] += 1
    dogrula((KOK / "motor/agirlik.npz").read_bytes() == (dizin / "C111.npz").read_bytes(),
            "Teslim ağırlığı C111 ile farklı")
    beklenen = {"BASLANGIC.sha256", "motor/agirlik.npz", "egitim/turlar.jsonl"}
    beklenen.update(f"egitim/T{t}_{s}.npz" for t in TURLAR for s in TOHUMLAR)
    beklenen.update(f"egitim/C{s}.npz" for s in TOHUMLAR)
    for satir in (KOK / "DONDU.sha256").read_text(encoding="utf-8").splitlines():
        ozet, yol = satir.split()
        dogrula(yol in beklenen, f"Beklenmeyen veya yinelenen dosya {yol}")
        dogrula(hashlib.sha256((KOK / yol).read_bytes()).hexdigest() == ozet, yol)
        beklenen.remove(yol)
        say["dondu"] += 1
    dogrula(not beklenen, f"Eksik kilitler {sorted(beklenen)}")
    return onceki


def kontrol():
    say = dict(satir=0, bag=0, kayit=0, sonlu_kayip=0, kontrol_noktasi=0,
               eslesen_model=0, eslesen_dizi=0, dondu=0)
    try:
        son = denetle(say)
    except Exception as hata:
        return dict(uzman=17, ok=False, counts=say, hata=f"{type(hata).__name__} {hata}")
    return dict(uzman=17, ok=True, counts=say, tohumlar=list(TOHUMLAR),
                turlar=list(TURLAR), son_ozet=son, teslim="C111")


if __name__ == "__main__":
    rapor = kontrol()
    metin = json.dumps(rapor, indent=2, ensure_ascii=False, allow_nan=False)
    Path(__file__).with_suffix(".json").write_text(metin + "\n", encoding="utf-8")
    print(metin)
    raise SystemExit(0 if rapor["ok"] else 1)
