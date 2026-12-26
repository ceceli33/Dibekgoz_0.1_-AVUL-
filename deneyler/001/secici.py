"""AVUL 001 • Seçici hafıza ve komşuluk deneyi. 000 çekirdeği ile çalışır."""
import json
import time
from pathlib import Path
import numpy as np

if __name__ != "__notebook__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "000"))
    from avul import Brain, train, scenes, NEEDS, SEEDS

REV = "AVUL_001_R1"
ARMS = ("secici", "duz", "karisik", "sabit")
GRAPHS = ("3B", "2B", "karisik")
TEST = (1009, 1031, 1061, 1091, 1123, 1151, 1181, 1213)


def events(seed, test):
    # Aynı iki kare, iki ayrı sonuç. Hareket işareti doğru yönü kodlamaz.
    rng = np.random.default_rng(seed + (80800 if test else 70700))
    axis = np.random.default_rng(seed + 66600).normal(size=6)
    axis /= np.linalg.norm(axis)
    for obs, order, _ in scenes(seed, test):
        i, j = int(order.argmin()), int(np.argmax(order == 1))
        # Su ve bir nötr nesne yer değiştiriyor. Besin yerinde kalıyor.
        k = int(np.flatnonzero(order >= 2)[rng.integers(2)])
        perm = np.arange(4)
        perm[j], perm[k] = k, j
        assert perm[i] == i
        obs2 = obs[perm] + rng.normal(0, .08, obs.shape) * obs[perm].any(1)[:, None]
        flags = (0, 1) if test else (int(rng.integers(2)),)
        for real in flags:
            cue = (2*real-1)*axis + rng.normal(0, .72, 6)
            yield obs, obs2, cue, order[perm] if real else order, real


def read(b, x):
    b.observe(x)
    return b.trace @ b.w


def memory(seed, mode):
    start = time.perf_counter()
    b = Brain(seed, mode)
    train(b, seed)
    w = b.w.copy()
    rng = np.random.default_rng(seed + 90900)
    gate = np.zeros(6)
    for x, y, cue, truth, _ in events(seed, False):
        old, new = read(b, x), read(b, y)
        action = int(rng.integers(4))
        # Yalnız seçilen eylemin bedensel etkisi. Olay etiketi güncellemeye girmez.
        sensed = .3 * (truth[action] == np.arange(2))
        delta = new[action] - old[action]
        p = 1/(1+np.exp(-np.clip(cue @ gate, -20, 20)))
        error = sensed - (old[action] + p*delta)
        gate += 3.0 * (error @ delta) * p * (1-p) * cue
    train_s = time.perf_counter()-start
    data = list(events(seed, True))
    scores = {k:np.zeros((2,2), int) for k in
              ("ogren", "koru", "yaz", "ortalama", "bozuk_ipucu", "sil")}
    first = 0
    for x, order, _ in scenes(seed, True):
        first += int((order[(read(b, x) @ NEEDS.T).argmax(0)] == np.arange(2)).sum())
    shuffle = rng.permutation(len(data))
    for t, (x,y,cue,order,real) in enumerate(data):
        old, new = read(b,x), read(b,y)
        h = old if cue @ gate < 0 else new
        mixed = old if data[shuffle[t]][2] @ gate < 0 else new
        for name, pred in zip(scores, (h,old,new,(old+new)/2,mixed,b.w[:,-1,:])):
            picks = (pred @ NEEDS.T).argmax(0)
            scores[name][real] += order[picks] == np.arange(2)
    assert np.array_equal(b.w, w)
    assert len(data) == 768
    # Zamanlama iki gözlem, yönlendirme ve bir ihtiyaç için karar içerir.
    times=[]
    for rep in range(4):
        start=time.perf_counter()
        for x,y,cue,_,_ in data:
            old,new = read(b,x),read(b,y)
            h = old if cue @ gate < 0 else new
            int((h @ NEEDS[1]).argmax())
        if rep:
            times.append(1e6*(time.perf_counter()-start)/len(data))
    return dict(hits={k:v.tolist() for k,v in scores.items()}, per_cell=384,
                old_hits=first, old_total=768, core_unchanged=True,
                train_s=train_s, decision_us=float(np.median(times)),
                encoder_bytes=int(getattr(b.encoder,"cache_bytes",0)))


