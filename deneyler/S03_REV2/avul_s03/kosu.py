"""AVUL S03 · Yürütücü. Aşamalar: ortam → veri ve sınav mühürü → eşlik ve
zaman denetimi → eğitim (devam edebilir) → geliştirme ile rakip kilidi →
temiz sınav süreçleri → tanı süreçleri → bağımsız puanlama → rapor → TAMAM.

Defter bu dosyadaki baslat() işlevini çağırır. Prova ve testler aynı işlevi
NumPy arka ucu ve sahte Drive diziniyle çağırır.
"""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

from . import dunya as D
from . import egitim as G
from . import kayit as K
from . import model as M
from . import plan as PL
from . import puan as PU
from . import veri as VR

KOD_KOK = Path(__file__).resolve().parents[1]


def kod_ozeti():
    h = hashlib.sha256()
    for p in sorted((KOD_KOK / "avul_s03").glob("*.py")):
        h.update(p.name.encode()); h.update(p.read_bytes())
    return h.hexdigest()


def yaz_ekran(*a):
    print(*a, flush=True)


# ============================================================ ortam
def ortam(arka, izin_cpu=False):
    bilgi = dict(python=sys.version.split()[0], numpy=np.__version__, arka=arka)
    try:
        import scipy
        bilgi["scipy"] = scipy.__version__
    except Exception:
        bilgi["scipy"] = None
    if arka == "torch":
        import torch
        bilgi["torch"] = torch.__version__
        bilgi["cuda"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            p = torch.cuda.get_device_properties(0)
            bilgi.update(gpu=p.name, gpu_bellek_gb=round(p.total_memory / 2 ** 30, 2))
        elif not izin_cpu:
            raise RuntimeError("GPU bulunamadı. Çalışma zamanı türünü T4 GPU yapın. CPU'ya sessiz geçiş yapılmaz.")
    du = shutil.disk_usage("/content" if Path("/content").exists() else "/")
    bilgi["disk_bos_gb"] = round(du.free / 2 ** 30, 1)
    try:
        bilgi["ram_gb"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30, 1)
    except Exception:
        pass
    return bilgi


def arka_uc(ad):
    if ad == "torch":
        from . import ops_torch as B
    else:
        from . import ops_np as B
    return B


# ============================================================ veri ve sınav
def indir(hedef, url=VR.URL):
    import urllib.request
    hedef = Path(hedef)
    if hedef.exists():
        return hedef
    gecici = hedef.with_suffix(".indiriliyor")
    with urllib.request.urlopen(url, timeout=120) as r, open(gecici, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(gecici, hedef)
    return hedef


def veri_asamasi(calisma, kaynak_yol, kisa=False, havuz=4096):
    calisma = Path(calisma)
    ham = Path(kaynak_yol).read_bytes()
    kaynak_sha = K.sha(ham)
    del ham
    tanim, kok, say, cok = VR.sozluk(kaynak_yol)
    sonuc = dict(kaynak_sha256=kaynak_sha, kaynak_ayni=kaynak_sha == VR.REFERANS, okuma=say,
                 cok_anlamli_baslik=sum(1 for v in cok.values() if v > 1))
    veriler, bolucular = {}, {}
    for kip in ("kok_ek", "kok"):
        v, b = VR.hazirla(tanim, kok, kip=kip, havuz=havuz)
        veriler[kip], bolucular[kip] = v, b
        sonuc[kip] = v["gosterge"]
    del tanim
    # Sınav metni iki kipte aynıdır. Ortak havuz yalnız kapsam raporuna girer.
    sozk = {k: set(v["sozcuk"]) for k, v in veriler.items()}
    havuzk = {k: set(v["sozcuk"][3:3 + v["n_aday"]]) for k, v in veriler.items()}
    ortak_soz = sozk["kok_ek"] & sozk["kok"]
    ortak_havuz = havuzk["kok_ek"] & havuzk["kok"]
    sinavlar = {}
    for bolum, tohum in (("sinav", PL.SINAV_AYAR["sinav_tohum"]), ("gelistirme", PL.SINAV_AYAR["gelistirme_tohum"])):
        mad, rap = D.uret(bolum, tohum, bolucular["kok_ek"], ortak_soz, ortak_havuz, kisa=kisa)
        ek = []
        if bolum == "sinav":
            for m_ in mad:
                if m_["aile"] == "D2" and m_["dunya"] == 0:
                    for j, c in enumerate(D.soru_cesitle(m_)):
                        ek.append(dict(m_, metin=c["metin"], cevap=c["cevap"], aile="C_SORU", grup=m_["grup"] + f"_q{j}", dunya=0, diger=[]))
        sinavlar[bolum] = (mad + ek, rap)
        sonuc["dunya_" + bolum] = rap
    # Mühür: sayısal girdiler ve anahtarlar ayrı dosyalar
    dosyalar = {}
    for kip, v in veriler.items():
        sozcuk = v["sozcuk"]
        ix = {w: i for i, w in enumerate(sozcuk)}
        U = ix["<bilinmeyen>"]
        for bolum, (mad, _) in sinavlar.items():
            g, a = D.mühürle(mad, bolucular[kip], ix, U, PL.SINAV_AYAR["karistirma_tohum"])
            dosyalar[f"sinav/D_{bolum}_{kip}.json"] = g
            dosyalar[f"anahtar/D_{bolum}_{kip}.json"] = a
            if bolum == "sinav":
                # Soru tek başına: yalnız son cümle (dış kestirme denetimi)
                yal = []
                for x in g:
                    m_ = a[x["id"]]
                    soru = m_["metin"].split(".")[-1].strip()
                    yal.append(dict(id=x["id"], s=[ix.get(w, U) for w in bolucular[kip].dizi(soru)]))
                dosyalar[f"sinav/D_yalniz_soru_{kip}.json"] = yal
                dosyalar[f"sinav/es_{kip}.json"] = D.es_plani({k: a_ for k, a_ in a.items() if a_["aile"] == "D2"})
        for ad in ("sinav", "gelistirme", "yeni", "ezber"):
            g, a = [], {}
            for j, r in enumerate(v[ad]):
                kim = f"A{ad[0]}{j:05d}"
                g.append(dict(id=kim, s=r["s"]))
                a[kim] = dict(hedef=(r["hedef"] + 3) if "hedef" in r else r["hedef_kim"], grup=r["grup"], bilinmeyen=r.get("bilinmeyen", 0))
            dosyalar[f"sinav/anlam_{ad}_{kip}.json"] = g
            dosyalar[f"anahtar/anlam_{ad}_{kip}.json"] = a
        dosyalar[f"veri/egitim_{kip}.json"] = dict(rows=v["rows"], n_aday=v["n_aday"], V=len(sozcuk))
        dosyalar[f"agirlik/sozcuk_{kip}.json"] = sozcuk
        yeni_ek = sorted({r["hedef_kim"] for r in v["yeni"]})
        dosyalar[f"sinav/aday_{kip}.json"] = list(range(3, 3 + v["n_aday"]))
        dosyalar[f"sinav/aday_genis_{kip}.json"] = list(range(3, 3 + v["n_aday"])) + [i for i in yeni_ek if i >= 3 + v["n_aday"]]
    sonuc["sizinti"] = sizinti_raporu(veriler, sinavlar, dosyalar)
    ozetler = {}
    for ad, icerik in dosyalar.items():
        b = VR.kod(icerik)
        (calisma / ad).parent.mkdir(parents=True, exist_ok=True)
        K.atomik_yaz(calisma / ad, b)
        ozetler[ad] = K.sha(b)
    sonuc["muhur"] = ozetler
    sonuc["veri_ozeti"] = K.sha(json.dumps({k: v for k, v in ozetler.items() if not k.startswith("anahtar")}, sort_keys=True).encode())
    return sonuc


def sizinti_raporu(veriler, sinavlar, dosyalar):
    """Eğitim, geliştirme ve sınav arasında metin, yakın kopya, cevap ve sıra sızıntısı."""
    out = {}
    v = veriler["kok_ek"]
    egit5 = set()
    for _, s in v["rows"]:
        for i in range(len(s) - 4):
            egit5.add(tuple(s[i:i + 5]))
    for bolum in ("sinav", "gelistirme"):
        g = dosyalar[f"sinav/D_{bolum}_kok_ek.json"]
        a = dosyalar[f"anahtar/D_{bolum}_kok_ek.json"]
        ortak = sum(any(tuple(x["s"][i:i + 5]) in egit5 for i in range(len(x["s"]) - 4)) for x in g)
        cevap_girdide = sum(a[x["id"]]["cevap_id"] in x["s"] for x in g)
        sira = [a[x["id"]]["cevap_id"] for x in g]
        rho = float(np.corrcoef(np.arange(len(sira)), np.argsort(np.argsort(sira)))[0, 1]) if len(sira) > 2 else None
        uz = collections.Counter(len(x["s"]) for x in g)
        out["D_" + bolum] = dict(madde=len(g), egitim_5gram_ortak_madde=int(ortak), cevap_girdide=int(cevap_girdide),
                                  dosya_sirasi_cevap_rho=rho, uzunluk_ozet=[min(uz), max(uz)] if uz else None,
                                  bilinmeyen_iceren=sum(a[x["id"]]["bilinmeyen"] > 0 for x in g))
    # Dünyalar geliştirme ve sınav arasında ortak sözcük grubu kullanıyor mu?
    gs = {m["cevap"] for m in sinavlar["gelistirme"][0]}
    ss = {m["cevap"] for m in sinavlar["sinav"][0]}
    out["gelistirme_sinav_ortak_cevap"] = sorted(gs & ss)
    for kip, vv in veriler.items():
        for b in ("sinav", "gelistirme"):
            g = dosyalar[f"sinav/D_{b}_{kip}.json"]
            a = dosyalar[f"anahtar/D_{b}_{kip}.json"]
            aday = set(dosyalar[f"sinav/aday_{kip}.json"])
            gr = [u for (f,_),u in PU.d_gruplari(a, [x["id"] for x in g]).items() if f == "D2"]
            def denetim(u):
                v = [a[g[i]["id"]] for i,_ in u]
                return (all(z["cevap_id"] in aday for z in v), all(z["bilinmeyen"] == 0 for z in v),
                        len(set(tuple(g[i]["s"]) for i,_ in u)) == 3)
            ged = [denetim(u) for u in gr]
            out["D2_"+b+"_"+kip] = dict(grup=len(gr), uc_cevap_havuzda=sum(x[0] for x in ged),
                tum_girdi_bilinen=sum(x[1] for x in ged), uc_farkli_girdi=sum(x[2] for x in ged),
                birlikte_mumkun=sum(all(x) for x in ged))
            if not gr or not all(x[2] for x in ged):
                raise ValueError(f"{kip} {b} D2 sayısal girdileri ayırt edilemiyor.")
        tr = {tuple(s) for _, s in vv["rows"]}
        out["anlam_" + kip] = dict(sinavda_egitim_birebir=sum(tuple(r["s"]) in tr for r in vv["sinav"]),
                                   gelistirmede_egitim_birebir=sum(tuple(r["s"]) in tr for r in vv["gelistirme"]),
                                   cevap_girdide=sum((r["hedef"] + 3) in r["s"] for r in vv["sinav"]))
    return out


def jyukle(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ============================================================ eğitim
def kol_ayari(ad):
    cfg, kip, bas, kural, n, panel = PL.KOLLAR[ad]
    c = M.ayar(**{k: v for k, v in cfg.items() if k in M.VARSAYILAN})
    return c, kip, bas, kural, n, panel


def egit_kol(B, kayit, calisma, ad, tohum, arka, olcek=None, kesinti=None, sure_kontrol=600):
    cfg, kip, bas, kural, _, _ = kol_ayari(ad)
    if olcek:
        cfg.update({k: v for k, v in olcek.get("cfg", {}).items() if k in cfg})
    v = jyukle(calisma / f"veri/egitim_{kip}.json")
    sozcuk = jyukle(calisma / f"agirlik/sozcuk_{kip}.json")
    veri_ = dict(rows=[tuple(r) for r in v["rows"]], n_aday=v["n_aday"], sozcuk=sozcuk)
    if kural == "s03_rastgele_etiket":
        g = np.random.default_rng(tohum + 3)
        h = [i for i, _ in veri_["rows"]]
        g.shuffle(h)
        veri_["rows"] = [(hh, s) for hh, (_, s) in zip(h, veri_["rows"])]
    V = len(sozcuk)
    E0 = VR.baslangic(bas, tohum, V, cfg["d"], veri_["rows"], v["n_aday"])
    anahtar = f"{ad}_{tohum}"
    ka = dict(PL.EGITIM)
    if olcek:
        ka.update(olcek.get("egitim", {}))
    if kural == "s02" and arka == "torch":
        return _egit_s02(B, kayit, calisma, ad, tohum, veri_, E0, ka, anahtar)
    if kural == "s02":
        kural = "s03"   # CPU provası: özgün PyTorch yok; aktarılmış S02 S03 kuralıyla eğitilir (etiketli)
    baslat_tohum = tohum + 1000 if kural == "s03_eskopya" else tohum
    eg = G.Egitici(B, cfg, veri_, tohum, ka=ka, E0=E0, kol=ad, sure_kontrol=sure_kontrol)
    if baslat_tohum != tohum:
        Pn = M.baslat(cfg, V, baslat_tohum, E=E0)
        for k_, p in eg.P.items():
            B.yaz(p, Pn[k_])
        eg.ilk_ozet = G.ozet_agirlik(B, eg.P)
    d, ad_ck = kayit.kontrol_oku(anahtar)
    if d is not None:
        eg.yukle(d)
        yaz_ekran(f"  ↻ {anahtar}: {ad_ck} kaydından devam · tur {eg.tur + 1}, paket {eg.paket}")

    def kayitci(e, neden):
        kayit.kontrol_yaz(anahtar, e.durum())
        kayit.nabiz()
    eg.kayitci = kayitci
    eg.nabiz = kayit.nabiz
    t0 = time.perf_counter()
    durum = eg.egit(dur_sonra=kesinti)
    if durum == "kesildi":
        kayit.kontrol_yaz(anahtar, eg.durum())
        return dict(durum="kesildi")
    ham = G.paketle(B, eg.P)
    kayit.yaz(f"agirlik/{anahtar}.npz", ham)
    bilgi = dict(kol=ad, tohum=tohum, kip=kip, baslangic=bas, kural=kural if PL.KOLLAR[ad][3] != "s02" else "s02 (CPU: S03 kuralıyla aktarım)",
                 cfg=cfg, parametre=M.parametre_sayisi({k: B.np_(p) for k, p in eg.P.items()}),
                 parametre_sozcuksuz=M.parametre_sayisi({k: B.np_(p) for k, p in eg.P.items()}, True),
                 disk_bayt=len(ham), maliyet=eg.maliyet, ilk_ozet=eg.ilk_ozet, son_ozet=G.ozet_agirlik(B, eg.P),
                 agirlik_sha=K.sha(ham), duvar_s=time.perf_counter() - t0, arka=arka)
    if arka == "torch":
        import torch
        if torch.cuda.is_available():
            bilgi["gpu_tepe_bellek_mb"] = round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)
            torch.cuda.reset_peak_memory_stats()
    kayit.yaz(f"egitim/{anahtar}.json", K.jkod(dict(bilgi, iz=eg.iz)))
    return dict(durum="bitti", **bilgi)


def _egit_s02(B, kayit, calisma, ad, tohum, veri_, E0, ka, anahtar):
    from . import s02_ozgun as S
    import torch
    import io as _io
    son = [time.monotonic()]

    def kayitci(durum, neden):
        if neden == "tur" or time.monotonic() - son[0] > 600:
            import io as _io
            buf = _io.BytesIO(); torch.save(durum, buf)
            kayit.s02_yaz(anahtar, buf.getvalue())
            son[0] = time.monotonic()
    durum = None
    ck = kayit.s02_oku(anahtar)
    if ck is not None:
        durum = torch.load(_io.BytesIO(ck), weights_only=True, map_location="cpu")
    t0 = time.perf_counter()
    m, iz = S.egit(veri_["rows"], E0, tohum, ka["tur_sayisi"], ka["grup"], cihaz=B.CIHAZ, kayitci=kayitci, durum=durum)
    P = S.durum_port(m)
    import io as _io
    buf = _io.BytesIO(); np.savez(buf, **P); ham = buf.getvalue()
    kayit.yaz(f"agirlik/{anahtar}.npz", ham)
    bilgi = dict(kol=ad, tohum=tohum, kip="kok", kural="s02 özgün", parametre=int(sum(v.size for v in P.values())),
                 parametre_sozcuksuz=int(sum(v.size for k, v in P.items() if k != "E")), disk_bayt=len(ham),
                 duvar_s=time.perf_counter() - t0, agirlik_sha=K.sha(ham), cfg=M.ayar(mimari="S02", d=E0.shape[1]), arka="torch")
    kayit.yaz(f"egitim/{anahtar}.json", K.jkod(dict(bilgi, iz=iz)))
    return dict(durum="bitti", **bilgi)


# ============================================================ sınav süreçleri
SINAV_KUMELERI = ["D_sinav", "D_gelistirme", "D_yalniz_soru", "anlam_sinav", "anlam_gelistirme", "anlam_yeni", "anlam_ezber"]


def sinav_dizini(kok, ad):
    d = Path(kok) / ad
    if d.exists():
        if d.is_symlink() or not (d.parent / ".avul_s03_gecici").is_file():
            raise RuntimeError("Geçici sınav dizini sahipliği doğrulanamadı")
        shutil.rmtree(d)
    d.mkdir(parents=True)
    (d.parent / ".avul_s03_gecici").write_text("")
    return d


def surec(dizin, kip, arka, kod_kok):
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "CUDA_VISIBLE_DEVICES", "LD_LIBRARY_PATH", "SYSTEMROOT")}
    env.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    r = subprocess.run([sys.executable, "-E", "-s", "-m", "avul_s03.sinav", str(dizin), kip, arka], cwd=str(kod_kok),
                       env=env, capture_output=True, text=True, timeout=6 * 3600)
    if r.returncode != 0:
        raise RuntimeError(f"Sınav süreci başarısız ({kip}): {r.stderr[-3000:]}")
    m = json.loads(r.stdout.strip().splitlines()[-1])
    if not m["ayni"] or m["yasak_modul"]:
        raise ValueError("Çıkarım ağırlıkları veya yüklenen modüller değişmiş")
    for k,dos in [("model","agirlik.npz"), ("girdi","girdi.json"), ("aday","aday.json"), ("cikti","cikti.npz")]:
        if m[k] != K.sha((Path(dizin) / dos).read_bytes()):
            raise ValueError("Sınav mührü bozulmuş " + dos)
    return m


