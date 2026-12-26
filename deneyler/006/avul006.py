"""AVUL 006 R1 · Hatanın yerini bul, yerel bağlantıyı değiştir ve sınayarak sakla."""
import json
from time import perf_counter
from collections import namedtuple

import numpy as np
from scipy import __version__ as scipy_version
from scipy.optimize import linear_sum_assignment

REV = "AVUL_006_R1"
DEV = (6001, 6007)
SCAN = (6101, 6113, 6131, 6151, 6173, 6197, 6211, 6247)
TEST = (6301, 6311, 6337, 6359, 6373, 6397, 6421, 6451)
N, K, OPS = 24, 5, 6
HISTORY, INITIAL, ASK, AUDIT, OPTIONS = 64, 8, 12, 4, 20
NEW, REPLAY = 64, 32
RECHECK, REPEATS = 4, 3
KINDS = ("swap",)*8 + ("cycle",)*4 + ("double",)*4 + ("same",)*8 + ("temporary",)*4 + ("far",)*4
LOCAL = ("swap", "cycle", "double")
# Öğrenciye yalnız Use içindeki veriler ve seçtiği soruların gürültülü yanıtları verilir.
Use = namedtuple("Use", "old initial pool")
Environment = namedtuple("Environment", "first training audit")
Exam = namedtuple("Exam", "kinds before after x replay")
Outcome = namedtuple("Outcome", "proposal saved old slots changed rollback")
MODES = ("A", "B", "C", "D_before", "D_0", "D_4", "D_8", "D_main",
         "D_random", "D_balanced", "D_risk", "D_static", "D_noaudit",
         "D_overwrite", "D_scratch", "D_shuffle", "D_blind_audit", "D_passive",
         "D_main_noise", "D_random_noise", "D_retry", "D_retry_random")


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


# 006-C · Sık kullanılan iki hareketi uzun bir yolda yeniden kullanma
def c_join(library, length):
    """Önceden belirlenmiş dilbilgisi. Beşlide tek hareket üç yere girebilir."""
    if length == 4:
        paths = {a+b for a in library for b in library}
    elif length == 5:
        paths = {p for a in library for b in library for i in range(OPS)
                 for p in ((i,)+a+b, a+(i,)+b, a+b+(i,))}
    elif length == 6:
        paths = {a+b+c for a in library for b in library for c in library}
    else:
        raise ValueError("C yalnız 4, 5 ve 6 adımı sınar.")
    return sorted(paths)


def c_tables(paths, maps):
    """Aynı sırada her kaynağın hangi adrese ulaştığını hesapla."""
    out = np.tile(np.arange(N), (len(paths), 1))
    for i, path in enumerate(paths):
        for op in path:
            out[i] = maps[op, out[i]]
    return out


def c_move(x, tables):
    return np.take_along_axis(x, tables.argsort(axis=1)[:, None, :], axis=2)


def c_examples(rng, used, paths, maps, n, q):
    x = groups(rng, len(paths)*(n+q), used).reshape(len(paths), n+q, N)
    y = c_move(x, c_tables(paths, maps))
    counts = rng.integers(1, 3, len(paths)*n)
    obs = noisy(rng, y[:, :n].reshape(-1, N), counts)
    demo = (x[:, :n].copy(), obs.reshape(len(paths), n, N))
    return demo, (x[:, n:].copy(), y[:, n:].copy())


def c_rank(demo, tables):
    """Yalnız örneklerden seçim. Eşit veya düşük puanlı yolları reddet."""
    x, obs = demo
    co = x.transpose(0, 2, 1) @ obs
    scores = co[:, np.arange(N), tables].sum(-1)
    idx = scores.argmax(axis=1)
    top = scores[np.arange(len(idx)), idx]
    unique = (scores == top[:, None]).sum(1) == 1
    return idx, unique & (top >= .56*K*x.shape[1])


def c_learn(demo, maps):
    pairs = [divmod(i, OPS) for i in range(OPS**2)]
    idx, accept = c_rank(demo, c_tables(pairs, maps))
    counts = np.bincount(idx[accept], minlength=len(pairs))
    return [pairs[i] for i in np.argsort(-counts, kind="stable")[:8]]


