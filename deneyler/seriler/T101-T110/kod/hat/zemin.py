"""Sabit duyusal gözlemde yinelenen, dönüşümlü işlem süresi ve bellek ölçümü."""
from hashlib import sha256
from statistics import median
from time import perf_counter_ns, process_time_ns
import tracemalloc

import numpy as np


def profile(s, query):
    """Birim süreler örnek başına µs. Ham süreler toplu çağrı başına ns.

    query(batch_size, mode) -> (kararlar, ek_ölçüm_sayısı)
    s, ölçümler öncesi işitsel adreslerin tahminlerini taşıyan listedir.
    """
    modes = ('full', 'light', 'all')
    out = {'links_sha256': sha256(np.asarray(s, dtype='<i8').tobytes()).hexdigest()}

    def validate(result, n):
        choices, extra = result
        x = np.asarray(choices)
        if x.shape != (n,) or x.dtype.kind not in 'biu':
            raise ValueError(f'{n} tamsayı karar bekleniyor, verilen {x.shape}, {x.dtype}')
        if not isinstance(extra, (int, np.integer)) or int(extra) < 0:
            raise ValueError('Ek ölçüm sayısı negatif olmayan bir tamsayı olmalı')
        return x.astype('<i8', copy=False).tobytes(), int(extra)

    for n, count in ((1, 21), (128, 7)):
        baseline = {m: validate(query(n, m), n) for m in modes}
        result = out[str(n)] = {}
        for m in modes:
            code, extra = baseline[m]
            result[m] = dict(n=n, repeats=count, cpu_samples_ns=[], wall_samples_ns=[],
                             extra=extra, decision_sha256=sha256(code).hexdigest())
        for turn in range(count):
            i = turn % len(modes)
            for m in modes[i:] + modes[:i]:
                cpu_start = process_time_ns()
                wall_start = perf_counter_ns()
                ans = query(n, m)
                wall = perf_counter_ns() - wall_start
                cpu = process_time_ns() - cpu_start
                if validate(ans, n) != baseline[m]:
                    raise ValueError(f'Sabit girişte karar veya ek ölçüm değişti, n={n}, {m}, tekrar={turn+1}')
                del ans
                result[m]['cpu_samples_ns'].append(cpu)
                result[m]['wall_samples_ns'].append(wall)
        for m, r in result.items():
            r['cpu_us'] = float(median(r['cpu_samples_ns'])) / (n * 1000.)
            r['wall_us'] = float(median(r['wall_samples_ns'])) / (n * 1000.)
            r['same'] = True
            if tracemalloc.is_tracing():
                r.update(peak_bytes=None, peak_status='external_tracer_active')
                continue
            tracemalloc.start(1)
            try:
                ans = query(n, m)
                live, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            if validate(ans, n) != baseline[m]:
                raise ValueError(f'Bellek turunda sonuç değişti, n={n}, {m}')
            del ans
            r.update(peak_bytes=int(peak), live_bytes=int(live), peak_status='measured')
    return out
