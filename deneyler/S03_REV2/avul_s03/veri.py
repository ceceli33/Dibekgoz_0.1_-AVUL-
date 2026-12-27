"""AVUL S03 · Sözlük kaynağı, Türkçe biçim ayrımı, bölme ve sayısallaştırma.

Kaynak: Kaikki Türkçe Vikisözlük ham dökümü (S02 ile aynı adres ve özet).
Lisans: CC BY-SA ve GFDL. KAYNAK.txt korunur. Kaynak metin ağırlık paketine
girmez; yalnız geçici çalışma alanında işlenir.

Ayrım kuralı tanım metninin normalleştirilmiş dizisinin özetine bağlıdır.
Çizge, sıklık ve veriye bağlı ön işlem parametreleri ayrımdan SONRA ve yalnız
eğitim bölümünden üretilir.
"""
import collections
import gzip
import hashlib
import json
import re
import unicodedata
from pathlib import Path

URL = "https://kaikki.org/trwiktionary/raw-wiktextract-data.jsonl.gz"
REFERANS = "853023b51d546005fa23ea2d09d28aa6eede4d6e6fca8452734a3ac546faa26f"
TR = str.maketrans("Iİ", "ıi")
PAT = re.compile(r"[^\W\d_]+", re.UNICODE)
OZEL = ["<dolgu>", "<bilinmeyen>", "<boşluk>"]
EK_ON = "+"


def norm(s):
    return " ".join(unicodedata.normalize("NFC", s).translate(TR).lower().split())


def kelime(s):
    return PAT.findall(norm(s))


def kod(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False, sort_keys=True).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def kimlik(dizi):
    """Ayrım kimliği: yalnız normalleştirilmiş sözcük dizisine bağlı."""
    return int.from_bytes(hashlib.sha256(" ".join(dizi).encode("utf-8")).digest()[:4], "big")


def bolum(dizi):
    k = kimlik(dizi) % 10
    return "sinav" if k < 2 else ("gelistirme" if k == 2 else "egitim")


# ----------------------------------------------------------------- kaynak
def oynat(yol):
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        for satir in f:
            if '"tr"' in satir:
                x = json.loads(satir)
                if x.get("lang_code") == "tr":
                    yield x


def _ekle(d, s, ad):
    if not s or ad == s or not s.isalpha():
        return
    if s not in d:
        d[s] = ad
    elif d[s] != ad:
        d[s] = ""   # çok köklü biçim: tahmin edilmez


def sozluk(yol):
    """S02 kaynak.py ile aynı okuma kuralları. Dönüş: tanımlar, kök eşlemesi, sayımlar."""
    madde, form, acidan = set(), {}, {}
    say = collections.Counter()
    tanimlar = collections.defaultdict(set)
    cok_anlam = collections.Counter()
    for x in oynat(yol):
        ad = norm(x.get("word", ""))
        if not ad:
            continue
        madde.add(ad)
        say["turkce_kayit"] += 1
        for s in x.get("senses", []):
            say["anlam_kaydi"] += 1
            if s.get("form_of") or "form-of" in s.get("tags", []):
                say["cekim"] += 1
                for a in s.get("form_of", []):
                    _ekle(acidan, ad, norm(a.get("word", "")))
                continue
            if not s.get("glosses"):
                say["bos_anlam"] += 1
                continue
            for met in s["glosses"]:
                if met.strip():
                    tanimlar[ad].add(met.strip())
                    cok_anlam[ad] += 1
        if ad.isalpha() and ad in tanimlar:
            for t in x.get("forms", []):
                if "form" in t:
                    _ekle(form, norm(t["form"]), ad)
    for k, v in acidan.items():
        _ekle(form, k, v)
    kok = {s: t for s, t in form.items() if t and t in tanimlar and s not in tanimlar}
    say.update(baslik=len(madde), tanimli=len(tanimlar), aciklama=sum(map(len, tanimlar.values())), cekim_eslemesi=len(kok))
    return {a: sorted(v) for a, v in tanimlar.items()}, kok, dict(say), dict(cok_anlam)


