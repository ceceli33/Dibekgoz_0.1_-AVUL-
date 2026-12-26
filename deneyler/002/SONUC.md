# AVUL 002 R1 · Ağ neyi sildi, neyi hatırladı?

26 Aralık 2026 · Mustafa Akbaş · [Proje](../../README.md) · [Özgün plan](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/8daef7e80235d6cf609111f724206e3cece2abbb/deneyler/002/README.md) · [Ölçümler](sonuc.json) · [Ek denetim](denetim.py)

**Ana sonuç.** Ağ, bir kaynağın etkilediği noktalar azaldığında bağlantılarını budadı ve yeniden çoğaldığında yeni bağlar kurdu. İlk ortama döndüğünde altı grup saklayabilen ağ, bir tur gözlemden sonra eski düzeni büyük ölçüde geri getirdi. En büyük kazanç değişimden hemen sonraki birkaç turdaydı. Ayrı bellek deneyinde 16 ilişkinin tamamını doğru hatırlamak, tek bir ilişkiyi doğru hatırlamaktan çok daha zordu.

**Kapsam.** Sabit 64 kaynak hücre, 11 karşılaştırma kolu, sekiz tarama ve sekiz yeni doğrulama başlangıcı. Her öğrenci altı evreyi kesintisiz yaşadı. Kaynak kimlikleri ortamlar arasında korunuyor. Son evre ilk küpün aynısı. Öğrenci olayın sonucunu tahmin ettikten sonra eksik ve gürültülü bir gözlem alıyor. Temiz hedefler değerlendirmede kullanılıyor. “İhtiyaç” burada bir kaynağın hangi noktaları etkileyeceğini doğru tahmin etmektir. Kurallar ve kapasite sınırları araştırmacı tarafından verildi.

## 1 · Bağlantıların daralması ve yeniden büyümesi

![Gerekli, etkin ve budamasız bağ sayıları](../../belgeler/002_baglar.svg)

Aşağıdaki tablo, tek bağları yedekte tutan **uyarla** kolunu gösterir. Her evrenin son dört turu kullanıldı. Her turda 64 kaynak birer kez etkinleşir. Hedef sayısı o dünyada bulunması gereken yönlü bağların toplamıdır. F1 hem yanlış açılan hem eksik kalan bağları hesaba katar. 1 tam eşleşmedir.

| Evre | Hedef | Etkin bağ | F1 | Budamasız bağ | Budamasız F1 |
|---|---:|---:|---:|---:|---:|
| İlk küp | 384 | 383,84 | 0,9998 | 384,12 | 0,9998 |
| Aynı küp, artan gürültü | 384 | 393,13 | 0,9723 | 448,34 | 0,9228 |
| Tek eksen | 128 | 128,56 | 0,9966 | 459,50 | 0,4358 |
| Düzlem | 384 | 384,38 | 0,9985 | 742,19 | 0,6820 |
| Uzak hedefler | 256 | 258,00 | 0,9949 | 953,13 | 0,4235 |
| İlk küpe dönüş | 384 | 384,59 | 0,9967 | 953,88 | 0,5741 |

İlk küpten tek eksene geçişte **%66,51 küçülme**, ardından düzlemde **2,99 kat büyüme** görüldü. Dar evrede başlangıç başına ortalama 275 bağ kaldırıldı ve 8,88 bağ eklendi. Düzlem evresinde 134,88 bağ kaldırıldı ve 390,38 bağ eklendi. Ağ geri döndüğünde benzer sayıda çıkışa sahip olsa da arada bağlantıların içeriği değişti. Aynı sayıda rastgele bağ kullanan kontrol altı evrenin son pencerelerinde ortalama 91,34 F1 puanı geride kaldı.

Gürültüde gerçek hedef sayısı değişmediği halde yaklaşık dokuz fazla etkin bağ oluştu. Ağ gürültüye tümüyle dayanıklı değil. İlk kez gördüğü düzlemde ilk beş turda basit kuralın F1 değeri 0,6642, altı gruplu belleğin 0,4496 oldu. Yeni bir ortamı öğrenmek ile tanıdık bir ortama dönmek ayrı beceriler.

## 2 · İlk ortama dönüş

![Geri dönüşte ilk beş turdaki F1 karşılaştırması](../../belgeler/002_donus.svg)

**İlk turda** altı gruplu ağın F1 değeri 0,0770 idi. Her kaynaktan birer gürültülü sonuç gördükten sonra **ikinci turda 0,9941** oldu. İkinci turda basit kural 0,1117, tek bağ belleği 0,1226, pasif arşiv 0,0790 aldı. Basit kural üçüncü turda 0,9065’e yetişti.

