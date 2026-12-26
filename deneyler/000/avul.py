"""AVUL 000 • İşareti hatırla, ihtiyaca göre seç. Python 3.10+ ve NumPy."""
import os

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"  # NumPy önceden yüklenmişse ayar etkisiz kalabilir.

import argparse
import hashlib
import itertools
import json
import platform
import time
from pathlib import Path

import numpy as np

SEEDS = (41, 83, 127, 173, 239, 307, 389, 457)
N_TRAIN, N_TEST, H, STEPS = 768, 384, 32, 4
XYZ = tuple(itertools.product((-1, 0, 1), repeat=3))
C = XYZ.index((0, 0, 0))
PORTS = np.array([XYZ.index(p) for p in
                  ((1, 0, -1), (0, 1, 1), (-1, 0, -1), (0, -1, 1))])
DIRECTIONS = ("+x", "+y", "-x", "-y")
NEEDS = np.array([[0.85, 0.15], [0.15, 0.85]])
MODES = ("secici", "tam", "sabit", "karisik", "duz", "rastgele")
N = len(XYZ)


def grid():
    coords = np.array(XYZ)
    return (np.abs(coords[:, None] - coords).sum(-1) == 1).astype(float)


def rewire(adj, rng):
    """Aynı katman çiftindeki kenarları değiştir. Derece ve merkez uzaklığı korunur."""
    a = adj.copy()
    depth = np.abs(XYZ).sum(1)
    for layer in (1, 2):
        edges = [(int(i), int(j)) for i, j in zip(*np.where(adj))
                 if depth[i] == layer and depth[j] == layer + 1]
        for _ in range(10 * len(edges)):
            p, q = rng.integers(len(edges), size=2)
            (i, j), (k, l) = edges[p], edges[q]
            if a[i, l] or a[k, j]:
                continue
            a[i, j] = a[j, i] = a[k, l] = a[l, k] = 0
            a[i, l] = a[l, i] = a[k, j] = a[j, k] = 1
            edges[p], edges[q] = (i, l), (k, j)
    return a


def distances(adj, sources):
    d = np.full(N, N)
    d[list(sources)] = 0
    for t in range(1, N):
        frontier = np.flatnonzero(d == t - 1)
        if not len(frontier):
            break
        d[(d == N) & adj[frontier].any(0)] = t
    return d


def plan(adj, mask, mode, rng):
    """Her turda hangi hücrelere gerçekten hesap yapılacak? Boş girdi sıfır kalır."""
    first = distances(adj, PORTS[[bool(mask & (1 << i)) for i in range(4)]])
    last = distances(adj, [C])
    selected = []
    for t in range(1, STEPS + 1):
        live = np.flatnonzero((first <= t) & (last <= STEPS - t))
        if mode == "tam":
            live = np.arange(N)
        elif mode == "rastgele" and t < STEPS:
            live = np.sort(rng.choice(N, len(live), replace=False))
        selected.append(live)
    return selected


