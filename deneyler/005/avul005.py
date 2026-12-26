"""AVUL 005 R1 · Örneklerden gizli işlem yollarına. Yalnız CPU ve NumPy."""
from itertools import product, permutations
from time import perf_counter
from collections import namedtuple
import json
import numpy as np

REV = "AVUL_005_R1"
DEV = (5001, 5003)
SCAN = (5101, 5113, 5147, 5167, 5209, 5227, 5237, 5279)
TEST = (5303, 5333, 5351, 5381, 5407, 5431, 5471, 5501)
N, K, OPS = 24, 5, 6
DEPTH, STARTS, STEPS = 4, 8, 10
SHOTS = (1, 2, 4, 8)
PRIMARY, QUERIES = 8, 24
SKIP = OPS
EYE = np.arange(N)
# Aday üreticisi, öğrenci ve değerlendiricinin verileri ayrıdır.
Demo = namedtuple("Demo", "x obs")
Exam = namedtuple("Exam", "x y paths kinds tables original")
Guess = namedtuple("Guess", "paths maps take fit")


def groups(rng, n, used):
    rows = np.zeros((n, N), np.uint8)
    for r in rows:
        while True:
            idx = tuple(sorted(map(int, rng.choice(N, K, replace=False))))
            if idx not in used:
                used.add(idx)
                r[list(idx)] = 1
                break
    return rows


def noisy(rng, y, counts):
    keep = np.where(y, rng.random(y.shape), 2.).argsort(axis=1)
    other = np.where(y, 2., rng.random(y.shape)).argsort(axis=1)
    rows, cols = np.where(np.arange(K)[None, :] < counts[:, None])
    z = y.copy()
    z[rows, keep[rows, cols]] = 0
    z[rows, other[rows, cols]] = 1
    return z


# 005-A · Zorunlu kota olmadan her gözleme ayrı yazma kararı
def atomic(rng, maps, used):
    """Her hareket için 96 farklı giriş ve iki gürültülü gözlem üret."""
    n = OPS * 96
    x = groups(rng, n, used)
    y = np.zeros_like(x)
    np.put_along_axis(y, np.repeat(maps, 96, axis=0), x, axis=1)
    counts = rng.choice([0, 1, 2, 4], n, p=[.24, .30, .22, .24])
    a, b = noisy(rng, y, counts), noisy(rng, y, counts)
    shared = rng.random(n) < .18
    b[shared] = a[shared]  # İki duyu aynı hatayı da tekrarlayabilir.
    return tuple(z.reshape(OPS, 96, N) for z in (x, a, b))


def _center_events(events):
    x, a, b = events
    # Ölçek N² × 2. uint8 çıkarma/çarpma taşmasını önce dönüştürerek önle.
    return N * x.astype(np.int32) - K, N * (a.astype(np.int32) + b) - 2 * K


def _write_features(x, a, b, evidence, count):
    """Adaylar aynı geçmişten puanlanır. Yalnız o an görülen iki duyuyu kullan."""
    idx = np.argsort(-(x @ evidence), axis=-1, kind="stable")[..., :K]
    support = np.take_along_axis(a + b, idx, axis=-1).sum(-1) / (2 * K)
    agree = (a * b).sum(-1) / K
    same = (agree == 1).astype(float)
    early = np.broadcast_to(12 / (12 + count), agree.shape)
    return np.stack((np.ones_like(agree), agree, support, same, agree * support,
                     early, early * agree, early * support, early * same), axis=-1)


def fit_writer():
    """Hazırlık dünyalarında ekleme ile atlama arasındaki gelecek isabet farkını öğren."""
    features, changes = [], []
    for seed in range(5010, 5021):
        rng = np.random.default_rng(seed)
        for _ in range(4):
            maps = np.stack([rng.permutation(N) for _ in range(OPS)])
            x, a, b = atomic(rng, maps, set())
            u, v = _center_events((x, a, b))
            for t in (0, 4, 8, 16, 24, 32, 48, 64):
                hist = u[:, :t].transpose(0, 2, 1) @ v[:, :t]
                # Aynı geçmişe dört adayı ayrı ayrı ekle. İlk dal hiçbirini eklemez.
                c = slice(t, t + 4)
                features.append(_write_features(x[:, c], a[:, c], b[:, c], hist, t))
                delta = u[:, c, :, None] * v[:, c, None, :]
                alt = np.concatenate((hist[:, None], hist[:, None] + delta), axis=1)
                f = slice(t + 4, t + 28)
                pred = x[:, None, f] @ alt
                idx = np.argsort(-pred, axis=-1, kind="stable")[..., :K]
                hits = np.take_along_axis((a[:, f] + b[:, f])[:, None], idx, axis=-1)
                total = hits.sum((-1, -2), dtype=np.int32)
                changes.append((total[:, 1:] - total[:, :1]) / (24 * 2 * K))
    design = np.concatenate(features).reshape(-1, features[0].shape[-1])
    target = np.concatenate(changes).ravel()
    w = np.linalg.solve(design.T @ design + .1 * np.eye(design.shape[1]), design.T @ target)
    # Sayısal eşik kararını BLAS'ın son basamaklarından ayır.
    w = w.round(9)
    w.setflags(write=False)
    return w


