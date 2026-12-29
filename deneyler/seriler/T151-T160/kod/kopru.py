"""T152–154. Dört yerel dal ve 16 ortak birim. Metin eşliği eğitim ipucudur."""
import json
import math
from pathlib import Path
import random
import struct
import sys
import zlib

D = Path(__file__).resolve().parent
K = tuple(tuple(1 if (j & i).bit_count() % 2 == 0 else -1
                for j in range(16)) for i in range(1, 11))
KANAL = (0, 1, 2, 3, 1)  # Kamera ve görsel aynı giriş uzayını kullanır.
SOZ = 'sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split()


def _taban():
    return D.parents[1]/'T111-T120'/'kod'


def _galeri():
    p = _taban()
    sys.path.insert(0, str(p))
    try:
        from hat import Hat
        from duyu import paket, metin
        h = Hat.restore((p/'ilk.bgt').read_bytes())
        lex = [metin(a) for a in SOZ]
        # Eğitimde mevcut bağların ürettiği metin eşleşmelerini kullan.
        # Sınama sırasında eski okuyucuya veya veri dosyasına başvurulmaz.
        es = [[None]*4 for _ in lex]
        for i in range(4):
            for x in h.g[i+1]:
                t = h.oku(paket(i+1, x, 0, 0))
                a = lex.index(t)
                if es[a][i] is not None:
                    raise ValueError('Eşleşme tekil değil')
                es[a][i] = x
        return list(map(tuple, h.g[1:4]))+[tuple(lex)], es
    finally:
        sys.path.pop(0)


def en(v):
    return max(range(10), key=v.__getitem__)


class Kopru:
    """Girişte en yakın prototip, ortada seyrek yerel ağırlıklar ve tanh, çıkışta sabit işaret örüntüleri."""
    def __init__(self, galeri):
        self.g = tuple(tuple(l) for l in galeri)
        if len(self.g) != 4 or any(len(l) != 10 or len(set(l)) != 10 or
           any(type(x) != bytes or len(x) != 16 for x in l) for l in self.g):
            raise ValueError('Galeri')
        self._b = [[int.from_bytes(x, 'little') for x in l] for l in self.g]
        self.w = [[[0]*16 for _ in range(10)] for _ in range(3)]
        self._on = {}  # Yalnız temiz 40 izin türetilen, değişimle silinen önbelleği.

    def yakin(self, i, x):
        if type(x) != bytes or len(x) != 16 or i not in range(5):
            raise ValueError('Kanal veya girdi')
        a = int.from_bytes(x, 'little')
        d = [(a^v).bit_count() for v in self._b[KANAL[i]]]
        j = en(tuple(-v for v in d))
        return j, d[j]

    def _yerel(self, i, x):
        if i not in range(5) or type(x) != bytes:
            raise ValueError('Kanal veya girdi')
        i = KANAL[i]
        if (i, x) in self._on:
            return self._on[i, x]
        j, d = self.yakin(i, x)
        v = K[j] if i == 3 else tuple(math.tanh(a/2) for a in self.w[i][j])
        # Büyük Hamming uzaklığında dalın kazancını azalt.
        q = max(0., 1.-d/64)
        z = tuple(q*a for a in v)
        s = tuple(sum(a*b for a, b in zip(k, z))/16 for k in K)
        if d == 0:
            self._on[i, x] = (z, s)
        return z, s

    def skor(self, girdiler, maske=None):
        """0 ses, 1 görsel, 2 web, 3 metin, 4 kamera. Sözlükte değer 16 bayt."""
        if not girdiler:
            raise ValueError('En az bir dal gerekli')
        if len(girdiler) == 1 and maske is None:
            return self._yerel(*next(iter(girdiler.items())))[1]
        yollar = [self._yerel(i, x)[0] for i, x in sorted(girdiler.items())]
        z = [sum(t)/len(yollar) for t in zip(*yollar)]
        if maske is not None:
            z = [v if j in maske else 0 for j, v in enumerate(z)]
        return tuple(sum(a*b for a, b in zip(k, z))/16 for k in K)

    def tahmin(self, girdiler):
        return en(self.skor(girdiler))

    def esle(self, kanal, iz, ipuclari, koru=True):
        """Yalnız gözlenen diğer dalların öngörüsüyle yerel Hebb adımı. Etiket almaz."""
        if kanal not in range(3) or not ipuclari or any(KANAL[k] == kanal for k in ipuclari):
            raise ValueError('Ayrı öğretici dallar gerekli')
        # Öğretici ilk daldır. Koruma aynı anlamı veren iki dal arar.
        kaynak = [self._yerel(i, x)[1] for i, x in ipuclari.items()]
        karar = en(kaynak[0])
        if koru and (len({KANAL[k] for k in ipuclari}) < 2 or
                     any(en(s) != karar or s[karar] < .5 for s in kaynak)):
            return False
        j, _ = self.yakin(kanal, iz)
        w = self.w[kanal][j]
        self.w[kanal][j] = [max(-4, min(4, a+b)) for a, b in zip(w, K[karar])]
        self._on.pop((kanal, self.g[kanal][j]), None)
        return True

    def dump(self):
        b = b'KB04'+b''.join(x for l in self.g for x in l)
        b += struct.pack('480b', *(a for l in self.w for r in l for a in r))
        return b+struct.pack('<I', zlib.crc32(b))

    @classmethod
    def restore(cls, b):
        if (type(b) != bytes or len(b) != 1128 or b[:4] != b'KB04'
                or zlib.crc32(b[:-4]) != int.from_bytes(b[-4:], 'little')):
            raise ValueError('Köprü kaydı')
        obj = cls([[b[j:j+16] for j in range(i, i+160, 16)]
                   for i in range(4, 644, 160)])
        w = struct.unpack('480b', b[644:-4])
        if any(abs(v) > 4 for v in w):
            raise ValueError('Ağırlık')
        obj.w = [[list(w[j:j+16]) for j in range(i, i+160, 16)]
                 for i in range(0, 480, 160)]
        return obj


