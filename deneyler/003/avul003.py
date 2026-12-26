"""AVUL 003 R1 · Yerel grup arşivinden çok boyutlu örüntü tamamlama."""
from collections import Counter, deque
from time import perf_counter
import json
import numpy as np

REV = "AVUL_003_R1"
SCAN = (3109, 3137, 3163, 3187, 3209, 3229, 3251, 3299)
TEST = (3307, 3331, 3371, 3407, 3433, 3461, 3491, 3529)
DEV = (3001, 3011)
N = 64
DIMS = (32, 100, 200, 512, 1024)
RATES = (0, 10, 25, 50, 75, 100)
MODES = ("birlesik", "maske", "liste", "okuma_yok", "yanlis_rol",
         "cozulmus", "karisik", "kati", "kopyala", "d32", "d100", "d200", "d512", "d1024",
         "uc_yuva", "alti_yuva", "iz_koru", "butce_hd", "butce_maske", "butce_liste")
# 1 bayt tür/boyut, 1 bayt eleman sayısı, 2 bayt son yenilenme adımı.
HEADER = 4
LIMIT = 256
TTL = 54


def ratio(a, b):
    return a/b if b else 0.0


def f1(x, y):
    return ratio(2*len(x & y), len(x)+len(y))


def observe(group, rng, keep):
    s = {j for j in sorted(group) if rng.random() < keep}
    j = int(rng.integers(N))
    if j not in group:
        s.add(j)
    return frozenset(s)


def world(seed):
    """Uyaran ve gözlem akışları. Temiz kümeler yalnız değerlendirmede tutulur."""
    rng = np.random.default_rng(seed)
    grid = np.arange(N).reshape(4, 4, 4)
    near = np.stack([np.roll(grid, s, axis=ax).ravel()
                     for ax in range(3) for s in (-1, 1)], 1)
    perm = rng.permutation(N)
    sizes = rng.permutation([8, 12]*32)
    demand = rng.permutation([2]*20+[4]*20+[6]*24)
    lengths = rng.integers(10, 13, 7)
    data = []
    for i in range(N):
        # 64 kaynak ile 64 hedef iki ayrı küme. Kaynak etiketi hedef listesi değildir.
        pool = list(map(int, rng.permutation(N)))
        first = set(map(int, perm[near[i]]))
        first.update([j for j in pool if j not in first][:int(sizes[i])-6])
        base = frozenset(first)
        groups = [base]
        for j in range(1, int(demand[i])):
            groups.append(frozenset(map(int, rng.permutation(N)[:(4, 6, 10, 5, 8)[j-1]])))
        path = [0, 1, 0] + [1 + j % (len(groups)-1) for j in range(1, 5)]
        history = [[observe(groups[k], rng, .90) for _ in range(n)] for k, n in zip(path, lengths)]
        # Ayrı bir kol: aynı tek ilişki düzeni uzun süre kalırsa ne olur?
        quiet = [observe(groups[path[-1]], rng, .90) for _ in range(TTL+12)]
        order = list(map(int, rng.permutation(sorted(base))))
        fill = list(map(int, rng.permutation(sorted(set(range(N))-base))))
        # Aynı kaynak ve adım için duyusal gürültü bütün dönüş dallarında eşleşir.
        masks = rng.random((6, N)) < np.array([.55, .72, .80, .80, .80, .80])[:, None]
        extras = rng.integers(N, size=6)
        branches = {}
        for r in RATES:
            change = 1 if r == 10 else len(base)*r//100
            truth = frozenset(order[change:]+fill[:change])
            cues = []
            for mask, x in zip(masks, extras):
                seen = {j for j in truth if mask[j]}
                if x not in truth:
                    seen.add(int(x))
                cues.append(frozenset(seen))
            branches[r] = (truth, cues)
        data.append((history, quiet, base, branches, int(demand[i])))
    return data