def c_candidates(seed, library):
    """Aynı 384 adaylık bütçeyi her uzunluk için ayrı uygula. Sınav bilgisi yok."""
    bank = []
    for length in (4, 5, 6):
        # Üç kolda da aynı sıradaki atomik yedek liste.
        rng = np.random.default_rng(seed+630000+length)
        ids = rng.choice(OPS**length, 384, replace=False)
        digits = (ids[:, None] // (OPS**np.arange(length-1, -1, -1))) % OPS
        plain = [tuple(row) for row in digits.tolist()]
        selected = []
        if library:
            choices = c_join(library, length)
            selected = [choices[i] for i in rng.permutation(len(choices))[:288]]
        bank.extend(list(dict.fromkeys(selected+plain))[:384])
    return bank


def c_measure(bank, maps, demo, query, paths, patterned, tag):
    # Tahminleri dondurduktan sonra sınav cevaplarına ve yol etiketlerine bak.
    tables = c_tables(bank, maps)
    idx, accept = c_rank(demo, tables)
    x, y = query
    hit = (c_move(x, tables[idx])*y).sum(-1)
    right = np.array([bank[i] == p for i, p in zip(idx, paths)])
    available = set(bank)
    covered = np.array([p in available for p in paths])
    lengths = np.array(list(map(len, paths)))
    out = {}
    for name, ix in ((tag, patterned), ("flat_"+tag, ~patterned)):
        out[name] = float((right & accept)[ix].mean())
        out[name+"_coverage"] = float(covered[ix].mean())
        out[name+"_wrong"] = float((~right & accept)[ix].mean())
        out[name+"_exact"] = float(((hit == K) & accept[:, None])[ix].mean())
        out[name+"_f1"] = float((hit*accept[:, None])[ix].mean()/K)
        for length in (4, 5, 6):
            pick = ix & (lengths == length)
            out[name+"_"+str(length)] = float((right & accept)[pick].mean())
    return out


def chunks(seed):
    """Temel haritalar tüm kollara açık. İki adımlı parçalar eğitimden çıkarılır."""
    rng = np.random.default_rng(seed+620000)
    used = set()
    maps = np.stack([rng.permutation(N) for _ in range(OPS)])
    pairs = [divmod(int(i), OPS) for i in rng.permutation(OPS**2)]
    frequent = pairs[:8]
    lessons = frequent*4 + pairs[8:24]
    rng.shuffle(lessons)
    demo, _ = c_examples(rng, used, lessons, maps, 4, 0)
    learned = c_learn(demo, maps)
    rand = np.random.default_rng(seed+640000)
    random_pairs = [divmod(int(i), OPS) for i in rand.choice(OPS**2, 8, replace=False)]

    # Her uzunluktan 24 yeni parça birleşimi ve 24 rastgele yol.
    tasks = []
    for length in (4, 5, 6):
        regular = c_join(frequent, length)
        structured = [regular[i] for i in rng.choice(len(regular), 24, replace=False)]
        avoid = set(structured)
        tasks.extend((p, True) for p in structured)
        while len(avoid) < 48:
            p = tuple(rng.integers(OPS, size=length).tolist())
            if p not in avoid:
                avoid.add(p)
                tasks.append((p, False))
    rng.shuffle(tasks)
    paths = [p for p, flag in tasks]
    patterned = np.array([flag for p, flag in tasks])
    demo, query = c_examples(rng, used, paths, maps, 8, 24)
    out = dict(library=len(set(learned) & set(frequent))/8,
               random_library=len(set(random_pairs) & set(frequent))/8, budget=1152)
    for tag, dictionary in (("learned", learned), ("atomic", []), ("random", random_pairs)):
        bank = c_candidates(seed, dictionary)
        out.update(c_measure(bank, maps, demo, query, paths, patterned, tag))
    return out


# A, B ve D aynı akışta. Satırlar birbirinden bağımsız işaretleri temsil eder.
def move(x, maps):
    return np.take_along_axis(x, maps.argsort(axis=1)[:, None, :], axis=2)


def observe(rng, x, maps):
    y = move(x, maps)
    n = len(y)*y.shape[1]
    return noisy(rng, y.reshape(n, N), rng.integers(1, 3, n)).reshape(y.shape)


def assign(scores):
    """Toplam desteği en yüksek bire bir eşleme. Kaç adres değiştiği verilmez."""
    return np.stack([linear_sum_assignment(s, maximize=True)[1] for s in scores])


def initial_map(x, obs):
    return assign(x.astype(np.int32).transpose(0, 2, 1) @ obs)


def world(seed):
    rng = np.random.default_rng(seed)
    used = set()
    kinds = np.array(KINDS)[rng.permutation(len(KINDS))]
    n = len(kinds)
    def draw(size):
        return groups(rng, n*size, used).reshape(n, size, N)

    before = np.stack([rng.permutation(N) for _ in kinds])
    temporary = before.copy()
    for m, kind in zip(temporary, kinds):
        i, j, k, l = rng.choice(N, 4, replace=False)
        if kind in ("swap", "temporary"):
            m[i], m[j] = m[j], m[i]
        elif kind == "cycle":
            m[i], m[j], m[k] = m[k], m[i], m[j]
        elif kind == "double":
            m[i], m[j], m[k], m[l] = m[j], m[i], m[l], m[k]
        elif kind == "far":
            m[:] = rng.permutation(N)
    after = temporary.copy()
    after[kinds=="temporary"] = before[kinds=="temporary"]
    x = draw(HISTORY)
    old = initial_map(x, observe(rng, x, before))
    initial = draw(INITIAL)
    pool = draw((ASK+AUDIT)*OPTIONS).reshape(n, ASK+AUDIT, OPTIONS, N)
    exam = Exam(kinds, before, after, draw(NEW), draw(REPLAY))
    extra = draw((RECHECK+AUDIT)*OPTIONS).reshape(n, RECHECK+AUDIT, OPTIONS, N)
    pool = np.concatenate((pool, extra), axis=1)
    return Use(old, initial, pool), temporary, exam


def interact(seed, use, training, after, repeat=0):
    """Ortam yalnız seçilen girdiyi görür. Rastgelelik her tur ve yöntem için eşlenir."""
    offset = seed + 660000 + 100000*repeat
    def reply(x, table, step):
        return observe(np.random.default_rng(offset + step*1000), x[:, None], table)[:, 0]
    initial = observe(np.random.default_rng(offset), use.initial, training)
    return Environment(initial,
                       lambda x, t: reply(x, training, t+1),
                       lambda x, t, ix=slice(None): reply(x, after[ix], ASK+t+1))


def support(x, z):
    """z gözlemi önce eski adreslere geri taşınmıştır."""
    return x.astype(np.int32).transpose(0, 2, 1) @ z


def location_score(x, z):
    # Etkin kaynakta eksik hedef ve pasif kaynakta beklenmedik hedef.
    missing = (x*(1-z)).sum(1)
    unexpected = ((1-x)*z).sum(1)
    return (missing+unexpected)/(1+x.sum(1))


def locate(use, first, exam):
    z = np.take_along_axis(first, use.old[:, None, :], axis=2)
    risk = location_score(use.initial, z)
    indices = (-risk).argsort(axis=1, kind="stable")[:, :2]
    # Kaynak sayısını sabit ikide tutan bu tanı yalnız iki adresli olayda puanlanır.
    ix = exam.kinds == "swap"
    true = exam.before != exam.after
    both = np.take_along_axis(true, indices, axis=1)[ix]
    freq = (-use.initial.sum(1, dtype=int)).argsort(axis=1, kind="stable")[:, :2]
    frequency = np.take_along_axis(true, freq, axis=1)[ix]
    return dict(pair=float(both.all(1).mean()), one=float(both[:, 0].mean()),
                recall=float(both.mean()), frequency=float(frequency.mean()),
                old_accuracy=float((use.old == exam.before).mean()))


def choose(pool, co, seen, risk, mode):
    """Bir havuzdan işaret başına tek soru. Gelecek yanıt ve gerçek harita yok."""
    if mode == "random":
        return pool[:, 0]
    if mode == "balanced":
        utility = (pool/(1.+seen[:, None, :])).sum(2)
    elif mode == "risk":
        bad = pool*risk[:, None, :]
        utility = 2*bad.max(-1)-bad.sum(-1)
    else:
        # Eş etkinliği iki yönde normalleştirerek yumuşak bir bağlantı tahmini kur.
        # Her soru için beklenen çıktıdaki toplam belirsizliği hesapla.
        s = co + 1.35*np.eye(N)
        p = np.exp(2.6*(s-s.max(2, keepdims=True)))
        for _ in range(6):
            p /= p.sum(2, keepdims=True)
            p /= p.sum(1, keepdims=True)
        y = np.einsum("bki,bij->bkj", pool, p)
        utility = (y*(1-y)).sum(-1)
    return pool[np.arange(len(pool)), utility.round(9).argmax(1)]


def pick_audit(pool, proposal, old, blind):
    if blind:
        return pool[:, 0]
    diff = np.count_nonzero(move(pool, proposal) != move(pool, old), axis=2)
    return pool[np.arange(len(pool)), diff.argmax(1)]


def write(old, tentative, ok, overwrite=False):
    """Yalnız değişen kaynak ve hedef çiftleri kalıcı yerel kayda girer."""
    edits = []
    for base, alt, take in zip(old, tentative, ok):
        idx = np.flatnonzero(alt != base) if take else np.array([], dtype=int)
        edits.append(np.stack((idx, alt[idx]), axis=1).astype(np.uint8).tobytes())
    packed = old.astype(np.uint8).tobytes()
    # Bağları yalnız baytlardan geri kur. Eğitim gözlemleri kayda girmez.
    previous = np.frombuffer(packed, np.uint8).reshape(old.shape).copy()
    current = previous.copy()
    for row, data in zip(current, edits):
        links = np.frombuffer(data, np.uint8).reshape(-1, 2)
        row[links[:, 0]] = links[:, 1]
    slots = np.array([len(buf)//2 for buf in edits])
    altered = (tentative != old).any(1)
    return Outcome(tentative, current, current if overwrite else previous,
                   slots, altered, altered & ~ok)


def learn(use, env, policy="main", budget=ASK, log=None):
    """Öneri güncellemeleri ilk kanıtlarla yapılır. Son dört yanıt yalnız denetimdir."""
    if not 0 <= budget <= ASK:
        raise ValueError("Soru sayısı 0 ile 12 arasında olmalı.")
    old = use.old
    z = np.take_along_axis(env.first, old[:, None, :], axis=2)
    if policy == "shuffle":
        z = np.roll(z, 1, axis=1)
    co = support(use.initial, z)
    seen = use.initial.sum(1, dtype=int)
    risk = location_score(use.initial, z)
    first_co = co.copy()
    mode = {"random":"random", "passive":"random", "balanced":"balanced", "risk":"risk"}.get(policy, "main")
    for t in range(budget):
        evidence = first_co if policy == "static" else co
        x = choose(use.pool[:, t], evidence, seen, risk, mode)
        obs = env.training(x, t)
        y = np.take_along_axis(obs, old, axis=1)
        if policy == "shuffle":
            y = np.roll(y, 1, axis=0)
        co += x[:, :, None]*y[:, None, :]
        seen += x
        if log is not None:
            log.append(("ask", x.copy(), obs.copy()))
    bonus = 0 if policy == "scratch" else 1.35
    links = assign(co + bonus*np.eye(N))
    proposal = np.take_along_axis(old, links, axis=1)
    advantage = np.zeros(len(old), dtype=int)
    for t in range(AUDIT):
        x = pick_audit(use.pool[:, ASK+t], proposal, old,
                       policy in ("blind_audit", "passive"))
        obs = env.audit(x, t)
        change = move(x[:, None], proposal).astype(int)-move(x[:, None], old)
        advantage += (change[:, 0]*obs).sum(1)
        if log is not None:
            log.append(("audit", x.copy(), obs.copy()))
    ok = (advantage >= 2) if policy != "noaudit" else np.ones(len(old), bool)
    return write(old, proposal, ok, overwrite=policy=="overwrite")


def assess(out, exam, base=None):
    """Dış değerlendirme. Gerçek değişimi yalnız bu aşamada etiketle."""
    actual = move(exam.x, exam.after)
    changed = np.any(actual != move(exam.x, exam.before), axis=2)
    hits = (move(exam.x, out.saved)*actual).sum(-1)
    prior_ok = (move(exam.x, out.old if base is None else base)==actual).all(-1)
    old_ok = (move(exam.replay, out.old)==move(exam.replay, exam.before)).all(-1)
    diff = exam.before != exam.after
    right = out.saved == exam.after
    def rate(v):
        return float(v.mean()) if v.size else 0.
    def score(mask):
        active = changed[mask]
        hit = hits[mask]
        prior = prior_ok[mask]
        wrong = active & ~prior
        return dict(cases=int(mask.sum()), divergence=int(active.sum()),
                    fixed=int((hit[active]==K).sum()), targeted=rate(hit[active]==K),
                    opportunities=int(wrong.sum()), corrected=int((hit[wrong]==K).sum()),
                    harmed=int((hit[prior]!=K).sum()), recovery=rate(hit[wrong]==K),
                    exact=rate(hit==K), f1=rate(hit)/K, stable=rate(hit[~active]==K),
                    restored=rate(right[mask].all(1)), recalled=rate(old_ok[mask]),
                    commits=rate(out.slots[mask] > 0), edits=rate(out.slots[mask]),
                    proposed=rate(out.changed[mask]), reverted=rate(out.rollback[mask]),
                    address=rate(right[mask][diff[mask]]))
    scores = {k:score(exam.kinds==k) for k in dict.fromkeys(KINDS)}
    scores["local"] = score(np.isin(exam.kinds, LOCAL))
    return scores


def retry(use, env, out, log, random=False):
    """Yalnız ilk denetimde geri çekilen öneriler. İlk denetim artık geçmiş veridir."""
    ix = np.flatnonzero(out.rollback)
    if not len(ix):
        return out
    old = use.old[ix]
    x = np.concatenate((use.initial[ix], np.stack([u[ix] for _,u,v in log], axis=1)), 1)
    y = np.concatenate((env.first[ix], np.stack([v[ix] for _,u,v in log], axis=1)), 1)
    z = np.take_along_axis(y, old[:, None, :], axis=2)
    co, seen, risk = support(x, z), x.sum(1, dtype=int), location_score(x, z)
    for t in range(RECHECK):
        pool = use.pool[ix, ASK+AUDIT+t]
        x = choose(pool, co, seen, risk, "random" if random else "main")
        obs = env.audit(x, AUDIT+t, ix)
        y = np.take_along_axis(obs, old, axis=1)
        co += x[:, :, None]*y[:, None, :]
        seen += x
    alt = np.take_along_axis(old, assign(co+1.35*np.eye(N)), axis=1)
    advantage = np.zeros(len(ix), dtype=int)
    for t in range(AUDIT):
        slot = AUDIT+RECHECK+t
        x = pick_audit(use.pool[ix, ASK+slot], alt, old, False)
        obs = env.audit(x, slot, ix)
        delta = move(x[:, None], alt).astype(int)-move(x[:, None], old)
        advantage += (delta[:, 0]*obs).sum(1)
    candidate = out.proposal.copy()
    candidate[ix] = alt
    ok = out.slots > 0
    ok[ix] = advantage >= 2
    return write(use.old, candidate, ok)


def localize_after(use, env, log, exam):
    """Sekiz ilk örneğe on iki sorguyu ekle. Denetim yanıtları kullanılmaz."""
    pre = locate(use, env.first, exam)
    raw = [(x, y) for label,x,y in log if label == "ask"]
    full = np.concatenate((use.initial, np.stack([x for x,y in raw], 1)), 1)
    answers = np.concatenate((env.first, np.stack([y for x,y in raw], 1)), 1)
    post = locate(use._replace(initial=full), answers, exam)
    z = np.take_along_axis(answers, use.old[:, None, :], axis=2)
    candidate = assign(support(full, z)+1.35*np.eye(N))
    real = exam.before != exam.after
    mask = np.isin(exam.kinds, LOCAL)
    mark = candidate != np.arange(N)
    tp = (mark[mask] & real[mask]).sum()
    return dict(**pre, post_pair=post["pair"], post_recall=post["recall"],
                detected=float(tp/real[mask].sum()),
                precision=float(tp/max(1,mark[mask].sum())),
                source_set=float((mark[mask] == real[mask]).all(1).mean()))


def history_stats(out, exam):
    """Gerçek değişen kaynaklar ve korunmuş bağlantılar yalnız burada sayılır."""
    ix = np.isin(exam.kinds, LOCAL)
    stable = exam.before[ix] == exam.after[ix]
    untouched = out.saved[ix] == exam.before[ix]
    return dict(preserved=float(untouched[stable].mean()),
                payload=float(2*out.slots[ix].mean()),
                updates=float(out.slots[ix].mean()),
                affected=int(ix.sum()), retried=int(out.rollback.sum()),
                retry_queries=int(out.rollback.sum()*(AUDIT+RECHECK)))


def average(values):
    if isinstance(values[0], dict):
        return {k:average([v[k] for v in values]) for k in values[0]}
    return float(np.mean(values))


def example(use, exam, main, final):
    """Kaliteye göre seçilmez. İlk iki adresli olay, ilk ayırt edici yeni girdi."""
    i = np.flatnonzero(exam.kinds=="swap")[0]
    original = move(exam.x, exam.before)
    current = move(exam.x, exam.after)
    j = np.flatnonzero((current[i] != original[i]).any(1))
    if not len(j):
        return {}
    j = j[0]
    def indices(z):
        return (np.flatnonzero(z[i, j])+1).tolist()
    return dict(x=indices(exam.x), before=indices(move(exam.x,use.old)),
                proposed=indices(move(exam.x, main.proposal)), after=indices(move(exam.x,main.saved)),
                retry=indices(move(exam.x,final.saved)), correct=indices(current),
                reverted=bool(main.rollback[i]), edits=int(main.slots[i]))


def run_seed(seed):
    use, training, exam = world(seed)
    env = interact(seed, use, training, exam.after)
    log = []
    main = learn(use, env, log=log)
    out = {"D_main":main, "D_before":write(use.old, use.old, np.zeros(len(use.old),bool))}
    for style in ("random", "balanced", "risk", "static", "noaudit", "overwrite",
                  "scratch", "shuffle", "blind_audit", "passive"):
        out["D_"+style] = learn(use, env, style)
    for n in (0, 4, 8):
        out["D_"+str(n)] = learn(use, env, budget=n)
    for rand, name in [(False,"D_retry"), (True,"D_retry_random")]:
        out[name] = retry(use, env, main, log, rand)
    arms = {name:assess(res, exam, use.old) for name,res in out.items()}
    arms.update(A=localize_after(use, env, log, exam), B=history_stats(main, exam),
                C=chunks(seed))
    # Soru havuzları, eski bellek ve sınav aynı. Yalnız yeni ortamın gürültüsü değişir.
    for style in ("main","random"):
        trials = []
        for r in range(1, REPEATS+1):
            other = interact(seed, use, training, exam.after, r)
            trials.append(assess(learn(use, other, style), exam, use.old))
        arms["D_"+style+"_noise"] = average(trials)
    if set(arms) != set(MODES):
        raise ValueError("Ölçüm grubu eksik.")
    return dict(seed=seed, arms=arms, sample=example(use, exam, main, out["D_retry"]))


def decide(rows):
    """Bir bağımsız birim bir dünyadır. Aynı dünyanın gürültü tekrarları tek oy alır."""
    contrasts = {}
    def data(path):
        out = []
        for row in rows:
            v = row["arms"]
            for key in path.split("."):
                v = v[key]
            out.append(v)
        return np.asarray(out, dtype=float)

    def atleast(path, threshold):
        return bool(data(path).mean() >= threshold-1e-12)

    def atmost(path, threshold):
        return bool(data(path).mean() <= threshold+1e-12)

    def gain(name, left, right, threshold, paired=True):
        delta = data(left)-data(right)
        wins = int((delta>1e-12).sum())
        contrasts[name] = dict(pp=round(100*float(delta.mean()), 5), wins=wins)
        return bool(delta.mean() >= threshold-1e-12 and (not paired or wins*4 >= 3*len(rows)))

    def better(name, other, cut):
        return gain(name, "D_main.local.recovery", "D_"+other+".local.recovery", cut)

    flags = {}
    flags["A_ilk_ipucu"] = all([atleast("A.recall", .35),
        gain("siklik", "A.recall", "A.frequency", .15)])
    flags["A_yer"] = all([atleast("A.source_set", .60), atleast("A.precision", .80),
                            atleast("A.detected", .75)])
    flags["B_koruma"] = all([atleast("B.preserved", .98),
        gain("eski_beceri", "D_main.local.recalled", "D_overwrite.local.recalled", .15),
        gain("eski_kayip", "D_main.local.recalled", "D_before.local.recalled", -.01, False)])
    flags["B_yerel"] = all([atmost("B.updates", 4), atleast("D_main.local.restored", .55),
                             atleast("D_main.local.stable", .95)])
    flags["C_parcalar"] = all([gain("tek_hareket", "C.learned", "C.atomic", .10),
                                 gain("rastgele_parca", "C.learned", "C.random", .10),
                                 atleast("C.learned_5", .15), atleast("C.learned_6", .35)])
    flags["C_duz"] = gain("duz_yollar", "C.flat_learned", "C.flat_atomic", -.05, False)
    flags["D_duzeltme"] = all([atleast("D_main.local.recovery", .60),
        atleast("D_main.swap.recovery", .60), better("karisik", "shuffle", .30)])
    flags["D_secim"] = all([better("rastgele_soru", "random", .08),
                             better("dengeli", "balanced", .05)])
    flags["D_ardisik"] = better("donmus", "static", .03)
    flags["D_tekrar"] = gain("gurultu", "D_main_noise.local.recovery",
                              "D_random_noise.local.recovery", .05)
    flags["D_denetim"] = all([atmost("D_main.temporary.commits", .10),
        atmost("D_main.same.commits", .05),
        gain("gecici", "D_noaudit.temporary.commits", "D_main.temporary.commits", .30)])
    flags["D_denetim_bedeli"] = gain("kabul_bedeli", "D_main.local.recovery",
                                     "D_noaudit.local.recovery", -.10, False)
    flags["D_ikinci_tur"] = all([gain("yeniden", "D_retry.local.recovery",
                                      "D_main.local.recovery", .03),
                                  atmost("D_retry.temporary.commits", .10),
                                  atmost("D_retry.same.commits", .05)])
    flags["D_ikinci_secim"] = gain("ikinci_soru", "D_retry.local.recovery",
                                   "D_retry_random.local.recovery", .03)
    return dict(checks=flags, contrasts=contrasts)


def summarize(rows):
    if not rows or any(set(row["arms"]) != set(MODES) for row in rows):
        raise ValueError("Eksik ölçüm grubu.")
    means = average([r["arms"] for r in rows])
    # Aynı sayıda işaret vardır. Ayırt edici sorgu sayıları başlangıçtan başlangıca değişir.
    totals = {}
    for key in MODES:
        if not key.startswith("D_") or key.endswith("_noise"):
            continue
        totals[key] = {}
        for kind in ("local", "swap", "cycle", "double", "far", "same", "temporary"):
            trials = [r["arms"][key][kind] for r in rows]
            item = {k:sum(q[k] for q in trials) for k in
                    ("cases", "divergence", "fixed", "opportunities", "corrected", "harmed")}
            for k in ("commits", "proposed", "reverted", "restored"):
                item[k] = sum(round(q[k]*q["cases"]) for q in trials)
            totals[key][kind] = item
    return dict(n=len(rows), table=means, totals=totals, decision=decide(rows))


def show(name, panel):
    t, totals = panel["table"], panel["totals"]
    a, b, c = (t[k] for k in ("A","B","C"))
    print("\n", name.upper(), "·", panel["n"], "başlangıç")
    print("A · ilk iki konumda değişen kaynak payı · ilk / sonra / sıklık",
          *(f"{a[k]:.3f}" for k in ("recall","post_recall","frequency")))
    print("A · değişen kaynakların tam kümesi / kesinlik / duyarlılık",
          *(f"{a[k]:.3f}" for k in ("source_set","precision","detected")))
    print(f"B · sağlam bağlantı koruma %{100*b['preserved']:.2f} · ortalama {b['updates']:.2f} değişim")
    print("B · eski beceride tam isabet · önce / yerel / üzerine yaz",
          *(f"{t[k]['local']['recalled']:.3f}" for k in ("D_before","D_main","D_overwrite")))
    print("C · 4, 5, 6 adım / ortalama / adaylarda var / düz rastgele yollarda başarı")
    for k in ("learned","atomic","random"):
        print(f"{k:10}", *(f"{c[v]:.3f}" for v in (k+"_4",k+"_5",k+"_6",k,k+"_coverage","flat_"+k)))
    print("D · eski yanlışları düzeltme / değişmez sorgular / tam harita / geçici değişimi yazma")
    for k in MODES[3:]:
        d = t[k]
        print(f"{k:18}", *(f"{d['local'][f]:.3f}" for f in ("recovery","stable","restored")),
              f"{d['temporary']['commits']:.3f}")
    print("D · düzeltilen / başlangıçta yanlış olan ayırt edici sorgular · doğruyken bozulan")
    for k in ("D_main", "D_random", "D_noaudit", "D_retry", "D_retry_random"):
        d = totals[k]["local"]
        print(f"{k:18}", d["corrected"], "/", d["opportunities"], "·", d["harmed"])
    print("D · iki adres / üçlü çevrim / iki takas / tüm haritada değişim")
    for k in ("D_main","D_random","D_retry"):
        print(f"{k:18}", *(f"{t[k][j]['recovery']:.3f}" for j in LOCAL+("far",)))
    for k in ("D_main","D_retry"):
        d = totals[k]["temporary"]
        print(k, "geçici · ilk öneri veya son öneri / yazma / olay sayısı",
              d["proposed"], d["commits"], d["cases"])
    print(f"İkinci tura giren olay / başlangıç {b['retried']:.2f} · ek soru / başlangıç {b['retry_queries']:.2f}")
    for k, v in panel["decision"]["checks"].items():
        print(f"{k:23}", "geçti" if v else "geçmedi")
    print("Eşlenik fark (puan) ve üstün başlangıç sayısı")
    for k,v in panel["decision"]["contrasts"].items():
        print(f"{k:23} {v['pp']:+7.2f}   {v['wins']}/{panel['n']}")


def run(quick=False):
    start = perf_counter()
    seeds = DEV if quick else SCAN+TEST
    rows = []
    for i, seed in enumerate(seeds, 1):
        r = run_seed(seed)
        rows.append(r)
        d = r["arms"]
        print(f"{i:2}/{len(seeds)} · {seed} · düzeltme · seçilen / rastgele / ikinci tur",
              *(f"%{100*d[k]['local']['recovery']:.1f}" for k in ("D_main","D_random","D_retry")),
              "· geçici değişimden kalıcı yazma", round(4*d["D_main"]["temporary"]["commits"]),
              "/ 4", flush=True)
    panels = [("prova",rows)] if quick else [("tarama",rows[:len(SCAN)]),
                                              ("dogrulama",rows[len(SCAN):])]
    results = {k:summarize(group) for k,group in panels}
    for k,panel in results.items():
        show(k,panel)
    sample = panels[-1][1][0]["sample"]
    if sample:
        print("\nİlk iki adresli değişimin ilk ayırt edici sınav sorusu")
        for k, label in zip(("x","before","proposed","after","retry","correct"),
                            ("Girdi","İlk yanıt","Yeni öneri","Denetim sonrası","İkinci tur sonrası","Gerçek sonuç")):
            print(f"{label:22}", sample[k])
    return dict(revision=REV, complete=not quick, numpy=np.__version__, scipy=scipy_version,
                runs=rows, results=results, seconds=round(perf_counter()-start, 3))


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="Yalnız iki geliştirme başlangıcı")
    parser.add_argument("--out", help="Yeni yerel JSON dosyası")
    args = parser.parse_args()
    result = run(args.quick)
    if args.out:
        with open(args.out, "x", encoding="utf-8") as f:
            json.dump(result, f, allow_nan=False, ensure_ascii=False, indent=1)