# ----------------------------------------------------------------- biçim ayrımı
class Bolucu:
    """Sözcüğü kök ve ek parçasına ayırır. Ek, sözcüğün kökten sonra kalan
    yazımıdır ve ayrı bir öğrenilebilir birimdir (örn. kutuda → kutu +da).
    kip='kok' S02 davranışıdır: ek atılır, yalnız kök kalır.
    """

    def __init__(self, bilinen, kok, kip="kok_ek"):
        # bilinen: sözlüğün bütün madde başları (kaynağın değişmeyen yazım bilgisi;
        # bölmeden bağımsızdır). Çekimli biçim bilinen bir başlık değilse ayrılır.
        self.bilinen = set(bilinen)
        self.kok = {s: t for s, t in kok.items() if t}
        self.kip = kip
        self.say = collections.Counter()

    def __call__(self, w):
        if w in self.bilinen:
            self.say["dogrudan"] += 1
            return [w]
        k = self.kok.get(w)
        if k is None:
            # Bilinen en uzun önek (en az 3 harf), kalan en çok 5 harf.
            for n in range(len(w) - 1, 2, -1):
                if w[:n] in self.bilinen and len(w) - n <= 5:
                    k = w[:n]
                    self.say["onek"] += 1
                    break
        else:
            self.say["cekim"] += 1
        if k is None:
            self.say["ayrilamadi"] += 1
            return [w]
        if self.kip == "kok":
            return [k]
        i = 0
        while i < min(len(k), len(w)) and k[i] == w[i]:
            i += 1
        ek = w[len(k):] if w.startswith(k) else w[i:]
        return [k, EK_ON + ek] if ek else [k]

    def dizi(self, metin):
        out = []
        for w in kelime(metin):
            out.extend(self(w))
        return out


# ----------------------------------------------------------------- hazırlık
def hazirla(tanimlar, kok, kip="kok_ek", havuz=4096, uz_alt=3, uz_ust=24, yeni_baslik_say=300):
    """Ayrım → yalnız eğitimden sözlük ve sıklık → sayısallaştırma.

    Dönüş sözlüğünde metin yoktur; yalnız sayısal diziler ve yazım tablosu.
    """
    # Ayrım önce. Ayrım kimliği S03 kök+ek kipinden bağımsızdır (sözcük dizisi).
    sat = []
    for a in sorted(tanimlar):
        if not a.isalpha() or len(a) < 2:
            continue
        for g in tanimlar[a]:
            w = [x for x in kelime(g) if x != a and kok.get(x, x) != a]
            if uz_alt <= len(w) <= uz_ust:
                sat.append((a, tuple(w), bolum(w)))
    # Aynı tanım dizisi birden çok başlıkta varsa tek kopya kuralı
    sayac = collections.Counter(w for _, w, _ in sat)
    egit = [(a, w) for a, w, b in sat if b == "egitim"]
    egit_kume = {w for _, w in egit}
    # Sayısal tablo eğitim bölümünden, yazım biçimleri tüm kaynak sözlüğünden.
    bas_egit = {a for a, _ in egit}
    bol = Bolucu({a for a in tanimlar if a.isalpha()}, kok, kip)
    sik = collections.Counter()
    egit_dizi = []
    for a, w in egit:
        t = []
        for x in w:
            t.extend(bol(x))
        egit_dizi.append((a, t))
        sik.update(set(t))
    adaylar = sorted(bas_egit, key=lambda x: (-sik[x], x))[:havuz]
    aday_kume = set(adaylar)
    gorulen = sorted({x for _, t in egit_dizi for x in t} - aday_kume)
    sozcuk = OZEL + adaylar + gorulen
    ix = {w: i for i, w in enumerate(sozcuk)}
    U = ix["<bilinmeyen>"]

    def say_(t):
        return [ix.get(x, U) for x in t]

    rows = [(ix[a] - len(OZEL), say_(t)) for a, t in egit_dizi if a in aday_kume]
    # Bağımsız anlam sınavı: başlık başına en çok bir soru (S02 kuralları)
    egit_bas = collections.defaultdict(list)
    for a, w in egit:
        egit_bas[a].append(set(w))

    def jaccard(w, a):
        s = set(w)
        return max([len(s & e) / len(s | e) for e in egit_bas.get(a, [])] or [0.0])

    sinav, gelis, dislanan = [], [], collections.Counter()
    dizin = collections.defaultdict(list)
    for aa, w, b in sat:
        dizin[aa].append((w, b))
    for a in adaylar:
        for b_ad, lst in (("sinav", sinav), ("gelistirme", gelis)):
            sec = []
            for w, b in dizin[a]:
                if b != b_ad:
                    continue
                if sayac[w] != 1:
                    dislanan["ayni_tanim_cok_baslik"] += 1; continue
                if w in egit_kume:
                    dislanan["egitimde_birebir"] += 1; continue
                if jaccard(w, a) > 0.5:
                    dislanan["yakin_kopya"] += 1; continue
                if a in w:
                    dislanan["cevap_icinde"] += 1; continue
                if a in bol.dizi(" ".join(w)):
                    dislanan["ayristirma_sonrasi_hedef"] += 1
                    continue
                sec.append(w)
            if sec:
                w = min(sec, key=kimlik)
                t = bol.dizi(" ".join(w))
                lst.append(dict(hedef=ix[a] - len(OZEL), s=say_(t), bilinmeyen=say_(t).count(U), grup=b_ad[0] + a))
    # Yeni başlık: eğitimde kendi tanımı yok ama başka tanımlarda sözcük olarak geçiyor
    yeni = []
    kullanilan = collections.Counter(x for _, t in egit_dizi for x in t)
    for a in sorted({aa for aa, _, b in sat if b == "sinav"} - bas_egit, key=lambda x: (-kullanilan[x], x)):
        if kullanilan[a] < 5 or a not in ix:
            continue
        ws = [w for w, b in dizin[a] if b == "sinav" and sayac[w] == 1]
        if ws:
            w = min(ws, key=kimlik)
            t = bol.dizi(" ".join(w))
            if a in t:
                continue
            yeni.append(dict(hedef_kim=ix[a], s=say_(t), bilinmeyen=say_(t).count(U), grup="y" + a))
        if len(yeni) >= yeni_baslik_say:
            break
    import random
    ezber = [dict(hedef=i, s=t, grup="m%d" % j) for j, (i, t) in enumerate(random.Random(987).sample(rows, min(512, len(rows))))]
    gosterge = dict(kip=kip, aday=len(adaylar), sozcuk=len(sozcuk), egitim_tanim=len(rows), sinav=len(sinav), gelistirme=len(gelis),
                    yeni_baslik=len(yeni), ezber=len(ezber), dislanan=dict(dislanan), bolucu=dict(bol.say),
                    sinav_tam_bilinen=sum(r["bilinmeyen"] == 0 for r in sinav), bolum_sayisi=dict(collections.Counter(b for _, _, b in sat)),
                    ek_birimi=sum(1 for w in sozcuk if w.startswith(EK_ON)))
    return dict(sozcuk=sozcuk, n_aday=len(adaylar), ozel=len(OZEL), rows=rows, sinav=sinav, gelistirme=gelis, yeni=yeni,
                ezber=ezber, gosterge=gosterge), bol


