"""Independent T60 causal contract checks.  One held-out root, four replays.
No parameters, contacts, unchosen actions or individual traces are exported.
"""
import json, os, sys
from pathlib import Path
from hashlib import sha256

if not __debug__:
    raise SystemExit('Enable assertions (do not use -O)')
for k in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[k] = '1'
root = Path(__file__).resolve().parents[1]
src = root / 'AVUL_QHM_10_Asama'
sys.path[:0] = [str(root), str(src), str(src / 'avul')]
import hybrid as H
import motor as m
import numpy as np

SEED = 98665001
I = 0
N = 8192
LOST = 3072
RETURN = 5120


def digest():
    paths = sorted((src/'avul'/'T28').glob('accepted*.json.gz'))
    assert len(paths) == 8
    return tuple(sha256(p.read_bytes()).digest() for p in paths)


def guarded(tape, actions):
    # The tape contains only the selected bit. It is unreadable until choose28
    # returns a decision, and cannot be read twice or at another time.
    clock = [0, 0]
    class OneBit:
        __slots__ = ('read',)
        def __init__(self, k, j, bit):
            def read(key):
                assert clock == [k + 1, k], 'outcome read early or more than once'
                assert key == j, 'counterfactual outcome requested'
                clock[1] += 1
                return bit
            self.read = read
        def __getitem__(self, key):
            return self.read(key)
    agent = H.h.Agent
    old = agent.choose28
    own = 'choose28' in vars(agent)
    def decide(self, *args, **kw):
        k = clock[0]
        assert k == clock[1], 'decision without completing last feedback'
        res = old(self, *args, **kw)
        assert int(res[0][0]) == int(actions[k]), 'changed choice on guarded tape'
        clock[0] += 1
        return res
    C,V,Y,R = tape
    bits = [OneBit(k, int(j), Y[k][int(j)]) for k,j in enumerate(actions)]
    restored = []
    restore = agent.restore
    previous = vars(agent).get('restore')
    def reload(cls, snapshot):
        tick = snapshot['s37']['tick']
        if tick:
            assert clock == [tick, tick] and tick < N
            restored.append(int(tick))
        return restore(snapshot)
    agent.restore = classmethod(reload)
    agent.choose28 = decide
    try:
        result = m.run(I, (C,V,bits,R), arm=os.getenv('BRANCH','joint'), cut=True)
    finally:
        if previous is None: del agent.restore
        else: agent.restore = previous
        if own: agent.choose28 = old
        else: del agent.choose28
    assert clock == [N, N]
    assert restored, 'cut=True did not reload a running learner'
    return (*result, restored)


def wake_stats(obj, j):
    # Tick k is written AFTER action k. A wake at 5120 has seen zero returns.
    records = obj['s37']['wakes']
    target = [int(t) for t,k,w,r,*_ in records if k == j and w > 0]
    return dict(all_wakes=len(records),
                early_target=sum(LOST<t<=RETURN for t in target),
                after_target=sum(t>RETURN for t in target),
                after_target_delays=[t-RETURN for t in target if t>RETURN],
                after_any=sum(t>RETURN for t,*_ in records))


def verify():
    start = digest()
    tp = H.world(I, SEED, 'returnworld', N)
    tn = H.world(I, SEED, 'never', N)
    for a,b in zip(tp,tn):
        assert np.array_equal(a[:RETURN], b[:RETURN])
    assert not np.array_equal(tp[2][RETURN:], tn[2][RETURN:])
    _, A, obj = m.run(I, tp, arm=os.getenv('BRANCH','joint'))
    assert A.shape == (N,4) and np.isfinite(A).all()
    assert (A[:,3].reshape(-1,16).sum(1)==1).all()
    assert all(y[int(j)] == bit for (j,bit,*_),y in zip(A,tp[2]))
    _, B, reloaded, ticks = guarded(tp, A[:,0])
    assert np.array_equal(A,B) and obj == reloaded, 'replay / restart drift'
    _, M, mirrored = m.run(I, tp, arm=os.getenv('BRANCH','joint'), mirror=True)
    assert np.array_equal(A,M), 'left/right sensitivity after remapping'
    assert obj['s37']['wakes'] == mirrored['s37']['wakes']
    _, Z, absent = m.run(I, tn, arm=os.getenv('BRANCH','joint'))
    assert np.array_equal(A[:RETURN],Z[:RETURN]), 'future observations leaked'
    assert [e for e in obj['s37']['wakes'] if e[0]<=RETURN] == [
           e for e in absent['s37']['wakes'] if e[0]<=RETURN]
    assert start == digest(), 'T28 checkpoint changed'
    j = H.h.targetpair(I)
    return dict(seed=SEED, student=8701+I, decisions_per_trace=N,
                guarded_single_outcomes=N, restored_trace_exact=True,
                restored_state_exact=True, restart_ticks=ticks, mirror_exact=True,
                exploration_flips=int(A[:,3].sum()), common_prefix=RETURN,
                eight_t28_unchanged=True, returnworld=wake_stats(obj,j),
                never=wake_stats(absent,j), never_false_activations=sum(
                  t>LOST for t,*_ in absent['s37']['wakes']),
                scope='Single-root integrity test. False wakes are reported, not filtered.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('python3 -B red60/test.py NEW_OUTPUT.json')
    out = Path(sys.argv[1])
    if out.exists(): raise FileExistsError(out.name)
    data = verify()
    with out.open('x', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')
    print(json.dumps(data, ensure_ascii=False))
