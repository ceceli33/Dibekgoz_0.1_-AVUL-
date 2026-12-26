"""AVUL 002 R1. CPU, Python 3.10+, NumPy. Bağımsız yapısal öğrenme pilotu."""
from collections import Counter, deque
from time import perf_counter
import json
import numpy as np

REV = "AVUL_002_R1"
SCAN = (2039,2063,2081,2099,2113,2131,2143,2161)
TEST = (2203,2237,2267,2293,2333,2357,2381,2411)
PHASES = ("kup","gurultu","dar","duzlem","uzak","donus")
ARMS = ("uyarla","birlik","uc","pasif","sil","basit","hemen","budamasiz","rastgele","kup","duzlem")
N = 64


def topology(seed):
    idx=np.arange(N)
    def lattice(shape,deltas):
        grid=idx.reshape(shape)
        cols=[np.roll(grid,tuple(sign*d for d in step),axis=tuple(range(len(shape)))).ravel()
              for step in deltas for sign in (-1,1)]
        return np.stack(cols,1)
    a=lattice((4,4,4),np.eye(3,dtype=int))
    b=lattice((8,8),((1,0),(0,1),(1,1)))
    # Gözlem numaraları bağımsız yeniden adlandırılır.
    rng=np.random.default_rng(seed)
    p=rng.permutation(N)
    def rename(g):
        return tuple(frozenset(map(int,p[g[i]])) for i in np.argsort(p))
    c=np.stack([rng.choice(idx[idx!=i],4,replace=False) for i in idx])
    return tuple(map(rename,(a,a,a[:,:2],b,c,a)))


def stream(seed):
    rng=np.random.default_rng(seed+5000)
    out=[]
    for phase,truth in zip(PHASES,topology(seed)):
        length=int(rng.integers(17,24))
        epoch=[]
        for t in range(length):
            batch=[]
            for i in rng.permutation(N):
                i=int(i)
                # Bir dürtüden sonra gözlenen noktalar. Gürültü temiz hedefi değiştirmez.
                noisy=phase=="gurultu"
                seen={j for j in sorted(truth[i]) if rng.random()>(.22 if noisy else .09)}
                for _ in range(5 if noisy else 1):
                    j=int(rng.integers(N))
                    if j!=i:
                        seen.add(j)
                batch.append((i,frozenset(seen)))
            epoch.append(batch)
        out.append((phase,truth,epoch))
    return out


class Local:
    """Tek bir kaynak hücrenin bağımsız, seyrek çıkışları."""
    def __init__(self,mode):
        self.mode=mode
        self.live=set()
        self.last=deque(maxlen=4)
        self.sleep=deque(maxlen=12)
        self.miss={}
        self.groups=deque(maxlen=3 if mode=="uc" else 6)
        self.stable=0
        self.recalled=0

    def update(self,seen):
        # Ortam adı, temiz komşuluk, değişim saati ve koordinatlar alınmaz.
        self.last.append(seen)
        counts=Counter(j for row in self.last for j in row)
        if self.mode=="basit":
            short=Counter(j for row in list(self.last)[-3:] for j in row)
            self.live=set(sorted((j for j in short if short[j]>=2),key=lambda j:(-short[j],j))[:8])
            return set()
        previous=self.live.copy()
        if self.mode in ("birlik","uc","pasif") and self.live and self.stable>=3:
            key=frozenset(self.live)
            if key not in self.groups:
                self.groups.append(key)
        if self.mode in ("birlik","uc") and self.groups:
            # Yalnız eski, kararlı bir grup son gözleme mevcut gruptan açıkça daha iyi uyarsa.
            def fit(g):
                return 2*len(g & seen)/max(1,len(g)+len(seen))
            best=max(self.groups,key=fit)
            if len(best & seen)>=2 and fit(best)>=.70 and fit(best)>fit(self.live)+.25:
                restored=set(best)-self.live
                self.live=set(best)
                self.miss={j:0 for j in self.live}
                self.stable=0
                self.recalled+=1
                return restored
        if self.mode!="budamasiz":
            for j in sorted(self.live):
                self.miss[j]=0 if j in seen else self.miss[j]+1
                if self.miss[j]>=3:
                    self.live.remove(j)
                    del self.miss[j]
                    if self.mode=="uyarla":
                        self.sleep.append(j)
        restored=set()
        for j in sorted(seen-self.live,key=lambda j:(-counts[j],j)):
            if self.mode!="budamasiz" and len(self.live)>=8:
                break
            need=1 if self.mode=="hemen" else (2 if j in self.sleep else 3)
            if counts[j]>=need:
                if j in self.sleep:
                    self.sleep.remove(j)
                    restored.add(j)
                self.live.add(j)
                self.miss[j]=0
        if self.mode in ("birlik","uc","pasif"):
            self.stable=self.stable+1 if self.live==previous else 0
        return restored


