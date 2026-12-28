"""AVUL 5A. Online tanh network, prospectively checked growth and consolidation.
No task rule, class label beyond observed next bit, or timetable for topology.
Call predict(x) before the event; call update(x, event_bit) only afterwards.
"""
from math import exp
import numpy as np


def _sigmoid(z):
    return 1.0 / (1.0 + exp(-max(-40., min(40., float(z)))))


class Plastic:
    """Inputs on comparable scales, typically [-1,1]. No hidden global state."""
    VERSION = '5A-P1'
    BLOCK = 64

    def __init__(self, n_in, seed, adaptive=True, units=8):
        self.n_in, self.seed, self.adaptive = int(n_in), int(seed), bool(adaptive)
        self.initial = int(units)
        if self.n_in < 1 or self.initial < 1:
            raise ValueError('require positive dimension and units')
        self.rng = np.random.default_rng(self.seed)
        self.w = self.rng.normal(0., 1.0/self.n_in**.5, (self.initial, self.n_in+1))
        self.v = self.rng.normal(0., .15, self.initial)
        self.b = 0.
        self.lo, self.hi = min(2,self.initial), max(32,self.initial)
        self.n = self.grown = self.pruned = self.merged = self.proposed = 0
        self.birth = np.zeros(self.initial, dtype=int)
        self.X = np.zeros((2*self.BLOCK, self.n_in+1))
        self.Y = np.zeros(2*self.BLOCK)
        self.err = np.zeros(2*self.BLOCK)
        self.anchors = []
        self.pending = None
        self.gains = []
        self.last_edit = None

    def _input(self,x):
        x = np.asarray(x, dtype=float)
        if x.shape != (self.n_in,) or not np.isfinite(x).all():
            raise ValueError('expected finite 1D input')
        s = np.empty(self.n_in+1)
        s[:-1], s[-1] = x, 1.
        return s

    def predict(self,x):
        s = self._input(x)
        return _sigmoid(self.b + self.v @ np.tanh(self.w @ s))

    def update(self,x,y):
        if y not in (0,1):
            raise ValueError('binary observation required')
        s, y = self._input(x), float(y)
        h = np.tanh(self.w @ s)
        z = float(self.b + self.v @ h)
        p = _sigmoid(z)
        e = y-p
        i = self.n % len(self.Y)
        self.X[i], self.Y[i], self.err[i] = s, y, e
        if self.pending is not None:
            w,v,b = self.pending
            shadow = _sigmoid(z + v*np.tanh(w@s) + b)
            self.gains.append(float(e**2 - (shadow-y)**2))
        # SGD on binary cross entropy. Only reached task units affect prediction.
        self.w += np.outer(self.v*(1-h*h), s) * (.16*e/(1+.12*(s@s)))
        self.v += (.14*e/(1+.12*(h@h)))*h
        self.b += .10*e
        self.n += 1
        if self.adaptive:
            # Reservoir of old inputs protects formerly useful specializations.
            j = self.n-1 if self.n <= 32 else int(self.rng.integers(self.n))
            if j >= len(self.anchors) and j < 32:
                self.anchors.append(s.copy())
            elif j < 32:
                self.anchors[j] = s.copy()
            if self.n % (2*self.BLOCK) == self.BLOCK:
                self._propose()
            elif self.n % (2*self.BLOCK) == 0:
                if not self._admit():
                    self._compress()
        return p

    def _propose(self):
        # Use residuals saved BEFORE fitting each received outcome in block A.
        # The only candidate subsequently tested on block B is picked here.
        self.pending, self.gains = None, []
        if len(self.v)>=self.hi:
            return
        X,e = self.X[:self.BLOCK], self.err[:self.BLOCK]
        if np.mean(e**2) < .018:
            return
        W = self.rng.normal(0, 1.6/self.n_in**.5, (32, self.n_in+1))
        W[:,-1] = self.rng.uniform(-1,1,len(W))
        H = np.tanh(X @ W.T)
        m = H.mean(0)
        H -= m
        cov = e@H / self.BLOCK
        v = np.clip(3.2*cov/(np.mean(H**2,0)+.05), -1.7,1.7)
        k = int(np.argmax(v*cov))
        if v[k]*cov[k] > .015:
            self.pending = (W[k].copy(),float(v[k]),float(-v[k]*m[k]))
            self.proposed += 1

    def _admit(self):
        if self.pending is None:
            return False
        w,v,b = self.pending
        g = np.asarray(self.gains)
        self.pending, self.gains = None, []
        # A conservative heuristic, NOT a statistical significance test.
        gain = float(g.mean())
        if gain < .003+1.5*g.std()/len(g)**.5 or min(z.mean() for z in np.split(g,2))<=0:
            return False
        self.w = np.vstack((self.w,w))
        self.v = np.append(self.v,v)
        self.birth = np.append(self.birth,self.n)
        self.b += b
        self.grown += 1
        self.last_edit = (self.n,'grow',gain)
        return True

    def _compress(self):
        if len(self.v)<=self.lo:
            return
        S = np.vstack([self.X, *self.anchors])
        H = np.tanh(S @ self.w.T)
        z = H @ self.v + self.b
        p = 1/(1+np.exp(np.clip(-z,-40,40)))
        mature = self.n - self.birth >= 2*self.BLOCK

        def checked(delta):
            new = 1/(1+np.exp(np.clip(-z-delta,-40,40)))
            if np.max(np.abs(new-p))>.015 or np.any((p>=.5)!=(new>=.5)):
                return False
            loss = (new[:len(self.Y)]-self.Y)**2 - (p[:len(self.Y)]-self.Y)**2
            return all(block.mean() <= .0004 for block in np.split(loss,2))

        # Combine two signed lookalike activations by transferring the outgoing edge.
        norm = np.linalg.norm(H,axis=0)
        F = H / np.maximum(norm,1e-10)
        C = F.T @ F
        a,b = np.where(np.triu((np.abs(C)>.985)&mature[:,None]&mature[None,:],1))
        for k in np.argsort(-np.abs(C[a,b])):
            i,j = a[k],b[k]
            if abs(self.v[i])*norm[i] < abs(self.v[j])*norm[j]:
                i,j = j,i
            move = self.v[j]*C[i,j]*norm[j]/max(1e-10,norm[i])
            if abs(move)>2*max(abs(self.v[j]),1e-8):
                continue
            delta = move*H[:,i] - self.v[j]*H[:,j]
            if checked(delta):
                self.v[i] += move
                self._drop(j)
                self.merged += 1
                self.last_edit=(self.n,'merge',float(np.max(abs(delta))))
                return
        for j in np.argsort(np.abs(self.v)*norm):
            if mature[j] and abs(self.v[j])<=.075 and checked(-self.v[j]*H[:,j]):
                score = float(abs(self.v[j]))
                self._drop(j)
                self.pruned += 1
                self.last_edit=(self.n,'prune',score)
                return

    def _drop(self,j):
        self.w = np.delete(self.w,j,axis=0)
        self.v = np.delete(self.v,j)
        self.birth = np.delete(self.birth,j)

    def stats(self):
        return dict(units=len(self.v),grown=self.grown,pruned=self.pruned,
                    merged=self.merged,proposed=self.proposed,steps=self.n,
                    params=int(self.w.size+self.v.size+1),adaptive=self.adaptive,
                    last_edit=None if self.last_edit is None else list(self.last_edit))

    def state(self):
        """Includes in-flight candidate, optimizer state, history and reservoir RNG."""
        return dict(version=self.VERSION, n_in=self.n_in,seed=self.seed,
            adaptive=self.adaptive,initial=self.initial,n=self.n,
            grown=self.grown,pruned=self.pruned,merged=self.merged,
            proposed=self.proposed,b=float(self.b),rng=self.rng.bit_generator.state,
            last_edit=None if self.last_edit is None else list(self.last_edit),
            gains=list(self.gains),anchors=[z.tolist() for z in self.anchors],
            pending=None if self.pending is None else [self.pending[0].tolist(),*self.pending[1:]],
            **{k:getattr(self,k).tolist() for k in ('w','v','birth','X','Y','err')})

    @classmethod
    def restore(cls,d):
        if d['version']!=cls.VERSION:
            raise ValueError('version mismatch')
        m=cls(d['n_in'],d['seed'],adaptive=d['adaptive'],units=d['initial'])
        for k in ('n','grown','pruned','merged','proposed','b','last_edit'):
            setattr(m,k,d[k])
        for k in ('w','v','birth','X','Y','err'):
            setattr(m,k,np.array(d[k],dtype=int if k=='birth' else float))
        m.anchors=[np.array(z,float) for z in d['anchors']]
        m.gains=list(d['gains'])
        m.rng.bit_generator.state=d['rng']
        a=d['pending']
        m.pending=None if a is None else (np.array(a[0],float),a[1],a[2])
        if (m.w.shape!=(len(m.v),m.n_in+1) or
                m.initial+m.grown-m.pruned-m.merged!=len(m.v)):
            raise ValueError('topology discrepancy')
        return m