def graphs(seed):
    # Periyodik sınırlar ile her düğümün tam altı komşusu var.
    ids=np.arange(64)
    def build(shape, steps):
        x=ids.reshape(shape)
        cols=[]
        for step in steps:
            for sign in (-1,1):
                cols.append(np.roll(x,tuple(sign*d for d in step),axis=tuple(range(len(shape)))).ravel())
        return np.stack(cols,1)
    cube=build((4,4,4),[(1,0,0),(0,1,0),(0,0,1)])
    plane=build((8,8),[(1,0),(0,1),(1,1)])
    # Etiketler sabit fiziksel algı noktaları. Rastgele 6-düzenli ağ için kenar takası.
    a=np.zeros((64,64),bool)
    a[ids[:,None],cube]=True
    rng=np.random.default_rng(seed+120000)
    for _ in range(1400):
        i,k=rng.integers(64,size=2)
        j=rng.choice(np.flatnonzero(a[i]))
        l=rng.choice(np.flatnonzero(a[k]))
        if len({i,j,k,l})<4 or a[i,l] or a[k,j]:
            continue
        a[i,j]=a[j,i]=a[k,l]=a[l,k]=False
        a[i,l]=a[l,i]=a[k,j]=a[j,k]=True
    out=dict(zip(GRAPHS,(cube,plane,np.where(a)[1].reshape(64,6))))
    for g in out.values():
        m=np.zeros_like(a)
        m[ids[:,None],g]=True
        assert np.array_equal(m,m.T) and not m.trace() and (m.sum(1)==6).all()
    return out


def spread(x,g,hops):
    for _ in range(hops):
        x=x | x[:,g].any(2)
    return x


def spatial(seed):
    # Yapısal tanı. Öğrenilen kural yok. Gerçek komşuluk daima adaylardan bağımsız tanımlı.
    candidates=graphs(seed)
    worlds=dict(candidates)
    # Kısmi uyum. İki boyutlu ve üç boyutlu bağlantıların bir kısmını boz.
    for label in ("3B","2B"):
        g = candidates[label]
        a = np.zeros((64,64),bool)
        a[np.arange(64)[:,None],g]=True
        noise = np.random.default_rng(seed+440000)
        for _ in range(32):
            i,k=noise.integers(64,size=2)
            j=noise.choice(np.flatnonzero(a[i]))
            l=noise.choice(np.flatnonzero(a[k]))
            if len({i,j,k,l})==4 and not (a[i,l] or a[k,j]):
                a[i,j]=a[j,i]=a[k,l]=a[l,k]=False
                a[i,l]=a[l,i]=a[k,j]=a[j,k]=True
        worlds[label+"~"]=np.where(a)[1].reshape(64,6)
    worlds["karisik"]=graphs(seed+500000)["karisik"]
    rng=np.random.default_rng(seed+130000)
    rows=[]
    for density in (1,8):
        x=np.argsort(rng.random((256,64)),axis=1)<density
        for hops in (1,2):
            preds={key:spread(x,g,hops) & ~x for key,g in candidates.items()}
            for world,g in worlds.items():
                truth=spread(x,g,hops) & ~x
                for name,y in preds.items():
                    tp=int((truth & y).sum())
                    f1=2*tp/int(y.sum()+truth.sum())
                    rows.append([world,name,density,hops,f1])
    # Aynı küpte yalnız etkin kaynaklardan yayılım ile tüm noktaları taramayı kıyasla.
    bench=[]
    g=candidates["3B"]
    for count in (1,8,32):
        batch=np.argsort(rng.random((512,64)),axis=1)<count
        def dense(x):
            return x | x[g].any(1)
        def sparse(x):
            y=x.copy()
            y[g[np.flatnonzero(x)]]=True
            return y
        assert all(np.array_equal(dense(x), sparse(x)) for x in batch)
        tt=[[],[]]
        for r in range(6):
            for i in (r%2,1-r%2):
                fun=(dense,sparse)[i]
                start=time.perf_counter()
                for x in batch:
                    fun(x)
                tt[i].append((time.perf_counter()-start)*1e6/len(batch))
        bench.append([count,*[float(np.median(t)) for t in tt]])
    return dict(f1=rows, us=bench)