def _write_mask(events, w):
    """Sadece önceki adımlarda tutulan kayıtlara bakarak birer karar ver."""
    x, a, b = events
    u, v = _center_events(events)
    history = np.zeros((OPS, N, N), np.int32)
    count = np.zeros((OPS, 1), np.int32)
    kept = np.zeros(x.shape[:2], bool)
    for t in range(x.shape[1]):
        c = slice(t, t + 1)
        feat = _write_features(x[:, c], a[:, c], b[:, c], history, count)
        # DEV üzerinde seçilen işlem başına öngörülen artış eşiği (0,75 yüzde puan).
        accept = np.sum(feat * w, axis=-1).round(9) > .0075
        kept[:, c] = accept
        history += (u[:, t, :, None] * v[:, t, None, :]) * accept[:, :, None]
        count += accept
    return kept


def _assign_map(scores):
    """En yüksek eş etkinlikten başla. Eşitlikte kaynak, sonra hedef sırası."""
    out = np.full(N, -1, dtype=np.int32)
    used = np.zeros(N, bool)
    for k in np.argsort(-scores.ravel(), kind="stable"):
        i, j = divmod(int(k), N)
        if out[i] < 0 and not used[j]:
            out[i], used[j] = j, True
    return out


def _memory_masks(events, w, seed):
    """Öğrenen çevrimiçi. İki eş sayılı karşılaştırma sonradan seçim yapar."""
    x, a, b = events
    keep = _write_mask(events, w)
    size = keep.sum(axis=1)
    rng = np.random.default_rng(seed + 205000)

    def best(scores):
        order = np.argsort(-scores, axis=1, kind="stable")
        mask = np.zeros_like(keep)
        np.put_along_axis(mask, order, np.arange(x.shape[1])[None, :] < size[:, None], 1)
        return mask

    return dict(learned=keep, random=best(rng.random(keep.shape)),
                agree=best((a * b).sum(-1, dtype=np.int32)), all=np.ones_like(keep))


def memory(events, w, seed):
    """Aynı akıştan dört ileri eşleme öğren. Temiz hedefe erişim yok."""
    masks = _memory_masks(events, w, seed)
    keep = masks["learned"]
    size = keep.sum(axis=1)
    u, v = _center_events(events)
    maps = {}
    for name, mask in masks.items():
        scores = (u * mask[..., None]).transpose(0, 2, 1) @ v
        maps[name] = np.stack([_assign_map(s) for s in scores])
    stats = dict(kept=float(keep.mean()), kept_min=int(size.min()), kept_max=int(size.max()))
    stats.update(kept_first24=float(keep[:, :24].mean()), kept_last24=float(keep[:, -24:].mean()))
    stats.update({name + "_writes": int(mask.sum()) for name, mask in masks.items()})
    return maps, stats


# 005-B · Bağımsız yerel yayılma sınaması. N kaynak, öz bağlantı yok.
def _b_update(edges, previous, seen, mode):
    """Önceki destekler, son iki gözlem ve yeni gözlem. Evre bilgisi yok."""
    current = {}
    for j, support in edges.items():
        value = .5*support + .5*(j in seen)
        if mode == "full" or value >= .06:
            current[j] = value
    for j in seen - edges.keys():
        if j in previous[0] or j in previous[1]:
            current[j] = 2/3
    if mode == "static" and len(current) > 3:
        best = sorted(current, key=lambda j: (-current[j], j))[:3]
        current = {j:current[j] for j in best}
    return current


