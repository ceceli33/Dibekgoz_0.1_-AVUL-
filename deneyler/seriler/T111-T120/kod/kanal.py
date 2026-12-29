"""Tek kayıtlık, çevrimdışı toplayıcı. Akışın kanal, sıra ve ofset bilgisi çağırandan gelir."""
from struct import Struct
from zlib import crc32

if __package__:
    from . import duyu
else:
    import duyu

_RIFF = Struct("<4sI4s")
_BLOK = Struct("<4sI")
_PCM = Struct("<HHIIHH")
_KAMERA = {"RGB": 3, "GRAY": 1, "YUYV": 2}


def _wav(raw):
    """Yalnızca klasik RIFF/WAVE PCM16, 8 kHz, tek kanal ve tek veri bloğu."""
    if _RIFF.unpack_from(raw) != (b"RIFF", len(raw)-8, b"WAVE"):
        raise ValueError("RIFF boyutu veya imzası yanlış")
    konum, bicim, veri = _RIFF.size, False, None
    while konum < len(raw):
        if konum + _BLOK.size > len(raw):
            raise ValueError("kesik WAV blok başlığı")
        ad, boy = _BLOK.unpack_from(raw, konum)
        konum += _BLOK.size
        bitis = konum + boy
        if bitis + (boy % 2) > len(raw):
            raise ValueError("kesik WAV bloğu")
        if ad == b"fmt ":
            if (bicim or boy not in (16, 18)
                    or _PCM.unpack_from(raw, konum) != (1, 1, 8000, 16000, 2, 16)
                    or (boy == 18 and raw[bitis-2:bitis] != b"\0\0")):
                raise ValueError("WAV ses biçimi")
            bicim = True
        elif ad == b"data":
            if not bicim or veri is not None:
                raise ValueError("WAV veri sırası")
            veri = raw[konum:bitis]
        konum = bitis + (boy % 2)
    if veri is None:
        raise ValueError("WAV veri bloğu yok")
    return duyu.pcm(veri)


def _u32(x):
    return type(x) is int and 0 <= x < 2**32


class Toplayici:
    """Her nesne bir aktif kayda aittir. Hata veya tamamlanmada kayıt kapanır."""
    def __init__(self, sinir=1_048_576):
        if type(sinir) is not int or not 1 <= sinir <= 3*4096**2:
            raise ValueError("tampon sınırı")
        self.sinir = sinir
        self._kapat()

    def _kapat(self):
        self._kim = self._crc = self._w = self._h = None
        self._boy = 0
        self._b = bytearray()

    @property
    def bekleyen(self):
        return len(self._b)

    def basla(self, bicim, kaynak, sira, *, n=None, w=None, h=None, crc=None):
        """Ses için n toplam bayt sayısıdır. Kare için w ve h piksel sayısıdır."""
        self.bitir()
        if (type(bicim) is not str or not _u32(kaynak) or not _u32(sira)
                or (crc is not None and not _u32(crc))):
            raise ValueError("kayıt üstbilgisi")
        if bicim in ("PCM", "WAV"):
            alt, ust = (512, 32768) if bicim == "PCM" else (556, 65536)
            if type(n) is not int or n % 2 or not alt <= n <= ust or (w, h) != (None, None):
                raise ValueError("ses uzunluğu")
        elif bicim in _KAMERA:
            if (n is not None or type(w) is not int or type(h) is not int
                    or min(w, h) < 8 or w*h > 4096**2 or (bicim == "YUYV" and w % 2)):
                raise ValueError("kare boyutu")
            n = w*h*_KAMERA[bicim]
        else:
            raise ValueError("biçim")
        if n > self.sinir:
            raise OverflowError("tampon sınırı")
        self._kim = (bicim, kaynak, sira)
        self._w, self._h, self._boy, self._crc = w, h, n, crc

    def ekle(self, bicim, kaynak, sira, ofset, veri):
        """Sıradaki parça eksikse None, son parçayla tek bir 32 bayt paket döner."""
        if (type(bicim) is not str or not _u32(kaynak) or not _u32(sira)
                or self._kim != (bicim, kaynak, sira) or type(ofset) is not int
                or ofset != len(self._b) or type(veri) is not bytes or not veri):
            self._kapat()
            raise ValueError("yanlış kanal, sıra, konum veya parça")
        if ofset + len(veri) > self._boy:
            self._kapat()
            raise OverflowError("fazla veri")
        self._b.extend(veri)
        if len(self._b) < self._boy:
            return None
        raw, w, h, crc = bytes(self._b), self._w, self._h, self._crc
        self._kapat()
        if crc is not None and crc32(raw) != crc:
            raise ValueError("ham kayıt bozuk")
        if bicim in ("PCM", "WAV"):
            tur = duyu.SES
            iz = duyu.ses(_wav(raw) if bicim == "WAV" else duyu.pcm(raw))
        else:
            tur, iz = duyu.KAM, duyu.kare(raw, w, h, bicim)
        return duyu.paket(tur, iz, kaynak, sira)

    def bitir(self):
        """Akış sonunda veya kanal değişiminde kesik kaydı açıkça reddet."""
        if self._kim is not None:
            self._kapat()
            raise ValueError("tamamlanmamış kayıt")


