"""AVUL 003 R1 · Tam deneyi veya kaydedilmiş bir koşuyu açık özetle karşılaştır.

python3 denetim.py
python3 denetim.py --ham kosu.json
python3 denetim.py --ham kosu.json --ek

--ek ayrıca doğrulama dünyalarını yeniden üretip iki keşifsel sınama yapar.
Süreler donanıma bağlı olduğu için farklı koşular arasında karşılaştırılmaz.
"""
import argparse
from collections import Counter, defaultdict
from itertools import chain, cycle, islice
import json
from pathlib import Path
from statistics import mean

import avul003 as av

HERE = Path(__file__).resolve().parent
PANELS = (("tarama", av.SCAN), ("dogrulama", av.TEST))
ARMS = ("birlesik", "iz_koru", "alti_yuva")
# Dört örüntülü bir kaynağın özgün sırası A B A C D B C.
# İki dal aynı yedi gözlem bloğunu kullanır. Yalnız 4. ve 6. blok yer değiştirir.
ORDERS = {"ABCBCAD": (0, 1, 3, 5, 6, 2, 4), "ABCACBD": (0, 1, 3, 2, 6, 5, 4)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_rows(rows, seeds):
    require(tuple(row["seed"] for row in rows) == seeds, "Başlangıç dizisi uyuşmuyor.")
    for row in rows:
        require(set(row["arms"]) == set(av.MODES), "Deney kolları eksik veya farklı.")
        for mode, arm in row["arms"].items():
            require(set(arm["counts"]) == set(map(str, av.RATES)), "Değişim oranı eksik.")
            if mode.startswith("butce"):
                require(arm["max_per_source"] <= av.LIMIT, "Kaynak bütçesi aşıldı.")
            for rate in av.RATES:
                steps = arm["counts"][str(rate)]
                require(len(steps) == 6, "Her dalda altı ipucu bekleniyor.")
                for x in steps:
                    require(len(x) == 12 and all(type(v) is int and v >= 0 for v in x),
                            "Sayaç biçimi bozuk.")
                    require(x[0]+x[2] == 640 and x[4] == x[6] == 640*rate//100
                            and x[3] <= x[4] and x[5] <= x[6] and x[7] <= x[8]
                            and x[9] <= av.N and x[11] <= x[10], "Sayaç tutarsız.")


def without_time(panel):
    return {"decision": panel["decision"],
            "table": {mode: {k: v for k, v in row.items()
                             if k not in ("learn_ms", "query_ms")}
                      for mode, row in panel["table"].items()}}


def verify(raw_path=None):
    public = read(HERE / "sonuc.json")
    require(public["revision"] == av.REV, "Açık ölçüm sürümü farklı.")
    saved = None
    if raw_path is not None:
        saved = read(raw_path)
        require(saved.get("complete") is True and saved["revision"] == av.REV
                and len(saved.get("runs", [])) == len(av.SCAN + av.TEST),
                "Tam R1 koşusunun ham dosyası gerekiyor.")
    offset = 0
    for label, seeds in PANELS:
        if saved is None:
            rows = []
            for i, seed in enumerate(seeds, 1):
                print(f"{label} · {i}/{len(seeds)}", flush=True)
                rows.append(av.evaluate_seed(seed))
        else:
            rows = saved["runs"][offset:offset+len(seeds)]
        offset += len(seeds)
        verify_rows(rows, seeds)
        table = av.summarize(rows)
        panel = {"table": table, "decision": av.decide(rows, table)}
        if saved is not None:
            require(panel == saved["results"][label], f"{label} · Koşu özeti sayaçlarla uyuşmuyor.")
        require(without_time(panel) == without_time(public["results"][label]),
                f"{label} · Açık ölçüm veya kararlarda fark bulundu.")
        print(f"{label} · {len(av.MODES)} kolun süre dışı ölçümleri ve kararları eşleşti.")


def probe(bank, base, first_cue):
    """A'nın tam küme olarak varlığı ile ilk ipucu tahminini ayrı ayrı ölç."""
    packets = bank.freeze()
    groups = av.recall(bank.codec, bank.src, packets, bank.mode)
    pred, used = av.predict(groups, first_cue, bank.mode)[0]
    exact = [p for p, (g, _) in zip(packets, groups) if g == base]
    return Counter(n=1, exact=int(bool(exact)), pin=int(any(p[3] & 128 for p in exact)),
                   tp=len(pred & base), fp=len(pred - base), fn=len(base - pred),
                   used=int(used), slots=len(packets))


def diagnostic(seed):
    codec = av.Codec(seed)
    totals = defaultdict(Counter)
    for src, (hist, quiet, base, branches, demand) in enumerate(av.world(seed)):
        cue = branches[0][1][:1]

        def observe(mode, blocks, rest, keys):
            bank = av.Archive(codec, src, mode)
            for obs in chain.from_iterable(blocks):
                bank.learn(obs)
            before = probe(bank, base, cue)
            for obs in rest:
                bank.learn(obs)
            after = probe(bank, base, cue)
            for key in keys:
                totals[key, "before"].update(before)
                totals[key, "after"].update(after)

        for mode in ARMS:
            observe(mode, hist, quiet, [mode, f"{mode}_{demand}"])
        if demand == 4:
            for label, seq in ORDERS.items():
                # Her iki dal da D ile biter. Aynı D bloğunu döngüyle 66 adıma uzat.
                rest = islice(cycle(hist[4]), av.TTL + 12)
                observe("iz_koru", (hist[j] for j in seq), rest, [label])
    return totals


def extra():
    """Yalnız doğrulama paneli. F1 hem başlangıç ortalaması hem toplu olarak verilir."""
    rows = [diagnostic(seed) for seed in av.TEST]

    def score(c):
        return av.metric((c["tp"], c["fp"], c["fn"]))

    def aggregate(key):
        out = {}
        for phase in ("before", "after"):
            parts = [r[key, phase] for r in rows]
            counts = Counter()
            for c in parts:
                counts.update(c)
            out[phase] = dict(counts, f1_pooled=round(score(counts), 6),
                              f1_seed_mean=round(mean(score(c) for c in parts), 6))
        return out

    retention = {mode: {"all": aggregate(mode),
                        **{str(d): aggregate(f"{mode}_{d}") for d in (2, 4, 6)}}
                 for mode in ARMS}
    return {"revision": av.REV, "panel": "dogrulama", "retention": retention,
            "order": {label: aggregate(label) for label in ORDERS}}


def verify_extra():
    computed = extra()
    require(computed == read(HERE / "ek_olcumler.json"), "Ek ölçümler eşleşmedi.")
    public = read(HERE / "sonuc.json")["results"]["dogrulama"]["table"]
    for mode in ARMS:
        x = computed["retention"][mode]["all"]
        require(x["before"]["n"] == x["after"]["n"] == av.N*len(av.TEST)
                and x["before"]["f1_seed_mean"] == public[mode]["0"]["first"]
                and x["after"]["f1_seed_mean"] == public[mode]["after_first"],
                "Ek ölçümdeki ana sıra ile deney arasındaki uyum bozuldu.")
    print("Ek denetim · 512 kaynağın bellek ölçümleri ve 160 kaynağın iki sırası eşleşti.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ham", type=Path, help="Önceden tamamlanmış ham R1 koşusu")
    parser.add_argument("--ek", action="store_true", help="Ek yerel ölçümleri de yeniden üret")
    args = parser.parse_args()
    verify(args.ham)
    if args.ek:
        verify_extra()