def growth(seed):
    """Dış değerlendirici temiz kümeyi tutar. Her kaynak yalnız kendi gözlemiyle öğrenir."""
    rng = np.random.default_rng(seed + 520000)
    modes = ("sparse", "full", "static")
    steps, window = 120, 6
    # Her satırda doğru pozitif, tahmin sayısı ve hedef sayısı.
    total = {m:[0, 0, 0] for m in modes}
    early = {m:[0, 0, 0] for m in modes}
    late = {m:[0, 0, 0] for m in modes}
    cost = dict.fromkeys(modes, 0)
    grown = pruned = revived = lost = possible = 0
    peak = valley = final = 0

    def count(row, prediction, target):
        row[0] += len(prediction & target)
        row[1] += len(prediction)
        row[2] += len(target)

    def f1(row):
        return 2*row[0]/(row[1]+row[2])

    for src in range(N):
        other = [i for i in range(N) if i != src]
        order = list(map(int, rng.permutation(other)))
        core = set(order[:2])
        extra = set(order[2:2+int(rng.integers(4, 8))])
        possible += len(extra)
        start, stop, back = (int(rng.integers(a,b)) for a,b in ((16,25),(41,49),(86,96)))
        edges = {m:{} for m in modes}
        previous = (set(), set())
        for t in range(steps):
            target = core | extra if start <= t < stop or t >= back else core
            # Arşiv boyutları ve geri kurulan bağlar yalnız değerlendirmede kullanılır.
            graph = edges["sparse"]
            if stop-window <= t < stop:
                peak += len(graph)
            if back-window <= t < back:
                valley += len(graph)
            if t >= steps-window:
                final += len(graph)
            if t == stop:
                saved = extra & graph.keys()
            if t == back:
                removed = saved - graph.keys()
                lost += len(removed)
            if t == steps-1:
                revived += len(removed & graph.keys())

            # Her kayıtlı bağ ziyaret edilir. Düşük destekli bağ çıkış üretmez.
            for m in modes:
                pred = {j for j,v in edges[m].items() if v >= .30}
                cost[m] += 3 if m == "static" else len(edges[m])
                count(total[m], pred, target)
                if back <= t < back+window:
                    count(early[m], pred, target)
                if t >= steps-window:
                    count(late[m], pred, target)

            # Gözlem tahminden sonra gelir. Her seferinde tam bir adres hatası var.
            if rng.random() < .5:
                seen = target - {int(rng.choice(sorted(target)))}
            else:
                seen = target | {int(rng.choice(sorted(set(other)-target)))}
            for m in modes:
                edges[m] = _b_update(edges[m], previous, seen, m)
            previous = previous[1], seen
            grown += len(edges["sparse"].keys() - graph.keys())
            pruned += len(graph.keys() - edges["sparse"].keys())

    return dict(f1=f1(total["sparse"]), full_f1=f1(total["full"]),
                static_f1=f1(total["static"]), cost=cost["sparse"], full_cost=cost["full"],
                static_cost=cost["static"], savings=1-cost["sparse"]/cost["full"],
                grown=grown, pruned=pruned, revived=revived, lost=lost, possible=possible,
                peak=peak/window, valley=valley/window, final=final/window,
                return_f1=f1(early["sparse"]), full_return_f1=f1(early["full"]),
                late_f1=f1(late["sparse"]), full_late_f1=f1(late["full"]))


# 005-C ve D · Sınav kurulumu. Gizli kurallar yalnız ortamda üretilir.
def laws(rng, stress=True):
    """Aynı uzunlukta farklı kodlar. Tekrarlı ve tekrarsız yollar dengeli."""
    rows, seen = [], set()
    for length in range(1, DEPTH+1):
        for j in range(4):
            while True:
                path = tuple(map(int, rng.integers(OPS, size=length)))
                repeat = len(set(path)) < length
                if repeat == (j >= 2 and length > 1) and path not in seen:
                    break
            rows.append(("known", path))
            seen.add(path)
    if stress:
        rows += [("random", ()) for _ in range(8)]
        rows += [("near", p) for kind, p in rows[8:12]]
        rows += [("long", tuple(map(int, rng.integers(OPS, size=DEPTH+1)))) for _ in range(4)]
    rng.shuffle(rows)
    return rows


def transform(x, maps):
    """Bir işaretin tüm satırlarını aynı ileri adres tablosuyla taşı."""
    return np.take_along_axis(x, maps.argsort(axis=-1)[:, None, :], axis=-1)


def make_task(rng, rules, truth, used):
    # Çevre gerçek ara durumları öğrenciye aktarmaz.
    tables, original = [], []
    for kind, path in rules:
        m = EYE.copy()
        for op in path:
            m = truth[op, m]
        original.append(m.copy())
        if kind == "random":
            m = rng.permutation(N)
        if kind == "near":
            i, j = rng.choice(N, 2, replace=False)
            m[i], m[j] = m[j], m[i]
        tables.append(m)
    q = len(rules)
    n = max(SHOTS)
    x = groups(rng, q*(n+QUERIES), used).reshape(q, n+QUERIES, N)
    y = transform(x, np.array(tables))
    obs = noisy(rng, y[:, :n].reshape(-1, N), rng.integers(1, 3, q*n))
    demo = Demo(x[:, :n].copy(), obs.reshape(q, n, N))
    exam = Exam(x[:, n:].copy(), y[:, n:].copy(), tuple(p for _, p in rules),
                tuple(k for k, _ in rules), np.array(tables), np.array(original))
    return demo, exam


