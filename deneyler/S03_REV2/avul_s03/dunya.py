"""AVUL S03 · Üç eş dünya sınavı (Paket D) ve türevleri.

Bir grup üç dünyadan oluşur. Üç dünyada soru, sözcük sayısı, sözcük çokluğu ve
olası cevapların metindeki konumları aynıdır. Yalnız bir ara eşleşme döner.
Üç doğru cevap birbirinden farklıdır. Her grubun üç dünyası aynı bölümde kalır.

Bu dosya metin üretir. Doğru cevap, değişen bağ ve beklenen müdahale yönü
yalnız anahtar dosyasına yazılır; öğrenciye ve müdahale sürecine gitmez.
"""
import collections
import hashlib
import json
import random

RENK = "kırmızı mavi yeşil sarı mor pembe gri beyaz siyah turuncu kahverengi lacivert".split()

# yalın, bulunma (-da), -daki, yönelme (-a)
AD = {
    "kutu": ("kutuda", "kutudaki", "kutuya"), "torba": ("torbada", "torbadaki", "torbaya"),
    "oda": ("odada", "odadaki", "odaya"), "dolap": ("dolapta", "dolaptaki", "dolaba"),
    "çekmece": ("çekmecede", "çekmecedeki", "çekmeceye"), "sepet": ("sepette", "sepetteki", "sepete"),
    "kese": ("kesede", "kesedeki", "keseye"), "kavanoz": ("kavanozda", "kavanozdaki", "kavanoza"),
    "çanta": ("çantada", "çantadaki", "çantaya"), "kasa": ("kasada", "kasadaki", "kasaya"),
    "sandık": ("sandıkta", "sandıktaki", "sandığa"), "masa": ("masada", "masadaki", "masaya"),
}
# Geliştirme sözcükleri S02 kor sınavında görüldü; artık yalnız geliştirme içindir.
GELISTIRME = dict(
    zincir=[("kutu", "torba", "çanta", "kese"), ("oda", "kutu", "torba", "çanta")],
    nesne="kalem top ip taş kitap para şeker bardak anahtar saat çiçek kumaş kâğıt bıçak kaşık resim".split(),
)
SINAV = dict(
    zincir=[("dolap", "çekmece", "kavanoz", "kese"), ("sandık", "sepet", "kasa", "kavanoz")],
    nesne="elma armut peynir zeytin defter silgi makas tarak ayna mum fincan tabak yastık çorap eldiven şapka kemer cüzdan yüzük bilye".split(),
)
# Cevabın girişte hiç görünmediği aktarım alt testi. Tarifler Claude tarafından
# yazıldı, sözlük metninden alınmadı. İnsan gözden geçirmesi henüz yapılmadı.
TARIF = {
    "limon": "ekşi sarı bir meyve", "elma": "ağaçta yetişen kırmızı ya da yeşil yuvarlak meyve",
    "makas": "iki keskin ağzıyla kâğıt kesen alet", "ayna": "yüzümüzü gördüğümüz parlak cam",
    "mum": "fitili yakılınca ışık veren yağlı çubuk", "tarak": "saçı düzelten dişli araç",
    "şapka": "başa giyilen örtü", "eldiven": "ellere giyilen giysi", "yastık": "uyurken başın altına konan yumuşak şey",
    "fincan": "kahve içilen küçük kap", "silgi": "kurşun kalem yazısını çıkaran yumuşak parça", "peynir": "sütten yapılan beyaz yiyecek",
}
DAGITICI_NESNE = "tuz biber şeker un pirinç".split()  # yalnız dağıtıcı cümlelerde


class Kur:
    def __init__(self, tohum, sozluk):
        self.r = random.Random(tohum)
        self.sozluk = sozluk

    def renkler(self, n, haric=()):
        x = [c for c in RENK if c not in haric]
        return self.r.sample(x, n)


def _olgu(c, ad_, alt, kalip, baglac):
    """c renkli 'ad_' tutucusunun içinde 'alt' var."""
    if kalip == "ozne":   # yeni olgu kalıbı: önce içerilen, sonra tutucu
        return f"{alt} {c} {AD[ad_][0]} {'duruyor' if baglac == 'var' else baglac}."
    return f"{c} {AD[ad_][0]} {alt} {baglac}."