def temiz_kod_kopyasi(hedef):
    """Sınav süreçleri için yalnız çıkarım kodu. veri/dunya/puan/kayit/kosu kopyalanmaz."""
    hedef = Path(hedef)
    if hedef.exists():
        if hedef.is_symlink() or not (hedef / ".avul_s03_gecici").is_file():
            raise RuntimeError("Sınav kodu dizini sahipliği doğrulanamadı")
        shutil.rmtree(hedef)
    (hedef / "avul_s03").mkdir(parents=True)
    for ad in ("__init__.py", "model.py", "ops_np.py", "ops_torch.py", "s02_port.py", "sinav.py", "okuyucu.py"):
        shutil.copy2(KOD_KOK / "avul_s03" / ad, hedef / "avul_s03" / ad)
    (hedef / ".avul_s03_gecici").write_text("")
    return hedef


def egitim_ayari(kayit, anahtar):
    """Eğitimde gerçekten kullanılan ayar (ölçekli provalar dahil)."""
    return jyukle(kayit.yerel / f"egitim/{anahtar}.json")["cfg"]


def sinav_kos(kayit, calisma, gecici, kod, ad, tohum, kume, arka, kip_soz):
    anahtar = f"{ad}_{tohum}"
    d = sinav_dizini(gecici, f"{anahtar}_{kume}")
    shutil.copy2(kayit.yerel / f"agirlik/{anahtar}.npz", d / "agirlik.npz")
    cfg = egitim_ayari(kayit, anahtar)
    (d / "ayar.json").write_text(json.dumps(cfg))
    shutil.copy2(calisma / f"sinav/{kume}_{kip_soz}.json", d / "girdi.json")
    aday = "aday_genis" if kume == "anlam_yeni" else "aday"
    shutil.copy2(calisma / f"sinav/{aday}_{kip_soz}.json", d / "aday.json")
    m = surec(d, "sinav", arka, kod)
    kayit.yaz(f"tahmin/{anahtar}_{kume}.npz", (d / "cikti.npz").read_bytes())
    kayit.yaz(f"tahmin/{anahtar}_{kume}_muhur.json", (d / "cikti_muhur.json").read_bytes())
    shutil.rmtree(d)
    return m


