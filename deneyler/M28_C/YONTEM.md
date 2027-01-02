# M28-C nasıl çalışıyor?

## Örnekten amaca

Her dünya 14 eşlenmiş nokta ve üç yön tercihinden oluşur. Çevre her ipucu için paralel veya ters hareketin daha önce değerli sayıldığını belirler. Bu tercihler görev içinde sabittir. Sekiz eski olayın her biri bir türü gösterir. Üç tür geçmişe rastgele sırayla 3, 3 ve 2 örnekle dağılır. Bir olayın beş satırı eski hareket, üç işaret ve o zaman gözlenen sonuçtur. [Bağlarca](kod/bellek.py) sınavda her geçmişi yazar, kaydeder, geri açar ve satırların eşitliğini denetler.

Bugünkü girdi ilk şekil, değişmiş şekil ve üç işarettir. Geçmiş sonuçların hangi parçaya bağlandığını değiştirdiğimiz iki örnekte bugünkü şekil ve işaretler aynıdır. Bu deneyle aynı girdi için farklı eski deneyimlerin farklı hareketlerle sonuçlanıp sonuçlanmadığı ölçülür. Yeni bir amaç icat etme ölçülmez.

## Hesap ve öğretmen

Motor hareket farklarını ve ipuçlarıyla iç çarpımlarını hesaplar. Ağın öğrenilmiş katmanları geçmişi, bugünkü hareketleri ve varsa sonraki kanıtı birleştirir. Her nokta için sabit kalma, koruma ve yeniden kurma puanları çıkar. Ayrı bir katkı puanı, 14 hareket ve bir boş seçenek üzerinden ortak ötelemenin nasıl hesaplanacağını belirler. Koordinatlar yerel ve ortak hareketin öğrenilmiş birleşimidir. Eylem kodu en yüksek puana göre seçilir. Ağın dışında doğru noktaları seçip çizimi düzelten bir adım bulunmaz.

Eğitim denetimlidir. [Eğitim üreteci](kod/egitim_veri.py) üç ipucunun tercih edilen yönle uyuşmasına göre gerekli eylemleri belirler. Korunan hareketlerin eşit katkı vermesi ve korunacak parça yoksa boş seçeneğin kullanılması eğitim hedefleridir. İkinci aşamada tek bir işaretten iki kat güçlü yeni bilgi verilir. İlk kararın iç temsili korunur. Ek kanıtın gelmesine ortam karar verir. Ağın isteyerek gözlem toplaması bu deneyin konusu değildir.

Mutlak taslak konumu hareket farkı alınırken elenir, en sonda öteleme koordinatlarına eklenir. Elips üzerindeki başarı tek başına yeni bir şeklin anlaşıldığını göstermez. Ortak öteleme varsayımı, hazır nokta eşlemeleri, sabit uzunluk ve doğrudan katkı öğretimi görevi kolaylaştırır.

## Ölçüm ve sınırlar

Her eğitim aynı 76.800 dünyayı 100 turda görür. İki, altı ve dokuz hareketli nokta eğitimden çıkarılmıştır. [Çakışma kontrolü](sonuc/meta.json) bu sayıları ve 1.024 tam sınav geçmişinin eğitimle çakışmadığını denetler. A kümesi eksen boyunca hareket eden rastgele noktaları, B kümesi eğik hareketli elipsleri kullanır. Her kümede 256 dünya vardır. Bir dünyadaki sahneler birbirine bağlıdır. Örnekleme birimi dünyadır.

[Ön kayıt](kod/KABUL.md), [sayım notu](kod/SAYIM.md) ve [puanlama](kod/PUAN.py) tüm kabul koşullarını tanımlar. En iyi tek eski olay ile karşılaştırmada 10.000 eşli örnekleme kullanılır. Her küme ve başlangıçta tek olay indisi sabitlendikten sonra belirsizlik hesaplanır. Sonuçlar ek bir bağımsız laboratuvar sınavı içermez.

- [Üç farklı olayı sekiz yuvaya çoğaltmak](sonuc/26.json) 128/128 tam çizim sağladı. Tüm sekiz anının farklı olması gerekmiyor.
- [Bir türü gizlemek](sonuc/24.json) görünür verileri aynı olan 362 farklı hedef çiftini ayırt etmeyi olanaksız kıldı. Bunlar 128 dünyanın farklı türlere göre tekrarlarıdır.
- [Yanıltıcı tanık](sonuc/28.json) deneyinde güvenilirliğe dair görünür bilgi yoktu. Tüm ek tanıklar yanıltıcı olduğunda üç ağ da 0/128'e düştü.
- [Konum hatası](kod/INCELE.py) incelemesinde C111, B kümesinde 100. dünyadaki dört doğru parçanın birine yaklaşık %19 pay verdi. Eşit pay hedefi %25'ti. En büyük hata 1,044 birim oldu. Eşit payın etkisi yalnız ayrı incelemede hesaplandı. Adayın kararı değiştirilmedi.

## Kaynak hesabı

| Kalem | Bayt |
|---|---:|
| Motor kaynakları | 10.189 |
| Tek ağırlık dosyası | 6.410 |
| Dolu kayıt | 58.031 |
| Kalıcı toplam | 74.630 |

C111'in ilk iki aşamalı çağrısında yükleme sonrası ek tepe tahsisi 484.696, sıcak çağrıda 111.240 bayttı. Bu ölçüm tracemalloc kapsamındadır. Tam süreç belleği ölçülmedi. Zamanlar ve tahsisler makineye bağlı olduğu için tekrarda eşitlik koşulu değildir.