class Encoder:
    """Düğüm ağırlıkları sabit. Durum her yeni sahnede sıfırlanır."""
    def __init__(self, seed, mode):
        self.mode = mode
        if mode == "duz":
            return
        rng = np.random.default_rng(seed + 10000)
        self.inp = rng.normal(size=(8, H)) / np.sqrt(8)
        weights = rng.normal(size=(N, H, H)) / np.sqrt(H)
        a = grid()
        if mode == "karisik":
            a = rewire(a, np.random.default_rng(seed + 20000))
        self.edges_changed = int((grid() > a).sum() // 2)
        mix = (a + np.eye(N)) / np.sqrt(1 + a.sum(1, keepdims=True))
        self.routes = {}
        self.cost = {}
        rng = np.random.default_rng(seed + 30000)
        # Önbellek bir girdi maskesi başına indeks ve yönlendirme tablolarını saklar.
        # Ağırlıkları her maskede kopyalamamak için aynı hedef gruplarını paylaş.
        groups = {}
        for mask in ((15,) if mode in ("tam", "sabit") else range(16)):
            prev = PORTS[[bool(mask & (1 << i)) for i in range(4)]]
            if mode == "tam":
                prev = np.arange(N)
            layers, cells, messages, mix_terms = [], 0, 0, 0
            for ids in plan(a, mask, mode, rng):
                key = tuple(ids)
                if key not in groups:
                    groups[key] = weights[ids]
                links = mix[np.ix_(ids, prev)]
                layers.append((links, groups[key]))
                cells += len(ids)
                messages += int(a[np.ix_(ids, prev)].sum())
                mix_terms += links.size
                prev = ids
            out = int(np.flatnonzero(prev == C)[0]) if len(prev) else None
            rows = np.arange(4) if mode == "tam" else np.flatnonzero(
                [mask & (1 << i) for i in range(4)])
            self.routes[mask] = rows, layers, out
            self.cost[mask] = (cells, messages, mix_terms * H + cells * H * H + len(rows) * 8 * H)
        arrays = [self.inp] + list(groups.values())
        for rows, layers, _ in self.routes.values():
            arrays.extend([rows] + [m for m, _ in layers])
        self.cache_bytes = sum(x.nbytes for x in arrays)

    def encode(self, obs):
        """Sahne 4 × 8. Boş yön, tam sıfır vektörüdür. Girdi ihtiyacı içermez."""
        if self.mode == "duz":
            return obs.reshape(-1).copy(), (0, 0, 0)
        mask = 15 if self.mode in ("tam", "sabit") else sum(
            int(b) << i for i, b in enumerate(obs.any(axis=1)))
        rows, layers, out = self.routes[mask]
        h = obs[rows] @ self.inp
        if self.mode == "tam":
            buf = np.zeros((N, H))
            buf[PORTS] = h
            h = buf
        for mix, weights in layers:
            h = np.tanh(((mix @ h)[:, None, :] @ weights)[:, 0, :])
        return (h[out].copy() if out is not None else np.zeros(H)), self.cost[mask]


class Brain:
    """Merkez her eylemin iki bedensel etkisini tahmin eder. Öğrenme yalnız burada."""
    def __init__(self, seed, mode):
        self.encoder = Encoder(seed, mode)
        self.w = np.zeros((4, H + 1, 2))
        self.p = np.repeat(np.eye(H + 1)[None, :, :], 4, axis=0)
        self.trace = None

    def observe(self, obs):
        h, cost = self.encoder.encode(obs)
        self.trace = np.append(h, 1.0)
        return cost

    def wait(self, ticks):
        # Bu pilotta boş zaman, girişsiz ve yazmasız bir mandal. Süreye bağlı bozunma yok.
        if ticks < 0 or self.trace is None:
            raise ValueError("Önce sahne görülmeli ve bekleme süresi geçerli olmalı.")
        self.delay = ticks

    def choose(self, need):
        pred = self.trace @ self.w
        return int(np.argmax(pred @ need))

    def learn(self, action, change):
        """Ardışık en küçük kareler. Yalnız dokunulan nesnenin etkisi öğrenilir."""
        x, p, w = self.trace, self.p[action], self.w[action]
        z = p @ x
        k = z / (1.0 + x @ z)
        w += np.outer(k, change - x @ w)
        p -= np.outer(k, z)


def scenes(seed, test=False):
    # Kod kitabı aynı kalır. Gürültü ve yerleşim akışları eğitim/sınav için ayrıdır.
    book = np.linalg.qr(np.random.default_rng(seed).normal(size=(8, 8)))[0][:4] * 2.0
    rng = np.random.default_rng(seed + (50000 if test else 40000))
    orders = list(itertools.permutations(range(4)))
    n = N_TEST if test else N_TRAIN
    for _ in range(n // len(orders)):
        for i in rng.permutation(len(orders)):
            order = np.array(orders[i])
            obs = book[order] + rng.normal(0.0, 0.28, (4, 8))
            # İki etkili kaynak daima mevcut. Etkisiz iki kaynak bağımsız saklanabilir.
            obs[(order >= 2) & (rng.random(4) < 0.5)] = 0
            yield obs, order, int(rng.integers(9, 33) if test else rng.integers(1, 9))


def train(brain, seed, count=N_TRAIN):
    # Tüm kollara aynı rastgele keşif deneyimi verilir. Hedef yönü ağ görmez.
    rng = np.random.default_rng(seed + 60000)
    effects = np.array([[0.3, 0.0], [0.0, 0.3], [0.0, 0.0], [0.0, 0.0]])
    for obs, order, delay in itertools.islice(scenes(seed), count):
        brain.observe(obs)
        brain.wait(delay)
        action = int(rng.integers(4))
        brain.learn(action, effects[order[action]])


def evaluate(brain, data):
    rows, counts, full, visible = [], [], [], []
    for obs, order, delay in data:
        counts.append(brain.observe(obs))
        brain.wait(delay)
        picks = [brain.choose(d) for d in NEEDS]
        hits = [int(order[a] == i) for i, a in enumerate(picks)]
        n_visible = int(obs.any(axis=1).sum())
        visible.append(1 / n_visible)
        if n_visible == 4:
            full.extend(hits)
        fixed = brain.choose(np.array([0.5, 0.5]))
        brain.trace[:-1] = 0.0
        blank = [int(order[brain.choose(d)] == i) for i, d in enumerate(NEEDS)]
        rows.append([*hits, min(hits), int(picks[0] != picks[1]),
                     float(order[fixed] < 2) / 2, sum(blank) / 2])
    v = np.mean(rows, axis=0)
    c = np.mean(counts, axis=0)
    return dict(accuracy=float(v[:2].mean()), visible_chance=float(np.mean(visible)),
                full_count=len(full), full_hits=sum(full),
                full_accuracy=float(np.mean(full)) if full else None, first=float(v[0]), second=float(v[1]),
                both=float(v[2]), switched=float(v[3]), neutral=float(v[4]),
                erased=float(v[5]), cells=float(c[0]), messages=float(c[1]),
                linear_macs=float(c[2] + 4 * (H + 1) * 2 + 4 * 2))


def timed(brains, data, reps=6):
    """Tek ajan, tek sahne. Önceden kurulmuş ağı ve tek ihtiyacı kullan."""
    def run(b, batch):
        checksum = 0
        for i, (obs, _, delay) in enumerate(batch):
            b.observe(obs)
            b.wait(delay)
            checksum += b.choose(NEEDS[i % 2])
        return checksum

    times = {key: [] for key in brains}
    for b in brains.values():
        run(b, data[:32])
    for r in range(reps):
        keys = list(brains)
        for key in keys[r:] + keys[:r]:
            start = time.perf_counter_ns()
            run(brains[key], data)
            times[key].append((time.perf_counter_ns() - start) / (1000 * len(data)))
    return times


def experiment(seeds):
    records = []
    for seed in seeds:
        data = list(scenes(seed, True))
        brains = {mode: Brain(seed, mode) for mode in MODES}
        before = evaluate(brains["secici"], data)["accuracy"]
        curve = {0: before}
        for count in (24, 96, 288):
            probe = Brain(seed, "secici")
            train(probe, seed, count)
            curve[count] = evaluate(probe, data)["accuracy"]
        by_mode = {}
        for mode, brain in brains.items():
            train(brain, seed)
            row = evaluate(brain, data)
            row["encoder_array_bytes"] = getattr(brain.encoder, "cache_bytes", 0)
            row["replaced_edges"] = getattr(brain.encoder, "edges_changed", 0)
            by_mode[mode] = row
        diff = float(np.max(abs(brains["tam"].w - brains["secici"].w)))
        curve[N_TRAIN] = by_mode["secici"]["accuracy"]
        mismatch = static_mismatch = 0
        for obs, _, delay in data:
            for key in ("secici", "tam", "sabit"):
                brains[key].observe(obs)
                brains[key].wait(delay)
            mismatch += sum(brains["tam"].choose(d) != brains["secici"].choose(d)
                            for d in NEEDS)
            static_mismatch += sum(brains["sabit"].choose(d) != brains["secici"].choose(d)
                                   for d in NEEDS)
        t = timed(brains, data)
        for key, samples in t.items():
            by_mode[key]["us"] = float(np.median(samples))
            by_mode[key]["us_repeats"] = samples
        records.append(dict(seed=seed, untrained=before, dense_choice_mismatch=mismatch,
                            static_choice_mismatch=static_mismatch, curve=curve,
                            dense_max_abs_weight_diff=diff, arms=by_mode))
        print(f"Tohum {seed:3} | " + "  ".join(
            f"{m} %{100*by_mode[m]['accuracy']:.2f}" for m in MODES))
    summary = {}
    for m in MODES:
        rows = [x["arms"][m] for x in records]
        summary[m] = {k: float(np.mean([r[k] for r in rows]))
                      for k in rows[0] if k not in ("us_repeats", "us", "full_count", "full_hits", "full_accuracy")}
        summary[m]["full_count"] = sum(r["full_count"] for r in rows)
        summary[m]["full_hits"] = sum(r["full_hits"] for r in rows)
        summary[m]["median_us"] = float(np.median([r["us"] for r in rows]))
    curve_mean = {str(n): float(np.mean([r["curve"][n] for r in records])) for n in curve}
    print("Keşif sayısı → doğru seçim  " + "  ".join(
        f"{n} → %{100*x:.2f}" for n, x in curve_mean.items()))
    print("Kol         Doğru     İkisi    Hücre    µs/karar")
    for m, s in summary.items():
        print(f"{m:10}  {s['accuracy']:7.2%}  {s['both']:7.2%}  "
              f"{s['cells']:7.2f}  {s['median_us']:9.2f}")
    print("Enerji ölçülmedi. Eğitim, süre ölçümünün dışında tutuldu.")
    return dict(version="AVUL-000", python=platform.python_version(),
                numpy=np.__version__, arch=platform.machine(), os=platform.system(),
                seeds=list(seeds), train_scenes=N_TRAIN, test_scenes=N_TEST,
                width=H, steps=STEPS, curve=curve_mean, summary=summary, runs=records)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quick", action="store_true", help="İlk tohumla çalıştır.")
    p.add_argument("--out", type=Path, help="Yeni bir JSON dosyasına kaydet.")
    args = p.parse_args()
    result = experiment(SEEDS[:1] if args.quick else SEEDS)
    if args.out:
        result["source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write("\n")


if __name__ == "__main__":
    main()
