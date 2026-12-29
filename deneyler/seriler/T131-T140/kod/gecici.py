"""T136–137. On sözcüklük kalıcı bellek ve anahtar başına iki geçici rakip."""
from dataclasses import dataclass, field
from struct import Struct
from zlib import crc32

_BAS = Struct("<4sBB")
_SATIR = Struct("<BBBBIB")
_YUVA = Struct("<BBII")
_CRC = Struct("<I")
_BOS = 255


def _sayi(x, n=10):
    if type(x) is not int or not 0 <= x < n:
        raise ValueError("geçersiz kimlik")
    return x


@dataclass
class _Puan:
    deger: int
    puan: int
    ilk: int
    son: int


@dataclass
class _Kayit:
    etkin: int
    yedek: int = _BOS
    bekleyen: int = _BOS
    olay: int = -1
    rakip: list = field(default_factory=list)

    def sirala(self):
        self.rakip = sorted((p for p in self.rakip if p.puan),
                            key=lambda p: (p.puan, p.son), reverse=True)

    def isle(self, v, yon):
        if not yon:
            return
        if v == self.etkin:
            if yon > 0:
                for p in self.rakip:
                    p.puan -= 1
                self.sirala()
            return
        p = next((x for x in self.rakip if x.deger == v), None)
        if yon < 0:
            if p is not None:
                p.puan -= 1
                self.sirala()
            return
        if p is None:
            if len(self.rakip) == 2:
                self.rakip.pop()
            p = _Puan(v, 0, self.olay, self.olay)
            self.rakip.append(p)
        p.puan += 1
        p.son = self.olay
        self.sirala()
        diger = next((x.puan for x in self.rakip if x.deger != v), 0)
        if p.puan >= 6 and p.puan - diger >= 2:
            self.yedek, self.etkin = self.etkin, v
            self.rakip.clear()
        elif min(p.puan, diger) >= 6:
            for x in self.rakip:
                x.puan -= 1


class Gecici:
    """Artan olay, ardından aynı olayın tek sonucu. Bekleyen öneri de kaydedilir."""
    def __init__(self):
        self._d = {}

    def basla(self, k: int, eski: int):
        if _sayi(k) in self._d:
            raise ValueError("kayıt zaten var")
        self._d[k] = _Kayit(_sayi(eski))

    def oner(self, k: int, aday: int, olay: int):
        s = self._d[_sayi(k)]
        _sayi(aday)
        _sayi(olay, 2**32)
        if s.bekleyen != _BOS or olay <= s.olay:
            return False
        s.bekleyen, s.olay = aday, olay
        return True

    def kanit(self, k: int, olay: int, yon: int):
        s = self._d[_sayi(k)]
        _sayi(olay, 2**32)
        if type(yon) is not int or yon not in (-1, 0, 1):
            raise ValueError("kanıt yönü")
        if s.bekleyen == _BOS or s.olay != olay:
            return False
        v, s.bekleyen = s.bekleyen, _BOS
        s.isle(v, yon)
        return True

    def oku(self, k: int):
        return self._d[_sayi(k)].etkin

    def aday(self, k: int):
        s = self._d[_sayi(k)]
        if s.bekleyen != _BOS:
            return s.bekleyen if s.bekleyen != s.etkin else None
        return s.rakip[0].deger if s.rakip else None

    def durum(self, k: int):
        s = self._d[_sayi(k)]
        return dict(etkin=s.etkin, yedek=None if s.yedek == _BOS else s.yedek,
                    bekleyen=None if s.bekleyen == _BOS else s.bekleyen, olay=s.olay,
                    rakip=[dict(deger=p.deger, puan=p.puan, ilk=p.ilk, son=p.son)
                           for p in s.rakip])

    def geri_al(self, k: int):
        s = self._d[_sayi(k)]
        if s.bekleyen != _BOS or s.yedek == _BOS:
            return False
        s.etkin, s.yedek = s.yedek, _BOS
        s.rakip.clear()
        return True

    def dump(self):
        r = bytearray(_BAS.pack(b"GC01", 0, len(self._d)))
        for k, s in sorted(self._d.items()):
            r += _SATIR.pack(k, s.etkin, s.yedek, s.bekleyen, max(s.olay, 0), int(s.olay >= 0))
            for p in s.rakip:
                r += _YUVA.pack(p.deger, p.puan, p.ilk, p.son)
            r += _YUVA.pack(_BOS, 0, 0, 0) * (2-len(s.rakip))
        r += _CRC.pack(crc32(r))
        return bytes(r)

    @classmethod
    def restore(cls, raw):
        if (type(raw) is not bytes or not 10 <= len(raw) <= 300
                or _CRC.unpack_from(raw, len(raw)-4)[0] != crc32(raw[:-4])):
            raise ValueError("bozuk kayıt")
        surum, bayrak, n = _BAS.unpack_from(raw)
        if surum != b"GC01" or bayrak or n > 10 or len(raw) != 10 + 29*n:
            raise ValueError("geçersiz üstbilgi")
        m, pos = cls(), _BAS.size
        for _ in range(n):
            k, etkin, yedek, bekleyen, olay, var = _SATIR.unpack_from(raw, pos)
            pos += _SATIR.size
            if (k in m._d or k >= 10 or etkin >= 10 or yedek == etkin or var > 1
                    or any(x >= 10 and x != _BOS for x in (yedek, bekleyen))
                    or not var and (yedek != _BOS or bekleyen != _BOS or olay)):
                raise ValueError("kayıt alanı")
            s = _Kayit(etkin, yedek, bekleyen, olay if var else -1)
            for _ in range(2):
                v, puan, ilk, son = _YUVA.unpack_from(raw, pos)
                pos += _YUVA.size
                if v == _BOS:
                    continue
                if (v >= 10 or v == etkin or not 1 <= puan <= 6 or son < ilk+puan-1
                        or son > s.olay or bekleyen != _BOS and son == s.olay
                        or any(p.deger == v or p.son == son for p in s.rakip)):
                    raise ValueError("geçici alan")
                s.rakip.append(_Puan(v, puan, ilk, son))
            if len(s.rakip) == 2 and min(p.puan for p in s.rakip) >= 6:
                raise ValueError("eşik çelişkisi")
            s.sirala()
            m._d[k] = s
        if m.dump() != raw:
            raise ValueError("kuralsız kayıt")
        return m


