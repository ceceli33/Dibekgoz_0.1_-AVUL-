"""AVUL 0.3. İlk adayın doğruluğunu ve bağımsız ek ölçümün değerini öğren."""
import numpy as np


def _softmax(z):
    """İki sınıflama başlığı, her biri bağımsız üç sınıf."""
    a = z.reshape(len(z), 2, 3)
    e = np.exp(a - a.max(axis=2, keepdims=True))
    return e / e.sum(axis=2, keepdims=True)


def _inputs(X):
    a = np.asarray(X, dtype=np.float64)
    if a.ndim != 2 or a.shape[1] != 12 or not np.isfinite(a).all():
        raise ValueError('X sonlu N × 12 olmalı')
    return a


class Gate:
    """12 ölçüden 16 tanh birimi ve iki üçlü sınıflama başlığına."""
    shapes = {'mu': (12,), 'sd': (12,), 'W': (12, 16), 'b': (16,),
              'V': (16, 6), 'c': (6,)}
    version = 'AVUL03-gate-1'

    def __init__(self, seed=1):
        self.seed = int(seed)
        self.n = 0

    def fit(self, X, y, gain):
        """Her çağrıda ağı yeniden eğitir. Sorgu veya sınama etiketi kullanılmaz."""
        X = _inputs(X)
        y, gain = np.asarray(y), np.asarray(gain)
        N = len(X)
        if (not N or y.shape != (N,) or gain.shape != (N,)
                or not np.isin(y, [0, 1, 2]).all() or not np.isin(gain, [-1, 0, 1]).all()):
            raise ValueError('Her eğitim satırı için bir durum ve bir kazanç gerekir.')
        rng = np.random.default_rng(self.seed)
        self.mu = X.mean(axis=0)
        sd = X.std(axis=0)
        self.sd = np.where(sd > 1.e-8, sd, 1.)
        x = self._scale(X)
        goal = np.stack([y, gain + 1], axis=1).astype(np.int64)
        w = rng.normal(0, np.sqrt(2 / 28), self.shapes['W'])
        b = np.zeros(16)
        v = rng.normal(0, np.sqrt(2 / 22), self.shapes['V'])
        # Her başlıktaki sınıf önselini yalnızca eğitim grubundan al.
        counts = np.stack([np.bincount(g, minlength=3) for g in goal.T])
        c = np.log((counts + 1.) / (N + 3.)).ravel()
        params = (w, b, v, c)
        m = [np.zeros_like(a) for a in params]
        q = [np.zeros_like(a) for a in params]
        t = 0
        for _ in range(32):
            order = rng.permutation(N)
            for off in range(0, N, 96):
                ind = order[off:off + 96]
                batch = x[ind]
                h = np.tanh(batch @ w + b)
                e = _softmax(h @ v + c)
                e[np.arange(len(ind))[:, None], np.arange(2), goal[ind]] -= 1.
                # Eşit ağırlıklı iki çapraz entropi kaybı.
                dz = e.reshape(len(ind), 6) / (2 * len(ind))
                dh = (dz @ v.T) * (1 - h * h)
                grads = (batch.T @ dh + 1.e-5 * w, dh.sum(axis=0),
                         h.T @ dz + 1.e-5 * v, dz.sum(axis=0))
                t += 1
                for j, (p, g) in enumerate(zip(params, grads)):
                    m[j] = .9 * m[j] + .1 * g
                    q[j] = .999 * q[j] + .001 * g * g
                    p -= .009 * (m[j] / (1 - .9 ** t)) / (np.sqrt(q[j] / (1 - .999 ** t)) + 1.e-8)
        self.W, self.b, self.V, self.c = params
        self.n = N
        return self

    def _scale(self, X):
        return np.clip((X - self.mu) / self.sd, -6, 6)

    def scores(self, X):
        """p[:,0:3] doğru, yanlış adres, yeni. g ek ölçümle beklenen net isabet."""
        if not self.n:
            raise RuntimeError('Önce eğitim veya kayıtlı durumu yükleme gerekir.')
        h = np.tanh(self._scale(_inputs(X)) @ self.W + self.b)
        p = _softmax(h @ self.V + self.c)
        return p[:, 0], p[:, 1, 2] - p[:, 1, 0]

    def state(self):
        if not self.n:
            raise RuntimeError('Eğitim tamamlanmadı.')
        return dict(version=self.version, seed=self.seed, n=self.n,
                    **{k: getattr(self, k).tolist() for k in self.shapes})

    @classmethod
    def restore(cls, state):
        if state.get('version') != cls.version or int(state['n']) <= 0:
            raise ValueError('Uyumsuz denetim kaydı')
        gate = cls(state['seed'])
        for k, shape in cls.shapes.items():
            a = np.array(state[k], dtype=np.float64, order='C', copy=True)
            if (a.shape != shape or not np.isfinite(a).all()
                    or (k == 'sd' and np.any(a <= 0))):
                raise ValueError('Hatalı denetim kaydı ' + k)
            setattr(gate, k, a)
        gate.n = int(state['n'])
        return gate