def grup_uret(kur, aile, zincir, nesneler, bag_sayisi=2, ters=False, gecikme=0, baglac="var", kalip="duz", aktarim=False):
    """Bir grubun üç dünyasını üretir. Dönüş: (dünyalar, anahtar)."""
    r = kur.r
    seviye = zincir[:bag_sayisi]                 # tutucu adlar
    renk = kur.renkler(3 * bag_sayisi)
    R = [renk[3 * i:3 * i + 3] for i in range(bag_sayisi)]   # her seviyenin üç rengi
    if aktarim:
        hedefler = r.sample(sorted(TARIF), 3)
        cikti = [TARIF[o] for o in hedefler]
    else:
        hedefler = r.sample(nesneler, 3)
        cikti = hedefler
    # Sabit bağlar: seviye i rengi j -> seviye i+1 rengi perm_i[j]
    perm = [r.sample(range(3), 3) for _ in range(bag_sayisi - 1)]
    degisen = r.randrange(bag_sayisi - 1) if bag_sayisi > 1 else None
    q = r.randrange(3)
    cumle_sira = None
    dunyalar, cevap = [], []
    dag = []
    if gecikme:
        dr = kur.renkler(gecikme, haric=renk)
        dag = [f"{dr[i]} masada {r.choice(DAGITICI_NESNE)} {baglac}." for i in range(gecikme)]
    for t in range(3):
        P = [list(p) for p in perm]
        if degisen is not None:
            P[degisen] = [P[degisen][(j + t) % 3] for j in range(3)]
        cumle = []
        for i in range(bag_sayisi - 1):
            for j in range(3):
                cumle.append(_olgu(R[i][j], seviye[i], f"{R[i + 1][P[i][j]]} {seviye[i + 1]}", kalip, baglac))
        son = bag_sayisi - 1
        for j in range(3):
            # Tek bağda nesne konumları sabit kalır; tutucu renkleri döner.
            tut = R[son][(j + t) % 3] if bag_sayisi == 1 else R[son][j]
            cumle.append(_olgu(tut, seviye[son], cikti[j], kalip, baglac))
        if cumle_sira is None:
            cumle_sira = r.sample(range(len(cumle)), len(cumle))
        metin = [cumle[i] for i in cumle_sira]
        # Doğru cevap: zincir boyunca izle
        j = q
        for i in range(bag_sayisi - 1):
            j = P[i][j]
        if bag_sayisi == 1:
            j = (q - t) % 3
        if ters:
            # Ters yön: son seviyedeki nesneden ilk seviye rengine
            hedef_nesne = hedefler[q]
            jj = q
            # son seviye rengi jj; geriye doğru ilk seviye rengini bul
            for i in reversed(range(bag_sayisi - 1)):
                jj = P[i].index(jj)
            soru = f"{cikti[q]} hangi renk {AD[seviye[0]][1]} " + " ".join(AD[s][1] for s in seviye[1:-1]) + (" " if bag_sayisi > 2 else "") + f"{AD[seviye[-1]][0]} {baglac}?"
            soru = " ".join(soru.split())
            dogru = R[0][jj]
            del hedef_nesne
        else:
            ara = " ".join(AD[s][1] for s in seviye[1:-1])
            if bag_sayisi == 1:
                soru = f"{R[0][q]} {AD[seviye[0]][0]} ne {baglac}?"
            else:
                soru = f"{R[0][q]} {AD[seviye[0]][1]} {ara} {AD[seviye[-1]][0]} ne {baglac}?"
            soru = " ".join(soru.split())
            dogru = hedefler[j]
        metin = metin + dag + [soru]
        dunyalar.append(" ".join(metin))
        cevap.append(dogru)
    anahtar = dict(aile=aile, bag=bag_sayisi, ters=ters, gecikme=gecikme, baglac=baglac, kalip=kalip, aktarim=aktarim,
                   cevaplar=cevap, degisen_bag=degisen, soru_rengi=R[0][q])
    return dunyalar, anahtar


