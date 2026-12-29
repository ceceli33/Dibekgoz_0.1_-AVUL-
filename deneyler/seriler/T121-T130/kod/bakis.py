"""AVUL 0.3 T125–T126. Yerel dosyaları değiştirmeden karar ve bütçe denetimi."""

from collections import defaultdict
from hashlib import blake2s
from pathlib import Path
import argparse
import json
import sys

ANA = ('normal', 'arti32', 'karisik', 'hizali', 'dengesiz')
EK = ('yeni_olcum', 'tek_tur')
KOLLAR = ('tek', 'tekrar', 'saniye', 'yedek', 'ikinci')
AYRI = (12633000, 12643000)
TOHUM = (12504100, 12511200, 12518300)


def izi(x):
    return blake2s(x.tobytes(), digest_size=8).digest()


class Gecmis:
    """İlk 384 ses için 8 bayt kimlik ve 1 bayt durum, iki bayt sayaç."""
    def __init__(self):
        self.data = bytearray(2 + 384*9)

    def bul(self, key):
        for p in range(2, 2+9*len(self), 9):
            if self.data[p:p+8] == key:
                return self.data[p+8]
        return None

    def ekle(self, key, flag):
        n = len(self)
        if n >= 384:
            raise ValueError("Akış için ayrılan yer doldu")
        p = 2+9*n
        self.data[p:p+8] = key
        self.data[p+8] = flag
        self.data[:2] = (n+1).to_bytes(2, 'little')

    def __len__(self):
        return int.from_bytes(self.data[:2], 'little')


class Kol:
    def __init__(self, ad):
        self.ad = ad
        self.cache = None if ad == 'tek' else Gecmis()
        self.seen = self.used = 0
        self.sec = -1
        self.rules = defaultdict(int)

    def karar(self, t, pcm, top, solo, puan, oku):
        # t akımın yerel sırası. Gelecekteki sorgu sayısını ve türlerini almaz.
        sec = (t * 1024) // 16000
        if self.ad == 'saniye' and sec != self.sec:
            self.seen = self.used = 0
        self.sec = sec
        self.seen += 1
        key = izi(pcm) if self.cache is not None else None
        flag = self.cache.bul(key) if self.cache is not None else None
        if flag in (1, 2):
            # Deneyde önceki tam kare aynı çiftin yalnız bir sunumuna ait.
            self.rules['ters'] += 1
            return -1 if flag == 2 else top
        hak = self.used < self.seen // 4
        bak = hak and (flag == 0 or solo >= 0 or puan >= .22)
        if flag is None and self.ad == 'yedek':
            bak = self.seen // 4 - self.used > 4 and puan >= .70
        if flag is None and self.ad == 'ikinci':
            bak = False
        kayit = 0
        if bak:
            self.used += 1
            self.rules['ikinci_bakis' if flag == 0 else 'ilk_bakis'] += 1
            kabul = oku(self.ad, top)
            kayit = 2 if kabul else 1
            ans = top if kabul else -1
        elif flag == 0:
            self.rules['yalniz_tekrar'] += 1
            ans = top
        else:
            self.rules['yalniz_ses'] += 1
            ans = solo
        if flag is None and self.cache is not None:
            self.cache.ekle(key, kayit)
        return ans


def _olc(c, pred, mask, kind, y):
    known, bad, new = (kind == j for j in range(3))
    return dict(n=len(y), eski=int(known.sum()), uyumsuz=int(bad.sum()), yabanci=int(new.sum()),
                eski_dogru=int(((pred == y) & known).sum()),
                eski_yanlis=int(((pred != y) & known & (pred >= 0)).sum()),
                eski_ret=int(((pred < 0) & known).sum()),
                yanlis_cift=int(((pred >= 0) & bad).sum()),
                yeni_kabul=int(((pred >= 0) & new).sum()),
                dogru=int((pred == y).sum()), kare=int(mask.sum()), bayt=144*int(mask.sum()))


