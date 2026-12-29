# T101–T110 · AVUL 0.3 · Ses, görüntü ve eski bağları geri çağırma

[Ön plan](PLAN.md) · [Toplu sonuçlar](sonuclar/) · [Sınama kodu](kod/seri.py) · [Sayımları doğrula](dogrula.py) · [CPU tekrarı](#tekrar)

**14/15 koşul geçti. T90 ana sürüm olarak kaldı.** Sekiz başlangıçta 8.192 sorgunun 7.774’ü doğru sonuçlandı. Sesin başlangıcına 32 örnek boşluk ekleyip sonunu aynı miktarda kırptığımızda doğru sayısı 7.054’e düştü. Bu 8,79 yüzde puanlık kayıp, önceden belirlenen 5 puan sınırını aştı.

Bu seride ilk yanıtı kabul etmek, bir dış gözlem istemek ve eski bağı değiştirmek ayrı işlemlerdir. Sentetik eşleri eğitim düzeneği sundu. Mikrofon veya kamerayla yeni nesneleri tanıma sınanmadı.

<a id="t101"></a>
## T101 · Eski görev korunuyor mu?

T90’ın klasik yolunu ayırdık. Her başlangıçta 128 adım boyunca kopya ile eski yolun seçimi, ödülü ve son durumu aynı kaldı. Toplam 1.024 karşılaştırmada seçim farkı sıfırdı. Aynı ağırlıklarda sürekli öğrenme ayrıca sınanmalı. [Sayımlar](sonuclar/T101.json) · [Karşılaştırma](kod/koru.py)

<a id="t102"></a>
## T102 · Bir duyu izi ne kadar yer kaplıyor?

Sekiz başlangıcın her birinde 32 ses ve 32 görüntü izi ayırt edildi. Her iz 8 bayt, iki galeri birlikte 512 bayt tuttu. Kodlayıcı, ilişki haritası, öğrenci ve çalışma alanı bu miktarın dışında. [Sayımlar](sonuclar/T102.json) · [Duyu kodu](kod/duyu/sense.py)

<a id="t103"></a>
## T103 · Hangi frekanslara ne kadar güvenilir?

Sekiz bandın ağırlığı bir formülle belirlendi. Beyaz gürültüde 1.024 tanıdık sesten doğru kabul sayısı 620’den 777’ye, 1.024 yabancı seste yanlış kabul 4’ten 13’e çıktı. Zor koşulda seçici okumayla 286 tanıdık ses kabul edildi. Zaman kayınca bu sayı 131’e indi. [Dört ortam ve dört okuma](sonuclar/T103.json) · [Ölçüm](kod/seri.py)

<a id="t104"></a>
## T104 · Sesten görüntüye, görüntüden sese

Her yönde 32 küçük ağ birlikte gözlenen çiftlerle eğitildi. 512 yönlü sorgunun hepsi doğru eşe ulaştı. Eşler karıştırıldığında aynı sayıda sorgudan 14’ü doğru çıktı. Bu karşılaştırmada temiz, tanıdık örnekler kullanıldı. [Sayımlar](sonuclar/T104.json) · [Yerel bağlar](kod/uyku/links.py)

<a id="t105"></a>
## T105 · Ek görüntünün değeri öğrenilebilir mi?

İlk adayın durumunu ve ek görüntünün yararını tahmin eden küçük ağ 12 ölçü kullandı. İkinci eğitim adımında toplam 16.384 örnek, eşik seçiminde 6.144 ayrı örnek kullanıldı. T90’ın duyusal karar kopyası 4.096 seçimde 3.667 olumlu sonuç aldı. [Sayımlar](sonuclar/T105.json) · [Seçici](kod/denetim/gate.py) · [Eğitim](kod/ortam.py)

<a id="t106"></a>
## T106 · Üç yanlış tekrar kalıcı anıyı bozar mı?

Her başlangıçta 16 çiftin iki yönü, toplam 256 bağ sınandı. İlk destekle yazan yöntem üç yanıltıcı tekrardan sonra 256 bağın hepsini değiştirdi. Son sekiz gözlemde altı destek isteyen yöntem hiçbirini değiştirmedi. Gerçek değişimde altıncı gözlemde 256 bağın tümü yeni eşe geçti. [Sayımlar](sonuclar/T106.json) · [Kontroller](kod/donus.py)

<a id="t107"></a>
## T107 · Eski ilişki geri geldiğinde

Uyuyan bağı olan yöntem tek ipucuyla 256 doğru geçici yanıt verdi. O anda kalıcı doğrusu sıfırdı. Altı gözlemden sonra 256 yönün tamamında eski bağlar geri geldi. Yedeksiz yöntem ilk ipucunda sıfır, altıncıda 256 doğru verdi. Tek yanlış ipucu da 256 geçici hataya yol açabildi. [Sayımlar](sonuclar/T107.json) · [Bağ güncellemesi](kod/uyku/links.py)

<a id="t108"></a>
## T108 · Yalnız gerektiğinde görüntü istemek

4.096 kararda seçici yöntem 900 görüntüyle 3.915 doğru, her dört kararda bir bakan yöntem 1.024 görüntüyle 3.762 doğru sağladı. İki tanıdık parçayı yanlış eşleyen ek denetimde 2.048 çiftin 2.016’sı hatalı kabul edildi. Tanıdık parçalar doğru birlikteliği garanti etmiyor. [Sayımlar](sonuclar/T108.json) · [Karar](kod/zihin.py)

<a id="t109"></a>
## T109 · İşlem ve depolama bedeli

Tek sorgunun ortanca işlemci süresi seçici okumada 330,08 µs, her seferinde iki duyuyu okumada 406,44 µs oldu. Süreler makineye bağlıdır. Klasik yolda 6.144 yeni karşılaştırmada seçim farkı yine sıfırdı. Başka bir 6.144 adımlık kontrolde basit tablo ile yerel ağın bütün yanıtları aynıydı. Her biri 4.134 doğru verdi. Tablo oylarıyla 704 bayt tuttu. Ağın yalnız ağırlıkları 25.344 bayttı. [Sayımlar](sonuclar/T109.json) · [Zamanlama](kod/hat/zemin.py) · [Tablo](kod/rakip.py)

<a id="t110"></a>
## T110 · Ayrı sorgularda son karar

| Yöntem | Doğru / 8.192 | Eski doğru / 4.096 | Yeni yanlış / 4.096 | Ek görüntü |
|---|---:|---:|---:|---:|
| Seçici | 7.774 | 3.753 | 75 | 1.818 |
| Yalnız ses | 7.405 | 3.495 | 186 | 0 |
| Basit ses eşiği | 7.074 | 3.061 | 83 | 0 |
| Dörtte bir periyodik | 7.464 | 3.557 | 189 | 2.048 |
| Her seferinde görüntü | 7.656 | 3.727 | 167 | 8.192 |
| T90 danışması kapalı | 7.775 | 3.753 | 74 | 1.818 |
| Seçici, +2 dB | 7.774 | 3.753 | 75 | 1.820 |
| Seçici, 32 örnek kayma | 7.054 | 3.034 | 76 | 1.972 |

Doğru sayısına yeni örneği yerinde reddetmek de girer. Yalnız sese kıyasla 480 hata düzeldi, 111 doğru bozuldu. T90’a 28 kez danışıldı, yalnız bir son cevap değişti. Danışma kapatıldığında bir doğru daha elde edildi. Sekiz kesinti denetimi geçti. [Sayımlar ve 15 ölçüt](sonuclar/T110.json) · [Karar hesabı](dogrula.py)

### Ana karar sonrasında

Yanlış eşleşme sınamasında 1.024 yanlış çiftten 955’i kabul edildi. Her seferinde iki duyunun uyuşmasını isteyince sayı sıfıra indi ama görüntü bütçesi aşıldı. Başka bir kontrolde zaman hizalama 2.048 sorguda doğru sayısını 1.809’dan 1.884’e çıkardı. Bu sonuçlar T110’un ön ölçütlerini değiştirmedi.

[Ek sayımlar](sonuclar/ek.json) · [Yanlış eş](kod/cift.py) · [Hizalama](kod/hizalama.py) · [Hesap maliyeti](kod/hizli.py)

<a id="tekrar"></a>
## CPU ile tekrar

Bu dizinde `python3 -B dogrula.py` komutu yalnız standart Python ile on kaydı ve terfi koşullarını doğrular. Ayrıca depo kökünden `python3 -B deneyler/seriler/T101-T110/dogrula.py` çalışır.

Tam tekrar için önce [AVUL 0.2 kılavuzundaki](../../AVUL02/README.md) ilk iki bölümü izleyin. Linux x86-64, Python 3.12, GCC, NumPy 2.3.5 ve SciPy 1.17.0 kullanıldı. Bu dizinden aşağıdaki komutlar kılavuzdaki çıktı adlarını kullanır. AVUL_T90, betiklerin de çalıştırıldığı kendi güvenilir yerel tekrar dizininiz olmalı. AVUL_T110 için henüz kullanılmamış bir dizin seçin.

```sh
export AVUL_T90="$(realpath ../../../../AVUL_02_yeni/AVUL02)"
export AVUL_T110="$(realpath ../../../../)/AVUL_03_yeni"
python3 -B kod/seri.py "$AVUL_T110/seri" --jobs 4
python3 -B dogrula.py --tekrar "$AVUL_T110/seri"
python3 -B kod/cift.py "$AVUL_T110/seri" --output "$AVUL_T110/cift.json"
python3 -B kod/hizalama.py "$AVUL_T110/seri" --output "$AVUL_T110/hizalama.json"
python3 -B kod/hizli.py "$AVUL_T110/seri" --output "$AVUL_T110/hizli.json"
```

Zamanlamanın ve buna bağlı ölçütün değişmesine izin verilir. Yeni tekrar T90 zincirini doğrular ve yerel çalışma kayıtlarını kendi çıktı dizinine yazar. Ana seri sentetik verilerle yürür. Ayrı BAG-0007 aktarım kontrolü bu komutlara dâhil değildir. Depoya yalnız kod ve toplu ölçümler eklenir.
