"""M16-C sınavının salt okunur denetimi. Üreticiyi içe aktarmaz."""
from collections import Counter
from pathlib import Path
import json
import numpy as np


def _require(ok, what):
    if not ok:
        raise ValueError(what)


def _ints(values, shape, label, bound=170):
    a = np.asarray(values)
    _require(a.shape == shape and a.dtype.kind in 'iu'
             and a.min() >= -bound and a.max() <= bound, label)
    return a.astype(np.int16, copy=False)


def _rows(values, n, label):
    keys = set(map(bytes, _ints(values, (n, 1331), label)))
    _require(len(keys) == n, f'{label} içinde yinelenen işlev')
    return keys


def _order_pair(first, second, grid, point):
    # İkinci üyede yalnız w ekseni tek, kalan iki eksen çifttir.
    h = int(second[point[(0, 0, 0)]])
    axes = np.eye(3, dtype=int)
    def f(p):
        return int(second[point[tuple(p)]]) - h

    linear = [i for i in range(3) if f(axes[i]) != f(-axes[i])]
    _require(len(linear) == 1 and abs(h) in (7, 8), 'O sabiti veya doğrusal ekseni')
    k, = linear
    i, j = sorted({0, 1, 2} - {k})
    a = f(axes[i])
    b = 1 if f(axes[i] + axes[j]) else -1
    c = a * f(axes[k])
    _require(abs(a) == 1 and abs(c) == 2, 'O katsayıları')
    t = grid[:, i] + b * grid[:, j]
    r = c * grid[:, k]
    # |x| = y ancak ve ancak y >= 0 ve x² = y².
    for x, y in ((t + r, a * (first - h)), (t, a * (second - h) - r)):
        _require(np.all(y >= 0) and np.array_equal(x*x, np.square(y, dtype=np.int32)),
                 'O üyeleri aynı parametreleri paylaşmıyor')
    _require(np.count_nonzero(first != second) * 100 > 28 * len(grid), 'O ayrımı')


def verify16():
    """src içinde çağırın. Hata halinde ValueError, başarıda JSON uyumlu sayımlar."""
    with np.load('audit_bank.npz', allow_pickle=False) as data:
        grid = _ints(data['G'], (1331, 3), 'G', 5)
        z = _ints(data['Z'], (216, 1331), 'Z')
        bank = data['bank']
    point = {tuple(row): n for n, row in enumerate(grid)}
    _require(len(point) == 1331, 'Izgarada yinelenen nokta')
    current = _rows(bank, len(bank), 'bank')
    chosen = _rows(z, 216, 'Z')
    with np.load('previous.npz', allow_pickle=False) as data:
        _require(np.array_equal(grid, data['G']), 'Önceki ızgara farklı')
        previous = _rows(data['bank'], 7486, 'previous')
    with np.load('trainpool.npz', allow_pickle=False) as data:
        _require(np.array_equal(grid, data['grid']), 'Eğitim ızgarası farklı')
        train = _rows(data['y'], 384, 'train')
    _require(chosen <= current and previous <= current and train <= current,
             'Ayrım denetiminde eksik banka')
    _require(chosen.isdisjoint(previous | train), 'Eski veya eğitim işlevi tekrarı')

    def index(coords):
        try:
            return np.array([point[tuple(p)] for p in coords])
        except KeyError as exc:
            raise ValueError('Izgaranın dışında nokta') from exc

    old = [json.loads(s) for s in Path('onceki.jsonl').read_bytes().splitlines()]
    _require(len(old) == 888, 'Eski kayıt sayısı')
    old_q = np.stack([index(_ints(p, (64, 3), 'Eski sorgu', 5)) for p, _ in old])
    old_y = _ints([v for _, v in old], (888, 64), 'Eski cevaplar')
    hits = sum(int(np.all(row[old_q] == old_y, axis=1).sum()) for row in z)
    _require(hits == 0, 'Eski soruların 64 cevabıyla tam eşleşme')

    records = [json.loads(s) for s in Path('yeni.jsonl').read_bytes().splitlines()]
    _require(len(records) == 432, 'Yeni kayıt sayısı')
    families = 'ABCDUO'
    overlaps = dict.fromkeys(families, 0)
    positions, radii, margins = Counter(), Counter(), Counter()
    blocks, changed = {}, []
    for n, d in enumerate(records):
        rule, view = divmod(n, 2)
        family = families[rule // 36]
        block = rule if rule < 180 else 180 + (rule - 180) // 2
        where = f'{family}, işlev {rule}, görünüm {view}'
        _require((d['rule'], d['view'], d['g'], d['block']) ==
                 (rule, view, family, block), f'Etiketler {where}')
        obs, bad, alt = [_ints(d[k], (8, 4), where, 180)
                         for k in ('obs', 'bad', 'distractor')]
        a = index(obs[:, :3])
        q = index(_ints(d['q'], (64, 3), where, 5))
        gold = _ints(d['gold'], (64,), where)
        _require(np.array_equal(z[rule, a], obs[:, 3])
                 and np.array_equal(z[rule, q], gold), f'Anahtar {where}')
        # Her blokta iki ayrık destek ve tek ortak sorgu dizisi olmalı.
        shared = blocks.setdefault(block, {'q': q})
        _require(np.array_equal(shared['q'], q)
                 and np.array_equal(shared.setdefault(view, a), a), f'Blok {where}')
        if view:
            _require(len(set(np.concatenate((shared[0], a, q)))) == 80,
                     f'Yinelenen destek veya sorgu {where}')
        if family == 'O' and rule % 2 == 0 and view == 0:
            _order_pair(z[rule], z[rule+1], grid, point)
            changed.append(int(np.count_nonzero(z[rule, q] != z[rule+1, q])))
            _require(changed[-1] >= 16, f'Yetersiz O sorgu ayrımı {where}')

        dist = np.count_nonzero(bank[:, a] != obs[:, 3], axis=1)
        gap = int(np.partition(dist, 1)[1])
        _require(gap >= 3, f'Yakın başka işlev {where}')
        margins[str(gap)] += 1
        edits = np.argwhere(obs != bad)
        _require(edits.shape == (1, 2) and edits[0, 1] == 3
                 and np.array_equal(edits, np.argwhere(obs != alt)), f'Konum {where}')
        pos = int(edits[0, 0])
        positions[str(pos)] += 1
        value = int(obs[pos, 3])
        _require(abs(int(bad[pos, 3]) - value) == 10, f'Bozulma {where}')
        # Eşit uzaklık durumunda her iki alternatif de geçerlidir.
        start = rule // 36 * 36
        others = set(map(int, z[start:start+36, a[pos]])) - {value}
        pick = int(alt[pos, 3])
        radius = abs(pick - value)
        _require(pick in others and radius == min(abs(v-value) for v in others),
                 f'En yakın farklı aile değeri seçilmemiş {where}')
        radii[str(radius)] += 1
        overlaps[family] += int(pick == bad[pos, 3])

    return dict(rules=len(chosen), records=len(records), blocks=len(blocks),
                bank=len(current), min_gap=min(map(int, margins)), gaps=dict(margins),
                checked_gold=len(records)*64, checked_obs=len(records)*8,
                previous=len(previous), train=len(train), old_records=len(old),
                previous_hits=len(chosen & previous), train_hits=len(chosen & train),
                old_record_hits=hits, order_pairs=len(changed), points_per_pair=len(grid),
                changed_queries_by_pair=changed, changed_queries=sum(changed),
                positions=dict(positions), nearest_checked=sum(radii.values()),
                nearest_distance=dict(radii), bad_distractor_overlap=sum(overlaps.values()),
                overlap_by_family=overlaps)
