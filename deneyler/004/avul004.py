"""AVUL 004 R1 · Ortak ilişkiden görülmemiş işlem dizisine. CPU ve NumPy."""
from collections import namedtuple
from itertools import combinations
import json
from time import perf_counter
import numpy as np

REV = "AVUL_004_R1"
DEV = (4001, 4003)
SCAN = (4111, 4127, 4153, 4177, 4201, 4217, 4241, 4261)
TEST = (4313, 4337, 4357, 4391, 4421, 4441, 4463, 4481)
META = (4019, 4027, 4049, 4057, 4073, 4079)
N, K, OPS = 24, 5, 6
BLOCKS, WIDTH = 40, 3
DIMS = ((24, 32), (32, 48), (48, 48))
SINGLE = ((64, 72),)
TASKS = ("eski", "tek", "tanidik", "ikili", "uclu", "kuralsiz")
MODES = ("birlesik", "once", "butce_iz", "yeniden", "sil", "son", "rastgele", "uyum", "ters_deger",
         "ters_akis", "tum", "yakin", "tek_adim", "baglam_yok", "ters_sira",
         "karisik", "dogrudan", "cok", "tek_merkez", "eksik_1", "eksik_2", "eksik_3")
# Öğrenci yalnız sol sütunları görür. Sınav hedefleri ayrı kalır.
Events = namedtuple("Events", "x a b")
Query = namedtuple("Query", "x ops context")
World = namedtuple("World", "events lesson tests blind")
SHOTS = (1, 2, 4, 8)
CURVE = (8, 16, 24, 40)
MAIN = 24
BLIND = ("birlesik", "uyum", "rastgele", "karisik", "cok", "tek_merkez", "dogrudan", "tum")


def groups(rng, count, used):
    """Her giriş kümesini yalnız bir bölüme ayır. Eşli bağlamlar aynı girdiyi paylaşır."""
    out = np.zeros((count, N), np.float64)
    for i in range(count):
        while True:
            idx = tuple(sorted(map(int, rng.choice(N, K, replace=False))))
            if idx not in used:
                used.add(idx)
                out[i, list(idx)] = 1
                break
    return out


def topk(scores):
    pick = np.argsort(-scores, axis=1, kind="stable")[:, :K]
    out = np.zeros(scores.shape, np.float64)
    np.put_along_axis(out, pick, 1., axis=1)
    return out


def move(x, maps):
    # Her satıra bir hedef sıralaması uygulanır.
    out = np.zeros_like(x)
    np.put_along_axis(out, maps, x, axis=1)
    return out


def sense(y, rng, swaps):
    """Eleman sayısını değiştirmeden aynı sayıda yanlış ekle ve doğruyu gizle."""
    old = np.where(y, rng.random(y.shape), 2).argsort(axis=1)
    new = np.where(y, 2, rng.random(y.shape)).argsort(axis=1)
    z = y.copy()
    rows, j = np.where(np.arange(K)[None, :] < np.asarray(swaps).reshape(-1, 1))
    z[rows, old[rows, j]] = 0
    z[rows, new[rows, j]] = 1
    return z


def observations(x, clean, rng):
    # Bazı yalancı gözlemler iki duyuda da tekrarlanabilir.
    n = len(x)
    noise = rng.choice([0, 1, 2, 4], n, p=[.24, .30, .22, .24])
    a = sense(clean, rng, noise)
    b = sense(clean, rng, noise)
    shared = rng.random(n) < .18
    b[shared] = a[shared]
    return Events(x, a, b)


def sequence(q, direction):
    return np.where(direction[q.context, None], q.ops[:, ::-1], q.ops)


def apply_maps(x, ops, maps):
    for k in ops.T:
        x = move(x, maps[k])
    return x


