# Hangi bağ doğru cevaba yardım ediyor?

S03 REV2’nin dört donmuş ağında yapılan ek CPU ölçümü. Ağ güncellenmedi. Ana deneyin puanları değişmedi. Özgün 9.860 ilk cevap yeniden üretildi. İzleyen ölçümler keşif amaçlıdır.

## Okumayı kesme

| Yönlü belleğe erişim | Görülen 512 tanım × 4 | Yeni 1.185 tanım × 4 |
|---|---:|---:|
| İki yol açık | 1.567 (%76,51) | 51 (%1,08) |
| Yalnız merkez | 1.423 (%69,48) | 43 (%0,91) |
| Yalnız komşu bölgeler | 710 (%34,67) | 17 (%0,36) |
| İki yol kapalı | 88 (%4,30) | 5 (%0,11) |

Bu müdahaleler yönlü bağ belleğinin hangi yoldan okunabildiğini değiştirir. Diğer bölge mesajları devam eder. Tüm komşu mesajlarını kesen ayrı müdahale yeni tanımda 52 doğru verdi. Her iki okuma yolunu kapatmanın etkisi, başka bir mimariyi baştan eğitmenin sonucunu vermez.

## Eşleşmeyi değiştirme

Aynı yönde ve aynı uzaklıktaki bağları adres, anahtar ve değer birlikte kalacak biçimde döndürünce 6.788 ilk cevap değişmedi. Yalnız değerler kaydırılınca tanıdık tanımlarda isabet %61,91’e düştü. Bu sonuç kelime eşleşmelerinin hatırlamada payı olduğunu gösteriyor.

## İlgili bağı çeldiriciden ayırma

76 tam kapsamlı grupta 3.420 farklı metin üretildi. Aynı iki kelimeyi değiştirip üç sandığın her birini sorduk. İki soruda doğru nesne değişti, birinde aynı kaldı. Yüzdeler ilk cevabın **değişme oranıdır**. Doğru ilk cevap çıkmadı.

| Bağ | Soruyla ilgili | İlgisiz | Fark, yüzde puan | %95 aralık |
|---|---:|---:|---:|---:|
| Sandık ve sepet | %15,73 | %15,02 | +0,71 | −0,57 ile +1,96 |
| Sepet ve nesne | %21,25 | %20,65 | +0,60 | −0,64 ile +1,81 |

Grup içindeki bütün örnekler ve başlangıçlar birlikte tutuldu. Aralıklar 76 gruptan 10.000 tekrar örneklenerek hesaplandı. Sorunun gerektirdiği bağı seçtiğine dair güvenilir kanıt bulunamadı. Anahtar ve metin şablonu, değişiklikleri hazırlayan ölçüm düzeninde kullanıldı. Öğrenciye sadece girdi kimlikleri ve uzunluk gitti.

## Kaynak ve tekrar

[Okuma ölçümleri](olcum.json) · [Eşleşme ölçümleri](bag.json) · [Soru seçiciliği](ilgi.json)

Kendi tam S03 REV2 koşunuzla çalıştırın. Denetim dört özgün tohumu, aday sayısını, kapsamı ve kaynak kod özetlerini denetler. Veri bölmesi farklıysa aynı sayıların çıkması beklenmez. Özel kayıtlar bu depoda bulunmaz. Aşağıdaki komutları S03_REV2 dizininde çalıştırın. ZIP, tekrar kılavuzundaki paketleyiciyle üretilir.

```bash
python tani/donmus_tani.py KOSU_DIZINI cikis/Avul_S03_REV2.zip > tekrar_okuma.json
python tani/bag_tani.py KOSU_DIZINI cikis/Avul_S03_REV2.zip > tekrar_bag.json
python tani/ilgi_tani.py KOSU_DIZINI cikis/Avul_S03_REV2.zip > tekrar_ilgi.json
```