class Codec:
    """Ortak kod kitabı. Yalnızca paket baytları arşive girer."""
    def __init__(self, seed):
        rng = np.random.default_rng(seed+91000)
        self.values = rng.choice(np.array([-1, 1], np.int8), (N, max(DIMS)))
        self.roles = rng.choice(np.array([-1, 1], np.int8), (N, max(DIMS)))

    def decode(self, src, packet, wrong=False):
        kind, k = packet[:2]
        code = np.frombuffer(packet, dtype=np.uint8, offset=HEADER)
        if kind == 0:
            return frozenset(map(int,np.flatnonzero(np.unpackbits(code)))), None
        if kind == 1:
            bits = np.unpackbits(code, count=6*k).reshape(k, 6)
            return frozenset(map(int,bits @ np.array([32,16,8,4,2,1]))), None
        d = DIMS[kind-2]
        signs = np.unpackbits(code, count=d).astype(np.int16)*2-1
        unbound = signs*self.roles[(src+int(wrong)) % N,:d]
        scores = np.einsum('ij,j->i', self.values[:,:d], unbound, dtype=np.int32)
        best = np.argsort(-scores, kind="stable")[:k]
        return frozenset(map(int,best)), scores/d

    def write(self, src, group, mode, t):
        ids = np.array(sorted(group),dtype=int)
        def wrap(kind, bits):
            return bytes([kind,len(group)]) + t.to_bytes(2,'little') + np.packbits(bits).tobytes()
        if mode in ("maske","butce_maske"):
            mask = np.zeros(N,np.uint8)
            mask[ids] = 1
            return wrap(0,mask)
        if mode in ("liste","butce_liste"):
            return wrap(1,(ids[:,None] >> np.arange(5,-1,-1)) & 1)
        fixed = int(mode[1:]) if mode.startswith("d") else None
        total = self.values[ids].sum(0,dtype=np.int16)
        # Sıfır toplamda +1. Kaynağın rolüyle bağla, her koordinatı bir bite indir.
        signed = np.where(total>=0,1,-1)*self.roles[src]
        for index,d in enumerate(DIMS):
            if fixed and fixed!=d:
                continue
            rec = wrap(index+2, signed[:d]>0)
            if fixed:
                return rec
            decoded, scores = self.decode(src,rec)
            ranked = np.sort(scores)[::-1]
            if decoded == group and ranked[len(group)-1]-ranked[len(group)] >= .03:
                return rec
        return rec  # 1024'te de kayıplı kalabilir. Ham yedek yok.


def recent(rows):
    c = Counter(j for obs in rows for j in obs)
    needed = len(rows)//2 + 1
    return frozenset(j for j,n in c.items() if n>=needed)


# Zaman damgasının üst biti, yalnız iz_koru kolunda bir geri dönüşü işaretler.
PIN = 1 << 15


def age(p,t):
    return t-(int.from_bytes(p[2:4],"little") & (PIN-1))


def stamp(p,t):
    return p[:2]+t.to_bytes(2,"little")+p[4:]


class Archive:
    """Kapasite, yerel yeni örüntü ve en son eşleşme zamanına göre değişir."""
    def __init__(self, codec, src, mode):
        self.codec,self.src,self.mode=codec,src,mode
        self.entries=[]
        self.window=deque(maxlen=5)
        self.previous=frozenset()
        self.stats=Counter()
        self.t=0
        self.last_d=0

    def learn(self,obs):
        self.t+=1
        m=self.mode
        self.window.append(obs)
        if m not in ("uc_yuva","alti_yuva"):
            old=len(self.entries)
            self.entries=[p for p in self.entries if age(p,self.t)<=TTL or p[3]&128]
            self.stats["expired"]+=old-len(self.entries)
        if len(self.window)<5:
            return
        g=recent(self.window)
        prev,self.previous=self.previous,g
        if len(g)<2 or len(g)>16 or f1(g,prev)<.90:
            return
        # Kararlı gözlem grubunu arşivle karşılaştır. Çözülmüş kümeler geçicidir.
        best=max(((f1(g,self.codec.decode(self.src,p)[0]),j)
                  for j,p in enumerate(self.entries)),default=(0,-1))
        if best[0]>=.85:
            p=self.entries.pop(best[1])
            mark=0
            if m=="iz_koru":
                # Bir aradan sonra geri gelen en son grubu yaşlanmaya karşı koru.
                # Kapasite aşımında diğer gruplar gibi silinebilir.
                if age(p,self.t)>=8:
                    self.entries=[stamp(q,self.t-age(q,self.t)) for q in self.entries]
                    mark=PIN
                elif p[3]&128:
                    mark=PIN
            self.entries.append(stamp(p,self.t | mark))
            self.stats['renew']+=1
            return
        packet=self.codec.write(self.src,g,m,self.t)
        k=packet[0]
        if k>=2:
            d=DIMS[k-2]
            self.stats["d"+str(d)]+=1
            if self.last_d:
                self.stats["up"]+=int(d>self.last_d)
                self.stats["down"]+=int(d<self.last_d)
            self.last_d=d
        self.stats['write']+=1
        self.stats['write_error']+=int(self.codec.decode(self.src,packet)[0]!=g)
        self.entries.append(packet)
        cap=3 if m=="uc_yuva" else 6
        while len(self.entries)>cap or (m.startswith('butce') and sum(map(len,self.entries))>LIMIT):
            self.entries.pop(0)
            self.stats["evicted"]+=1

    def freeze(self):
        # Sınavda canlı pencere, tanı sayaçları ve ilk dünya bilgisi taşınmaz.
        return tuple(self.entries)


