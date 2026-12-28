"""T02 sensor. Run OPENBLAS_NUM_THREADS=1 python sensor02.py > T02/sensor.json"""
from pathlib import Path
from types import MappingProxyType
import json, hashlib
import numpy as np
from core import FrozenCore, CORE_SHA, _unit, _freeze

WEIGHT_PATH = Path(__file__).with_name("son.npz")


def _random_copy(base, seed):
    """Gaussian surrogate, per-array RMS matched. Never mutates base."""
    rng = np.random.default_rng(seed)
    def draw(a):
        v = rng.normal(size=a.shape)
        rms = np.mean(v*v)**.5
        return _freeze(np.asarray(v*(np.mean(a.astype(float)**2)**.5 / rms), np.float32))
    s = FrozenCore.__new__(FrozenCore)
    s.par = MappingProxyType({k: draw(base.par[k]) for k in sorted(base.par)})
    s.param_count = sum(a.size for a in s.par.values())
    s.u,s.g,s.iz = (draw(a) for a in (base.u,base.g,base.iz))
    # Historical record formats are identical, but the key-value pairing is destroyed.
    s.memory = base.memory
    s.keys = _freeze(_unit(s._body(s.memory["obs"]) @ s.par["anahtar"]))
    s.values = _freeze(base.values[rng.permutation(len(base.values))])
    return s


def _observations():
    # One patch per source. No agent trajectories or outcome labels.
    x = np.zeros((36,1345),dtype=np.float32)
    grid = x[:,:1323].reshape(-1,7,9,21)
    grid[...,2] = 1
    ix = np.arange(len(x))
    side = ix % 2
    cue = ix//2 % 2
    col = 3+2*side
    grid[ix,3,col,2] = 0
    grid[ix,3,col,4-cue] = 1 # rock=4, water=3
    x[:,1335:1339] = [.9,.9,0,.9]
    x[:,1337] = (ix//4)/10
    x[ix,1339+side] = 1
    x[:,1343] = 1
    return x


def _encode(c, x):
    o = c.forward(x)
    logits = o["logits"].astype(float)
    gap = logits[:,5]-np.max(np.delete(logits,5,axis=1),axis=1)
    return np.column_stack([np.tanh(gap/6), np.tanh(o["value"].astype(float)/8),
                            np.tanh(o["risk"].astype(float)/3)]).reshape(9,2,2,4).mean(axis=2)


def make(seed, random=False):
    """[water before action, cue, channel]. 18 fixed calibration states, no outcome."""
    base = FrozenCore(WEIGHT_PATH)
    s = _random_copy(base, seed) if random else base
    features = _encode(s,_observations())
    lo = features.min(axis=(0,1))
    span = features.max(axis=(0,1))-lo
    norm = np.where(span>1e-9, 2*(features-lo)/np.maximum(span,1e-9)-1, 0.)
    if norm.shape != (9,2,4) or not np.isfinite(norm).all():
        raise ValueError("sensor shape")
    return norm


def audit():
    fixed = FrozenCore(WEIGHT_PATH)
    x = _observations()
    grid = x[:,:1323].reshape(9,2,2,7,9,21)
    assert np.array_equal(grid[:,:,0],grid[:,:,1,: ,::-1])
    records = []
    for seed in range(820301,820309):
        for random in (False,True):
            c = _random_copy(fixed,seed) if random else fixed
            assert c.param_count==97618
            raw = _encode(c,x)
            assert np.array_equal(raw, _encode(c,x.reshape(18,2,-1)[:,::-1].reshape(36,-1)))
            v = make(seed,random)
            assert np.array_equal(v,make(seed,random)) and abs(v).max()<=1
            dist = np.linalg.norm(v[:,1]-v[:,0],axis=1)
            # Sign consistency of the cue contrast across internal water levels.
            # No fit or training sequences. Score all 36 unordered level pairs.
            dif = v[:,1]-v[:,0]
            cos = (dif @ dif.T) / np.maximum(np.outer(dist,dist),1e-12)
            pairs = cos[np.triu_indices(9,1)]
            records.append(dict(seed=seed,random=random,channels=4,
                            raw_spans=np.ptp(raw,axis=(0,1)).tolist(),
                            mean_distance=float(dist.mean()),min_distance=float(dist.min()),
                            consistent_pairs=int((pairs>0).sum()),mean_cosine=float(pairs.mean()),
                            digest=hashlib.sha256(v.tobytes()).hexdigest()))
    assert len({r['digest'] for r in records if r['random']})==8
    assert len({r['digest'] for r in records if not r['random']})==1
    assert hashlib.sha256(WEIGHT_PATH.read_bytes()).hexdigest()==CORE_SHA
    return dict(records=records,core=CORE_SHA,numpy=np.__version__,reflection=True)

if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
