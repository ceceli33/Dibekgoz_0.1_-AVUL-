# Dibekgöz · AVUL

**Deneyimden öğrenen küçük bir ağ, ne zaman hafızasına bakacağını ve ne zaman daha çok hesap yapacağını öğrenebilir mi?**

Mustafa Akbaş · T serisi T170 · T serisinde son kabul AVUL 0.2 · M serisi M28-C · 2 Ocak 2027

## M28-C · Seçici koruma ve kısmi yeniden inşa

[**Deney ve çalıştırma kılavuzu**](deneyler/M28_C/) · [CPU paketini indir](deneyler/AVUL_M28_C_CPU.zip?raw=true) · [Yöntem](deneyler/M28_C/YONTEM.md) · [Kayıt ve atıf](deneyler/M28_C/KAYIT.md)

**Bağlarca 9 ile bağlantı** · [BAG-0012 araştırması](https://github.com/ceceli33/Ba-larca/tree/bag-0012-r01/kayitlar/0001-0100/BAG-0012) · [Vektör ve bellek](https://github.com/ceceli33/Ba-larca/blob/bag-0012-r01/kayitlar/0001-0100/BAG-0012/BELLEK.md) · [Motorun denklemleri](https://github.com/ceceli33/Ba-larca/blob/bag-0012-r01/kayitlar/0001-0100/BAG-0012/MOTOR.md) · [Ek karşılaştırmalar](https://github.com/ceceli33/Ba-larca/blob/bag-0012-r01/kayitlar/0001-0100/BAG-0012/DENEY.md)

Bir çizimin iki değerli parçası değiştiğinde ağ kalan dört parçayı onların çevresinde yeniden kurabilir mi? Bağlarca 9 ile çalışan tek ağ, eğitimde görmediği altı hareketli nokta içeren 512 çizimde iki parçayı korudu ve dördünü doğru konuma taşıdı. Üç ayrı eğitim de bu sonucu verdi. Motorun kaynakları, tek ağırlık dosyası ve dolu kalıcı belleği toplam 74.630 bayt.

**M28-C için önceden belirlenen 12 koşul geçti.** [Ek ölçek sınavında](deneyler/M28_C/sonuc/25.json) hareketler ve ipuçları birlikte yarıya indiğinde üç eğitimde de 128 çizimin hiçbiri tam doğru çıkmadı. [Hata incelemesi](deneyler/M28_C/sonuc/29.json) üç ipucunun ikiye bir ayrıldığı 380 hareketin tamamının sabit sanıldığını gösterdi. Görev sentetiktir. T serisinin önceki kabulü korunuyor.

BAG-0012’de eklenen ayrı kontrol, üreticinin yön kuralını kullanarak yarım ölçekte 128/128 çizimi tamamladı. Bu kontrol ağın kararlarına katılmadı. Bellekten okunan sekiz olayın sırası ağ girişinde ters çevrilince eylemler değişmedi. Yalnız geçmiş sonuçlarının hareketlerle eşleşmesi ters çevrilince her dünyada altı eylem değişti. Araştırma devam ediyor.

## M25-C · Bütünü hatırlamak ve ne zaman duracağını öğrenmek

[**Deney ve çalıştırma kılavuzu**](deneyler/M25_C/) · [CPU paketini indir](deneyler/AVUL_M25_C_CPU.zip?raw=true) · [Yöntem](deneyler/M25_C/YONTEM.md) · [Atıf ve sürüm kaydı](deneyler/M25_C/KAYIT.md)

Aynı sahnede soruyu değiştirince ağ yeniden bakma kararını değiştirebiliyor mu? Bağlarca 9 ile çalışan tek ağ, önceki sınavda M24-C ile aynı 4.096 doğru cevaba 4.096 yerine 2.048 ek ölçümle ulaştı. Bu sonuç üç ayrı eğitimde de tekrarlandı. Motorun kaynakları, ağırlıkları ve kayıtlı belleği toplam 96.404 bayt. Geçici bellek ilk çağrıda 1 MB’ı aştı.

**M25-C’nin sentetik sınavında 12/12 KABUL.** Kırmızı takımın ayrı sınavında tanıdık bir ipucu başka bir geçerli ipucuyla değiştirildi. Ağ 512 denemenin tamamında ek ölçüm istemeden yanlış cevap verdi. [Başarısızlık kaydı](deneyler/M25_C/sonuc/25.json) ve [sayım kodu](deneyler/M25_C/sayim.py) pakette yer alıyor. T serisinin önceki kabulü korunuyor.

## M16-C · Dört gruplu bellek ne sıklıkla yenilenmeli?

[**Deney ve çalıştırma kılavuzu**](deneyler/M16_C/) · [CPU paketini indir](deneyler/AVUL_M16_C_CPU.zip?raw=true) · [Yöntem](deneyler/M16_C/YONTEM.md) · [Atıf ve sürüm kaydı](deneyler/M16_C/KAYIT.md)

Yedi küçük ağı aynı sentetik görevlerde üçer başlangıçla karşılaştırdık. M16-C, 12 tur boyunca her turda yeni iletiler üretti. Bağlantıları 1. ve 7. turlarda yeniden kurdu. 4.000 eğitim adımında doğrusal B ailesindeki doğruluk M15-C’de %9,30, M16-C’de %13,59 ve G4’te %17,43 oldu. M16-C, aradaki kaybın %52,72’sini geri aldı. İlk hız ölçümünde M14-C ile medyan süreler çok yakındı. Ek ölçümde M14-C öne geçti.

**Araştırma sonucu · VETO.** M16-C, 12 koşulun 4’ünü geçti. 1.296 temiz görevden hiçbirinde 64 yanıtın tümü doğru çıkmadı. Önceki kabul kararı korunuyor. [Sayım kodu](deneyler/M16_C/sayim.py) arşiv sonuçlarını eğitim gerektirmeden denetler.

## M11/J12 · J1 belleği ile 12 tur

[**Deney, sonuçlar ve tekrar kılavuzu**](deneyler/M11_J12/) · [Tek dosyalık CPU paketi](deneyler/AVUL_M11_J12_CPU.zip?raw=true) · [Ölçümleri doğrula](deneyler/M11_J12/sayim.py)

Sekiz örnekten 64 yeni sonuç tahmin eden beş ağ, aynı 440 görev ve üç başlangıçla karşılaştırıldı. J12, 360 ana görevde %15,57 tek soru doğruluğuna ulaştı. Eğitimde bulunmayan iki ailede %5,19 ile küçük Transformer’ın (%5,99) gerisinde kaldı. Hiçbir ağ bir görevin tamamını çözemedi. M11 referans olarak korundu. Bu ayrı araştırma hattı T serisinin kabul kararını değiştirmiyor.

[**Deney numarasına git**](arsiv/README.md)　·　[**Konuya göre bul**](arsiv/konular.md)　·　[**Karara göre bul**](arsiv/kararlar.md)　·　[**Arama kılavuzu**](arsiv/KILAVUZ.md)

| Nerede kaldık? | Kayıt | Karar |
|---|---|---|
| Son T deneyi | [T170 · AVUL 0.4](arsiv/0101-0200/0161-0170.md#t170) | 3/6 ortam geçti. Sağlam anılar daha iyi korundu. Gerçek değişimler daha sık kaçırıldı. |
| Son kabul | [T90 · AVUL 0.2](deneyler/seriler/T81-T90/SONUC.md) | 22/22 koşul geçti. Sekiz öğrenci de kaldığı yerden devam etti. |
| Korunan yedek | [T28](deneyler/5A/TURLAR.md#t28) | Yeni bağ kurabilen 5A sürümü. Sonraki modellerin karşılaştırma noktası. |

## T170 · Ağ öğrenirken eski anılarını koruyabiliyor mu?

Bir işaret değiştiğinde ağın iki işi var. Bir yanıltma varsa eski cevabı korumalı. Gerçek bir değişim varsa yeni cevabı öğrenmeli ve işaret eski haline dönünce bunu da fark etmeli. **Aynı 24 başlangıç ve altı ortamda** T160 ile T170’i karşılaştırdık.

![720 sabit adres içinde en az bir kez yanlış okunanlar T160’ta 224, T170’te 119. 720 değişen adreste iki yönlü doğru sayısı 638’den 523’e düştü.](belgeler/t170.svg)

T170’te 119 hasarın 107’si bütün yollar aynı hatayı kopyaladığında ortaya çıktı. Son turda yanlış okunan sabit adres kalmadı. Yalnız son duruma baksaydık önceki hasarı göremeyecektik. İlk eylemlerin 63.385’i doğruydu (69.120 karar).

Ağ kısa ve uzun bağlantıları ile yerel öğrenme katsayılarını deneyim sırasında değiştirdi. Araştırmacılar, ilk kayıtla uyuşan gecikmiş işaretlerde tahmin hatasına 16 kat maliyet verdi. [Aynı süreyle yapılan karşı testte](deneyler/seriler/T161-T170/SONUC.md#t170) bu öncelik kaldırılınca hasar 119’dan 575’e çıktı. Değişimi ve dönüşü birlikte doğru izleyen adres sayısı da 523’ten 676’ya yükseldi. Bunlar on rakamla sınırlı CPU deneyleridir.

[Ortam sonuçları](deneyler/seriler/T161-T170/SONUC.md#t170) · [Sayım](deneyler/seriler/T161-T170/sonuclar/T170.json) · [Öğrenme kodu](deneyler/seriler/T161-T170/kod/ogren17.py) · [Bağlarca ile ortak çalışma](https://github.com/ceceli33/Ba-larca/blob/main/KITAP.md#avul)

## T140 · Ağ kendi anısını nasıl sorguluyor?

Ses ve el yazısı bir cevaba işaret ediyor. Ağ üçüncü ölçüm için metin, web simgesi veya kamera izlerinden birini, ardından sekiz eylemden birini seçiyor. **Ödül de aynı yanlışı desteklerse ne olur?**

![Eylem sonucu bağımsız kaldığında 80 sabit kaydın hiçbiri bozulmadı. Ortak yanıltmada 69 kayıt bozuldu.](belgeler/t140.svg)

İlk cevap 38.400 kararın 33.585’inde doğruydu (%87,46). Başlangıç anlamını hiç değiştirmemek %83,33, sabit güven katsayısı kullanmak %89,02 doğru verdi. Güncellemeden sonraki kalıcı yanıt %82,73’te kaldı. Daha iyi bir ilk cevap, daha iyi kalıcı kayıt sağlamadı.

[Sonuçlar ve sınırlar](deneyler/seriler/T131-T140/SONUC.md) · [11 yöntemin sayımları](deneyler/seriler/T131-T140/sonuclar/T140.json) · [Deneme kodu](deneyler/seriler/T131-T140/kod/birlesik.py) · [Bağlarca deney kitabı](https://github.com/ceceli33/Ba-larca/blob/main/KITAP.md)

Açık veriyle oluşturulan on tanıdık anlamın kayıtlarını kullandık. Bu bir benzetimdir. Canlı bir kamera, yeni konuşmacı veya açık dünyada bağımsız davranış sınanmadı. Ek soru seçimi öğrenilen olasılıklarla birlikte elle yazılmış kurallar kullanıyor.

## Ne arıyorsunuz?

| Soru | En kısa yol |
|---|---|
| Hangi koşulda anı yanlış değişti? | [T137 · Geçici hipokampüs](arsiv/0101-0200/0131-0140.md#t137) · [T140 · Ortak yanıltma](arsiv/0101-0200/0131-0140.md#t140) |
| İlk ses ve piksel nasıl bağlanıyor? | [T104 · İki yönlü bağ](arsiv/0101-0200/0101-0110.md#t104) · [T113 · Olay paketi](arsiv/0101-0200/0111-0120.md#t113) · [T119 · Kaydetme](arsiv/0101-0200/0111-0120.md#t119) |
| Yeni bir kişide ve çizimde sonuç ne oldu? | [T127 · Ses](arsiv/0101-0200/0121-0130.md#t127) · [T128 · Çizim](arsiv/0101-0200/0121-0130.md#t128) |
| Öğrenci doğru şekli hatırlayıp neden yanlış nesneyi seçiyor? | [T98 · İlk kararın bozulması](deneyler/seriler/T91-T100/SONUC.md#ilk-karar) |
| Sinir ağı ne zaman uyanmalı? CPU kazancının bedeli ne? | [T92 · Seçici](arsiv/0001-0100/0091-0100.md#t92) · [T99 · İşlem yükü](arsiv/0001-0100/0091-0100.md#t99) |
| Renk, şekil, ilk ses ve doygunluk nasıl sınandı? | [T94 · Algı](arsiv/0001-0100/0091-0100.md#t94) · [T95 · Ses ve nesne](arsiv/0001-0100/0091-0100.md#t95) · [T96 · Besin arama](arsiv/0001-0100/0091-0100.md#t96) |
| Gerçekten öğrenen bir sinir ağı var mı? | [Ağ denetimi](deneyler/seriler/T41-T50/sinir/SINIR_AGI.md) · [T57 · Alt ağ](arsiv/0001-0100/0051-0060.md#t57) · [T89 · Karşılaştırma](arsiv/0001-0100/0081-0090.md#t89) |
| Bir bağ nasıl uyutulup yedekten çağrılıyor? | [T37 · Uyku](deneyler/5A/TURLAR.md#t37) · [S10 · Geri çağırma](arsiv/0001-0100/0041-0050.md#t50) · [T56 · Zıt bilgiler](arsiv/0001-0100/0051-0060.md#t56) |
| Sıkılma, merak ve güven nasıl hesaplanıyor? | [T63 · Güven](arsiv/0001-0100/0061-0070.md#t63) · [T72 · Sönüm](arsiv/0001-0100/0071-0080.md#t72) · [T79 · Katkı](arsiv/0001-0100/0071-0080.md#t79) |
| Bir yöntem neden kabul edilmedi? | [5A retleri](arsiv/kararlar.md#ret) · [Sonraki olumsuz sonuçlar](arsiv/kararlar.md#olumsuz) |

## Numarasını biliyorum

Her onlu sayfada numaraya dokunarak o deneyin sorusuna, sonucuna, ölçüm dosyasına ve koduna ulaşabilirsiniz.

| Deneyler | Araştırma | Ayrıntı |
|---|---|---|
| [T01–T10](arsiv/0001-0100/0001-0010.md) | Yön, güven ve ilk işaretler | [T00 kurulumu](deneyler/5A/TURLAR.md#t00) |
| [T11–T20](arsiv/0001-0100/0011-0020.md) | Nesne tanıma ve hareket | [T19](deneyler/5A/TURLAR.md#t19) |
| [T21–T30](arsiv/0001-0100/0021-0030.md) | İhtiyaçla oluşan bağlantılar | [T28](deneyler/5A/TURLAR.md#t28) |
| [T31–T40](arsiv/0001-0100/0031-0040.md) | Eski beceri, uyku ve ayrı sınama | [T40 raporu](deneyler/5A/SONUC.md) |
| [T41–T50 · S01–S10](arsiv/0001-0100/0041-0050.md) | T37 ile QHM yedek çağrısı | [Pilot raporu](deneyler/seriler/T41-T50/SONUC.md) |
| [T51–T60](arsiv/0001-0100/0051-0060.md) | İki zıt bilgiyi birlikte saklama | [9/16](deneyler/seriler/T51-T60/SONUC.md) |
| [T61–T70](arsiv/0001-0100/0061-0070.md) | Geçici güven ve yanıltıcı işaretler | [28/34](deneyler/seriler/T61-T70/SONUC.md) |
| [T71–T80](arsiv/0001-0100/0071-0080.md) | Keşfi düzenleyen altı iç sinyal | [29/48](deneyler/seriler/T71-T80/SONUC.md) |
| [T81–T90](arsiv/0001-0100/0081-0090.md) | AVUL 0.2'nin birleşik eğitimi | [22/22](deneyler/seriler/T81-T90/SONUC.md) |
| [T91–T100](arsiv/0001-0100/0091-0100.md) | Hafıza seçimi, ses ve görüntü | [11/20](deneyler/seriler/T91-T100/SONUC.md) |
| [T101–T110](arsiv/0101-0200/0101-0110.md) | AVUL 0.3, seçici okuma ve zaman kayması | [14/15](deneyler/seriler/T101-T110/SONUC.md) |
| [T111–T120](arsiv/0101-0200/0111-0120.md) | İlk ses, ilk piksel ve ilk karar | [6/9](deneyler/seriler/T111-T120/SONUC.md) |
| [T121–T130](arsiv/0101-0200/0121-0130.md) | Yeni örnekler ve kendi hatasını arama | [2/5 ortam](deneyler/seriler/T121-T130/SONUC.md) |
| [T131–T140](arsiv/0101-0200/0131-0140.md) | Güven, geçici bellek ve bağımsız kanıt | [4/5 ortam](deneyler/seriler/T131-T140/SONUC.md) |
| [T141–T150](arsiv/0101-0200/0141-0150.md) | Bağımsız kanıt ve geçici cevap | [4/6 ortam](deneyler/seriler/T141-T150/SONUC.md) |
| [T151–T160](arsiv/0101-0200/0151-0160.md) | Yaşarken değişen eylem ağı | [0/6 ortam](deneyler/seriler/T151-T160/SONUC.md) |
| [T161–T170](arsiv/0101-0200/0161-0170.md) | Sağlam anıyı korumayı öğrenme | [3/6 ortam](deneyler/seriler/T161-T170/SONUC.md) |

T41–T50, T40 sonrası pilotun özgün S01–S10 kayıtlarına ulaşmak için kullanılan dizin adlarıdır. Ayrı bir T50 sürüm kabulü yoktur. Kesirler o seride sağlanan koşulları gösterir. Farklı serilerin başarı puanı olarak karşılaştırılamazlar.

## T100 · Eski beceriyi kullanma

Öğrenci bir sesi doğru şekille eşleştirdi. Başka görevlerden sonra **ses ve şekil eşlemesi korunduğu halde ilk seçim başarısı %84,96’dan %49,09’a düştü.** Eski karar tablosunu, basit ipuçlarını ve seçici ağırlıklarını deneme kopyalarına elle geri koyunca başarı %82,55'e döndü. [1.536 sahnelik kontrol](deneyler/seriler/T91-T100/SONUC.md#ilk-karar)

İki seçici sürekli açık ağa göre karar CPU süresini %69,16 azalttı. Ödül oranı 1,53 puan düştü. Bu süre algılama ve dünya üretimini kapsamıyor. Görüntü ve ses deneylerinde denetimli simülasyon kullanıldı. Canlı kamera ve mikrofonla tanıma henüz sınanmadı.

**T100’de kalan soru** · Aynı hafıza bütçesinde eski becerinin hangi durumda kullanılacağını, görevin adı söylenmeden öğrenmek mümkün mü? Bir sonraki karşılaştırmada ilk cevabı ve geri bildirimle toparlanmayı ayrı ölçmek gerekiyor.

## T140’ta kalan soru

İki gözlem aynı hatayı taşıyorsa ağ bağımsız bir denemeyi nasıl bulabilir? Sonradan yaptığımız [bekleme sınamasında](deneyler/seriler/T131-T140/kod/sure.py) sekiz turluk yanıltmada hasar 64’ten sıfıra indi. Yanıltma 12 tur sürdüğünde 80 anıdan 77’si bozuldu.

## T170’te kalan soru

Ağ, yeni öğrendiği doğru cevabı da ilk anısı kadar iyi koruyabilir mi? [Ek deneyde](deneyler/seriler/T161-T170/kod/ek17.py) güncel anıyı dayanak almak yeni bilgiyi korumayı kolaylaştırdı. Buna karşılık 720 sabit adreste hasar 115’ten 130’a çıktı. Bu denemede farklı başlangıçlar kullanıldı.

## Tekrar ve arşiv

Depo kökünden eğitim başlatmadan dizini ve seri sonuçlarını kontrol edebilirsiniz.

```sh
python3 -B arsiv/dizin.py --kontrol
python3 -B deneyler/seriler/kontrol.py
```

[T101–T110](deneyler/seriler/T101-T110/SONUC.md#tekrar) · [T111–T120](deneyler/seriler/T111-T120/SONUC.md#cpu-ile-tekrar) · [T121–T130](deneyler/seriler/T121-T130/SONUC.md) · [T131–T140](deneyler/seriler/T131-T140/SONUC.md#tekrar) · [T141–T150](deneyler/seriler/T141-T150/SONUC.md) · [T151–T160](deneyler/seriler/T151-T160/SONUC.md) · [T161–T170](deneyler/seriler/T161-T170/SONUC.md)

- [Kayıtları eğitim yapmadan doğrula](deneyler/seriler/README.md) · [5A başlangıcı](deneyler/5A/TEKRAR.md) · [T41–T80 CPU tekrarı](deneyler/seriler/TEKRAR.md) · [T81–T100 CPU tekrarı](deneyler/AVUL02/README.md)
- [Tüm deneyler](arsiv/README.md) · [T1000’e kadar adres düzeni ve yeni kayıt ekleme](arsiv/KILAVUZ.md) · [Kaynak veri](arsiv/veri/)
- [Bölüm 1 · Önceki README, 000–006, S03, S04-D ve 5A](BOLUM_1.md) · [v1.0.0 sürüm notları](RELEASES/v1.0.0.md) · [Lisans](LICENSE.md) · [Atıf](CITATION.cff)

Depo kodu, yöntemleri ve ölçümleri içerir. Öğrenci ağırlıkları ve yerel çalışma kayıtları yayımlanmaz.
