"""M16-C verilerini çalışma dizininde yeniden oluşturur. Ağ ve eğitim yok."""
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from pathlib import Path

import numpy as np
import veri


GRID = veri.GRID.astype("<i8")
# Sürüm: A ve U, B, C, D sabitlerinin büyüklükleri ve O sabitleri.
OFFSETS = {
    13: (3, 1, 5, 3, (-2, -1, 1, 2)),
    14: (4, 2, 7, 5, (-4, -3, 3, 4)),
    15: (5, 3, 8, 6, (-6, -5, 5, 6)),
    16: (6, 4, 9, 7, (-8, -7, 7, 8)),
}


def training(seen):
    """İlk 480 işlevin her ailesinden beşte birini geliştirmeye ayır."""
    blob = veri.training(seen)
    veri.require(sha256(blob).hexdigest() == veri.TRAIN_SHA, "İlk havuz uyuşmadı")
    with np.load(BytesIO(blob), allow_pickle=False) as f:
        grid, y, g = f["grid"], f["y"], f["g"]
    rng = np.random.default_rng(421028)
    keep = np.ones(len(y), dtype=bool)
    for family in range(4):
        ids = np.flatnonzero(g == family)
        keep[rng.choice(ids, len(ids) // 5, replace=False)] = False
    veri.require(keep.sum() == 384, "Eğitim bölmesi uyuşmadı")
    np.savez("trainpool.npz", grid=grid, y=y[keep], g=g[keep])


def catalogue(version, seen, indices, answers):
    """Bütün geçerli adayları bankaya ekle. O ailesi ikili seçilir."""
    groups = {g: [] for g in "ABCDUO"}

    def allowed(z):
        return (veri.key(z) not in seen and np.max(abs(z)) <= 170
                and np.ptp(z) > 0 and not np.any(np.all(z[indices] == answers, axis=1)))

    def add(g, z):
        if allowed(z):
            seen.add(veri.key(z))
            groups[g].append((z,))

    A, B, C, D, O = OFFSETS[version]
    s, x, y = GRID.T
    signs, small = veri.SIGNS, veri.SMALL
    wide = (-3, -2, -1, 1, 2, 3)
    for a, b, c, d, h in product(range(-3, 4), range(-3, 4), (-1, 0, 1), (-1, 0, 1), (-A, A)):
        if (a - b) % 2 == 0 and (c or d):
            add("A", a*s + b*x + (a-b)//2*y + c*(s*x-y*y) + d*(s*y+x*x) + h)
    for a, b, c, h in product(wide, wide, wide, (-B, B)):
        if 3 in map(abs, (a, b, c)):
            add("B", a*s + b*x + c*y + h)
    for u, v, w in ((s, x, y), (s, y, x), (x, y, s)):
        for a, b, h in product(small, small, (-C, C)):
            add("C", a*u*v + b*w + h)
        for a, b, c, h in product((-2, 2), signs, small, (-D, D)):
            add("D", a*abs(u+b*v) + c*w + h)
        for a, b, c, h in product(signs, signs, signs, (-A, A)):
            t = u + b*v
            add("U", a*t*(abs(t)+c*w) + h)
        for a, b, c, h in product(signs, signs, (-2, 2), O):
            first = a*abs(u+b*v+c*w) + h
            second = a*abs(u+b*v) + a*c*w + h
            if allowed(first) and allowed(second) and (first != second).mean() > .28:
                seen.update((veri.key(first), veri.key(second)))
                groups["O"].append((first, second))
    return groups


def exam(groups, seen, seed, filename):
    rng = np.random.default_rng(seed)
    blocks = [(g, rules[j]) for g, rules in groups.items()
              for j in rng.choice(len(rules), 18 if g == "O" else 36, replace=False)]
    selected = np.stack([z for _, rules in blocks for z in rules])
    bank = veri.matrix(sorted(seen)).T.copy()
    records = []
    for block, (g, rules) in enumerate(blocks):
        for _ in range(5000):
            points = rng.choice(len(GRID), 80, replace=False)
            views, q = (points[:8], points[8:16]), points[16:]
            if g == "O" and (rules[0][q] != rules[1][q]).sum() < 16:
                continue
            # Her görünümde diğer tüm adaylar en az üç gözlemde ayrılır.
            if all(((bank[:, a] != z[a]).sum(axis=1) < 3).sum() == 1
                   for a in views for z in rules):
                break
        else:
            raise RuntimeError(f"Ayırt edici gözlem bulunamadı: {g}")
        for z in rules:
            for view, a in enumerate(views):
                obs = np.c_[GRID[a], z[a]]
                bad, alt = obs.copy(), obs.copy()
                loc = rng.integers(8)
                bad[loc, 3] += rng.choice((-10, 10))
                p = a[loc]
                others = [w[p] for f, choices in blocks if f == g
                          for w in choices if w[p] != z[p]]
                alt[loc, 3] = min(rng.permutation(others), key=lambda v: abs(int(v-z[p])))
                records.append(dict(rule=len(records)//2, view=view, block=block, g=g,
                                    obs=obs.tolist(), bad=bad.tolist(), distractor=alt.tolist(),
                                    q=GRID[q].tolist(), gold=z[q].tolist()))
    veri.require(len(records) == 432, "Sınav boyutu uyuşmadı")
    np.savez_compressed(filename, Z=selected, G=GRID, bank=bank)
    return records


def write_jsonl(filename, rows, *, compact_count=None):
    with open(filename, "w", encoding="utf-8", newline="\n") as stream:
        for i, row in enumerate(rows):
            sep = (",", ":") if compact_count is None or i < compact_count else None
            stream.write(json.dumps(row, separators=sep) + "\n")


def main():
    for name in ("trainpool.npz", "previous.npz", "oldB.jsonl", "onceki.jsonl", "yeni.jsonl", "audit_bank.npz"):
        if Path(name).exists() or Path(name).is_symlink():
            raise FileExistsError(name)
    seen = set()
    training(seen)
    for stage in (1, 2):
        veri.catalogue(stage, seen)
    # 672 eski sentetik kaydın her birinde 64 ızgara indisi ve 64 yanıt var.
    with np.load(Path(__file__).with_name("arsiv.npz"), allow_pickle=False) as f:
        indices, answers = f["indis"], f["cevap"]
    veri.require(indices.shape == answers.shape == (672, 64), "Arşiv boyutu uyuşmadı")
    for version in (13, 14, 15):
        groups = catalogue(version, seen, indices, answers)
    previous = exam(groups, seen, 15012791, "previous.npz")
    write_jsonl("oldB.jsonl", (r for r in previous if r["g"] == "B"))

    # İki görünümün sorguları ortaktır. Her M15 işlevini bir kez ekle.
    q = np.array([r["q"] for r in previous[::2]])
    indices = np.vstack((indices, (q + 5) @ [121, 11, 1]))
    answers = np.vstack((answers, [r["gold"] for r in previous[::2]]))
    # Özgün dosyanın son 216 satırında virgülden sonra boşluk vardır.
    old = ([GRID[i].tolist(), z.tolist()] for i, z in zip(indices, answers))
    write_jsonl("onceki.jsonl", old, compact_count=672)
    groups = catalogue(16, seen, indices, answers)
    write_jsonl("yeni.jsonl", exam(groups, seen, 16017239, "audit_bank.npz"))


if __name__ == "__main__":
    main()
