# AVUL × QHM · 10 aşamanın sonucu

[On aşamanın dizini](../../../arsiv/0001-0100/0041-0050.md) · [Tekrar](../TEKRAR.md) · [Ana sayfa](../../../README.md)


> Arama dizininde T41–T50. Özgün aşamalar S01–S10. İlk girdiler listesinden yerel öğrenci dosyaları çıkarıldı ve açık zincirin özetleri yeniden hesaplandı. [Köken kaydı](KAYNAK.json) iki son özeti eşler. T51 özgün S10 özetini taşır. S02–S10 ölçümleri aynen korunmuştur.


28 Aralık 2026 · CPU · 4 araştırmacı ve deney yöneticisi

**T28 korundu.** Yeni yöntem eski bir kuralı doğru tanıdığında çok daha çabuk geri getirdi. Kural hiç dönmediğinde de bazen onu kullanmaya başladı. Basit yöntemleri aynı kaynaklarla geçme şartı karşılanmadı.

## Bir dakikada sonuç

Ajan iki su kaynağından birini seçiyor. Yalnız seçtiği kaynağın sonucunu öğreniyor. Önce bir ipucu su bulmasına yardım ediyor. Sonra ipucu 2.048 seçim boyunca işe yaramıyor. Eski kural geri geldiğinde, ajanın bunu kendi deneyiminden ne kadar çabuk anlayabildiğini ölçtük.

T37, katkısı azalan bağlantıyı karar yolundan çıkarıp kimliğini, yönünü, katsayısını ve yolunu saklıyor. Bu deneyde uyutma hesabını koruduk. QHM’nin yedekle güncel tahmini yarıştırma fikrini AVUL’a uyarladık. Son 32 seçimin sonucu eski bağlantıyı desteklerse arşivdeki aynı kaydı açtık. Geri gelen bağlantının çıktısını yeni bir öğrenilebilir katmana da verdik. Bu, QHM’nin bütün ağını AVUL’a kopyalamadan yapılan bir uyarlamadır.

**Hız ile doğruluk farklı sonuçlar verdi.** Aynı sekiz başlangıcı ikişer yeni ortamda sınadık. T37 ve yeni yöntem 16 akışın 13’ünde doğru kaydı kalıcı olarak geri getirdi. İkisinin de başarılı olduğu 12 akışın 12’sinde yeni yöntem daha hızlıydı. Bu ortak akışlarda kalıcı dönüş için gereken seçim sayısının ortancası 184’ten 32’ye indi. T37’nin kalıcı dönüşten önce geçici olarak öneri verebildiğini hesaba katmak için suyu da ayrıca ölçtük.

| Kural geri gelince | İlk 128 seçimde su | Dönüşün tümünde su |
|---|---:|---:|
| Uyurken kaydı sil, yeniden öğren | %56,98 | %63,51 |
| Özgün T37 | %58,11 | %63,41 |
| Hızlı yedek çağrısı, ek katman kapalı | %61,13 | %63,65 |
| **Hızlı yedek ve ek katman** | **%61,33** | **%63,83** |
| Bağlantıyı hep açık tut | %63,13 | %63,75 |

İlk 128 seçimde T37’ye göre kazanç 3,22 puan. Yalnız hızlı geri çağırmayla bunun 3,03 puanı elde edildi. Ek katmanın ortalama katkısı 0,20 puanla sınırlı kaldı. Hep açık tutan yöntem başlangıçta 1,81 puan önde. Dönüşün 3.072 seçimlik toplamında farklar küçüldü. Bunlar aynı sekiz öğrencinin sonuçlarıdır. İkinci ortam grubunu sekiz yeni öğrenci olarak saymadık.

## Neden T28'in yerini almadı?