def prefix(demo, n):
    return Demo(demo.x[:, :n].copy(), demo.obs[:, :n].copy())


def compact(code):
    return tuple(int(k) for k in code if k != SKIP)


def read_paths(maps, code):
    """Son okumada her kapı tek seçim yapar. Boş kapı girdiyi iletir."""
    ops = np.vstack((maps, EYE))
    out = np.broadcast_to(EYE, code.shape[:-1]+(N,))
    for t in range(code.shape[-1]):
        out = ops[code[..., t, None], out]
    return out


def agreement(demo, bank):
    """Her işaret ve yol için tüm gösterimlerde isabet toplamı."""
    # Çift sayımı küçük tamsayılarla yap. En yüksek değer 8 × 5.
    links = demo.x.transpose(0, 2, 1) @ demo.obs
    return links[np.arange(len(links))[:, None, None], EYE, bank].sum(-1, dtype=int)


def softmax(scores):
    t = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return t / t.sum(axis=-1, keepdims=True)


def feedback(prob, maps, demo):
    """Her kapıya son gözlemden geri bildirim. Yol ve ara etiket kullanılmaz."""
    ops = np.vstack((maps, EYE))
    inv = ops.argsort(axis=1)
    # p: işaret × yeniden başlatma × kapı × eylem
    state = demo.x[:, None].astype(np.float64)
    messages = []
    for t in range(DEPTH):
        edges = state[..., inv]
        messages.append(edges)
        state = np.einsum("irsaq,ira->irsq", edges, prob[:, :, t])
    back = demo.obs[:, None].astype(np.float64)
    grad = np.empty_like(prob)
    for t in reversed(range(DEPTH)):
        grad[:, :, t] = np.einsum("irsaq,irsq->ira", messages[t], back)
        if t:
            back = np.einsum("irsaq,ira->irsq", back[..., ops], prob[:, :, t])
    return grad / (K*demo.x.shape[1])


def choose(code, scores, total, maps):
    """Tekrarlanan aynı yolun birden çok başlangıçta bulunması belirsizlik değildir."""
    n = len(code)
    best = np.argmax(scores, axis=1)
    paths = [compact(c) for c in code[np.arange(n), best]]
    chosen = read_paths(maps, code[np.arange(n), best])
    fit = scores[np.arange(n), best] / total
    unique = np.array([bool(p) and all(compact(c) == p for c in row[s == s.max()])
                       for row, s, p in zip(code, scores, paths)])
    return Guess(paths, chosen, (fit >= .56) & unique, fit)


def route(sources, target, seed, steps=STEPS):
    """Yalnız (öğrenilmiş harita, gösterimler) çiftleri. Sınav girdisi bile yok."""
    rng = np.random.default_rng(seed + 870000)
    n = len(sources[0][1].x)
    z = rng.normal(0, 1.1, (n, STARTS, DEPTH, OPS+1))
    z[..., SKIP] += 1.1
    for _ in range(steps):
        prob = softmax(z)
        gain = sum(feedback(prob, m, d) for m, d in sources) / len(sources)
        gain -= gain.mean(axis=-1, keepdims=True)
        z = .8*z + 1.1*gain / (gain.std(axis=-1, keepdims=True)+.005)
        z = z.round(9)
    code = z.argmax(-1)
    scores = sum(agreement(d, read_paths(m, code)) for m, d in sources)
    return choose(code, scores, K*sum(d.x.shape[1] for _, d in sources), target)


def diagnostics(guess, exam):
    pred = transform(exam.x, guess.maps)
    hit = (pred * exam.y).sum(-1)
    take = guess.take
    exact_path = np.array([p == t for p, t in zip(guess.paths, exam.paths)])
    lengths = np.array(list(map(len, exam.paths)))
    kinds = np.array(exam.kinds)
    known = kinds == "known"
    def stat(mask):
        return dict(n=int(mask.sum()), accept=float(take[mask].mean()),
                    path=float(exact_path[mask].mean()),
                    recovered=float((take & exact_path)[mask].mean()),
                    length=float((np.array(list(map(len, guess.paths))) == lengths)[mask].mean()),
                    exact=float(((hit == K) & take[:, None])[mask].mean()),
                    f1=float((hit*take[:, None])[mask].mean()/K),
                    forced=float(hit[mask].mean()/K))
    result = {"known": stat(known)}
    for i in range(1, DEPTH+1):
        result[str(i)] = stat(known & (lengths == i))
    repeat = np.array([len(set(p)) < len(p) for p in exam.paths])
    result["repeat"] = stat(known & repeat)
    result["distinct"] = stat(known & ~repeat & (lengths > 1))
    for kind in ("random", "near", "long"):
        mask = kinds == kind
        if mask.any():
            result[kind] = {k:v for k,v in stat(mask).items()
                            if k in ("n", "accept", "exact", "f1", "forced")}
    if "near" in result:
        changed = np.any(transform(exam.x, exam.original) != exam.y, axis=-1)
        near = (kinds == "near")[:, None] & changed
        result["near"].update(divergent=int(near.sum()),
                              solved=int((near & take[:, None] & (hit == K)).sum()))
    return result


