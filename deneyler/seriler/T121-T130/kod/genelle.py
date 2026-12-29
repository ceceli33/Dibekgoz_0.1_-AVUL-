"""T127 ve T128. Yerel, mühürlü eğitim ve içerikten sınıflandırma."""
import hashlib
import io
import json
import os
import random
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo
from scipy import ndimage as ndi
from scipy.fft import dct
from sklearn.datasets import load_digits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "T111-T120" / "kod"))
import duyu
import fsdd
import web_veri
import yeni_ses

PEOPLE = ("lucas", "jackson", "george", "theo", "yweweler", "nicolas")
MODES = ("enerji", "ogrenen", "parlaklik", "bicim")
HEADER = struct.Struct("<4sBBH")


def check(ok, msg="Denetim başarısız"):
    if not ok:
        raise ValueError(msg)


def identity(x):
    # Kodun sınıf kestiriminde bu alanı kullanması engellenir.
    if isinstance(x, bytes):
        data = x
    elif x.ndim == 1:  # RMS normalleştirilmiş ses, modelin giriş noktası
        data = np.asarray(x, dtype="<f8").tobytes()
    else:
        data = np.asarray(x, dtype="u1").tobytes()
    return hashlib.blake2b(data, digest_size=8, person=b"T127-identity").digest()


def spectral(x, scale=1.):
    # Yalnız ilgili dalga kullanılır. Kişi ya da küme istatistiği yok.
    x = np.asarray(x, float)
    check(x.ndim == 1 and 256 <= len(x) <= 16384 and np.ptp(x) > 0)
    x = x / np.max(np.abs(x))
    x = np.pad(x, (0, (200-len(x)) % 80))
    windows = np.lib.stride_tricks.sliding_window_view(x, 200)[::80]
    power = (windows**2).mean(axis=1)
    valid = np.flatnonzero(power >= power.max() * .001)
    sl = slice(max(0, valid[0]-1), valid[-1]+2)
    y = x - .97*np.r_[0., x[:-1]]
    frames = np.lib.stride_tricks.sliding_window_view(y, 200)[::80][sl]
    spectrum = np.abs(np.fft.rfft(frames * np.hanning(200), 512)) ** 2
    freq = np.fft.rfftfreq(512, 1/8000)
    # Alt ve orta frekansları kaydır, Nyquist sınırını sabit tut.
    z = np.interp(freq, [0, 2300, 4000], [0, 2300*scale, 4000])
    mel = np.log1p(z / 700.)
    cut = np.linspace(np.log1p(70/700), np.log1p(3900/700), 26)
    h = np.maximum(0., 1 - np.abs(mel[:, None]-cut[1:-1])/(cut[1]-cut[0]))
    e = spectrum @ (h / h.sum(axis=0))
    logmel = np.log(np.maximum(e, e.max()*1e-6))
    cep = dct(logmel, norm="ortho", axis=1)[:, 1:13]
    cep -= .45 * cep.mean(axis=0, keepdims=True)
    cep *= np.sqrt(np.arange(1, 13))
    # Parça başına enerji ölçeğini bastır. Zaman eksenini eşit sekize böl.
    cep /= np.maximum(1e-6, np.linalg.norm(cep, axis=1, keepdims=True))
    t = np.arange(len(cep))[:, None]
    p = np.linspace(0, len(cep), 9)
    overlap = np.maximum(0, np.minimum(t+1, p[1:]) - np.maximum(t, p[:-1]))
    values = ((overlap.T @ cep) / overlap.sum(axis=0)[:, None]).ravel()
    return values / max(1e-9, np.linalg.norm(values))


