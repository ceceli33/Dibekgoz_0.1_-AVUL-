"""T122–124. Dış öneriyi deneme sonuçlarından ayrı tutan on kayıtlık bellek."""
from dataclasses import dataclass
from hashlib import blake2s
from struct import Struct
from zlib import crc32

_BAS = Struct("<4sBB")
_KAYIT = Struct("<16s16s16s16sBBBB")
_PENCERE = Struct("<IQ")
_CRC = Struct("<I")
_BOS = bytes(16)
_AD = ("ilk", "deneme", "onay", "ret", "geri", "iptal")


def _iz(x):
    if type(x) is not bytes or len(x) != 16:
        raise ValueError("16 baytlık iz gerekli")
    return x


def _olay(n):
    if type(n) is not int or not 0 <= n < 2**32:
        raise ValueError("uint32 olay gerekli")


@dataclass
class _Satir:
    etkin: bytes
    aday: bytes | None = None
    onceki: bytes | None = None
    evre: int = 0
    arti: int = 0
    eksi: int = 0
    bos: int = 0
    son: int = 0
    iz: int = 0

    def tanik(self, e, sirali):
        if sirali:
            fark = e - self.son
            if fark > 0:
                self.iz = ((self.iz << min(64, fark)) & (2**64-1)) | 1
                self.son = e
            elif fark <= -64 or self.iz & (1 << -fark):
                return False
            else:
                self.iz |= 1 << -fark
        else:
            # Her 64 bitlik bölgede bir konum. Doyumda yeni olay reddedilebilir.
            d = blake2s(e.to_bytes(4, "little"), digest_size=4, person=b"Koru1").digest()
            bit = sum(1 << (64*i + (x & 63)) for i, x in enumerate(d))
            if self.iz & bit == bit:
                return False
            self.iz |= bit
        return True


class Koru:
    """Anahtar başına bir kalıcı değer, bir geçici aday, bir önceki değer."""
    def __init__(self, sirali=True):
        if type(sirali) is not bool:
            raise ValueError("kimlik kipi")
        self._sirali = sirali
        self._d = {}

    def basla(self, k: bytes, eski: bytes):
        _iz(k)
        _iz(eski)
        if k in self._d:
            raise ValueError("mevcut kaydın üzerine başlangıç yazılamaz")
        if len(self._d) >= 10:
            raise OverflowError("on kayıt dolu")
        self._d[k] = _Satir(eski)

    def oner(self, k: bytes, aday: bytes, olay: int):
        s = self._d[_iz(k)]
        _iz(aday)
        _olay(olay)
        if s.aday is not None or s.etkin == aday or not s.tanik(olay, self._sirali):
            return False
        s.aday, s.evre = aday, 1
        s.arti = s.eksi = s.bos = 0
        return True

    def kanit(self, k: bytes, aday: bytes, olay: int, sonuc: int):
        s = self._d[_iz(k)]
        _iz(aday)
        _olay(olay)
        if type(sonuc) is not int or sonuc not in (-1, 0, 1):
            raise ValueError("sonuç -1, 0 veya +1 olmalı")
        if s.aday != aday or not s.tanik(olay, self._sirali):
            return False
        s.arti += int(sonuc == 1)
        s.eksi += int(sonuc == -1)
        s.bos += int(sonuc == 0)
        if s.arti == 3:
            s.onceki, s.etkin, s.aday, s.evre = s.etkin, s.aday, None, 2
        elif s.eksi + s.bos == 3:
            s.aday, s.evre = None, 3
        return True

    def oku(self, k: bytes):
        return self._d[_iz(k)].etkin

    def aday(self, k: bytes):
        return self._d[_iz(k)].aday

    def durum(self, k: bytes):
        s = self._d[_iz(k)]
        return dict(evre=_AD[s.evre], acik=s.aday is not None, yedek=s.onceki is not None,
                    olumlu=s.arti, olumsuz=s.eksi, belirsiz=s.bos,
                    deneme=s.arti+s.eksi+s.bos, dolu_bit=s.iz.bit_count())

    def vazgec(self, k: bytes):
        s = self._d[_iz(k)]
        if s.aday is None:
            return False
        s.aday, s.evre = None, 5
        return True

    def geri_al(self, k: bytes):
        s = self._d[_iz(k)]
        if s.aday is not None or s.onceki is None:
            return False
        s.etkin, s.onceki, s.evre = s.onceki, None, 4
        s.arti = s.eksi = s.bos = 0
        return True

    def dump(self):
        raw = bytearray(_BAS.pack(b"KR01", int(self._sirali), len(self._d)))
        for k, s in sorted(self._d.items()):
            f = s.evre | (8 if s.onceki is not None else 0)
            raw += _KAYIT.pack(k, s.etkin, s.aday or _BOS, s.onceki or _BOS, f,
                               s.arti, s.eksi, s.bos)
            raw += _PENCERE.pack(s.son, s.iz) if self._sirali else s.iz.to_bytes(32, "little")
        raw += _CRC.pack(crc32(raw))
        return bytes(raw)

    @classmethod
    def restore(cls, raw):
        if (type(raw) is not bytes or not 10 <= len(raw) <= 1010
                or crc32(raw[:-4]) != _CRC.unpack_from(raw, len(raw)-4)[0]):
            raise ValueError("bozuk kayıt")
        v, sirali, n = _BAS.unpack_from(raw)
        if v != b"KR01" or sirali > 1 or n > 10 or len(raw) != 10+n*(80 if sirali else 100):
            raise ValueError("biçim")
        m = cls(bool(sirali))
        p = _BAS.size
        for _ in range(n):
            k, val, a, y, f, art, eks, bos = _KAYIT.unpack_from(raw, p)
            p += _KAYIT.size
            ev, yedek = f & 7, bool(f & 8)
            if (f >= 16 or ev >= len(_AD) or k in m._d or yedek and y == val
                    or ev == 1 and a == val or ev in (0, 4) and (yedek or art+eks+bos)
                    or ev in (1, 5) and max(art, eks+bos) >= 3
                    or ev == 2 and (not yedek or art != 3 or eks+bos > 2)
                    or ev == 3 and (art > 2 or eks+bos != 3)):
                raise ValueError("durum")
            s = _Satir(val, a if ev == 1 else None, y if yedek else None, ev, art, eks, bos)
            if sirali:
                s.son, s.iz = _PENCERE.unpack_from(raw, p)
                p += _PENCERE.size
                if (s.iz and not s.iz & 1) or s.iz.bit_length() > s.son+1 or not s.iz and s.son:
                    raise ValueError("sayaç")
            else:
                s.iz = int.from_bytes(raw[p:p+32], "little")
                p += 32
                if s.iz and not all((s.iz >> (64*j)) & (2**64-1) for j in range(4)):
                    raise ValueError("filtre")
            if bool(s.iz) != bool(ev):
                raise ValueError("olay geçmişi")
            m._d[k] = s
        if m.dump() != raw:
            raise ValueError("kuralsız kayıt")
        return m