| Yöntem | İlk 5 tur F1 | Son 4 tur F1 | Dönüş sonunda yedek adres girişi |
|---|---:|---:|---:|
| Altı grup · birlik | **0,8367** | 0,9982 | 1.337,56 |
| Son üç gözlemde çoğunluk · basit | 0,6518 | 0,9853 | 0 |
| Tek tek geri açma · uyarla | 0,5948 | 0,9967 | 553,00 |
| Üç grup · uc | 0,4490 | 0,9982 | 1.013,78 |
| Sakla, okuma · pasif | 0,4487 | 0,9982 | 1.346,56 |
| Bağı tamamen sil · sil | 0,4487 | 0,9982 | 0 |

Altı gruplu bellek basit kuralı doğrulamadaki sekiz eşleşmenin tamamında geçti. Fark **+18,49 F1 puanı** oldu (tek tek başlangıçlarda +18,02 ile +18,88 arası). Aynı kıyas taramada +18,55 puandı. Tek tek geri çağırma ise silmeye göre +14,61 puan sağlarken basit kuralın 5,70 puan gerisinde kaldı. Hazır küp tam olarak ilk dünyayı bildiği için dönüşte F1 = 1 aldı. Düzleme geçtiğinde aynı sabit küpün son F1 değeri 0,25’ti.

İlk beş tur puanı her başlangıçta beş turun isabet ve hata sayıları birleştirilerek hesaplanır. Sonra sekiz başlangıcın ortalaması alınır. Grafikteki ayrı tur puanlarının aritmetik ortalaması farklı olabilir. Bir F1 puanı, 0–1 ölçeğinde 0,01 farktır.

### Ek denetim · Eksik bilgi gerçekten tamamlandı mı?

Özgün kayıtlar, dönüş boyunca geri açılan **2.871 yönlü bağın 2.868’inin** doğru olduğunu gösterdi. Her geri çağırma birden çok bağ açabilir. Bu sayı 2.871 ayrı anı anlamına gelmez.

Aynı olayları açık kodla yeniden üreterek orijinal kayıtta ayrı sayılmayan ayrıntıları inceledik. Altı gruplu ağ dönüşte 513 grup çağrısı yaptı. O anki gözlemde bulunmayan 228 bağı yeniden açtı. **226’sı doğru, 2’si yanlıştı.** Bu oran yalnız geri açılan görünmez bağlar içindir. Tüm eksik bağların ne kadarının bulunduğunu ölçmez.

| Kaynak başına grup sınırı | Dönüşten önce ilk küpün tam grubunu saklayan kaynak | İlk 5 tur F1 |
|---|---:|---:|
| 3 | 0 / 512 | 0,4490 |
| 4 · ek deneme | 301 / 512 | 0,7882 |
| 5 · ek deneme | 474 / 512 | 0,8320 |
| 6 | 510 / 512 | 0,8367 |
| 6 · pasif arşiv | 510 / 512 | 0,4487 |

Burada 512, sekiz başlangıç × 64 kaynaktır. Pasif arşivde de eski bağlantılar duruyordu. Onları tekrar kullanabilmek belirleyici oldu. Dört ve beş yuva ilk plana dahil değildi. Beş yuva bu akışta altıya yaklaştı. En iyi boyutun beş ya da altı olduğu sonucuna varılamaz. Daha uzun ayrılıklar, benzer fakat değişmiş ortamlar ve yanlış anı çağırma riski sınanmalı.

## 3 · Çok boyutlu bellek

Bu bağımsız panelde 64 olası değerden biri, bilinen bir konum işaretiyle bağlandı. Birkaç ilişki aynı ikili vektöre yazıldı. Sorguda 64 aday arasından en yakın değer seçildi. Bu vektörler yukarıdaki grup belleğinde kullanılmadı.

![Tek ilişki ve eksiksiz paket doğruluğu](../../belgeler/002_boyut.svg)

| Boyut | Paket | 4 ilişkide tek sorgu | 8 ilişkide tek sorgu | 16 ilişkide tek sorgu | 16’sı da doğru paket |
|---|---:|---:|---:|---:|---:|
| 32 | 4 B | %42,87 | %23,71 | %13,15 | 0 / 512 |
| 100 | 13 B | %91,06 | %64,89 | %37,21 | 0 / 512 |
| 200 | 25 B | %99,85 | %93,36 | %65,94 | 0 / 512 |
| 512 | 64 B | %100 | %100 | %97,00 | 316 / 512 · %61,72 |
| 1.024 | 128 B | %100 | %100 | %99,95 | 508 / 512 · %99,22 |

Tek ilişki yükünde bütün boyutlar 512/512 doğru verdi. 16 ilişkide 512 boyut 8.192 soruda 246 hata, 1.024 boyut dört hata yaptı. Aynı paketteki sorular bağımsız değildir. Eksiksiz paket sayısı, aynı tohumlarla yeniden hesaplanan ek ölçüdür. Her boyut farklı rastgele örnekler kullanır. Doğrulamada görülen %100 genelleme garantisi vermez.

