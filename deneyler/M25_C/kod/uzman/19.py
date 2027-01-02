"""M25-C · 19 · Tekli çağrıda karar, ölçüm sırası ve gizli kanal denetimi."""
from unittest.mock import patch

import numpy as np

if __package__ and "." in __package__:
    from ..motor import ag
else:
    from motor import ag


def tek(p, h, x, o, g, true, act, end):
    """Toplu referansla karşılaştır. Her satırda okunmayan işaretleri tersle."""
    n = len(h)
    if any(len(a) != n for a in (x, o, g, true, act, end)):
        raise ValueError("Tekli denetim dizilerinin uzunlukları farklı")
    hatalar = dict(eylem=0, son=0, sira=0, dur=0, gizli=0)
    say = dict(n=n, dur=0, olcum=0, recall=0, dur_olcum=0, dur_recall=0, ters=0)
    motor = ag.Motor()
    motor.p = p
    recall, forward = ag.recall, ag.forward
    iz = []

    def hatirla(*args, **kwargs):
        iz.append(("recall",))
        return recall(*args, **kwargs)

    def karar(*args, **kwargs):
        sonuc = forward(*args, **kwargs)
        iz.append(("karar", int(sonuc[3][0])))
        return sonuc

    def cagir(i, gizli, ana):
        iz.clear()

        def olc(k):
            iz.append(("olcum", k))
            return gizli[k].copy()

        r = motor.run(x[i].copy(), o[i].copy(), g[i].copy(), olc)
        a = int(r["action"])
        beklenen = [("recall",), ("karar", a)]
        if a != 3:
            beklenen.extend([("olcum", a), ("recall",)])
        hatalar["sira"] += int(iz != beklenen)
        gecis = iz.count(("recall",))
        okuma = sum(t[0] == "olcum" for t in iz)
        if a == 3:
            hatalar["dur"] += int(gecis != 1 or okuma != 0)
        if ana:
            say["recall"] += gecis
            say["olcum"] += okuma
            if a == 3:
                say["dur"] += 1
                say["dur_recall"] += gecis
                say["dur_olcum"] += okuma
        return r

    def tumu(r):
        # İkinci çağrı öncekinin dizilerini değiştirse bile ilk baytları koru.
        kayit = {}
        for k, v in r.items():
            a = np.asarray(v)
            kayit[k] = (a.shape, a.dtype.str, a.tobytes())
        return kayit

    gruplar = {}
    for i, gecmis in enumerate(h):
        gruplar.setdefault(gecmis.tobytes(), []).append(i)

    with patch.object(ag, "recall", hatirla), patch.object(ag, "forward", karar):
        for indisler in gruplar.values():
            motor.mem = ag.Net()
            for olay in h[indisler[0]]:
                motor.mem.learn(olay)
            for i in indisler:
                r = cagir(i, true[i], True)
                a = int(r["action"])
                hedef = g[i, :2].argmax()
                hatalar["eylem"] += int(a != act[i])
                hatalar["son"] += int(r["answer"][hedef].argmax() != end[i])
                ilk = tumu(r)
                ters = -true[i]
                ayni = (ters == true[i]).all(axis=1)
                ters[ayni] = ~true[i, ayni]
                if a != 3:
                    ters[a] = true[i, a]
                say["ters"] += 1
                hatalar["gizli"] += int(ilk != tumu(cagir(i, ters, False)))
    return dict(ok=n > 0 and not any(hatalar.values()), hatalar=hatalar, **say)
