"""M15'in açılmış B kayıtları üzerinde sabit adım tanısı."""
import common
import numpy as np
from predict import encode


def oldB():
    rows = common.data('oldB.jsonl')
    if len(rows) != 72 or any(r['g'] != 'B' for r in rows):
        raise ValueError('M15 için 72 B kaydı bekleniyor')
    obs, bad, q, gold = (np.asarray([r[k] for r in rows])
                         for k in ('obs', 'bad', 'q', 'gold'))
    if (obs.shape != (72, 8, 4) or bad.shape != obs.shape
            or q.shape != (72, 64, 3) or gold.shape != (72, 64)):
        raise ValueError('M15 B kayıt boyutları geçersiz')
    delta = np.abs(bad[:, :, 3] - obs[:, :, 3])
    if (not np.array_equal(obs[:, :, :3], bad[:, :, :3])
            or not np.all(np.count_nonzero(delta, axis=1) == 1)
            or not np.all(delta.max(axis=1) == 10)):
        raise ValueError('Her B kaydında tek bir ±10 sapması bekleniyor')

    inputs = {k: np.concatenate([encode(o, queries) for o, queries in zip(a, q)])
              for k, a in (('obs', obs), ('bad', bad))}
    gold = gold.ravel()
    total = len(common.seeds) * len(gold)
    hits = {}
    for name in common.names:
        hits[name] = dict.fromkeys(inputs, 0)
        for seed in common.seeds:
            net, weights = common.model(name, seed)
            for k, data in inputs.items():
                for start in range(0, len(gold), 256):
                    batch = data[start:start + 256]
                    raw = net.forward(weights, batch)[0] * 12.
                    if raw.shape != (len(batch), 1) or not np.isfinite(raw).all():
                        raise ValueError(f'Geçersiz B çıktısı {name} {seed} {k}')
                    target = gold[start:start + len(batch)]
                    hits[name][k] += int(np.count_nonzero(np.rint(raw[:, 0]) == target))

    result = {n: {k: 100. * h / total for k, h in counts.items()}
              for n, counts in hits.items()}
    baseline = hits['m15']['obs']
    gap = hits['g4']['obs'] - baseline
    result['recovery'] = 100. * (hits['m16']['obs'] - baseline) / gap if gap > 0 else None
    return result
