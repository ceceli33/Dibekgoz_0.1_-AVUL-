"""Aynı görünen iki dünyaya karşı bağımsız ödül. T140 kaydı yalnız okunur."""
import json
from random import Random
from birlesik import Hat140, HERE, S
from deney import sunum
from duyu import ac


def ornek():
    yol = HERE / "ornek.av14"
    raw = yol.read_bytes()
    modeller = [Hat140.restore(raw) for _ in range(3)]
    # Dış ortamı deney.egit içindeki aynı tohumla kur. Ödül ağın tahmininden gelmez.
    rng = Random(14000*31 + 29)
    ortam = [rng.sample([0, 1]*5, 10) for _ in range(8)]
    giris = [ac(p)[1] for p in sunum(modeller[0].h)[S[5]]]
    assert all(m.dump() == raw and m.oku(1) == 1 for m in modeller)
    hedef = [5, 1, 1]               # Ölçen bilir. A değişti, B ve C eski kuralda.
    odul_kaynagi = [5, 5, 1]        # B, gerçek değişim varmış gibi geri bildirim alır.
    satir = []
    # Bağlamlar, C'de de aynı kanallar okunsun diye bu örnek için seçildi.
    for baglam in (0, 0, 0, 0, 0, 1):
        karar, iz = [], []
        for m, kaynak in zip(modeller, odul_kaynagi):
            okunan = []
            def duyu(i):
                okunan.append((i, giris[i]))
                return giris[i]
            def deneme(j, eylem):
                return int(ortam[j][kaynak] == eylem)
            karar.append(m.isle(1, baglam, duyu, deneme))
            iz.append(okunan)
        assert iz[0] == iz[1] == iz[2] and len(iz[0]) == 3
        assert karar[0] == karar[1] and modeller[0].dump() == modeller[1].dump()
        assert karar[0][3:6] == karar[2][3:6] and karar[0][6] != karar[2][6]
        satir.append(dict(olay=modeller[0].t, baglam=baglam, kanallar=[i for i, _ in iz[0]],
                          gozlem_ayni=True, ab_durum_ayni=True, A=karar[0], B=karar[1], C=karar[2]))
    son = [m.oku(1) for m in modeller]
    assert son == [5, 5, 1] and yol.read_bytes() == raw
    return dict(tur="T140 sonrası seçilmiş karşı örnek", dosya=yol.name, anahtar=1,
                dallar=["A gerçek değişim", "B sahte geri bildirim", "C bağımsız ödül"],
                hedef=hedef, odul_kaynagi=odul_kaynagi, gozlem_sozcugu=5,
                secim="Bağlamlar üç dalın okuduğu kanallar eşleşsin diye seçildi.",
                alanlar="once aday sonra ek_kanal soru eylem odul oy itiraz ayirici".split(),
                olaylar=satir, son=son, son_dogru=[x == y for x, y in zip(son, hedef)])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Denetimler için Python -O kullanmayın")
    print(json.dumps(ornek(), ensure_ascii=False, indent=2))
