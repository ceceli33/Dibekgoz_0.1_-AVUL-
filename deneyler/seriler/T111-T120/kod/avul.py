"""Karar çiftlerini sayar. İki kol da çekimser kalabilir."""
import operator


def _bit(x, bos=False):
    if bos and x is None:
        return None
    try:
        n = operator.index(x)
    except TypeError as e:
        raise ValueError("İkili seçim bekleniyor") from e
    if n not in (0, 1):
        raise ValueError("İkili seçim bekleniyor")
    return n


def ozet(gercek, secim, baz):
    """Satır başına tek ilk karar. None çekimserliktir. Oranlar 0–1 arasındadır."""
    y = [_bit(x) for x in gercek]
    a = [_bit(x, True) for x in secim]
    b = [_bit(x, True) for x in baz]
    n = len(y)
    if n != len(a) or n != len(b):
        raise ValueError("Gerçek, seçim ve baz uzunlukları eşit olmalı")

    def say(kol):
        karar = n - kol.count(None)
        dogru = sum(x == t for x, t in zip(kol, y))
        return dict(dogru=dogru, yanlis=karar-dogru, cekimser=n-karar,
                    kapsama=karar/n if n else None,
                    ilk_isabet=dogru/n if n else None,
                    karar_isabet=dogru/karar if karar else None)

    # 0 yanlış, 1 doğru, 2 çekimser. Önce her iki kolun da yanıt verdiği eşler.
    mat = [[0]*3 for _ in range(3)]
    for t, x, z in zip(y, a, b):
        mat[2 if x is None else int(x == t)][2 if z is None else int(z == t)] += 1
    kazanc, kayip = mat[1][0], mat[0][1]
    esli = dict(ikisi_karar=sum(sum(r[:2]) for r in mat[:2]),
                kazanc=kazanc, kayip=kayip, net=kazanc-kayip,
                baz_cekimser_secim_dogru=mat[1][2], baz_cekimser_secim_yanlis=mat[0][2],
                secim_cekimser_baz_dogru=mat[2][1], secim_cekimser_baz_yanlis=mat[2][0],
                ikisi_cekimser=mat[2][2],
                tum_net=kazanc-kayip+mat[1][2]-mat[2][1])
    return dict(n=n, secim=say(a), baz=say(b), esli=esli)
