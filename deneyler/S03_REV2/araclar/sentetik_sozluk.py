"""CPU provası için Kaikki biçiminde küçük, YAPAY bir Türkçe sözlük dökümü üretir.

Bu dosya gerçek Vikisözlük verisi değildir ve hiçbir bilimsel sonuç için
kullanılmaz. Yalnız ayrıştırıcı, bölme, sayısallaştırma, eğitim, kayıt, devam,
temiz sınav ve puanlama zincirinin uçtan uca çalıştığını sınamak içindir.
"""
import gzip
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from avul_s03 import dunya as D  # noqa: E402

ORTAK = ("bir ve ile olan için gibi çok küçük büyük renk nesne yer kap içinde üzerinde yapılan kullanılan "
         "eşya alet yiyecek giysi hayvan meyve sıvı sert yumuşak uzun kısa ağır hafif açık koyu ev oda").split()


def uret(yol, tohum=7, ek_baslik=700):
    r = random.Random(tohum)
    sozcuk = list(dict.fromkeys(D.RENK + list(D.AD) + D.SINAV["nesne"] + D.GELISTIRME["nesne"] + list(D.TARIF) + D.DAGITICI_NESNE
                                + ["ne", "var", "hangi", "duruyor"] + ORTAK))
    harf = "abcçdefgğhıijklmnoöprsştuüvyz"
    while len(sozcuk) < len(ORTAK) + ek_baslik + 120:
        w = "".join(r.choice(harf) for _ in range(r.randint(4, 8)))
        if w not in sozcuk:
            sozcuk.append(w)
    kayit = []
    cekim = [f for v in D.AD.values() for f in v]
    sinav_soz = D.RENK + list(D.AD) + D.SINAV["nesne"] + D.GELISTIRME["nesne"] + ["ne", "var", "hangi", "renk", "duruyor"]
    for w in sozcuk:
        tanim = []
        for _ in range(r.randint(1, 4)):
            n = r.randint(4, 12)
            parca = []
            for _ in range(n):
                u = r.random()
                parca.append(r.choice(cekim) if u < 0.12 else r.choice(sinav_soz) if u < 0.3 else r.choice(sozcuk[:400]) if u < 0.8 else r.choice(ORTAK))
            tanim.append(" ".join(parca))
        formlar = [{"form": w + e} for e in ("da", "de", "ta", "daki", "deki", "a", "ı", "ın") if r.random() < 0.6]
        if w in D.AD:
            formlar += [{"form": f} for f in D.AD[w]]
        kayit.append({"word": w, "lang_code": "tr", "senses": [{"glosses": [t]} for t in tanim], "forms": formlar})
    # birkaç çekim kaydı
    for w in list(D.AD)[:6]:
        kayit.append({"word": D.AD[w][0], "lang_code": "tr", "senses": [{"form_of": [{"word": w}], "tags": ["form-of"]}]})
    with gzip.open(yol, "wt", encoding="utf-8") as f:
        for k in kayit:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    return yol


if __name__ == "__main__":
    print(uret(sys.argv[1] if len(sys.argv) > 1 else "sentetik_tr.gz"))
