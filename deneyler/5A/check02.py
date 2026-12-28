"""Verify persisted T02 trajectories from the T01 parents on CPU."""
import t02 as x
from concurrent.futures import ProcessPoolExecutor
import sys
def one(args):
    i,full=args
    seed=x.SEEDS[i]
    r=x.json.loads((x.P/'results.json').read_text())
    a=r['rows'][i]
    bank=x.read_state(x.P/f'bank{seed}.json.gz')
    lead=x.read_state(x.P/f'accepted{seed}.json.gz')
    orig=x.read_state(x.BASE/'T01'/f'accepted{seed}.json.gz')
    assert a['seed']==seed and bank['parent']['base']==orig
    assert lead==bank['grow' if r['accepted'] else 'parent']
    assert x.Ring.restore(lead).state()==lead
    keys=x.ARMS02 if full else ('grow',)
    for k in keys:
        pk=a['arms'][k]
        d,h=x.train(i,k,True) if k in x.TRAIN else (x.Ring(i,k).state(),None)
        assert d==bank[k] and pk['trace']==h and pk['edits']==d['edits']
        assert d['base']['baby']['model']==orig['baby']['model']
        assert pk['bytes']==len(x.dumps(d).encode()) and pk['nodes']==len(d['nodes'])
        assert x.evaluate(d,i)==pk['test']
    return len(keys)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('No -O')
    r=x.json.loads((x.P/'results.json').read_text())
    assert x.prev.sha(x.CORE)==x.CORE_SHA
    assert r['plan']==x.PLAN==x.prev.sha(x.P/'PLAN.md')
    assert r['code']==x.prev.sha(x.BASE/'t02.py') and r['sensor']==x.prev.sha(x.BASE/'sensor02.py')
    # Public replay validates the locally regenerated parent instead of a private archive.
    parent = x.json.loads((x.BASE/'T01/results.json').read_text())
    assert parent['plan']==x.prev.sha(x.BASE/'T01/PLAN.md')
    assert parent['source']==x.prev.sha(x.BASE/'t01.py')
    assert all(x.dumps(r[k])==x.dumps(v) for k,v in x.decision(r['rows']).items())
    with ProcessPoolExecutor(4) as pool:n=sum(pool.map(one,[(i,'--full' in sys.argv) for i in range(8)]))
    print(dict(verified_arms=n,test_episodes=n*112,old_episodes=n*3,accepted=r['accepted']))