def dogrula_grup(dunyalar, anahtar, bolucu):
    """Bağımsız sembolik denetim (insan denetiminin yerine geçmez):
    üç cevap farklı, sözcük çokluğu aynı, cevapların konumu aynı, tek cevap."""
    toks = [bolucu.dizi(d) for d in dunyalar]
    sorun = []
    if len(set(anahtar["cevaplar"])) != 3:
        sorun.append("cevaplar farklı değil")
    if any(sorted(t) != sorted(toks[0]) for t in toks):
        sorun.append("sözcük çokluğu farklı")
    if any(len(t) != len(toks[0]) for t in toks):
        sorun.append("uzunluk farklı")
    if not anahtar["aktarim"] and not anahtar["ters"]:
        konum = [[i for i, w in enumerate(t) if w in anahtar["cevaplar"]] for t in toks]
        if any(k != konum[0] for k in konum):
            sorun.append("cevap konumu farklı")
    if anahtar["aktarim"]:
        for d, c in zip(dunyalar, anahtar["cevaplar"]):
            if c in d.split():
                sorun.append("aktarım cevabı girişte görünüyor")
    # Zincirin tek cevabı: olguları ayrıştır ve izle
    for d, c in zip(dunyalar, anahtar["cevaplar"]):
        if not _cozumle(d, anahtar, c):
            sorun.append("sembolik çözüm tutmadı")
    return sorun


def _cozumle(metin, anahtar, beklenen):
    cumleler = [c.strip() for c in metin.replace("?", ".").split(".") if c.strip()]
    olgu, soru = cumleler[:-1], cumleler[-1].split()
    ters_ad = {v[0]: k for k, v in AD.items()}
    ic = collections.defaultdict(list)   # (renk, ad) -> içerik sözcükleri
    for c in olgu:
        w = c.split()
        if anahtar["kalip"] == "ozne":
            # "<içerik...> <renk> <ad-da> duruyor"
            ic[(w[-3], ters_ad.get(w[-2]))].append(" ".join(w[:-3]))
        else:
            ic[(w[0], ters_ad.get(w[1]))].append(" ".join(w[2:-1]))
    if anahtar["ters"]:
        cevaplar = set()
        for (rk, ad_), icerik in ic.items():
            hedef = _izle(ic, rk, ad_, anahtar["bag"])
            if hedef and soru[0] in hedef[0]:
                cevaplar.add(rk)
        return cevaplar == {beklenen}
    rk = soru[0]
    ilk = [k for k in ic if k[0] == rk and k[1] is not None]
    yol = [k for k in ilk if k[1] in [a for a in AD]]
    sonuc = set()
    for k in yol:
        h = _izle(ic, k[0], k[1], anahtar["bag"])
        if h:
            sonuc.update(h)
    if anahtar["aktarim"]:
        return len(sonuc) == 1 and TARIF.get(beklenen) in sonuc
    return sonuc == {beklenen}


def _izle(ic, renk, ad_, adim):
    simdi = [(renk, ad_)]
    for _ in range(adim - 1):
        yeni = []
        for k in simdi:
            for x in ic.get(k, []):
                p = x.split()
                if len(p) == 2:
                    yeni.append((p[0], p[1]))
        simdi = yeni
    out = []
    for k in simdi:
        out.extend(ic.get(k, []))
    return out


AILELER = [
    # ad, bağ, ters, gecikme, bağlaç, kalıp, aktarım, grup sayısı (sınav / geliştirme)
    ("D2", 2, False, 0, "var", "duz", False, 256, 64),
    ("D1", 1, False, 0, "var", "duz", False, 96, 32),
    ("D3", 3, False, 0, "var", "duz", False, 96, 32),
    ("D4", 4, False, 0, "var", "duz", False, 96, 32),
    ("TERS", 2, True, 0, "var", "duz", False, 96, 32),
    ("GECIKME", 2, False, 3, "var", "duz", False, 96, 32),
    ("BAGLAC", 2, False, 0, "duruyor", "duz", False, 96, 32),
    ("KALIP", 2, False, 0, "var", "ozne", False, 96, 32),
    ("AKTARIM", 2, False, 0, "var", "duz", True, 48, 0),
]


