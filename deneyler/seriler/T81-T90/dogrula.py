"""T81–T90 açık ölçümlerinden rapor tablolarını ve 22 koşulu denetler."""
import json
from pathlib import Path
from statistics import mean

if not __debug__:
    raise RuntimeError("Denetimleri açmak için Python'u -O olmadan çalıştırın.")
HERE = Path(__file__).resolve().parent
data = {}
for k in range(81, 91):
    obj = json.loads((HERE / 'sonuclar' / f'T{k}.json').read_text(encoding='utf-8'))
    assert obj['stage'] == k
    data[k] = obj['data']

def number(x, n=2):
    return f'{x:.{n}f}'.replace('.', ',')

def pct(x):
    return '%' + number(100*x)

def line(*values):
    return '| ' + ' | '.join(str(v) for v in values) + ' |'

def tables():
    checks = data[81]['checks']
    assert len(checks) == 8 and all(len(r) == 5 and all(r.values()) for r in checks)
    lesson = []
    tick = 0
    for k, name in enumerate(['Karma', 'Eski kural geri geldi', 'Musluk iyileşti',
                              'İlişki tersine döndü', 'Üç işaret', 'Yeniden karma'], 82):
        t = data[k]['train']
        tick += 8192 if k in (83, 85) else 2048
        assert [r['i'] for r in t] == list(range(8))
        assert all(r['ticks'] == tick for r in t)
        lesson.append(line(f'T{k}', name, f'{tick:,}'.replace(',', '.'), pct(mean(r['water'] for r in t)),
                           *(sum(r[m] for r in t) for m in ('slept', 'woke', 'reloaded'))))
    assert tick == 24576
    dev = data[88]['rows']
    test = data[89]['rows']
    assert len(dev) == 32 and len(test) == 128
    for stage in (dev, test):
        assert len(set((r['group'], r['task'], r['i']) for r in stage)) == len(stage)
        for row in stage:
            assert all(0 <= v['water'] <= 1 and 0 <= v['brier'] <= 1 and v['cpu'] > 0 for v in row['v'].values())
    scores = {a: mean(x['v'][a]['water'] - .12*x['v'][a]['brier'] for x in dev)
              for a in ('full', 'deep', 'fixed', 'nomotive', 'simple')}
    assert scores == data[88]['scores']
    assert max(scores, key=scores.get) == data[88]['mode'] == data[89]['mode'] == data[90]['mode'] == 'deep'
    gates = {}
    def mark(name, value, target):
        gates[label + name] = dict(value=value, target=target, ok=value >= target)
    for group, label in [(1, 'A_'), (2, 'B_')]:
        def arm(t):
            rows = [x for x in test if x['group'] == group and x['task'] == t]
            assert sorted(r['i'] for r in rows) == list(range(8))
            return [r['v'] for r in rows]
        def delta(t, a, field='water'):
            return 100 * mean(r['chosen'][field] - r[a][field] for r in arm(t))
        mark('mix_vs_T28', delta('mix', 'T28'), 1.)
        mark('wins_vs_T28', sum(r['chosen']['water'] > r['T28']['water'] for r in arm('mix')), 6)
        for t in ('prior', 'stable'):
            mark(t+'_vs_T28', delta(t, 'T28'), -1.)
        for t in ('mix', 'window', 'triple'):
            mark(t+'_vs_max', delta(t, 'legacy_max'), -1.)
        mark('return_vs_max', delta('returnworld', 'legacy_max', 'early'), -1.5)
        mark('return_long_vs_max', delta('returnworld', 'legacy_max', 'late'), -1.)
        mark('null', -abs(100 * mean(v['chosen']['water'] for v in arm('null')) - 50), -3.)
        mark('brier_vs_max', -delta('mix', 'legacy_max', 'brier')/100, -.005)
    decision = data[90]['decision']
    assert decision['gates'] == gates
    assert sum(v['ok'] for v in gates.values()) == decision['passed'] == decision['total'] == len(gates) == 22
    assert decision['qualified'] and data[90]['resume'] == 8
    compare = []
    for t, name, key in [('mix','Karma','water'), ('prior','Eski beceri','water'),
                         ('stable','Sabit ortam','water'), ('window','İyileşen musluk','water'),
                         ('triple','Üç işaret','water'), ('returnworld','Dönüşte ilk 128','early'),
                         ('returnworld','Dönüşte son 3.072','late'), ('reverse','Tersine dönüş','water'),
                         ('flash','Kısa yanıltma','water'), ('null','Yazı tura','water')]:
        rows = [r['v'] for r in test if r['task'] == t]
        assert len(rows) == (8 if t in ('reverse','flash') else 16)
        compare.append(line(name, *(pct(mean(r[a][key] for r in rows)) if a in rows[0] else '—'
                                   for a in ('T28', 'legacy', 'legacy_max', 'chosen'))))
    extra = []
    for t, name in [('mix', 'Karma'), ('window', 'İyileşen musluk'), ('triple', 'Üç işaret'), ('returnworld', 'Geri dönüş')]:
        rows = [r['arms'] for r in data[90]['posthoc_memory'] if r['t'] == t]
        assert len(rows) == 8
        extra.append(line(name, *(pct(mean(r[a]['water'] for r in rows)) for a in ('deep','table','coldtable','address_off','newnets_off'))))
    speed = data[90]['posthoc_speed']
    assert sum(r['n'] for r in speed) == 8192
    assert pct(1 - sum(x['fast_ns'] for x in speed)/sum(x['ref_ns'] for x in speed)) == '%22,31'
    return lesson, compare, extra

if __name__ == '__main__':
    report = (HERE / 'SONUC.md').read_text(encoding='utf-8').splitlines()
    expected = [s for table in tables() for s in table]
    assert [s for s in report if s.startswith('| ') and not s.startswith(('| Tur ', '| Görev '))] == expected
    print('T81–T90 doğrulandı. Üç sonuç tablosu ve 22/22 koşul uyumlu.')