- **Yanlış hatırlama.** Kural hiç geri gelmeyince sekizinci aşamada 8 akışın 6’sında, kırmızı takımın ayrı sınamasında 8 akışın 3’ünde eski bağlantı gereksiz yere açıldı. Yedek katsayısının işaretini bilerek bozunca kırmızı takımın dönüş başarısı %63,68’den %57,76’ya düştü. Kayıt içeriği davranışı etkiliyor.
- **Genel başarı.** Son karma görevlerde T28 %57,97, T37 ve birleşik sürüm %59,99, güçlü sabit rakip %61,78 aldı. Birleşik aday rakibi ilk grupta 0/8, ikincide 1/8 geçti. Yeni alt ağ bu karma görevlerde hiç devreye girmedi. Bu fark eski T37’den geliyor. Önceden karşılaşılan görevde T28’e kayıp 0,73 puan.
- **Kaynaklar.** Ana deneyde en yüksek çalışma belleği ve işlem yükü eşitlenmedi. Durum dosyası günlük de içeriyor. CPU sayaçlarının kapsamı farklı. Ayrı yapı deneyinde aynı kayıt alanı ve tarama sayısı verilen basit rakip 524.288 kararın tamamını eşledi. Üstünlük gösterilemedi.
- **Birleşik hafıza.** Ana sistemde eski bağlantı saklanıyor. Ondan öğrenen yeni katmanın ağırlıkları, ana bağlantı yeniden uyutulduğunda saklanmıyor. İki kuşağı birlikte arşivlemek hâlâ açık.

## Ağ yapısı ve öğrenme denetimi

[Sinir ağı denetimi](sinir/SINIR_AGI.md) · [Kırmızı takım](kirmizi/KIRMIZI.md) · [Yapı deneyi](yapi/PLAN.md)

**Bir grubun çıktısı diğerini eğitebiliyor mu?** Evet. Birleşik sistemin 7. aşamasında yeni katmanda 24.976 güncelleme ölçüldü. Bunların 24.968’inde iç bağlantı ve tamamında çıkış bağlantıları değişti. Ayrı bir yapı deneyinde altı işaretten seçim yapan ağ 128 dünyaya yayılan 20 farklı üçlü oluşturdu. Eski hücreden yararlanan yeni görevde su bulma %49,87’den %60,29’a çıktı. Eski beceriyle ilgisiz üçlüde başarı %50,40’ta kaldı. Yirmi farklı örüntü tek bir öğrencide birikmedi. İkili ve üçlü bağlantı ailesi mühendis tarafından belirlendi. Bu sınırlar içinde adres seçimi öğreniliyor.

**Gerçek sinir ağı var mı?** Evet. T28’in içinde 12 girişli, iki gizli nöronlu, tek çıkışlı bir alt ağ var. Onun iki çıkış bağlantısını her seferinde yalnız bir karar için susturunca 16.384 seçimin 1.147’si değişti. Bu oran, davranışa etkiyi gösteriyor. Başarı artışını ölçmüyor. T28’de o alt ağın ağırlıkları sabit kaldı. Ayrı geliştirdiğimiz 25 katsayılı ağ iki katmanını da öğrendi. Karma görevde %61,07’ye ulaştı. Basit 11 katsayılı rakip %61,49 aldı. Ana birleşimdeki yeni katmanda giriş iki değer alabildiği için o andaki tahminler basit bir çarpımla da üretilebiliyor.

## Darboğazın nedeni ve ek deneyler

Eski bağlantı aynı ipucu çiftinin adresini arşivde tutuyor. Kural tersine döndüğünde bu durum aynı adreste ters yönü öğrenmeyi engelleyebiliyor. Aşağıdakiler ana karardan ayrı, sekizer başlangıçla yapılmış keşif deneyleridir.

| Müdahale | Ne değişti? | Bedel |
|---|---|---|
| İlk alarmdan sonra 32 yeni sonuçla doğrula | Dönüşsüz akışta yersiz uyananlar 5/8’den 1/8’e indi. | Gerçek dönüşün ilk 128 seçiminde %62,70’ten %60,55’e düşüş. |
| Tersine dönüş iki kez doğrulanırsa adresi serbest bırak | Ters kural döneminde %57,29’dan %63,56’ya çıkıldı. | Eski kayıt için ayrı bir saklama yeri gerekiyor. |
| Ters kuralı öğrenirken ilk kaydı ayrı bir yerde sakla | İlk kural yeniden geldiğinde sekizde sekiz aynı katsayı ve yolla geri yüklendi. | Yalnız 2/8 ilk 128 seçimde döndü. Ek yer kullanıldı. |