def tani_kos(kayit, calisma, gecici, kod, ad, tohum, arka, kip_soz):
    anahtar = f"{ad}_{tohum}"
    d = sinav_dizini(gecici, f"{anahtar}_tani")
    shutil.copy2(kayit.yerel / f"agirlik/{anahtar}.npz", d / "agirlik.npz")
    (d / "ayar.json").write_text(json.dumps(egitim_ayari(kayit, anahtar)))
    shutil.copy2(calisma / f"sinav/D_sinav_{kip_soz}.json", d / "girdi.json")
    shutil.copy2(calisma / f"sinav/aday_{kip_soz}.json", d / "aday.json")
    shutil.copy2(calisma / f"sinav/es_{kip_soz}.json", d / "es.json")
    m = surec(d, "tani", arka, kod)
    kayit.yaz(f"tani/{anahtar}.npz", (d / "cikti.npz").read_bytes())
    kayit.yaz(f"tani/{anahtar}_muhur.json", (d / "cikti_muhur.json").read_bytes())
    shutil.rmtree(d)
    return m


def iz_kos(kayit, calisma, gecici, kod, ad, tohum, arka, kip_soz, kimlikler):
    anahtar = f"{ad}_{tohum}"
    d = sinav_dizini(gecici, f"{anahtar}_iz")
    shutil.copy2(kayit.yerel / f"agirlik/{anahtar}.npz", d / "agirlik.npz")
    (d / "ayar.json").write_text(json.dumps(egitim_ayari(kayit, anahtar)))
    shutil.copy2(calisma / f"sinav/D_sinav_{kip_soz}.json", d / "girdi.json")
    shutil.copy2(calisma / f"sinav/aday_{kip_soz}.json", d / "aday.json")
    (d / "iz_kimlik.json").write_text(json.dumps(kimlikler))
    surec(d, "iz", arka, kod)
    kayit.yaz(f"tani/{anahtar}_iz.npz", (d / "cikti.npz").read_bytes())
    shutil.rmtree(d)


# ============================================================ puanlama
def _E(kayit, anahtar):
    with np.load(kayit.yerel / f"agirlik/{anahtar}.npz", allow_pickle=False) as f:
        return f["E"].copy()


def _tahmin(kayit, anahtar, kume):
    with np.load(kayit.yerel / f"tahmin/{anahtar}_{kume}.npz", allow_pickle=False) as f:
        return {k: f[k].copy() for k in f.files}


def esli_fark(x,y,tx,ty):
    if len(set(tx)) != len(tx) or len(set(ty)) != len(ty):
        raise ValueError("Yinelenen tohum")
    ortak = sorted(set(tx) & set(ty))
    if not ortak:
        raise ValueError("Ortak tohum yok")
    return dict(PU.bootstrap_fark(x[[tx.index(t) for t in ortak]],y[[ty.index(t) for t in ortak]]), tohumlar=ortak)


def en_guclu_fark(x, *rakipler, tekrar=PU.BOOT):
    """Her örneklemede aynı grup indisleriyle en iyi rakibi yeniden seç."""
    a = np.asarray((x, *rakipler), dtype=float)
    if a.ndim != 3 or min(a.shape) == 0:
        raise ValueError("Eksik kıyas grubu")
    m = a.mean(1)
    rng = np.random.default_rng(51207)
    farklar = []
    for bas in range(0, tekrar, 250):
        i = rng.integers(0,m.shape[1],(min(tekrar-bas,250),m.shape[1]))
        u = m[:,i].mean(2)
        farklar.extend(u[0] - u[1:].max(0))
    tf = a[0].mean(1) - a[1:].mean(2).max(0)
    return dict(fark=float(m[0].mean()-m[1:].mean(1).max()), ci=np.quantile(farklar,[.025,.975]).tolist(),
                tohum_fark=tf.tolist(),pozitif_tohum=int((tf>0).sum()))


