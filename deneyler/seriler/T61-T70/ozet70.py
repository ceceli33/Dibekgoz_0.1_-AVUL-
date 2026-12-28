"""Read-only summaries. Percentages use every paired stream, including failures."""
import sys,json
from pathlib import Path
from statistics import mean
from karar70 import read
def display(d):
    for k in range(63,70):
        if not (d/f'T{k}.json').exists():continue
        data=read(d,k)
        for t in sorted(set(x['task'] for x in data)):
            rows=[x for x in data if x['task']==t]
            print('T',k,t,len(rows))
            for a in sorted(rows[0]['v']):
                X=[x['v'][a] for x in rows]
                def values(m):return [x[m] for x in X if m in x]
                fields={'returnworld':'first128 late','never':'late','reverse':'late','weak':'late','double':'late endwater','flash':'first32 tail','shortreverse':'first32 tail'}.get(t,'water')
                counts={'returnworld':'early offer_first rank_first diff128','never':'opened stored veto offer_gap rank_gap diff_gap','reverse':'negative veto','weak':'early offer_first rank_first','double':'triple','flash':'after after_pulse rank_spill offer_spill','shortreverse':'after after_pulse rank_spill offer_spill'}.get(t,'')
                print(a,*[f'{m}={100*mean(values(m)):.3f}' for m in fields.split()],*[f'{m}={sum(values(m))}' for m in counts.split() if values(m)],
                *[f"runs={sum(x[b]>0 for x in X)}" for b in (['opened'] if t=='never' else ['after'] if t in ('flash','shortreverse') else [])])
            if k==69:
                key={'returnworld':'first128','never':'late','flash':'tail','shortreverse':'tail','reverse':'late','mix':'water'}[t]
                for a in ('constant','strict','mute'):
                    if a not in rows[0]['v']:continue
                    gaps=[100*mean(x['v']['trust'][key]-x['v'][a][key] for x in rows if x['i']==i) for i in range(8)]
                    print('paired',key,'trust minus',a,round(mean(gaps),4),'W/T/L',sum(g>0 for g in gaps),sum(g==0 for g in gaps),sum(g<0 for g in gaps))
if __name__=='__main__':display(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'sonuclar')
