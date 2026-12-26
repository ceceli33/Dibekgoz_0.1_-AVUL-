"""AVUL 002 R1 sonuçlarını yeniden üret ve ek tanıları denetle.

Bu betik özel dosya okumaz. Yalnızca özgün açık kod, sabit tohumlar
ve aynı dizindeki iki kimliksiz sonuç dosyası kullanılır.
"""
from collections import Counter, deque
from pathlib import Path
import json
import numpy as np
import avul002 as a

HERE = Path(__file__).resolve().parent


def packet_check(seed):
    """Aynı rastgele diziyi kullan. İç çarpımları tamsayılarla yeniden hesapla."""
    rng = np.random.default_rng(seed + 9000)
    full, hits = [], []
    for d in (32, 100, 200, 512, 1024):
        basis = np.array([-1, 1], dtype=np.int16)
        values = rng.choice(basis, (64, d))
        roles = rng.choice(basis, (16, d))
        for k in (1, 4, 8, 16):
            target = rng.integers(64, size=(64, k))
            signal = (values[target] * roles[:k]).sum(axis=1)
            tie = rng.choice([-1, 1], signal.shape)
            bits = np.where(signal == 0, tie, signal) > 0
            read = np.where(bits, 1, -1).astype(np.int16)
            correct = ((read[:, None] * roles[:k]) @ values.T).argmax(2) == target
            hits.append([d, k, (d+7)//8, int(correct.sum()), int(correct.size)])
            full.append(int(correct.all(axis=1).sum()))
    assert hits == a.dimensions(seed)
    return hits, full


def recall(data, slots, passive=False):
    """Yalnızca ek kapasite incelemesi için yuva sınırını değiştir."""
    nodes = [a.Local("pasif" if passive else "birlik") for _ in range(a.N)]
    for node in nodes:
        node.groups = deque(maxlen=slots)
    counts = Counter()
    first = np.zeros(3, dtype=int)
    for phase, truth, epochs in data:
        back = phase == "donus"
        if back:
            counts["intact_before"] = sum(truth[i] in n.groups for i, n in enumerate(nodes))
            counts["sources"] = len(nodes)
        for t, batch in enumerate(epochs):
            for i, obs in batch:
                n = nodes[i]
                if back and t < 5:
                    first += a.measure(n.live, truth[i])
                prev = n.recalled
                restored = n.update(obs)
                if not back:
                    continue
                counts["calls"] += n.recalled - prev
                counts["restored"] += len(restored)
                counts["correct"] += len(restored & truth[i])
                counts["unseen"] += len(restored - obs)
                counts["unseen_correct"] += len((restored - obs) & truth[i])
                if t == 0:
                    counts["first_calls"] += n.recalled - prev
                    counts["first_exact"] += int(n.recalled > prev and n.live == truth[i])
    return a.score(first), counts


def replay(seeds):
    runs, packets = [], []
    cohorts = {k: [] for k in ("3", "4", "5", "6", "pasif")}
    steps = {m: [] for m in a.ARMS}
    for seed in seeds:
        data = a.stream(seed)
        sizes = []
        arms = {m: a.arm(seed, m, data, sizes) for m in a.ARMS}
        for p in a.PHASES:
            assert arms["uyarla"][p]["work"] == arms["rastgele"][p]["work"]
        for mode in a.ARMS:
            t = arms[mode]["donus"]["trace"]
            steps[mode].append([a.score(row[:3]) for row in t[:5]])
        for key in cohorts:
            x, c = recall(data, 6 if key == "pasif" else int(key), key == "pasif")
            mode = {"3": "uc", "6": "birlik", "pasif": "pasif"}.get(key)
            if mode:
                orig = arms[mode]["donus"]
                assert x == orig["early"]
                assert c["restored"] == orig["restored"]
                assert c["correct"] == orig["correct_restore"]
            cohorts[key].append((x, c))
        dim, packet = packet_check(seed)
        packets.append(packet)
        runs.append(dict(seed=seed, arms=arms, dimension=dim))
    dims = np.array([r["dimension"] for r in runs])
    panel = np.column_stack([dims[0, :, :3], dims[:, :, 3:].sum(0)]).tolist()
    results = dict(table=a.summary(runs), decision=a.verdict(runs), dimension=panel)
    # Karar, doğruluk ve hacim yeniden üretilir. Süre donanıma bağlıdır.
    for row in results["table"].values():
        for phase in row.values():
            del phase["ms"]
    extra = dict(
        return_f1_by_step={m: np.round(np.mean(v, axis=0), 6).tolist()
                           for m, v in steps.items()},
        group_capacity={},
        full_packets=[[d, k, int(n), 64*len(seeds)]
                      for (d, k, *_), n in zip(panel, np.sum(packets, axis=0))],
        early_f1_by_seed=[[r["seed"]]+[round(r["arms"][m]["donus"]["early"], 6)
                           for m in a.ARMS] for r in runs],
        early_f1_columns=["seed", *a.ARMS])
    for k, pairs in cohorts.items():
        totals = Counter()
        for _, counts in pairs:
            totals.update(counts)
        extra["group_capacity"][k] = dict(
            early=round(float(np.mean([x for x, _ in pairs])), 6), **totals)
    return results, extra


def main():
    official = json.loads((HERE/"sonuc.json").read_text(encoding="utf-8"))
    added = json.loads((HERE/"ek_olcumler.json").read_text(encoding="utf-8"))
    assert official["revision"] == a.REV and official["complete"]
    for key, seeds in (("tarama", a.SCAN), ("dogrulama", a.TEST)):
        table = official["results"][key]
        assert all(ms > 0 for ms in table.pop("median_ms").values())
        for mode in table["table"].values():
            for p in mode.values():
                assert p.pop("ms") > 0
        result, extra = replay(seeds)
        assert table == result, key
        assert added[key] == extra, key
        print(key, "· 11 kol, kararlar, boyut ve ek kontroller eşleşti.")


if __name__ == "__main__":
    main()
