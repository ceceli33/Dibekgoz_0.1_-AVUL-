"""AVUL 005 · Tam koşudan iki paneli ve 14 pilot kararını yeniden üret."""
import argparse
import json
from pathlib import Path
import avul005 as av


def verify(raw, published):
    if (raw.get("revision") != av.REV or published["revision"] != av.REV
            or raw.get("complete") is not True):
        raise ValueError("Tam R1 koşusu gerekir.")
    rows = raw["runs"]
    if tuple(r["seed"] for r in rows) != av.SCAN + av.TEST:
        raise ValueError("Başlangıç dizileri uyuşmuyor.")
    n = len(av.SCAN)
    for name, group in (("tarama", rows[:n]), ("dogrulama", rows[n:])):
        panel = av.summarize(group)
        checks = panel["decision"]["checks"]
        if len(checks) != 14 or panel != raw["results"][name]:
            raise ValueError("Ham kayıt ile kendi özeti uyuşmuyor.")
        expected = published["results"][name]
        print(name, sum(checks.values()), "/", len(checks), "ölçüt geçti")
        if panel != expected:
            print("Kararlar aynı mı?", checks == expected["decision"]["checks"])
            raise ValueError("Toplu ölçümler farklı. Ortam ve sürümü denetleyin.")
        print("Tüm karşılaştırmalar, toplamlar ve kararlar eşleşti.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ham", type=Path, help="Önceden tamamlanmış yerel R1 ham JSON dosyası")
    args = p.parse_args()
    official = json.loads(Path(__file__).with_name("sonuc.json").read_text(encoding="utf8"))
    data = json.loads(args.ham.read_text(encoding="utf8")) if args.ham else av.run()
    verify(data, official)