def summarize(part):
    result={}
    for m in ARMS:
        arms=[r["arms"][m] for r in part]
        result[m]={k:np.round(np.mean([a["hits"][k] for a in arms],0)*100/384,3).tolist()
                   for k in arms[0]["hits"]}
        for key in ("decision_us","encoder_bytes","train_s"):
            result[m][key]=round(float(np.median([a[key] for a in arms])),5)
        result[m]["old_pct"]=float(np.mean([a["old_hits"] for a in arms])*100/768)
    result["f1"]=[row[:4]+[round(float(np.mean([r["geometry"]["f1"][i][4] for r in part])),5)]
                  for i,row in enumerate(part[0]["geometry"]["f1"])]
    result["us"]=np.round(np.median([r["geometry"]["us"] for r in part],0),4).tolist()
    result["paired_water_pct"]=[[r["seed"]]+[round(float(np.mean(np.array(r["arms"][m]["hits"]["ogren"])[:,1])*100/384),3)
                                            for m in ARMS] for r in part]
    return result


def run(quick=False):
    runs=[]
    seeds=(991,) if quick else SEEDS+TEST
    for seed in seeds:
        arms={m:memory(seed,m) for m in ARMS}
        geo=spatial(seed)
        runs.append(dict(seed=seed, arms=arms, geometry=geo))
        print("Tohum",seed,"· Su doğruluğu (koru / güncelle)",
              " ".join("%s %.1f/%.1f"%(m,*list(100*np.array(a["hits"]["ogren"])[:,1]/384))
                       for m,a in arms.items()),flush=True)
    for label,part in ([("Prova",runs)] if quick else [("Tarama",runs[:8]),("Doğrulama",runs[8:])]):
        print("\n",label,"· sahte olayda besin/su, gerçek olayda besin/su (%)")
        for m in ARMS:
            items=[r["arms"][m] for r in part]
            for key in items[0]["hits"]:
                if m!="secici" and key!="ogren":
                    continue
                v=np.mean([a["hits"][key] for a in items],axis=0)*100/384
                print(m,key,np.round(v.flatten(),2))
            print("Eski görev %",round(np.mean([a["old_hits"] for a in items])*100/768,2),
                  "· µs",round(np.median([a["decision_us"] for a in items]),2))
        print("F1 · dünya / başlangıç / tur / 3B, 2B, karışık")
        for i in range(0,len(part[0]["geometry"]["f1"]),3):
            z=part[0]["geometry"]["f1"][i]
            print(z[0],z[2],z[3],np.round(np.mean([[a[4] for a in r["geometry"]["f1"][i:i+3]]
                                                  for r in part],axis=0),3))
        print("Etkin kaynak / tam / seçici süre (µs)")
        print(np.round(np.median([r["geometry"]["us"] for r in part],axis=0),3))
    return dict(revision=REV, complete=not quick, numpy=np.__version__, runs=runs,
                scan=summarize(runs[:8]), validation=None if quick else summarize(runs[8:]))


if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--quick",action="store_true")
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    report=run(args.quick)
    if args.out:
        with args.out.open("x",encoding="utf8") as f:
            json.dump(report,f,allow_nan=False)