def score(t):
    tp,fp,fn=t
    return 2*tp/max(1,2*tp+fp+fn)


def measure(pred,target):
    hit=len(pred & target)
    return (hit,len(pred)-hit,len(target)-hit)


def arm(seed,mode,data,sizes):
    rng=np.random.default_rng(seed+8000)
    fixed=topology(seed)[0 if mode=="kup" else 3] if mode in ("kup","duzlem") else None
    nodes=[Local(mode) for _ in range(N)]
    if fixed:
        for n,row in zip(nodes,fixed):
            n.live=set(row)
    out={}
    cursor=0
    for phase,truth,epochs in data:
        log=[]
        for batch in epochs:
            metrics=np.zeros(3,dtype=int)
            active=born=cut=wake=good=wrong=reserve=0
            start=perf_counter()
            for i,obs in batch:
                node=nodes[i]
                old=node.live.copy()
                # Ölçüm güncellemeden önce. Tahmin yalnız etkin çıkışlardır.
                metrics+=measure(old,truth[i])
                active+=len(old)
                restored=set()
                if mode=="rastgele":
                    # Aynı kaynak ve adımda etkin kolun güncelleme sonrası boyutu.
                    n=sizes[cursor]
                    pool=list(range(N))
                    pool.pop(i)
                    node.live=set(map(int,rng.choice(pool,n,replace=False)))
                elif not fixed:
                    restored=node.update(obs)
                if mode=="uyarla":
                    sizes.append(len(node.live))
                cursor+=1
                assert i not in node.live and node.live.isdisjoint(node.sleep)
                assert mode=="budamasiz" or len(node.live)<=8
                born+=len(node.live-old)
                cut+=len(old-node.live)
                wake+=len(restored)
                good+=len(restored & truth[i])
                wrong+=len((node.live-old)-truth[i])
                reserve+=len(node.sleep)+sum(map(len,node.groups))
            elapsed=perf_counter()-start
            log.append([*map(int,metrics),active,born,cut,wake,good,wrong,reserve,elapsed])
        v=np.array(log)
        total=v.sum(0)
        tail=v[-4:].sum(0)
        out[phase]=dict(f1=score(total[:3]),early=score(v[:5,:3].sum(0)),tail=score(tail[:3]),
                     live=float(tail[3]/4),work=int(total[3]),added=int(total[4]),removed=int(total[5]),
                     restored=int(total[6]),correct_restore=int(total[7]),false_add=int(total[8]),
                     dormant=float(tail[9]/4),ms=float(total[10]*1000),trace=log)
    return out


def dimensions(seed):
    # İsteğe bağlı ayrı tanı: ikili rol-değer vektörlerini üst üste bindirme.
    # 64 değerden biri, konum rolü ile sorgulanır. Sözlük ve roller ortak.
    rng=np.random.default_rng(seed+9000)
    result=[]
    for d in (32,100,200,512,1024):
        values=rng.choice(np.array([-1,1],np.int16),(64,d))
        roles=rng.choice(np.array([-1,1],np.int16),(16,d))
        for k in (1,4,8,16):
            target=rng.integers(64,size=(64,k))
            signal=(values[target]*roles[:k]).sum(1)
            tie=rng.choice([-1,1],signal.shape)
            packed=np.packbits(np.where(signal==0,tie,signal)>0,axis=1)
            read=2*np.unpackbits(packed,axis=1,count=d).astype(np.int16)-1
            query=read[:,None,:]*roles[:k]
            pred=(query.astype(np.float32)@values.astype(np.float32).T).argmax(2)
            result.append([d,k,packed.shape[1],int((pred==target).sum()),int(target.size)])
    return result