def recall(codec,src,packets,mode):
    """Altı dönüşü aynı salt okunur arşivden toplu çöz. Kalıcı çözüm önbelleği yok."""
    if mode=="okuma_yok":
        return []
    view=[codec.decode(src,p,mode=="yanlis_rol") for p in packets]
    if mode=="karisik":
        # Üye sayıları ve her adresin kaç grupta yer aldığı korunur.
        sets=[set(g) for g,_ in view]
        rng=np.random.default_rng(77000+src)
        if len(sets)>1:
            for a,b in rng.integers(len(sets),size=(24*len(sets),2)):
                x,y=sets[a],sets[b]
                if x-y and y-x:
                    u,v=int(rng.choice(sorted(x-y))),int(rng.choice(sorted(y-x)))
                    x.remove(u)
                    y.remove(v)
                    x.add(v)
                    y.add(u)
        return [(frozenset(g),None) for g in sets]
    return view


def predict(groups,cues,mode):
    """Girdi yalnız paketlerden çözülmüş gruplar ve o ana dek görülen ipuçları."""
    outputs=[]
    for index,obs in enumerate(cues):
        history=cues[max(0,index-2):index+1]
        live=recent(history)
        # İlk turda tek ipucu, sonraki turda daha güçlü ortak kanıt.
        cue=live if len(live)>=2 else obs
        def similarity(item):
            g,scores=item
            if scores is None or mode=="cozulmus":
                return f1(g,cue)
            # İpucundaki adreslerin paketle normalize iç çarpımlarının toplamı.
            return sum(scores[j] for j in cue)/max(1,len(cue))**.5
        group=frozenset()
        if groups and len(cue)>=2:
            order=sorted(groups,key=similarity,reverse=True)
            winner=order[0][0]
            agreement=f1(winner,cue)
            other=max((f1(g,cue) for g,_ in order[1:]),default=0.)
            # Belirsizlikte eski grubun tamamını geri açmak yanlış anı üretebilir.
            # İlk ipucu zayıfsa rakiplerin de desteğini kontrol et.
            strong=agreement>=.60 and len(winner & cue)>=2
            partial=(mode!="kati" and agreement>=.46 and agreement-other>=.18
                     and len(winner & cue)>=3)
            if strong or partial:
                group=winner
        if not group:
            pred=live
        elif mode=="kopyala":
            pred=group
        else:
            # İlk ipucunda yeniliği tut, iki ardışık yoklukta eski bağı geri çek.
            supported=group if index==0 else group & (cues[index-1] | obs)
            pred=live | supported
        outputs.append((pred,bool(group)))
    return outputs