def _olay(m, k, e, v, yon):
    assert m.oner(k, v, e)
    assert m.kanit(k, e, yon)


def _red(tip, fn, *args):
    try:
        fn(*args)
    except tip:
        return
    raise AssertionError("geçersiz çağrı kabul edildi")


def _t136():
    from itertools import product
    n = erken = degisim = 0
    for dizi in product((-1, 0, 1), repeat=6):
        m = Gecici()
        m.basla(0, 0)
        for j, d in enumerate(dizi):
            _olay(m, 0, j, 1, d)
            if j < 5:
                erken += int(m.oku(0) != 0)
        assert m.oku(0) == int(all(x == 1 for x in dizi))
        n += 1
        degisim += int(m.oku(0) == 1)
    assert n == 729 and degisim == 1 and erken == 0
    m = Gecici()
    for k in range(10):
        m.basla(k, k)
    _red(ValueError, m.basla, 0, 1)
    _red(ValueError, m.basla, 10, 1)
    _red(ValueError, m.oner, 0, -1, 0)
    _red(ValueError, m.oner, 0, 10, 0)
    _red(ValueError, m.oner, 0, 1, 2**32)
    _red(ValueError, m.kanit, 0, 0, 2)
    _red(KeyError, Gecici().oku, 0)
    ara = 0
    for k in range(10):
        v = (k+1) % 10
        for j in range(6):
            assert m.oner(k, v, j) and m.aday(k) == v
            raw = m.dump()
            assert not m.oner(k, v, j) and not m.oner(k, v, j+1)
            assert not m.kanit(k, j+1, -1)
            assert not m.kanit((k+1)%10, j, 1)
            assert raw == m.dump()
            y = Gecici.restore(raw)
            assert y.kanit(k, j, 1) and m.kanit(k, j, 1)
            assert not m.kanit(k, j, -1) and not m.oner(k, v, j)
            assert y.dump() == m.dump()
            ara += 1
        assert m.oku(k) == v and m.aday(k) is None
        for j in range(6, 14):
            _olay(m, k, j, (k+2+j%2)%10, 1)
        assert [p["puan"] for p in m.durum(k)["rakip"]] == [4, 4]
        _olay(m, k, 14, v, 1)
        assert [p["puan"] for p in m.durum(k)["rakip"]] == [3, 3]
        assert m.oner(k, (k+4)%10, 15)
    raw = m.dump()
    assert len(raw) == 300 and Gecici.restore(raw).dump() == raw
    for i in range(len(raw)):
        _red(ValueError, Gecici.restore, raw[:i])
        _red(ValueError, Gecici.restore, raw[:i]+bytes([raw[i]^1])+raw[i+1:])
    for i, hata in [(0, 1), (4, 5), (5, 11), (6, 12), (7, 10),
                    (8, 1), (9, 12), (14, 2), (15, 10), (16, 7)]:
        govde = raw[:i] + bytes([hata]) + raw[i+1:-4]
        _red(ValueError, Gecici.restore, govde+_CRC.pack(crc32(govde)))
    y = Gecici.restore(raw)
    for k in range(10):
        assert not y.geri_al(k)
        assert y.kanit(k, 15, 1)
        assert [p["deger"] for p in y.durum(k)["rakip"]] == [(k+3)%10, (k+4)%10]
        assert y.geri_al(k) and y.oku(k) == k
        assert not y.geri_al(k) and y.aday(k) is None
        assert not y.oner(k, (k+1)%10, 15)
    b = Gecici()
    b.basla(0, 0)
    for j in range(128):
        _olay(b, 0, j, 1+j%2, 1)
        assert b.oku(0) == 0
    puan = [p["puan"] for p in b.durum(0)["rakip"]]
    assert puan == [5, 5]
    _olay(b, 0, 128, 1, 1)
    assert b.oku(0) == 0
    _olay(b, 0, 129, 1, 1)
    assert b.oku(0) == 1
    _olay(b, 0, 2**32-1, 0, 0)
    assert not b.oner(0, 0, 0)
    return dict(dizi=n, degisti=degisim, erken=erken, ara_kayit=ara, yedekle_donus=10,
                tam_durum_bayt=len(raw), kesilme_red=len(raw), tek_bit_red=len(raw),
                yapi_red=10, iki_rakip_esit_destek=128, ilk_128_sonunda=puan,
                ustunlukla_geciste_ek_olay=2, etkin_destegi_iki_puani_azaltti=True,
                ucuncu_rakip_dogru_yuvaya=10)