def exhaustive(demo, maps, old=False):
    """Yalnız karşılaştırmada kullanılan hazır liste. Ana öğrenme bu işlevi çağırmaz."""
    paths = (permutations(range(OPS), 2) if old else
             (p for n in range(1, DEPTH+1) for p in product(range(OPS), repeat=n)))
    codes = np.array([p + (SKIP,)*(DEPTH-len(p)) for p in paths])
    bank = read_paths(maps, codes)
    scores = agreement(demo, bank[None])
    return choose(np.broadcast_to(codes, scores.shape+(DEPTH,)), scores,
                  K*demo.x.shape[1], maps)


def scratch(demo, exam):
    """Aynı örneklerden doğrudan ilişki çıkarma ve en yakın örneği kopyalama."""
    x, obs = demo
    co = (N*x.astype(int)-K).transpose(0, 2, 1) @ (N*obs.astype(int)-K)
    maps = np.stack([_assign_map(scores) for scores in co])
    close = (exam.x @ x.transpose(0, 2, 1)).argmax(-1)
    nearest = obs[np.arange(len(obs))[:, None], close]
    rows = np.array(exam.kinds) == "known"
    def score(out):
        hits = (out[rows]*exam.y[rows]).sum(-1)
        return dict(f1=float(hits.mean()/K), exact=float((hits == K).mean()))
    return dict(direct=score(transform(exam.x, maps)), copy=score(nearest), identity=score(exam.x))


def sampled(demo, maps, seed):
    """Eşit sayıda son yol seçeneğiyle başlangıç kontrolü route(...,steps=0).
    Bu ek kontrol ise daha geniş bir rastgele aramadır. Süre eşitliği varsayılmaz.
    """
    rng = np.random.default_rng(seed + 830000)
    n = len(demo.x)
    paths = rng.integers(OPS, size=(n, 128, DEPTH))
    length = rng.integers(1, DEPTH+1, size=(n, 128, 1))
    code = np.where(np.arange(DEPTH) < length, paths, SKIP)
    return choose(code, agreement(demo, read_paths(maps, code)), demo.x.shape[1]*K, maps)



def probe_inputs(rng, used, n):
    # Sadece olası GİRDİLER. Çıktılar seçimden sonra ortamdan istenir.
    return groups(rng, n*4*12, used).reshape(n, 4, 12, N)


def request(demo, guess, pool, active):
    """İlk kararın ardından yalnız kabul edilen işaretleri tekrar sına."""
    ix = np.flatnonzero(guess.take)
    if not active:
        return pool[ix, :, 0]
    x = demo.x[ix].astype(float)
    # Gözlenen hedefi yola göre geriye taşı. Hangi giriş adresi
    # etkinleştiğinde beklenen çıkış sık sık kayboldu?
    out = np.take_along_axis(demo.obs[ix], guess.maps[ix, None, :], axis=2)
    risk = ((1-out)*x).sum(1) / (1+x.sum(1))
    # Her havuzda kuşkulu bir adresi mümkün olduğunca tek başına yokla.
    bad = pool[ix] * risk[:, None, None, :]
    score = 2*bad.max(-1)-bad.sum(-1)
    return pool[ix[:, None], np.arange(4), score.argmax(-1)]


def probe_response(inputs, env_maps, seed):
    rng = np.random.default_rng(seed + 760000)
    y = transform(inputs, env_maps)
    return noisy(rng, y.reshape(-1, N), rng.integers(1, 3, len(y)*4)).reshape(y.shape)


def veto(guess, inputs, obs):
    # Ortamın gösterim başına 1 ya da 2 hatası olduğu bu ek kolda biliniyor.
    take = guess.take.copy()
    hits = (transform(inputs, guess.maps[take])*obs).sum(-1)
    take[take] = ((hits >= K-2) & (hits <= K-1)).all(-1)
    return guess._replace(take=take)


