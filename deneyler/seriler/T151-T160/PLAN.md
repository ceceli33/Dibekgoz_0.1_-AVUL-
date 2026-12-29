# T151–T160 · Deney planı

[Sonuçlar](SONUC.md) · [Toplu sayımlar](sonuclar/) · [Kod](kod/)

Öğrenme hızını geçmiş geri bildirimlerden öğrenen bir ağ, doğru anılarını korurken yeni duruma uyum sağlayabilir mi? Her olayda önce eylem puanlanır, sonra öğrenciye hatalı olabilecek bir geri bildirim sunulur. Doğru yanıt ve değişim çizelgesi simülatörde kalır.

## Sınamalar

- T151, T150'nin 144 yaşamını yeniden yürütür. Olayları, eylem ağını, duyu bağlarını ve kaynak güvenini karşılaştırır.
- T152–T154, on tanıdık rakam için ayrı duyu dallarını ve 16 ortak birimi sınar. Bit hataları, çelişkili kaynaklar ve yerel yazma ayrı ölçülür.
- T155–T157, 12 adresli bağımsız bir eylem ağında ortak ve yerel hızları karşılaştırır. Her koşul için 32 başlangıç ve 144 tur kullanılır. İlk 16 tur puan dışıdır.
- T158, sabit hız ve gecikmiş yanıt kullanan yöntemleri ayarlar. T159, dört öğrenme ayarını altı geliştirme başlangıcında karşılaştırır. T160 için en çok doğru ilk eylemi veren ayar seçilir. Yeni yaşama yalnızca öğrenme hızını belirleyen katsayılar taşınır.
- T160, 24 yeni başlangıç ve altı ortamda sekiz yöntemi aynı duyular, yoklamalar ve yanıtlarla sınar. Bir yaşamda 640 olayın ilk 160'ı uyuma ayrılır. İki rol deneyi ve ayırt edilemeyen gözlemleri sınayan ikiz dünya ana puana girmez.

## Karar

Birincil ölçü geri bildirimden önceki eylemdir. Sekiz bağlamın tümündeki tahminler ile geri çağırma doğruluğu ayrıca sayılır. T150 kendi yoklama politikasını kullanır. Onunla karşılaştırma tüm bağlamların tahminleri ve bellek üzerinden yapılır.

Öğrenilmiş hızı aktarmanın ve yeni yaşamda tekrar değiştirmenin katkıları ayrı ölçülür. Her başlangıcın altı ortamı birlikte tutulur. 24 eşleşmiş fark yeniden örneklenerek %95 aralık hesaplanır. Yeni yaşamdaki üst öğrenmenin katkısı için aktarılmış hız katsayıları sabit tutulan kola karşı alt sınır sıfırın üzerinde olmalıdır.

Her ortamda en fazla 6/120 sabit adres en az bir kez bozulabilir. Değişken adreslerin en az 84/120'si hem 48. hem 64. turda doğru çağrılmalıdır. Her ana kadar kullanılan kamera ve ek ölçüm sayıları ayrı ayrı olayların dörtte birini aşamaz. Sıkıştırılmış kayıt hedefi 8.192 bayttır. Bütün ölçütler geçilmeden T90 korunur.

## T160 sonrasında ek sınama

İlk bellek katmanının kazananını daha yavaş izleyen ikinci bir katman, eyleme geri besleme vermeden sınanır. Geliştirmede 14 hız arasından önce geçilen ortam sayısı, ardından toplam doğru okuma sayısıyla seçim yapılır. Yeni 24 başlangıçta iki katman ile sabit okuma karşılaştırılır. Bu keşif ana sınamanın kararını değiştirmez.
