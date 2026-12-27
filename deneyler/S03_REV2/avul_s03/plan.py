"""AVUL S03 · Sonuçlara bakmadan kilitlenen plan. karar.json bu sözlükten üretilir.

Bu dosya eğitimden önce özetlenir ve BASLADI.json içine yazılır. Değişirse
run_id değişir; eski koşularla karışmaz.
"""
import copy
import hashlib
import json

SURUM = "AVUL_S03_REV2"
TOHUMLAR = [104729, 104743, 104759, 104773]     # S02 ile aynı
EGITIM = dict(tur_sayisi=8, grup=128, lr=0.002, lr_E=0.018, lam_bosluk=0.5, lam_tur=0.01, lam_denge=0.01)
VERI = dict(havuz=4096, uz_alt=3, uz_ust=24, bolme="sha256(sözcük dizisi)[:4] mod 10: 0-1 sınav, 2 geliştirme, 3-9 eğitim",
            kaynak="https://kaikki.org/trwiktionary/raw-wiktextract-data.jsonl.gz",
            kaynak_sha256="853023b51d546005fa23ea2d09d28aa6eede4d6e6fca8452734a3ac546faa26f")

S03 = dict(mimari="S03", d=96, h=48, hq=16, R=27, topoloji="uc_b", bag=True, iletisim=True, geri_besleme=True,
           merkez="ogrenen", K=4, k_oku=2, k_adres=2, durma=True, topo_tohum=7919, pencere=1, bag_uzaklik=3)


def _k(**k):
    c = dict(S03)
    c.update(k)
    return c


# ad: (ayar, sözcük kipi, başlangıç, eğitim kuralı, tohum sayısı, panel)
KOLLAR = {
    # Birincil panel
    "S03_ANA": (_k(), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_OZET": (_k(bag=False, pencere=3), "kok_ek", "A", "s03", 4, "birincil"),   # Aday 1: geniş pencere, bağsız
    "S02_YENIDEN": (dict(mimari="S02", d=96), "kok", "A", "s02", 4, "birincil"),
    "HAVUZ": (dict(_k(), mimari="HAVUZ"), "kok_ek", "A", "s03", 4, "birincil"),
    "DUZ": (dict(_k(), mimari="DUZ"), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_YILDIZ": (_k(topoloji="yildiz"), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_ILETISIMSIZ": (_k(topoloji="yildiz", merkez="havuz", geri_besleme=False, K=1, durma=False), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_MERKEZSIZ": (_k(merkez="yok"), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_IKI_B": (_k(topoloji="iki_b"), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_RASTGELE_CIZGE": (_k(topoloji="rastgele"), "kok_ek", "A", "s03", 4, "birincil"),
    "S03_SABIT_KAPI": (_k(merkez="sabit"), "kok_ek", "A", "s03", 4, "birincil"),
    # İkincil sıra (zaman kalırsa, sırayla)
    "S03_KOMSU": (_k(geri_besleme=False), "kok_ek", "A", "s03", 4, "ikincil"),
    "S03_ANA_B": (_k(), "kok_ek", "B", "s03", 4, "ikincil"),
    "S03_ANA_C": (_k(), "kok_ek", "C", "s03", 4, "ikincil"),
    "S03_KOK": (_k(), "kok", "A", "s03", 4, "ikincil"),
    "S03_ESKOPYA": (_k(), "kok_ek", "A", "s03_eskopya", 4, "ikincil"),
    "S02_YENIDEN_B": (dict(mimari="S02", d=96), "kok", "B", "s02", 4, "ikincil"),
    "S03_RASTGELE_ETIKET": (_k(), "kok_ek", "A", "s03_rastgele_etiket", 1, "ikincil"),
}
BASIT_RAKIPLER = ["DUZ", "HAVUZ", "S02_YENIDEN"]   # eşitlikte bu sıra

KARAR = dict(
    ana_olcu="Yeni iki bağlantılı dünyalarda (D2, sınav sözcükleri) üç dünyanın üçünde de ilk cevabı doğru grup oranı. Salt sözlük kolu.",
    ana_kiyas="S03_ANA − geliştirme bölümünde seçilen en güçlü basit rakip; eşleştirilmiş, gruplar birlikte yeniden örneklenir (10.000).",
    rakip_secimi="Geliştirme D2 grup oranı (tohum ortalaması) en yüksek basit rakip; eşitlikte geliştirme madde doğruluğu, sonra geliştirme anlam ilk cevabı, sonra liste sırası.",
    bagimsiz_birim="dünya grubu (üç dünya birlikte). Tohumlar tekrardır, bağımsız birim sayılmaz.",
    olumlu=dict(ci_alt_sifirdan_buyuk=True, en_az_pozitif_tohum=3),
    olumsuz=dict(ci_ust_kucuktur=0.02),
    anlamli_ustunluk=0.02,
    en_az_pozitif_tohum=3,
    gorev_basarisiz="Birincil paneldeki bütün kollar D2'de sıfır tam grup aldıysa.",
    mekanizma=dict(
        kosul1="S03_ANA D2 tam grup oranının %95 alt sınırı > 0 ve ana kıyas OLUMLU",
        kosul2="oku0_es müdahalesinde eş dünya cevabına doğru ortalama puan kayması > 0 (%95 alt sınır > 0) ve oku0_geri taban ile birebir (en büyük fark < 1e-5)",
        kosul3="oku0_es kayması, oku0_ilgisiz ve oku0_ilgisiz_grup kaymasından büyük (eşleştirilmiş farkın %95 alt sınırı > 0)",
    ),
    merkez="Öğrenilen merkez, aynı ağırlıkla sabit / rastgele / havuz okumasından D2 tam grupta büyükse (%95 alt sınır > 0) OLUMLU.",
    geometri="3B üstünlüğü yalnız S03_ANA − max(S03_IKI_B, S03_RASTGELE_CIZGE) D2 tam grup farkının %95 alt sınırı > 0 ise kabul edilir.",
    kapsam="Nesne listesi havuzdan bağımsız. Ana ölçü bütün grupları içerir. Ek tanı, üç cevabı aday havuzunda ve girdileri bilinen gruplar. Bu tanı ana kararı değiştirmez.",
    anlam="Biçimbirim ayrımından sonra cevabı içeren anlam soruları aday seçimi öncesinde ayrılır. Bilinmeyen içeren madde başarısızdır.",
    dislama="Bilinmeyen sözcük, havuz dışı cevap ve yanıt vermeme ana paydada başarısızdır. Hiçbir madde sonuçlara bakılarak çıkarılmaz.",
    durma="NaN veya sonsuz gradyan: kol HATA olarak işaretlenir, sıradaki kola geçilir. Süre bütçesi aşılırsa birincil panel tamamlanır, ikincil sıra yarıda kalır ve KISMI yazılır.",
    hedef_yuzde="Yok. Hiçbir yüzde hedeflenmez. Sonuç sıfırsa sıfır yazılır.",
)

SINAV_AYAR = dict(sinav_tohum=20261227, gelistirme_tohum=20261228, karistirma_tohum=4441)


def plan():
    return copy.deepcopy(dict(surum=SURUM, tohumlar=TOHUMLAR, egitim=EGITIM, veri=VERI, kollar=KOLLAR,
                              basit_rakipler=BASIT_RAKIPLER, karar=KARAR, sinav=SINAV_AYAR))


def ozet(p=None):
    return hashlib.sha256(json.dumps(p or plan(), sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
