# T111–T120 · İlk ses, ilk piksel ve ilk karar

29 Aralık 2026 · AVUL ve Bağlarca · CPU

**Dokuz koşuldan altısı geçti.** Ağ aynı örneği değişik biçimlerde hatırlayabildi. Yeni bir kişiye ve yeni bir çizime geçişte zorlandı. İki duyu aynı yanlış cevabı desteklediğinde uyuşmayı güven kanıtı saydı. T90 son kabul olarak kaldı.

[Ölçüm planı](PLAN.md) · [Toplu sonuçlar](sonuclar/) · [Denetim](dogrula.py) · [Önceki on tur](../T101-T110/SONUC.md)

<a id="t111"></a>

## T111 · Çelişen ses ve görüntü

[T111 ölçümü](sonuclar/T111.json) · [T110 tekrarı](kod/donus110.py)

Sekiz öğrencinin önceki deneyinde 1.024 uyumsuz ses ve görüntü çiftinin 955’i kabul edilmişti. Aynı sayımı yeniden elde ettik. İlk kararlar sırasında öğrenci durumları değişmedi. Her olayda iki duyuyu kontrol etmek uyumsuz kabulleri sıfırladı ama görüntü okuması 677’den 3.072’ye çıktı. Bu artışı önlemek için T112’de görüntüye erişme sayısını da ölçtük.

<a id="t112"></a>

## T112 · Önizlemenin bedeli

[T112 ölçümü](sonuclar/T112.json) · [Önizleme ve bütçe](kod/donus110.py)

Üç başlangıç için olağan ses, 32 örnek kaymış ses ve hizalanmış ses olmak üzere dokuz akış oluşturuldu. Her akışta 1.024 bilinen, 1.024 uyumsuz ve 1.024 yeni çift vardı. Eski isabet kaybı en çok beş puan olmalı, uyumsuz kabul en az yarıya inmeli, yeniyi kabul %5’in altında kalmalıydı. Buna ek olarak her dört olaydan en fazla birinde görüntü okunabilirdi.

| Önizleme | Başarı ve bayt koşulları | Görüntüye erişim sınırı da dahil |
|---|---:|---:|
| Yalnız sesle onay isteği | 0/9 | 0/9 |
| 4 piksel | 5/9 | 0/9 |
| 16 piksel | 9/9 | 0/9 |
| 32 piksel | 9/9 | 0/9 |

24 piksellik ek kontrol altı ayrı akışın hepsinde önceki yöntemden az bayt okudu. Yine de her olayda sensörden veri aldı. Bu deney cihaz enerjisini ölçmüyor.

<a id="t113"></a>

## T113 · İlk örnekten olay kaydına

[T113 ölçümü](sonuclar/T113.json) · [Kodlayıcı](kod/duyu.py) · [Parçalı giriş](kod/kanal.py)

