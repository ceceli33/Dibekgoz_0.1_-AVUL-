"""AVUL S03 · Bölgeler, bölgeler arası mesajlar ve denge merkezi.

Bütün ağlar tek bir kaynak dosyadan kurulur. Değişken parçalar ayar sözlüğüyle
seçilir. Model yalnız sayısal sözcük kimlikleri görür. Sözlük metni, soru türü,
cümle rolü, doğru bölge, adım sayısı ve cevap anahtarı modele girmez.

Denklemler ve gerekçeler MIMARI.md içindedir. Burada yalnız hesap vardır.
"""
import numpy as np

SURUM = "AVUL_S03_MODEL_2.0"
OLCEK = 16.0  # S02 ile aynı kosinüs sıcaklığı
SABIT_SATIR = (0, 1)  # 0 dolgu, 1 bilinmeyen: sıfır kalır ve güncellenmez
MASKE_ID = 2  # boşluk doldurma görevinde gizlenen sözcüğün yeri

VARSAYILAN = dict(
    mimari="S03",        # S03 | HAVUZ | DUZ | S02
    d=96,                # sözcük vektörü
    h=48,                # bölge ve merkez durumu
    hq=16,               # merkezin ihtiyaç işareti (düşük boyutlu)
    R=27,                # bölge sayısı
    topoloji="uc_b",     # uc_b | iki_b | rastgele | yildiz
    bag=True,            # bölge içi Hebb bağ belleği (Aday 2)
    iletisim=True,       # bölgeden bölgeye mesaj
    geri_besleme=True,   # merkezin ihtiyaç işareti bölgelere gider
    merkez="ogrenen",    # ogrenen | sabit | rastgele | havuz | yok
    K=4,                 # en çok tur
    k_oku=2,             # merkezin bir turda okuyabileceği bölge sayısı
    k_adres=2,           # bir sözcüğün yazılabileceği bölge sayısı
    durma=True,          # öğrenilen durma (ACT)
    pencere=1,           # yerel kodlayıcı penceresi (her yönde sözcük)
    bag_uzaklik=3,       # yakın bağ: bir sözcük ±1..±3 uzaklıktaki sözcüğe yönlü bağ yazar
    topo_tohum=7919,
)

YONLER = 6


def ayar(**k):
    a = dict(VARSAYILAN)
    bilinmeyen = set(k) - set(a)
    if bilinmeyen:
        raise KeyError("Bilinmeyen ayar: " + ", ".join(sorted(bilinmeyen)))
    a.update(k)
    return a