def mean(rows,key):
    return float(np.mean([r[key] for r in rows]))


def summary(runs):
    out={}
    for mode in ARMS:
        out[mode]={}
        for phase in PHASES:
            rows=[r["arms"][mode][phase] for r in runs]
            out[mode][phase]={k:round(mean(rows,k),6) for k in rows[0] if k!="trace"}
    return out


def verdict(runs):
    def diff(p,k,other):
        return np.array([r['arms']['uyarla'][p][k]-r['arms'][other][p][k] for r in runs])
    def delta(d):
        return [round(float(d.mean())*100,3),int((d>0).sum())]
    v=summary(runs)["uyarla"]
    a=diff("donus","early","sil")
    b=diff("donus","early","basit")
    c=np.mean([diff(p,"tail","rastgele") for p in PHASES],0)
    ratio=sum(v[p]["work"] for p in PHASES)/max(1,sum(summary(runs)["budamasiz"][p]["work"] for p in PHASES))
    x=diff("donus","early","basit")-diff("donus","early","birlik")
    y=diff("gurultu","tail","sil")-diff("gurultu","tail","birlik")
    return dict(group_vs_simple=delta(x),group_noise_vs_delete=delta(y),
                group_gain=bool(x.mean()>=.03 and (x>0).sum()>=.75*len(runs) and y.mean()>=-.02),
                return_vs_delete=delta(a),return_vs_simple=delta(b),vs_random=delta(c),
                work_ratio=round(ratio,4),
                shrink=bool(v["dar"]["live"]<=.55*v["kup"]["live"]),
                growth=bool(v["duzlem"]["live"]>=1.7*v["dar"]["live"]),
                quality=bool(min(v[p]["tail"] for p in PHASES)>=.85),
                wake_gain=bool(a.mean()>=.05 and (a>0).sum()>=.75*len(runs)),
                beats_simple=bool(b.mean()>=.03 and (b>0).sum()>=.75*len(runs)),
                selection=bool(c.mean()>=.15 and (c>0).sum()>=.75*len(runs)),
                pruning=bool(ratio<=.8 and min(diff(p,"tail","budamasiz").mean() for p in PHASES)>=-.02))


def run(quick=False):
    runs=[]
    for seed in ((1973,) if quick else SCAN+TEST):
        data=stream(seed)
        sizes=[]
        arms={m:arm(seed,m,data,sizes) for m in ARMS}
        for p in PHASES:
            assert arms["uyarla"][p]["work"]==arms["rastgele"][p]["work"]
        runs.append(dict(seed=seed,arms=arms,dimension=dimensions(seed)))
        print(seed,"· son dört tur F1",*[round(arms["uyarla"][p]["tail"],3) for p in PHASES],flush=True)
    results={}
    for label,group in ([("prova",runs)] if quick else [("tarama",runs[:8]),("dogrulama",runs[8:])]):
        tab=summary(group)
        dims=np.array([r["dimension"] for r in group])
        panel=np.column_stack([dims[0,:,:3],dims[:,:,3:].sum(0)]).tolist()
        results[label]=dict(table=tab,decision=verdict(group),dimension=panel)
        print(label, *PHASES)
        for m in ARMS:
            print(m,"· son F1",*[round(tab[m][p]["tail"],3) for p in PHASES])
            print(m,"· etkin",*[round(tab[m][p]["live"],1) for p in PHASES])
        print("Dönüşte ilk beş tur F1", {m:round(tab[m]["donus"]["early"],3) for m in ARMS})
        print("Karar",results[label]["decision"])
        print("Boyut / bağ sayısı / paket baytı / doğru / toplam")
        for row in panel:
            print(*row)
    return dict(revision=REV,complete=not quick,numpy=np.__version__,results=results,runs=runs)


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--quick",action="store_true")
    p.add_argument("--out")
    args=p.parse_args()
    data=run(args.quick)
    if args.out:
        with open(args.out,"x",encoding="utf8") as f:
            json.dump(data,f,allow_nan=False)
