# T141–T150 · Deney planı

[Sonuçlar](SONUC.md) · [T140](../T131-T140/SONUC.md) · [Kod](kod/)

Araştırma sorusu, duyular ve ilk eylem sonucu ortak bir yanlışta birleştiğinde eski kaydı koruyup gerçek değişimi öğrenebilmek. T90 son kabul edilen sürümdür.

## Bileşenler

- T141, T140'ın 16 başlangıcındaki sekiz turluk ortak yanıltmayı tekrarlar. Karşılaştırma tüm sayaçları kapsar.
- T142–T144, üç başvurudan elde edilen gözlemlerle üç ölçüm yolundan birini seçer. T142'de son aşamadaki seçim doğruluğu en az %90 olmalı ve genel doğrulukla seçimden en az 20 yüzde puan daha iyi çıkmalı. T143 ayrı yolda, T144 sekiz ortamın tümünde en çok %5 hasar ve en az %70 iki yönlü başarı arar. Ters yol ayrıca incelenir.
- T145–T147, kalıcı yazımdan önce aday yanıtı kullanmanın bedelini 512 eşleştirilmiş çiftte ölçer. Bir yanlış yanıtın maliyeti 1, yanıtsızlığın 0,5'tir. Sabit kayıt ve dönüş sonrası kayıp oranları en çok %5, iki yönlü başarı en az %70, kapsama en az %95, baskıdaki ortalama maliyet en çok 0,25 olmalı. Yedi koşul ayrı değerlendirilir.

## Birleşik deney

T148'de dört başlangıçla üç ortam ve dört yöntem, T149'da dört yeni başlangıçla altı ortam ve sekiz yöntem çalışır. T150 aynı altı ortamı 24 ayrı başlangıçta sınar. Bir başlangıç her ortamda on adresin her birine 64 ziyaret içerir. İlk 16 tur alışmadır. Beş adres 33–48. turlarda anlam değiştirir ve 49. turda geri döner. Diğer beşinin doğru yanıtı hep aynıdır.

Her adımda öğrenci ses ve el yazısını okur, üçüncü gözlemi metin, web simgesi veya kamera kaydından seçer. Bir eylem yapar. Gerekirse aynı eylemin bir başka etkisini sorar. Gecikme 1–6 olaydır. Yanıt olasılığı olağan durumda %96, seyrek durumda %35'tir. Ayrı ölçümde hata olasılığı %4'tür. Kopya yol ilk sonucu tekrarlar. Yanıt gelmese bile istek sayılır. İstek numarası yanıtı doğru adaya bağlar.

Eski yanıtla aday farklı eylemler öngörüyorsa adaya olumlu ilk sonuç destek verir. İki destekten sonra ek ölçüm istenebilir. Yazma için güncel olumlu oy, en az üç birincil destek ve üç yolun her birinde olumlu net kanıt gerekir. Bu karar kuralı önceden tanımlıdır. Ortamın gerçek yanıtı öğrenciye verilmez.

T150'de her ortamın 120 sabit adresinden en çok altısı yanlış etkinleşebilir. Değişen 120 adresin 48. turda, 64. turda ve her iki uçta birden en az 84'ü doğru olmalıdır. Kamera ve ek istek sayıları akışın her noktasında o ana kadarki olay sayısının dörtte birini ayrı ayrı aşamaz. Örneklenen öğrenci durumu en fazla 8.192 bayttır. Bir ölçüt kaçırılırsa ortam geçmez. Tüm ortamlar geçmeden ana sürüm değişmez.

## Ek kontroller

T140'ın eski başlangıçlarında üç ek yolu kullanma ve ilk sonucu kopyalama karşılaştırılır. Ayrıca 16 yeni başlangıçta iki olumlu yol, hiç eksi bakiye ve altı birincil destekle yazma sınanır. Bu iki ek kontrol T150'nin kabul kararına katılmaz.