Son deneyde ilk kural, boşluk, ters kural, boşluk ve ilk kural sırasını izledik. Eski kaydı saklayan sürümün son dönüş başarısı %63,33, adresi boşaltıp yeniden öğrenenin %62,83 oldu. **Sıradaki araştırma sorusu**, iki yönü birlikte tutarken hangisini kullanacağını daha az örnekle ve yanlış alarma kapılmadan seçip seçemeyeceği.

## 10 aşamanın kayıt defteri

| Aşama | Denetlenen konu | Sonuç |
|---|---|---|
| 01 | Başlangıç ve kaynak bütünlüğü | Sekiz asıl T28 kaydının tamamı değişmeden kaldı. |
| 02 | Pasif bağlantı ve görünmeyen sonuç | Özgün kararlar, aynalama, yeniden yükleme ve seçilmeyen sonucu değiştirme kontrolleri geçti. |
| 03 | QHM oylaması | Karma görevde T28 %56,93, oylamalı %61,08, oylamasız %61,14. Oylamanın özel faydası gösterilemedi. |
| 04 | Gereksiz müdahale | Ortalama kontrolü iki kaynağın da %80 su verdiği ortamda puana müdahaleyi %21,68’den sıfıra indirdi. Zayıf görevde yaklaşık 0,34 puan kayıp oldu. Bu kontrol ayrı bir yardımcı deneyidir. |
| 05 | Gerçek T37’ye bağlanma | Sekiz referans karşılaştırması, yeniden yükleme, görünmeyen sonuç ve ayna kontrolleri geçti. |
| 06 | Uyuma ve uyanma | Birleşik sürüm 6/8 doğru döngü tamamladı. İki erken uyanma görüldü. |
| 07 | Silme, açık tutma ve öğrenme | Yeni dünyalarda 6/8 doğru döngü. İlk 128 seçimde silme %55,08, birleşik %60,74, açık tutma %62,50. |
| 08 | Tersine dönme ve yanlış çağrı | Ters kuralda kaydı silen %63,74, birleşik %57,22. Eski kayıt yeni öğrenmeyi engelleyebiliyor. |
| 09 | Eski görev ve rakip | Yedi görevdeki 56 birleşik akışta yeni katman hiç güncellenmedi. Karma görevde rakip 2,41 puan önde. |
| 10 | Önceden ayrılmış iki sınama | Tam döngü 7/8 ve 6/8. Hız artışı tekrarlandı. Güçlü rakip ve sürekli açık tutma şartları karşılanmadı. T28 korundu. |

## Doğrulama ve kapsam

İlk raporlama kodu doğum kaydında yolu gösteren altıncı alan yerine kanıt puanını gösteren dördüncü alanı okuyordu. Bu nedenle doğru geri dönüşleri sayamıyordu. Alanı düzelterek on aşamayı aynı tohumlarla tekrarladık. Süreler ve düzeltilen alanlar dışındaki ölçümler eşleşti. İki tekrar tek kanıt kümesi sayıldı.

Kalıcı dönüş için doğru bağlantının ilk bölümde oluşmasını, arada uyumasını, gerçek dönüş başladığında kapalı olmasını, aynı kimlik, yol ve katsayıyla geri gelmesini ve sona kadar etkin kalmasını aradık. Bu ortak ölçü, kural geri geldikten sonra T37’nin geçici öneri kullanmasına izin verir. Daha katı ölçü kalıcı dönüşe kadar geçici öneriyi de dışlar. İkisi ayrı kaydedildi. Uyutma kararı ebeveynin tahminini ölçüyor. Arşiv uyurken doğrudan tahminde kullanılmasa da sonraki aday seçimini kısıtlıyor.
