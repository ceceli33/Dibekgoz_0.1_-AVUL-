"""Summarize the eight independent red-team tapes recorded by probe.py."""
from pathlib import Path
from statistics import mean
import json,sys
P=Path(__file__).resolve().parent
R=json.load(open(P/'probe.json'))
assert len(R)==8
print('seed range',R[0]['seed'],R[-1]['seed'])
print('Arşiv görünmezlik kontrol sayısı',sum(r['masked_checks'] for r in R))
print('Çocuk puanları',sum(r['child_scores'] for r in R),'azami fark',max(r['collapse_max'] for r in R))
print('Korunan seçili sonuç sayısı',sum(r.get('restricted_y',0) for r in R))
for m in ('normal','never','wrong'):
    v=[r[m] for r in R]
    print(m,'erken/sonra',sum(any(3072<e[0]<=5120 and e[1]==a['id'] for e in a['wakes']) for a in v),sum(any(e[0]>5120 and e[1]==a['id'] for e in a['wakes']) for a in v))
    print('çağrılan kökler',sum(any(e[0]>3072 and e[1]==a['id'] for e in a['wakes']) for a in v))
    print('hedef olaylar',[(i,[e[0] for e in a['wakes'] if e[1]==a['id']]) for i,a in enumerate(v)])
    print('ilk128 ve tüm son kesit',*[round(100*mean(a[k] for a in v),4) for k in ('early','late')])
print('bozuk kopyaya karşı farklı eylem / 1024',sum(r['different128'] for r in R))
print('Sağlam sürümün kazandığı kök',*[sum(a['normal'][k]>a['wrong'][k] for a in R) for k in ('early','late')])
