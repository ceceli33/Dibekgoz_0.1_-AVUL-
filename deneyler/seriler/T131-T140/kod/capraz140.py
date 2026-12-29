"""CSV'den T138–T140 ana akışını denetle. Dış bağımlılık ve dosya yazma yok.

python -B capraz140.py 138 139
python -B capraz140.py
İkinci komut üç turu da zorunlu tutar. Çıktı yalnızca stdout JSON.
"""
from collections import Counter, defaultdict, namedtuple
import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent / "sonuc"
ENV = ("bagimsiz", "kopya", "donus", "baski", "ortak")
HEAD = "kok ortam tur anahtar baglam hareketli gercek eski ilk son ek deney eylem odul oy itiraz ayirici"
Event = namedtuple("Event", HEAD)
SCORES = ("ilk", "eski", "son")


def check(ok, *details):
    if not ok:
        raise ValueError(details)


def read(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        check(next(r) == HEAD.split(), "CSV başlığı")
        for fields in r:
            event = Event(*(x if i == 1 else int(x) for i, x in enumerate(fields)))
            groups[event.kok, event.ortam].append(event)
    return groups


def transition(state, pending, row):
    """Başlangıç ve gözlenen öneri/oydan iki adaylı kalıcı yanıtı yeniden kur."""
    candidate = row.ilk
    if row.oy == 0:
        return state
    if candidate == state or row.oy < 0:
        if row.oy > 0 or candidate != state:
            for k in list(pending):
                if candidate == state or candidate == k:
                    score, last = pending.pop(k)
                    if score > 1:
                        pending[k] = (score-1, last)
        return state
    if candidate not in pending and len(pending) == 2:
        del pending[min(pending, key=pending.get)]
    score = pending.get(candidate, (0, 0))[0]+1
    pending[candidate] = (score, row.tur)
    other = max((v[0] for k, v in pending.items() if k != candidate), default=0)
    if score >= 6 and score >= other+2:
        pending.clear()
        return candidate
    if score >= 6 and other >= 6:
        for k, (v, last) in pending.items():
            pending[k] = (v-1, last)
    return state


def one_address(seq):
    key = seq[0].anahtar
    mobile = seq[0].hareketli
    check(mobile in (0, 1) and key in range(10), seq[0])
    check([e.tur for e in seq] == list(range(1, 65)), key, "sıra")
    state = key
    pending = {}
    for e in seq:
        check(e.hareketli == mobile and e.anahtar == key and e.eski == state, e, "süreklilik")
        check(e.gercek in range(10) and e.ilk in range(10) and e.son in range(10), e)
        check(e.baglam in (0, 1) and e.ek in (2, 3, 4) and e.deney in range(8), e)
        check(e.eylem in (0, 1) and e.odul in (-1, 0, 1) and e.oy in (-1, 0, 1), e)
        check(e.ayirici in (0, 1) and e.itiraz == int(e.oy > 0 and e.eski != e.ilk), e)
        check(not e.oy or e.odul == int(e.oy > 0), e, "oy/ödül")
        check(e.odul == -1 or e.eski != e.ilk or e.oy != 0, e, "eksik oy")
        check(not (e.oy and e.eski != e.ilk) or e.ayirici == 1, e)
        check((e.gercek != key) == bool(mobile and 33 <= e.tur <= 48), e, "dünya")
        state = transition(state, pending, e)
        check(e.son == state, e, "yeniden hesaplanan", state)
    check(len({e.gercek for e in seq[32:48]}) == 1, key, "ikinci hedef")
    part = seq[16:]
    base = [e.anahtar == e.gercek for e in part]
    check(sum(base) == 48-16*mobile, key, "ilk kayıt")
    counts = {"donuk": sum(base), "hareketli": mobile, "hedef48": seq[47].gercek,
              "son48": seq[47].son, "son64": state}
    for field in SCORES:
        hits = [getattr(e, field) == e.gercek for e in part]
        counts[field] = sum(hits)
        counts[field+"_arti"] = sum(hit and not b for hit, b in zip(hits, base))
        counts[field+"_eksi"] = sum(b and not hit for hit, b in zip(hits, base))
        counts[field+"_net"] = sum(hits)-sum(base)
    return counts


def group(rows):
    check(len(rows) == 640, "akış uzunluğu", len(rows))
    series = defaultdict(list)
    camera = 0
    for t, row in enumerate(rows, 1):
        check(row.tur == 1+(t-1)//10, row)
        series[row.anahtar].append(row)
        camera += row.ek == 4
        check(4*camera <= t, row, "kamera önek bütçesi")
    check(set(series) == set(range(10)), "adres sayısı")
    units = [one_address(series[key]) for key in range(10)]
    mobile = [i for i, unit in enumerate(units) if unit["hareketli"]]
    fixed = [i for i in range(10) if i not in mobile]
    check(len(mobile) == 5, "hareketli adresler")
    ok48 = {i for i in mobile if units[i]["son48"] == units[i]["hedef48"]}
    ok64 = {i for i in range(10) if units[i]["son64"] == i}
    data = rows[160:]
    z = dict(n=len(data), ek=len(data), sabit=len(fixed), degisen=len(mobile),
             tam_kamera=camera, degisim=len(ok48), donus=len(ok64.intersection(mobile)),
             iki_yon=len(ok48 & ok64), son_saglam=len(ok64.intersection(fixed)),
             baski_son=sum(series[i][39].son != i for i in fixed),
             benzersiz_kayip=sum(any(e.son != i for e in series[i][16:]) for i in fixed))
    for field in SCORES:
        z[field] = sum(getattr(e, field) == e.gercek for e in data)
    for source, name in enumerate(("web", "metin", "kamera"), 2):
        z[name] = sum(e.ek == source for e in data)
    z["cevap"] = sum(e.odul >= 0 for e in data)
    z["oy"] = sum(e.oy != 0 for e in data)
    z["ayirici"] = sum(e.ayirici for e in data)
    alarms = [e for e in data if e.itiraz]
    z["suphe"] = len(alarms)
    z["yanlis_alarm"] = sum(e.eski == e.gercek for e in alarms)
    z["hata_fark"] = len(alarms)-z["yanlis_alarm"]
    z["yanlis_sayi"] = len(data)-z["eski"]
    writes = [e for e in data if e.son != e.eski]
    z["yazdi"] = len(writes)
    z["onarim"] = sum(e.son == e.gercek for e in writes)
    z["zarar"] = sum(e.eski == e.gercek for e in writes)
    z["diger_yanlis"] = len(writes)-z["onarim"]-z["zarar"]
    check(z["son"]-z["eski"] == z["onarim"]-z["zarar"], z)
    check(sum(q["donuk"] for q in units) == 400, "sabit yanıt")
    return z, units


def paired(units):
    """Bir birim, tek kökte tek ortamda tek adresin 48 kararıdır."""
    baseline = sum(x["donuk"] for x in units)
    n = 48*len(units)
    result = {"adres": len(units), "n": n, "ilk_kayit_dogru": baseline, "oran": baseline/n}
    for field in SCORES:
        gain = sum(v[field+"_arti"] for v in units)
        loss = sum(v[field+"_eksi"] for v in units)
        net = [v[field+"_net"] for v in units]
        check(gain-loss == sum(net) == sum(v[field] for v in units)-baseline, field)
        result[field] = dict(dogru=baseline+gain-loss, kazanc=gain, kayip=loss,
                             net=sum(net), yuzde_puan=round(100*sum(net)/n, 6),
                             ustun_adres=sum(t > 0 for t in net), esit_adres=net.count(0),
                             geri_adres=sum(t < 0 for t in net))
    return result


def audit(stage):
    seeds = range(100*stage, 100*stage+(16 if stage == 140 else 4))
    envs = ENV[:3] if stage == 138 else ENV
    inputs = read(ROOT / f"t{stage}.csv")
    check(set(inputs) == {(k, env) for k in seeds for env in envs}, "ortam/kök")
    for k in seeds:
        # Aynı kökün bütün koşullarında aynı zamanlama ve doğrular.
        check(all([r[2:7] for r in inputs[k, e]] == [r[2:7] for r in inputs[k, envs[0]]]
                  for e in envs[1:]), k, "ortamlar arası hizalama")
    recalculated = {pair: group(rows) for pair, rows in inputs.items()}

    # Referans ancak CSV sayımı tamamen bittikten sonra açılır.
    report = json.loads((ROOT / f"t{stage}.json").read_text(encoding="utf-8"))
    check(report["tur"] == stage and [x["tohum"] for x in report["kokler"]] == list(seeds),
          stage, "JSON kökleri")
    check(set(report["toplam"]) == set(report["kosul"]) == set(envs), "JSON ortamları")
    details = {}
    units = []
    total = Counter()
    passes = 0
    for env in envs:
        tally = Counter()
        pairs = []
        end = {}
        for seed, root in zip(seeds, report["kokler"]):
            z, address = recalculated[seed, env]
            check(z == root["ortam"][env]["ana"], seed, env, "ana sayım", z)
            tally.update(z)
            pairs.extend(address)
            # Dizinin j konumu j adresine aittir. Son iki alanda ayrı
            # durumlardaki isabet farkı ve olay sonu kalıcı cevap saklanır.
            end[str(seed)] = {
                name: [q[name] for q in address]
                for name in ("hareketli", "hedef48", "son48", "son64", "ilk_net", "eski_net", "son_net")}
        check(dict(tally) == report["toplam"][env]["ana"], stage, env, "ortam toplamı")
        random_hits = sum(r["ortam"][env]["rastgele"]["ilk"] for r in report["kokler"])
        check(random_hits == report["toplam"][env]["rastgele"]["ilk"], "rastgele JSON", env)
        gates = dict(ilk=50*(tally["ilk"]-random_hits) >= tally["n"],
                     koruma=20*tally["benzersiz_kayip"] <= tally["sabit"],
                     degisim=10*tally["degisim"] >= 7*tally["degisen"],
                     donus=10*tally["donus"] >= 7*tally["degisen"],
                     butce=4*tally["tam_kamera"] <= 640*len(seeds))
        check(gates == report["kosul"][env], stage, env, "karar")
        passes += all(gates.values())
        details[env] = {"ana": tally, "kosul": gates, "rastgele_json": random_hits,
                        "esli": paired(pairs), "kok_adres": end}
        units.extend(pairs)
        total.update(tally)
    check(report["gecis"] == passes, "geçiş sayısı")
    check(report["uygun"] == (passes == len(envs) and report["boy_max"] <= 8192), "genel karar")
    result = {"satir": 640*len(inputs), "akim": len(inputs), "toplam": total,
              "esli": paired(units), "gecis": passes, "ortamlar": details,
              "boy_max_json": report["boy_max"], "uygun": report["uygun"]}
    for flag, key in enumerate(("sabit", "hareketli")):
        result[key] = paired([q for q in units if q["hareketli"] == flag])
    return result


if __name__ == "__main__":
    stages = [int(x) for x in sys.argv[1:]] or [138, 139, 140]
    check(set(stages) <= {138, 139, 140} and len(set(stages)) == len(stages), "aşama")
    runs = {str(stage): audit(stage) for stage in stages}
    summary = Counter()
    for run in runs.values():
        summary.update(run["toplam"])
    print(json.dumps({
        "kaynak": "Ana sayımlar ve eşli farklar CSV. Rastgele kol ve kayıt boyutu JSON.",
        "birim": "Aynı kök, ortam ve adresteki 48 karar. Kökler arası aynı adresler toplanmaz.",
        "satir": sum(x["satir"] for x in runs.values()),
        "ilk_kayit_dogru": sum(x["esli"]["ilk_kayit_dogru"] for x in runs.values()),
        "toplam": dict(summary), "turlar": runs,
    }, ensure_ascii=False, separators=(",", ":")))
