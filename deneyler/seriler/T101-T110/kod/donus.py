"""T106–T107. Compare reversible local associations on the same observed pairs."""
from collections import deque
from copy import deepcopy
from operator import index
from uyku.links import Links

class _Table:
    """Same evidence and commit policy as local, integer targets instead of networks."""
    def __init__(self, n):
        self.active = [-1] * n
        self.asleep = [-1] * n
        self.temporary = [False] * n
        self.recent = [deque(maxlen=8) for _ in range(n)]
        self.count = dict.fromkeys(('writes','updates','wakes','previews','sleeps'),0)

    def observe(self, a, v):
        q = self.recent[a]
        q.append(v)
        current = self.active[a]
        self.temporary[a] = False
        if current == v:
            return
        found = self.asleep[a] == v
        if q.count(v) < (3 if current == -1 else 6):
            self.temporary[a] = found
            self.count['previews'] += int(found)
            return
        self.count['wakes' if found else 'writes'] += 1
        self.count['sleeps'] += int(current != -1)
        self.active[a],self.asleep[a] = v,current
        q.clear()

    def predict(self, a):
        return self.asleep[a] if self.temporary[a] else self.active[a]

    def stable(self, a):
        return self.active[a]


def _pairs(streams):
    result = {}
    for w in ('A','B'):
        pairs = [(index(a),index(v)) for a,v in streams[w]]
        if len(pairs)!=32 or any(set(x)!=set(range(32)) for x in zip(*pairs)):
            raise ValueError('Each world must consist of 32 unique address pairs')
        result[w] = {'a':dict(pairs),'v':{v:a for a,v in pairs}}
    diff = {k:[a for a,v in result['A'][k].items() if result['B'][k][a]!=v]
            for k in ('a','v')}
    if any(len(keys)!=16 for keys in diff.values()):
        raise ValueError('Exactly half of each address map must change')
    return result,diff


def _feed(maps, observations, times):
    for _ in range(times):
        for a,v in observations['a'].items():
            maps['a'].observe(a,v)
            maps['v'].observe(v,a)


def _hits(maps, targets, keys, stable=False):
    return sum((maps[k].stable(a) if stable else maps[k].predict(a))==targets[k][a]
               for k in ('a','v') for a in keys[k])


def _start(links, mode):
    return {k:(_Table(m.n) if mode=='table' else Links(m.seed,m.n,mode))
            for k,m in links.items()}


def _counts(maps):
    return {key:sum(m.count[key] for m in maps.values())
            for key in ('updates','writes','sleeps','wakes','previews')}


def _measure(maps, test, diff):
    initial = _counts(maps)
    row = {}
    prev = 0
    for step in (0,1,6,12):
        _feed(maps,test,step-prev)
        row['hit'+str(step)] = _hits(maps,test,diff)
        row['stable'+str(step)] = _hits(maps,test,diff,True)
        row['all'+str(step)] = _hits(maps,test,test)
        prev = step
    row.update({name:value-initial[name] for name,value in _counts(maps).items()})
    return row


def _lure(maps, truth, distraction, diff, steps):
    # These forks never write to the actual student.
    probe = deepcopy(maps)
    _feed(probe,distraction,steps)
    n = sum(map(len,diff.values()))
    row = dict(wrong=n-_hits(probe,truth,diff),committed=n-_hits(probe,truth,diff,True))
    _feed(probe,truth,1)
    row['wrong_after_clean'] = n-_hits(probe,truth,diff)
    row['committed_after_clean'] = n-_hits(probe,truth,diff,True)
    return row


def change(phase, i, links, streams):
    """Advance only the supplied local learner, with no task labels passed to it."""
    if phase not in (106,107) or set(links)!=set(('a','v')):
        raise ValueError('T106 and T107 require the two directions a and v')
    if any(m.mode!='local' or m.n!=32 for m in links.values()):
        raise ValueError('Expected local, 32-address maps')
    worlds,diff = _pairs(streams)
    A,B = worlds['A'],worlds['B']
    out = {'i':int(i),'phase':phase,'changed':32,'all':64}
    ref = _start(links,'local')
    _feed(ref,A,12)
    out['entry_A_weights'] = all(
        (links[k].dormant[a] if phase==107 and a in diff[k] else links[k].active[a])
        == ref[k].active[a] for k in ('a','v') for a in A[k])
    for mode in ('table','immediate','noarchive','local'):
        if mode=='local':
            maps=links
        else:
            maps=_start(links,mode)
            _feed(maps,A,12)
            if phase==107:
                _feed(maps,B,12)
        probe = {}
        if phase==106:
            probe['lure3']=_lure(maps,A,B,diff,3)
        else:
            for t in (1,6):
                probe['lure'+str(t)]=_lure(maps,B,A,diff,t)
        out[mode]=dict(_measure(maps,B if phase==106 else A,diff),**probe)
    if phase==106:
        out['false3']=out['local']['lure3']['committed']
        out['immediate_false3']=out['immediate']['lure3']['committed']
        out['stored_A']=all(links[k].dormant[a]==ref[k].active[a]
                            for k in ('a','v') for a in diff[k])
    else:
        out['restored']=bool(out['entry_A_weights'] and
            all(links[k].active==ref[k].active for k in ('a','v')) and
            out['local']['wakes']==out['changed'] and out['local']['updates']==0)
    return out


if __name__=='__main__':
    import random,json
    for seed in range(8):
        rng=random.Random(541100+seed)
        targets=list(range(32))
        rng.shuffle(targets)
        alt=targets[:]
        move=rng.sample(range(32),16)
        for src,dst in zip(move,move[1:]+move[:1]):
            alt[dst]=targets[src]
        streams={'A':list(enumerate(targets)),'B':list(enumerate(alt))}
        rng.shuffle(streams['A'])
        rng.shuffle(streams['B'])
        links={k:Links(seed*2+j) for j,k in enumerate(('a','v'))}
        worlds,diff=_pairs(streams)
        _feed(links,worlds['A'],12)
        b=change(106,seed,links,streams)
        assert b['stored_A'] and b['false3']==0 and b['immediate_false3']==32
        assert b['local']==b['table'] | {'updates':192}
        links={k:Links.restore(json.loads(json.dumps(m.state()))) for k,m in links.items()}
        a=change(107,seed,links,streams)
        assert a['restored'] and a['table']==a['local']
        assert a['local']['hit0']==0 and a['local']['hit1']==32 and a['local']['stable1']==0
        assert a['noarchive']['hit1']==0 and a['noarchive']['hit6']==32
        assert a['local']['lure1']['wrong']==32 and a['local']['lure1']['committed']==0
        assert a['local']['lure6']['committed']==32
        assert a['local']['all12']==64 and a['local']['wakes']==32
        json.dumps((a,b),allow_nan=False)
    print('T106 / T107. Sekiz başlangıçta 16 değişen çift, iki yön ve üç kontrol doğrulandı.')
