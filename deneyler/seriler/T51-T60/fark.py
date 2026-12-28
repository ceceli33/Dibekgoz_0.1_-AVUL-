"""İki akışın ortalamasını her kök için bir kere kullan."""
from statistics import mean
from pathlib import Path
import json,sys
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'sonuclar'
rows=json.loads((d/'T59.json').read_text())['data']
for task,m in [('reverse','late'),('never','any_alarm'),('returnworld','first128'),('returnworld','early'),('returnworld','late'),('mix','water')]:
    R=[r for r in rows if r['task']==task]
    def metric(r,arm):
        x=r['v'][arm][m]
        return int(x>0) if m=='any_alarm' else int(x) if m=='early' else x*100
    for a in R[0]['v']:
        diff=[mean(metric(r,'strict')-metric(r,a) for r in R if r['i']==i) for i in range(8)]
        print(task,m,a,round(mean(metric(r,a) for r in R),5),round(mean(diff),5),[sum(y*x>0 for x in diff) for y in (1,-1)])
    if m=='any_alarm':
        for a in ('strict','fusion'):
            print(a,'events',sum(r['v'][a]['any_alarm'] for r in R))
        for k in ('positive','fresh','reused','target_alarm'):
            print(k,sum(r['v']['strict'][k] for r in R))
    if task=='reverse':
        print('negative activations',sum(r['v']['strict']['neg']>0 for r in R))
