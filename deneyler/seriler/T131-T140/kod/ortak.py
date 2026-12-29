"""Kanalların aynı eylem sonucunda birlikte yanılmasını bağlam bazında ölçer."""

import operator
import struct
import zlib
from itertools import combinations
from math import sqrt


_CIFTLER = tuple(combinations(range(5), 2))
_YER = {p:i for i, p in enumerate(_CIFTLER)}
_SURE = (32, 192)
_DURUM = struct.Struct('<4s160H')
_CRC = struct.Struct('<I')


def _sayi(x, sinir):
    try:
        x = operator.index(x)
    except TypeError as e:
        raise ValueError('Tamsayı bekleniyor') from e
    if not 0 <= x < sinir:
        raise ValueError('Değer aralığı aşıldı')
    return x


def _phi(cells):
    a,b,c,d = cells
    # 00 ikisi yanlış, 11 ikisi doğru. Eşzamanlı ortak hatada pozitif.
    den = (a+b)*(a+c)*(d+b)*(d+c)
    if not den or a*d <= b*c:
        return 0.0
    destek = min(1., a/512, d/512, (a+b+c+d)/3072)
    return destek * (a*d-b*c)/sqrt(den)


class Ortak:
    """Beş kanal, iki bağlam. Yalnız gözlenmiş ikililer yaşlanır."""

    def __init__(self):
        self._tablo = [[0]*4 for _ in range(40)]

    def gozle(self, baglam:int, uyum:dict[int,int]):
        k = _sayi(baglam, 2)
        # Tüm girdiyi önce doğrula. Eksik gözlem herhangi bir tabloyu bozmasın.
        if not isinstance(uyum, dict):
            raise ValueError('Gözlem sözlük olmalı')
        u = {_sayi(i, 5):_sayi(a, 2) for i,a in uyum.items()}
        for i,j in combinations(sorted(u), 2):
            pos = 20*k + 2*_YER[i,j]
            ind = 2*u[i]+u[j]
            for offset, sure in enumerate(_SURE):
                x = self._tablo[pos+offset]
                for t in range(4):
                    x[t] = x[t]*(sure-1)//sure
                x[ind] += 256

    def bag(self, i:int, j:int, baglam:int) -> float:
        i, j, k = _sayi(i, 5), _sayi(j, 5), _sayi(baglam, 2)
        if i == j:
            return 1.0
        pos = 20*k + 2*_YER[min(i,j),max(i,j)]
        hizli = self._tablo[pos]
        yavas = self._tablo[pos+1]
        son_hata = (hizli[0] + max(hizli[1],hizli[2]))/256
        w = .85 * min(1., max(0., (son_hata-1.)/3.))
        return max(0., min(1., w*_phi(hizli) + (1.-w)*_phi(yavas)))

    def dump(self) -> bytes:
        data = _DURUM.pack(b'ORT1', *(v for row in self._tablo for v in row))
        return data + _CRC.pack(zlib.crc32(data))

    @classmethod
    def restore(cls, raw):
        if type(raw) is not bytes or len(raw) != _DURUM.size + _CRC.size:
            raise ValueError('ORT1 boyutu')
        if raw[:4] != b'ORT1' or zlib.crc32(raw[:-4]) != _CRC.unpack(raw[-4:])[0]:
            raise ValueError('ORT1 bütünlüğü')
        a = _DURUM.unpack(raw[:-4])[1:]
        m = cls()
        for i in range(40):
            row = list(a[4*i:4*i+4])
            if sum(row) > _SURE[i%2]*256:
                raise ValueError('ORT1 sayaç sınırı')
            if i%2 and (any(k > h for k,h in zip(m._tablo[i-1],row)) or
                        bool(sum(row)) != bool(sum(m._tablo[i-1]))):
                raise ValueError('ORT1 zaman tabloları')
            m._tablo[i] = row
        return m


# Buradan sonrası denetçidir. Ortak sınıfı üreticinin etiketlerini görmez.
_KOSUL = (
    ('iki',320), ('uc',320), ('bagimsiz',320), ('seyrek',1024),
    ('kismi40',512), ('kismi10',512), ('degisim',640), ('dis_sapma',320),
)
_KOL = ('esit','ham','baglamsiz','ogrenilmis')
_GEL = tuple(range(13410000,13410004))
_SINAMA = tuple(range(13510000,13510016))