def _iz16(i):
    return i.to_bytes(16, "little")


def _hata(tip, f, *a):
    try:
        f(*a)
    except tip:
        return
    raise AssertionError("hatalı çağrı kabul edildi")


def _t122():
    from itertools import product
    from collections import Counter
    from random import Random
    k, x, a = map(_iz16, range(3))
    durma = Counter()
    artiya_gecti = 0
    tekrar = 0
    for kod in product([-1, 0, 1], repeat=5):
        # Ölçen, beş elemanlı listeye bakarak farklı bir yoldan ilk bitişi bulur.
        destek = [i+1 for i, d in enumerate(kod) if d == 1]
        diger = [i+1 for i, d in enumerate(kod) if d != 1]
        yeter = len(destek) >= 3
        sinir = (destek if yeter else diger)[2]
        b = Koru()
        b.basla(k, x)
        assert b.oner(k, a, 0) and not b.kanit(k, a, 0, 1)
        for i, d in enumerate(kod, 1):
            assert b.kanit(k, a, i, d) == (i <= sinir)
            once = b.dump()
            assert not b.kanit(k, a, i, 1 if d != 1 else -1)
            assert b.dump() == once
            tekrar += int(i < sinir)
            assert b.oku(k) == (a if yeter and i >= sinir else x)
        assert b.durum(k)["deneme"] == sinir and b.aday(k) is None
        artiya_gecti += int(b.oku(k) == a)
        durma[sinir] += 1
    # İki ayrı dünyayı aynı gözlemle besle. Doğru değer denetleyicide kalır.
    rng = Random(130122)
    ayni = basari = zarar = 0
    for i in range(128):
        k, x, a = (rng.randbytes(16) for _ in range(3))
        son = []
        for gercek in [a, x]:
            b = Koru()
            b.basla(k, x)
            assert b.oner(k, a, 80)
            for j in range(1, 6):
                b.kanit(k, a, 80+j, 1)
            basari += int(gercek == a and b.oku(k) == a)
            zarar += int(gercek == x and b.oku(k) != x)
            son.append(b.dump())
        ayni += int(son[0] == son[1])
    assert ayni == basari == zarar == 128
    return dict(dizi=sum(durma.values()), erken_durma=dict(durma), degisim=artiya_gecti,
                acik_adayda_zit_tekrar_red=tekrar, ozdes_cift=ayni,
                gercek_degisimi_ogrendi=basari, ortak_sapmada_bozdu=zarar)


