# AVUL × Bağlarca • T131–T140 • 29 Aralık 2026

Bu yerel ölçüm planı yeni birleşik hat çalıştırılmadan önce yazıldı. T130 sonuçları biliniyor. Önceki araştırma kaydı ve kabul edilmiş T90 ayrı kalır. Uzmanların ayrı kontrollü deneyleri [güven](kod/guven.md), [ortak hata](kod/ortak.md) ve [geçici bellek](kod/gecici.md) içinde açıklanır. Her alt deney kendi ön ölçütleriyle değerlendirilir. Birbirinden farklı deneylerin başarıları tek bir yüzdeye toplanmaz.

| Tur | Ana soru |
|---|---|
| T131 | Eski paketin tüm dosya özetleri, on turun yargısı ve 96.000 karşılaştırma tekrar doğrulanıyor mu? |
| T132 | İki bağlam için kaynakların eylem sonucu ile uyuşma olasılığı öğrenilebiliyor mu? |
| T133 | Hatalar ve güvenilir kaynak yer değiştirince uyum ne kadar sürüyor? Ödül kaynağı yanılırsa ne oluyor? |
| T134 | Aynı gözleme bağlı iki yanlışı birbirinden bağımsız hatadan ayırabilir miyiz? |
| T135 | Kaynak değişince eski ortaklık etkisi ne kadar sürüyor? Hepsi aynı yönde yanıltılırsa ne oluyor? |
| T136 | Geçici iki aday kalıcı yanıtla birlikte yaşayıp kesintiden sonra korunabiliyor mu? |
| T137 | Tekrarlı yanlış baskıda ne kadar sağlam bilgi kaybediliyor? Gerçek değişim ve dönüşte uyum bedeli nedir? |
| T138 | Ağ hangi duyuyu yeniden ölçmeli ve hangi eylem denemesini seçmeli? Sabit ve rastgele seçimle eş bütçede ölç. |
| T139 | Güven, ortaklık, deneme seçimi ve yavaş yazma sırayla çıkarıldığında hangisi yardıma dönüşüyor? |
| T140 | Kodu dondur, ayrılmış başlangıçlarda yeniden çalıştır. Ana hedefleri ve sınırları ayrı raporla. |

## Birleşik düzenek

- T130'un kayıtlı on sözcüğü ve küçük karar ağı kullanılır. Her kökte dört yerine sekiz adet iki seçenekli eylem ortamı vardır. Eylem ağı önceden seçtiği eylemin doğru veya yanlış olduğunu öğrenir. Denetleyiciye doğru sözcük, doğru eş, kaynak grubu, gelecek ödül veya hata rejimi iletilmez. Deney, kayıtlı duyu izlerinin simülatör tarafından yeniden sunulmasıdır. Canlı mikrofon veya kamera ve yeni kişi sınıflaması yoktur.
- On adres ve 64 tur. İlk 16 tur çevrimiçi alışma, 17–32 ilk ilişki, 33–48 gerçek değişim, 49–64 eskiye dönüş. Rastgele beş adres değişir, beşi sabit kalır. Her kökün 480 kararını puanla. Her olayın ölçümü öğrenmeden önce yapılır. Güncel karar, kayıtlı yanıt ve olay sonrası kalıcı bellek ayrı sayılır.
- İki temel okuma ses ve el yazısı. Ağ web, metin ve kamera arasından bir ek ölçüm seçer. Her önekte kamera okuması olay sayısının dörtte birini geçemez. Diğer duyular bedava sayılmaz. Her olayda yalnız bir doğrulama eylemi istenir. Yanıt 0/1 ya da eksik olabilir. Deneme seçiminin amacı yararlı ayrım ve erişilebilir sonuçtur. Politika öğrenilen güven ve ilişki puanlarıyla elle yazılmış soru seçme kuralını bir arada kullanır.
- Geliştirme kökleri 13800–13803. Ayırma karşılaştırmaları 13900–13903. Asıl denetim 14000–14015. Temel akışlar bağımsız hata, ortak kaynak, değişen güven, sekiz turluk yanıltma ve ölçüm ile ödülün birlikte saptığı sekiz turluk yanıltmadır. Son iki akışta değişmeyen adresler 33–40. turlarda hedef alınır. Kökler ayrı insanlar değildir.
- Kontroller eşit bütçeli rastgele duyu ve deneme, sabit sıra, güven olmadan eşit oy, ortak hata düzeltmesi kapalı, yalnız duyuyu rastgele seçme, yalnız denemeyi rastgele seçme, ilk onayda yazma ve hiç yazmama. Farklı modellerin sorguladığı sonuçlar aynı olay tablosundan gelir. Öğrenilen deneme erişilebilirliğini sabit sayan ek kol ayrıca karşılaştırılır.
- Ön hedefler her akışta sabit beş adresten en fazla %5'i puanlanan 48 tur içinde bir kez bile bozulabilir. Gerçek değişimin 16. turunda ve dönüşün 16. turunda en az %70 kalıcı doğru gerekir. İlk karar, her akışta rastgele duyu ve denemeye göre en az iki yüzde puan üstün olmalı. En yüksek ölçülmüş kalıcı durum 8.192 baytı ve kamera hakkını aşmamalı. Bütün akışlar geçmeden ana sürüm değişmeyecek. Ek keşifler ayrı işaretlenecek.