def evaluate_seed(seed):
    data=world(seed)
    codec=Codec(seed)
    results={}
    for mode in MODES:
        stats=Counter()
        checkpoints=np.zeros(7,int)
        counts={str(r):np.zeros((6,12),np.int64) for r in RATES}
        archsizes=[]
        saved=[]
        banks=[]
        start=perf_counter()
        for i,(history,quiet,base,branches,demand) in enumerate(data):
            bank=Archive(codec,i,mode)
            for idx,segment in enumerate(history):
                for obs in segment:
                    bank.learn(obs)
                checkpoints[idx]+=len(bank.entries)
            packs=bank.freeze()
            saved.append(packs)
            banks.append(bank)
            stats.update(bank.stats)
            archsizes.append(sum(map(len,packs)))
            stats["load"+str(demand)]+=len(packs)
            stats["n"+str(demand)]+=1
            stats["intact"]+=int(any(codec.decode(i,p)[0]==base for p in packs))
        learn_time=perf_counter()-start
        start=perf_counter()
        for i,(_,_,base,branches,_) in enumerate(data):
            view=recall(codec,i,saved[i],mode)
            for r,(target,cues) in branches.items():
                response=predict(view,cues,mode)
                stale=base-target
                novel=target-base
                hidden=(base & target)-cues[0]
                for j,(pred,used) in enumerate(response):
                    counts[str(r)][j]+=[len(pred & target),len(pred-target),len(target-pred),
                        len(pred & stale),len(stale),len(pred & novel),len(novel),
                        len(pred & hidden),len(hidden),int(used),len(pred-cues[j]),len((pred-cues[j]) & target)]
        query_time=perf_counter()-start
        # Aynı öğrencilerde ayrı sadeleşme sınaması. Sınav sonuçları güncellemeye girmez.
        after=post_bytes=0
        post=np.zeros(3,dtype=np.int64)
        for i,(_,quiet,base,branches,_) in enumerate(data):
            bank=banks[i]
            assert bank.freeze()==saved[i]
            for obs in quiet:
                bank.learn(obs)
            after+=len(bank.entries)
            post_bytes+=sum(map(len,bank.entries))
            # Sadeleşme sonrası aynı ilk ipucuyla eski küpü tekrar yokla.
            pred=predict(recall(codec,i,bank.freeze(),mode),branches[0][1][:1],mode)[0][0]
            post += [len(pred & base),len(pred-base),len(base-pred)]
        # Tek bir dosyada canlı boyutlar ve saklama maliyeti.
        widths=Counter(DIMS[p[0]-2] for src in saved for p in src if p[0]>=2)
        results[mode]=dict(counts={r:z.tolist() for r,z in counts.items()},
            sizes=checkpoints.tolist(),after=after,stats=dict(stats),
            post=post.tolist(),post_bytes=post_bytes,
            archive_bytes=sum(archsizes),max_per_source=max(archsizes),
            widths=[widths[d] for d in DIMS],learn_ms=round(1000*learn_time,4),
            query_ms=round(1000*query_time,4))
        if mode.startswith("butce"):
            assert max(archsizes)<=LIMIT
    return dict(seed=seed,arms=results)


def metric(t):
    return ratio(2*t[0],2*t[0]+t[1]+t[2])


def measures(entry, rate):
    trace=np.array(entry["counts"][str(rate)])
    v=trace[0]
    return dict(first=metric(v),early=metric(trace[:3].sum(0)),last=metric(trace[-1]),
                stale=ratio(v[3],v[4]) if v[4] else None,
                stale3=ratio(trace[2,3],trace[2,4]) if v[4] else None,
                new=ratio(v[5],v[6]) if v[6] else None,
                hidden=ratio(v[7],v[8]) if v[8] else None,read=v[9]/N,
                added_precision=ratio(v[11],v[10]) if v[10] else None)


def summarize(rows):
    def avg(xs):
        arr=[v for v in xs if v is not None]
        return round(float(np.mean(arr)),6) if arr else None
    tab={}
    for m in MODES:
        group=[x["arms"][m] for x in rows]
        line={}
        for r in RATES:
            vals=[measures(e,r) for e in group]
            line[str(r)]={k:avg(z[k] for z in vals) for k in vals[0]}
        line['slots']=[avg(e["sizes"][i]/N for e in group) for i in range(7)]
        line['by_load']=[avg(e["stats"]["load"+str(t)]/e["stats"]["n"+str(t)] for e in group)
                         for t in (2,4,6)]
        line['width_hist']=np.sum([e['widths'] for e in group],0).tolist()
        line['after_slots']=avg(e['after']/N for e in group)
        line['after_first']=avg(metric(e['post']) for e in group)
        line['intact']=avg(e['stats']['intact']/N for e in group)
        line['changes']={k:avg(e['stats'].get(k,0) for e in group)
                         for k in ('write','write_error','up','down','expired','evicted')}
        for k in ("archive_bytes","post_bytes","learn_ms","query_ms"):
            line[k]=avg(e[k] for e in group)
        tab[m]=line
    return tab