def uret(bolum, tohum, bolucu, sozluk_kume, aday_kume, kisa=False):
    """bolum: 'sinav' veya 'gelistirme'. Dönüş: maddeler (metin + anahtar) ve rapor."""
    kaynak = SINAV if bolum == "sinav" else GELISTIRME
    kur = Kur(tohum, sozluk_kume)
    nesne = list(kaynak["nesne"])  # REV2: önceden sabit, cevap havuzuna göre eleme yok.
    rapor = dict(bolum=bolum, nesne_aday=len(kaynak["nesne"]), nesne_havuzda=len(set(nesne) & aday_kume), aile={}, sorun=collections.Counter())
    maddeler = []
    for ad_, bag, ters, gec, baglac, kalip, akt, n_s, n_g in AILELER:
        n = n_s if bolum == "sinav" else n_g
        if kisa:
            n = min(n, 6)
        if n == 0 or (akt and bolum != "sinav"):
            continue
        uretilen = 0
        deneme = 0
        while uretilen < n and deneme < n * 20:
            deneme += 1
            zincir = kur.r.choice(kaynak["zincir"])
            if not akt and len(nesne) < 3:
                break
            d, a = grup_uret(kur, ad_, zincir, nesne, bag, ters, gec, baglac, kalip, akt)
            if akt:
                a["cevaplar"] = [c for c in a["cevaplar"]]
            sorun = dogrula_grup(d, a, bolucu)
            if sorun:
                rapor["sorun"].update(sorun)
                continue
            if any(c not in aday_kume for c in a["cevaplar"]):
                rapor.setdefault("havuz_disi_grup", collections.Counter())[ad_] += 1
            gid = f"{bolum[0]}{ad_}_{uretilen:03d}"
            for t in range(3):
                maddeler.append(dict(metin=d[t], grup=gid, dunya=t, cevap=a["cevaplar"][t],
                                     diger=[a["cevaplar"][(t + 1) % 3], a["cevaplar"][(t + 2) % 3]], **{k: v for k, v in a.items() if k != "cevaplar"}))
            uretilen += 1
        rapor["aile"][ad_] = uretilen
    rapor["sorun"] = dict(rapor["sorun"])
    return maddeler, rapor


def mühürle(maddeler, bolucu, ix, U, tohum):
    """Girdi dosyası yalnız sayısal dizi ve kimlik içerir. Sıra karıştırılır."""
    g = random.Random(tohum)
    sira = list(range(len(maddeler)))
    g.shuffle(sira)
    girdi, anahtar = [], {}
    for yeni, i in enumerate(sira):
        m = maddeler[i]
        s = [ix.get(w, U) for w in bolucu.dizi(m["metin"])]
        kim = "M%05d" % yeni
        girdi.append(dict(id=kim, s=s))
        anahtar[kim] = dict(m, bilinmeyen=s.count(U), cevap_id=ix.get(m["cevap"], -1), diger_id=[ix.get(x, -1) for x in m["diger"]])
    return girdi, anahtar


def es_plani(anahtar):
    """Müdahale süreci için yalnız eş dünya kimlikleri. Cevap ve yön yoktur."""
    gr = collections.defaultdict(dict)
    for k, v in anahtar.items():
        gr[v["grup"]][v["dunya"]] = k
    ciftler = []
    for g in sorted(gr):
        d = gr[g]
        if len(d) == 3:
            ciftler.append(dict(a=d[0], b=d[1], c=d[2], h=hashlib.sha256(g.encode()).hexdigest()[:8]))
    return ciftler


def ozet(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def soru_cesitle(madde):
    """Paket C · aynı olay kümesi, farklı soru. Yalnız D2 ileri yön, düz kalıp.
    Olgular aynı kalır; soru başka bir ilk seviye tutucuyu sorar. Cevap sembolik çözümle bulunur."""
    if madde["aile"] != "D2":
        return []
    cumle = [c.strip() for c in madde["metin"].replace("?", ".").split(".") if c.strip()]
    olgu, soru = cumle[:-1], cumle[-1].split()
    ters_ad = {v[0]: k for k, v in AD.items()}
    ic = collections.defaultdict(list)
    for c in olgu:
        w = c.split()
        ic[(w[0], ters_ad.get(w[1]))].append(" ".join(w[2:-1]))
    ilk_ad = next((k for k, v in AD.items() if v[1] == soru[1]), None)
    out = []
    for (rk, ad_), _ in sorted(ic.items()):
        if ad_ != ilk_ad or rk == soru[0]:
            continue
        h = _izle(ic, rk, ad_, 2)
        if len(h) == 1:
            metin = ". ".join(olgu) + ". " + " ".join([rk] + soru[1:]) + "?"
            out.append(dict(metin=metin, cevap=h[0], soru_rengi=rk))
    return out