def _grup(ad, k, ters=False):
    if ad == 'bagimsiz':
        return ()
    if ad == 'iki':
        return ((0,1),(3,4))[k]
    return ((0,1,2),(2,3,4))[k ^ int(ters)]


def _olay(r, ad, k, ters):
    grup = _grup(ad, k, ters)
    y = r.getrandbits(1)
    ortak = int(r.random() < (.01 if ad == 'seyrek' else .22))
    oy = [y ^ (ortak if i in grup else int(r.random() < .12)) for i in range(5)]
    # Yalnız seçilen ikili eylemin sonucu sunulur, alternatif eylem sorgulanmaz.
    eylem = r.getrandbits(1)
    dis = y ^ (ortak if ad == 'dis_sapma' else 0)
    sonuc = int(eylem == dis)
    return y, oy, eylem, sonuc


def _harita(m, k):
    return {(i,j):m.bag(i,j,k) for i,j in _CIFTLER}


def _agirlik(p):
    return [1/(1+sum(v for ij,v in p.items() if i in ij)) for i in range(5)]


def _iliskiler(m, ad, ters):
    from collections import Counter
    out = Counter()
    for k in (0,1):
        g = _grup(ad,k,ters)
        p = _harita(m,k)
        w = _agirlik(p)
        out['baglam'] += 1
        out['toplam_oy'] += sum(w)
        out['grup_oyu'] += sum(w[i] for i in g)
        for (i,j), v in p.items():
            poz = i in g and j in g
            out['ortak' if poz else 'ayri'] += 1
            out['dogru_bag' if poz else 'yanlis_bag'] += int(v >= .5)
            out['ortak_guc' if poz else 'ayri_guc'] += v
            if ad == 'degisim':
                eski = _grup(ad,k,False)
                if i in eski and j in eski:
                    out['eski_kalan'] += int(v >= .5)
                    out['eski'] += 1
    return out


def _kos(seed, num):
    from collections import Counter
    from random import Random
    ad, n = _KOSUL[num]
    r = Random(100*seed+num)
    m = Ortak()
    ham = [{ij:[0,0] for ij in _CIFTLER} for _ in range(2)]
    gorus = dict(kismi40=.40, kismi10=.10).get(ad,1.)
    degisim = {}
    for t in range(n):
        for k in (0,1):
            _, oy, eylem, sonuc = _olay(r,ad,k,ad == 'degisim' and t>=320)
            u = {i:int((o==eylem)==sonuc) for i,o in enumerate(oy) if r.random() < gorus}
            m.gozle(k,u)
            for i,j in combinations(sorted(u),2):
                h = ham[k][i,j]
                h[0] += int(u[i] == u[j])
                h[1] += 1
        if ad == 'degisim' and t+1-320 in (0,16,64,128,320):
            degisim[str(t+1-320)] = _iliskiler(m,ad,True)
    raw = m.dump()
    tekrar = Ortak.restore(raw)
    assert len(raw) == 328 and raw == tekrar.dump()
    old = [_harita(m,k) for k in (0,1)]
    assert old == [_harita(tekrar,k) for k in (0,1)]
    say = Counter()
    for k in (0,1):
        p = {ij:a/b if b else 0. for ij,(a,b) in ham[k].items()}
        orta = {ij:(old[0][ij]+old[1][ij])/2 for ij in _CIFTLER}
        agir = dict(esit=[1.]*5, ham=_agirlik(p), baglamsiz=_agirlik(orta),
                    ogrenilmis=_agirlik(_harita(tekrar,k)))
        for _ in range(512):
            y,oy,_,_ = _olay(r,ad,k,ad == 'degisim')
            kura = r.getrandbits(1)
            say['n'] += 1
            for kol,w in agir.items():
                fark = sum(v*(2*o-1) for v,o in zip(w,oy))
                cevap = kura if abs(fark) < 1.e-12 else int(fark>0)
                say[kol] += int(cevap == y)
    assert tekrar.dump() == raw
    return _iliskiler(m,ad,ad == 'degisim'), say, degisim


