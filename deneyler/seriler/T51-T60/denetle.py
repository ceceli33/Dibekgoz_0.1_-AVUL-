"""Private inputs are not needed to check the result chain, sample counts and decision."""
from pathlib import Path
import subprocess,sys,json
from statistics import mean
if not __debug__:raise SystemExit('No -O')
root=Path(__file__).resolve().parent
d=Path(sys.argv[1]) if len(sys.argv)>1 else root/'sonuclar'
subprocess.run([sys.executable,'-B',root/'karar.py',d],check=True)
count=steps=0
print('stage group task arm n water_pct first128_pct late_pct early_count false_runs')
for k,expected in enumerate([64,56,32,56,96,208],54):
    rows=json.loads((d/f'T{k}.json').read_text())['data']
    assert sum(len(r['v']) for r in rows)==expected
    for g,task in sorted(set((r['group'],r['task']) for r in rows)):
        R=[r for r in rows if r['group']==g and r['task']==task]
        assert sorted(r['i'] for r in R)==list(range(8))
        idx=dict(mix=2,prior=3,stable=4,biased=5,weakadditive=6).get(task,0)
        for r in R:
            assert r['seed']==112000001+100000*k+10000*'DAB'.index(g)+idx*100+r['i']
            assert r['v'].keys()==R[0]['v'].keys()
            for x in r['v'].values():
                assert 0<=x['water']<=1 and 0<=x['brier']<=1 and x['cpu']>0
                if 'early' in x:assert x['early']==(x['latency'] is not None and 0<x['latency']<=128)
                if 'reused' in x:assert x['reused']+x['fresh']==x['any_alarm']
                steps+=r['n'];count+=1
        for arm in R[0]['v']:
            X=[r['v'][arm] for r in R]
            def pct(m):return round(100*mean(x[m] for x in X),3) if m in X[0] else '-'
            print(k,g,task,arm,len(X),pct('water'),pct('first128'),pct('late'),sum(x['early'] for x in X) if 'early' in X[0] else '-',sum(x['any_alarm']>0 for x in X) if task=='never' else '-')
print('T54–59',count,steps)