def make_world(seed):
    rng = np.random.default_rng(seed)
    used = set()
    maps = np.stack([rng.permutation(N) for _ in range(OPS)])
    direction = rng.permutation([False, True])
    ids = rng.permutation(OPS).tolist()
    unseen = [(ids[i], ids[(i+1) % OPS]) for i in range(OPS)]
    seen = [p for p in combinations(range(OPS), 2) if p not in unseen and p[::-1] not in unseen]
    triples = [(ids[i], ids[(i+1) % OPS], ids[(i+2) % OPS]) for i in range(OPS)]

    def atomic(n):
        x = groups(rng, OPS*n, used)
        ops = np.repeat(np.arange(OPS), n)[:, None]
        q = Query(x, ops, np.zeros(len(x), int))
        return q, apply_maps(x, ops, maps)

    def trials(pairs, n):
        # Her aynı girdi ve dizi, iki bağlamda da sınanır. İpuçları hedefi içermez.
        orders = np.repeat(np.array(pairs, int), n, axis=0)
        orders[1::2] = orders[1::2, ::-1].copy()
        x = groups(rng, len(orders), used)
        q = Query(np.repeat(x, 2, axis=0), np.repeat(orders, 2, axis=0),
                  np.tile([0, 1], len(x)))
        return q, apply_maps(q.x, sequence(q, direction), maps)

    old = atomic(BLOCKS*WIDTH)
    ev = observations(old[0].x, old[1], rng)
    events = Events(*(a.reshape(OPS, BLOCKS, WIDTH, N) for a in ev))
    q, y = trials(seen, 10)
    lesson = (q, sense(y, rng, rng.integers(0, 3, len(y))))
    tests = dict(eski=old, tek=atomic(48), tanidik=trials(seen, 16),
                 ikili=trials(unseen, 48), uclu=trials(triples, 48))
    # Aynı girdilerde, bileşimle ilgisiz ve daha önce görülmemiş sonuç kuralı.
    pair_q = tests["ikili"][0]
    free = np.stack([rng.permutation(N) for _ in range(len(unseen)*2)])
    codes = np.repeat(np.arange(len(unseen)),len(pair_q.x)//len(unseen))*2 + pair_q.context
    tests["kuralsiz"] = pair_q, move(pair_q.x, free[codes])
    return World(events, lesson, tests, hidden_symbols(rng,used,maps,unseen))


def outer(x, y):
    return (x-K/N).T @ (y-K/N)


def mapping(s):
    """Bağımsız skorları bire bir eşleştir. Eşitlikte satır, sonra sütun sırası."""
    order = np.argsort(-s.ravel(), kind="stable")
    used = set()
    perm = np.full(N, -1, np.int16)
    for a in order:
        i, j = divmod(int(a), N)
        if perm[i]<0 and j not in used:
            perm[i] = j
            used.add(j)
            if len(used)==N:
                break
    return perm.astype(np.uint8)


def features(obs, cov, counts):
    """Yalnız geçmiş kayıtlarla o anki iki duyuyu kullan."""
    x, a, b = obs
    agree = (a*b).sum(1)/K
    prediction = topk((x-K/N) @ cov)
    support = ((a+b)*prediction).sum(1)/(2*K)
    rarity = (x/(counts+1)).sum(1)/K
    confidence = np.minimum(1, counts.sum()/(K*12))
    return np.column_stack((np.ones(len(x)), agree, support, rarity, agree*support,
                            agree*rarity, confidence*support, confidence*agree))


def fit_balance(seeds=META):
    """Önceki dünyalarda kayıt eklemenin gelecekteki gözlem isabetine etkisini öğren."""
    xx, yy = [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        for _ in range(16):
            perm = rng.permutation(N)
            x = groups(rng, 96, set())
            z = observations(x, x[:, perm], rng)
            for t in (2, 6, 12, 20, 32, 45, 56, 68):
                hist = z.x[:t]
                cov = outer(hist, (z.a[:t]+z.b[:t])/2)
                obs = Events(*(v[t:t+WIDTH] for v in z))
                # Aynı geçmişin üç dalına birer aday ekle. Sonraki 20 olay yalnız hedef.
                px, py = z.x[t+WIDTH:t+WIDTH+20], z.a[t+WIDTH:t+WIDTH+20]
                def score(mat):
                    return float(np.sum(topk((px-K/N) @ mat)*py)/(len(px)*K))
                before = score(cov)
                f = features(obs, cov, hist.sum(0))
                gains = [score(cov+outer(xi[None], (ai+bi)[None]/2))-before
                         for xi, ai, bi in zip(*obs)]
                xx.extend(f-f.mean(0))
                yy.extend(gains-np.mean(gains))
    x = np.array(xx)
    w = np.linalg.solve(x.T@x + .08*np.eye(x.shape[1]), x.T@np.array(yy))
    w.setflags(write=False)
    return w


def select(events, policy, w, seed):
    """Bir adımda üç adaydan birini tut. 'tum' sınırsız başvuru koludur."""
    rng = np.random.default_rng(seed+201000)
    if policy=="rastgele":
        random_choices = rng.integers(WIDTH, size=(OPS,BLOCKS))
    if policy=="tum":
        return Events(*(z.reshape(OPS, -1, N) for z in events))
    if policy=="karisik":
        # Önce aynı olayları seç. Yalnız saklanan sonuç çiftlerinin sırasını boz.
        kept = select(events, "birlesik", w, seed)
        idx = np.stack([rng.permutation(kept.x.shape[1]) for _ in range(OPS)])
        def mix(v):
            return v[np.arange(OPS)[:, None], idx]
        return Events(kept.x, mix(kept.a), mix(kept.b))
    if policy=="ters_akis":
        events = Events(*(v[:, ::-1] for v in events))
    selected = []
    for op in range(OPS):
        cov, counts = np.zeros((N, N)), np.zeros(N)
        winners = []
        for i in range(events.x.shape[1]):
            obs = Events(*(v[op,i] for v in events))
            if policy=="son":
                j = WIDTH-1
            elif policy=="rastgele":
                j = int(random_choices[op,i])
            elif policy=="uyum":
                j = int(np.argmax((obs.a*obs.b).sum(1)))
            else:
                gain = features(obs, cov, counts) @ w
                j = int(np.argmin(gain) if policy=="ters_deger" else np.argmax(gain))
            x, a, b = [v[j] for v in obs]
            cov += np.outer(x-K/N, (a+b)/2-K/N)
            counts += x
            winners.append(j)
        selected.append(winners)
    return Events(*(v[np.arange(OPS)[:,None], np.arange(events.x.shape[1]), np.array(selected)]
                    for v in events))


def evidence(ev):
    return np.stack([outer(x,(a+b)/2) for x,a,b in zip(*ev)])


def codebook(seed, dims):
    rng = np.random.default_rng(seed+711000)
    return [(rng.choice(np.array([-1, 1],np.int8), (N,d)),
             rng.choice(np.array([-1, 1],np.int8), (N,h))) for d,h in dims]


def encode(s, seed, dims):
    # Her merkez aynı deneyin iki tarafını farklı sabit işaretlerle temsil eder.
    return tuple(np.packbits((a.T @ s @ b) >= 0).tobytes()
                 for a,b in codebook(seed,dims))


def decode(packs, seed, dims, skip=-1):
    scores = np.zeros((OPS,N,N))
    for i,(packet,(a,b)) in enumerate(zip(packs, codebook(seed,dims))):
        if i==skip:
            continue
        signs = np.unpackbits(np.frombuffer(packet, dtype=np.uint8))
        signs = signs.reshape(OPS,a.shape[1],b.shape[1]).astype(float)*2-1
        scores += a @ signs @ b.T
    return scores


State = namedtuple("State", "kind payload order seed missing")
# Yalnız durumun baytları ve sabit program sınava girer. Alıştırma cevabı taşınmaz.


def pack_examples(ev):
    return np.packbits(np.stack(ev).astype(np.uint8)).tobytes()


def unpack_examples(data):
    return Events(*np.unpackbits(np.frombuffer(data,dtype=np.uint8))
                  .reshape(3, OPS, -1, N).astype(float))


def retrieve(x, ops, ev):
    """Yakın beş örneği ortak üyelerin karesiyle ağırlıklandır, sonra adımları zincirle."""
    for col in ops.T:
        y = np.zeros_like(x)
        for i in np.unique(col):
            rows = col==i
            sim = x[rows] @ ev.x[i].T
            ids = np.argsort(-sim,axis=1,kind="stable")[:,:5]
            wt = np.take_along_axis(sim,ids,axis=1)**2
            vote = (ev.a[i]+ev.b[i])[ids]
            y[rows] = topk(np.einsum('ij,ijk->ik',wt,vote))
        x = y
    return x


def quotas():
    # 16 üçlü gözlem, her biri 3 × 24 bit. Hangi işleme kaç yer ayrıldığı sabit.
    return (3,3,3,3,2,2)


def materialize(state):
    """Bir sınama bloğu için geçici okuma görünümü. Arşivde ikinci bir kopya yok."""
    kind,payload,_,seed,missing = state
    if kind=="yakin":
        return None, unpack_examples(payload[0])
    if kind=="yeniden":
        s = evidence(unpack_examples(payload[0]))
        return np.stack([mapping(z) for z in s]), None
    if kind=="butce_iz":
        pieces = [np.unpackbits(np.frombuffer(b,np.uint8)).reshape(3,-1,N).astype(float)
                  for b in payload]
        return np.stack([mapping(outer(x,(a+b)/2)) for x,a,b in pieces]), None
    if kind=="sil":
        return None, None
    if kind in ("cok","tek_merkez"):
        s = decode(payload,seed,DIMS if kind=="cok" else SINGLE,missing)
    elif kind=="dogrudan":
        s = np.frombuffer(payload[0],np.int8).reshape(OPS,N,N).astype(float)
    else:
        maps = np.frombuffer(payload[0],np.uint8).reshape(OPS,N)
        return maps, unpack_examples(payload[1]) if kind=="once" else None
    return np.stack([mapping(z) for z in s]), None


def execute(state, x, ops, view):
    maps, trace = view
    if state.kind=="sil":
        return x.copy()
    if state.kind=="yakin":
        return retrieve(x, ops, trace)
    if state.kind=="tek_adim":
        ops = ops[:, -1:]
    out = apply_maps(x,ops,maps)
    if trace is not None:
        # Kısa süreli bellek, tam giriş eşleşmesinde son gözlemi döndürür.
        if ops.shape[1]==1:
            for i in range(OPS):
                rows = np.flatnonzero(ops[:,0]==i)
                src, target = np.where(x[rows] @ trace.x[i].T == K)
                out[rows[src]] = trace.a[i,target]
    return out


def learn_order(state, lesson):
    """İki yönün yalnız gürültülü SON gözlemi açıklama puanını karşılaştır."""
    q, y = lesson
    view = materialize(state)
    direct = execute(state,q.x,q.ops,view)
    reverse = execute(state,q.x,q.ops[:,::-1],view)
    advantage = ((reverse-direct)*y).sum(1)
    return bytes(int(advantage[q.context==c].sum()>0) for c in (0,1))


def train(mode, ev, lesson, seed):
    """Ölçülen kalıcı yük. Tüm kör sınamalar eğitim tamamlandıktan sonra yapılır."""
    s = evidence(ev)
    missing = -1
    if mode=="sil":
        return State("sil",(),b"",seed,missing)
    if mode in ("yakin","yeniden"):
        kind,payload = mode,(pack_examples(ev),)
    elif mode=="butce_iz":
        kind = mode
        payload = tuple(np.packbits(np.stack([v[i,-n:] for v in ev]).astype(np.uint8)).tobytes()
                        for i,n in enumerate(quotas()))
    elif mode=="dogrudan":
        scale = np.maximum(abs(s).max((1,2),keepdims=True),1e-9)
        kind,payload = mode,(np.rint(127*s/scale).astype(np.int8).tobytes(),)
    elif mode in ("cok","tek_merkez") or mode.startswith("eksik_"):
        kind = "tek_merkez" if mode=="tek_merkez" else "cok"
        payload = encode(s, seed, SINGLE if kind=="tek_merkez" else DIMS)
        if mode.startswith("eksik_"):
            missing = int(mode[-1])-1
    else:
        kind = mode
        payload = (np.stack([mapping(z) for z in s]).tobytes(),)
        if mode=="once":
            payload += (pack_examples(ev),)
    st = State(kind,payload,b"",seed,-1)
    order = learn_order(st, lesson)
    if mode=="baglam_yok":
        order = bytes([0,0])
    if mode=="ters_sira":
        order = bytes(1-v for v in order)
    if missing>=0:
        # Arıza öğrenme bittikten sonra oluşur. Eksik merkezin verisi okunamaz.
        payload = tuple(b'' if i==missing else p for i,p in enumerate(payload))
    return State(kind,payload,order,seed,missing)


def predict(state, q, view=None):
    order = np.frombuffer(state.order,np.uint8) if state.order else np.zeros(2,bool)
    return execute(state,q.x,sequence(q,order),materialize(state) if view is None else view)


def evaluate(state, tests):
    view = materialize(state)
    result = {}
    for name,(q,y) in tests.items():
        out = predict(state,q,view)
        correct = np.sum(out*y,axis=1).astype(int)
        assert np.all(out.sum(1)==K)
        row = dict(n=len(y), hit=int(correct.sum()), exact=int(np.sum(correct==K)))
        if q.ops.shape[1]>=2:
            # Aynı girdi ve komutlarda yalnız bağlam değiştiğinde, iki cevabı da bil.
            distinct = np.any(y[::2]!=y[1::2],axis=1)
            row["pairs"] = int(distinct.sum())
            row["both"] = int(np.sum(distinct & (correct[::2]==K) & (correct[1::2]==K)))
        result[name] = row
    return result


def hidden_symbols(rng, used, maps, unseen):
    """İşaretler yalnız aynı gösterimleri bir arada tutar. Cevap ayrı yapıda."""
    keys = [pair for i,j in unseen for pair in ((i,j),(j,i))]
    laws = [maps[j][maps[i]] for i,j in keys]
    laws += [rng.permutation(N) for _ in keys]
    labels = np.array(keys+[(-1,-1)]*len(keys))
    idx = rng.permutation(len(laws))
    laws, labels = np.array(laws)[idx], labels[idx]
    def examples(n):
        x = groups(rng,len(laws)*n,used)
        y = move(x,np.repeat(laws,n,axis=0))
        return x,y
    a,b = examples(8)
    b = sense(b,rng,rng.integers(1,3,len(a)))
    x,y = examples(24)
    return ((a.reshape(-1,8,N),b.reshape(-1,8,N),x.reshape(-1,24,N)),
            (labels,y.reshape(-1,24,N)))


def blind_guess(state, signals):
    """İşlem adları, gerçek sıra, sınav çıktıları ve yenilik bayrağı alınmaz."""
    demo, obs, queries = signals
    maps,_ = materialize(state)
    if maps is None:
        raise ValueError("Bu sınama bir ilişki tablosu gerektirir.")
    # Kullanılabilen altı hareketin tekrarsız 30 sıralı çiftinin hepsini sına.
    candidates = np.array([(i,j) for i in range(OPS) for j in range(OPS) if i!=j])
    combined = np.array([maps[j][maps[i]] for i,j in candidates])
    inv = np.argsort(combined,axis=1)
    pred = np.take(demo, inv, axis=-1)  # işaret × gösterim × aday × hedef
    score = (pred * obs[:,:,None,:]).sum(-1).cumsum(1)
    result = {}
    for n in SHOTS:
        values = score[:,n-1,:] / (n*K)
        ranks = np.argsort(-values, axis=1, kind="stable")
        ix = np.arange(len(values))
        best, second = ranks[:,0], ranks[:,1]
        accept = ((values[ix,best]>=.58) & (values[ix,best]-values[ix,second]>=.075))
        answer = np.take_along_axis(queries, inv[best,None,:], axis=2)
        result[n] = (candidates[best], answer, accept)
    return result


def blind_score(state, signals, truth, baselines=False):
    guesses = blind_guess(state, signals)
    labels,y = truth
    known = labels[:,0]>=0
    demo,obs,x = signals
    result = {}
    for n,(codes,guess,take) in guesses.items():
        matched = np.all(codes==labels,axis=1)
        hit = (guess*y).sum(-1)
        info = dict(known=int(known.sum()),unknown=int((~known).sum()),
                    correct=int(matched.sum()),accepted=int(take[known].sum()),
                    correct_accepted=int((take & matched).sum()),
                    false_accept=int(take[~known].sum()),
                    f1=float(hit[known].mean()/K),exact=float((hit[known]==K).mean()),
                    novel_f1=float(hit[~known].mean()/K))
        if baselines:
            # Aynı gösterimlerden sırayı varsaymadan doğrudan yeni harita öğren.
            direct = np.stack([mapping(outer(a[:n],b[:n])) for a,b in zip(demo,obs)])
            out = np.take_along_axis(x,np.argsort(direct)[:,None,:],axis=2)
            sim = x @ demo[:,:n,:].transpose(0,2,1)
            near = np.take_along_axis(obs[:,:n,:],sim.argmax(2)[:,:,None],axis=1)
            info["direct"] = float((out[known]*y[known]).sum(-1).mean()/K)
            info["copy"] = float((near[known]*y[known]).sum(-1).mean()/K)
        info["accepted_exact"] = float(((hit[known]==K) & take[known,None]).mean())
        info["accepted_f1"] = float((hit[known]*take[known,None]).mean()/K)
        result[str(n)] = info
    return result


def budget_slice(world, blocks):
    start = world.events
    events = Events(*(z[:,:blocks] for z in start))
    q,y = world.tests['eski']
    idx = np.arange(len(y)).reshape(OPS,-1)[:,:blocks*WIDTH].ravel()
    old = (Query(*(a[idx] for a in q)),y[idx])
    tests = dict(world.tests, eski=old)
    return events, tests


def run_seed(seed, w):
    world = make_world(seed)
    training = {}
    events, tests = budget_slice(world,MAIN)
    policies = ("birlesik","son","rastgele","uyum","ters_deger","ters_akis","tum","karisik")
    for p in policies:
        training[p] = select(events,p,w,seed)
    arms = {}
    for mode in MODES:
        ev = training.get(mode, training["birlesik"])
        st = train(mode,ev,world.lesson,seed)
        params = sum(map(len,st.payload))+len(st.order)
        dims = DIMS if st.kind=="cok" else SINGLE if st.kind=="tek_merkez" else ()
        codes = sum(N*(a+b) for a,b in dims)
        arms[mode] = dict(tasks=evaluate(st,tests), archive=params, codebook=codes,
                          accepted=int(OPS*ev.x.shape[1]), order=list(st.order))
        if mode in BLIND:
            arms[mode]["blind"] = blind_score(st,*world.blind,baselines=(mode=="birlesik"))
    # A · Birleşik kolun seçtiği ve elediği örnekler ayrı ölçülür.
    q,y = tests["eski"]
    mask = np.zeros(len(y),bool)
    for i,x in enumerate(training["birlesik"].x):
        rows = np.flatnonzero(q.ops[:,0]==i)
        mask[rows] = (q.x[rows] @ x.T == K).any(1)
    assert mask.sum()==OPS*MAIN
    retention = {}
    for mode in ("once","birlesik","butce_iz","yeniden"):
        st = train(mode,training["birlesik"],world.lesson,seed)
        hit = np.sum(predict(st,q)*y,axis=1)
        retention[mode] = dict(kept=float(hit[mask].mean()/K),
                               skipped=float(hit[~mask].mean()/K))
    curve = {}
    for size in CURVE:
        ev, limits = budget_slice(world,size)
        curve[str(size)] = {}
        for mode in ("birlesik","uyum","rastgele","son","tum"):
            if size==MAIN:
                d = arms[mode]["tasks"]
            else:
                selected = select(ev,mode,w,seed)
                student = train(mode,selected,world.lesson,seed)
                d = evaluate(student,{k:limits[k] for k in ("ikili","uclu")})
            curve[str(size)][mode] = {k:d[k] for k in ("ikili","uclu")}
    return dict(seed=seed, arms=arms, curve=curve, retention=retention)


def scores(q):
    d=dict(f1=q['hit']/(K*q['n']), exact=q['exact']/q['n'])
    if "pairs" in q:
        d["both"]=q["both"]/max(1,q["pairs"])
    return d


def table(rows):
    out={}
    for mode in MODES:
        arms=[row["arms"][mode] for row in rows]
        z={k:arms[0][k] for k in ("archive","codebook","accepted")}
        for task in TASKS:
            s=[scores(a["tasks"][task]) for a in arms]
            z[task]={k:round(float(np.mean([x[k] for x in s])),6) for k in s[0]}
        out[mode]=z
    return out


def average(v):
    return round(float(np.mean(list(v))), 6)


def summarize(rows):
    tab = table(rows)
    blind = {}
    for mode in BLIND:
        line = {}
        for n in SHOTS:
            group = [row["arms"][mode]["blind"][str(n)] for row in rows]
            part = {k:average(x[k] for x in group) for k in group[0]}
            for key in ("correct","accepted","correct_accepted","false_accept"):
                denom = "unknown" if key=="false_accept" else "known"
                part[key] = average(x[key]/x[denom] for x in group)
            line[str(n)] = part
        blind[mode] = line
    curve = {}
    for size, modes in rows[0]["curve"].items():
        curve[size] = {m:{t:average(scores(r["curve"][size][m][t])["f1"] for r in rows)
                          for t in ("ikili","uclu")} for m in modes}
    retention = {m:{k:average(row["retention"][m][k] for row in rows) for k in v}
                 for m,v in rows[0]["retention"].items()}
    return dict(table=tab,blind=blind,curve=curve,retention=retention)


def decide(rows, summary):
    """Başlangıçlar eşleştirilir. İşaretler ve sorgular bağımsız tekrar sayılmaz."""
    t = summary['table']
    def val(row, mode, task):
        return scores(row["arms"][mode]["tasks"][task])["f1"]
    def contrast(left, right, task):
        diff = np.array([val(row,left,task)-val(row,right,task) for row in rows])
        return dict(pp=round(float(100*diff.mean()),5),wins=int((diff>0).sum()),
                    avg_abs_pp=round(float(100*abs(diff).mean()),5))
    pairs = {key:contrast("birlesik",key,"ikili") for key in
             ("son","rastgele","uyum","ters_akis","ters_deger","tum","yakin",
              "baglam_yok","karisik","tek_adim","ters_sira","butce_iz")}
    pairs['uc_yakin'] = contrast('birlesik','yakin','uclu')
    pairs['uc_karisik'] = contrast('birlesik','karisik','uclu')
    pairs['c_tek'] = contrast('cok','tek_merkez','ikili')
    pairs['c_dogrudan'] = contrast('cok','dogrudan','ikili')
    def leads(key, margin):
        z = pairs[key]
        return z['pp']>=margin and z['wins']>=.75*len(rows)
    def shot(row, n):
        return row['arms']['birlesik']['blind'][str(n)]
    for base in ("direct","copy"):
        delta = np.array([shot(r,4)["accepted_f1"]-shot(r,4)[base] for r in rows])
        pairs["isaret_"+base] = dict(pp=round(float(100*delta.mean()),5),
              wins=int((delta>0).sum()),avg_abs_pp=round(float(100*abs(delta).mean()),5))
    core = t["birlesik"]
    signs = summary["blind"]["birlesik"]["4"]
    drop = max(t["cok"]["ikili"]["f1"]-t["eksik_"+str(i)]["ikili"]["f1"]
               for i in (1,2,3))
    flags = {
        "A_konsolidasyon": (core["archive"]<=.25*t["once"]["archive"] and
            core["eski"]["f1"]>=t["once"]["eski"]["f1"]-.03 and
            summary["retention"]["birlesik"]["kept"]>=summary["retention"]["once"]["kept"]-.03
            and leads("butce_iz",10)),
        "B_secim": leads("rastgele",3) and leads("son",3),
        "B_basit_kurali_gecme": leads("uyum",2),
        "B_sira_dayanimi": pairs["ters_akis"]["avg_abs_pp"]<=5,
        "C_cok_merkez": leads("c_tek",2) and pairs["c_dogrudan"]["pp"]>=-3,
        "C_merkez_kaybi": drop<=.10,
        "D_yeni_ikili": (core["ikili"]["f1"]>=.70 and leads("yakin",10)
                       and leads("karisik",15) and leads("tek_adim",10)),
        "D_baglam": (core["ikili"]["both"]>=.25 and leads("baglam_yok",10)
                      and leads("ters_sira",10)),
        "D_yeni_uclu": (core["uclu"]["f1"]>=.60 and leads("uc_yakin",10)
                        and leads("uc_karisik",15)),
        "D_isaret": (signs["correct_accepted"]>=.65 and signs["accepted_exact"]>=.30
                     and leads("isaret_direct",10) and leads("isaret_copy",10)),
        "D_yanlis_kabul": (signs["false_accept"]<=.10 and
                           core["kuralsiz"]["f1"]<=K/N+.05),
    }
    return dict(checks=flags,contrasts=pairs,worst_center_loss_pp=round(100*drop,5))


def show(name, panel):
    t=panel['table']
    print(f"\n{name} · F1 · 5 doğru hedeften bulunan pay")
    print("Yöntem           eski    tek   bilinen  yeni 2  yeni 3 kural dışı  arşiv B")
    for m in MODES:
        print(f"{m:15}", *[f"{t[m][task]['f1']:7.3f}" for task in TASKS],
              f"{t[m]['archive']:7}")
    print("Yeni ikili · aynı girişte iki bağlamı da eksiksiz çözme",
          f"{t['birlesik']['ikili']['both']:.1%}")
    print("Yeni işaret · gösterim | doğru sıra ve kabul | yanlış kabul | tam sonuç (retler dahil)")
    for n,z in panel['blind']['birlesik'].items():
        print(f"{n:3}    {z['correct_accepted']:9.1%}  {z['false_accept']:9.1%}  {z['accepted_exact']:9.1%}")
    for key,flag in panel["decision"]["checks"].items():
        print(key, "geçti" if flag else "geçmedi")
    print("Karşılaştırmalar · F1 puan farkı · üstün başlangıç sayısı")
    for name,z in panel["decision"]["contrasts"].items():
        print(f"{name:18} {z['pp']:+7.2f}  {z['wins']}/{panel['n']}")


def run(quick=False):
    started = perf_counter()
    w = fit_balance()
    seeds = DEV if quick else SCAN+TEST
    rows = []
    for i,seed in enumerate(seeds,1):
        r = run_seed(seed,w)
        rows.append(r)
        z = r['arms']['birlesik']
        print(f"{i:2}/{len(seeds)} · {seed} · yeni ikili ve üçlü F1",
              *(f"{scores(z['tasks'][k])['f1']:.3f}" for k in ("ikili","uclu")),
              "· dört gösterimden doğru kabul", z['blind']['4']['correct_accepted'],
              "/ 12",flush=True)
    results = {}
    parts = [("prova",rows)] if quick else [("tarama",rows[:len(SCAN)]),
                                           ("dogrulama",rows[len(SCAN):])]
    for name,group in parts:
        panel = summarize(group)
        panel.update(n=len(group),decision=decide(group,panel))
        results[name] = panel
        show(name,panel)
    return dict(revision=REV,complete=not quick,numpy=np.__version__,runs=rows,
                results=results,selector=w.tolist(),seconds=round(perf_counter()-started,3))


if __name__=="__main__":
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("--quick",action="store_true")
    cli.add_argument("--out")
    args = cli.parse_args()
    report = run(args.quick)
    if args.out:
        with open(args.out,"x",encoding="utf-8") as f:
            json.dump(report,f,allow_nan=False,ensure_ascii=False)