def puanla(kayit, calisma, kollar, tohumlar):
    """Önce geliştirme ile rakip kilitlenir, sonra sınav anahtarı açılır."""
    sonuc = dict(anlam={}, D={}, rakip=None)
    # 1 · Geliştirme ve rakip kilidi
    gel = {}
    for ad in PL.BASIT_RAKIPLER:
        if ad not in kollar:
            continue
        kip = kol_ayari(ad)[1]
        a = jyukle(calisma / f"anahtar/D_gelistirme_{kip}.json")
        g = jyukle(calisma / f"sinav/D_gelistirme_{kip}.json")
        ids = [x["id"] for x in g]
        oran, madde, anlam = [], [], []
        ga = jyukle(calisma / f"anahtar/anlam_gelistirme_{kip}.json")
        gg = jyukle(calisma / f"sinav/anlam_gelistirme_{kip}.json")
        ag = set(jyukle(calisma / f"sinav/aday_{kip}.json"))
        for t in tohumlar[ad]:
            T = _tahmin(kayit, f"{ad}_{t}", "D_gelistirme")
            aile, _ = PU.d_olcu(T["ilk"], a, ids, [x["s"] for x in g])
            oran.append(aile.get("D2", {}).get("grup", np.zeros(1)).mean())
            madde.append(aile.get("D2", {}).get("madde", np.zeros(1)).mean())
            ta = _tahmin(kayit, f"{ad}_{t}", "anlam_gelistirme")["ilk"]
            if len(ta) != len(gg):
                raise ValueError("Geliştirme tahmin sayısı uyuşmuyor")
            anlam.append(sum(int(p) == ga[x["id"]]["hedef"] and int(p) in ag and ga[x["id"]]["bilinmeyen"] == 0 for p,x in zip(ta,gg)) / max(1,len(gg)))
        gel[ad] = tuple(float(np.mean(z)) for z in (oran, madde, anlam))
    sira = sorted(gel, key=lambda k: (-gel[k][0], -gel[k][1], -gel[k][2], PL.BASIT_RAKIPLER.index(k)))
    rakip = sira[0] if sira else None
    kilit = dict(rakip=rakip, gelistirme=gel, kural=PL.KARAR["rakip_secimi"], zaman=K.zaman())
    kayit.yaz("sonuc/rakip_kilidi.json", K.jkod(kilit))
    sonuc["rakip"] = kilit
    # 2 · Sınav anahtarı ancak şimdi açılır
    for ad in kollar:
        kip = kol_ayari(ad)[1]
        for kume in ("anlam_sinav", "anlam_gelistirme", "anlam_yeni", "anlam_ezber"):
            a = jyukle(calisma / f"anahtar/{kume}_{kip}.json")
            g = jyukle(calisma / f"sinav/{kume}_{kip}.json")
            aday = np.array(jyukle(calisma / f"sinav/{'aday_genis' if kume == 'anlam_yeni' else 'aday'}_{kip}.json"))
            sat = []
            for t in tohumlar[ad]:
                T = _tahmin(kayit, f"{ad}_{t}", kume)
                E = _E(kayit, f"{ad}_{t}")
                hedef = np.array([a[x["id"]]["hedef"] for x in g])
                r, _ = PU.siralar(T["y"], E, aday, hedef)
                kapsam = np.isin(hedef, aday) & np.array([a[x["id"]]["bilinmeyen"] == 0 for x in g], dtype=bool)
                o = PU.anlam_olcu(r, T["ilk"], hedef, [x["s"] for x in g], kapsam, len(aday))
                o["tutarlilik_hatasi"] = int(((T["ilk"] == hedef) != (r == 1))[kapsam].sum())
                tam = np.array([a[x["id"]]["bilinmeyen"] == 0 for x in g]) & kapsam
                o["tam_bilinen"] = PU.anlam_olcu(r[tam], T["ilk"][tam], hedef[tam], [x["s"] for x, k in zip(g, tam) if k], kapsam[tam], len(aday)) if tam.any() else None
                sat.append(o)
            sonuc["anlam"].setdefault(ad, {})[kume] = sat
        a = jyukle(calisma / f"anahtar/D_sinav_{kip}.json")
        g = jyukle(calisma / f"sinav/D_sinav_{kip}.json")
        ids = [x["id"] for x in g]
        satir = {}
        havuz = set(jyukle(calisma / f"sinav/aday_{kip}.json"))
        gr = PU.d_gruplari(a,ids)
        sirali = [gr[key] for key in sorted(gr,key=lambda z: hashlib.sha256(z[1].encode()).hexdigest()) if key[0]=="D2"]
        uygun = np.array([all(PU._uygun(a[ids[i]],havuz) for i,_ in u) for u in sirali],dtype=bool)
        satir["_D2_kapsam"] = dict(tum=len(sirali), uygun=int(uygun.sum()), dogru=[])
        for t in tohumlar[ad]:
            T = _tahmin(kayit, f"{ad}_{t}", "D_sinav")
            aile, dogru = PU.d_olcu(T["ilk"], a, ids, [x["s"] for x in g])
            satir["_D2_kapsam"]["dogru"].append(int(aile["D2"]["grup"][uygun].sum()))
            Ty = _tahmin(kayit, f"{ad}_{t}", "D_yalniz_soru")
            aile_y, _ = PU.d_olcu(Ty["ilk"], a, ids, [x["s"] for x in g])
            for f, v in aile.items():
                satir.setdefault(f, dict(grup=[], madde=[], kopya=[], sabit=[], yalniz_soru_grup=[]))
                for k_ in ("grup", "madde", "kopya", "sabit"):
                    satir[f][k_].append(v[k_])
                satir[f]["yalniz_soru_grup"].append(aile_y[f]["grup"])
            cs = [i for i, k in enumerate(ids) if a[k]["aile"] == "C_SORU"]
            satir.setdefault("_C_SORU_madde", []).append(float(dogru[cs].mean()) if cs else None)
            # Tur kullanımı aileye göre (Paket C)
            tur = collections.defaultdict(list)
            for i, k in enumerate(ids):
                tur[a[k]["aile"]].append(float(T["tur"][i]))
            satir.setdefault("_tur", []).append({f: float(np.mean(v)) for f, v in tur.items()})
        sonuc["D"][ad] = satir
    # 3 · Eşleştirilmiş kıyaslar
    def grup(ad, f="D2"):
        return np.array(sonuc["D"][ad][f]["grup"]) if ad in sonuc["D"] and f in sonuc["D"][ad] else None
    kiyas = {}
    hepsi_sifir = all((grup(k) is None or grup(k).sum() == 0) for k in kollar if PL.KOLLAR[k][5] == "birincil")
    if rakip and grup("S03_ANA") is not None and grup(rakip) is not None:
        f = esli_fark(grup("S03_ANA"),grup(rakip),tohumlar["S03_ANA"],tohumlar[rakip])
        kiyas["ana"] = dict(f, karar=PU.karar_ana(f, hepsi_sifir, PL.KARAR), rakip=rakip)
    for a_, b_ in [("S03_ANA", "S02_YENIDEN"), ("S03_ANA", "S03_OZET"), ("S03_ANA", "S03_YILDIZ"), ("S03_ANA", "S03_ILETISIMSIZ"),
                   ("S03_ANA", "S03_MERKEZSIZ"), ("S03_ANA", "S03_SABIT_KAPI"), ("S03_ANA", "S03_IKI_B"), ("S03_ANA", "S03_RASTGELE_CIZGE"),
                   ("S03_ANA", "HAVUZ"), ("S03_ANA", "DUZ"), ("S03_ANA", "S03_KOMSU"), ("S03_ANA", "S03_KOK"), ("S03_ANA", "S03_ESKOPYA"),
                   ("S03_ANA_B", "S03_ANA"), ("S03_ANA_B", "S03_ANA_C")]:
        if grup(a_) is not None and grup(b_) is not None:
            kiyas[f"{a_}-{b_}"] = esli_fark(grup(a_),grup(b_),tohumlar[a_],tohumlar[b_])
    if all(grup(k) is not None for k in ("S03_ANA", "S03_IKI_B", "S03_RASTGELE_CIZGE")):
        g3, g2, gr = grup("S03_ANA"), grup("S03_IKI_B"), grup("S03_RASTGELE_CIZGE")
        if not (tohumlar["S03_ANA"] == tohumlar["S03_IKI_B"] == tohumlar["S03_RASTGELE_CIZGE"]):
            raise ValueError("Geometri tohumları eşleşmiyor")
        f = en_guclu_fark(g3, g2, gr)
        kiyas["geometri"] = dict(f, karar="OLUMLU" if f["ci"][0] is not None and f["ci"][0] > 0 else ("GÖREV BAŞARISIZ" if hepsi_sifir else "DESTEKLENMEDİ"))
    sonuc["kiyas"] = kiyas
    sonuc["hepsi_sifir"] = hepsi_sifir
    # 4 · Kolay kestirmeler (yalnız dış denetim; öğrenciye girmez)
    if "S03_ANA" in kollar and tohumlar.get("S03_ANA"):
        a = jyukle(calisma / "anahtar/D_sinav_kok_ek.json")
        g = jyukle(calisma / "sinav/D_sinav_kok_ek.json")
        ids = [x["id"] for x in g]
        aday = np.array(jyukle(calisma / "sinav/aday_kok_ek.json"))
        E = _E(kayit, f"S03_ANA_{tohumlar['S03_ANA'][0]}")
        ks = PU.kisayollar(a, ids, [x["s"] for x in g], E, aday, 1)
        tab = {}
        for ad_, tah in ks.items():
            aile, _ = PU.d_olcu(tah, a, ids, [x["s"] for x in g], aday)
            tab[ad_] = {f: dict(tam_grup=int(v["grup"].sum()), grup=int(len(v["grup"])), madde=float(v["madde"].mean())) for f, v in aile.items()}
        en_iyi = max((k_ for k_ in tab if k_.startswith("konum_")), key=lambda k_: tab[k_].get("D2", {}).get("madde", 0))
        sonuc["kestirme"] = dict(tablo=tab, en_iyi_konum=en_iyi,
                                 not_="Konum kopyasında en iyi konum sonradan seçildi: iyimser üst sınırdır. Ortalama, S03_ANA ilk tohumunun sözcük tablosuyla hesaplandı.")
    return sonuc