def _denek(br, x, v, z):
    np = z.np
    kollar = [Kol(k) for k in KOLLAR]
    mask = {k:np.zeros(len(x), bool) for k in (*KOLLAR, 'full')}
    sonuc = {k:np.full(len(x), -1, int) for k in KOLLAR}
    solo = []
    for t, pcm in enumerate(x):
        def oku(ad, top):
            if mask[ad][t]:
                raise AssertionError("Yinelenen okuma")
            mask[ad][t] = True
            # Görüntüye yalnız bu çağrıda ve yalnız o anın satırında erişilir.
            jj, d, _ = z.match(v[t:t+1], br.bank, 'v')
            a, b = np.partition(d[0], 1)[:2]
            return bool(jj[0] == top and a < .32 and a < b)

        j, bilgi = z.inputs(pcm[None, :], br.bank)
        p, _ = br.gate.scores(bilgi)
        top = int(br.av[j[0]])
        assert 0 <= top < z.N
        uyg = (br.table[z.voltage(p, bilgi)[0]] if abs(p[0,0]-p[0,2]) < .35
               else p[0,0] > p[0,2])
        ses = top if uyg else -1
        solo.append(ses)
        for kol in kollar:
            sonuc[kol.ad][t] = kol.karar(t, pcm, top, ses, float(p[0,0]), oku)
    # Özgün yöntemler ayrı çalışır. Sonuçları çevrimiçi kollara aktarılmaz.
    s, n = br.decide(x, None, mode='solo', budget=[0,0])
    assert n == 0 and np.array_equal(s, solo)

    def full(ids):
        assert len(ids) == len(np.unique(ids))
        mask['full'][ids] = True
        return v[ids]

    sonuc['full'], n = br.decide(x, full, mode='full', budget=[0,0])
    assert mask['full'].sum() == n
    t = np.arange(len(x))
    for k, m in mask.items():
        assert (m.cumsum() <= (t+1)//4).all()
    sec = t*1024//16000
    for s in np.unique(sec):
        m = mask['saniye'][sec == s]
        assert (m.cumsum() <= np.arange(1,len(m)+1)//4).all()
    return sonuc, mask, {k.ad:dict(k.rules) for k in kollar}


def _gruplar(x):
    d = defaultdict(list)
    for j, pcm in enumerate(x):
        d[izi(pcm)].append(j)
    # Gizli eşlemeyi kullanmadan yinelenme ve kısa anahtar çakışması kontrolü.
    for ix in d.values():
        assert all(x[j].tobytes() == x[ix[0]].tobytes() for j in ix)
    return list(d.values())


def _tavan(x, kind, np):
    """Yalnız denetçi. Rastgele sunum yönleri üzerinde beklenen isabet farkı."""
    from scipy.optimize import linear_sum_assignment
    grp = _gruplar(x)
    assert all(len(g) in (1,2) for g in grp)
    assert all(kind[g[0]] == 2 if len(g) == 1 else set(kind[g]) == {0,1} for g in grp)
    ikili = np.asarray([g for g in grp if len(g) == 2]) + 1
    rights = np.arange(4,len(x)+1,4)
    # Her hak en çok bir çifte, her çift en çok bir hakka atanır.
    # İlk sunuma yetişiyorsa iki, yalnız ikinciye yetişiyorsa bir yarım puan.
    w = (ikili[:,None,:] >= rights[None,:,None]).sum(axis=2)
    u,j = linear_sum_assignment(w, maximize=True)
    weights = w[u,j]
    return dict(cift=len(ikili), tekil=len(grp)-len(ikili), hak=len(rights),
                tek_tavan=min(len(rights), 2*len(ikili))/2,
                tekrar_tavan=int(weights.sum())/2,
                iki_puan=int((weights==2).sum()), bir_puan=int((weights==1).sum()))


def _akimlar(i, seed, c, z, h):
    np = z.np
    x,v,k,y = c.make(i, seed)
    yield 'normal', x,v,k,y
    yield 'arti32', h.slide(x,32),v,k,y
    rnd = np.random.default_rng([seed, 125])
    grp = _gruplar(x)
    mix = x.copy()
    for g in grp:
        dx = int(rnd.choice(np.arange(-48,49,16)))
        mix[g] = h.slide(x[g], dx)
    yield 'karisik', mix,v,k,y
    yield 'hizali', mix,v,k,y
    take = np.sort(np.concatenate([np.flatnonzero(k==0)] +
                   [rnd.choice(np.flatnonzero(k==j), 64, replace=False) for j in (1,2)]))
    yield 'dengesiz', x[take],v[take],k[take],y[take]

    # Kaynağın ikinci sesini bağımsız örnekle. Her adres aynı dört gürültüyü görür.
    pairs = [sorted(g,key=lambda j:k[j]) for g in grp if len(g)==2]
    x2 = x.copy()
    perm, _ = z.seq(z.streams(i))
    for src, address in enumerate(perm):
        ids = [bad for good,bad in pairs if y[good] == address]
        assert len(ids) == len(c.NOISES) == 4
        for idx, noise in zip(rnd.permutation(ids), c.NOISES):
            x2[idx] = z.raw(z.streams(i), np.array([src]), 'a', noise, rnd)[0]
    assert len(_gruplar(x2)) == len(x2)
    yield 'yeni_olcum', x2,v,k,y

    # Aynı ses iki kez doğru veya iki kez yanlış eşle sunulsun.
    v2,k2,y2 = v.copy(),k.copy(),y.copy()
    for p, pair in enumerate(rnd.permutation(pairs)):
        source = pair[int(p >= len(pairs)//2)]
        v2[pair], k2[pair], y2[pair] = v[source], k[source], y[source]
    yield 'tek_tur', x,v2,k2,y2


def _topla(rows):
    return {k:sum(a.get(k,0) for a in rows) for k in sorted(set().union(*rows))}


def _kabul(a, b):
    assert a['eski'] == b['eski'] and a['uyumsuz'] == b['uyumsuz'] and a['yabanci'] == b['yabanci']
    c = dict(eski=100*(b['eski_dogru']-a['eski_dogru']) <= 5*b['eski'],
             cift=2*a['yanlis_cift'] <= b['yanlis_cift'],
             yeni=100*a['yeni_kabul'] < 5*a['yabanci'],
             gorsel=4*a['kare'] <= a['n'])
    return dict(kosullar=c, gecti=all(c.values()))


def run(root):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "T101-T110" / "kod"))
    import cift as c
    import zihin as z
    import hizalama as h
    import scipy
    records = defaultdict(lambda:defaultdict(list))
    bound = defaultdict(list)
    for i in range(8):
        br = z.Brain(z.read(root / 'seri' / 'M110' / f'{i}.json.gz'))
        assert br.s['i'] == i and br.s['phase'] == 110
        start = z.code(br.state())
        for base in (*TOHUM, *AYRI):
            for ad,x,v,k,y in _akimlar(i,base+i,c,z,h):
                if ad == 'hizali':
                    # Her hizalama yalnız o anın PCM kaydını ve donmuş galeriyi kullanır.
                    x = h.align(x, br.bank)
                key = f'{base}_{ad}'
                ans, masks, rules = _denek(br,x,v,z)
                for name, pred in ans.items():
                    row = _olc(c,pred,masks[name],k,y)
                    assert row['eski_dogru'] + row['eski_yanlis'] + row['eski_ret'] == row['eski']
                    assert row['dogru'] == row['eski_dogru'] + row['yabanci'] - row['yeni_kabul'] + row['uyumsuz'] - row['yanlis_cift']
                    records[key][name].append(row | rules.get(name,{}))
                if ad in ANA[:4] and base in TOHUM:
                    bound[key].append(_tavan(x,k,z.np))
                assert z.code(br.state()) == start
    t125, t126 = {}, {}
    for key, rec in records.items():
        a = {k:_topla(rows) for k,rows in rec.items()}
        full = a['full']
        if key in bound:
            oracle = _topla(bound[key])
            need = full['eski_dogru'] - full['eski']//20 - full['yanlis_cift']//2
            oracle.update(gereken_fark=need, tek_tavan_asildi=need>oracle['tek_tavan'],
                          tekrar_tavan_asildi=need>oracle['tekrar_tavan'])
            t125[key] = oracle
        for name in KOLLAR:
            a[name].update(_kabul(a[name],full))
        t126[key] = a
    def puan(modes, seeds=TOHUM):
        return {k:sum(t126[f'{s}_{a}'][k]['gecti'] for s in seeds for a in modes)
                for k in KOLLAR} | dict(n=len(seeds)*len(modes))
    kontrol = dict(tohum=AYRI, ana=puan(ANA, AYRI), bozma=puan(EK, AYRI),
                   kosul={k:puan([k], AYRI) for k in ANA+EK})
    kontrol['akimlar'] = {f'{s}_{a}':t126.pop(f'{s}_{a}') for s in AYRI for a in ANA+EK}
    return dict(ayri=kontrol, degismeyen_ogrenci=8, numpy=z.np.__version__,
                scipy=scipy.__version__, onek_dogrulandi=True,
                ek_bellek_bayt=len(Gecmis().data), tohum=TOHUM,
                T125=t125, T126=t126, ana=puan(ANA), bozma=puan(EK),
                kosul={k:puan([k]) for k in ANA+EK})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Denetimler açık olmalı")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cikti',type=Path, help='T110 tekrarının seri/ klasörünü barındıran yol')
    opt = p.parse_args()
    print(json.dumps(run(opt.cikti.resolve()), ensure_ascii=False, indent=2, allow_nan=False))
