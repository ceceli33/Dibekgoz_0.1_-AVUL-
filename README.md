# Dibekgöz 0.1 · AVUL

![AVUL ağı. Turkuaz girişler dört yönü, turuncu hücre karar merkezini gösterir.](belgeler/ag.svg)

**Bir makine, herhangi bir sözcük öğrenmeden önce neye ihtiyacı olduğunu ve hangi davranışın buna iyi geldiğini öğrenebilir mi?**

AVUL, Mustafa Akbaş’ın sıfırdan geliştirdiği bir araştırma projesidir. Uzun vadeli hedef, yaşadıklarını hatırlayan ve bunlar üzerine Türkçe konuşabilen küçük bir sistem yetiştirmek. İlk sürüm yalnızca görür, bir iz tutar ve seçim yapar. Transformer, Qwen, hazır ağırlık, metin verisi veya GPU kullanmaz.

[**Colab’da ilk dersi aç**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/000/AVUL_000.ipynb) · [Deney raporu](deneyler/000/SONUC.md) · [Ön araştırma ve mimari](belgeler/ARASTIRMA.md) · [Kaynak kodu](deneyler/000/avul.py)

## Güncel çalışma · Ders 001

[**Seçici hafızayı Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/001/AVUL_001.ipynb) · [Deney planı ve 3B araştırması](deneyler/001/README.md)

Suyun yeri gerçekten değişti mi, yoksa gördüğüm ikinci görüntü yanıltıcı mı? 001, önce bu kararı sonra farklı ağlarda yerel yayılımı sınar. Tam Colab sonucu bekleniyor.

## İlk ders · Bir kez gör, iki farklı karar ver

Ajan dört yöndeki nesneleri kısa bir an görür. Keşif sırasında rastgele bir yöne uzanır ve yalnızca o seçimin bedeninde yaptığı değişimi hisseder. Nesnelerin adlarını ya da doğru yönü kimse söylemez. Sınavda görüntü kapandıktan sonra önce açlık, sonra aynı görüntü iziyle susuzluk sinyali verilir.

**Kendin dene.** Defterde sahne numarasını 7, keşif sayısını 96 olarak seç. İlk çalıştırmada ajan açken güneye, susamışken batıya yöneldi. Belleği sil ve aynı sahneye yeniden bak. Ardından keşif sayısını 0'dan 768'e çıkar.

| Deneme sayısı | 0 | 24 | 96 | 288 | 768 |
|---|---:|---:|---:|---:|---:|
| Doğru yön | %25,00 | %57,49 | %87,52 | %97,98 | %99,46 |

26 Aralık 2026 · Ders 000 · 8 bağımsız başlangıç, 3.072 sınav sahnesi ve 6.144 eşleştirilmiş karar. Aynı sahnede **iki ihtiyacı da** doğru karşılayan sahne sayısı 3.039. Görüntü izi silinince doğruluk %25’e, ihtiyaçlar eşitlenince %49,89’a indi.

## Küpler bize ne kazandırdı?

Üç eksende 27 hücre, birbirine 54 komşuluk bağıyla bağlı. Dört girişten merkeze ulaşabilecek yolları hesaplamak yeterli. Devre dışı kalan hücrelerin matris çarpımlarını atlıyoruz. Seçimi bu aşamada kod yapıyor. Ajan yalnızca eylemlerin bedensel etkisini tahmin etmeyi öğreniyor.

| Aynı sınav | Doğru karar | Hücre güncellemesi / sahne | Süre / karar |
|---|---:|---:|---:|
| Tüm küp | %99,46 | 108,00 | 72,84 µs |
| Girdiye göre seçilen yollar | %99,46 | 39,52 | 48,16 µs |
| Önceden belirlenen yollar | %99,46 | 45,00 | 42,62 µs |
| Küpsüz doğrusal model | %100,00 | 0 | 6,52 µs |

**Kararımız.** Gereksiz hesapları atlamak işe yaradı. Ancak sabit yollar daha hızlıydı. En iyi sonuç bu basit dünyada küpsüz modelden geldi. Üç boyutun üstünlüğü açık bir araştırma sorusu. Süreler tek CPU ortamında ölçüldü. Elektrik tüketimi ölçülmedi. [Altı karşılaştırma, bellek bedeli ve sınırlar](deneyler/000/SONUC.md)

## Gelişim günlüğü

| Ders | Öğrencinin karşılaştığı ihtiyaç | Durum |
|---|---|---|
| 000 · İlk seçim | Gördüğüm şey, şu anki ihtiyacıma iyi gelir mi? | [CPU pilotu tamamlandı](deneyler/000/sonuc.json) |
| 001 · Araya giren olay | Son gördüğüm şey, önceki yararlı bilgiyi siliyor mu? | [Koşuya hazır](deneyler/001/README.md) |
| Sonraki dersler | Yanlış beklentiyi düzeltmek, eski beceriyi korumak ve gerekirse yeni yol açmak | Araştırma hedefi |
| İlk sözcükler | Bildiğim bir nesneyi başkasından nasıl isterim? | Uzun vadeli hedef |

Bir sonraki dersin gerekçesi öğrencinin yaptığı hatadan çıkacak. İleride aynı bireyin gelişimini izlemek istiyoruz. Bu ilk deney her çalıştırmada yeni öğrenciler başlatır.

## Bilgisayarda çalıştır

Python 3.10 veya üzeri ve NumPy yeterli. Aşağıdaki komutları deponun ana klasöründe çalıştır. Birinci komut yalnızca NumPy eksikse gerekir.

```bash
python3 -m pip install numpy
cd deneyler/000
python3 -m unittest -v
python3 avul.py --quick
python3 avul.py --out kendi_kosum.json
```

Son komut sekiz başlangıcı çalıştırır ve yeni dosyaya yazar. Mevcut bir dosyanın üzerine yazmaz. [Colab defteri](deneyler/000/AVUL_000.ipynb) çizim için Matplotlib de kullanır. Hesap anahtarı ve Drive bağlantısı gerekmez.

## İki araştırma kolu

[Dibekgöz](https://github.com/ceceli33/Dibekgoz) bize ihtiyacın hangi davranışı değiştirdiğini, [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ise bir bağlantının gerçekten gerekli olup olmadığını nasıl sınayacağımızı öğretti. AVUL bu deneylerden soruları devralıyor. Kendi dünyasını, ağını ve deney kayıtlarını ayrı tutuyor.
