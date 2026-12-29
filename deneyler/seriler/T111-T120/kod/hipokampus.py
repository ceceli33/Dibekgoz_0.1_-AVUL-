"""AVUL pilotu. Olayı önce geçici tut, doğrulanmış bağı uykuda değiştir.

Yalnızca tam 16 bayt eşleşmesi. Kalıcılık sınaması dump/restore ile yapılır.
Bu modül dosya, cihaz veya ağ bağlantısı açmaz. Komut satırı testleri hariç.
"""
from collections import Counter
from dataclasses import dataclass, field
from math import isfinite
from struct import Struct
from zlib import crc32


_BAS = Struct("<4sB")
_KAYIT = Struct("<16s16sBBB")
_KANIT = Struct("<16sIb")
_U32 = Struct("<I")
_BOS = bytes(16)
_SURUM = b"HP01"


def _vektor(x):
    if type(x) is not bytes or len(x) != 16:
        raise ValueError("16 baytlık vektör gerekli")
    return x


@dataclass
class _Bag:
    kalici: bytes | None = None
    askida: bool = False
    gecmis: tuple = ()
    aday: list = field(default_factory=list)  # (değer, kaynak, işaret)


class Bellek:
    """Her anahtarda ilk kez gelen bir olay kimliği en fazla bir oy verir.

    Son altı tüketilmiş kimlik ve bekleyen oylar denetlenir. Anahtarlar arası
    kaynak bağımsızlığını ve kaynağın gerçekliğini bu modül doğrulayamaz.
    """
    KAPASITE = 64
    KANIT = 192
    GECMIS = 6
    EN_COK = (_BAS.size + _U32.size + KAPASITE * (_KAYIT.size + GECMIS * _U32.size)
              + KANIT * _KANIT.size)

    def __init__(self):
        self._baglar = {}

    @property
    def bekleyen(self):
        return sum(len(b.aday) for b in self._baglar.values())

    def add(self, key: bytes, value: bytes, source: int, reward: float = 1):
        _vektor(key)
        _vektor(value)
        if type(source) is not int or not (0 <= source < 2**32):
            raise ValueError("kaynak uint32 olmalı")
        if type(reward) not in (int, float) or (type(reward) is float and not isfinite(reward)):
            raise ValueError("sonlu sonuç gerekli")
        if reward == 0:
            return False
        bag = self._baglar.get(key)
        if bag is None:
            if len(self._baglar) >= self.KAPASITE:
                raise OverflowError("anahtar sınırı dolu, eski kayıt korunuyor")
            bag = _Bag()
        if source in bag.gecmis or any(source == s for _, s, _ in bag.aday):
            return False
        if len(bag.aday) >= self.GECMIS or self.bekleyen >= self.KANIT:
            raise OverflowError("geçici alan dolu, önce sleep() çalıştırın")
        bag.aday.append((value, source, 1 if reward > 0 else -1))
        self._baglar[key] = bag
        return True

    def recall(self, key: bytes):
        bag = self._baglar.get(_vektor(key))
        return None if bag is None or bag.askida else bag.kalici

    def sleep(self):
        """İki net oyla yaz. Birden çok kazanan veya çift veto varsa sus."""
        for b in self._baglar.values():
            if not b.aday:
                continue
            destek = Counter()
            for v, _, isaret in b.aday:
                destek[v] += isaret
            aday = [v for v, n in destek.items() if n >= 2]
            if len(aday) == 1:
                b.kalici, b.askida = aday[0], False
            elif aday or (b.kalici is not None and destek[b.kalici] <= -2):
                b.askida = True
            elif len(b.aday) <= 2:
                # Eksik kanıt gece sınırından geçer. Tek tanık karar vermez.
                continue
            # Kararsız, dağınık 3–6 oy da eski eşleşmeyi değiştirmeden tüketilir.
            b.gecmis = (b.gecmis + tuple(s for _, s, _ in b.aday))[-self.GECMIS:]
            b.aday.clear()

    def dump(self) -> bytes:
        """Kanonik küçük uçlu durum. CRC32 yalnızca aktarım bozulmasını arar."""
        raw = bytearray(_BAS.pack(_SURUM, len(self._baglar)))
        for key, b in sorted(self._baglar.items()):
            durum = int(b.kalici is not None) + 2 * int(b.askida)
            raw += _KAYIT.pack(key, b.kalici or _BOS, durum, len(b.gecmis), len(b.aday))
            for s in b.gecmis:
                raw += _U32.pack(s)
            for oy in b.aday:
                raw += _KANIT.pack(*oy)
        raw += _U32.pack(crc32(raw))
        return bytes(raw)

    @classmethod
    def restore(cls, raw: bytes):
        if (type(raw) is not bytes or not _BAS.size + 4 <= len(raw) <= cls.EN_COK
                or crc32(raw[:-4]) != _U32.unpack_from(raw, len(raw) - 4)[0]):
            raise ValueError("bozuk kayıt")
        pos = 0

        def oku(bicim):
            nonlocal pos
            if pos + bicim.size > len(raw) - 4:
                raise ValueError("eksik kayıt")
            d = bicim.unpack_from(raw, pos)
            pos += bicim.size
            return d

        version, sayi = oku(_BAS)
        if version != _SURUM or sayi > cls.KAPASITE:
            raise ValueError("sürüm veya kapasite uyuşmuyor")
        m = cls()
        for _ in range(sayi):
            key, val, durum, nh, na = oku(_KAYIT)
            if (key in m._baglar or durum > 3 or max(nh, na) > cls.GECMIS
                    or (durum and nh < 2) or nh == 1 or not nh + na):
                raise ValueError("geçersiz bağ")
            gecmis = tuple(oku(_U32)[0] for _ in range(nh))
            aday = [oku(_KANIT) for _ in range(na)]
            if (len(set(gecmis).union(s for _, s, _ in aday)) != nh + na
                    or any(i not in (-1, 1) for _, _, i in aday)):
                raise ValueError("geçersiz kanıt")
            m._baglar[key] = _Bag(val if durum & 1 else None, bool(durum & 2), gecmis, aday)
        if pos != len(raw) - 4 or m.bekleyen > cls.KANIT or m.dump() != raw:
            raise ValueError("kuralsız içerik")
        return m
