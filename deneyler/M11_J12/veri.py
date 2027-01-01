"""AVUL J12 · Çevrimdışı öğretmen. Python 3.12, NumPy 2.3.5.

Yalnız veri hazırlama sürecinde çalıştırın. Öğrenci bu modülü içe aktarmaz.
Eski denemelerin seçimlerini tohumlardan yeniden kurar. Harici dosya okumaz.
"""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from itertools import permutations, product
from pathlib import Path
import json

import numpy as np

ROOT = Path(__file__).resolve().parent
GRID = np.array(list(product(range(-5, 6), repeat=3)), dtype="<i2")
SIGNS = (-1, 1)
SMALL = (-2, -1, 1, 2)
OFFSETS = range(-2, 3)
TRAIN_SHA = "012dfbf91060cc97c7fc724961a08ff2f903a44d2cb3e84dd82b710436e7bec3"
EXAM_SHA = "8976a7b19db5799b42af3299d8f5f5f746b4b88dd3886947a5883ebd7a428b61"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def key(values):
    # İşlev eşitliğini 1.331 koordinatın tamamında sınarız.
    return np.asarray(values, dtype="<i2").tobytes()


def catalogue(stage, seen):
    """0 eğitim kaynağı, 1 önceki adaylar, 2 son sınavın yeni adayları."""
    groups = {g: [] for g in "ABCDEFGH"}

    def add(g, z, expr=None):
        k = key(z)
        if k not in seen:
            seen.add(k)
            groups[g].append((k, expr))

    s, x, y = GRID.T
    ah = ((0,), SIGNS, (-2, 2))[stage]
    bh = (OFFSETS, (-3, 3), (-4, 4))[stage]
    for a, b, c, d, h in product(range(-3, 4), range(-3, 4), (-1, 0, 1), (-1, 0, 1), ah):
        if (a - b) % 2 == 0 and (c or d):
            m = (a - b) // 2
            add("A", a*s+b*x+m*y+c*(s*x-y*y)+d*(s*y+x*x)+h,
                f"{a}*s+{b}*x+{m}*y+{c}*(s*x-y*y)+{d}*(s*y+x*x)+{h}")
    for a, b, c, h in product(SMALL, SMALL, SMALL, bh):
        add("B", a*s+b*x+c*y+h, f"{a}*s+{b}*x+{c}*y+{h}")
    for i, j, k in permutations(range(3)):
        u, v, w = GRID.T[[i, j, k]]
        p, q, t = ("sxy"[l] for l in (i, j, k))
        if i < j:
            for a, b, h in product(SMALL, SMALL, bh):
                add("C", a*u*v+b*w+h, f"{a}*{p}*{q}+{b}*{t}+{h}")
            if stage < 2:
                dh = OFFSETS if stage == 0 else (-4, -3, 3, 4)
                for a, b, c, h in product(SIGNS, SIGNS, SIGNS, dh):
                    add("D", a*abs(u+b*v)+c*w+h)
            else:
                for a, b, c, h in product(SIGNS, SIGNS, SIGNS, OFFSETS):
                    for d in SIGNS:
                        add("D", a*abs(u+b*v+d)+c*w+h, f"{a}*abs({p}+{b}*{q}+{d})+{c}*{t}+{h}")
                    add("E", a*abs(u*v+b*w+h)+c*abs(w), f"{a}*abs({p}*{q}+{b}*{t}+{h})+{c}*abs({t})")
                    add("H", a*abs(abs(u)+b*abs(v)+c*w)+h, f"{a}*abs(abs({p})+{b}*abs({q})+{c}*{t})+{h}")
        if stage == 0:
            for a, b, h in product(SIGNS, SIGNS, OFFSETS):
                add("G", a*u*abs(v)+b*w+h)
        for a, b, c, h in product(SIGNS, SIGNS, SIGNS, OFFSETS):
            if stage == 0:
                if i < j:
                    add("E", a*abs(u*v+b*w+h)+c*w)
                    add("F", a*(u+b*v)*(u+b*v+c*w)+h)
                if j < k:
                    for d in SIGNS:
                        add("H", a*abs(u+b*v)+c*abs(u+d*w)+h)
            elif stage == 1:
                add("E", a*abs(u*v+b*w+h)+c*u)
                add("F", a*(u+b*v)*(u+c*w)+h)
                add("G", a*(u+b*v)*abs(u+c*w)+h)
                add("H", a*abs(abs(u+b*v)+c*w+h))
            else:
                add("F", a*(u+b*v)*(u-b*v+c*w)+h, f"{a}*({p}+{b}*{q})*({p}-{b}*{q}+{c}*{t})+{h}")
                add("G", a*(abs(u)+b*v)*(v+c*w)+h, f"{a}*(abs({p})+{b}*{q})*({q}+{c}*{t})+{h}")
    return groups