def _uzun(sirali):
    from random import Random
    rng = Random(130123)
    k = _iz16(0)
    x = Koru(sirali)
    x.basla(k, _iz16(1))
    rastgele = iter(rng.sample(range(2**32), 6*1024))
    kabul = tamam = red = acik = reddedilen = 0
    izler = []
    for i in range(1024):
        a = _iz16(i+2)
        ids = list(range(i*6, i*6+6)) if sirali else [next(rastgele) for _ in range(6)]
        eski = x.oku(k)
        if x.oner(k, a, ids[0]):
            kabul += 1
            for e in ids[1:]:
                if x.aday(k) is not None:
                    reddedilen += int(not x.kanit(k, a, e, 1))
            if x.aday(k) is not None:
                acik += 1
                assert x.vazgec(k)
        else:
            red += 1
        assert x.oku(k) in (a, eski)
        tamam += int(x.oku(k) == a)
        x = Koru.restore(x.dump())
        if i+1 in (1, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
            izler.append([i+1, tamam, x.durum(k)["dolu_bit"]])
    assert tamam + acik + red == 1024
    if sirali:
        assert tamam == 1024 and not x.oner(k, _iz16(0), 0)
    return dict(tur=1024, onerildi=kabul, oneride_red=red, kanitta_red=reddedilen,
                vazgecildi=acik, tamam=tamam, tur_tamam_dolu_bit=izler)


def _t123():
    olcu = {}
    for sirali in [True, False]:
        b = Koru(sirali)
        keys = list(map(_iz16, range(10)))
        for k in keys:
            b.basla(k, k)
        _hata(OverflowError, b.basla, _iz16(20), _iz16(0))
        _hata(ValueError, b.basla, keys[0], _iz16(0))
        _hata(ValueError, b.oner, keys[0], b"x", 2)
        _hata(ValueError, b.oner, keys[0], _iz16(1), -1)
        _hata(ValueError, b.oner, keys[0], _iz16(1), 2**32)
        _hata(ValueError, b.kanit, keys[0], _iz16(1), 1, 2)
        acilis = 0
        for i, k in enumerate(keys):
            a, z = _iz16(i+10), _iz16(i+20)
            assert b.oner(k, a, 10)
            assert not b.oner(k, z, 11)
            assert not b.kanit(k, z, 11, 1)
            for e, d in enumerate([1, -1, 0, 1, 1], 11):
                assert b.oku(k) == k and b.aday(k) == a
                once = b.dump()
                y = Koru.restore(once)
                assert y.dump() == once
                assert b.kanit(k, a, e, d) and y.kanit(k, a, e, d)
                assert b.dump() == y.dump()
                acilis += 1
            assert b.oku(k) == a and b.durum(k)["yedek"]
            assert b.oner(k, z, 16)
            for e in [17, 18, 19]:
                assert b.kanit(k, z, e, -1)
            assert b.oku(k) == a and b.durum(k)["yedek"]
            assert b.oner(k, z, 20) and not b.geri_al(k)
            assert b.vazgec(k) and b.oku(k) == a
            b = Koru.restore(b.dump())
            assert b.geri_al(k) and b.oku(k) == k and not b.geri_al(k)
            assert not b.oner(k, a, 10) and b.oner(k, a, 21)
            for e in (10, 11, 12, 13, 14, 15):
                assert not b.kanit(k, a, e, 1)
            assert b.durum(k)["deneme"] == 0
            for e in (22, 23, 24):
                assert b.kanit(k, a, e, 1)
            assert b.oku(k) == a
        raw = b.dump()
        assert len(raw) == (810 if sirali else 1010)
        for j in range(len(raw)):
            _hata(ValueError, Koru.restore, raw[:j])
            _hata(ValueError, Koru.restore, raw[:j]+bytes([raw[j]^1])+raw[j+1:])
        for p, bozuk in [(0, 0), (4, 9), (5, 11), (70, 11), (71, 4)]:
            govde = raw[:p] + bytes([bozuk]) + raw[p+1:-4]
            _hata(ValueError, Koru.restore, govde + _CRC.pack(crc32(govde)))
        assert all(b.geri_al(k) and b.oku(k) == k for k in keys)
        olcu["sayac" if sirali else "filtre"] = dict(alan=len(raw), kesik_red=len(raw),
                bit_red=len(raw), alan_red=5, ara_kayit=acilis, geri_alindi=10,
                yeni_oneriyle_tekrar_ogrenildi=10, eski_kimlik_red=70, uzun=_uzun(sirali))
    # 63 gerideki görülmemiş olay geçerli, 64 gerideki yaşlı. Sarma yok.
    x, k, a = Koru(), _iz16(1), _iz16(2)
    x.basla(k, k)
    assert x.oner(k, a, 2**32-1)
    assert not x.kanit(k, a, 2**32-65, 1) and x.kanit(k, a, 2**32-64, 1)
    assert not x.kanit(k, a, 0, 1)
    olcu["sayac"]["pencere_siniri"] = True
    return olcu


def _t124():
    from random import Random
    from collections import Counter, defaultdict
    kosullar = ("temiz", "bagimsiz", "belirsiz", "ortak", "kotu")
    kollar = ("dondur", "ilk_rapor", "koru")
    c = defaultdict(lambda: defaultdict(Counter))
    for seed in range(130124, 130188):
        rng = Random(seed)
        satirlar = []
        for ad in kosullar:
            for degisti in [False, True]:
                for _ in range(10):
                    k, eski, a = (rng.randbytes(16) for _ in range(3))
                    gercek = a if degisti else eski
                    dogru_isaret = 1 if degisti else -1
                    ortak = rng.random() < .15
                    sonuclar = []
                    for j in range(5):
                        belirsiz, ters = rng.random() < .10, rng.random() < .15
                        if ad == "kotu":
                            d = 1
                        elif ad == "belirsiz" and belirsiz:
                            d = 0
                        elif (ad == "ortak" and ortak) or (ad in ("bagimsiz", "belirsiz") and ters):
                            d = -dogru_isaret
                        else:
                            d = dogru_isaret
                        sonuclar.append(d)
                    # Kimlikler gizli koşula veya doğru yanıta bağlı değildir.
                    satirlar.append((k, eski, a, sonuclar, ad, gercek))
        rng.shuffle(satirlar)
        for i in range(0, 100, 10):
            b = Koru()
            for k, eski, a, _, _, _ in satirlar[i:i+10]:
                b.basla(k, eski)
                assert b.oner(k, a, 0)
            for j in range(5):
                for k, eski, a, sonuc, _, _ in satirlar[i:i+10]:
                    d = sonuc[j]
                    if b.aday(k) is None:
                        continue
                    assert b.kanit(k, a, j+1, d)
                    assert not b.kanit(k, a, j+1, -1 if d == 1 else 1)
            for k, eski, a, sonuc, ad, gercek in satirlar[i:i+10]:
                assert b.aday(k) is None
                n = b.durum(k)["deneme"]
                for kol, son, deneme in zip(kollar, [eski, a if sonuc[0] == 1 else eski, b.oku(k)], [0, 1, n]):
                    z = c[ad][kol]
                    z["degisim"] += int(gercek == a)
                    z["saglam"] += int(gercek == eski)
                    z["ogrendi"] += int(gercek == a and son == a)
                    z["bozdu"] += int(gercek == eski and son == a)
                    z["son_dogru"] += int(gercek == son)
                    z["deneme"] += deneme
    for ad in kosullar:
        for kol in kollar:
            z = c[ad][kol]
            assert z["degisim"] == z["saglam"] == 640
            assert z["son_dogru"] == z["saglam"] + z["ogrendi"] - z["bozdu"]
            z["ogrenme_gecti"] = z["ogrendi"] >= 576
            z["koruma_gecti"] = z["bozdu"] <= 32
            z["gecti"] = bool(z["ogrenme_gecti"] and z["koruma_gecti"])
    return dict(tohum=[130124, 130187], kayit=6400, kosullar=c)


def _birikim():
    """İlk koşunun ardından eklenen tanı. Aynı yanlış iddia yeni olaylarla döner."""
    from random import Random
    sinirlar = (1, 2, 4, 8, 16, 32, 64)
    kayip = {n: 0 for n in sinirlar}
    for i in range(1024):
        r = Random(990124+i)
        b, k, x, a = Koru(), _iz16(i), _iz16(0), _iz16(1)
        b.basla(k, x)
        for t in range(64):
            assert b.oner(k, a, 6*t)
            for j in range(1, 6):
                b.kanit(k, a, 6*t+j, 1 if r.random() < .15 else -1)
            if b.oku(k) != x:
                for n in sinirlar:
                    kayip[n] += int(t+1 <= n)
                break
    p = .15
    risk = sum(w*p**k*(1-p)**(5-k) for w, k in [(10, 3), (5, 4), (1, 5)])
    return dict(sonradan_eklendi=True, n=1024, tohum=[990124, 991147], hata=p,
                ilk_yanlis_birikimli=kayip, tek_tur_olasiligi=risk)


def test():
    if not __debug__:
        raise RuntimeError("Doğrulama için Python -O kullanmayın")
    return dict(surum="KR01", sentetik=True, t122=_t122(), t123=_t123(), t124=_t124(),
                ek_tani=_birikim())


if __name__ == "__main__":
    import json
    print(json.dumps(test(), ensure_ascii=False, indent=2, sort_keys=True))