def discover(seed, tables, demo, exam, pool, log=None):
    """D yalnız bu dünyanın tek hareket hafızasını ve ilgili gösterimleri kullanır."""
    m = tables["learned"]
    results = {}
    for n in SHOTS:
        few = prefix(demo, n)
        guess = route([(m, few)], m, seed)
        results["D_"+str(n)] = diagnostics(guess, exam)
        if n == PRIMARY:
            if log is not None:
                # Önceden sabit örnek. Sonuca göre seçim yapma. 1 tabanlı konumlar.
                i = next(j for j,p in enumerate(exam.paths)
                         if exam.kinds[j] == "known" and len(p) == 4 and len(set(p)) < 4)
                def positions(x):
                    return (np.flatnonzero(x)+1).tolist()
                log.update(input=positions(exam.x[i, 0]), guess=list(guess.paths[i]),
                           accepted=bool(guess.take[i]), truth=list(exam.paths[i]),
                           predicted=positions(transform(exam.x, guess.maps)[i, 0]),
                           expected=positions(exam.y[i, 0]))
            for mode in ("D_probe", "D_randprobe"):
                chosen = request(few, guess, pool, mode == "D_probe")
                obs = probe_response(chosen, exam.tables[guess.take], seed)
                results[mode] = diagnostics(veto(guess, chosen, obs), exam)
    d = prefix(demo, PRIMARY)
    results["D_init"] = diagnostics(route([(m, d)], m, seed, steps=0), exam)
    results["D_draw"] = diagnostics(sampled(d, m, seed), exam)
    mixed = Demo(d.x, np.roll(d.obs, 1, axis=1))
    results["D_mix"] = diagnostics(route([(m, mixed)], m, seed), exam)
    for left in ("agree", "random", "all"):
        alt = tables[left]
        results["D_"+left] = diagnostics(route([(alt, d)], alt, seed), exam)
    # Başvuru kolları ayrı çağrılır. Aday listesi ve cevaplar geri beslenmez.
    results["D_30"] = diagnostics(exhaustive(d, m, old=True), exam)
    results["D_1554"] = diagnostics(exhaustive(d, m), exam)
    results["D_base"] = scratch(d, exam)
    return results


def three_worlds(seed, w, rng, used, target, truth):
    """Yeni işaretler. Hedefte tek hareketler dışında örnek yok."""
    rules = laws(rng, stress=False)
    _, exam = make_task(rng, rules, truth, used)
    data = []
    for j in range(3):
        foreign = np.stack([rng.permutation(N) for _ in range(OPS)])
        source, _ = memory(atomic(rng, foreign, used), w, seed+10000*(j+1))
        d, _ = make_task(rng, rules, foreign, used)
        data.append((source["learned"], d))
    key = seed+30000
    m, d = data[0]
    pooled = [(a, prefix(b, 2)) for a,b in data]
    six = [(m, prefix(d, 6))]
    # Aynı kapıların ilk değerleri her kolda eşit.
    batch = route(pooled, target, key)
    single = route(six, target, key)
    short = route(pooled[:1], target, key)
    # Kaynak dünyalarda işaret etiketleri kaydırılır. Hedefe giden sıra değişmez.
    mixed = [(a, Demo(np.roll(b.x, j, 0), np.roll(b.obs, j, 0)))
             for j, (a, b) in enumerate(pooled)]
    broken = route(mixed, target, key)
    # Yeni dünyanın adreslerini öğrenmeden eski ham eşlemeyi taşıma.
    saved = route(pooled, m, key)
    return {k: diagnostics(g, exam) for k,g in
            [("C_pool", batch), ("C_six", single), ("C_two", short),
             ("C_mix", broken), ("C_old", saved)]}


MODES = ("A", "B", "C_pool", "C_six", "C_two", "C_mix", "C_old",
         "D_1", "D_2", "D_4", "D_8", "D_init", "D_draw", "D_mix",
         "D_agree", "D_random", "D_all", "D_30", "D_1554", "D_base", "D_probe", "D_randprobe")


def run_seed(seed, w):
    rng = np.random.default_rng(seed)
    used = set()
    truth = np.stack([rng.permutation(N) for _ in range(OPS)])
    tables, stats = memory(atomic(rng, truth, used), w, seed)
    for k,m in tables.items():
        stats[k+"_accuracy"] = float((m == truth).mean())
    demo, exam = make_task(rng, laws(rng), truth, used)
    arms = {"A": stats, "B": growth(seed)}
    pool = probe_inputs(np.random.default_rng(seed + 750000), used, len(demo.x))
    sample = {}
    arms.update(discover(seed, tables, demo, exam, pool, log=sample))
    arms.update(three_worlds(seed, w, rng, used, tables["learned"], truth))
    assert set(arms) == set(MODES)
    return dict(seed=seed, arms=arms, sample=sample)