def tani_puanla(kayit, calisma, ad, tohumlar, sonuc):
    kip = kol_ayari(ad)[1]
    a = jyukle(calisma / f"anahtar/D_sinav_{kip}.json")
    es = jyukle(calisma / f"sinav/es_{kip}.json")
    aday = np.array(jyukle(calisma / f"sinav/aday_{kip}.json"))
    out = []
    cfg = kol_ayari(ad)[0]
    for t in tohumlar:
        cfg = egitim_ayari(kayit, f"{ad}_{t}")
        p = kayit.yerel / f"tani/{ad}_{t}.npz"
        if not p.exists():
            continue
        with np.load(p, allow_pickle=False) as f:
            T = {k: f[k].copy() for k in f.files}
        E = _E(kayit, f"{ad}_{t}")
        m = PU.mudahale_olcu(T, a, es, E, aday, None)
        if cfg["mimari"] == "S03":
            m["yayilim"] = PU.yayilim_olcu(T, M.komsuluk(cfg["topoloji"], cfg["R"], cfg["topo_tohum"]))
        out.append(m)
    karar = {}
    if out and "oku0_es" in out[0]:
        def diziler(k):
            return np.array([o[k]["kayma_dizisi"] for o in out],dtype=float)
        es_d = diziler("oku0_es")
        kayma = PU.bootstrap_oran(es_d)
        ilg = PU.bootstrap_fark(es_d,diziler("oku0_ilgisiz"))
        grp = PU.bootstrap_fark(es_d,diziler("oku0_ilgisiz_grup"))
        geri = max(o["oku0_geri"]["en_buyuk_fark"] for o in out)
        ana = np.asarray(sonuc["D"][ad]["D2"]["grup"])
        mutlak = PU.bootstrap_oran(ana)
        def arti(rap):
            return rap["ci"][0] is not None and rap["ci"][0] > 0
        karar = dict(kosul1=ad=="S03_ANA" and arti(mutlak) and sonuc["kiyas"].get("ana",{}).get("karar") == "OLUMLU",
                     kosul2=arti(kayma) and geri < 1e-5, kosul3=arti(ilg) and arti(grp), geri_en_buyuk_fark=geri,
                     mutlak_d2=mutlak, es_kayma=kayma, fark_ilgisiz=ilg, fark_ilgisiz_grup=grp)
        karar["mekanizma"] = "DESTEKLENDİ" if all(karar["kosul"+str(i)] for i in (1,2,3)) else "GÖSTERİLEMEDİ"
        if ad == "S03_ANA":
            g = [np.asarray([o["d2_grup"][isim] for o in out]) for isim in ("taban","merkez_sabit","merkez_rastgele","merkez_havuz")]
            f = en_guclu_fark(*g)
            uygun = np.array_equal(g[0],ana)
            karar["taban_eslesmesi"] = uygun
            if not uygun:
                karar["mekanizma"] = "HESAPLANAMADI"
            sonuc["kiyas"]["merkez"] = dict(f,karar=("HESAPLANAMADI" if not uygun else ("OLUMLU" if arti(f) else "DESTEKLENMEDİ")))
    return dict(tohum=out, karar=karar)


def iz_ornekleri(kayit, calisma, ad, tohum):
    """Önceden tanımlı kural: grup kimliğinin sha256 sırasına göre ilk başarı, ilk başarısızlık
    ve eş içerik değişiminde kararı değişmeyen ilk çift."""
    kip = kol_ayari(ad)[1]
    a = jyukle(calisma / f"anahtar/D_sinav_{kip}.json")
    g = jyukle(calisma / f"sinav/D_sinav_{kip}.json")
    T = _tahmin(kayit, f"{ad}_{tohum}", "D_sinav")
    ids = [x["id"] for x in g]
    gr = PU.d_gruplari(a, ids)
    sec = {}
    for (f, gid), v in sorted(gr.items(), key=lambda x: hashlib.sha256(x[0][1].encode()).hexdigest()):
        if f != "D2":
            continue
        i0 = v[0][0]
        ok = all(int(T["ilk"][i]) == a[ids[i]]["cevap_id"] and a[ids[i]]["bilinmeyen"] == 0 for i, _ in v)
        if ok and "basari" not in sec:
            sec["basari"] = ids[i0]
        if not ok and "basarisizlik" not in sec:
            sec["basarisizlik"] = ids[i0]
    p = kayit.yerel / f"tani/{ad}_{tohum}.npz"
    if p.exists():
        es = jyukle(calisma / f"sinav/es_{kip}.json")
        with np.load(p, allow_pickle=False) as f:
            tb, ess = f["taban"], f["oku0_es"] if "oku0_es" in f.files else None
        if ess is not None:
            E = _E(kayit, f"{ad}_{tohum}")
            aday = np.array(jyukle(calisma / f"sinav/aday_{kip}.json"))
            Ea = PU._birim(E[aday])
            i0 = (PU._birim(tb[:, 0]) @ Ea.T).argmax(1)
            i1 = (PU._birim(ess) @ Ea.T).argmax(1)
            sira = sorted(range(len(es)), key=lambda j: es[j]["h"])
            for j in sira:
                if i0[j] == i1[j]:
                    sec["degismeyen"] = es[j]["a"]
                    break
    for k in ("basari", "basarisizlik", "degismeyen"):
        sec.setdefault(k, None)
    return sec