def fit_sound(data):
    x = np.stack([spectral(audio, factor)
                  for audio, _ in data for factor in (.90, 1., 1.10)])
    y = np.repeat([label for _, label in data], 3)
    z = np.column_stack([x, np.ones(len(x))])
    r = np.eye(z.shape[1]) * .50
    r[-1, -1] = 0.
    w = np.linalg.solve(z.T @ z + r, z.T @ (np.eye(10)[y] - .1))
    # Ortak çarpan argmax'ı etkilemez, ayrı gerçek sayı katsayısı gerekmiyor.
    return np.rint(w * (127 / abs(w).max())).astype("i1").tobytes()


def _ink(x):
    if type(x) is not bytes:
        # Kenar ile işaret arasındaki kontrast, kutupsallıktan bağımsız.
        a = np.asarray(x, dtype=float)
        edge = np.r_[a[0], a[-1], a[:, 0], a[:, -1]]
        return np.abs(a - np.median(edge))
    lum = duyu.png(x).astype(float)
    with Image.open(io.BytesIO(x)) as im:
        alpha = np.asarray(im.convert("RGBA"), dtype=float)[:, :, 3]
    mask = alpha >= 128
    if mask.mean() < .40:
        return alpha
    # Dolu zeminde en baskın iç renkten ayrılan, çerçeveye yapışmayan
    # açık veya koyu bileşenin büyüklüğünü ve merkezini birlikte değerlendir.
    core = ndi.binary_erosion(mask, iterations=max(1, min(mask.shape)//30))
    center = np.array(lum.shape) / 2
    median = np.median(lum[core])
    delta = lum - median
    threshold = max(18., np.std(delta[core]) * .65)
    candidates = []
    for sign in (-1, 1):
        labels, count = ndi.label((delta * sign > threshold) & mask, np.ones((3, 3)))
        for i in range(1, count + 1):
            comp = labels == i
            if (comp & ~core).any() or comp.sum() < 8:
                continue
            pos = np.argwhere(comp).mean(axis=0)
            radius = np.linalg.norm((pos - center) / center)
            candidates.append((comp.sum() / (1 + 4*radius), comp))
    if candidates:
        return max(candidates, key=lambda pair: pair[0])[1].astype(float)
    return np.abs(lum - np.median(lum[~mask] if (~mask).any() else lum))


def _box(a):
    v, u = np.nonzero(a > .14*a.max())
    check(len(v) > 0, "Boş ön plan")
    return a[v.min():v.max()+1, u.min():u.max()+1]


def shape(x):
    a = _box(_ink(x))
    a = a / a.max()
    # Ölçeklerden önce doğrusal eğimi kısmen kaldır. Eğim sınırı
    # eğik çizgiden oluşan rakamları tümüyle dikleştirmeyi önler.
    r, c = np.indices(a.shape)
    cr, cc = ndi.center_of_mass(a)
    slope = np.sum(a*(r-cr)*(c-cc)) / max(1e-8, np.sum(a*(r-cr)**2))
    shift = .50*np.clip(slope, -.55, .55)
    pad = int(np.ceil(abs(shift)*a.shape[0])) + 2
    b = np.pad(a, ((0, 0), (pad, pad)))
    r, c = np.indices(b.shape, dtype=float)
    b = _box(ndi.map_coordinates(b, [r, c + shift*(r-cr)], order=1))
    b = np.rint(255*b/b.max()).astype("u1")
    grid = Image.fromarray(b).resize((8, 8), Image.Resampling.BILINEAR)
    return duyu.piksel(np.asarray(grid))


def encode(x, mode):
    if mode in ("enerji", "ogrenen"):
        return yeni_ses.iz(x)
    if mode == "parlaklik":
        return duyu.piksel(duyu.png(x) if isinstance(x, bytes) else x)
    if mode == "bicim":
        return shape(x)
    raise ValueError(mode)


def fit(data, mode, seed):
    ordered = list(data)
    random.Random(seed).shuffle(ordered)
    check(mode in MODES and len(ordered) < 256)
    check(set(y for _, y in ordered) == set(range(10)))
    state = bytearray(HEADER.pack(b"G127", MODES.index(mode), len(ordered), 0))
    for x, y in ordered:
        state.extend(encode(x, mode))
        state.append(y)
        state.extend(identity(x))
    if mode == "ogrenen":
        state.extend(fit_sound(ordered))
    return bytes(state)


class Frozen:
    """Geçişten sonra yalnız bayt durumundan ve tek örnekten puan üretir."""
    def __init__(self, raw):
        magic, n, k, flags = HEADER.unpack_from(raw)
        check(magic == b"G127" and n < len(MODES) and flags == 0 and k > 0)
        self.mode = MODES[n]
        last = HEADER.size + 25*k
        check(len(raw) == last + (970 if self.mode == "ogrenen" else 0))
        self.keys, self.labels, self.ids = [], [], set()
        for p in range(HEADER.size, last, 25):
            self.keys.append(raw[p:p+16])
            self.labels.append(raw[p+16])
            self.ids.add(raw[p+17:p+25])
        check(len(self.ids) == k and set(self.labels) == set(range(10)))
        if self.mode == "ogrenen":
            self.w = np.frombuffer(raw[last:], "i1").reshape(97, 10)
        else:
            transform = yeni_ses._ac if self.mode == "enerji" else duyu.acik_piksel
            self.bank = np.stack([transform(b).ravel() for b in self.keys]).astype("i2")

    def predict(self, x):
        code = encode(x, self.mode)
        if self.mode == "ogrenen":
            scores = np.r_[spectral(x), 1.] @ self.w
            best = int(np.argmax(scores))
            tie = int((scores == scores[best]).sum() > 1)
        else:
            transform = yeni_ses._ac if self.mode == "enerji" else duyu.acik_piksel
            d = np.abs(self.bank - transform(code).ravel()).sum(axis=1)
            idx = int(np.argmin(d))
            best = self.labels[idx]
            tie = int(len({self.labels[i] for i in np.flatnonzero(d == d[idx])}) > 1)
        # Eşitlik yalnız seçimi yaptıktan sonra sorgulanır.
        return best, tie, code in self.keys, identity(x) in self.ids


def score(model, data):
    # Önce yalnız girdilerle karar ver. Sonra ölçme etiketlerini karşılaştır.
    pred = [model.predict(x) for x, _ in data]
    truth = [d for _, d in data]
    return {
        "n": len(pred),
        "dogru": sum(k[0] == d for k, d in zip(pred, truth)),
        "esit": sum(k[1] for k in pred),
        "kod_eslesme": sum(k[2] for k in pred),
        "eski": sum(k[3] for k in pred),
    }



def changed(x):
    """Sonradan eklenen denetim. Kaynağa yazmadan sunum değiştir."""
    if isinstance(x, bytes):
        meta = PngInfo()
        meta.add_text("control", "same pixels")
        buf = io.BytesIO()
        with Image.open(io.BytesIO(x)) as im:
            im.save(buf, format="PNG", pnginfo=meta)
        b = buf.getvalue()
        check(b != x and np.array_equal(duyu.png(x), duyu.png(b)))
        return b
    if x.ndim == 1:
        return x * .8
    return np.rint(x * .8).astype("u1")


def compare(train, test, methods, seed):
    # Fiziksel verinin ayrılığını kontrol et. Sekiz bayt tanığı sınıf
    # kestiriminden ayrı değerlendir, çakışmayı başarı olarak ele alma.
    def source(x):
        return hashlib.sha256(x if type(x) is bytes else x.tobytes()).digest()
    a = {source(x) for x, _ in train}
    b = {source(x) for x, _ in test}
    check(len(a) == len(train) and len(b) == len(test) and not a & b, "Örtüşen örnek")
    raw = {method: fit(train, method, seed) for method in methods}
    res = {}
    for method, packed in raw.items():
        model = Frozen(packed)
        ref = score(model, train)
        new = score(model, test)
        variant = score(model, [(changed(x), y) for x, y in train])
        k = len(train)
        parts = {"baslik": HEADER.size, "iz": 16*k, "sinif": k, "tanik": 8*k,
                 "agirlik": 970 if method == "ogrenen" else 0}
        check(sum(parts.values()) == len(packed))
        res[method] = {
            "bayt": dict(parts, toplam=len(packed)),
            "tekrar": ref,
            "farkli": new,
            "ek_donusum": variant,
            "sinif_gecti": 10*new["dogru"] >= 7*new["n"],
            "kod_gecti": 20*new["kod_eslesme"] <= new["n"],
            "eski_gecti": 20*new["eski"] <= new["n"] and ref["eski"] == ref["n"],
        }
    return res


def audio_panel(folder):
    methods = ("enerji", "ogrenen")

    def stream(who, idx):
        return [(duyu.wav(folder/f"{d}_{s}_{t}.wav"), d)
                for d in range(10) for s in who for t in idx]

    old = {}
    previous = stream(PEOPLE[:4], (7, 8))
    for speaker in PEOPLE[4:]:
        old[speaker] = compare(previous, stream([speaker], range(31, 39)), methods, 15031)
    folds = {}
    for i, speaker in enumerate(PEOPLE):
        others = [s for s in PEOPLE if s != speaker]
        check(speaker not in others)
        tr = stream(others, (7, 8))
        test = stream([speaker], range(39, 47))
        folds[speaker] = compare(tr, test, methods, 12700+i)
        print("T127", speaker, [folds[speaker][m]["farkli"]["dogru"] for m in methods], flush=True)
    total = {}
    for m in methods:
        total[m] = {key: sum(row[m]["farkli"][key] for row in folds.values())
                    for key in ("dogru", "n", "kod_eslesme", "eski", "esit")}
        total[m]["gecen_kisi"] = sum(row[m]["sinif_gecti"] for row in folds.values())
        total[m]["sinif_gecti"] = all(row[m]["sinif_gecti"] for row in folds.values())
        total[m]["eski_gecti"] = all(row[m]["eski_gecti"] for row in folds.values())
    return {"arsiv": fsdd.REV, "eski_panel": old, "kisiler": folds, "toplam": total}


def vision_panel():
    ds = load_digits()
    grids = [np.rint(ds.images[ds.target == j]*255/16).astype("u1") for j in range(10)]

    def digits(lo, hi):
        return [(grids[d][idx], d) for d in range(10) for idx in range(lo, hi)]

    modes = ("parlaklik", "bicim")
    a = compare(digits(8, 16), digits(96, 160), modes, 12800)
    known, query = web_veri.resimler()
    b = compare(list(zip(known, range(10))), list(zip(query, range(10))), modes, 12801)
    for source, row in (("UCI", a), ("Noto", b)):
        print("T128", source, [row[m]["farkli"]["dogru"] for m in modes], flush=True)
    return {"uci": a, "noto": b}


def run():
    audio = audio_panel(fsdd.recordings())
    visual = vision_panel()
    apps = [audio["kisiler"]["lucas"]["ogrenen"], visual["uci"]["bicim"], visual["noto"]["bicim"]]
    budget = sum(row["bayt"]["toplam"] for row in apps)
    return {
        "T127": audio,
        "T128": visual,
        "aday_bayt": budget,
        "8K": budget <= 8192,
        "sesten_gecti": audio["toplam"]["ogrenen"]["sinif_gecti"],
        "goruntuden_gecti": all(row["sinif_gecti"] for row in apps[1:]),
        "birebir_gecti": audio["toplam"]["ogrenen"]["eski_gecti"] and all(row["eski_gecti"] for row in apps[1:]),
    }


if __name__ == "__main__":
    result = run()
    path = Path(os.environ.get("AVUL130_OUT", ROOT / "sonuc")) / "genelle.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(result["T127"]["toplam"], result["aday_bayt"])