def mean_tree(data):
    if isinstance(data[0], dict):
        return {key: mean_tree([d[key] for d in data]) for key in data[0]}
    return round(float(np.mean(data)), 8)


def summarize(rows):
    if not rows or any(set(r["arms"]) != set(MODES) for r in rows):
        raise ValueError("Eksik deney kolu.")
    table = mean_tree([r["arms"] for r in rows])
    counts = {}
    for k in MODES:
        if "known" not in table[k]:
            continue
        items = [r["arms"][k] for r in rows]
        total = sum(item["known"]["n"] for item in items)
        counts[k] = dict(signs=total, queries=total*QUERIES,
                         recovered=round(table[k]["known"]["recovered"]*total),
                         perfect=round(table[k]["known"]["exact"]*total*QUERIES))
        if "near" in table[k]:
            counts[k].update(near_changed=sum(i["near"]["divergent"] for i in items),
                             near_solved=sum(i["near"]["solved"] for i in items))
            for kind in ("random", "near", "long"):
                n = sum(i[kind]["n"] for i in items)
                counts[k][kind] = dict(n=n, accepted=round(table[k][kind]["accept"]*n))
    return dict(n=len(rows), table=table, totals=counts, decision=decide(rows))


def decide(rows):
    """Eşlenik farklar yuvarlama öncesi hesaplanır. +0 üstünlük sayılmaz."""
    evidence = {}
    def metric(key):
        def read(r):
            v = r["arms"]
            for label in key.split("."):
                v = v[label]
            return v
        return np.array([read(r) for r in rows], dtype=float)

    def mean(key):
        return float(metric(key).mean())

    def above(key, threshold):
        return mean(key) >= threshold-1e-12

    def below(key, threshold):
        return mean(key) <= threshold+1e-12

    def gain(name, a, b, minimum, paired=True):
        diff = metric(a)-metric(b)
        wins = int((diff > 1e-12).sum())
        evidence[name] = dict(pp=round(100*float(diff.mean()), 5), wins=wins)
        return bool(diff.mean() >= minimum-1e-12 and (not paired or wins*4 >= len(rows)*3))

    def better(name, a, b, minimal):
        return gain(name, a+".known.f1", b+".known.f1", minimal)

    flags = {}
    # Tüm farkları başarısız ölçütlerde de hesapla.
    flags["A_secim"] = all([below("A.kept", .60),
        gain("tum_kayit", "A.learned_accuracy", "A.all_accuracy", -.03, False),
        gain("rastgele_kayit", "A.learned_accuracy", "A.random_accuracy", .02)])
    flags["A_uyum"] = gain("uyum", "A.learned_accuracy", "A.agree_accuracy", .01)
    flags["B_yapi"] = all([mean("B.valley") <= .6*mean("B.peak"),
        mean("B.final") >= .9*mean("B.peak"), mean("B.lost") > 0,
        mean("B.revived") >= .90*mean("B.lost")])
    flags["B_maliyet"] = all([above("B.savings", .25),
        gain("budamasiz", "B.f1", "B.full_f1", -.03, False),
        gain("sabit", "B.f1", "B.static_f1", .10)])
    flags["B_donus"] = gain("donus", "B.return_f1", "B.full_return_f1", -.05, False)
    flags["C_aktarim"] = all([above("C_pool.known.recovered", .55),
        better("eski_harita", "C_pool", "C_old", .20),
        better("eslesme_bozuk", "C_pool", "C_mix", .20)])
    flags["C_cesitlilik"] = better("tek_dunya", "C_pool", "C_six", .03)
    flags["D_yol"] = all([above("D_8.known.recovered", .60), above("D_8.known.exact", .45),
        better("baslangic", "D_8", "D_init", .15), better("karisik", "D_8", "D_mix", .15),
        gain("harita", "D_8.known.f1", "D_base.direct.f1", .10),
        gain("kopya", "D_8.known.f1", "D_base.copy.f1", .10)])
    flags["D_karma"] = all([above("D_8.3.recovered", .50), above("D_8.4.recovered", .25),
                            above("D_8.repeat.recovered", .40)])
    flags["D_ornekleme"] = better("rastgele_128", "D_8", "D_draw", .10)
    flags["D_tarama_farki"] = gain("tum_yollar", "D_8.known.f1", "D_1554.known.f1", -.10, False)
    flags["D_yabanci"] = all([below("D_8.random.accept", .10), below("D_8.long.accept", .15)])
    flags["D_yakin"] = below("D_8.near.accept", .20)
    flags["D_soru"] = all([gain("daha_az_yanlis", "D_randprobe.near.accept", "D_probe.near.accept", .10),
        gain("koruma", "D_probe.known.recovered", "D_8.known.recovered", -.05, False)])
    return dict(checks=flags, contrasts=evidence)