def _baski():
    sonuc = []
    for n in [1, 4, 5, 6, 8, 32]:
        m = Gecici()
        m.basla(0, 0)
        kalici = acele = 0
        donus = None
        for j in range(n+12):
            v = int(j < n)
            _olay(m, 0, j, v, 1)
            karar = m.oku(0)
            aday = m.aday(0)
            kalici += int(karar != 0)
            acele += int((aday if aday is not None else karar) != 0)
            if j >= n and not karar and donus is None:
                donus = j-n+1 if n >= 6 else 0
        assert kalici == (n if n >= 6 else 0)
        assert donus == (6 if n >= 6 else 0)
        sonuc.append(dict(baski=n, toplam=n+12, kalici_yanlis=kalici,
                          geciciye_oncelik_yanlis=acele, dogal_donus=donus))
    return sonuc


def _onceki(akis, mod):
    """T130'daki ilk kabul ve maliyetin bu ikili görevdeki açık karşılığı."""
    n = puan = 0
    if mod == "dondur":
        return None, 0
    for t, satir in enumerate(akis, 1):
        if mod == "t130_tek":
            n += 1
            puan = max(0, puan+satir[0])
            if puan == 6:
                return t, n
        elif mod == "t130_kr01":
            olumlu = 0
            for j, d in enumerate(satir, 1):
                n += 1
                olumlu += int(d == 1)
                if olumlu == 3:
                    return t, n
                if j - olumlu == 3:
                    break
        else:
            raise ValueError("bilinmeyen yöntem")
    return None, n


def _yeni(akis):
    """Her tur aynı aday önerilir. Doğru cevap ve akışın koşulu verilmez."""
    m = Gecici()
    m.basla(0, 0)
    ilk = None
    kalici, acele = [], []
    for t, satir in enumerate(akis, 1):
        _olay(m, 0, t, 1, satir[0])
        y, a = m.oku(0), m.aday(0)
        if y == 1 and ilk is None:
            ilk = t
        kalici.append(y)
        acele.append(a if a is not None else y)
    return ilk, kalici, acele


def _akis(hatalar, blok, degisim):
    return [tuple((1 if degisim and t >= 32 else -1) * (-1 if ters else 1)
                  for ters in (hatalar[t] if blok == 0 else [hatalar[t-t%blok][0]]*5))
            for t in range(64)]


