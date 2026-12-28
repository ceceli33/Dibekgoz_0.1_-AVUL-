"""Verify T01 without touching saved models. --full also repeats training and every control."""
import t01 as x
import sys
def verify(full=False):
    if not __debug__:raise RuntimeError('No -O')
    p=x.P
    results=x.json.loads((p/'results.json').read_text())
    assert x.sha(x.CORE)==x.CORE_SHA
    assert results['plan']==x.sha(p/'PLAN.md') and results['source']==x.sha(x.BASE/'t01.py')
    views=x.json.loads((x.BASE/'T00/results.json').read_text())['views']
    assert x.np.allclose(views,x.compute_views(),atol=2e-5)
    report=x.decide(results['records'])
    assert all(x.dumps(v)==x.dumps(results[k]) for k,v in report.items())
    count=trained=0
    for i,seed in enumerate(x.SEEDS):
        row=results['records'][i]
        parent=x.BASE/'T00'/f'seed{seed}.json.gz'
        assert row['parent']==x.sha(parent)
        archive=x.read_state(parent)
        bank=x.read_state(p/f'bank{seed}.json.gz')
        assert x.read_state(p/f'accepted{seed}.json.gz')==bank['sym' if results['accept'] else 'parent']
        for k in x.METHODS if full else ['sym']:
            r=row['arms'][k]
            b,v=x.prepare(archive,seed,k,views)
            if k in x.TRAIN:
                rec,ch,trace=x.training(b,v,k,620101+i,True)
                assert trace==r['trace'] and ch==r['edits']
                trained+=1
            else: rec=x.snapshot(b,v,k)
            assert rec==bank[k]
            assert x.evaluate(bank[k],i)==r['measure']
            count+=36
    return dict(retrained=trained,episodes=count,checkpoints=True,accepted=results['accept'])
if __name__=='__main__':print(x.dumps(verify('--full' in sys.argv)))
