"""M16-C için salt okunur ek denetim. Öğrenci ve üretici kodunu kullanmaz."""
from collections import Counter
import json
import numpy as np


FAMILIES = 'ABCDUO'


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _read(data, key, shape, bound):
    x = data[key]
    _require(x.shape == shape and x.dtype.kind in 'iu'
             and int(x.min()) >= -bound and int(x.max()) <= bound, key)
    return x.astype(np.int16, copy=False)


def _coefficients(grid, values):
    # Simetrik tam ızgarada 1, s, x, y birbirine diktir. Her katsayıyı
    # tüm değerlerden bul, bölmenin kalansızlığını ve geri açılımı denetle.
    design = np.column_stack((grid, np.ones(len(grid), dtype=np.int64)))
    norms = (design * design).sum(axis=0)
    coeff, rem = np.divmod(values @ design, norms)
    _require(not rem.any() and np.array_equal(coeff @ design.T, values),
             'B doğrusal açılımı uyuşmadı')
    slopes = np.abs(coeff[:, :3])
    _require((slopes > 0).all() and (slopes.max(axis=1) == 3).all()
             and (np.abs(coeff[:, 3]) == 4).all(), 'B katsayı sınırları')
    return coeff.tolist()


def _overlap(shapes, reference, origin, labels):
    # Sınır 170 olduğundan merkezlenmiş değerler int16 içinde kalır.
    previous = {bytes(row - row[origin]) for row in reference}
    hits = [i for i, shape in enumerate(shapes) if shape in previous]
    counts = Counter(labels[i] for i in hits)
    return dict(matched_rules=len(hits), distinct_matches=len(set(shapes) & previous),
                by_family={g: counts[g] for g in FAMILIES}, rule_ids=hits)


def check():
    with np.load('audit_bank.npz', allow_pickle=False) as data:
        grid = _read(data, 'G', (1331, 3), 5)
        z = _read(data, 'Z', (216, 1331), 170)
    points = {tuple(p): i for i, p in enumerate(grid)}
    _require(len(points) == 1331 and len(set(map(bytes, z))) == 216,
             'Yinelenen koordinat veya kural')
    origin = points[(0, 0, 0)]
    labels, views = {}, set()
    with open('yeni.jsonl', encoding='utf-8') as records:
        for line in records:
            d = json.loads(line)
            i, v, g = d['rule'], d['view'], d['g']
            _require(type(i) is int and 0 <= i < len(z) and type(v) is int
                     and v in (0, 1) and (i, v) not in views
                     and g == FAMILIES[i // 36], 'Kural, görünüm veya aile')
            views.add((i, v))
            labels[i] = g
    counts = Counter(labels.values())
    _require(len(views) == 432 and all(counts[g] == 36 for g in FAMILIES),
             'Aile başına 36 kural ve her kural için iki görünüm gerekir')
    b_ids = sorted(i for i in labels if labels[i] == 'B')
    coeff = _coefficients(grid, z[b_ids])
    shapes = [bytes(row - row[origin]) for row in z]
    with np.load('previous.npz', allow_pickle=False) as old:
        _require(np.array_equal(grid, old['G']), 'Önceki ızgara farklı')
        bank = _read(old, 'bank', (7486, 1331), 170)
        m15 = _read(old, 'Z', (216, 1331), 170)
    return dict(families=dict(counts), views=len(views),
                B=dict(rule_ids=b_ids, columns=['s', 'x', 'y', 'h'],
                       coefficients=coeff, checked_values=len(b_ids) * len(grid)),
                distinct_shapes=len(set(shapes)),
                previous_bank=_overlap(shapes, bank, origin, labels),
                M15_exam=_overlap(shapes, m15, origin, labels))