def show(name, panel):
    table, counts = panel["table"], panel["totals"]
    print("\n", name.upper(), "·", panel["n"], "başlangıç")
    a, b = table["A"], table["B"]
    print(f"A · yazılan %{100*a['kept']:.1f} · ilk ve son 24 %{100*a['kept_first24']:.1f} / %{100*a['kept_last24']:.1f}")
    print("Adres isabeti · seçici / rastgele / uyum / tümü",
          *(f"{a[k+'_accuracy']:.3f}" for k in ("learned","random","agree","all")))
    print("B · ortalama bağ sayıları", *(round(b[k], 1) for k in ("peak","valley","final")),
          f"· tasarruf %{100*b['savings']:.1f} · geri kurulan {b['revived']:.1f} / {b['lost']:.1f}")
    print("F1 · genel / ilk altı dönüş turu / son altı tur")
    for k, label in (("", "seyrek"), ("full_", "budamasız")):
        print(label, *(f"{b[k+x]:.3f}" for x in ("f1","return_f1","late_f1")))
    print("C ve D · doğru yol ve kabul / eksiksiz / ret dahil F1 / zorunlu F1")
    for k in MODES:
        if k not in counts:
            continue
        s = table[k]["known"]
        print(f"{k:13}", *(f"{s[m]:.3f}" for m in ("recovered","exact","f1","forced")))
    print("D · baştan harita / kopya / girdi", *(f"{v['f1']:.3f}" for v in table["D_base"].values()))
    print("D · sekiz örnekte doğru yol ve kabul / eksiksiz / F1")
    for part in ("1", "2", "3", "4", "repeat", "distinct"):
        print(f"{part:10}", *(f"{table['D_8'][part][k]:.3f}" for k in ("recovered", "exact", "f1")))
    print("D · kabul edilen işaretler · rastgele / yakın / beş adım · yakın kuralda yalnız farklı sorgularda tam")
    for key in ("D_1","D_2","D_4","D_8","D_randprobe","D_probe"):
        c = counts[key]
        print(f"{key:13}", *(f"{c[k]['accepted']}/{c[k]['n']}" for k in ("random","near","long")),
              "·", c["near_solved"], "/", c["near_changed"])
    print("D · yol ve kabul", counts["D_8"]["recovered"], "/", counts["D_8"]["signs"],
          "· eksiksiz", counts["D_8"]["perfect"], "/", counts["D_8"]["queries"])
    for k, v in panel["decision"]["checks"].items():
        print(f"{k:18}", "geçti" if v else "geçmedi")
    print("Eşlenik fark (puan), üstün başlangıç sayısı")
    for k, v in panel["decision"]["contrasts"].items():
        print(f"{k:18} {v['pp']:+7.2f}   {v['wins']}/{panel['n']}")


def run(quick=False):
    start = perf_counter()
    w = fit_writer()
    rows = []
    seeds = DEV if quick else SCAN+TEST
    for i, seed in enumerate(seeds, 1):
        r = run_seed(seed, w)
        rows.append(r)
        d = r["arms"]["D_8"]
        print(f"{i:2}/{len(seeds)} · {seed} · D doğru yol ve kabul {round(d['known']['recovered']*16)}/16",
              f"· eksiksiz %{100*d['known']['exact']:.1f} · yakın kabul {round(d['near']['accept']*4)}/4",
              flush=True)
    parts = [("prova", rows)] if quick else [("tarama", rows[:len(SCAN)]),
                                              ("dogrulama", rows[len(SCAN):])]
    results = {name: summarize(group) for name, group in parts}
    for name, panel in results.items():
        show(name, panel)
    ex = parts[-1][1][0]["sample"]
    def path(p):
        return " → ".join("ABCDEF"[j] for j in p) or "boş"
    print("\nÖrnek · ilk tekrarlı dört adımlı işaret, ilk yeni girdi", ex["input"])
    print("Öğrencinin yolu", path(ex["guess"]), "·", "kabul" if ex["accepted"] else "ret",
          "· aday çıktı", ex["predicted"])
    print("Dünyanın yolu", path(ex["truth"]), "· doğru sonuç", ex["expected"])
    return dict(revision=REV, complete=not quick, numpy=np.__version__, runs=rows,
                results=results, writer=w.tolist(), seconds=round(perf_counter()-start, 3))


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="İki geliştirme başlangıcı")
    parser.add_argument("--out", help="Yeni JSON dosyası")
    args = parser.parse_args()
    report = run(args.quick)
    if args.out:
        with open(args.out, "x", encoding="utf-8") as f:
            json.dump(report, f, allow_nan=False, ensure_ascii=False, indent=1)