**Depolama açısından** sabit sıradaki 16 değeri doğrudan indekslerle saklamak 16 × 6 bit = 12 bayt tutar ve bu görevde kayıpsızdır. 1.024 boyutlu gösterim 128 bayt ve tüm paketlere ortak 160 KiB rol/değer dizisi kullanır. Paket boyutlarına bu ortak diziler ve geçici bellek dahil değildir. Kapasite arttıkça aynı vektörde ilişkilerin birbirine karışması azaldı. Telefon üzerinde bellek tasarrufu, büyük model sıkıştırması veya öğrenilmiş boyut seçimi gösterilmedi.

## 4 · Maliyet ve önceden belirlenen kararlar

Aktif bağların tur boyunca kaç kez kullanıldığı toplandığında uyarla, budamasız yükün %50,12’sinde kaldı. **%49,88 daha az etkin bağ kullanımı** süre veya elektrik tüketiminde aynı düşüş demek değildir. Budamasız kaynakta 63, diğer öğrenen kollarda sekiz etkin bağa kadar izin verildi. Maliyet farkı hem silme kuralını hem kapasite sınırını içerir.

| Altı evre toplamı | Ortalama süre | Medyan süre |
|---|---:|---:|
| Budamasız | 153,63 ms | 113,79 ms |
| Tek bağ belleği | 148,54 ms | 128,77 ms |
| Basit kural | 189,35 ms | 161,39 ms |
| Altı grup | 197,29 ms | 169,24 ms |

Süre tahmini, öğrenmeyi ve denetimi içerir. Aynı koşulda ortalama ile medyanın sıralaması değiştiği için budamaya hız üstünlüğü vermiyoruz. Yedek adresler aynı hedefi birden çok grupta sayabilir. Son gözlemler, sayaçlar ve Python nesneleri bu sayıya dahil değildir. Sıfır yedek adres sıfır RAM anlamına gelmez. Joule ölçülmedi.

| Önceden belirlenen sınama | Tarama | Doğrulama |
|---|---|---|
| Daralma, yeniden büyüme ve her evrede son F1 ≥ 0,85 | Geçti | Geçti |
| Eş bağ sayılı rastgele kola karşı ≥ 15 puan | +91,53 | +91,34 · 8/8 |
| Budama, yük ≤ %80 ve son F1 kaybı ≤ 2 puan | Geçti | Geçti |
| Tek bağ belleği − silme ≥ 5 puan | +14,56 | +14,61 · 8/8 |
| Tek bağ belleği − basit ≥ 3 puan | −5,61 | **−5,70 · 0/8, geçmedi** |
| Grup belleği − basit ≥ 3 puan, gürültüde silmeye göre kayıp ≤ 2 puan | +18,55 | +18,49 · 8/8, gürültü farkı 0 |

Sekiz eşleştirilmiş doğrulama başlangıcı pilot kanıtıdır. Aynı ilk ortamın birebir geri geldiği tek bir evre sırası kullanıldı. Bu bulgular insan belleğine veya genel zekâya doğrudan genellenemez.

## 5 · Bağımsız denetim ve sonraki soru

[Özgün kod](avul002.py) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/002/AVUL_002.ipynb) · [Sonuç özeti](sonuc.json) · [Ek ölçümler](ek_olcumler.json)

Colab NumPy 2.4.6 ile çalıştı. 16 başlangıç × 11 kol × 6 evrede toplam 21.098 tur satırındaki süre dışı sayaçlar ve 320 boyut-yük ölçümü yerel NumPy 2.3.5 tekrarında eşleşti. Özet ham kayıttan yeniden hesaplandı. Özgün kod ve defter değiştirilmedi. Yayımlanan süreler Colab ölçümleridir. Özel dosyalar ve koşu kimlikleri dışarıda bırakıldı.

Bu dizinde `python3 -m unittest -v` ve ardından `python3 denetim.py` çalıştır. İlk komut altı yazılım denetimini, ikinci komut süre dışındaki sonuçları ve ek hesapları doğrular. [Plan](README.md) ile birlikte oku. Ek ölçümlerde tam paket satırları boyut, ilişki sayısı, hatasız paket ve toplam paket biçimindedir.

**Sıradaki soru.** Eski ortamın yalnız bir parçası değişmişse öğrenci hâlâ geçerli bağları geri getirip yanlış bağları reddedebilir mi? Aynı kayıt bütçesinde grup belleğini basit bir adres listesiyle karşılaştırmak, eksik bilgi tamamlama ile eski hatayı tekrar etme arasındaki sınırı gösterebilir.
