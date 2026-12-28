# T81–T90 · AVUL 0.2 nasıl seçildi?

[T81–T90 dizini](../../../arsiv/0001-0100/0081-0090.md) · [Deney kodu](../../AVUL02/) · [Açık ölçümler](sonuclar/) · [Doğrulayıcı](dogrula.py) · [Sonraki seri](../T91-T100/SONUC.md)

**T90 kararı** · AVUL 0.2, bu seri için belirlenen 22 koşulun tamamını geçti. Karma görevde su bulma oranı T28’in %57,98’inden %63,14’e çıktı. Yeni sürümün işlem maliyeti daha yüksekti. T28 yedekte tutuldu.

## Öğrenci ne yapıyor?

Öğrenci iki musluktan birini açıyor. Yalnız açtığı musluktan su gelip gelmediğini öğreniyor. Dört işaretin 16 olası birleşimi için geçmiş sonuçları tutuyor. Eski bağlantılar, küçük sinir ağları ve QHM olay belleği ayrı tahminler üretiyor. Yakın geçmişte daha az hata yapan tahminlerin etkisi artıyor. Seçilen sürümde bir ara nöron, tahminlerin ayrıldığı yerde son bir düzeltme öğreniyor.

Dibekgöz’ün önceden hesaplanan sinyalleri ve T28’in eski ağı korundu. T37’nin bağlantı uyutma yolu, eğitimli alt ağların geri çağrılması, T80’in altı iç sinyali ve yeni işaretleri birleştirebilen hücreler birlikte sınandı. T80’de sabit olan iki iç bağlantının gücü artık deneyimle değişebiliyor.

## T81–T87 · Altı dersi sırayla öğrenmek

[T81](sonuclar/T81.json) sekiz başlangıçta T80 ile uyumu, yeniden yüklemeyi, sağ ve solun yer değiştirmesini, yalnız seçilen sonucun görülmesini ve öğrenmenin sürdüğünü denetledi. Sonraki her ders bir önceki kayıttan başladı.

| Tur | Ders | Öğrenci başına birikmiş karar | O derste su | Uyutma | Uyanma | Geri yüklenen alt ağ |
|---|---|---:|---:|---:|---:|---:|
| T82 | Karma | 2.048 | %63,00 | 2 | 0 | 0 |
| T83 | Eski kural geri geldi | 10.240 | %63,62 | 16 | 6 | 6 |
| T84 | Musluk iyileşti | 12.288 | %74,85 | 3 | 0 | 0 |
| T85 | İlişki tersine döndü | 20.480 | %63,99 | 9 | 12 | 4 |
| T86 | Üç işaret | 22.528 | %66,22 | 3 | 0 | 0 |
| T87 | Yeniden karma | 24.576 | %63,24 | 4 | 12 | 12 |

Su oranı sekiz öğrencinin ortalaması, son üç sütun sekiz öğrencinin toplam olay sayısıdır. Toplam 196.608 eğitim kararında 37 uyutma, 30 uyanma ve 22 alt ağ geri yüklemesi oldu. Alt ağlar 174.525 kez güncellendi. Bu olayların tek tek ne kadar kazandırdığını sayılarına bakarak çıkaramayız.

Ders kayıtları · [T82](sonuclar/T82.json) · [T83](sonuclar/T83.json) · [T84](sonuclar/T84.json) · [T85](sonuclar/T85.json) · [T86](sonuclar/T86.json) · [T87](sonuclar/T87.json)

## T88–T90 · Seçim ve yeni akışlarda doğrulama

[T88](sonuclar/T88.json) aynı T87 durumlarından beş aday ve üç karşılaştırma kolu çalıştırdı. Seçim puanı, su oranından ortalama karesel tahmin hatasının 0,12 katı çıkarılarak hesaplandı. Dört görevde en yüksek puanı 0,65185 ile ara nöronlu sürüm aldı.

[T89](sonuclar/T89.json) seçilen sürümü yeni akışlarda sınadı. Aşağıda gerçekleşen su oranları var. T80’in en yüksek puanlı kolunda öğrenci, o an en iyi gördüğü musluğu ek keşif yapmadan açıyor.

| Görev | T28 | T80 | T80 en yüksek puan | AVUL 0.2 |
|---|---:|---:|---:|---:|
| Karma | %57,98 | %62,55 | %62,86 | %63,14 |
| Eski beceri | %61,60 | %62,59 | %62,92 | %62,83 |
| Sabit ortam | %62,67 | %63,92 | %64,02 | %64,22 |
| İyileşen musluk | — | %73,88 | %74,69 | %74,23 |
| Üç işaret | — | %55,01 | %54,75 | %66,53 |
| Dönüşte ilk 128 | — | %61,87 | %62,55 | %63,18 |
| Dönüşte son 3.072 | — | %65,25 | %65,53 | %66,29 |
| Tersine dönüş | — | %63,24 | %63,44 | %64,13 |
| Kısa yanıltma | — | %60,24 | %60,54 | %61,24 |
| Yazı tura | — | %49,88 | %50,24 | %50,28 |

