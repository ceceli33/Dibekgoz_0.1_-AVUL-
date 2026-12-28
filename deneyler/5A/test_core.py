"""Ders 3'ün NumPy uyarlaması için bağımsız, çift duyarlıklı denklem kontrolü.

Kullanım: python test_core.py son.npz
Orijinal JAX/TPU/GPU ileri geçiş çağrısı veya Craftax oyunu yapılmaz.
"""
from pathlib import Path
from itertools import combinations
import hashlib
import io
import json
import sys
import numpy as np

try:
    from .core import FrozenCore, CORE_SHA, temporary_from_transition, _weight_id
except ImportError:
    from core import FrozenCore, CORE_SHA, temporary_from_transition, _weight_id


def reference(path, obs, temporary, mask):
    with np.load(path, allow_pickle=False) as z:
        params = {k[4:]: z[k].astype(float) for k in z if k.startswith('par/')}
        memory = z['bellek/obs'].astype(float)
        outcome, labels, valid = z['bellek/sonuc'], z['bellek/eylem'], z['bellek/dolu']
        with np.load(io.BytesIO(z['tohum_npz'].tobytes()),allow_pickle=False) as old:
            u, g, iz = old['u'][0], old['g'][0], old['iz'][0]

    def affine(x, key):
        return x @ params[key+'_w'] + params[key+'_b']

    def body(row):
        grid = np.maximum(affine(row[:1323].reshape(63,21), 'hucre'),0)
        return np.tanh(affine(np.r_[grid.ravel(), row[-22:]], 'govde'))

    def key(h):
        k = h @ params['anahtar']
        return k / np.sqrt(1e-8+np.dot(k,k))

    sigmoid = lambda x: 1/(1+np.exp(-np.clip(x,-40,40)))
    keys = [key(body(row)) for row in memory]
    output = []
    for row,temp in zip(obs.astype(float),temporary):
        h = body(row)
        bits = np.tanh(affine(h,'duyu'))
        z = np.r_[bits, [x*y for x,y in combinations(bits,2)], 1.]
        old_value = np.r_[g*sigmoid(u @ z), sigmoid(iz @ z)]
        gated_old = (2*old_value-1)*sigmoid(params['kapi_eski'])*[mask[0],mask[1],mask[1]]
        k = key(h)
        values = np.array([np.exp(np.exp(params['keskin'])*np.dot(k,m)) if v else 0 for m,v in zip(keys,valid)])
        w = values / (sum(values) + np.exp(params['bos']))
        new = np.r_[w @ outcome, np.bincount(labels,weights=w,minlength=17)]
        gated_new = mask[2]*sigmoid(params['kapi_yeni'])*new
        x = np.tanh(affine(np.r_[h,temp,gated_old,gated_new], 'orta'))
        output.append(dict(logits=affine(x,'eylem'),value=affine(x,'deger')[0],
                           risk=affine(x,'risk'),weights=w,h=h,x=x,eski=old_value,yeni=new))
    return {k:np.array([o[k] for o in output]) for k in output[0]}


def verify(path):
    c = FrozenCore(path)
    assert c.param_count == 97618
    assert c.memory['dolu'].sum() == 64
    assert not any(x.flags.writeable for x in list(c.par.values()) + list(c.memory.values()))
    obs = c.memory['obs']
    rng = np.random.default_rng(51102)
    temporary = np.column_stack((np.eye(17)[rng.integers(0,17,64)],rng.integers(-3,4,(64,4))*.1)).astype('f')
    maxima, changes = {}, {}
    for mask in [(1,1,1), (0,0,0), (1,0,1), (0,1,0)]:
        r = reference(path, obs, temporary, mask)
        x = c.forward(obs, temporary, mask)
        changes[str(mask)] = int(sum(r['logits'].argmax(1) != x['logits'].argmax(1)))
        for key in r:
            assert r[key].shape == x[key].shape
            np.testing.assert_allclose(r[key], x[key], atol=4e-5, rtol=4e-6)
            maxima[key] = max(maxima.get(key,0), float(np.max(np.abs(x[key]-r[key]))))
    assert not sum(changes.values())
    zero = c.forward(obs)
    single = c.forward(obs[:1], np.zeros((1,21)))
    np.testing.assert_allclose(single['logits'][0], zero['logits'][0], atol=2e-5)
    assert _weight_id(c.par)==c.meta['agirlik']
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == CORE_SHA
    a = temporary_from_transition([5,6],obs[:2],obs[2:4],[False,True])
    assert a[0,5]==1 and not a[1].any()
    np.testing.assert_allclose(a[0,17:], [.4,0,.1,-.1], atol=1e-6)
    return dict(student=c.meta['ogrenci'], params=c.param_count, memory_slots=int(c.memory['dolu'].sum()),
                tests=256, max_abs_error=maxima, argmax_disagreements=changes,
                label='NumPy float32 vs direct NumPy float64, no live Craftax or JAX')


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1] if len(sys.argv)>1 else 'son.npz'), indent=2))