# ============================================================ eşlik ve zaman
def eslik_denetimi(V=60):
    """NumPy ve PyTorch arka uçlarının aynı ağırlıkla aynı kaybı ve gradyanı vermesi (float64)."""
    from . import ops_np as BN
    from . import ops_torch as BT
    import torch
    sonuc = {}
    BN.ayarla_tur(np.float64); BT.ayarla_tur(np.float64)
    try:
        for ad in ("S03_ANA", "S03_OZET", "S03_IKI_B", "S03_RASTGELE_CIZGE", "S03_SABIT_KAPI", "S03_MERKEZSIZ", "S03_ILETISIMSIZ", "HAVUZ", "DUZ", "S02_YENIDEN"):
            cfg = kol_ayari(ad)[0]
            cfg = dict(cfg, d=16, h=12, hq=4) if cfg["mimari"] != "S02" else dict(cfg, d=16)
            Pn = M.baslat(cfg, V, 5)
            g = np.random.default_rng(3)
            X = g.integers(3, V, (5, 9)); uz = np.array([9, 4, 7, 6, 2])
            for i, u in enumerate(uz):
                X[i, u:] = 0
            hedef = g.integers(0, 10, 5); aday = np.arange(3, 13)
            ka = dict(G.KAYIP_AYAR)
            out = []
            for B in (BN, BT):
                P = {k: B.parametre(v.astype(np.float64)) for k, v in Pn.items()}
                kay, _ = G.adim_kaybi(B, P, cfg, X, uz, hedef, aday, ka, np.random.default_rng(1), V)
                B.geri_yay(kay)
                out.append((float(B.np_(kay)), {k: np.asarray(B.np_(B.gradyan(p)), np.float64) for k, p in P.items() if B.gradyan(p) is not None}))
            fk = abs(out[0][0] - out[1][0])
            fg = max(float(np.abs(out[0][1][k] - out[1][1][k]).max() / (np.abs(out[0][1][k]).max() + 1e-12)) for k in out[0][1])
            sonuc[ad] = dict(kayip_farki=fk, en_buyuk_bagil_gradyan_farki=fg, gecti=bool(fk < 1e-8 and fg < 1e-6))
        # Özgün S02 sınıfı ile aktarım
        from . import s02_ozgun as S
        torch.manual_seed(0)
        E = torch.randn(V, 16, dtype=torch.float64) * 0.1
        E[:2] = 0
        m = S.AvulAlan(E).double().to(BT.CIHAZ).eval()
        P = {k: BN.parametre(v.astype(np.float64)) for k, v in S.durum_port(m).items()}
        g = np.random.default_rng(4)
        X = g.integers(3, V, (4, 8)); uz = np.array([8, 3, 5, 6])
        with torch.no_grad():
            q = m(torch.as_tensor(X, device=BT.CIHAZ), torch.as_tensor(uz, device=BT.CIHAZ)).cpu().numpy()
        from . import s02_port
        y, _ = s02_port.ileri(BN, P, X, uz)
        yv = BN.np_(y); yv = yv / np.linalg.norm(yv, axis=-1, keepdims=True)
        f = float(np.abs(yv - q).max())
        sonuc["S02_ozgun_aktarim"] = dict(en_buyuk_fark=f, gecti=bool(f < 1e-6))
    finally:
        BN.ayarla_tur(np.float32); BT.ayarla_tur(np.float32)
    return sonuc


def ayirt_edilebilirlik(B, calisma, kollar, olcek=None, n=24):
    """Eğitimden önce, rastgele başlangıçta: ağ eş dünyaları birbirinden ayırabiliyor mu?
    Ayıramayan mimari (örn. sıradan bağımsız havuzlama) D görevinde yapısal olarak kördür."""
    out = {}
    for ad in kollar:
        cfg, kip = kol_ayari(ad)[:2]
        if olcek:
            cfg.update({k: v for k, v in olcek.get("cfg", {}).items() if k in cfg})
        g = {x["id"]: x["s"] for x in jyukle(calisma / f"sinav/D_gelistirme_{kip}.json")}
        a = jyukle(calisma / f"anahtar/D_gelistirme_{kip}.json")
        es = D.es_plani({k: v for k, v in a.items() if v["aile"] == "D2"})[:n]
        V = len(jyukle(calisma / f"agirlik/sozcuk_{kip}.json"))
        P = {k: B.parametre(v) for k, v in M.baslat(cfg, V, 1).items()}
        f = []
        for e in es:
            X, uz = G.doldur([g[e["a"]], g[e["b"]]])
            y, _ = M.ileri(B, P, X, uz, cfg)
            y = B.np_(y)
            f.append(float(np.abs(y[0] - y[1]).max()))
        out[ad] = dict(en_kucuk=min(f) if f else None, ortanca=float(np.median(f)) if f else None,
                       kor=bool(f and max(f) < 1e-5))
    return out


def zaman_kalibrasyonu(B, calisma, kollar, adim=6, olcek=None):
    tah = {}
    for ad in kollar:
        cfg, kip, bas, kural, _, _ = kol_ayari(ad)
        if olcek:
            cfg.update({k: v for k, v in olcek.get("cfg", {}).items() if k in cfg})
        v = jyukle(calisma / f"veri/egitim_{kip}.json")
        soz = jyukle(calisma / f"agirlik/sozcuk_{kip}.json")
        veri_ = dict(rows=[tuple(r) for r in v["rows"][:adim * PL.EGITIM["grup"]]], n_aday=v["n_aday"], sozcuk=soz)
        eg = G.Egitici(B, cfg, veri_, 1, ka=dict(PL.EGITIM, tur_sayisi=1))
        t0 = time.perf_counter()
        eg.egit()
        B.zamanla_es()
        s = (time.perf_counter() - t0) / max(1, eg.maliyet["adim"])
        tam_adim = PL.EGITIM["tur_sayisi"] * int(np.ceil(len(v["rows"]) / PL.EGITIM["grup"]))
        tah[ad] = dict(adim_s=s, egitim_s=s * tam_adim, adim_sayisi=tam_adim)
    return tah


# ============================================================ rapor
def rapor_yaz(kayit, sonuc, tani, maliyet, veri_bilgisi, eslik, ortam_, run_id, kollar, tohumlar):
    from . import rapor
    md, csv_, ozet = rapor.uret(sonuc, tani, maliyet, veri_bilgisi, eslik, ortam_, run_id, kollar, tohumlar)
    kayit.yaz("sonuc/rapor.md", md.encode("utf-8"))
    kayit.yaz("sonuc/eslesmis.csv", csv_.encode("utf-8"))
    kayit.yaz("sonuc/ozet_kimliksiz.json", K.jkod(ozet))
    return md


def sunucu_teyidi(kayit, beklenen, drive_disk):
    """Colab: Drive önbelleği boşaltılıp ayrılır, yeniden bağlanır, dosyalar yeniden okunur.
    Bu, dosya sisteminden geri okumadan daha güçlüdür ama Google'ın bağımsız onayı değildir."""
    try:
        from google.colab import drive as gdrive
        gdrive.flush_and_unmount()
        time.sleep(5)
        gdrive.mount(str(Path(drive_disk).parent), force_remount=True)
        uy = [g for g in beklenen if not (kayit.drive / g).exists() or K.sha((kayit.drive / g).read_bytes()) != K.sha((kayit.yerel / g).read_bytes())]
        return "yeniden bağlama sonrası okuma: " + ("eşleşti" if not uy else f"{len(uy)} dosya eşleşmedi")
    except Exception as h:
        return f"denenemedi ({type(h).__name__})"


