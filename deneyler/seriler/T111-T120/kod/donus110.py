"""T111–T112. Yerelde üretilmiş T110 dizininden eşlenmiş ilk kararlar."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

YENI = (53321930, 63321930, 73321930)
KOLLAR = ('ses_onay', 'piksel4', 'piksel16', 'piksel32')


def eski(br, pcm, look, np):
    used = np.zeros(len(pcm), bool)

    def oku(ids):
        used[ids] = True
        return look(ids)

    ans, n = br.decide(pcm, oku, mode='full', budget=[0, 0])
    assert n == int(used.sum())
    return ans, used


def mini(br, top, preview, size, np):
    """Eşikler önceden sabit. Önizleme yalnız belirtilen ham pikselleri alır."""
    y, x = np.indices((8, 8))
    if size == 4:
        mask = np.isin(y, (2, 5)) & np.isin(x, (2, 5))
    elif size == 16:
        mask = (y % 2 == 0) & (x % 2 == 1)
    elif size == 24:
        mask = ((x+y) % 2 == 0) & (y > 0) & (y < 7)
    elif size == 32:
        mask = (x+y) % 2 == 0
    else:
        raise ValueError("Bilinmeyen piksel sayısı")
    # Her hücredeki katkısı en büyük koordinat. Tam kare ortalamasını okumaz.
    pix = np.array([0, 2, 3, 5, 6, 8, 9, 11])
    raw = preview(pix[y[mask]], pix[x[mask]]).astype(float)
    assert raw.shape == (len(top), size)
    raw -= raw.mean(1, keepdims=True)
    raw /= np.maximum(1., np.linalg.norm(raw, axis=1, keepdims=True))
    bits = np.unpackbits(br.bank['v'], axis=1)[:, mask.ravel()].astype(float)
    scores = raw @ (2*bits-1).T / np.sqrt(size)
    q = scores[np.arange(len(top)), top]
    unique = (scores >= q[:, None]).sum(1) == 1
    return q, unique


def aday(br, pcm, look, preview, kol, z):
    """Yalnızca gözlemler, geçmiş hak sayısı ve donmuş öğrencinin önerisi."""
    np = z.np
    n = len(pcm)
    a, extra, d = br.decide(pcm, None, mode='solo', budget=[0, 0], detail=True)
    assert extra == 0
    top = d['top']
    assert (top >= 0).all() and (a[a >= 0] == top[a >= 0]).all()
    size = 0 if kol == 'ses_onay' else int(kol[6:])
    if size == 0:
        out = a.copy()
        istek = a >= 0
    else:
        q, unique = mini(br, top, preview, size, np)
        # Ses reddettiğinde yalnız güçlü ve tekil görsel destekle geri al.
        destek = (a >= 0) & (q > .16)
        kurtar = (a < 0) & unique & (q > .425)
        out = np.where(destek | kurtar, top, -1)
        istek = ((a >= 0) & (q > -.15) & ~destek) | ((a < 0) & (q > .33) & ~kurtar)
    # Bağımsız iki üst sınır. Önizleme baytları ayrıca sayılır, tekrar kullanım varsayılmaz.
    limit = 28 if size == 24 else 36
    used = np.zeros(n, bool)
    say = 0
    for t, val in enumerate(istek, 1):
        if val and say < t//4 and (say+1)*144 <= (limit-size)*t:
            used[t-1] = True
            say += 1
    ids = np.flatnonzero(used)
    if len(ids):
        v = z.visual(look(ids), br.bank)
        out[ids] = np.where(v == top[ids], v, -1)
    return out, used


def akim(br, pcm, pix, kol, c, z):
    """Ölçüm sayaçları çerçeve ve tekil piksel yollarını ayrı tutar."""
    np = z.np
    n = len(pcm)
    tam = np.zeros(n, int)
    ek = np.zeros(n, int)

    def look(ids):
        assert len(np.unique(ids)) == len(ids)
        tam[ids] += 1
        return pix[ids]

    def preview(yy, xx):
        ek[:] += len(xx)
        return pix[:, yy, xx]

    if kol == 'full':
        ans, used = eski(br, pcm, look, np)
    else:
        ans, used = aday(br, pcm, look, preview, kol, z)
    t = np.arange(1, n+1)
    assert np.array_equal(tam, used)
    assert (tam.cumsum() <= t//4).all()
    byte = tam*144 + ek
    assert (byte.cumsum() <= 36*t).all()
    return ans, used, dict(preview_bytes=int(ek.sum()), visual_bytes=int(byte.sum()),
                           visual_events=int((byte > 0).sum()), audio_bytes=int(pcm.nbytes))


def sayim(br, pcm, pix, kind, y, kol, c, z):
    ans, used, cost = akim(br, pcm, pix, kol, c, z)
    return c.counts(ans, kind, y, used) | cost


def toplam(rows):
    return {k:sum(row[k] for row in rows) for k in rows[0]}


def karar(a, ref):
    n = a['n_group']
    assert n == ref['n_group'] == 1024 and a['n'] == ref['n'] == 3*n
    screen = dict(
        eski_kayip_en_cok_5pp=100*(ref['known_right']-a['known_right']) <= 5*n,
        yanlis_cift_en_az_yari=2*a['mismatch_accepted'] <= ref['mismatch_accepted'],
        yeni_yuzde_5_alti=100*a['novel_accepted'] < 5*n,
        tam_kare_siniri=4*a['visual_reads'] <= a['n'],
        bayt_siniri=4*a['visual_bytes'] <= 144*a['n'])
    strict = 4*a['visual_events'] <= a['n']
    return dict(olcut=screen, gorsel_olay_siniri=strict,
                bayt_ile_gecti=all(screen.values()), tumu_gecti=strict and all(screen.values()))


def run(seri):
    root=Path(__file__).resolve().parents[2]/"T101-T110"/"kod"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    import cift as c
    import zihin as z
    import hizalama as h
    tekrar = c.run(seri)
    ref=json.loads((Path(__file__).resolve().parents[1]/'sonuclar/T111.json').read_text())
    assert tekrar['totals']==ref['ozgun']
    assert tekrar['totals']['full']['mismatch_accepted'] == 955
    assert tekrar['totals']['full']['n_group'] == 1024
    t111 = dict(deney="T111", cift_ayni=True,
                eski_tohum=43321930, ozgun=tekrar['totals'], akislar={})
    t112 = dict(deney="T112", akislar={})
    rows = defaultdict(lambda: defaultdict(list))
    ek = defaultdict(lambda: defaultdict(list))
    for i in range(8):
        s = z.read(seri / 'M110' / f'{i}.json.gz')
        assert (s['i'], s['phase']) == (i, 110)
        br = z.Brain(s)
        start = z.code(br.state())
        for seed in (*YENI, 83321930, 93321930):
            x, pix, kind, y = c.make(i, seed+i)
            shift = h.slide(x, 32)
            aligned = h.align(shift, br.bank)
            for mod, pcm in (('normal', x), ('arti32', shift), ('hizali', aligned)):
                kayit = rows if seed in YENI else ek
                adaylar = KOLLAR if seed in YENI else ('piksel24',)
                for kol in ('full', *adaylar):
                    row = sayim(br, pcm, pix, kind, y, kol, c, z)
                    kayit[f'{seed}_{mod}'][kol].append(row)
                assert z.code(br.state()) == start
    for key, rr in rows.items():
        ref = toplam(rr['full'])
        t111['akislar'][key] = ref
        t112['akislar'][key] = {k:a | karar(a, ref) for k, r in rr.items()
                               if k != 'full' for a in [toplam(r)]}
    t112['gecis'] = {k:{olcut:sum(rec[k][olcut] for rec in t112['akislar'].values())
                         for olcut in ('bayt_ile_gecti', 'tumu_gecti')} for k in KOLLAR}
    # Ana sınama sonrası belirlenen ayrı iki başlangıç kümesinde daha sıkı bayt sınaması.
    t112['ek_bayt'] = {}
    for key, rr in ek.items():
        ref, a = toplam(rr['full']), toplam(rr['piksel24'])
        assert a['visual_bytes'] <= 28 * a['n']
        t112['ek_bayt'][key] = dict(full=ref, piksel24=a, **karar(a,ref),
                                      bazdan_fazla_degil=a['visual_bytes'] <= ref['visual_bytes'])
    for t in (t111, t112):
        t.update(ogrenci=8, degismeyen_ogrenci=8,
                 tohumlar=list(YENI), numpy=z.np.__version__)
    return t111, t112


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Doğrulamalar açık olmalı")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('seri',type=Path,help='M110 dizinini içeren yerel seri çıktısı')
    t111,t112=run(ap.parse_args().seri.resolve())
    for data in (t111,t112):
        dosya=Path(__file__).resolve().parents[1]/'sonuclar'/(data['deney']+'.json')
        ref=json.loads(dosya.read_text())
        assert ref.pop('stage')==int(data['deney'][1:])
        assert data==ref, data['deney']
    print('T111–T112 doğrulandı',t112['gecis'])
