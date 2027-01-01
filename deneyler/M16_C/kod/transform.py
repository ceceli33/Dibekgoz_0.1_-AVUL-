"""Two-block, pre-norm Transformer regressor. Only dependency is NumPy.

Input is already scaled by the caller. There are no position embeddings,
masks, example-specific operations, or persistent per-observation state.
Attention runs over every token, including the final query. The scalar
output is an unconstrained affine readout of the query's representation.
"""
import numpy as np

WIDTH, HEADS, FFN, DEPTH = 32, 2, 64, 2
HD = WIDTH // HEADS
SCALE = HD ** -0.5
EPS = 1e-5


def init(seed: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    p = {}

    def linear(name, a, b, gain=1.0):
        r = gain * (6.0 / (a + b)) ** 0.5
        p[name + ".w"] = rng.uniform(-r, r, (a, b)).astype(np.float32)
        p[name + ".b"] = np.zeros(b, np.float32)

    def norm(name):
        p[name + ".g"] = np.ones(WIDTH, np.float32)
        p[name + ".b"] = np.zeros(WIDTH, np.float32)

    linear("in", 5, WIDTH)
    # A shared offset keeps a zero-valued query away from the singular
    # zero-variance input of the first normalization layer.
    p["in.b"][:] = rng.uniform(-0.2, 0.2, WIDTH)
    for i in range(DEPTH):
        key = str(i) + "."
        norm(key + "n1")
        linear(key + "qkv", WIDTH, 3 * WIDTH, 2 ** 0.5)
        linear(key + "out", WIDTH, WIDTH, 0.5)
        norm(key + "n2")
        linear(key + "up", WIDTH, FFN)
        linear(key + "down", FFN, WIDTH, 0.5)
    norm("last")
    linear("head", WIDTH, 1, 0.25)
    return p


def _aff(p, name, x):
    z = x @ p[name + ".w"]
    z += p[name + ".b"]
    return z


def _d_aff(p, g, name, x, dz):
    g[name + ".w"] = x.T @ dz
    g[name + ".b"] = dz.sum(axis=0)
    return dz @ p[name + ".w"].T


def _ln(p, name, x):
    t = x - x.mean(axis=1, keepdims=True)
    inv = 1.0 / np.sqrt((t * t).mean(axis=1, keepdims=True) + EPS)
    t *= inv
    z = t * p[name + ".g"] + p[name + ".b"]
    return z, (t, inv)


def _d_ln(p, g, name, state, dz):
    t, inv = state
    g[name + ".g"] = (dz * t).sum(axis=0)
    g[name + ".b"] = dz.sum(axis=0)
    u = dz * p[name + ".g"]
    return inv * (u - u.mean(axis=1, keepdims=True) -
                  t * (u * t).mean(axis=1, keepdims=True))


def forward(p, x, train=False):
    if x.ndim != 3 or x.shape[1:] != (9, 5):
        raise ValueError("expected shape (batch, 9, 5)")
    batch, length, _ = x.shape
    flat = x.reshape(batch * length, 5)
    h = _aff(p, "in", flat)
    states = []
    for i in range(DEPTH):
        key = str(i) + "."
        a, n1 = _ln(p, key + "n1", h)
        qkv = _aff(p, key + "qkv", a)
        q, k, v = qkv.reshape(batch, length, 3, HEADS, HD).transpose(2, 0, 3, 1, 4)
        att = q @ k.swapaxes(-1, -2)
        att *= SCALE
        att -= att.max(axis=-1, keepdims=True)
        np.exp(att, out=att)
        att /= att.sum(axis=-1, keepdims=True)
        mix = (att @ v).transpose(0, 2, 1, 3).reshape(-1, WIDTH)
        h += _aff(p, key + "out", mix)
        b, n2 = _ln(p, key + "n2", h)
        z = _aff(p, key + "up", b)
        # Smooth GELU approximation z * sigmoid(1.702 z).
        t = np.tanh(0.851 * z)
        active = (0.5 * z) * (1.0 + t)
        h += _aff(p, key + "down", active)
        if train:
            states.append((a, n1, q, k, v, att, mix, b, n2, z, t, active))
    last, n3 = _ln(p, "last", h[length - 1::length])
    y = _aff(p, "head", last)
    return y, (flat, states, last, n3, length) if train else None


def backward(p, cache, dy):
    """dy is the caller's (batch, 1) loss derivative, including any reduction."""
    flat, states, last, n3, length = cache
    batch = last.shape[0]
    dy = np.asarray(dy, dtype=last.dtype).reshape(batch, 1)
    g = {}
    dlast = _d_aff(p, g, "head", last, dy)
    dh = np.zeros((batch * length, WIDTH), dtype=last.dtype)
    dh[length - 1::length] = _d_ln(p, g, "last", n3, dlast)
    for i in reversed(range(DEPTH)):
        key = str(i) + "."
        a, n1, q, k, v, att, mix, b, n2, z, t, active = states[i]
        dz = _d_aff(p, g, key + "down", active, dh)
        dz *= 0.5 * (1.0 + t) + 0.4255 * z * (1.0 - t * t)
        db = _d_aff(p, g, key + "up", b, dz)
        dh += _d_ln(p, g, key + "n2", n2, db)
        dmix = _d_aff(p, g, key + "out", mix, dh)
        dmix = dmix.reshape(batch, length, HEADS, HD).transpose(0, 2, 1, 3)
        dv = att.swapaxes(-1, -2) @ dmix
        dscore = dmix @ v.swapaxes(-1, -2)
        dscore -= (dscore * att).sum(axis=-1, keepdims=True)
        dscore *= att
        dscore *= SCALE
        dq = dscore @ k
        dk = dscore.swapaxes(-1, -2) @ q
        dqkv = np.stack([dq, dk, dv], axis=1).transpose(0, 3, 1, 2, 4)
        da = _d_aff(p, g, key + "qkv", a, dqkv.reshape(-1, 3 * WIDTH))
        dh += _d_ln(p, g, key + "n1", n1, da)
    g["in.w"] = flat.T @ dh
    g["in.b"] = dh.sum(axis=0)
    return g