def hazirla_kopru():
    g, es = _galeri()
    b = Kopru(g)
    for _ in range(4):
        for x in es:
            for i in range(3):
                b.esle(i, x[i], {3:x[3]}, koru=False)
    return b


def _gurultu(x, adet, rng):
    a = int.from_bytes(x, 'little')
    for j in rng.sample(range(128), adet):
        a ^= 1 << j
    return a.to_bytes(16, 'little')


def _olc():
    g, es = _galeri()
    b = hazirla_kopru()
    raw = b.dump()
    assert Kopru.restore(raw).dump() == raw
    m = [{v[i]:y for y, v in enumerate(es)} for i in range(4)]

    def oy(o):
        l = [0]*10
        for i, x in o.items():
            j, _ = b.yakin(i, x)
            l[m[i][g[i][j]]] += 1
        return en(l)

    temiz = [sum(b.tahmin({i:x[KANAL[i]]}) == y for y, x in enumerate(es))
             for i in range(5)]
    assert temiz == [10]*5
    ret = dict(boy=len(raw), temiz=temiz)
    # Çevrimiçi eşleşme başında ve her 10 çiftten sonra tam okuma.
    a = Kopru(g)
    eg = []
    for tur in range(5):
        eg.append([sum(a.tahmin({i:x[i]}) == y for y, x in enumerate(es))
                   for i in range(3)])
        if tur < 4:
            for x in es:
                for i in range(3):
                    a.esle(i, x[i], {3:x[3]}, koru=False)
    assert a.dump() == raw
    ret['T152'] = dict(ogrenme=eg)
    for t in [16, 36, 48]:
        r = random.Random(15200+t)
        s = dict(n=0,ses=0,gorsel=0,web=0,birlesik=0,oy=0,sessiz=0,gorselsiz=0,websiz=0)
        for _ in range(64):
            for y, x in enumerate(es):
                o = {i:_gurultu(x[i], t, r) for i in range(3)}
                s['n'] += 1
                for i, k in enumerate(['ses', 'gorsel', 'web']):
                    s[k] += b.tahmin({i:o[i]}) == y
                    s[['sessiz','gorselsiz','websiz'][i]] += b.tahmin(
                        {j:v for j,v in o.items() if j != i}) == y
                s['birlesik'] += b.tahmin(o) == y
                s['oy'] += oy(o) == y
        ret['T152'][str(t)] = s
    ret['T153'] = {}
    for n in [1, 2]:
        r = random.Random(15300)
        s = dict(n=0,birlesik=0,oy=0,kabul=0,kabul_dogru=0,sekiz_acik=0)
        for _ in range(64):
            for y, x in enumerate(es):
                alt = (y+r.randint(1,9))%10
                ix = r.sample(range(3), 3)
                o = {i:_gurultu(es[alt if i in ix[:n] else y][i], 16, r) for i in range(3)}
                skor = b.skor(o)
                v = en(skor)
                s['n'] += 1
                s['birlesik'] += v == y
                s['oy'] += oy(o) == y
                s['sekiz_acik'] += en(b.skor(o, range(8))) == y
                if sorted(skor)[-1]-sorted(skor)[-2] > .25:
                    s['kabul'] += 1
                    s['kabul_dogru'] += v == y
        ret['T153'][str(n)] = s
    ret['T154'] = {}
    ikiz = {}
    # T154. Yalnız görsel dal yazılır. Hedef, öğrenciye verilmez.
    # Tüm durumlarda ilk görev değerlendirmeden önce tahmin etmek.
    for kip in ('tek_yalan','cift_yalan','degisim','eksik_degisim'):
        ret['T154'][kip] = {}
        for kol in ('sabit','ilk_dal','uzlasi'):
            toplam = dict(n=0,dogru=0,sabit_hasar=0,degisim_son=0,donus_son=0,
                          yazim=0,agirlik_farki=0,yan_dal_hatasi=0)
            for kok in range(15400,15424):
                rng = random.Random(kok)
                a = Kopru.restore(raw)
                idx = rng.sample(range(10),10)
                yeni = dict(zip(idx, idx[1:]+idx[:1]))
                bozuk = set()
                iz = []
                for tur in range(18):
                    for k in rng.sample(range(10),10):
                        y = yeni[k] if tur < 9 and kip in ('degisim','eksik_degisim') else k
                        tahmin = a.tahmin({1:es[k][1]})
                        iz.append(tahmin)
                        toplam['n'] += 1
                        toplam['dogru'] += int(tahmin == y)
                        if kip in ('tek_yalan','cift_yalan') and tahmin != k:
                            bozuk.add(k)
                        if tur in (8, 17):
                            toplam['degisim_son' if tur == 8 else 'donus_son'] += tahmin == y
                        ilk = yeni[k] if tur < 9 else k
                        ikinci = k if kip == 'tek_yalan' else ilk
                        ipucu = {3:es[ilk][3]}
                        if kip != 'eksik_degisim' or tur >= 9 or tur in (1,4,7):
                            ipucu[0] = es[ikinci][0]
                        if kol != 'sabit':
                            toplam['yazim'] += a.esle(1, es[k][1], ipucu, koru=kol=='uzlasi')
                    if tur == 8:
                        toplam['agirlik_farki'] += sum(v != u for v, u in zip(raw[644:-4], a.dump()[644:-4]))
                        toplam['yan_dal_hatasi'] += sum(a.tahmin({i:x[i]}) != y
                                    for i in (0,2,3) for y,x in enumerate(es))
                    if kip == 'cift_yalan':
                        ikiz[kol,kok,tur] = tuple(iz),a.dump()
                    elif kip == 'degisim':
                        assert ikiz.pop((kol,kok,tur)) == (tuple(iz),a.dump())
                toplam['sabit_hasar'] += len(bozuk)
            ret['T154'][kip][kol] = toplam
    assert b.dump() == raw
    assert not ikiz
    return ret


if __name__ == '__main__':
    d = _olc()
    p = D/'sonuc'/'kopru.json'
    v = json.dumps(d, indent=2, sort_keys=True, ensure_ascii=False)+'\n'
    if p.exists():
        if p.read_text(encoding='utf-8') != v:
            raise AssertionError('Kayıt uyuşmadı')
    else:
        p.write_text(v, encoding='utf-8')
    print('T152–154 doğrulandı')
