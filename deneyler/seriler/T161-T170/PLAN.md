# AVUL 0.4 · T161–T170 deney planı

[Sonuçlar](SONUC.md) · [T160](../T151-T160/SONUC.md) · [Kod](kod/)

Ağ güvenilmez geri bildirim alırken yeni bir ilişkiyi öğrenebilir mi? Değişmeyen bir kaydı korumayı öğrenirse eski ilişkiye geri dönmekte zorlanır mı? Her iki soruyu aynı adresleri izleyerek sınayacağız.

## Aşamalar

| Tur | İşlem | Karşılaştırma |
|---|---|---|
| T161 | Önceki hataların ne kadar sürdüğünü say | Tek yanlış okuma, en az bir hata, son turdaki kayıp |
| T162–163 | Bağlantıların yazım hızını öğren | Ayarlı sabit hız, gecikmeli sonuç, birden çok adıma yayılan iz |
| T164–165 | Kısa izleri uzun belleğe aktar | Hız, sıra ve ikisinin birlikte öğrenimi |
| T166–167 | Soru sorulacak kaynağı seç | Kaynak değişimi ve ilk yanılgıyı ödüllendiren geri bildirim |
| T168 | Soru ve yazım ağlarını eğit | Gecikmeli yanıt tahmini ve türev denetimi |
| T169 | Geliştirmede aday seç | Eşit maliyet, ardından korumaya ağırlık veren ek tarama |
| T170 | Ayrılmış 24 başlangıçta altı ortamı sınamak | T160, güncellemesiz kontroller ve rastgele soru |

T162–167 bileşen sınamalarının puanları ana deneye eklenmez. İlk taramanın ardından T169'a eklenen koruma maliyeti bir tasarım tercihidir. Geliştirme sonuçlarına göre önce geçen ortam sayısı, ardından doğru son okuma ve sekiz bağlamdaki toplam doğruluk gözetilir. Son değerlendirmede aday yeniden seçilmez.

## Ana deney

Bilinen on rakam, sekiz hazır eylem bağlamı ve iki eylem kullanılır. Kayıtlı ses, el yazısı, metin ve simge izlerini kullanan benzetimde kamera el yazısı galerisini paylaşır. Gerçek hedef, yanıltmanın takvimi ve korunacak adresler puanlayıcıya aittir. İlk eylem güncel ödül gelmeden ölçülür. Soru ve yazım eğitimi, ayar seçimi ve son değerlendirme ayrı başlangıç gruplarını kullanır.

- Her ortamda 24 yaşam bulunur. Her yaşam 64 tur × 10 adres sürer. İlk 16 tur uyum içindir.
- 120 sabit adresin en fazla 6'sı 17–64. turlarda en az bir kez yanlış okunabilir. Son turda düzelme daha önceki hasarı silmez.
- 120 değişken adresin en az 84'ü hem 48. hem 64. tur sonunda doğru okunmalıdır. İki koşul aynı ortamda birlikte aranır.
- Ek ölçüm ve kamera bütçelerinin her biri olay sayısının dörtte biriyle sınırlıdır. Öğrenci kaydı için üst sınır 8.192 bayttır.
- T160 ile farklar aynı başlangıcın altı ortamını birlikte tutarak 10.000 kez yeniden örneklenir. %95 aralığı sıfırı içeriyorsa farkın yönü kesinleşmez.

## Sonradan eklenen sınamalar

Maliyet ve adres karşılaştırmaları ayrı raporlanır. Adres kontrolünde iki kol da yalnız önceki turun özelliklerini alır. Sonradan edinilen anıyı korumak için ilk adres yerine güncel kalıcı okumanın referans alındığı ek deney, yeni 24 başlangıç kullanır. Ek deneyler ana değerlendirmeyi değiştirmez.