# ---------------------------------------------------------------- topoloji
def komsuluk(topoloji, R=27, tohum=7919):
    """N[δ][gönderen, alıcı] = 1. Kenar sayısı bütün çizgelerde 54'tür (yıldız hariç)."""
    N = np.zeros((YONLER, R, R), dtype=np.float32)
    if topoloji == "yildiz":
        return N
    if topoloji == "uc_b":
        assert R == 27
        xyz = np.array([(i // 9, (i // 3) % 3, i % 3) for i in range(R)])
        for r in range(R):
            for d, (ax, sg) in enumerate([(0, 1), (1, 1), (2, 1), (0, -1), (1, -1), (2, -1)]):
                p = xyz[r].copy()
                p[ax] += sg
                if (p >= 0).all() and (p < 3).all():
                    s = p[0] * 9 + p[1] * 3 + p[2]
                    N[d, s, r] = 1.0
        return N
    if topoloji == "iki_b":
        assert R == 27  # 3 x 9 halka yüzeyi: her hücrenin dört komşusu, 54 kenar
        for r in range(R):
            a, b = divmod(r, 9)
            for d, (da, db) in enumerate([(0, 1), (1, 0), (0, -1), (-1, 0)]):
                s = ((a + da) % 3) * 9 + (b + db) % 9
                N[[0, 1, 3, 4][d], s, r] = 1.0
        return N
    if topoloji == "rastgele":
        g = np.random.default_rng(tohum)
        while True:
            kenar = set()
            while len(kenar) < 54:
                u, v = sorted(g.choice(R, 2, replace=False))
                kenar.add((int(u), int(v)))
            # bağlılık denetimi
            kom = {i: set() for i in range(R)}
            for u, v in kenar:
                kom[u].add(v)
                kom[v].add(u)
            gor, yig = {0}, [0]
            while yig:
                for w in kom[yig.pop()]:
                    if w not in gor:
                        gor.add(w)
                        yig.append(w)
            if len(gor) == R:
                break
        for u, v in sorted(kenar):
            ax = int(g.integers(3))
            N[ax, u, v] = 1.0
            N[ax + 3, v, u] = 1.0
        return N
    raise ValueError(topoloji)


def kenar_sayisi(N):
    return int(N.sum())  # yönlü kenar


# ---------------------------------------------------------------- başlatma
def _gl(g, a, b, olcek=1.0):
    return (g.standard_normal((a, b)) * olcek / np.sqrt(a)).astype(np.float32)


def baslat(cfg, V, tohum, E=None):
    """Bütün parametreler NumPy ile, tohumdan belirlenir. Arka uçtan bağımsızdır."""
    g = np.random.default_rng(tohum)
    d, h, hq, R = cfg["d"], cfg["h"], cfg["hq"], cfg["R"]
    P = {}
    if E is None:
        E = (g.standard_normal((V, d)) * 0.1).astype(np.float32)
    E = np.array(E, dtype=np.float32)
    E[list(SABIT_SATIR)] = 0.0
    P["E"] = E
    P["ln_a"] = np.ones(d, np.float32)
    P["ln_b"] = np.zeros(d, np.float32)
    m = cfg["mimari"]
    z = lambda *s: np.zeros(s, np.float32)
    if m == "S03":
        P["W_u"] = _gl(g, (2 * cfg["pencere"] + 1) * d, d); P["b_u"] = z(d)
        P["W_a"] = _gl(g, d, R); P["W_k"] = _gl(g, d, h); P["W_v"] = _gl(g, d, h)
        P["P_k"] = (g.standard_normal((2 * cfg["bag_uzaklik"], h)) * 0.5).astype(np.float32)
        P["beta"] = np.full((1,), 5.0, np.float32)   # bağ okumasının keskinliği (öğrenilir)
        P["W_kq"] = _gl(g, h, h)
        P["c0"] = (g.standard_normal((1, h)) * 0.1).astype(np.float32)
        P["W_q"] = _gl(g, h, hq); P["b_q"] = z(hq); P["U_q"] = _gl(g, hq, h)
        P["U_k"] = _gl(g, hq, h)
        P["W_m"] = _gl(g, h, h)
        P["D1"] = np.ones((YONLER, h), np.float32) + (g.standard_normal((YONLER, h)) * 0.1).astype(np.float32)
        P["D2"] = np.ones((YONLER, h), np.float32) + (g.standard_normal((YONLER, h)) * 0.1).astype(np.float32)
        P["g_h"] = _gl(g, h, YONLER); P["g_q"] = _gl(g, h, YONLER); P["g_b"] = z(YONLER)
        P["W_h"] = _gl(g, h, h); P["W_hm"] = _gl(g, h, h); P["b_h"] = z(h)
        P["W_z"] = _gl(g, h, h); P["W_zm"] = _gl(g, h, h); P["b_z"] = z(h) - 1.0
        P["W_e"] = _gl(g, h, h); P["w_s"] = _gl(g, h, 1)
        P["W_o"] = _gl(g, h, h)
        for k in "rzn":
            P["G_W" + k] = _gl(g, h, h); P["G_U" + k] = _gl(g, h, h); P["G_b" + k] = z(h)
        P["w_dur"] = _gl(g, h, 1, 0.1); P["b_dur"] = z(1) - 1.0
        P["W_y"] = _gl(g, h, d)
    elif m == "HAVUZ":
        P["W1"] = _gl(g, d, 3 * h); P["b1"] = z(3 * h)
        P["W2"] = _gl(g, 3 * h, 3 * h); P["b2"] = z(3 * h)
        P["W_y"] = _gl(g, 3 * h, d)
    elif m == "DUZ":
        # El yazımı kapılı tekrarlayan okuyucu. Ayrı karşılaştırma kolu.
        P["W_u"] = _gl(g, 3 * d, d); P["b_u"] = z(d)
        P["W_in"] = _gl(g, d, 2 * h)
        for k in "rzn":
            P["G_W" + k] = _gl(g, 2 * h, 2 * h); P["G_U" + k] = _gl(g, 2 * h, 2 * h); P["G_b" + k] = z(2 * h)
        P["W_y"] = _gl(g, 2 * h, d)
    elif m == "S02":
        from . import s02_port
        P.update(s02_port.baslat(g, d))
    else:
        raise ValueError(m)
    return P


def parametre_sayisi(P, sozcuksuz=False):
    return int(sum(v.size for k, v in P.items() if not (sozcuksuz and k == "E")))


# ---------------------------------------------------------------- yardımcılar
def _kaydir(B, x, yon):
    """yon>0: t konumuna t-yon konumundaki sözcük gelir (öncekiler). yon<0: t+|yon|.
    Sınırda sıfır dolgu."""
    b, t, d = x.shape
    n = min(abs(yon), t)
    s = B.sifir((b, n, d))
    if n == t:
        return B.sifir((b, t, d))
    if yon > 0:
        return B.birlestir([s, B.dilim(x, (slice(None), slice(0, t - n)))], 1)
    return B.birlestir([B.dilim(x, (slice(None), slice(n, t))), s], 1)


def _kodla(B, P, x, msk, w):
    parca = [_kaydir(B, x, j) for j in range(w, 0, -1)] + [x] + [_kaydir(B, x, -j) for j in range(1, w + 1)]
    return B.tanh(B.birlestir(parca, 2) @ P["W_u"] + P["b_u"]) * msk


def _uzakliklar(cfg):
    L = cfg["bag_uzaklik"]
    return [j for j in range(1, L + 1)] + [-j for j in range(1, L + 1)]


def _ust_np(a, k):
    a = np.asarray(a)
    if k >= a.shape[-1]:
        return np.ones_like(a, dtype=np.float32)
    sira = np.argsort(-a, axis=-1, kind="stable")[..., :k]
    m = np.zeros(a.shape, np.float32)
    np.put_along_axis(m, sira, 1.0, axis=-1)
    return m


def _seyrek_softmax(B, skor, k):
    """En yüksek k skor dışındakiler kapatılır. Seçim maskesi sabittir; seçilen
    skorların gradyanı softmax üzerinden akar (seçim parametrelerine ulaşır)."""
    m = B.sabit(B.sec_ust(skor, k, -1))
    return B.softmax(skor + (m - 1.0) * 1e4, -1)


def _bag_agirlik(B, skor, pay):
    """Her alıcı için yalnız ulaşılabilen bağları normalleştir.

    Kapalı bağda log(1) hesaplanır. Son maske, bütün yollar kapalıyken
    softmax'ın ürettiği düzgün dağılımı da sıfırlar. Açık yolların payı
    türevlenebilir kalır. Maske arka ucun kendi cihazında hesaplanır.
    """
    kapali = B.sabit(1.0 * (B.deger(pay) == 0))
    acik = 1.0 - kapali
    z = skor * acik + B.log(pay + kapali) - 1e30 * kapali
    return B.softmax(z, 1) * acik


def _gru(B, P, c, x, on=""):
    r = B.sigmoid(x @ P[on + "G_Wr"] + c @ P[on + "G_Ur"] + P[on + "G_br"])
    z = B.sigmoid(x @ P[on + "G_Wz"] + c @ P[on + "G_Uz"] + P[on + "G_bz"])
    n = B.tanh(x @ P[on + "G_Wn"] + (r * c) @ P[on + "G_Un"] + P[on + "G_bn"])
    return (1.0 - z) * n + z * c


def maske(B, uz, T):
    m = (np.arange(T)[None, :] < np.asarray(uz)[:, None]).astype(np.float32)[:, :, None]
    return B.sabit(m), m


# ---------------------------------------------------------------- ileri geçiş
def ileri(B, P, ids, uz, cfg, mud=None, iz=None, sabitler=None):
    """ids: (b, T) tamsayı, uz: (b,) uzunluk. Çıkış: (b, d) sorgu yönü ve ek ölçüler.

    mud: tanı müdahaleleri (yalnız dondurulmuş ağırlıkla sınavda). Cevabı onarmaz.
    iz: verilirse ara durumlar NumPy olarak buraya yazılır.
    """
    mud = mud or {}
    m = cfg["mimari"]
    if m == "S02":
        from . import s02_port
        return s02_port.ileri(B, P, ids, uz, mud=mud, iz=iz)
    b, T = np.asarray(ids).shape
    msk, msk_np = maske(B, uz, T)
    e = B.gom(P["E"], ids)
    x = B.katman_olcek(e, P["ln_a"], P["ln_b"]) * msk
    if m == "HAVUZ":
        ort = B.topla_(x, 1) / B.sabit(np.asarray(uz, np.float32)[:, None])
        hh = B.tanh(ort @ P["W1"] + P["b1"])
        hh = B.tanh(hh @ P["W2"] + P["b2"])
        return hh @ P["W_y"], {"tur": np.ones(b, np.float32)}
    u = _kodla(B, P, x, msk, cfg["pencere"] if m == "S03" else 1)
    if m == "DUZ":
        xi = u @ P["W_in"]
        c = B.sifir((b, 2 * cfg["h"]))
        for t in range(T):
            yeni = _gru(B, P, c, B.dilim(xi, (slice(None), t)))
            mt = B.sabit(msk_np[:, t])
            c = yeni * mt + c * (1.0 - mt)
        return c @ P["W_y"], {"tur": np.ones(b, np.float32)}
    return _s03(B, P, u, msk, msk_np, cfg, mud, iz, sabitler)


def _s03(B, P, u, msk, msk_np, cfg, mud, iz, sabitler):
    b, T, d = u.shape
    h, R, K = cfg["h"], cfg["R"], cfg["K"]
    if sabitler is None:
        sabitler = komsuluk(cfg["topoloji"], R, cfg["topo_tohum"])
    N = sabitler
    yonler = [y for y in range(YONLER) if N[y].any()] if cfg["iletisim"] else []
    NT = [B.sabit(np.ascontiguousarray(N[y].T)) for y in range(YONLER)]
    Nc = [B.sabit(N[y]) for y in range(YONLER)]

    # 1 · Adres: her sözcük en çok k_adres bölgeye yazılır.
    la = u @ P["W_a"]
    if "adres_perm" in mud:  # içerik korunur, adres değiştirilir
        la = B.dilim(la, (Ellipsis, mud["adres_perm"]))
    a = _seyrek_softmax(B, la, cfg["k_adres"]) * msk                      # (b,T,R)
    yuk = B.topla_(a, 1)                                                 # (b,R)
    ku = u @ P["W_k"]
    v_ = u @ P["W_v"]                                                    # dolguda sıfır (u maskeli, sapma yok)
    if "icerik_karistir" in mud:  # yönlendirme korunur, içerik örnek içinde karışır
        v_ = B.sabit(mud["icerik_karistir"]["v"])
        ku = B.sabit(mud["icerik_karistir"]["k"])
    # Yakın bağ: t sözcüğü kendi adresine (anahtar_t,δ → değer_{t+δ}) çiftlerini yazar.
    bag = None
    if cfg["bag"]:
        kl, vl = [], []
        for j, dl in enumerate(_uzakliklar(cfg)):
            kl.append(B.birim(ku + P["P_k"][j]))
            vl.append(_kaydir(B, v_, -dl))     # t+dl konumundaki değer
        ns = len(kl)
        K_ = B.birlestir(kl, 1)                # (b, ns·T, h) bütün yakın bağların anahtarları
        V_ = B.birlestir(vl, 1)                # (b, ns·T, h) değerleri
        A_ = B.birlestir([a] * ns, 1)          # (b, ns·T, R) bağ, kaynak sözcüğün bölgelerinde durur
        gecerli = np.concatenate([np.roll(msk_np, -dl, 1) * msk_np * ((np.arange(T) + dl >= 0) & (np.arange(T) + dl < T))[None, :, None]
                                  for dl in _uzakliklar(cfg)], 1)      # karşı ucu dizinin içinde olan bağlar
        A_ = A_ * B.sabit(gecerli)
        bag = (K_, V_, A_)  # geçersiz bağların payı sıfır
    S = (B.takas(a, 1, 2) @ v_) / (1.0 + B.bicim(yuk, (b, R, 1)))
    hr = B.tanh(S)                                                       # bölge durumları
    if "bolge_yama" in mud:  # gönderici bölgenin başlangıç durumunu eş dünyadan al
        r_, vek = mud["bolge_yama"]
        sec = np.zeros((1, R, 1), np.float32); sec[0, r_] = 1
        hr = hr * B.sabit(1 - sec) + B.sabit(vek[:, None, :] * sec)
    h_bas = hr
    c = P["c0"] + B.sifir((b, h))
    q0 = B.tanh(P["c0"] @ P["W_q"] + P["b_q"])
    lam_toplam = B.sifir((b, 1))
    kalan = B.sabit(np.ones((b, 1), np.float32))
    y = B.sifir((b, cfg["d"]))
    tur_beklenen = B.sifir((b, 1))
    kayit = iz is not None
    if kayit:
        iz.update(alfa=[], adres=B.np_(a), yuk=B.np_(yuk), hr=[B.np_(hr)], c=[], q=[], oku=[], mesaj=[], durma=[], lam=[])
    rng = np.random.default_rng(mud.get("rastgele_tohum", 0)) if cfg["merkez"] == "rastgele" else None

    for k in range(K):
        if cfg["geri_besleme"] and not mud.get("geri_dondur"):
            q = B.tanh(c @ P["W_q"] + P["b_q"])
        else:
            q = q0 + B.sifir((b, cfg["hq"]))
        qr = q @ P["U_q"]                                                # (b,h)
        qr3 = B.bicim(qr, (b, 1, h))
        # 2 · Bölgeden bölgeye mesaj
        msg = B.sifir((b, R, h))
        if yonler and not mud.get("bolge_bolge_kes"):
            kq = B.birim(hr @ P["W_kq"])                                 # alıcının sorusu
            if bag is not None:
                sk = (bag[0] @ B.takas(kq, 1, 2)) * P["beta"]            # (b, ns·T, R)
            for y_ in yonler:
                nb = NT[y_] @ hr                                         # (b,R,h) komşu durumu
                kapi = B.sigmoid(hr @ P["g_h"][:, y_:y_ + 1] + qr3 @ P["g_q"][:, y_:y_ + 1] + P["g_b"][y_:y_ + 1])
                ic = (nb @ P["W_m"]) * P["D1"][y_]
                if bag is not None:
                    # Alıcı, y yönündeki komşusunun bağ belleğini kendi durumuyla sorar.
                    G = bag[2] @ Nc[y_]                                  # bağın komşu bölgedeki payı
                    w = _bag_agirlik(B, sk, G)
                    br = B.takas(w, 1, 2) @ bag[1]
                    ic = ic + br * P["D2"][y_]
                msg = msg + kapi * ic
            if "mesaj_yama" in mud and mud["mesaj_yama"][0] == k:
                msg = B.sabit(mud["mesaj_yama"][1])
            if "kenar_kes" in mud:
                r_, eps = mud["kenar_kes"]
                sec = np.zeros((1, R, 1), np.float32); sec[0, r_] = 1
                msg = msg * B.sabit(1 - sec * eps)
        if kayit and yonler:
            iz["mesaj"].append(B.np_(msg))
        # Komşu mesajı kesilse de yerel dinamik ve merkez geri beslemesi sürer.
        zg = B.sigmoid(hr @ P["W_z"] + msg @ P["W_zm"] + P["b_z"])
        hedef = B.tanh(hr @ P["W_h"] + msg @ P["W_hm"] + qr3 + P["b_h"])
        hr = hr + zg * (hedef - hr)
        if mud.get("bolge_ic_kes"):
            hr = h_bas
        if kayit:
            iz["hr"].append(B.np_(hr))
        # 3 · Merkez okuması
        if cfg["merkez"] == "yok":
            continue
        sal = B.bicim(B.tanh(hr @ P["W_e"] + qr3) @ P["w_s"], (b, R))
        if cfg["merkez"] == "ogrenen":
            alfa = _seyrek_softmax(B, sal, cfg["k_oku"])
        elif cfg["merkez"] == "sabit":
            mm = _ust_np(B.np_(yuk), cfg["k_oku"])
            alfa = B.sabit(mm / mm.sum(1, keepdims=True))
        elif cfg["merkez"] == "rastgele":
            mm = np.zeros((b, R), np.float32)
            for i in range(b):
                mm[i, rng.choice(R, cfg["k_oku"], replace=False)] = 1.0 / cfg["k_oku"]
            alfa = B.sabit(mm)
        elif cfg["merkez"] == "havuz":
            mm = (B.np_(yuk) > 1e-6).astype(np.float32)
            mm = mm / np.maximum(mm.sum(1, keepdims=True), 1)
            alfa = B.sabit(mm)
        else:
            raise ValueError(cfg["merkez"])
        if "alfa_perm" in mud:  # içerik korunur, okunan adres değişir
            alfa = B.dilim(alfa, (slice(None), mud["alfa_perm"]))
        al3 = B.bicim(alfa, (b, R, 1))
        oku = B.topla_(al3 * (hr @ P["W_o"]), 1)                          # (b,h)
        if bag is not None:
            # Merkez yalnız okumayı seçtiği bölgelerdeki bağlara ulaşır (bütçe).
            kc = B.bicim(B.birim(q @ P["U_k"]), (b, h, 1))
            yol = bag[2] @ B.bicim(alfa, (b, R, 1))                      # (b, ns·T, 1)
            w = _bag_agirlik(B, (bag[0] @ kc) * P["beta"], yol)
            oku = oku + B.bicim(B.takas(w, 1, 2) @ bag[1], (b, h))
        if "oku_yama" in mud and mud["oku_yama"][0] == k:
            oku = B.sabit(mud["oku_yama"][1])
        if "oku_kes" in mud and mud["oku_kes"][0] == k:
            oku = oku - B.sabit(mud["oku_kes"][1])
        if mud.get("merkez_girdi_kes"):
            oku = oku * 0.0
        if kayit:
            iz["alfa"].append(B.np_(alfa)); iz["oku"].append(B.np_(oku)); iz["q"].append(B.np_(q))
        if not mud.get("merkez_dondur") or k == 0:
            c = _gru(B, P, c, oku)
        if kayit:
            iz["c"].append(B.np_(c))
        yk = c @ P["W_y"]
        if cfg["durma"]:
            p = B.sigmoid(c @ P["w_dur"] + P["b_dur"]) if k < K - 1 else B.sabit(np.ones((b, 1), np.float32))
        else:
            p = B.sabit(np.full((b, 1), 1.0 if k == K - 1 else 0.0, np.float32))
        lam = kalan * p
        y = y + lam * yk
        tur_beklenen = tur_beklenen + lam * float(k + 1)
        lam_toplam = lam_toplam + lam
        kalan = kalan * (1.0 - p)
        if kayit:
            iz["lam"].append(B.np_(lam)); iz["durma"].append(B.np_(p))
    if cfg["merkez"] == "yok":
        w = B.bicim(yuk, (b, R, 1)) + 1e-6
        y = (B.topla_(w * (hr @ P["W_o"]), 1) / B.topla_(w, 1)) @ P["W_y"]
        tur_beklenen = B.sabit(np.full((b, 1), float(K), np.float32))
    ek = {"tur": tur_beklenen, "adres": a}
    if kayit:
        iz["y"] = B.np_(y)
    return y, ek


# ---------------------------------------------------------------- kayıp
def puanla(B, P, y, aday):
    """aday: sözcük kimlikleri (n,). Çıkış (b, n) kosinüs × ölçek."""
    Ea = B.gom(P["E"], aday)
    return OLCEK * (B.birim(y) @ B.takas(B.birim(Ea), 0, 1))


def capraz(B, skor, hedef_sira):
    """hedef_sira: (b,) aday listesindeki indis."""
    b, n = skor.shape
    oh = np.zeros((b, n), np.float32)
    oh[np.arange(b), np.asarray(hedef_sira)] = 1.0
    return B.ortalama(B.logsumexp(skor, 1) - B.topla_(skor * B.sabit(oh), 1))


def adres_dengesi(B, a, msk_np):
    """Adreslerin tek bölgeye çökmesine karşı küçük ceza (KL(kullanım || düzgün))."""
    n = float(msk_np.sum()) + 1e-6
    u = B.topla_(B.topla_(a, 0), 0) / n + 1e-6
    R = u.shape[-1]
    return B.topla_(u * B.log(u * R))