def decide(rows,tab):
    # Önceden belirlenmiş eşleştirilmiş pilot eşikleri, her tohum tek gözlem.
    def compare(left,right,rates,key="first"):
        diff=[]
        for row in rows:
            a,b=row["arms"][left],row["arms"][right]
            diff.append(float(np.mean([measures(a,r)[key]-measures(b,r)[key] for r in rates])))
        return [round(float(np.mean(diff))*100,4),sum(x>0 for x in diff)]
    def gain(pair,margin):
        return pair[0]>=margin and pair[1]>=.75*len(rows)
    part=(10,25)
    mem=compare("birlesik","okuma_yok",part)
    missing=compare("birlesik","okuma_yok",part,"hidden")
    grouping=compare("cozulmus","karisik",part)
    wrong=compare("birlesik","yanlis_rol",part)
    false=compare("birlesik","okuma_yok",(75,100))
    mask=compare("birlesik","maske",part)
    hard=compare("birlesik","kopyala",(25,50),"stale3")
    b=tab["birlesik"]
    small=compare("birlesik","uc_yuva",(0,10,25))
    large=compare("birlesik","alti_yuva",(0,10,25))
    dim=compare("birlesik","d1024",part)
    packed=b['archive_bytes']/tab['d1024']['archive_bytes']
    mask_cost=b['archive_bytes']/tab['maske']['archive_bytes']
    kept=tab["iz_koru"]
    return dict(vs_no_read=mem,vs_scrambled=grouping,group_structure=bool(gain(grouping,5)),
                hidden_vs_no_read=missing,vs_wrong_role=wrong,
                vector_ranking=compare("birlesik","cozulmus",part),
                decoded_vs_mask=compare("cozulmus","maske",part),
                budget_vs_mask=compare("butce_hd","butce_maske",part),
                budget_vs_list=compare("butce_hd","butce_liste",part),
                high_change_vs_no_read=false,vs_mask=mask,stale3_vs_copy=hard,
                vs_three=small,vs_six=large,vs_1024=dim,bytes_vs_1024=round(packed,4),
                bytes_vs_mask=round(mask_cost,4),
                retrieval=bool(gain(mem,5) and gain(missing,10) and gain(wrong,5)),
                shift_safety=bool(false[0]>=-2 and b['100']['read']<=.10),
                slots=bool(b["by_load"][2]-b["by_load"][0]>=1 and
                           b['after_slots']<=.65*b['slots'][-1] and large[0]>=-3),
                retention=bool(b["after_first"]>=b["0"]["first"]-.03),
                protected_retention=bool(kept["after_first"]>=kept["0"]["first"]-.03 and
                                         kept["after_slots"]<=.65*kept["slots"][-1]),
                dimension=bool(dim[0]>=-2 and packed<=.75 and
                               b["changes"]["up"]>0 and b["changes"]["down"]>0),
                vector_advantage=bool(gain(mask,2) or (mask[0]>=-1 and mask_cost<=.8)))


def run(quick=False):
    runs=[]
    seeds=DEV if quick else SCAN+TEST
    for j,seed in enumerate(seeds):
        result=evaluate_seed(seed)
        runs.append(result)
        b=result['arms']['birlesik']
        print(f"{j+1:2}/{len(seeds)} · {seed} · %0/10/25/50/75/100 ilk F1",
              " ".join(f"{measures(b,r)['first']:.3f}" for r in RATES),
              "· arşiv",b["archive_bytes"],"B",flush=True)
    panels={}
    for name,rows in ([("prova",runs)] if quick else [("tarama",runs[:len(SCAN)]),("dogrulama",runs[len(SCAN):])]):
        tab=summarize(rows)
        decisions=decide(rows,tab)
        panels[name]=dict(table=tab,decision=decisions)
        print("\n",name,"· ilk ipucundan sonra F1 · %0/10/25/50/75/100 · paket ve başlık baytı")
        for mode,v in tab.items():
            print(f"{mode:15}", " ".join(f"{v[str(r)]['first']:.3f}" for r in RATES),
                  round(v['archive_bytes']))
        print("Değişim · eksik doğruyu bulma · eskimiş bağı açma (1. ve 3. ipucu) · grubu kabul")
        for r in RATES:
            z=tab["birlesik"][str(r)]
            print(f"%{r:3}",*(f"{z[k]:8.1%}" if z[k] is not None else "       —"
                                  for k in ("hidden","stale","stale3","read")))
        print("Birleşik · boyutlar",DIMS,"· paket adetleri",tab['birlesik']['width_hist'])
        print("Ortalama grup sayısı",tab['birlesik']['slots'],"→",tab['birlesik']['after_slots'])
        print("Sadeleşme öncesi ve sonrası ilk F1",tab['birlesik']['0']['first'],tab['birlesik']['after_first'])
        print("Tekrarlanan bir grubu koruyunca",tab['iz_koru']['after_first'],
              "F1 · kaynak başına",tab['iz_koru']['after_slots'],"grup")
        print("Farklar [puan, üstün başlangıç sayısı] ve pilot eşikleri")
        for k,v in decisions.items():
            print(k,v)
    return dict(revision=REV,complete=not quick,numpy=np.__version__,results=panels,runs=runs)


if __name__ == "__main__":
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument("--quick",action="store_true")
    cli.add_argument("--out")
    args=cli.parse_args()
    report=run(args.quick)
    if args.out:
        with open(args.out,"x",encoding="utf-8") as f:
            json.dump(report,f,allow_nan=False)