def _ornekler():
    import io
    import random
    import wave
    pcm = random.Random(913).randbytes(512)
    wav = io.BytesIO()
    with wave.open(wav, "wb") as f:
        f.setparams((1, 2, 8000, 0, "NONE", ""))
        f.writeframes(pcm)
    gr = bytes((j*17 + i*31) % 256 for i in range(8) for j in range(8))
    rgb = bytes(v for y in gr for v in (y, 255-y, y//2))
    yuyv = bytes(v for y in gr for v in (y, 128))
    for i, (t, raw) in enumerate([("PCM", pcm), ("WAV", wav.getvalue()), ("GRAY", gr),
                                  ("RGB", rgb), ("YUYV", yuyv)]):
        if t in ("PCM", "WAV"):
            ayar = dict(n=len(raw))
            tur, iz = duyu.SES, duyu.ses(duyu.pcm(pcm))
        else:
            ayar = dict(w=8, h=8)
            tur, iz = duyu.KAM, duyu.kare(raw, 8, 8, t)
        kim = (t, i, 2**32-1-i)
        yield kim, ayar, raw, duyu.paket(tur, iz, *kim[1:])


def _red(hata, f, *args, **kwargs):
    try:
        f(*args, **kwargs)
    except hata:
        return
    raise AssertionError("yanlış veri işleme alındı")


def test():
    if not __debug__:
        raise RuntimeError("Doğrulama için Python -O kullanmayın")
    t = Toplayici(sinir=8192)
    sonuc, acik = {}, []
    for kim, ayar, raw, bekle in _ornekler():
        def basla():
            t.basla(*kim, **ayar, crc=crc32(raw))
        n = len(raw)
        for i in range(1, n):
            basla()
            assert t.ekle(*kim, 0, raw[:i]) is None and t.bekleyen == i
            assert t.ekle(*kim, i, raw[i:]) == bekle and t.bekleyen == 0
            t.bitir()
            basla()
            assert t.ekle(*kim, 0, raw[:i]) is None
            _red(ValueError, t.bitir)
        for i in range(n):
            basla()
            hatali = raw[:i] + bytes([raw[i] ^ 1]) + raw[i+1:]
            _red(ValueError, t.ekle, *kim, 0, hatali)
            assert t.bekleyen == 0
        for bit in range(256):
            _red(ValueError, duyu.ac, (int.from_bytes(bekle, "little") ^ (1 << bit)).to_bytes(32, "little"))
        basla()
        _red(OverflowError, t.ekle, *kim, 0, raw + b"!")
        for yabanci in [("WAV" if kim[0] != "WAV" else "PCM", *kim[1:]),
                        (kim[0], 99, kim[2]), (kim[0], kim[1], 7)]:
            basla()
            assert t.ekle(*kim, 0, raw[:1]) is None
            _red(ValueError, t.ekle, *yabanci, 1, raw[1:])
            _red(ValueError, t.ekle, *kim, 1, raw[1:])
            assert t.bekleyen == 0
        for ofset in (0, 2):
            basla()
            assert t.ekle(*kim, 0, raw[:1]) is None
            _red(ValueError, t.ekle, *kim, ofset, raw[1:])
        basla()
        assert t.ekle(*kim, 0, raw[:1]) is None
        _red(ValueError, basla)
        basla()
        assert t.ekle(*kim, 0, raw) == bekle
        _red(ValueError, t.ekle, *kim, 0, raw)
        diger = Toplayici()
        diger.basla(*kim, **ayar, crc=crc32(raw))
        acik.append((diger, kim, raw, bekle))
        sonuc[kim[0]] = dict(bayt=n, iki_parcaya_bolme=n-1, kesik_red=n-1,
                              crc_ham_red=n, paket_bit_red=256, kanal_kaynak_sira_red=3,
                              ofset_red=2, tasma_red=1, tam_paket=1)
    # Beş akışı birer bayt dönüşümlü sun. Aralarında ortak tampon bulunmamalı.
    for pos in range(max(len(row[2]) for row in acik)):
        for kanal, kim, raw, bekle in acik:
            if pos < len(raw):
                sonuc_paketi = kanal.ekle(*kim, pos, raw[pos:pos+1])
                assert sonuc_paketi == (bekle if pos == len(raw)-1 else None)
    _red(OverflowError, t.basla, "RGB", 0, 0, w=80, h=80)
    _red(ValueError, t.basla, "YUYV", 0, 0, w=9, h=8)
    _red(ValueError, t.basla, "PCM", 0, 0, n=513)
    # Harici CRC yokken de desteklenmeyen biçimi ve boş sinyali reddet.
    for _, kim, raw, _ in acik:
        if kim[0] == "WAV":
            for i in [0, 4, 8, 12, 16, 20, 22, 24, 28, 32, 34, 36, 40]:
                t.basla(*kim, n=len(raw))
                hata = raw[:i] + bytes([raw[i] ^ 1]) + raw[i+1:]
                _red(ValueError, t.ekle, *kim, 0, hata)
        else:
            t.basla(*kim, **(dict(n=len(raw)) if kim[0] == "PCM" else dict(w=8, h=8)))
            _red(ValueError, t.ekle, *kim, 0, bytes(len(raw)))
    t.basla("GRAY", 0, 0, w=8, h=8)
    assert t.ekle("GRAY", 0, 0, 0, bytes(range(64))) is not None
    return dict(deney="kanal-01", sentetik=True, bicimler=sonuc, ic_ice_akis=5,
                erken_paket=0, wav_yapi_red=13, bos_sinyal_red=4, aygit_acildi=False)


if __name__ == "__main__":
    import json
    print(json.dumps(test(), ensure_ascii=False, indent=2, sort_keys=True))