# ============================================================ ana akış
def baslat(kayit_istegi=None, girdi=input, arka="torch", calisma="/content/avul_s03_rev2_calisma", kaynak=None,
           drive_disk="/content/drive/MyDrive", baglayici=None, kollar=None, olcek=None, kisa_sinav=False,
           izin_cpu=False, sure_butcesi_dk=170, kesinti=None, indirme_kok="/content", ikincil=True, havuz=None):
    """Tek giriş noktası. kayit_istegi None ise tek E/H sorusu sorulur."""
    t_bas = time.monotonic()
    istek = K.sor(girdi) if kayit_istegi is None else bool(kayit_istegi)
    yaz_ekran("Kayıt tercihi:", "E · Drive" if istek else "H · yalnız yerel ZIP")
    ort = ortam(arka, izin_cpu)
    yaz_ekran("Ortam:", json.dumps(ort, ensure_ascii=False))
    B = arka_uc(arka)
    calisma = Path(calisma)
    calisma.mkdir(parents=True, exist_ok=True)
    # Drive önce (E ise): eğitime geçmeden bağla, yaz, geri oku.
    drive_kok = None
    bizim_baglanti = False
    if istek:
        try:
            disk, bizim_baglanti = K.drive_bagla(drive_disk, baglayici)
            drive_kok = K.drive_hedef(disk)
            drive_kok.mkdir(parents=True, exist_ok=True)
            test = drive_kok / (".avul_s03_deneme_" + os.urandom(4).hex())
            K.atomik_yaz(test, b"AVUL S03 yazma denemesi")
            test.unlink()
            yaz_ekran("DRIVE HAZIR · yazma ve geri okuma başarılı ·", str(drive_kok))
        except Exception as h:
            raise RuntimeError(f"Drive hazırlanamadı ({type(h).__name__}: {h}). Uzun iş başlatılmadı. "
                               "Yerel kurtarma için hücreyi yeniden çalıştırıp H yanıtı verebilirsiniz.") from h
    # Veri
    yerlesik = kaynak is None
    if kaynak is None:
        yaz_ekran("Kaynak indiriliyor (Kaikki Türkçe Vikisözlük dökümü) ...")
        kaynak = indir(Path(indirme_kok) / "avul_s03_rev2_tr.gz")
    yaz_ekran("Veri hazırlanıyor ve sınav mühürleniyor ...")
    t0 = time.perf_counter()
    vb = veri_asamasi(calisma, kaynak, kisa=kisa_sinav, havuz=havuz or PL.VERI["havuz"])
    vb["sure_s"] = time.perf_counter() - t0
    if not vb["kaynak_ayni"] and not yerlesik:
        yaz_ekran("UYARI · Kaynak özeti S02'den farklı. Yeni sürüm olarak kaydediliyor; S02 sayılarıyla doğrudan karşılaştırmayın.")
    if yerlesik and not vb["kaynak_ayni"]:
        raise RuntimeError("Sözlük sürümü değişmiş. Karşılaştırma için veri yeniden denetlenmeli. Eğitim başlamadı.")
    p = PL.plan()
    if olcek:
        p["olcek"] = olcek
    p["fiili"] = dict(havuz=havuz or PL.VERI["havuz"], kisa_sinav=kisa_sinav, kaynak=vb["kaynak_sha256"], sure_butcesi_dk=sure_butcesi_dk)
    po = PL.ozet(p)
    tum = list(kollar or [k for k, v in PL.KOLLAR.items() if v[5] == "birincil" or ikincil])
    toh = {k: PL.TOHUMLAR[:PL.KOLLAR[k][4]] if not olcek or "tohum" not in olcek else olcek["tohum"][:PL.KOLLAR[k][4]] for k in tum}
    kap = vb["sizinti"]["D2_sinav_kok_ek"]
    yaz_ekran("D2 · tüm dünya grupları",kap["grup"],"· üç cevabı da kapsamda olan",kap["birlikte_mumkun"])
    # Depolama uyarısı bir tahmindir. Bir son tablo ve iki kontrol noktası (E, m, v).
    tablo = sum(7 * 4 * vb[PL.KOLLAR[k][1]]["sozcuk"] * (olcek or {}).get("cfg",{}).get("d",PL.KOLLAR[k][0]["d"]) * len(toh[k]) for k in tum)
    yaz_ekran(f"Tam panel sözcük tabloları ve iki ara kayıt yaklaşık {tablo/1e9:.2f} GB / kopya. Diğer ağırlıklar ve sonuçlar ek yer kaplar.")
    run_id, kimlik = K.run_kimligi(kod_ozeti(), po, vb["veri_ozeti"], toh, arka)
    kayit = K.Kayit(calisma / "kosular", run_id, kimlik, drive_kok)
    devam = kayit.basla(po, dict(surum=PL.SURUM, donanim=ort, kollar=tum, tohumlar=toh, kaynak=vb["kaynak_sha256"], arka=arka))
    try:
        yaz_ekran(("DEVAM · " if devam else "YENİ KOŞU · ") + f"run_id {run_id}")
        if kayit.tamamlandi():
            yaz_ekran("Bu koşu daha önce tamamlanmış. İkinci kez puanlanmadı. Sonuçlar:", str(kayit.drive or kayit.yerel))
            if not istek:
                zip_indir(kayit,indirme_kok)
            return dict(run_id=run_id, durum="önceden tamam")
        # Veri dosyalarını koşu dizinine al (anahtarlar dahil; sınav süreçleri görmez)
        for ad in sorted(vb["muhur"]):
            yerel = kayit.yerel / ad
            if not kayit.geri_al(ad, vb["muhur"][ad]):
                kayit.yaz(ad, (calisma / ad).read_bytes(), sessiz=True)
            elif K.sha(yerel.read_bytes()) != vb["muhur"][ad]:
                raise RuntimeError("Mühürlü dosya değişmiş: " + ad + ". Uyumsuz kayıtlar karıştırılmaz.")
        kayit.yaz("karar.json", K.jkod(dict(plan=p, ozet=po)))
        kayit.yaz("sonuc/veri.json", K.jkod({k: v for k, v in vb.items() if k != "muhur"}))
        durum = jyukle(kayit.yerel / "DURUM.json") if (kayit.yerel / "DURUM.json").exists() else dict(asama="basladi", biten=[], hata=[])
        durum.setdefault("biten", []); durum.setdefault("hata", [])

        def isaretle(is_):
            if is_ not in durum["biten"]:
                durum["biten"].append(is_)
            kayit.durum(durum)
        def var(is_, *dosyalar):
            if is_ not in durum["biten"]:
                return False
            if all(kayit.geri_al(g) for g in dosyalar):
                return True
            durum["biten"].remove(is_)
            return False

        try:
            # Eşlik ve zaman (yalnız T4)
            if arka == "torch" and not var("eslik", "sonuc/eslik.json"):
                yaz_ekran("Eşlik denetimi: NumPy ve PyTorch arka uçları ...")
                es_ = eslik_denetimi()
                kayit.yaz("sonuc/eslik.json", K.jkod(es_))
                if not all(v["gecti"] for v in es_.values()):
                    raise RuntimeError("Arka uç eşliği tutmadı: " + json.dumps(es_))
                yaz_ekran("  eşlik geçti")
                isaretle("eslik")
            if not var("ayirt", "sonuc/ayirt_edilebilirlik.json"):
                kayit.yaz("sonuc/ayirt_edilebilirlik.json", K.jkod(ayirt_edilebilirlik(B, kayit.yerel, tum, olcek)))
                isaretle("ayirt")
            if not var("zaman", "sonuc/zaman.json"):
                kal = zaman_kalibrasyonu(B, kayit.yerel, [k for k in tum if PL.KOLLAR[k][3] != "s02" or arka != "torch"][:20], olcek=olcek)
                top = sum(kal[k]["egitim_s"] * len(toh[k]) for k in kal)
                yaz_ekran(f"Zaman kalibrasyonu: yaklaşık eğitim süresi ≈ {top / 60 * 1.5:.0f} dk (özgün S02, sınavlar ve tanılar hariç, 1,5 güvenlik payıyla)")
                kayit.yaz("sonuc/zaman.json", K.jkod(dict(kollar=kal, toplam_egitim_s=top)))
                isaretle("zaman")
            # Eğitim
            maliyet = {}
            kosul_kollar = []
            kod = temiz_kod_kopyasi(calisma / "okuyucu_kod")
            gecici = calisma / "gecici_sinav"
            for ad in tum:
                for t in toh[ad]:
                    is_ = f"egit:{ad}:{t}"
                    if var(is_, f"agirlik/{ad}_{t}.npz", f"egitim/{ad}_{t}.json"):
                        continue
                    durum["biten"] = [i for i in durum["biten"] if not i.startswith((f"sinav:{ad}:{t}:",f"tani:{ad}:{t}"))]
                    if PL.KOLLAR[ad][5] == "ikincil" and (time.monotonic() - t_bas) / 60 > sure_butcesi_dk:
                        durum["hata"].append(dict(is_=is_, neden="süre bütçesi; ikincil sırada kaldı"))
                        kayit.durum(durum)
                        continue
                    yaz_ekran(f"Eğitim · {ad} · tohum {t}")
                    try:
                        r = egit_kol(B, kayit, kayit.yerel, ad, t, arka, olcek=olcek, kesinti=kesinti)
                    except FloatingPointError as h:
                        durum["hata"].append(dict(is_=is_, neden=str(h)))
                        kayit.durum(durum)
                        continue
                    if r["durum"] == "kesildi":
                        kayit.durum(dict(durum, asama="kesildi", son=is_))
                        return dict(run_id=run_id, durum="kesildi", kayit=kayit)
                    isaretle(is_)
            eksik_is = [f"egit:{a}:{t}" for a in tum for t in toh[a] if f"egit:{a}:{t}" not in durum["biten"]]
            if any(PL.KOLLAR[i.split(":")[1]][5]=="birincil" for i in eksik_is) or len(eksik_is) == sum(map(len,toh.values())):
                kayit.durum(dict(durum,asama="eksik"))
                kayit.bitir(["karar.json","sonuc/veri.json"],eksik_is=eksik_is)
                zip_indir(kayit,indirme_kok,kurtar=True)
                return dict(run_id=run_id,durum="KISMI",eksik_is=eksik_is)
            # Sınavlar
            for ad in tum:
                kip = kol_ayari(ad)[1]
                for t in toh[ad]:
                    if f"egit:{ad}:{t}" in eksik_is:
                        continue
                    for kume in SINAV_KUMELERI:
                        is_ = f"sinav:{ad}:{t}:{kume}"
                        if var(is_, f"tahmin/{ad}_{t}_{kume}.npz", f"tahmin/{ad}_{t}_{kume}_muhur.json"):
                            continue
                        sinav_kos(kayit, kayit.yerel, gecici, kod, ad, t, kume, arka, kip)
                        isaretle(is_)
                    if ad not in kosul_kollar:
                        kosul_kollar.append(ad)
            tohum_var = {ad: [t for t in toh[ad] if f"egit:{ad}:{t}" not in eksik_is] for ad in kosul_kollar}
            # Tanılar (ana kol ve iki karşılaştırma)
            for ad in ("S03_ANA", "S03_OZET", "S03_YILDIZ", "S02_YENIDEN"):
                if ad not in tohum_var:
                    continue
                for t in tohum_var[ad]:
                    is_ = f"tani:{ad}:{t}"
                    if var(is_, f"tani/{ad}_{t}.npz", f"tani/{ad}_{t}_muhur.json"):
                        continue
                    tani_kos(kayit, kayit.yerel, gecici, kod, ad, t, arka, kol_ayari(ad)[1])
                    isaretle(is_)
            # Puan
            yaz_ekran("Puanlama: önce geliştirme ile rakip kilidi, sonra sınav anahtarı ...")
            sonuc = puanla(kayit, kayit.yerel, kosul_kollar, tohum_var)
            tani = {ad: tani_puanla(kayit, kayit.yerel, ad, tohum_var[ad], sonuc) for ad in ("S03_ANA", "S03_OZET", "S03_YILDIZ", "S02_YENIDEN") if ad in tohum_var}
            if "S03_ANA" in tohum_var and tohum_var["S03_ANA"]:
                t0_ = tohum_var["S03_ANA"][0]
                sec = iz_ornekleri(kayit, kayit.yerel, "S03_ANA", t0_)
                kim = [v for v in sec.values() if v]
                if kim:
                    iz_kos(kayit, kayit.yerel, gecici, kod, "S03_ANA", t0_, arka, "kok_ek", kim)
                sonuc["iz_ornekleri"] = dict(kural="grup sha256 sırasıyla ilk başarı, ilk başarısızlık, oku0_es ile değişmeyen ilk karar", secim=sec)
            for ad in kosul_kollar:
                for t in tohum_var[ad]:
                    maliyet[f"{ad}_{t}"] = {k: v for k, v in jyukle(kayit.yerel / f"egitim/{ad}_{t}.json").items() if k != "iz"}
                    m_ = jyukle(kayit.yerel / f"tahmin/{ad}_{t}_D_sinav_muhur.json")
                    maliyet[f"{ad}_{t}"]["sinav_ornek_ms"] = 1000 * m_["sure_s"] / max(1, m_["n"])
            kayit.yaz("sonuc/sonuc.json", json.dumps(sonuc, default=K._jsonla,ensure_ascii=False,allow_nan=False).encode("utf-8"))
            kayit.yaz("sonuc/tani.json", K.jkod(tani))
            kayit.yaz("sonuc/maliyet.json", K.jkod(maliyet))
            eslik_ = jyukle(kayit.yerel / "sonuc/eslik.json") if (kayit.yerel / "sonuc/eslik.json").exists() else None
            rapor_yaz(kayit, sonuc, tani, maliyet, vb, eslik_, ort, run_id, kosul_kollar, tohum_var)
            okuyucu = []
            for py in sorted((kod / "avul_s03").glob("*.py")):
                ad_py="okuyucu/avul_s03/"+py.name
                kayit.yaz(ad_py,py.read_bytes(),sessiz=True)
                okuyucu.append(ad_py)
            isaretle("puan")
            beklenen = okuyucu + list(vb["muhur"]) + ["karar.json", "KIMLIK.json", "BASLADI.json"]
            beklenen += ["sonuc/"+ad_ for ad_ in ("rapor.md","eslesmis.csv","ozet_kimliksiz.json","sonuc.json","tani.json","maliyet.json","rakip_kilidi.json","veri.json","ayirt_edilebilirlik.json","zaman.json")]
            if arka == "torch":
                beklenen.append("sonuc/eslik.json")
            for a in tum:
                for t in toh[a]:
                    key = f"{a}_{t}"
                    beklenen.extend([f"agirlik/{key}.npz",f"egitim/{key}.json"])
                    for kume in SINAV_KUMELERI:
                        beklenen.extend([f"tahmin/{key}_{kume}.npz",f"tahmin/{key}_{kume}_muhur.json"])
                    if a in ("S03_ANA", "S03_OZET", "S03_YILDIZ", "S02_YENIDEN"):
                        beklenen.extend([f"tani/{key}.npz",f"tani/{key}_muhur.json"])
            if "S03_ANA" in tohum_var and kim:
                beklenen.append(f"tani/S03_ANA_{t0_}_iz.npz")
            sunucu = None
            kayit.esitle()
            if istek and baglayici is None and not bizim_baglanti:
                sunucu = "Önceden bağlı Drive korunuyor. Yalnız dosya sistemi doğrulandı."
                yaz_ekran(sunucu)
            if istek and baglayici is None and bizim_baglanti and not eksik_is and not kayit.bekleyen:
                sunucu = sunucu_teyidi(kayit, beklenen, drive_disk)
                yaz_ekran("Sunucu teyidi:", sunucu)
                if not sunucu.endswith(": eşleşti"):
                    eksik_is.append("Drive yeniden bağlama teyidi")
            durum_ad, icerik = kayit.bitir(beklenen, sunucu, eksik_is=eksik_is)
            yaz_ekran(f"SON DURUM · {durum_ad} · {run_id}")
            if durum_ad == "TAMAM" and istek:
                yaz_ekran("Drive dosyaları geri okundu ·",kayit.drive)
            elif durum_ad != "TAMAM":
                yaz_ekran("Koşu veya kayıt eksik. Yerel ZIP dosyasını saklayın.")
            if not istek or durum_ad != "TAMAM":
                zip_indir(kayit,indirme_kok,kurtar=durum_ad != "TAMAM")
            return dict(run_id=run_id, durum=durum_ad, kayit=kayit, sonuc=sonuc, tani=tani)
        except (Exception, KeyboardInterrupt) as h:
            iz = traceback.format_exc()
            kayit.hata(iz)
            kayit.durum(dict(durum, asama="hata", hata_metni=str(h)[:500]))
            try:
                zip_indir(kayit,indirme_kok,kurtar=True)
            except Exception:
                pass
            raise

    finally:
        kayit.kapat()


def zip_indir(kayit,kok,kurtar=False):
    z = kayit.zip(kok,icerme=() if kurtar else ("kurtarma",))
    yaz_ekran("Yerel ZIP:", z)
    try:
        from google.colab import files
        files.download(str(z))
    except Exception:
        yaz_ekran("ZIP yerel dosyalar bölümünde.")
