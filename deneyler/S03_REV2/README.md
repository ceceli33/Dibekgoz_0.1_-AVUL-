# S03 REV2 · Sözlükten ilişki takibine

**Soru** — Tek kelime havuzuyla sözlük öğrenen bir ağ, yeni tanımları ve iç içe geçmiş iki ilişkiyi çözebilir mi?

**Sonuç** — Ana ağ eğitimden seçilmiş tanımlarda %76,51, aynı başlıkların yeni tanımlarında %1,08 ilk cevap başarısı gösterdi. 18 kolun hiçbiri iki bağlantılı grup çözemedi. Bu deneyde 3B yerleşimin ek faydası görülmedi.

[Ölçüm dosyası](olcum.json) · [Tekrar adımları](REPRODUCE.md) · [Model](avul_s03/model.py) · [Deney planı](avul_s03/plan.py) · [Veri atıfları](KAYNAK.txt)

## Eğitim ve sınav

- 4.096 başlık ve 10.739 Türkçe tanım, sekiz tur. Başlıklar ve açıklamalardaki birimler aynı 96 boyutlu tabloda öğrenildi. 27 bölge, en çok dört iletişim turu ve tur başına iki bölge okuyan bir merkez kullanıldı. Yönlü bağ belleği her girdi için yeniden kuruluyor.
- 3.099.576 parametrenin 80.760’ı sözcük tablosunun dışında. Ana ağın tek kayıt boyutu 12,41 MB. Hazır dil modeli kullanılmadı. Modelin görevi bir başlığı seçmekti. Konuşma becerisi sınanmadı.
- T4 üzerinde 18 kol, 69 eğitim ve 483 sınav yapıldı. Rastgele etiket kontrolü tek başlangıç, diğer kollar dörder başlangıç kullandı. Sınavda eğitim tanımları ve cevap anahtarı ağın kullanımına kapalıydı. Her başlangıç aynı soruları gördü.
- Ana ağın ilk isabetleri görülen tanımlarda 1.567/2.048, yeni tanımlarda 51/4.740. Yeni tanımlarda ilk 10 isabeti 196/4.740. Kendi tanımıyla hiç çalışılmamış 300 başlıkta dört başlangıçta da ilk 10 isabeti sıfır.

## Aynı deneydeki kontroller

| Kol | Yeni tanımda ilk cevap | Eğitim süresi | Tepe bellek |
|---|---:|---:|---:|
| 3B ana ağ | %1,08 | 178,3 sn | 973 MiB |
| 2B | %1,12 | 155,9 sn | 749 MiB |
| Rastgele çizge | %1,10 | 177,9 sn | 972 MiB |
| Düz ağ | %2,32 | 65,2 sn | 209 MiB |
| Basit havuzlama | %2,93 | 38,0 sn | 169 MiB |

Süre ve bellek bir modelin eğitim ortalamasıdır. Bellek, PyTorch’un ayırdığı en yüksek GPU belleğidir. Elektrik tüketimi ölçülmedi. İki ve üç boyutlu ağlarda aynı sayıda parametre ve kenar bulunuyor. Yönlere göre işlem sayısı değişiyor.

## İki bağlantılı görevde puanı nasıl okumalı?

Bir grupta kelimeler sabit, eşleşmeler farklı üç dünya var. Başarı için üçünün de ilk cevabı doğru olmalı. Özgün sonuç her başlangıçta 0/256. 180 grupta en az bir doğru cevap aday havuzu dışında kaldı. Üç cevabı seçilebilir ve bütün girdileri dizinde olan 76 grupta da sonuç 0/76. Hiçbir ölçüm geriye dönük değiştirilmedi.

Dört bağlantılı 288 sorunun hepsinde “kavanoz” bilinmeyen birime dönüştü. Puanlama bu soruları otomatik olarak başarısız saydı. Bu bölüm kapasite ölçümü olarak kullanılamaz. Yeni sınavlarda kapsamı üretim sırasında doğrulamak gerekiyor.

İlk bölge özetindeki üçlü parçaların sayımları 256 grubun tamamında dünyalar arasında aynı kaldı. İki okuma yolu daha sonra [donmuş ağda ayrı ayrı sınandı](tani/). Bir mesajın cevabı değiştirmesi tek başına yarar göstermiyor.

## Denetim

Ölçüm tablosunda “n” her kolun tekrarlı toplamıdır. D2 tam grup sayısı tüm başlangıçların toplamıdır. Aşağıdaki komut toplu ölçümleri denetler. Ham cevaplar, ağırlıklar, özel arşivler ve sözlük metni yayımlanmamıştır.

```bash
python denetle.py
```