Her paket 32 bayt. Bunun 16 baytı duyu izi, kalanı başlık, kaynak, sıra ve bütünlük alanları. 160 ses için [BAG-0008](https://github.com/ceceli33/Ba-larca/blob/f1edb05f05a70a46b80683b8028c3d708bbad8df/kayitlar/0001-0100/BAG-0008/tepe/hazirla.py) koduyla aynı adresler elde edildi. Bozuk veya kesik 288 paketin tamamı reddedildi. Beş biçimde 1.447 parçalama konumunun hepsi doğru tamamlandı. Bütünlük değeri kaynağın doğruyu söylediğini doğrulamaz.

<a id="t114"></a>

## T114 · Tanıdık izler

[T114 ölçümü](sonuclar/T114.json) · [Galeri kurma](kod/kos.py) · [Kanal bağlantıları](kod/hat.py)

Sekiz ayrı galeride on rakamın duyusal kayıtlarını bağımsız sıraya koyduk. Aynı anda sunulan örnekleri deney ortamı eşledi. Küçük ağ el yazısından ses adresine geçişi öğrendi. Diğer eşlemeler geçici bellekten kalıcı bağlara taşındı. Web simgesi el yazısına, kamera da aynı el yazısı galerisine yönelir. Metin ve görseller ses adresi üzerinden sözcüğe bağlanır.

Dönüştürülmüş tanıdık sunumlarda her kanalda 400 sorgu vardı. El yazısı, ham kare, web simgesi ve Türkçe metin tam isabet verdi. Seste üç sorgu yanıtsız kaldı. Toplam 1.997/2.000. Bir piksel sağa kaydırma, sesi %1 hızlandırma ve metne ünlem ekleme kontrollerinin her birinde 80/80 çekimserlik görüldü.

<a id="t115"></a>

## T115 · Yeni kişi ve yeni çizim

[T115 ölçümü](sonuclar/T115.json) · [Sesin zaman ve frekans izi](kod/yeni_ses.py)

| Sorgu | Zorunlu seçimde doğru | Eski kayıt eşiğinde kabul |
|---|---:|---:|
| Aynı kişinin başka sesi | 73/80 | 0/80 |
| Yeni konuşmacı | 35/80 | 0/80 |
| Yeni el yazısı | 46/80 | 3/80 |
| Farklı web simgesi | 4/80 | 0/80 |

Sesin zorunlu seçiminde dört zaman kesiti ve sekiz enerji bandı, eski kayıt eşiğinde tepe adresleri kullanıldı. Yeni örneği eski sanma sınırı sağlandı. Her koşulda en az %70 isabet hedefi açık kaldı.

<a id="t116"></a>

## T116 · Kopya kanıt ve ortak hata

[T116 ölçümü](sonuclar/T116.json) · [Geçici bellek](kod/hipokampus.py)

Bir yanlış gözlem ve onun aynı kimlikle tekrarı 80 sağlam bağı korudu. Aynı yanlış farklı kimlikle yeniden onaylandığında 80 bağın tamamı bozuldu. Sonraki iki doğru gözlemle 80’i de geri geldi. Silme sayısı sıfırdı. Aynı bilginin farklı kimliklerle gelmesi bağımsızlığını göstermiyor.

<a id="t117"></a>

## T117 · İki bağlamda ters eylem

[T117 ölçümü](sonuclar/T117.json) · [Karar ağı](kod/sinir.py)

İki eylemin doğru olanı iki bağlamda tersine dönüyor. Ağ yalnız seçtiği eylemin sonucunu gördü. 4.000 ilk kararın 3.994’ü doğru, altısı çekimserdi. Bağlamsız ağ 1.997, ses bağları kaydırılan karşılaştırma 1.600 doğru verdi. Sonradan eklenen basit ödül tablosu da 3.994’e ulaştı. İki seçim ve kusursuz geri bildirim, tablo için de yeterli oldu.

<a id="t118"></a>

## T118 · İki duyu aynı anda yanılırsa

[T118 ölçümü](sonuclar/T118.json) · [İki kanal kararı](kod/hat.py)

400 uyumlu sunumun 397’sinde doğru yanıt verildi. 400 uyumsuz çiftin hepsi reddedildi. İki kanalın aynı yanlışı desteklediği 400 çiftin ise tamamı yanlış kabul edildi. Sıra bilgisi bilinçli olarak ayrıştırılan 1.200 çiftin tamamı reddedildi. Bu ölçümde iki kanal da açıktı. T112'deki kısıtlı görsel okuma sonucunu değiştirmez.

<a id="t119"></a>

## T119 · Kaydetme ve geri açma

[T119 ölçümü](sonuclar/T119.json) · [Kayıt biçimi](kod/hat.py) · [Örnek üretimi](kod/ornek_uret.py)

Sekiz galeride saklanan durum 6.909–6.926 bayttı. 4.000 karar geri açıldıktan sonra aynı kaldı. Her bayt konumunda bir bit değiştirilerek yapılan kontroller bozulmayı yakaladı. Yaklaşık 139 mikrosaniyelik ortanca CPU süresi bir kodlanmış olayı sorgulayıp karar vermeye aittir. Kod, programın çalışma belleği, cihaz enerjisi ve ham verinin dönüşüm maliyeti bu değerlere girmez.

<a id="t120"></a>

## T120 · Karar ve ek sınama

[T120 ölçümü](sonuclar/T120.json) · [Eylemle yoklama](kod/yokla.py) · [Koşul denetimi](dogrula.py)

T112 görsel erişim, T115 genelleme ve T116 ortak hata koşulları açık kaldı. Ek keşif deneyinde ayrı bir kopyada dört ikili bağlam kuruldu. Sistem, adayları en dengeli ayıran denemeyi seçti. İki yoklama aynı tek adayı verdiğinde kalıcı kayıt güncellendi.

| Sonuç kaynağı | Her denemede tek okuma | Her denemede üç okuma |
|---|---:|---:|
| Güvenilir | 28/40 düzeltme | 28/40 |
| Bağımsız %10 ters sonuç | 11/40 | 22/40 |
| Duyularla aynı yanılgı | 0/40 | 0/40 |

Bu kopyada 40 sağlam kayıt da izlendi. Hiçbiri bozulmadı veya silinmedi. Dört bağlamın bazı adayları ayırması mümkün olmadı. Ek sonuç ana geçiş kararına dahil edilmedi.

## CPU ile tekrar

Komutları bu klasörden çalıştırın. İlk komut standart Python ile yayımlanmış sayımları kontrol eder. Diğerleri Python 3.12.16 ve [sabit kitaplık sürümleri](requirements.txt) ile sınandı. Python denetimlerini açık bırakın.

```sh
python3 -B -S dogrula.py
python3 -m pip install -r requirements.txt
python3 -B kod/tekrar.py
python3 -B kod/ornek.py --metin iki --baglam sabah
python3 -B kod/ornek.py --metin iki --baglam akşam
```

T113–T119 ve T120 ek deneyi bu işlemle tekrar üretilir. İlk çalıştırmada açık kaynaklar GitHub’dan alınır ve sürüm özetleri doğrulanır. Çevrimdışı kullanım için FSDD_RECORDINGS ve NOTO_PNG değişkenlerini yerel WAV ve PNG klasörlerine ayarlayın. Ortam sürümü sıkıştırma boyutunu etkileyebilir. İşlemci süreleri birebir karşılaştırılmaz. Komutlar kamera veya mikrofon açmaz.

Sonraki seri için yalnızca ilk galeriyi üretmek isteyenler `python3 -B kod/ornek_uret.py` çalıştırabilir. Yerelde üretilen `kod/ilk.bgt` ve `kod/sonuc/` sürüm kontrolünün dışındadır. Eski bir örnek dosyası farklıysa üzerine yazılmaz.

T111–T112 tekrarı [T101–T110](../T101-T110/SONUC.md) çalıştırılarak üretilmiş sekiz öğrenciye ihtiyaç duyar. AVUL_T90 ve AVUL_T110 değerleri önceki seride tanımlandıktan sonra aynı ortamda çalıştırın.

```sh
python3 -B kod/donus110.py "$AVUL_T110/seri"
```

## Veri kaynakları

- [FSDD v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) · Jakobovski ve katkıcıları · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). İngilizce rakam sesleri Türkçe sözcüklerle eşlendi. Türetilen ses izlerinde kaynak koşulları korunur. 1.920 ses dosyasının sürümü denetlenir. Bu sayı eğitim örneği sayısı değildir.
- [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) · E. Alpaydın ve C. Kaynak. scikit-learn ile gelen 8 × 8 el yazıları. Eğitim ve sorgu satırları ayrıdır. Yazar bağımsızlığı doğrulanmadı.
- [Noto Emoji](https://github.com/googlefonts/noto-emoji/tree/3f09871afd5de7289104b2feb6192f5c196af32a/2D/png/128) · Google ve katkıcıları. On rakam ve on tuş simgesi. Şeffaflık beyaz zeminde parlaklığa çevrildi. Ham görüntü, ses ve eğitilmiş kayıtlar dağıtılmaz.
