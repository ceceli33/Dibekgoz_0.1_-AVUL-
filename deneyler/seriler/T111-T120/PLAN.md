# AVUL ve Bağlarca · T111–T120 deney planı

29 Aralık 2026 • CPU • T90 kabulü ve T110 öğrencileri sabit. Bu plan yeni birleşik hattın sonuçlarına bakmadan yazıldı. T110'un ek testleri ve alt birimlerin geliştirme sınamaları biliniyor. Ölçütler yeni sürüm kabulünden önce deney içinde saptandı.

| Tur | Soru | Ölçüm |
|---|---|---|
| T111 | Aynı öğrenci çelişkiyi görüyor mu? | T110'daki 955 yanlış kabulü yeniden üret. Sekiz öğrenciyi yeni akışta ve zaman kaymasıyla dene. |
| T112 | Bedeli sınırlı bir bakış neyi kurtarır? | Her dört olayda en çok bir görüntü. Yeni akışların her birinde çelişkili kabul sayısı en az yarıya insin, eski isabet en çok 5 puan azalsın ve yeniye yanlış kabul %5'in altında kalsın. Önizleme ek girdiyse ayrı tutulur. |
| T113 | İlk örnek ve ilk piksel nasıl saklanır? | 16 bayt iz, 32 bayt olay. 160 eski ses kodu eşitliği, bozuk ve eksik paket, tek örnek, sessizlik, boş kare. |
| T114 | Farklı girişler aynı olaya bağlanıyor mu? | Her biri 10 rakamlı 8 ayrı galeri. Ses, el yazısı, ham RGB, web PNG, Türkçe metin. Galerideki örneklerin dönüştürülmüş hallerinde her kanalda en az %90 doğru sözcük. |
| T115 | İlk defa gelen örneği tanıyor mu? | Aynı ve farklı konuşmacı, yeni el yazısı, başka internet çizimi. Her dalda en az %70 ilk sözcük ve farklı örnekleri eskisi sanma en çok %5. Zorunlu en yakın ile çekimser kalabilen yolu ayır. |
| T116 | Uyku ve karşılıklı kanıt işe yarıyor mu? | Tek oy, kopya, iki olay, tek yanılgı, ortak sapma, geri dönüş. Yanlış yazma ve düzeltme ayrı. Yanlış ortak kanıta direnç için en çok %5 sağlam kayıp. |
| T117 | Bağlama göre ilk eylem öğreniliyor mu? | İki ters koşul, iki seçim, 32 tur. Her eyleme yalnız kendi ödülü. Ağ ve bağlamsız kontrol, karıştırılmış bağ, fiziksel olarak silinmiş geçici iz. Tanıdıkta %90 ve her iki kontrolün en az 20 puan üstü. |
| T118 | Birden fazla ipucunu tartabiliyor mu? | Uyum, yanlış eş ve ortak yanlış çift. Ayrı sinyallerden aynı sonuca varıldığında karar. Uyumlu çiftte %90 doğru sözcük, uyuşmazlıkta en fazla %5 kabul. |
| T119 | Durum yeniden açıldığında ne kalıyor? | 8 KiB içinde öğrenilmiş durum, gözlem galerileri, ağ ve ilişki ağı dahil. Birebir ilk seçim, bozuk veri reddi, işlemci zamanı ayrıca. |
| T120 | Zincirin bütünü işe yarıyor mu? | T111–119 karar dökümü. Eski örneği hatırlama ve farklı örneğe genelleme ayrı kapılar. Başarısız deneyler saklanır. Hiçbir tur kendiliğinden sürüm yükseltmez. |

Galerilerde sıralar bağımsız karıştırılır. Öğrenme için eşli olaylar dışarıdan sağlanır. Deneme anında modele dosya adı, doğru sınıf, sıralama, saat veya olay kimliği verilmez. Sözcük bağı dışarıdan sağlanan eşzamanlı sunumdan öğrenilir. Aynı kaydın farklı sunumları biyolojik ya da istatistiksel bağımsızlık kanıtı sayılmaz. İnternet çizimleri ve on sözcük kökler arasında aynıdır. Kökler yeni kişi sayılmaz. Aynı sahnenin iki zıt bağlamı bağımsız iki örnek değildir. Deney, mikrofon ve kamera kaydını başlatmaz.

## T120 ek sınama · Eylem sonucunu kanıt olarak kullanmak

T118'de iki kanal da aynı yanlış sözcüğe götürdüğünde 400 olayın 400'ü geçti. Bu bulgudan sonra eklenen keşif düzeneği ana sınamanın kararını değiştirmez. İki kanalı her zaman okur. T112'nin kısıtlı görüntü bütçesi burada geçerli sayılmaz.

Sekiz galeride aynı on sözcük ile ikili eylemlerden geri bildirim öğren. T117'nin iki karşıt bağlamı yerine ayrı bir kopyada dört bağımsız, dengeli kural kullan. Her sözcükte bu dört eylemin beklenen sonucunu küçük ağ tahmin eder. Kuralların tüm sözcükleri ayırma garantisi yoktur. Sınamada birden çok aday kaldığında onları en dengeli ayıran bağlamdan başla. Dış ortamın söylediği tek değer seçilen eylemin ödülüdür. Kural tablosuna yalnız deney ortamı ve son puanlayıcı erişir.

400 uyumlu ve 400 ortak hatalı sunum. Temiz geri bildirim, rastgele %10 ters sonuç ve iki duyuyla aynı yönde yanlı geri bildirim ayrı. En çok dört farklı yoklama ve her biri için bir ya da üç deneme. Tek aday kaldığında yanıtla, belirsizlikte dur. Hatayı fark etme, doğru sözcüğe dönme, doğruyu bozma ve yanıt vermeme ayrı sayılsın. Ayrıca ses adresinin sözcük bağı bozulmuş bir kopyada iki ayrı sorgunun aynı tek adayı verdiği durumlarda gerçekten belleğe yazıp yeniden aç. Daha önce bilinen yanlılıkta reddedilen bir olayı düzelmiş sayma. Bu çalışma artık bağımsız doğrulama sayılmaz.
