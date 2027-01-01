"""Katsayıları nokta değerlerinden çıkaran bağımsız, tam sayılı denetim."""
import numpy as np


def _matches(family, z, grid, point):
    h = int(z[point[(0, 0, 0)]])
    axes = np.eye(3, dtype=int)

    def offset(p):
        return int(z[point[tuple(p)]]) - h

    # Eksenlerde tek ve çift bileşenleri merkez farklarıyla ayır.
    pos = np.array([offset(p) for p in axes])
    neg = np.array([offset(-p) for p in axes])
    if np.any((pos + neg) % 2):
        return False
    odd, even = (pos - neg) // 2, (pos + neg) // 2
    same = lambda values: np.array_equal(z, values + h)
    if family == 'A':
        a, b, r = odd
        c, d = -even[2], even[1]
        if (abs(h) != 6 or max(abs(a), abs(b)) > 3 or 2*r != a-b
                or max(abs(c), abs(d)) != 1):
            return False
        s, x, y = grid.T
        return same(s*(a+c*x+d*y) + x*(b+d*x) + y*(r-c*y))
    if family == 'B':
        return abs(h) == 4 and min(abs(odd)) >= 1 and max(abs(odd)) == 3 and same(grid @ odd)

    for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
        u, v, w = grid.T[[i, j, k]]
        uv = offset(axes[i] + axes[j])
        if family == 'C':
            slope = odd[k]
            if (abs(h) == 9 and abs(uv) in (1, 2) and abs(slope) in (1, 2)
                    and same(u*(uv*v) + w*slope)):
                return True
            continue
        if family == 'U':
            a = odd[i]
            b = odd[j]*a
            c = a*offset(axes[i] + axes[k]) - 1
            if abs(h) == 6 and abs(a) == abs(b) == abs(c) == 1:
                t = u + b*v
                if same(a*(np.where(t < 0, -t*t, t*t) + c*w*t)):
                    return True
            continue

        # Mutlak değerin içindeki işaretleri iki eksenli noktalardan bul.
        a = even[i]
        b = 1 if uv else -1
        t = u + b*v
        if family == 'D':
            slope = odd[k]
            if (abs(h) == 7 and abs(a) == 2 and abs(slope) in (1, 2)
                    and same(a*np.maximum(t, -t) + slope*w)):
                return True
        elif family == 'O' and abs(h) in (7, 8) and abs(a) == 1:
            if odd[k] == 0:
                c = 2 if offset(axes[i] + axes[k]) == 3*a else -2
                q = t + c*w
                if same(a*np.maximum(q, -q)):
                    return True
            elif abs(odd[k]) == 2 and same(a*np.maximum(t, -t) + odd[k]*w):
                return True
    return False


def verify(Z, G):
    """Satır uyuşmazlıklarında ValueError, başarıda JSON uyumlu sayımlar."""
    Z, G = np.asarray(Z), np.asarray(G)
    for data, shape, bound in ((Z, (216, 1331), 170), (G, (1331, 3), 5)):
        if (data.shape != shape or data.dtype.kind not in 'iuf'
                or not np.all((data >= -bound) & (data <= bound))
                or not np.array_equal(data, data.astype(np.int64))):
            raise ValueError(f'Geçersiz girdi, beklenen boyut {shape}')
    grid = G.astype(np.int64)
    point = {tuple(p): n for n, p in enumerate(grid)}
    if len(point) != 1331:
        raise ValueError('Izgarada yinelenen nokta')
    counts = dict.fromkeys('ABCDUO', 0)
    for n, z in enumerate(Z.astype(np.int64)):
        family = 'ABCDUO'[n // 36]
        if not _matches(family, z, grid, point):
            raise ValueError(f'{family} ailesiyle uyumsuz satır {n} (sıfır tabanlı)')
        counts[family] += 1
    return {'rows': sum(counts.values()), 'points_per_row': len(point),
            'checked_values': int(Z.size), 'families': counts}
