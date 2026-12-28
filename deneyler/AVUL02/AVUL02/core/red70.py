"""Independent T70 causal contract checks.  One audit root, four replays.
No parameters, contacts, unchosen actions or individual traces are exported.
"""
import json, os, sys
from pathlib import Path
from hashlib import sha256

if not __debug__:
    raise SystemExit('Enable assertions (do not use -O)')
for k in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[k] = '1'
from guven import H, run
import numpy as np
from copy import deepcopy

SEED = 126111001
I = 0
N = 8192
LOST = 3072
RETURN = 5120


def digest():
    paths = sorted((H.t.BASE/'T28').glob('accepted*.json.gz'))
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
    class Stream:
        # Reject lookahead for features, exploration and feedback alike.
        def __init__(self, seq):
            self.seq = seq
        def __len__(self):
            return len(self.seq)
        def __iter__(self):
            for at, row in enumerate(self.seq):
                assert clock == [at, at], 'read ahead of last observed outcome'
                yield row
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
        result = run(I, tuple(map(Stream,(C,V,bits,R))), arm='trust', cut=True)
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


def prefix_check(tape):
    # Capture the entire s37 path at the common boundary, before worlds diverge.
    cls = H.h.Agent
    previous = cls.update37
    own = 'update37' in vars(cls)
    boundary = []
    def hook(self, *args, **kw):
        result = previous(self, *args, **kw)
        if self.s37['tick'] == RETURN:
            boundary.append(deepcopy(self.s37))
        return result
    cls.update37 = hook
    try:
        result = run(I, tape, arm='trust')
    finally:
        if own: cls.update37 = previous
        else: del cls.update37
    assert len(boundary)==1
    return (*result, boundary[0])


def verify():
    H.t.lockcheck()
    start = digest()
    tp = H.world(I, SEED, 'returnworld', N)
    tn = H.world(I, SEED, 'never', N)
    for a,b in zip(tp,tn):
        assert np.array_equal(a[:RETURN], b[:RETURN])
    assert not np.array_equal(tp[2][RETURN:], tn[2][RETURN:])
    _, A, obj, boundary = prefix_check(tp)
    assert A.shape == (N,4) and np.isfinite(A).all()
    assert (A[:,3].reshape(-1,16).sum(1)==1).all()
    assert all(y[int(j)] == bit for (j,bit,*_),y in zip(A,tp[2]))
    _, B, reloaded, ticks = guarded(tp, A[:,0])
    assert np.array_equal(A,B) and obj == reloaded, 'replay / restart drift'
    _, M, mirrored = run(I, tp, arm='trust', mirror=True)
    assert np.array_equal(A,M), 'left/right sensitivity after remapping'
    assert obj['s37']['wakes'] == mirrored['s37']['wakes']
    _, Z, absent, alternate = prefix_check(tn)
    assert boundary == alternate, 's37 state drift before divergence'
    assert np.array_equal(A[:RETURN],Z[:RETURN]), 'future observations leaked'
    assert [e for e in obj['s37']['wakes'] if e[0]<=RETURN] == [
           e for e in absent['s37']['wakes'] if e[0]<=RETURN]
    H.t.lockcheck()
    assert start == digest(), 'T28 checkpoint changed'
    j = H.h.targetpair(I)
    return dict(seed=SEED, student=8701+I, decisions_per_trace=N,
                guarded_single_outcomes=N, streamed_inputs=True, common_s37_exact=True, restored_trace_exact=True,
                restored_state_exact=True, restart_ticks=ticks, mirror_exact=True,
                exploration_flips=int(A[:,3].sum()), common_prefix=RETURN,
                eight_t28_unchanged=True, returnworld=wake_stats(obj,j),
                never=wake_stats(absent,j), never_false_activations=sum(
                  t>LOST for t,*_ in absent['s37']['wakes']),
                scope='Single-root integrity test. False wakes are reported, not filtered.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('python3 -B red70.py NEW_OUTPUT.json')
    out = Path(sys.argv[1])
    if out.exists(): raise FileExistsError(out.name)
    data = verify()
    with out.open('x', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')
    print(json.dumps(data, ensure_ascii=False))
