"""Verify the 5A decisions and retained states in a local run. Read-only."""
import argparse
import gzip
import hashlib
from importlib import import_module
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SEEDS = range(8701, 8709)


def require(test, message):
    if not test:
        raise ValueError(message)


def state(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        return json.load(f)


def check_round(folder, n):
    name = f'T{n:02d}'
    p = folder / name
    data = json.loads((p / 'results.json').read_text(encoding='utf-8'))
    mod = import_module(f't{n:02d}' if n else 'nursery')
    records = data['results' if not n else 'records' if n == 1 else 'rows']
    require(len(records) == 8, f'{name} • beklenen başlangıç sayısı 8')
    if not n:
        d = mod.summary(records)
        require(d == data['summaries'], 'T00 • kurulum özeti')
        for seed in SEEDS:
            require(state(p / f'seed{seed}.json.gz')['dynamic']['core'] == mod.CORE_SHA,
                    'T00 • çekirdek kimliği')
        return None
    if n <= 2:
        d = (mod.decide if n == 1 else mod.decision)(records)
        recorded = {key: data[key] for key in d}
    else:
        d = mod.decide(records)
        recorded = data['decision']
    # Some early reducers produce tuples, converted to lists by the JSON writer.
    require(json.loads(json.dumps(d, allow_nan=False)) == recorded, f'{name} • ölçümler')
    accepted = d['accepted' if n == 2 else 'accept']
    for seed in SEEDS:
        path = p / f'accepted{seed}.json.gz'
        if n <= 2:
            arm = ('sym' if n == 1 else 'grow') if accepted else 'parent'
            expected = state(p / f'bank{seed}.json.gz')[arm]
        elif accepted:
            expected = state(p / f'candidate{seed}.json.gz')
        else:
            old = folder / f'T{n-1:02d}' / path.name
            expected = state(old)
            if n >= 21:
                require(path.read_bytes() == old.read_bytes(), f'{name} • geri alma')
        require(state(path) == expected, f'{name} • seçim {seed}')
    return d


def aggregate(n, d):
    """Explicit list of public statistics. No trajectories or individual weights."""
    if n <= 24:
        start, stop = {21: (0, 3), 22: (0, 4), 23: (1, 4), 24: (0, 6)}[n]
        scores = {k: round(100 * mean(v[0] for v in block[0][start:stop]), 6)
                  for k, block in d['summary'].items()}
        return dict(percent=scores, best_control=d['strongest'], gates=d['gates'])
    if n == 25:
        return dict(percent={k: round(v, 6) for k, v in d['primary'].items()},
                    best_control=d['best'], gates=d['checks'])
    trial = 'primary' if n == 26 else 'switch' if n <= 28 else 'mix'
    result = dict(task=trial, gates=d['checks'])
    for phase in ('main', 'audit'):
        z = d['phases'][phase]
        scores = z['primary'] if n == 26 else {k: v[trial] for k, v in z['means'].items()}
        block = dict(percent={k: round(v, 6) for k, v in scores.items()},
                     best_control=z['best'], gates=z['checks'],
                     delta_parent_pp=round(z['deltas']['parent'][0], 6),
                     delta_best_pp=round(z['deltas'][z['best']][0], 6))
        if n >= 28:
            block['mean_links'] = {k: round(z['links'][k], 6) for k in ('grow', z['best'])}
        if n >= 29:
            block['prior_delta_pp'] = round(z['means']['grow']['prior'] -
                                            z['means']['parent']['prior'], 6)
        if n == 40:
            block['T28_direct_percent'] = {
                k: {test: round(100 * v[test]['water'], 6)
                    for test in ('additive', 'weakadditive', 'mix', 'prior')}
                for k, v in d['accepted_direct'][phase].items()}
        result[phase] = block
    if n >= 35:
        result['return_percent'] = {k: round(100 * d['return_rewards'][k], 6)
                                    for k in ('grow', d['return_match'])}
    if n == 40:
        result['formal_qualified'] = d['formal_qualified']
    return result


def verify(folder, end):
    ref = json.loads((HERE / 'olcumler.json').read_text(encoding='utf-8'))
    nursery = import_module('nursery')
    require(hashlib.sha256((folder / 'son.npz').read_bytes()).hexdigest()
            == nursery.CORE_SHA, 'Çekirdek uyuşmuyor')
    check_round(folder, 0)
    total = last = 0
    for n in range(1, end+1):
        d = check_round(folder, n)
        accepted = d['accepted' if n == 2 else 'accept']
        if accepted:
            last = n
            total += 1
        r = ref['rounds'][n-1]
        require(r == dict(round=n, accepted=accepted, retained=last), f'T{n:02d} • karar')
        if n >= 21:
            require(aggregate(n, d) == ref['T21_T40'][f'T{n}'], f'T{n} • yayımlanan ölçüm')
        print(f"T{n:02d}  {'Kabul' if accepted else 'Ret':5}  → T{last:02d}")
    if end == 40:
        require(last == ref['selected_round'] and len(ref['rounds']) == end, 'Son sürüm')
    print(f'{end} tur, {total} kabul, {end-total} ret, {8*end} model kaydı doğrulandı.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=HERE)
    parser.add_argument('--through', type=int, choices=(20, 40), default=40)
    args = parser.parse_args()
    verify(args.folder.resolve(), args.through)
