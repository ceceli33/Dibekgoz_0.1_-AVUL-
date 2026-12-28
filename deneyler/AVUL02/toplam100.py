from pathlib import Path
import json,sys
D=Path(__file__).parent
def get(n):return json.loads((D/f'seri/T{n}.json').read_bytes())
def pool(rows):
    n=sum(x['arms']['learn']['n'] for x in rows)
    def arm(a):
        v=[x['arms'][a] for x in rows]
        tot=lambda k:sum(x[k] for x in v)
        w=[sum(x['arms']['learn']['reward']-x['arms'][a]['reward'] for x in rows if x['i']==i) for i in range(8)]
        return dict(n=n,reward=tot('reward'),score=100*tot('reward')/n,reads=tot('reads'),wakes=tot('wakes'),
                    cpu=tot('cpu'),brier=sum(x['n']*x['brier'] for x in v)/n,paired=w,wins=sum(q>0 for q in w))
    r={k:arm(k) for k in rows[0]['arms']}
    l=r['learn']
    return dict(arms=r,skip=(n-l['reads'])/n,table=(l['reads']-l['wakes'])/n,
                heavy=l['wakes']/n,cpu_save=1-l['cpu']/r['always']['cpu'])
def senses(k):
    q=[x['z'] for x in get(k)['students']]
    return {a:sum(x[a]['hits'] for x in q) for a in ('aligned','silent','shuffled')} | {a:sum(x[a] for x in q) for a in ('n','simple','extract','render')}
def stats():
    c=get(99)['tests'];r={'combined':pool(c),'test_groups':[pool([x for x in c if x['group']==g]) for g in (1,2)],
        'tasks':{t:pool([x for x in c if x['task']==t]) for t in sorted(set(x['task'] for x in c))},
        'sense97':senses(97),'sense99':senses(99),'decision':get(100)['decision']}
    return r
if __name__=='__main__':print(json.dumps(stats(),indent=1,sort_keys=True))
