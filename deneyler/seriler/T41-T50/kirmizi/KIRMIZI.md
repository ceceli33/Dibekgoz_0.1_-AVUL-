# Kırmızı takım · AVUL ve QHM

**Karar — T28 korunsun.** Deneyde eski bağın arşivden alındığını izleyebiliyoruz. Dönüş zamanını güvenilir biçimde anlama ve aynı kaynaklarla üstünlük hâlâ açık.

## Bağımsız sınama

Aynı sekiz öğrenciyi 98664001–98664008 tohumlarıyla sınadım. Her akışta 3.072 adım ilişki var. Sonraki 2.048 adımda ilişki kayboluyor. Son 3.072 adımda ilişki geri geliyor veya kayıp kalıyor. Her öğrenci iki sürümde ilk 5.120 adım boyunca aynı girdileri, seçenek sonuçlarını ve keşif kuralarını gördü. Bir üçüncü sürümde geri gelen ilişkiyi aynı akışta tuttum, uykuya geçildiği anda yedek katsayısının işaretini ters çevirdim. Bu kasıtlı arızada yalnızca arşiv ve onu doğrulayan uyku kaydı değiştirildi. Yedek sayısı ve ilk arama maliyeti aynı. Sonraki uyanma, hesap maliyeti ve davranış farklılaşabilir.

| Dönüşte su bulma | İlk 128 seçim | Son 3.072 seçimin tamamı |
|---|---:|---:|
| Sağlam yedek | %60,84 | %63,68 |
| Her uykuya geçişte yedek işareti ters çevrildi | %58,11 | %57,76 |

Her iki sürede de sağlam sürüm 8 kökün 6’sında daha iyi. İlk 128 seçimde iki sürümün 1.024 kararından 210’u farklıydı. Müdahale her uykuya geçişte uygulandığından, iki akışta ikinci uyku eski işareti geri getirdi. Bu küçük örnek yedek içeriğinin etkisini sınar. Bellekli yöntemin bütün basit rakipleri geçtiğini göstermez.

Sağlam sürüm 7 kökte ilişki döndükten 32–80 adım sonra doğru yedeği çağırdı. Kalan kökte tam 5.120’nci karar sonrasında henüz tek bir yeni ilişki sonucu görmeden uyandı. İlişki hiç dönmediğinde 3 kökte yanlış çağrı görüldü. Aynı erken olay ve ayrıca 6.368 ile 6.528’inci adımlarda iki olay. İki deneyin ortak ilk 5.120 adımındaki davranış izleri sekiz kökte de aynıydı.

- 8.192 adımlık tek akışta yalnız seçilen sonuca bir kez erişilebildi. Bu kısıt altında aynı seçimler ve ölçümler elde edildi.
- Uyku sırasında T37'nin tahmin hesabını 215.280 kez arşiv görünür ve gizli halde karşılaştırdım. Tek bir çağrıda bile fark çıkmadı. Bu sayı eylemler ile eğitim içindeki puan çağrılarını ve tekrarları içerir.
- Çocuğun 71.168 puanını cebirsel olarak sadeleştirdim. En büyük mutlak fark 2,23 × 10⁻¹⁶ değerinden küçüktü.
- Sekiz T28 dosyasının başlangıç ve bitiş özetleri eşit kaldı.

## Araştırma ekibine bulgular

- İlk sürümde doğum kaydının dördüncü öğesi kanıt sayısıydı. Uyku kaydındaki dördüncü öğe ise yoldu. Bir sayıyla yol karşılaştırıldığı için tam döngü sayacı yanlış sıfır veriyordu. Eski kayıtların dördüncü öğesiyle sayım yapmayın. Doğumun altıncı öğesini kullanın.
- Yedek, uyurken doğrudan puana katılmıyor. Aday üreticisi hâlâ yedeğin kimliğini biliyor ve aynı adrese yeni aday önermiyor. Her seçili sonuçtan sonra uyuyan kayıtlar yeniden puanlanıyor. Bu iş, tam devre dışı kalma veya güç tasarrufu olarak sunulmamalı.
- T37'nin uyku hesabı ebeveynin tahminiyle yürütülüyor. Daha sonra eklenen çocuğun son puana katkısı bu ölçüme dahil edilmiyor. Ebeveyn uyursa çocuk siliniyor. Dolayısıyla birlikte uyutma güvenliği ve çocuğun da saklandığı gösterilmiş sayılmaz.
- S08’de kuralın geri gelmediği sekiz akışın altısında yersiz uyanma oldu. Biri ara dönemde, beşi 5.120’den sonra. Üçlü ilişkiye geçen S08 aktarım koşulunda da ilk dönemde dört erken uyandırma görüldü. Bu durumda yeni becerinin eski kayıttan **doğru zamanda** doğduğu sonucu çıkarılamaz.
- S09’un yedi koşulundaki 56 koşunun hiçbirinde yeni çocuğun ağırlıkları güncellenmedi. S10’da da karma, eski, sabit ve zayıf ilişki görevlerindeki 64 koşuda sıfır güncelleme var. Her iki son kümede 16 karma akışın tamamında T37 ve birleşik sürüm aynı başarı oranını verdi. Bu koşullar çocuğun etkisini sınamıyor.
- Son JSON boyutu eğitimin günlüğünü de içeriyor, en yüksek çalışma belleğini ölçmüyor. Temel ve sabit rakipte zaman ölçümüne veri üretimi giriyor. Birleşik adayda önceden üretilmiş veriyle çalışılırken süreye ek denetim ve kayıt işlemleri giriyor. İşlem ve bellek bütçelerinin eşitlendiği gösterilmedi.
- Çocuğun tek gizli girdisi u her sınamada +1 veya −1. Bu durumda tanh(a × u) = u × tanh(a). Sabit bir karar anında gizli katman, beş çarpımın katsayılarına katılabiliyor. Bu, öğrenmenin gerçek olduğu bulgusuyla uyumlu. Bu deneyde daha geniş bir işlev sınıfı gerektirdiği sonucu çıkmıyor. Ayrı güncelleme kuralları farklı davranabilir.

## Tekrar

Tek işlemci, Python, NumPy. Komutlardaki DENEY dizini hybrid.py ve avul alt klasörünü içerir. Kaynaklara yazılmaz. Ham çıktı yalnızca özet ve olay kayıtlarını taşır.

```sh
python -B probe.py DENEY > probe.json
python -B summary.py
```
