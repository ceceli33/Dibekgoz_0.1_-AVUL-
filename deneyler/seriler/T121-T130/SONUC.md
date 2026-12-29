# T121–T130 · Ağ kendi anısını ne zaman değiştirmeli?

29 Aralık 2026 · AVUL × Bağlarca · CPU

**T130’da etkin sorgulama beş ortamın ikisinde hedefi karşıladı.** Ödüllerin tümü tersine döndüğünde tanıdık üç örnekle yönü anlayabildi. Aynı yanlış hem anlık hem gecikmeli sonuçtan geldiğinde 800 sağlam kaydın 788’ini bozdu. Yeni sesleri tanıma ve sınırlı görsel erişim hedefleri de açık kaldı. T90 kabulü korunuyor.

[Deney planı](PLAN.md) · [Toplu sonuçlar](sonuclar/) · [Denetim](dogrula.py) · [Önceki seri](../T111-T120/SONUC.md) · [Sonraki seri](../T131-T140/SONUC.md)

<a id="t121"></a>
## T121 · Önceki sonuç değişti mi?

[Ön kontrol](sonuclar/T121.json) T120’nin 4.000 kararını ve üç açık sorusunu doğruladı. Yeni seri görsel erişimi, yeni örnekleri tanımayı ve ortak hatalı geri bildirime karşı korumayı ayrı sınadı. Her alt deneyin paydası farklı.

<a id="t122"></a>
## T122 · Aynı rapor ikinci bir oy olabilir mi?

[Beş işaretin 243 dizisinde](sonuclar/T122.json) üç olumlu oy gelirse yeni aday kalıcılaştı. Üç olumsuz veya belirsiz yanıtla geçici aday kapandı. [Bellek kodu](kod/koru.py) aynı olayın zıt yöndeki 720 tekrarını reddetti. Gerçek değişim ile sistemli yanıltmanın aynı sonuçları ürettiği 128 eşli örnekte iki dünyanın son kayıtları aynı kaldı.

<a id="t123"></a>
## T123 · Geri dönüş ve olay sırası

[On bağın kaydı](sonuclar/T123.json) sıralı sayaç ile 810 bayt, rastgele kimlik filtresiyle 1.010 bayt tuttu. İki yöntem de 50 ara kaydı açtı ve 10 eski cevabı geri getirdi. Uzun akışta sıralı yöntem 1.024 değişimin hepsini tamamladı. Filtre dolduğunda toplam 23 değişimde kaldı.

<a id="t124"></a>
## T124 · Beş denemenin sınırı

[6.400 sentetik kayıt](sonuclar/T124.json) beş koşula ayrıldı. Her koşulda 640 sağlam kayıt ve 640 gerçek değişim vardı. Bağımsız %15 işaret hatasında ilk raporla karar vermek 109 sağlam kaydı bozdu. Üç onay aramak bu sayıyı 20’ye indirdi ve 625 değişimi öğrendi. Hatalar ortak olduğunda 80, her öneri onaylandığında 640 sağlam kayıt bozuldu.

Bu alt deneyde öğrenme eşiği %90, ortak planda %70 idi. İki eşikte de koruma koşuluyla birlikte aynı üç ortam geçti. [Ek 64 turda](kod/birikim.py) reddedilen öneri her seferinde yeniden açılınca başlangıçta sağlam 1.024 kaydın 838’i en az bir kez bozuldu.

<a id="t125"></a>
## T125 · Bir görüntü iki karara yardım edebilir mi?

Aynı ses iki kez sunuldu. Bir kez doğru görüntüyle, bir kez de yanlış görüntüyle eşleşti. İlk olağan akışta 3.072 olay için 768 görüntü hakkı vardı. Doğru eski isabetlerden yanlış çift kabullerini çıkarınca gereken fark 417 idi. Tek olayı düzelten kusursuz gözlemin beklenen üst sınırı 384 oldu. İkinci karşılaşmanın ters bilgi taşıdığını bilen ideal yöntem için bu sınır 678,5’e çıktı. [Bu hesap](sonuclar/T125.json) rastgele çift yönleri üzerindeki beklentiyi verir. Tek bir koşudaki isabeti önceden belirlemez.

<a id="t126"></a>
## T126 · Tekrarlı ses gerçekten işe yarıyor mu?

[3.458 baytlık ek bellekte](kod/bakis.py) her sesin kısa izi ve önceki görüntünün sonucu saklandı. İlk olağan akışta 765 görüntü okunarak 934 eski isabet ve 422 yanlış kabul elde edildi. Fark 512 oldu. [Tekrarlı yöntem](sonuclar/T126.json) ana akışların 12/15’ini ve ayrılmış akışların 9/10’unu geçti. Sesi bağımsız yeniden ölçünce ya da iki sunum aynı tür eş taşıyınca sonuçlar 0/6 ve 0/4 oldu. Bu bulgu deneydeki zıt çift düzenine bağlı.

<a id="t127"></a>
## T127 · Yeni konuşmacı

[Altı kişi sırayla eğitimin dışında tutuldu](sonuclar/T127.json). Enerji yöntemi 480 sesin 294’ünü, öğrenilmiş yöntem 325’ini doğru sınıflandırdı. Her kişi için istenen %70 eşiğine yalnız üç kişi ulaştı.

