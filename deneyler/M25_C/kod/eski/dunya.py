"""M24-C birincil ikizleri, geçmiş ikizleri ve görülmemiş birleşim sınavı."""
from itertools import product

import numpy as np

from .sahne import draw, axes, goal

N = 512
SEED = 24012702
_CUBE = np.array(list(product(range(2), repeat=3)), dtype=np.int64)
_EVEN = _CUBE[_CUBE.sum(1) % 2 == 0]
_ODD = _CUBE[_CUBE.sum(1) % 2 == 1]
_PAIRS = np.array([(0, 1), (1, 2), (2, 0), (0, 2), (1, 0), (2, 1)], dtype=np.int64)


def scene(i):
    """Tek dünya. Gerçek sinyaller, kanal ve yanıt indisleri yalnız çevre içindir."""
    if not 0 <= i < N:
        raise IndexError(i)
    r = np.random.default_rng([SEED, i])

    # Ayrı kurada her tek pariteli sorgu × iki bağımsız yön biti 32 kez.
    # Her hücrede altı kanal çifti 5 veya 6, toplamda 85 veya 86 kez.
    slot = int(np.random.default_rng([SEED, N]).permutation(N)[i])
    repeat, cell = divmod(slot, 16)
    query, orientation = divmod(cell, 4)
    qn = _ODD[query]
    # Ana sorgu tüm sekiz olasılıktan bağımsız kurayla seçilir.
    # Tek parite kısıtı yalnız görülmemiş birleşim denetiminde.
    q = np.random.default_rng([SEED,i,897]).integers(0,2,3)
    flip = np.array(divmod(orientation, 2), dtype=np.int64)
    j0 = _PAIRS[(repeat + 2 * (query + orientation)) % 6].copy()
    j1 = j0[::-1].copy()

    cues = draw(r, 9).reshape(3, 3, 28)
    opts = draw(r, 4).reshape(2, 2, 28)
    keys = axes(r, 1)[0]
    true = cues[np.arange(3), q]
    allnew = cues[:, 2].copy()
    x = true.copy()
    x[j0] = allnew[j0]

    truen=cues[np.arange(3),qn]
    xn=truen.copy();xn[j0]=x[j0]
    yn=qn[j0]^flip

    def history(bits, channels):
        signals = cues[np.arange(3), bits]
        outcomes = opts[np.arange(2), bits[:, channels] ^ flip]
        return np.concatenate((signals, outcomes), axis=1)

    # Son kayıt 000. İkizlerde sonuç dizisini sabit tutup iki ipucunu değiştir.
    parts = _CUBE[np.r_[r.permutation(np.arange(1, 8)), 0]]
    swapped = parts.copy()
    swapped[:, j0] = parts[:, j1]
    h0 = history(parts, j0)
    h1 = history(swapped, j1)

    # İki geçmiş için tek gözlem. Solda yalnız ilk sonuç, sağda yalnız
    # ikinci sonuç yeni simgeli bir ipucuna bağlı. Diğeri temiz ipucunda.
    a, b = j0
    clean_channel = 3 - a - b
    xi = x.copy()
    jl = np.array([a, clean_channel])
    jr = np.array([clean_channel, b])
    left, right = parts.copy(), parts.copy()
    left[:, [b, clean_channel]] = parts[:, [clean_channel, b]]
    right[:, [a, clean_channel]] = parts[:, [clean_channel, a]]
    hl, hr = history(left, jl), history(right, jr)
    yl, yr = q[jl] ^ flip, q[jr] ^ flip

    even = np.repeat(_EVEN, 2, axis=0)
    hn = history(even[np.r_[r.permutation(np.arange(1, 8)), 0]], j0)
    y0, y1 = q[j0] ^ flip, q[j1] ^ flip

    # Doğrudan baytlarla doğrula. Her ipucu tanıdık, üçlü ise yeni.
    seen = np.all(hn[:, :3] == truen, axis=-1)
    assert qn.sum() % 2 == 1 and not seen.all(1).any()
    assert np.all(seen.sum(0) == 4)
    assert np.array_equal(h0[-1], hn[-1])
    assert np.array_equal(xi[clean_channel], true[clean_channel])
    assert np.array_equal(xi[j0], allnew[j0])
    assert jl[0] != jr[1]
    for h, y in ((h0, y0), (h1, y1), (hl, yl), (hr, yr)):
        assert np.array_equal(h0[:, 3:], h[:, 3:])
        assert np.array_equal(h0[-1], h[-1])
        match = np.all(h[:, :3] == true, axis=(1, 2))
        assert np.array_equal(h[match, 3:], opts[np.arange(2), y][None])
        assert not np.all(h[:, :3] == allnew, axis=-1).any()
    for h, channels, target in ((hl, jl, 0), (hr, jr, 1)):
        known = np.all(h[:, channels] == xi[channels], axis=-1).any(0)
        assert np.array_equal(np.flatnonzero(~known), [target])

    utility = np.array([[1, 0, .08], [0, 1, .08]], dtype=np.float32)
    clean = goal(np.repeat(keys[None], 2, axis=0), utility)
    noisy = np.rint(clean + r.normal(0, 3, clean.shape)).clip(-127, 127).astype(np.int8)
    return dict(h0=h0, h1=h1, hn=hn, x=x, true=true, opts=opts, keys=keys, xn=xn, truen=truen, yn=yn,
                y0=y0, y1=y1, j0=j0, j1=j1, noisy=noisy, allnew=allnew,
                hl=hl, hr=hr, jl=jl, jr=jr, yl=yl, yr=yr, xi=xi)
