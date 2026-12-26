"""AVUL 004 R1 · İki paneli ve ek toplamları yeniden hesapla.

Bu dizinde tam tekrar için python3 denetim.py, önceden tamamlanan ham
koşuyu denetlemek için python3 denetim.py --ham kosu.json kullanılır.
Yerel birebir tekrarın ortamı NumPy 2.4.6, tek iş parçacıklı OpenBLAS
ve Haswell çekirdeğidir. Uyumlu işlemcilerde kabuk komutu

OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 python3 denetim.py

Süre, öğrenilen katsayılar ve tekil başlangıçların kayıtları yayımlanmaz.
"""
import argparse
import json
from pathlib import Path

import avul004 as av


PANELS = (("tarama", av.SCAN), ("dogrulama", av.TEST))
QUERIES_PER_SIGN = 24
PUBLIC = Path(__file__).resolve().with_name("sonuc.json")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def count(rate, denominator):
    """Orijinal oranlar yuvarlanmamıştır. Olası tam sayıya dönüşü denetle."""
    raw = rate * denominator
    check(0 <= rate <= 1 and abs(raw - round(raw)) < 1e-8, "Geçersiz oran.")
    return round(raw)


def totals(rows):
    """Birleşik kolun ek sayımları. Panel kararı başlangıç ortalamalarına dayanır."""
    main = [row["arms"]["birlesik"] for row in rows]
    tasks, blind = {}, {}
    for task in av.TASKS:
        entries = [arm["tasks"][task] for arm in main]
        fields = ["n", "hit", "exact"]
        if task in ("tanidik", "ikili", "uclu", "kuralsiz"):
            fields += ["pairs", "both"]
        tasks[task] = {key: sum(item[key] for item in entries) for key in fields}
    for shots in map(str, av.SHOTS):
        entries = [arm["blind"][shots] for arm in main]
        fields = ("known", "unknown", "correct", "accepted", "correct_accepted", "false_accept")
        item = {key: sum(row[key] for row in entries) for key in fields}
        # Reddedilen işaretler de 24 sorgunun her birinde paydaya girer.
        item["queries"] = item["known"] * QUERIES_PER_SIGN
        item["accepted_exact"] = sum(count(row["accepted_exact"], row["known"] * QUERIES_PER_SIGN)
                                     for row in entries)
        item["accepted_hits"] = sum(count(row["accepted_f1"], row["known"] * QUERIES_PER_SIGN * av.K)
                                    for row in entries)
        blind[shots] = item
    return {"tasks": tasks, "blind": blind}


def validate(row):
    check(set(row["arms"]) == set(av.MODES), "Eksik veya farklı deney kolu.")
    for mode, arm in row["arms"].items():
        check(set(arm["tasks"]) == set(av.TASKS), "Eksik veya farklı görev.")
        for x in arm["tasks"].values():
            check(x["n"] > 0 and 0 <= x["exact"] * av.K <= x["hit"] <= x["n"] * av.K,
                  "Geçersiz görev sayacı.")
            if "pairs" in x:
                check(0 <= x["both"] <= x["pairs"] <= x["n"]//2 and
                      x["both"]*2 <= x["exact"], "Bağlam çifti sayımı tutarsız.")
        if mode in av.BLIND:
            check(set(arm["blind"]) == set(map(str, av.SHOTS)), "Eksik gösterim düzeyi.")
            for v in arm["blind"].values():
                check(v["known"] == v["unknown"] == 2*av.OPS and
                      0 <= v["correct_accepted"] <= min(v["accepted"], v["correct"]) and
                      max(v["accepted"], v["correct"]) <= v["known"] and
                      0 <= v["false_accept"] <= v["unknown"], "Gizli işaret sayımı tutarsız.")
    check(set(row["curve"]) == set(map(str, av.CURVE)), "Eksik bütçe düzeyi.")
    for mode, tasks in row["curve"][str(av.MAIN)].items():
        for task in ("ikili", "uclu"):
            check(tasks[task] == row["arms"][mode]["tasks"][task], "Ana bütçe eğrisi tutarsız.")


def aggregate(rows):
    check(tuple(row["seed"] for row in rows) == av.SCAN + av.TEST,
          "Tarama veya doğrulama başlangıç dizisi farklı.")
    for row in rows:
        validate(row)
    results, counts = {}, {}
    offset = 0
    for name, seeds in PANELS:
        group = rows[offset:offset+len(seeds)]
        offset += len(seeds)
        summary = av.summarize(group)
        summary.update(n=len(group), decision=av.decide(group, summary))
        results[name] = summary
        counts[name] = totals(group)
    return results, counts


def replay():
    weights = av.fit_balance()
    rows = []
    for name, seeds in PANELS:
        for i, seed in enumerate(seeds, 1):
            print(f"{name} · {i}/{len(seeds)}", flush=True)
            rows.append(av.run_seed(seed, weights))
    return rows


def verify(path=None):
    official = json.loads(PUBLIC.read_text(encoding="utf-8"))
    check(official["revision"] == av.REV, "Özet sürümü kodla uyuşmuyor.")
    if path is None:
        results, counts = aggregate(replay())
    else:
        raw = json.loads(path.read_text(encoding="utf-8"))
        check(raw.get("complete") is True and raw.get("revision") == av.REV
              and "runs" in raw, "Tam R1 koşusunun ham JSON dosyası gerekiyor.")
        results, counts = aggregate(raw["runs"])
        check(results == raw["results"], "Ham kaydın kendi özeti yeniden hesaplanamadı.")
    matches = True
    for name, _ in PANELS:
        measured = results[name]
        reference = official["results"][name]
        flags = measured["decision"]["checks"]
        print(f"{name} · {sum(flags.values())}/{len(flags)} karar eşiği geçildi.")
        differences = [key for key in reference if measured.get(key) != reference[key]]
        if counts[name] != official["totals"][name]:
            differences.append("totals")
        if differences or measured != reference:
            print("Fark bulunan bölümler", ", ".join(differences))
            print("Aynı kararlar", flags == reference["decision"]["checks"])
            matches = False
        else:
            print("Panel, kararlar ve birleşik kol toplamları birebir eşleşti.")
    check(matches, "Ölçümler farklı. NumPy, BLAS ve işlemci ayarlarını da kontrol edin.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ham", type=Path, help="Önceden tamamlanmış R1 ham koşusu")
    args = parser.parse_args()
    verify(args.ham)