<a id="t128"></a>
## T128 · Aynı rakamın yeni çizimi

[El yazısında](sonuclar/T128.json) parlaklık yöntemi 534/640, biçim yöntemi 521/640 doğru verdi. On alternatif internet simgesinde aynı sırayla 1/10 ve 10/10 doğru elde edildi. İki farklı simge eski biçim koduyla çakıştı. [Ayrı içerik kontrolü](kod/genelle.py) onları eski kayıt olarak kabul etmedi. Yeni sınıf örneğini tanımak ile birebir aynı girdiyi bulmak ayrı ölçüldü.

<a id="t129"></a>
## T129 · Ağ hangi soruyu soracak?

[Sekiz geliştirme başlangıcında](sonuclar/T129.json) ağ, her bağlamda iki eylemden hangisinin sonuç verdiğini öğrendi. [Sorgulayıcı](kod/sorgu.py) kalan adayları en dengeli ayıran bağlamı seçti. Üç tanıdık başvuru örneği, en çok dört arama ve en çok beş doğrulama sorgusu kullanıldı. Eylem beklentilerini ağ öğrendi. Soru seçimi ve durma kuralını araştırmacı belirledi. Her olay aynı başlangıç kopyasından yürütüldü.

<a id="t130"></a>
## T130 · Yeni başlangıçlarda denetim

[16 ayrılmış başlangıcın](sonuclar/T130.json) her birinde 100 olay ve sekiz karar yöntemi beş koşulda karşılaştırıldı. Her satır aynı 800 sağlam ve 800 değişmiş anlamı içeriyor.

| Etkin yöntem | Fark edilen değişim | Düzelen | Bozulan sağlam | Kalan hata |
|---|---:|---:|---:|---:|
| Temiz | 800 | 792 | 0 | 8 |
| %10 bağımsız hata | 771 | 522 | 1 | 279 |
| Ters ödül | 800 | 792 | 0 | 8 |
| Hedefte yanıltma | 0 | 0 | 0 | 800 |
| Ortak yanıltma | 0 | 0 | 788 | 1.588 |

Kalan hata, 800’den düzeltilen sayısı çıkarılıp bozulanlar eklenerek hesaplandı. Başka bir yanlış cevaba geçmek düzeltme sayılmadı. Hedefte yanıltmada gecikmeli kontrol sağlamları korudu ancak arama aşamasında elenen gerçek değişimleri geri getiremedi. Yeni anlama geçiş ile ortak hatanın özdeş görüldüğü 160 çiftin 158’inde değişim, ikisinde eski yanıt seçildi.

[Sonradan yapılan ağırlıklı denemede](kod/ek.py) başka 16 başlangıç kullanıldı. %10 hatada 800 değişimden 527 yerine 662’si düzeldi. Gecikmeli sorgu sayısı 3.466’dan 13.698’e çıktı. [Yavaş yazmada](kod/yavas.py) aynı anda tek oy saymak ve altı destek beklemek, bağımsız hatada 80 sağlam kaydın tamamını korudu. Hata dört tur sürdüğünde 18 kayıt bozuldu. Bu ek çalışmalar ana sonucu değiştirmedi.

## Tekrar

Bu seri dizininde ilk komut yalnız standart Python ile on toplu ölçümün tutarlılığını denetler. Diğer komutlar ayrı bir geçici dizinde deneyleri yeniden üretir. Python 3.12 ve [paket sürümleri](kod/requirements.txt) ile sınandı.

```sh
python3 -B -S dogrula.py
```

[Önceki serinin veri açıklamasını](../T111-T120/SONUC.md) izleyin. T119 galerisi önceki serinin kod dizininde yerel olarak oluşturulur. T127 ve T128 aynı açık FSDD, el yazısı ve Noto kaynaklarını kullanır. [Ayrı karar denetçisi](kod/capraz.py) hem T129 hem T130 için toplam 96.000 kararı yeniden hesaplar.

```sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export AVUL130_OUT="$(mktemp -d)"
python3 -m pip install -r kod/requirements.txt
(cd ../T111-T120 && python3 -B kod/ornek_uret.py)
python3 -B kod/koru.py > "$AVUL130_OUT/koru.json"
python3 -B kod/birikim.py > "$AVUL130_OUT/birikim.json"
python3 -B kod/genelle.py
python3 -B kod/deney.py 129
python3 -B kod/deney.py 130
python3 -B kod/capraz.py
python3 -B kod/ek.py
python3 -B kod/yavas.py
python3 -B kod/topla.py "$AVUL130_OUT" --algila
```

T125 ve T126’nın tam tekrarı için [T101–T110 serisindeki](../T101-T110/SONUC.md) komutlarla yerel öğrencileri yeniden üretin. Aynı oturumda AVUL_T90 ve AVUL_T110 dizinleri tanımlı olmalı. Depoda öğrenci ağırlığı, duyusal kayıt ve olay günlüğü bulunmaz.

```sh
python3 -I -B kod/bakis.py "$AVUL_T110" > "$AVUL130_OUT/bakis.json"
python3 -B kod/topla.py "$AVUL130_OUT" --algila --bakis
```