def matrix(keys):
    return np.frombuffer(b"".join(keys), "<i2").reshape(-1, len(GRID)).T.copy()


def episode(rng, bank, k):
    z = np.frombuffer(k, "<i2")
    for _ in range(20000):
        points = rng.choice(len(GRID), 72, replace=False)
        idx = points[:8]
        d = np.count_nonzero(bank[idx] != z[idx, None], axis=0)
        # Tek eşleşme. En yakın diğer aday en az üç gözlemde ayrılır.
        if np.count_nonzero(d < 3) == 1:
            return idx, points[8:], z, int(np.partition(d, 1)[1])
    raise RuntimeError("Ayırt edici sekiz gözlem seçilemedi")


def training(seen):
    original = catalogue(0, seen)
    # İlk sınavın 6 × 40 kuralını ayır. Kullanılmayan çekilişler de
    # özgün rastgele sayı akışını aynı konuma getirmek için gereklidir.
    rng = np.random.default_rng(846102195)
    bank = matrix(k for g in "ABCDEF" for k, _ in original[g])
    held = set()
    for g in "ABCDEF":
        for n, j in enumerate(rng.choice(len(original[g]), 40, replace=False)):
            k = original[g][j][0]
            held.add(k)
            episode(rng, bank, k)
            if g == "A" or n < 10:
                rng.integers(5)
                rng.choice((-7, -3, -1, 1, 3, 7))
    # İki olası kural içeren eski kontrol görevlerinin tüm dallarını dışla.
    bank = matrix(seen)
    for _ in range(12):
        u, v, w = GRID.T[rng.permutation(3)]
        a, b = rng.choice(SMALL, 2)
        z = a*u+b*v
        other = z + rng.choice(SIGNS)*(w-rng.choice(list(OFFSETS)))
        seen.update((key(z), key(other)))
        rng.choice(np.flatnonzero(z == other), 8, replace=False)
        rng.choice(np.flatnonzero(z != other), 64, replace=False)

    # M11'in ilk dört ailesinde ayrılmayan işlevleri kaynak sırasıyla tut.
    rng = np.random.default_rng(7932106429183)
    rows, labels = [], []
    for group, g in enumerate("ABCD"):
        options = [k for k, _ in original[g] if k not in held]
        reserved = set(rng.choice(len(options), 60, replace=False))
        for j, k in enumerate(options):
            if j in reserved:
                episode(rng, bank, k)
            else:
                rows.append(k)
                labels.append(group)
    require(len(set(rows)) == 480 and np.bincount(labels).tolist() == [100,220,140,20],
            "Eğitim kuralları uyuşmadı")
    data = BytesIO()
    np.savez(data, grid=GRID, y=matrix(rows).T.copy(), g=np.array(labels, dtype="<i2"))
    return data.getvalue()


def exam(seen):
    catalogue(1, seen)
    previous = seen.copy()
    groups = catalogue(2, seen)
    require(len(previous) == 2929 and len(seen) == 4383, "Aday kümesi uyuşmadı")
    bank = matrix(seen)
    seed = np.random.SeedSequence(19537919142810510789217256759)
    rules, points, order = (np.random.default_rng(s) for s in seed.spawn(3))
    cases, selected, margins = [], set(), Counter()
    for g, options in groups.items():
        core = g in "ABCDEF"
        for j in rules.choice(len(options), 60 if core else 40, replace=False):
            k, expr = options[j]
            selected.add(k)
            idx, q, z, gap = episode(points, bank, k)
            margins[gap] += 1
            cases.append(dict(track="core" if core else "stress", g=g,
                              obs=np.column_stack((GRID[idx], z[idx])).tolist(),
                              q=GRID[q].tolist(), gold=z[q].tolist(), expr=expr))
    require(len(selected) == 440 and selected.isdisjoint(previous), "Yinelenen görev")
    require(margins == {3:191, 4:82, 5:136, 6:31}, "Ayrım uzaklıkları uyuşmadı")
    order.shuffle(cases)
    return "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in cases).encode()


def save(name, blob, expected):
    require(sha256(blob).hexdigest() == expected, f"{name} üretimi uyuşmadı")
    path = ROOT / name
    if not path.exists():
        with path.open("xb") as stream:
            stream.write(blob)
    require(path.read_bytes() == blob, f"{name} farklı, üzerine yazılmadı")
    print(expected, name)


if __name__ == "__main__":
    registry = set()
    save("trainpool.npz", training(registry), TRAIN_SHA)
    save("exam.jsonl", exam(registry), EXAM_SHA)
