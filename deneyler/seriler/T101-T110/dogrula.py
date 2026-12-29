"""T101–T110. Standart Python ile yayımlanan toplu sayımların denetimi."""
import argparse
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'sonuclar'


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def combine(rows):
    if isinstance(rows[0],dict):
        return {k:combine([r[k] for r in rows]) for k in rows[0]}
    assert all(isinstance(r, int) for r in rows)
    return sum(rows)


def collect(directory):
    """Yeni koşudan yalnız gruplu ölçümleri çıkar. Dosyalara yazmaz."""
    total={}
    out={}
    for n in range(101,111):
        d=load(directory/f'T{n}.json')
        assert d['stage']==n and [x['i'] for x in d['students']]==list(range(8))
        rows=[r['test'] for r in d['students']]
        z=out[n]=dict(stage=n,baslangic=len(rows))

        def add(*fields):
            z.update({f:combine([r[f] for r in rows]) for f in fields})

        if n in (101,109):
            old=rows if n==101 else [r['base'] for r in rows]
            z.update(n=sum(r['n'] for r in old),ok=sum(r['ok'] for r in old))
            z['klasik']={case:{f:sum(r['cases'][case][f] for r in old)
                               for f in ('actions_diff','n','ok','reward_total')}
                         for case in old[0]['cases']}
        if n==102:
            assert all(r['unique']==[32,32] and r['bytes']==512 for r in rows)
            add('events','bytes')
            z.update(tekil_ses=32,tekil_gorsel=32)
        if n==103:
            z['kosullar']=combine(rows)
        if n==104:
            add('correct','shuffled','n')
        if n==105:
            add('initial','train','calibration','core','reward','changed')
        if n in (106,107):
            add('changed','all','local','noarchive','table','immediate')
            if n==106:
                add('false3','immediate_false3','stored_A')
            else:
                add('restored')
        if n in (108,110):
            add('fixed','spoiled','core_diff')
            methods=['full','solo','light','uniform','periodic','all','nocore','gain','shift']
            if n==108:
                methods+=['wrong_pair','shuffled_link','shuffled_image']
            else:
                add('novel','classes','resume','no_fake','causal')
            z['kol']={m:combine([r[m] for r in rows]) for m in methods}
        if n==109:
            z['cpu_us']={b:{m:median(r['speed'][b][m]['cpu_us'] for r in rows)
                         for m in ('full','light','all')} for b in ('1','128')}
            z['tablo']={k:sum(r['compact'][k] for r in rows)
                        for k in ('same','n','net_hits','table_hits')}
            for field in ('param_bytes','table_bytes'):
                values={r['compact'][field] for r in rows}
                assert len(values)==1
                z['tablo'][field]=values.pop()
    a=load(directory/'ozet.json')
    assert a['checks']==decide(out)
    out[110].update(checks=a['checks'],passed=a['passed'],criteria=a['criteria'],decision=a['decision'])
    return out


def decide(d):
    t=d[110]['kol']
    r=t['full']
    x=d[109]['cpu_us']['1']
    return dict(legacy=d[101]['ok']==d[109]['ok']==8,
                payload=d[102]['bytes']==4096,
                clean=d[104]['correct']==512,
                lure3=d[106]['false3']==0,
                restored=d[107]['restored']==8,
                accuracy=r['ok']>=.90*r['n'],
                hit=r['seen_hit']>=.85*r['old'],
                false=r['false']<=.05*(r['n']-r['old']),
                budget=r['extra']<=.25*r['n'],
                beats_simple=r['ok']>t['light']['ok'],
                beats_periodic=r['ok']>t['periodic']['ok'],
                gain=r['ok']-t['gain']['ok']<=.02*r['n'],
                shift=r['ok']-t['shift']['ok']<=.05*r['n'],
                cpu=x['full']<x['all'],
                resume=d[110]['resume']==8)


def check(d):
    for n,z in d.items():
        assert z['stage']==n and z['baslangic']==8
    for n in (101,109):
        assert sum(v['n'] for v in d[n]['klasik'].values())==d[n]['n']
        assert all(v['ok']==8 and v['actions_diff']==0 for v in d[n]['klasik'].values())
    assert d[101]['n']+d[109]['n']==7168
    assert d[102]['bytes']==d[102]['events']*16==4096
    assert all(0<=q['accepted']<=q['top']<=q['n']==1024 and 0<=q['false']<=1024
               for r in d[103]['kosullar'].values() for q in r.values())
    assert (d[104]['correct'],d[104]['shuffled'])==(512,14)
    assert d[105]['core']==4096 and d[105]['reward']==3667
    assert d[106]['immediate_false3']==d[106]['changed']==256
    assert d[107]['local']['hit1']==d[107]['local']['wakes']==256
    assert d[107]['local']['stable1']==d[107]['noarchive']['hit1']==0
    assert d[109]['tablo']['n']==d[109]['tablo']['same']==6144
    for n in (108,110):
        z=d[n]
        t=z['kol']
        for m,q in t.items():
            assert q['ok']==q['seen_hit']+q['n']-q['old']-q['false']
            assert 0<=q['seen_hit']<=q['old'] and 0<=q['false']<=q['n']-q['old']
            assert m=='all' or q['extra']*4<=q['n']
        assert t['full']['ok']==t['solo']['ok']+z['fixed']-z['spoiled']
        assert t['full']['flip']==z['core_diff']
    assert t['full']['ok']==7774 and t['shift']['ok']==7054
    assert z['resume']==z['no_fake']==z['causal']==8
    assert z['checks']==decide(d)
    assert [k for k,v in z['checks'].items() if not v]==['shift']
    assert z['passed']==sum(z['checks'].values())==14
    assert z['criteria']==len(z['checks'])==15 and z['decision']=='RESEARCH'


def main():
    if not __debug__:
        raise RuntimeError('Python doğrulamalarını kapatmayın')
    parser=argparse.ArgumentParser()
    parser.add_argument('--tekrar',type=Path,help='Yerel seri.py çıktı dizini')
    a=parser.parse_args()
    d={n:load(OUT/f'T{n}.json') for n in range(101,111)}
    check(d)
    print('T101–T110 • 14/15 • açık kalan koşul 32 örneklik kayma • T90 korundu')
    if a.tekrar:
        new=collect(a.tekrar)
        print('Yeni koşunun kendi kararı',new[110]['passed'],'/ 15')
        for group in (new,d):
            del group[109]['cpu_us']
            for key in ('decision','passed','criteria'):
                del group[110][key]
            del group[110]['checks']['cpu']
        for n in d:
            assert d[n]==new[n], f'T{n} toplamları farklı'
        print('CPU süreleri ve bunlara bağlı karar dışında toplu sayımlar eşleşti.')


if __name__=='__main__':
    main()