def _t137():
    from collections import Counter
    from random import Random
    from statistics import median
    kollar = ("t130_kr01", "dondur", "t130_tek", "gecici")
    rapor = {}
    for ad, blok in [("bagimsiz", 0), ("tur_ici_ortak", 1), ("dort_tur", 4), ("kalici_sapma", 64)]:
        c = {kol: Counter() for kol in kollar}
        sure = {kol: [] for kol in kollar}
        for i in range(1024):
            r = Random(990124+i)
            hata = [tuple(r.random() < .15 for _ in range(5)) for _ in range(64)]
            sabit = _akis(hata, blok, False)
            degisen = _akis(hata, blok, True)
            assert sabit[:32] == degisen[:32]
            ilk_a, kalici, acele = _yeni(sabit)
            ilk_b, yeni, gecici = _yeni(degisen)
            assert kalici[:32] == yeni[:32]
            for kol in kollar:
                z = c[kol]
                if kol == "gecici":
                    a, b = ilk_a, ilk_b
                    n = p = 64
                    z["sabit_kalici_yanlis_adim"] += sum(kalici)
                    z["sabit_gecici_oncelikli_yanlis_adim"] += sum(acele)
                    z["degisim_kalici_yanlis_adim"] += sum(y != int(j >= 32) for j, y in enumerate(yeni))
                    z["degisim_gecici_oncelikli_yanlis_adim"] += sum(y != int(j >= 32) for j, y in enumerate(gecici))
                    z["sabit_son_yanlis"] += kalici[-1]
                    z["degisim_son_dogru"] += yeni[-1]
                else:
                    a, n = _onceki(sabit, kol)
                    b, p = _onceki(degisen, kol)
                    if kol == "t130_tek":
                        assert a == ilk_a and b == ilk_b
                z["sabit_isaret"] += n
                z["degisim_isaret"] += p
                z["sabit_bozulan_64"] += int(a is not None)
                z["erken_hata_32"] += int(b is not None and b <= 32)
                z["degisti_ama_dondu"] += int(b is None)
                z["temiz_gecis"] += int(b is not None and b > 32)
                if b is not None and b > 32:
                    sure[kol].append(b-32)
        rapor[ad] = {}
        for kol, z in c.items():
            assert z["temiz_gecis"] + z["degisti_ama_dondu"] + z["erken_hata_32"] == 1024
            koruma = 100*z["sabit_bozulan_64"] <= 5*1024
            gecis = 100*z["temiz_gecis"] >= 90*1024
            rapor[ad][kol] = dict(**z, koruma=koruma, gecis=gecis, gecti=koruma and gecis,
                                  ortanca=median(sure[kol]) if sure[kol] else None)
    assert rapor["bagimsiz"]["t130_kr01"]["sabit_bozulan_64"] == 838
    assert rapor["bagimsiz"]["t130_kr01"]["temiz_gecis"] == 441
    assert rapor["bagimsiz"]["gecici"] == rapor["tur_ici_ortak"]["gecici"]
    return dict(n=1024, tohum=[990124, 991147], hata=.15, tur=64, degisim=33, kosullar=rapor,
                baski=_baski())


def _rekabet():
    """İlk sonuçlardan sonra eklenen tek yuva karşılaştırması, yeni satırlar."""
    from collections import Counter
    from random import Random
    toplam = {}
    for n in (2, 3, 9):
        o = {}
        for yuva in (1, 2):
            c = Counter()
            for i in range(512):
                r = Random(14013600+i)
                b = Gecici()
                b.basla(0, 0)
                erken = False
                firsat = 0
                for t in range(64):
                    v = 1 + int(n*r.random())
                    gercek = int(t >= 32)
                    dogru = v == gercek
                    ters, eksik = r.random() < .15, r.random() < .10
                    yon = 0 if eksik else (1 if dogru != ters else -1)
                    firsat += int(v == 1 and yon == 1)
                    # Tek yuvada yeni olumlu rakip mevcut rakibin yerini alır.
                    s = b._d[0]
                    if yuva == 1 and yon == 1 and v != s.etkin and s.rakip and s.rakip[0].deger != v:
                        s.rakip.clear()
                    _olay(b, 0, t, v, yon)
                    assert len(s.rakip) <= yuva
                    if t < 32 and b.oku(0) != 0:
                        erken = True
                c["erken_hata"] += int(erken)
                c["koruyup_sonda_dogru"] += int(not erken and b.oku(0) == 1)
                c["son_dogru"] += int(b.oku(0) == 1)
                c["eski_cevapta_kaldi"] += int(b.oku(0) == 0)
                c["alti_olumluya_erisen"] += int(firsat >= 6)
                assert b.oku(0) != 1 or firsat >= 6
            o[yuva] = dict(c)
        toplam[n] = o
    return dict(sonradan_eklendi=True, tohumlar=[14013600, 14014111], n=512,
                hata=.15, belirsiz=.1, alternatif_yuva=toplam)


def test():
    if not __debug__:
        raise RuntimeError("Denetimler için Python -O kullanmayın")
    return dict(surum="GC01", sentetik=True, t136=_t136(), t137=_t137(), ek_rekabet=_rekabet())


if __name__ == "__main__":
    import json
    print(json.dumps(test(), ensure_ascii=False, sort_keys=True, indent=2))
