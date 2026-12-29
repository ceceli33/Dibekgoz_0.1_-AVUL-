"""Local auditory-to-visual associations. No knowledge of identities or phase boundaries.

The sensory encoder supplies *addresses*. A per-address tanh regressor learns
a signed bit pattern for the visual address. A change detector gates writing.
See ../SONUC.md for the limits of this intentionally small, routed model.
"""
import json
import math
import random
from copy import deepcopy
from operator import index

_H = 3
_STEPS = 6
_MODES = ('local', 'immediate', 'noarchive')
_NAMES = ('observed', 'updates', 'writes', 'sleeps', 'wakes',
          'previews', 'evictions', 'swaps')
_VERSION = 1


class Links:
    """One active expert and at most one dormant expert per sound address.

    Calling predict() or stable() does not update any state.
    Call observe() *after* prediction, with a genuinely observed pair only.
    """
    def __init__(self, seed=1, n=32, mode='local'):
        self.seed, self.n = index(seed), index(n)
        if mode not in _MODES or not 2 <= self.n <= 256:
            raise ValueError('invalid mode or address count')
        self.mode = mode
        self.bits = (self.n - 1).bit_length()
        self.signs = tuple(tuple(1. if a >> b & 1 else -1.
                                 for b in range(self.bits)) for a in range(self.n))
        self.active = [None] * self.n
        self.dormant = [None] * self.n
        self.recent = [[] for _ in range(self.n)]
        self.preview = [False] * self.n
        self.count = dict.fromkeys(_NAMES, 0)

    def _addr(self, i):
        i = index(i)
        if not 0 <= i < self.n:
            raise ValueError('invalid sensory address')
        return i

    def _forward(self, w, a):
        x = self.signs[a]
        u, b, z = w
        h = [math.tanh(t + sum(v * q for v, q in zip(row, x)))
             for row, t in zip(u, b)]
        y = [row[0]*h[0] + row[1]*h[1] + row[2]*h[2] for row in z]
        return h, y

    def _decode(self, w, a):
        if w is None:
            return -1
        _, y = self._forward(w, a)
        k = sum((v > 0) << j for j, v in enumerate(y))
        if k >= self.n or any(v == 0 for v in y):
            return -1
        return k

    def _learn(self, a, v):
        # The initialization is independent of the visual label and route order.
        r = random.Random(self.seed * 257 + a)
        u = [[r.uniform(-.07, .07) for _ in range(self.bits)] for _ in range(_H)]
        b = [r.uniform(.5, .8) for _ in range(_H)]
        z = [[r.uniform(-.10, .10) for _ in range(_H)] for _ in range(self.bits)]
        w = [u, b, z]
        target, x = self.signs[v], self.signs[a]
        # SGD on 0.5 * sum_j (y_j - target_j)^2, updating both layers.
        for _ in range(_STEPS):
            h, y = self._forward(w, a)
            err = [p - t for p, t in zip(y, target)]
            for k in range(_H):
                dh = (1.-h[k]**2) * sum(e*row[k] for row, e in zip(z, err))
                b[k] -= .06 * dh
                for j, xj in enumerate(x):
                    u[k][j] -= .06 * dh * xj
            for row, e in zip(z, err):
                for k in range(_H):
                    row[k] -= .20 * e * h[k]
        self.count['updates'] += _STEPS
        self.count['writes'] += 1
        return w

    def stable(self, a):
        """Committed network only. This is also the no-preview control."""
        a = self._addr(a)
        return self._decode(self.active[a], a)

    def predict(self, a):
        a = self._addr(a)
        return self._decode((self.dormant if self.preview[a] else self.active)[a], a)

    def observe(self, a, v):
        """Observe one external pair. The vote window is local to the key."""
        a, v = self._addr(a), self._addr(v)
        c = self.count
        c['observed'] += 1
        r = self.recent[a]
        r.append(v)
        if len(r) > 8:
            del r[0]
        self.preview[a] = False
        current = self.active[a]
        if current is not None and self._decode(current, a) == v:
            return
        old = self.dormant[a]
        known = old is not None and self._decode(old, a) == v
        need = 1 if self.mode == 'immediate' else (3 if current is None else 6)
        if r.count(v) < need:
            # Non-destructive short-term switch, cancelled on the next
            # incompatible observation of that key. No physical swap yet.
            if known:
                self.preview[a] = True
                c['previews'] += 1
            return
        if known:
            self.active[a] = old
            c['wakes'] += 1
        else:
            self.active[a] = self._learn(a, v)
            if old is not None:
                c['evictions'] += 1
        if current is not None:
            c['swaps'] += 1
            if self.mode != 'noarchive':
                self.dormant[a] = current
                c['sleeps'] += 1
        # Evidence cannot be used for another permanent write.
        r.clear()

    def state(self):
        return deepcopy(dict(version=_VERSION, seed=self.seed, n=self.n, mode=self.mode,
                             active=self.active, dormant=self.dormant, recent=self.recent,
                             preview=self.preview, count=self.count))

    @classmethod
    def restore(cls, state):
        if state['version'] != _VERSION:
            raise ValueError('bad links version')
        m = cls(state['seed'], state['n'], state['mode'])
        for k in ('active', 'dormant', 'recent', 'preview'):
            if len(state[k]) != m.n:
                raise ValueError('bad links length')
            setattr(m, k, deepcopy(state[k]))
        if set(state['count']) != set(_NAMES) or any(
                type(v) is not int or v < 0 for v in state['count'].values()):
            raise ValueError('bad links counters')
        m.count = deepcopy(state['count'])
        for a in range(m.n):
            if (len(m.recent[a]) > 8 or any(type(v) is not int or not 0 <= v < m.n
                                             for v in m.recent[a])):
                raise ValueError('bad votes')
            if (type(m.preview[a]) is not bool or
                    (m.preview[a] and m.dormant[a] is None) or
                    (m.dormant[a] is not None and
                     (m.mode == 'noarchive' or m.active[a] is None))):
                raise ValueError('bad archive')
            for w in (m.active[a], m.dormant[a]):
                if w is None:
                    continue
                u, b, z = w
                if (len(u) != _H or len(b) != _H or len(z) != m.bits or
                        any(len(row) != m.bits for row in u) or
                        any(len(row) != _H for row in z) or
                        not all(math.isfinite(t) for row in [*u, b, *z] for t in row)):
                    raise ValueError('bad network parameters')
        return m

    def stats(self):
        active = sum(w is not None for w in self.active)
        asleep = sum(w is not None for w in self.dormant)
        size = len(json.dumps(self.state(), separators=(',', ':'), allow_nan=False).encode())
        num = (active + asleep) * _H * (2*self.bits + 1)
        return dict(self.count, open=active, asleep=asleep, previewing=sum(self.preview),
                    weight_bytes=num*8, parameters=num, bytes=size)
