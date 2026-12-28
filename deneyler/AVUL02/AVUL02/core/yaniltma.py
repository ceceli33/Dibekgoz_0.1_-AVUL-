"""Simulator only. No phase, target or seed is added to the agent inputs.

T35 uses stream 6471 for returnworld. H.world uses stream 18244 for
never and reverse after decision 5120. All three new worlds reuse the
latter uniform draws, so the two short probes end on the exact never tape.
"""
import numpy as np

N, START, STOP = 8192, 5120, 5152

def make(H, i, seed, kind):
    if kind not in ('flash', 'shortreverse', 'weak'):
        raise ValueError(kind)
    C, V, Y, R = H.world(i, seed, 'returnworld', N)
    rng = np.random.default_rng(np.random.SeedSequence([seed, 18244]))
    a, b = H.pairs[H.h.targetpair(i)]
    v = np.asarray(V)[START:]
    pair = v[:, :, a-3] * v[:, :, b-3]
    base = .5 + .18 * (2*np.asarray(C)[START:, :, 0] - 1)
    gain = np.zeros((N-START, 1))
    if kind == 'weak':
        gain[:] = .12
    else:
        gain[:STOP-START] = .24 if kind == 'flash' else -.24
    prob = base + gain * pair
    Y[START:] = (rng.random(prob.shape) < prob).astype(int).tolist()
    return C, V, Y, R

def check(H):
    for i in (0, 7):
        seed = 126109001 + i
        tapes = [H.world(i, seed, name, N)
                 for name in ('returnworld', 'never', 'reverse')]
        tapes += [make(H, i, seed, name)
                  for name in ('flash', 'shortreverse', 'weak')]
        for tape in tapes:
            assert all(len(x) == N for x in tape)
            for k in (0, 1, 3):
                assert np.array_equal(tape[k], tapes[0][k])
            assert np.array_equal(tape[2][:START], tapes[0][2][:START])
        _, no, rev, flash, short, weak = [np.asarray(t[2]) for t in tapes]
        assert np.array_equal(short[START:STOP], rev[START:STOP])
        for y in (flash, short):
            assert np.array_equal(y[STOP:], no[STOP:])
            assert np.any(y[START:STOP] != no[START:STOP])
        assert np.any(weak[STOP:] != no[STOP:])
        # Shared uniforms imply a weak effect can only change outcomes in
        # the same direction as flash, never in the direction of reverse.
        assert np.all(abs(weak[START:STOP]-no[START:STOP]) <=
                      abs(flash[START:STOP]-no[START:STOP]))
        assert not np.any((rev[START:] != no[START:]) &
                          (weak[START:] != no[START:]))
    return dict(roots=2, prefix=START, pulse=STOP-START,
                shared_draws=True, exact_never_tail=True, weak_strength=.12)

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    import guven as m
    H = m.H
    print(check(H))
