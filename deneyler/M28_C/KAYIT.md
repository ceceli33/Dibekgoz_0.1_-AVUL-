# Sürüm ve atıf kaydı

**Mustafa Akbaş · AkbasCore AI · AVUL M28-C · 2 Ocak 2027**

Araştırma fikri ve yönü Mustafa Akbaş'a aittir. Çalışmanın çıkış noktası, bir ressamın korumayı seçtiği parçaları ayırması ve kalanını bu parçalara göre yeniden kurmasıdır. Amaç değiştiğinde korunacak özelliklerin de değişebileceği düşüncesi, kontrollü bir nokta hareketi deneyiyle sınandı.

Kod, deney yürütme, dokümantasyon ve [30 uzman görevinin](kod/UZMANLAR.md) bir bölümünde yapay zekâ desteği kullanıldı. Kırmızı takım denetimi proje içinde yürütüldü. Bu kayıt bağımsız hakem incelemesi içermez.

## Araştırma izi

- [Ön kayıt](kod/KABUL.md) ve [sayım tanımları](kod/SAYIM.md) eğitimin öncesine aittir.
- [İlk kilit](kod/KILIT.sha256), [eğitim girdileri](kod/BASLANGIC.sha256), [eğitimi tamamlanan ağırlıklar ve tur özetleri](kod/DONDU.sha256) ile [sınav kodu kaydı](kod/SORU.sha256) korunmuştur.
- [Tekrar aracı](cpu.py) ağırlık ve sonuçları baştan üretir. [Dizi özetleri](sonuc/ham_ozet.json) içinde altı ham dosyanın her dizisinin veri türü, biçimi ve sıralı baytlarının SHA-256 değeri yer alır.
- [Dağıtım listesi](SHA256SUMS) paketteki dosyaları tanımlar. Çalıştırıcı, hızlı sayım, görsel, dağıtım belgeleri ve paketleme araştırma tamamlandıktan sonra eklendi.

Git kimliği ilgili sürümü belirlemeye, SHA-256 değerleri içeriğin bütünlüğünü sınamaya yarar. Yazarlık bilgisi proje beyanıdır.

## Önerilen atıf

Akbaş, Mustafa (2027). *AVUL M28-C · Seçici koruma ve kısmi yeniden inşa*. AkbasCore AI, 2 Ocak 2027. Araştırma yazılımı. Dibekgöz AVUL, deneyler/M28_C.

[Git kayıtları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/commits/main/deneyler/M28_C) · [CITATION.cff](CITATION.cff) · [BibTeX](ATIF.bib) · [Lisans](LICENSE.md)

İncelediğiniz kayıt kimliğini atfa ekleyin. Paketteki lisans depo kökündeki metinle aynıdır.
