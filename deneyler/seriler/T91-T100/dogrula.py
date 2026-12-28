"""T91–T100 açık ölçümlerinden rapor tablolarını ve 20 koşulu denetler."""
import json
from pathlib import Path
from statistics import mean

if not __debug__:
    raise RuntimeError("Python'u -O olmadan çalıştırın.")
HERE = Path(__file__).resolve().parent
data = {}
for k in range(91, 101):
    r = json.loads((HERE / 'sonuclar' / f'T{k}.json').read_text(encoding='utf-8'))
    assert r['stage'] == k and [s['i'] for s in r['students']] == list(range(8))
    data[k] = r

def line(*values):
    return '| ' + ' | '.join(str(v) for v in values) + ' |'

def num(x):
    return f'{x:.2f}'.replace('.', ',')

def count(x):
    return f'{x:,}'.replace(',', '.')

def pct(x):
    return '%' + num(100*x)

def students(k):
    return [s['z'] for s in data[k]['students']]

def gates(rows):
    checks = {}
    for group in (1, 2):
        r = [x for x in rows if x['group'] == group]
        def total(a, key):
            return sum(x['arms'][a][key] for x in r)
        def mark(name, x, target):
            checks[str(group)+'_'+name] = dict(actual=x, minimum=target, ok=x >= target)
        n = total('learn','n')
        mark('wake_saving', 1 - total('learn','wakes') / n, .25)
        mark('read_saving', 1 - total('learn','reads') / n, .05)
        mark('cpu_saving', 1 - total('learn','cpu') / total('always','cpu'), .20)
        mark('matched_pp', 100*(total('learn','reward') - total('matched','reward')) / n, .5)
        wins = [sum(x['arms']['learn']['reward'] - x['arms']['matched']['reward']
                    for x in r if x['i'] == i) > 0 for i in range(8)]
        mark('matched_roots', sum(wins), 6)
        for t in ('mix','window','triple','stable','returnworld'):
            z = [x['arms'] for x in r if x['task'] == t]
            mark(t+'_pp', 100*mean((a['learn']['reward']-a['always']['reward']) / a['learn']['n'] for a in z), -1.)
    d = data[100]['decision']
    assert checks == d['checks']
    assert len(checks) == d['total'] == 20 and sum(q['ok'] for q in checks.values()) == d['passed'] == 11
    assert not d['qualified']
    return checks

def tables():
    assert all(r['same'] and r['n'] == 512 for r in students(91))
    assert all(r['resume'] and r['n'] == 512 for r in students(100))
    assert sum(s['clock'] for s in data[100]['students']) == 133716
    train = []
    for k, task, label in [(92,'mix','Karma'),(93,'window','Musluk iyileşti'),(93,'triple','Üç işaret'),
                           (98,'returnworld','Eski kural döndü'),(98,'mix','Yeniden karma')]:
        xx = [s[task] for s in students(k)]
        train.append(line(f'T{k}', label, *(count(sum(r[f] for r in xx)) for f in ('n','reads','wakes'))))
    assert sum(r['joint'] for r in students(94)) == 1420
    assert sum(r['sound'] for r in students(94)) == 1186
    assert all(r['delay'] == r['found'] for r in students(95))
    assert sum(r['right'] for r in students(95)) == 1202
    assert [sum(r[f] for r in students(96)) for f in ('n','tries','rewards')] == [6144,2644,2248]
    senses = []
    for k in (97, 99):
        n = sum(s['n'] for s in students(k))
        scores = [sum(s[name]['hits'] for s in students(k)) for name in ('aligned','shuffled','silent')]
        scores.append(sum(s['simple'] for s in students(k)))
        senses.append(line(f'T{k}', count(n), *(pct(v/n) for v in scores)))
    rows = data[99]['tests']
    tasks = {'mix':2048,'window':2048,'triple':2048,'stable':1024,'returnworld':8192,'reverse':8192}
    expected = {(g,t,i) for g in (1,2) for t in tasks if g == 1 or t != 'reverse' for i in range(8)}
    assert len(rows) == len(expected) == 88
    assert {(x['group'],x['task'],x['i']) for x in rows} == expected
    names = {'direct':'Yalnız basit ipucu','memory':'Yalnız tablo','matched':'Rastgele sıra',
             'learn':'İki seçici','frozen':'Seçici ağırlıkları sabit','rule':'Sabit eşikler',
             'inner':'Tablo her adımda açık','always':'Tablo ve ağ hep açık'}
    for x in rows:
        a = x['arms']
        assert set(a) == set(names)
        for v in a.values():
            assert 0 <= v['wakes'] <= v['reads'] <= v['n'] == tasks[x['task']]
            assert 0 <= v['reward'] <= v['n'] and v['cpu'] > 0
        assert all(a['learn'][k] == a['matched'][k] for k in ('reads','wakes'))
    checks = gates(rows)
    by_arm = []
    for a, name in names.items():
        def total(f):
            return sum(r['arms'][a][f] for r in rows)
        assert total('n') == 311296
        by_arm.append(line(name, pct(total('reward') / total('n')), count(total('reads')),
                           count(total('wakes')), num(total('cpu'))))
    losses = []
    for t, name in [('mix','Karma'),('window','Musluk iyileşti'),('triple','Üç işaret'),
                    ('stable','Sabit ortam'),('returnworld','Eski kural döndü')]:
        losses.append(line(name, *(num(checks[f'{g}_{t}_pp']['actual']) for g in (1,2))))
    m = data[100]['posthoc_memory']
    assert m['n'] == 1536 and m['same_perception'] == 8
    probes = []
    for a, label in [('before','T96'), ('after','T100'), ('cue','Eski ipucu değerleri'),
                     ('table','Eski tablo'), ('cue_table','Eski ipuçları ve tablo'),
                     ('gates_cue_table','Eski ipuçları, tablo ve seçici ağırlıkları')]:
        hits = m['hits'][a]
        probes.append(line(label, count(hits), pct(hits/m['n'])))
    assert pct(sum(m['online_blocks'])/m['n']) == '%76,69'
    return train, senses, by_arm, losses, probes

if __name__ == '__main__':
    report = (HERE / 'SONUC.md').read_text(encoding='utf-8').splitlines()
    expected = [s for table in tables() for s in table]
    assert [s for s in report if s.startswith('| ') and not s.startswith(('| Tur ', '| Yöntem ', '| Görev ', '| Durum '))] == expected
    print('T91–T100 doğrulandı. Beş sonuç tablosu ve 11/20 koşul uyumlu.')