Tersine dönüş ve kısa yanıltma sekizer akış, diğer satırlar aynı sekiz öğrenciden ikişer akış içeriyor. Çizgi o karşılaştırmanın yapılmadığını gösteriyor. Geri dönüşün ilk 128 seçimi, son 3.072 seçimin içinde. Yazı tura ortamında %50’ye yaklaşmak bekleniyor.

- Karma görevde AVUL 0.2, T28’i 16 eşleşmenin tamamında geçti. T80’in en yüksek puanlı koluna karşı ortalama kazanç 0,28 puandı.
- Musluk sonradan iyileştiğinde AVUL 0.2 tüm görevde aynı rakibin 0,46 puan gerisinde kaldı. İzin verilen kayıp 1 puandı.
- Ek dersleri almamış aynı mimari karma görevde %62,85, üç işarette %66,94 su buldu. T28 ile farkın ne kadarının derslerden geldiği bu kıyasla kesinleşmiyor.
- [T90](sonuclar/T90.json) T87 sonundaki birikimi T88’in seçtiği ayarla sakladı. Sekiz öğrenci yeniden açılıp kesintisiz çalışma ile karşılaştırıldı. T89 sınama kopyalarının öğrendikleri ana kayıtlara yazılmadı.

**Kabulün kapsamı** · Her grupta karma görevde T28’i en az 1 puan ve en az 6 öğrencide geçmek, önceki becerileri korumak, güçlü rakibe karşı kayıp sınırlarına uymak, rastlantısal ortamda %50’ye yakın kalmak ve tahmin hatasını denetlemek gerekti. İşlem maliyeti bu karara girmedi. T80’deki 48 ve T90’daki 22 koşul farklıdır.

## Ek deney · Basit bir tablo yeterli mi?

Karardan sonra dört görevde sekizer yeni akış çalıştırıldı. Boş tablo ilk seçimden itibaren kendi sonuçlarını biriktirdi. Eski tablo T90 birikimiyle başladı. Sağdaki iki sütun birleşik modelde yalnız belirtilen tahminlerin son karardaki etkisini kapatıyor. Diğer yollar ve öğrenme devam ediyor.

| Görev | AVUL 0.2 | Eski tablo | Boş tablo | Tablo oyu kapalı | İki yeni ağın oyu kapalı |
|---|---:|---:|---:|---:|---:|
| Karma | %63,21 | %62,01 | %61,58 | %63,23 | %63,12 |
| İyileşen musluk | %74,25 | %67,52 | %64,91 | %74,05 | %74,27 |
| Üç işaret | %66,30 | %66,38 | %67,05 | %64,61 | %65,95 |
| Geri dönüş | %64,29 | %64,23 | %64,36 | %63,89 | %64,22 |

Üç işaret görevinde boş tablo sekiz öğrencinin tamamında birleşik modeli geçti. Yalnız 16 birleşimin tekrarlandığı bu ortam tabloya elverişli. Musluk iyileştiğinde ise boş tablo sekizinde de geride kaldı. Bütün görevlerde geçerli bir üstünlük gösterilemedi.

**İşlem hattı** · Yinelenen puan hesabını kaldırmak ve altı sinyalin hesabını sadeleştirmek, ayrı bir 8.192 kararlık ölçümde CPU süresini %22,31 azalttı. Buna rağmen T89 karma görevinde 2.048 kararın ortalama CPU süresi T80’de 0,659 saniye, AVUL 0.2’de 1,071 saniye oldu. Sonraki seri [T91–T100](../T91-T100/SONUC.md) hangi adımlarda bu işlemin atlanabileceğini araştırdı.

## Açık kaydı doğrulamak

Bu dizinde `python3 -B dogrula.py` çalıştırın. Python standart kitaplığıyla üç tablo, T88 aday seçimi ve T90’ın 22 koşulu yeniden hesaplanır. Bu işlem yayımlanan ölçümlerin tutarlılığını kontrol eder. Öğrencileri yeniden eğitmez.

Kayıtlarda `i` anonim başlangıç sırası, `group` akış grubu, `water` su oranı, `brier` tahmin hatası ve `cpu` işlemci saniyesidir. `early` ve `late` geri dönüşün ilk 128 ve son 3.072 kararını anlatır. `posthoc_memory` ile `posthoc_speed` kabul ölçütlerinin dışındaki ek deneylerdir.
