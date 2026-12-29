"""KR01 sonrası eşli A/B. Tek aday, en çok beş yeni işaret, en çok 64 tur."""
from collections import Counter
from random import Random
from statistics import median

if __package__:
    from .koru import Koru
else:
    from koru import Koru

_K = bytes(16)
_ESKI = b"A"*16
_ADAY = b"B"*16
_KOLLAR = ("yeniden_ac", "ilk_rette_dur", "dondur", "puan_tasi", "turda_bir")


class Birikim:
    """Tek sabit adayın kanıtını deney süresince koruyan basit karşılaştırma."""
    def __init__(self):
        self.puan = 0

    def isaret(self, deger):
        if type(deger) is not int or deger not in (-1, 1):
            raise ValueError("deneme +1 veya -1 olmalı")
        self.puan = min(6, max(0, self.puan+deger))
        return self.puan == 6


def _oynat(kol, raporlar):
    """Yalnız görünür işaretleri işler. Dönüş değeri ilk yazma turu ve maliyet."""
    if kol == "dondur":
        return None, 0
    tuketilen = 0
    if kol in ("puan_tasi", "turda_bir"):
        x = Birikim()
        for t, tur in enumerate(raporlar, 1):
            # Sonradan eklenen tanıda tur içi çoğaltmayı tek işaretle sınırla.
            for d in (tur[:1] if kol == "turda_bir" else tur):
                tuketilen += 1
                if x.isaret(d):
                    return t, tuketilen
        return None, tuketilen
    if kol not in ("yeniden_ac", "ilk_rette_dur"):
        raise ValueError("kol")
    b = Koru()
    b.basla(_K, _ESKI)
    for t, tur in enumerate(raporlar, 1):
        olay = 6*(t-1)
        assert b.oner(_K, _ADAY, olay)
        for j, d in enumerate(tur, 1):
            assert b.kanit(_K, _ADAY, olay+j, d)
            tuketilen += 1
            if b.aday(_K) is None:
                break
        assert b.aday(_K) is None
        if b.oku(_K) == _ADAY:
            return t, tuketilen
        if kol == "ilk_rette_dur":
            break
    return None, tuketilen


def _akis(hatalar, degisim, ortak):
    """Ölçen taraf. Modelin aldığı tek bilgi aday denemesinin işaretidir."""
    return [tuple((1 if degisim and t >= 32 else -1) * (-1 if yanlis else 1)
                  for yanlis in ((r[0],)*5 if ortak else r))
            for t, r in enumerate(hatalar)]


def _olc(ortak):
    ozet = {kol: Counter() for kol in _KOLLAR}
    gecikme = {kol: [] for kol in _KOLLAR}
    for i in range(1024):
        rng = Random(990124+i)
        h = [tuple(rng.random() < .15 for _ in range(5)) for _ in range(64)]
        sabit = _akis(h, False, ortak)
        degisen = _akis(h, True, ortak)
        assert sabit[:32] == degisen[:32]
        for kol in _KOLLAR:
            a, masraf_a = _oynat(kol, sabit)
            b, masraf_b = _oynat(kol, degisen)
            assert 0 <= max(masraf_a, masraf_b) <= 320
            erken = a is not None and a <= 32
            if erken:
                assert a == b and masraf_a == masraf_b
            else:
                assert b is None or b >= 33
            c = ozet[kol]
            c["sabit_bozulan_64"] += int(a is not None)
            c["sabit_isaret"] += masraf_a
            c["erken_hata_32"] += int(erken)
            c["korunan_32"] += int(not erken)
            c["degisim_isaret"] += masraf_b
            c["degisti_ve_ogrendi"] += int(b is not None and not erken)
            c["degisti_ama_dondu"] += int(b is None)
            if b is not None and not erken:
                gecikme[kol].append(b-32)
    sonuc = {}
    for kol, c in ozet.items():
        assert c["korunan_32"] + c["erken_hata_32"] == 1024
        assert c["degisti_ve_ogrendi"] + c["degisti_ama_dondu"] == c["korunan_32"]
        g = gecikme[kol]
        sonuc[kol] = dict(**c, ortanca_tur=median(g) if g else None,
                           ilk_dort_tur=sum(d <= 4 for d in g))
    return sonuc


def _yeni_tohumlar():
    """Son ek kol için farklı satırlarda bir, dört ve 64 tur ortak hata."""
    sonuc = {}
    for uzunluk in (1, 4, 64):
        toplam = Counter()
        sure = []
        for i in range(4096):
            r = Random(810000+i)
            ters = [r.random() < .15 for _ in range(64)]
            isaret = [1 if ters[t-t%uzunluk] else -1 for t in range(64)]
            a, _ = _oynat("turda_bir", [(d,) for d in isaret])
            b, _ = _oynat("turda_bir", [(d if t < 32 else -d,) for t, d in enumerate(isaret)])
            toplam["sabit_bozulan_64"] += int(a is not None)
            toplam["erken_hata_32"] += int(b is not None and b <= 32)
            toplam["degisti_ama_dondu"] += int(b is None)
            if b is not None and b > 32:
                sure.append(b-32)
        assert toplam["erken_hata_32"] + toplam["degisti_ama_dondu"] + len(sure) == 4096
        sonuc[uzunluk] = dict(**toplam, degisti_ve_ogrendi=len(sure), ortanca_tur=median(sure))
    return dict(n=4096, tohum=[810000, 814095], ortak_tur=sonuc)


def test():
    if not __debug__:
        raise RuntimeError("Doğrulama için Python -O kullanmayın")
    a, b = _olc(False), _olc(True)
    assert a["yeniden_ac"]["sabit_bozulan_64"] == 838
    assert a["yeniden_ac"]["erken_hata_32"] == 583
    assert a["ilk_rette_dur"]["sabit_bozulan_64"] == 28
    assert a["dondur"]["degisti_ama_dondu"] == 1024
    assert _oynat("puan_tasi", [(1,)*5, (1,)*5]) == (2, 6)
    assert _oynat("puan_tasi", [(-1,)*5]*64) == (None, 320)
    assert _oynat("turda_bir", [(1,)*5]*6) == (6, 6)
    assert a["turda_bir"] == b["turda_bir"]
    return dict(deney="ek-ab-64", sentetik=True, ilk_kosudan_sonra=True,
                ab_sonrasi_ek_kol="turda_bir", ek_kol_yeni_tohumlar=_yeni_tohumlar(),
                tohum=[990124, 991147], n=1024, tur=64, degisim_turu=33,
                isaret_siniri=5, hata=.15, puan_esigi=6, bagimsiz=a, tur_ici_ortak=b)


if __name__ == "__main__":
    import json
    print(json.dumps(test(), ensure_ascii=False, sort_keys=True, indent=2))