def _ozet(c):
    out = {k:c[k] for k in ('ortak','ayri','dogru_bag','yanlis_bag')}
    out.update(bulma=c['dogru_bag']/c['ortak'] if c['ortak'] else None,
               yanlis_oran=c['yanlis_bag']/c['ayri'],
               ortak_guc=c['ortak_guc']/c['ortak'] if c['ortak'] else None,
               ayri_guc=c['ayri_guc']/c['ayri'],
               etkin_oy=c['toplam_oy']/c['baglam'],
               grup_oyu=c['grup_oyu']/c['baglam'] if c['ortak'] else None)
    if c['eski']:
        out.update(eski_kalan=c['eski_kalan'], eski=c['eski'])
    return out


def _seri(seeds):
    from collections import Counter, defaultdict
    bag, oy, zaman = {}, {}, defaultdict(Counter)
    for idx,(ad,n) in enumerate(_KOSUL):
        ham, sec = Counter(), Counter()
        farklar = []
        for seed in seeds:
            s, t, u = _kos(seed,idx)
            ham.update(s)
            sec.update(t)
            farklar.append(t['ogrenilmis']-t['esit'])
            for key,row in u.items():
                zaman[key].update(row)
        bag[ad] = _ozet(ham) | dict(olay_baglam_basina=n)
        oy[ad] = dict(sec) | dict(fark_pp=100*sum(farklar)/sec['n'],
                                  kazanan=sum(x>0 for x in farklar),
                                  farklar=farklar)
    c134 = {ad:bag[ad]['bulma'] >= .90 and bag[ad]['yanlis_oran'] <= .05
            for ad in ('iki','uc','kismi40')}
    c134['bagimsiz'] = bag['bagimsiz']['yanlis_oran'] <= .05
    c135 = dict(uc_fark=oy['uc']['fark_pp'] >= 10,
                bagimsiz=oy['bagimsiz']['fark_pp'] >= -2,
                kokler=oy['uc']['kazanan'] > len(seeds)//2,
                acilis=True)
    return dict(tohum=seeds, T134=bag, T135=oy,
                degisim={t:_ozet(c) for t,c in zaman.items()},
                kontrol134=c134, kontrol135=c135,
                gecti134=all(c134.values()), gecti135=all(c135.values()))


def birim():
    m = Ortak()
    for i in range(5):
        for j in range(5):
            for k in range(2):
                assert m.bag(i,j,k) == float(i == j)
    m.gozle(0,{})
    m.gozle(1,{0:1})
    assert m.dump() == Ortak().dump()
    for t in range(600):
        bit = t%4 != 0
        m.gozle(0,{0:bit,1:bit,2:not bit,3:1,4:1})
    assert m.bag(0,1,0) > .99 and m.bag(1,0,0) == m.bag(0,1,0)
    assert m.bag(0,1,1) == m.bag(0,2,0) == m.bag(3,4,0) == 0.
    a = m.bag(0,1,0)
    for _ in range(1000):
        m.gozle(0,{0:0,2:1,3:1})
    assert m.bag(0,1,0) == a
    raw = m.dump()
    x = Ortak.restore(raw)
    for t in range(250):
        u = {0:int(t%5>1), 1:int(t%7 != 2)}
        m.gozle(0,u)
        x.gozle(0,u)
    assert m.dump() == x.dump()
    for b in (raw[:-1],raw+b'X',raw[:48]+bytes([raw[48]^1])+raw[49:]):
        try:
            Ortak.restore(b)
        except ValueError:
            continue
        raise AssertionError('Bozuk kayıt kabul edildi')
    raw = m.dump()
    for k,u in ((2,{0:1}), (0,{1:1,2:0,5:1}), (1,{3:2}), (0,{1:.5})):
        try:
            m.gozle(k,u)
        except ValueError:
            assert raw == m.dump()
        else:
            raise AssertionError('Geçersiz girdi kabul edildi')
    return dict(bayt=len(raw), bozuk_paket=3, gecersiz_girdi=4,
                ilk_bag=50, eksik_korundu=True, yeniden_acilis=True)


if __name__ == '__main__':
    import argparse
    import json
    if not __debug__:
        raise RuntimeError("Denetimler açık olmalı")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--gelistirme',action='store_true',help='Yalnız geliştirme kümesi')
    args = ap.parse_args()
    out = dict(birim=birim(), gelistirme=_seri(_GEL))
    if not args.gelistirme:
        out['sinama'] = _seri(_SINAMA)
    print(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2))
