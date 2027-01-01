"""Task-level paired scoring and validation of the published aggregate results."""
from pathlib import Path
import csv
import json
import numpy as np

MODELS = ("M11", "TR", "J1", "T12", "J12")
SEEDS = (111, 222, 333)
LETTERS = "ABCDEFGH"
GROUPS = {"core":"ABCDEF","novel":"EF","domain":"ABCD","stress":"GH","all":LETTERS}
GROUPS.update({g:g for g in LETTERS})
DIFF = {"J12-J1":(0,0,-1,0,1), "J12-T12":(0,0,0,-1,1),
        "J12-M11":(-1,0,0,0,1), "J12-TR":(0,-1,0,0,1), "interaction":(1,0,-1,-1,1)}


def save(path,rows):
    with path.open("w",newline="",encoding="utf-8") as stream:
        out=csv.DictWriter(stream, fieldnames=rows[0].keys(),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def bootstrap(g, points, seeds):
    # A row represents one task with all its questions and seeds: 3 x 64 in a full run.
    rng=np.random.default_rng(270101531)
    hit=100*points/(64*len(seeds))
    delta=hit @ np.array(list(DIFF.values())).T
    draws={}
    for c in LETTERS:
        values=delta[g==c]
        n=len(values)
        draws[c]=rng.multinomial(n,np.full(n,1/n),size=20000) @ values
    result=[]
    for name,letters in GROUPS.items():
        mask=np.isin(g,list(letters))
        center=delta[mask].mean(axis=0)
        samples=sum(draws[c] for c in letters)/mask.sum()
        lo,hi=np.quantile(samples,[.025,.975],axis=0)
        for j,key in enumerate(DIFF):
            result.append(dict(group=name,contrast=key,pp=round(float(center[j]),6),
                               lower=round(float(lo[j]),6),upper=round(float(hi[j]),6)))
    return result


def report(run,cases,seeds):
    g=np.array([c["g"] for c in cases])
    gold=np.array([c["gold"] for c in cases])
    points=np.zeros((440,len(MODELS)),dtype=int)
    metrics=[]
    timings=[]
    for j,m in enumerate(MODELS):
        times=[]
        peak=0
        for seed in seeds:
            with np.load(run/"tahmin"/f"{m}_{seed}.npz",allow_pickle=False) as z:
                times.extend(z["ms"])
                peak=max(peak,int(z["KiB"].max()))
                clean=np.rint(z["final"])==gold
                points[:,j]+=clean.sum(axis=1)
                for field in ("final","reversed","shifted","noise","at30"):
                    if field not in z:
                        assert field=="at30"
                        continue
                    y=z[field]
                    assert y.shape==gold.shape==(440,64) and np.isfinite(y).all()
                    h=np.rint(y)==gold
                    for group,letters in GROUPS.items():
                        mask=np.isin(g,list(letters))
                        hit=h[mask]
                        error=y[mask]-gold[mask]
                        metrics.append(dict(model=m,seed=seed,condition=field,group=group,
                            tasks=len(hit),exact=int(hit.all(-1).sum()),
                            strict=int((abs(error)<=1e-4).all(-1).sum()),
                            correct=int(hit.sum()),questions=hit.size,accuracy=100*float(hit.mean()),
                            mae=float(abs(error).mean()),rmse=float(np.sqrt((error**2).mean())),
                            lost=int((clean[mask]&~hit).sum()),best=int(hit.sum(-1).max())))
        timings.append(dict(model=m,median_ms=np.median(times),p95_ms=np.percentile(times,95),
                            max_worker_KiB=peak))
    save(run/"olcum.csv",metrics)
    save(run/"sure.csv",timings)
    save(run/"gorev.csv",[dict(index=i+1,family=c,**dict(zip(MODELS,points[i]))) for i,c in enumerate(g)])
    save(run/"fark.csv",bootstrap(g,points,seeds))
    for m in MODELS:
        a=[r for r in metrics if r["model"]==m and r["condition"]=="final" and r["group"]=="core"]
        print(m,"ana soru %",round(np.mean([r["accuracy"] for r in a]),4),
              "tam görev",sum(r["exact"] for r in a),"/",sum(r["tasks"] for r in a))


def check():
    ref=Path(__file__).resolve().parent/"sonuc"
    def read(file):
        with (ref/file).open(encoding="utf-8",newline="") as f:
            return list(csv.DictReader(f))
    rows=read("gorev.csv")
    assert [int(r["index"]) for r in rows]==list(range(1,441))
    g=np.array([r["family"] for r in rows])
    assert [int((g==c).sum()) for c in LETTERS]==[60]*6+[40]*2
    points=np.array([[int(row[m]) for m in MODELS] for row in rows])
    assert ((points>=0)&(points<=192)).all()
    summary=read("olcum.csv")
    for j,m in enumerate(MODELS):
        for group,letters in GROUPS.items():
            a=[r for r in summary if r["model"]==m and r["condition"]=="final" and r["group"]==group]
            assert sorted(int(r["seed"]) for r in a)==list(SEEDS)
            mask=np.isin(g,list(letters))
            assert points[mask,j].sum()==sum(int(r["correct"]) for r in a)
            assert sum(int(r["questions"]) for r in a)==192*mask.sum()
            assert all(int(r["exact"])==int(r["strict"])==0 and int(r["best"])<64 for r in a)
        total=points[np.isin(g,list("ABCDEF")),j].sum()
        print(m,total,"/ 69120",round(100*total/69120,4))
    published=read("fark.csv")
    computed=bootstrap(g,points,SEEDS)
    assert len(published)==len(computed)
    for a,b in zip(published,computed):
        assert (a["group"],a["contrast"])==(b["group"],b["contrast"])
        assert all(abs(float(a[k])-b[k])<2.e-6 for k in ("pp","lower","upper"))
    print("440 görev, 65 fark ve güven aralıkları doğrulandı.")

if __name__=="__main__":
    if not __debug__:raise RuntimeError("Doğrulama için -O kullanmayın.")
    check()
