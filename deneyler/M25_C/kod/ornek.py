"""M25 dizininde `python ornek.py` ile tek sahnede iki ayrı amaç dene."""

from itertools import product

import numpy as np

from motor.ag import Motor


def main():
    motor = Motor()
    rng = np.random.default_rng(2501)

    def simge(*boyut):
        # Her işaret 28 bayt. Sıfır, görünmeyen bileşenler için ayrılmıştır.
        return rng.choice(np.array([-23, 23], dtype=np.int8), size=(*boyut, 28))

    ipucu = simge(3, 2)
    aday = simge(2, 2)
    for a, b, c in product((0, 1), repeat=3):
        # İlk sonuç yalnız a'ya, ikinci sonuç yalnız b'ye bağlı.
        motor.observe(np.stack([ipucu[0, a], ipucu[1, b], ipucu[2, c],
                                aday[0, a], aday[1, b]]))

    # Dört ayrı geçmiş gözlem. Her birini izleyen teyit gözlemle aynı.
    for _ in range(4):
        gozlem = simge(5)
        motor.observe(gozlem)
        motor.observe(gozlem.copy())

    gercek = (1, 0, 1)
    gorunen = np.stack([simge(), ipucu[1, gercek[1]], ipucu[2, gercek[2]]])
    print("İlk ipucu yeni. İkinci ve üçüncü ipucu kayıtla eşleşiyor.")
    print("Beklenen adaylar 1 ve 0. İlk sonuç için kanal 1'i okumak gerekir.")
    print("İkinci sonuç görünür ipucundan çıkarılabilir. Aday sırası [0, 1].")

    for hedef, amac in enumerate(((1, 0, 0.08), (0, 1, 0.08))):
        okumalar = []

        def olc(kanal):
            # Ortam yalnız motorun talep ettiği kanalı açar.
            okumalar.append(kanal + 1)
            return ipucu[kanal, gercek[kanal]].copy()

        sonuc = motor.run(gorunen, aday, amac, olc)
        eylem = ("kanal 1", "kanal 2", "kanal 3", "dur")[sonuc["action"]]
        print(f"\nAmaç {hedef + 1}. sonucu bilmek. Motorun kararı {eylem}.")
        print(f"Ölçüm çağrısı (callback) sayısı {len(okumalar)}, okunan kanallar {okumalar}.")
        for alan, ad in (("first", "İlk"), ("answer", "Son")):
            p = sonuc[alan]
            print(f"{ad} yanıt, iki sonuç için seçilen adaylar {p.argmax(1).tolist()}")
            print(np.array2string(p, precision=5))
        dogru = sonuc["answer"][hedef].argmax() == gercek[hedef]
        print("Hedef yanıt doğru." if dogru else "Hedef yanıt yanlış.")
        if not okumalar:
            print("Motor durdu. Son yanıt ilk hesaplamadan geliyor.")
        elif 1 in okumalar:
            print("Ölçüm, yeni işaretin yerindeki gerçek ipucunu açtı.")
        else:
            print("Motor zaten görünen bir ipucunu yeniden okudu.")


if __name__ == "__main__":
    main()