def baslik_cizgesi(rows, n_aday, V, ozel=3):
    """B başlangıcı için yalnız eğitim bağlantıları (S02 egit.py basla ile aynı biçim)."""
    a, b, w = [], [], []
    for i, s in rows:
        i = i + ozel
        for j in sorted(set(s)):
            if j >= ozel:
                a.append(i); b.append(j); w.append(1.0 / (len(set(s)) ** 0.5))
    return a, b, w


def baslangic(kol, tohum, V, d, rows, n_aday, ozel=3):
    """A rastgele, B eğitim çizgesiyle iki adım yumuşatılmış, C B'nin karıştırılmışı."""
    import numpy as np
    r = np.random.default_rng(tohum).standard_normal((V, d)).astype(np.float32) * 0.1
    r[:ozel] = 0
    if kol == "A":
        return r
    import scipy.sparse as sp
    a, b, w = baslik_cizgesi(rows, n_aday, V, ozel)
    m = sp.csr_matrix((np.array(w, np.float32), (a, b)), shape=(V, V))
    m = m + m.T
    dg = sp.diags(1 / np.sqrt(np.maximum(np.asarray(m.sum(1)).ravel(), 1e-8)))
    g = (dg @ m @ dg).tocsr()

    def boy(x):
        return np.sqrt(np.square(x).sum(1, keepdims=True)).clip(1e-8)
    z = r
    for _ in range(2):
        t = g @ z
        z = r + t / boy(t) * boy(r)
        z = z / boy(z) * boy(r)
    z = z.astype(np.float32)
    z[:ozel] = 0
    if kol == "C":
        h = np.random.default_rng(tohum + 997)
        n = n_aday
        z = z[np.r_[np.arange(ozel), ozel + h.permutation(n), ozel + n + h.permutation(V - ozel - n)]]
    return z
