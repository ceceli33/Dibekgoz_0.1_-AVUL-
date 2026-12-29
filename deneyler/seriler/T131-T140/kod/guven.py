"""T132–133. Duyunun eylem sonucuyla uyumunu, çevrimiçi öğrenen iki hız."""
from array import array
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from operator import index
from statistics import median
from math import exp, log, isfinite
from struct import Struct
from time import process_time_ns
from zlib import crc32
import json
import random


_PLAN = "14eb32092115634003f86cb6efe69735ba92b5f48cd58f3135c3d5fba5286025"
_FORMAT = Struct("<4s30f")
_ROOT = Path(__file__).resolve().parent


def _slot(k, b):
    k, b = index(k), index(b)
    if not (0 <= k < 5 and 0 <= b < 2):
        raise ValueError("Kanal 0–4, bağlam 0–1 olmalı.")
    return 3*(2*k+b)


def _prob(z):
    return 1./(1.+exp(-z))


def _limit(z):
    return min(4., max(-4., z))


class Guven:
    """Tek gösterge öğrenilir. Öngörü ve görülen eylem sonucu uyuştu mu?

    Her bağlamın beş kanalında ayrı bağlantılar bulunur. Etiket, eylem
    adayı ve kanalın dışarıdan atanmış bir güven sırası alınmaz.
    """
    def __init__(self):
        self._w = array('f', [0.])*30

    def olasilik(self, kanal: int, baglam: int) -> float:
        i = _slot(kanal, baglam)
        w = self._w
        a = _prob(w[i+2])
        return a*_prob(w[i]) + (1.-a)*_prob(w[i+1])

    def gozle(self, kanal: int, baglam: int, uyum: int):
        i = _slot(kanal, baglam)
        u = index(uyum)
        if u not in (0, 1):
            raise ValueError("Uyum 0 veya 1 olmalı.")
        w = self._w
        f = u - _prob(w[i])
        s = u - _prob(w[i+1])
        # Karar anındaki hatalar. Bu gözlemle değişmiş bir tahmin kullanılmaz.
        w[i] = _limit(.99*w[i] + .8*f)
        w[i+1] = _limit(.998*w[i+1] + .12*s)
        w[i+2] = _limit(.96*w[i+2] + 3*(s*s - f*f))

    def dump(self) -> bytes:
        raw = _FORMAT.pack(b"GU01", *self._w)
        return raw + crc32(raw).to_bytes(4, "little")

    @classmethod
    def restore(cls, raw: bytes):
        if (type(raw) is not bytes or len(raw) != 128 or raw[:4] != b"GU01"
                or crc32(raw[:-4]) != int.from_bytes(raw[-4:], 'little')):
            raise ValueError("Geçersiz güven kaydı.")
        _, *w = _FORMAT.unpack(raw[:-4])
        if not all(isfinite(a) and -4 <= a <= 4 for a in w):
            raise ValueError("Bağlantı değeri geçersiz.")
        g = cls()
        g._w = array('f', w)
        return g


# Bağımsız karşılaştırma kolları.
class Esit:
    def olasilik(self, k, b):
        return .5

    def gozle(self, k, b, u):
        pass


class Sayac:
    def __init__(self, keep=1.):
        self.qty = [0.]*10
        self.win = [0.]*10
        self.keep = keep

    def olasilik(self, k, b):
        return (self.win[k*2+b]+1)/(self.qty[k*2+b]+2)

    def gozle(self, k, b, u):
        i = 2*k+b
        self.qty[i] = self.keep*self.qty[i]+1
        self.win[i] = self.keep*self.win[i]+u


class TekHiz:
    def __init__(self, keep, step):
        self.w = array("f", [0.])*10
        self.keep, self.step = keep, step

    def olasilik(self, k, b):
        return _prob(self.w[2*k+b])

    def gozle(self, k, b, u):
        i = 2*k+b
        self.w[i] = _limit(self.keep*self.w[i]+self.step*(u-_prob(self.w[i])))


_METHOD = {
    "esit": Esit,
    "sayac": Sayac,
    "yakin_sayac": lambda: Sayac(.95),
    "baglamsiz": Guven,
    "hizli": lambda: TekHiz(.99, .8),
    "yavas": lambda: TekHiz(.998, .12),
    "ag": Guven,
}
_WINDOWS = {
    "duragan": {"son512": (512, 1024)},
    "ters": {"ilk32": (512, 544), "sonraki96": (544, 640),
             "ilk128": (512, 640), "son256": (768, 1024)},
    "hata30": {"son512": (512, 1024)},
    "ortak_dogru": {"son512": (512, 1024)},
    "ortak_ters": {"son512": (512, 1024)},
}


def _events(seed, case):
    """Gizli doğru yalnız değerlendirme tarafında kalır."""
    r = random.Random(seed)
    rates = [.90, .80, .50, .20, .10]
    r.shuffle(rates)
    for step in range(1024):
        b = step % 2
        bit = r.randrange(2)
        uniform = [r.random() for _ in range(5)]
        glitch = r.random() < .30
        if case in ("ortak_dogru", "ortak_ters"):
            signals = tuple(bit ^ (v >= .95) for v in uniform)
            actual = bit ^ (case == "ortak_ters")
            feedback = bit
        else:
            reverse = b ^ (case == "ters" and step >= 512)
            signals = tuple(bit ^ (v >= (1.-p if reverse else p)) for p, v in zip(rates, uniform))
            actual = bit
            feedback = bit ^ (case == "hata30" and glitch)
        yield b, signals, feedback, actual


def _choose(model, b, signals):
    # Yalnızca o ana kadarki model ve görünen işaretler.
    prob = tuple(model.olasilik(i, b) for i in range(5))
    z = sum((2*d-1)*log(p/(1.-p)) for p, d in zip(prob, signals))
    action = int(z > 0) if z else int(sum(signals) >= 3)
    return action, prob


def _learn(model, b, signals, action, reward):
    # Başka bir eylemin sonucu veya değerlendirme etiketi burada yok.
    for k, visible in enumerate(signals):
        prediction = int(visible == action)
        model.gozle(k, b, int(prediction == reward))


def _must(value, message):
    if not value:
        raise AssertionError(message)


class _Stats:
    def __init__(self):
        self.n = self.right = self.correct = self.reward = 0
        self.true_sq = self.seen_sq = 0.
        self.bins = [[0, 0., 0, 0] for _ in range(10)]

    def record(self, action, prob, signals, feedback, actual):
        self.n += 1
        self.right += int(action == actual)
        self.reward += int(action == feedback)
        for p, d in zip(prob, signals):
            target, seen = int(d == actual), int(d == feedback)
            self.correct += int((p >= .5) == target)
            self.true_sq += (p - target)**2
            self.seen_sq += (p - seen)**2
            cell = self.bins[min(9, int(10*p))]
            cell[0] += 1
            cell[1] += p
            cell[2] += target
            cell[3] += seen

    def add(self, other):
        self.n += other.n
        self.right += other.right
        self.reward += other.reward
        self.correct += other.correct
        self.true_sq += other.true_sq
        self.seen_sq += other.seen_sq
        for cell, source in zip(self.bins, other.bins):
            for i in range(4):
                cell[i] += source[i]

    def metrics(self, details=False):
        n = self.n
        score = {
            "karar": n, "dogru": self.right, "eylem": self.right/n,
            "odul": self.reward/n, "dogru_kanal": self.correct, "kanal": self.correct/(5*n),
            "brier": self.true_sq/(5*n), "brier_uyum": self.seen_sq/(5*n),
            "ece": sum(abs(c[1]-c[2]) for c in self.bins)/(5*n),
            "ece_uyum": sum(abs(c[1]-c[3]) for c in self.bins)/(5*n),
        }
        if details:
            score["araliklar"] = [[a, round(b, 8), c, d] for a, b, c, d in self.bins]
        return score


def _trial(method, events, case):
    model = _METHOD[method]()
    stats = {key: _Stats() for key in _WINDOWS[case]}
    trace = sha256()
    wire = Struct("<8B5d")
    for step, (context, x, seen, truth) in enumerate(events):
        b = 0 if method == "baglamsiz" else context
        if step == 512 and method in ("ag", "baglamsiz"):
            model = Guven.restore(model.dump())
        a, p = _choose(model, b, x)
        reward = int(a == seen)
        if case.startswith("ortak"):
            trace.update(wire.pack(context, *x, a, reward, *p))
        for window, (lo, hi) in _WINDOWS[case].items():
            if lo <= step < hi:
                stats[window].record(a, p, x, seen, truth)
        _learn(model, b, x, a, reward)
    if method == "ag":
        trace.update(model.dump())
    return stats, trace.digest()


def _checks():
    g = Guven()
    for k in range(5):
        for b in range(2):
            _must(g.olasilik(k, b) == .5, "Başlangıç")
    for i in range(1024):
        g.gozle(0, 0, int(i % 10 != 0))
    p0 = g.olasilik(0, 0)
    for i in range(2048):
        g.gozle(i % 5, 1, int(i % 3 == 1))
    p1 = g.olasilik(0, 0)
    _must(p0 == p1, "Uzak bağlam değişti")
    for i in range(0, 1000, 2):
        g.gozle(0, 0, int(i % 4 == 0))
    p2 = g.olasilik(0, 0)
    raw = g.dump()
    _must(len(raw) == 128 and Guven.restore(raw).dump() == raw, "Bayt testi")
    for pos in range(1024):
        changed = bytearray(raw)
        changed[pos // 8] ^= 1 << (pos % 8)
        try:
            Guven.restore(bytes(changed))
        except ValueError:
            continue
        raise AssertionError("Bozuk kayıt kabul edildi.")
    for k, b, u in ((5, 0, 1), (0, 2, 1), (-1, 0, 1), (0, -1, 1), (0, 0, 2)):
        try:
            g.gozle(k, b, u)
        except ValueError:
            continue
        raise AssertionError("Geçersiz giriş kabul edildi.")
    _must(g.dump() == raw, "Geçersiz giriş durumu değiştirdi.")
    a = Guven()
    for step, (b, signals, feedback, _) in enumerate(_events(13201, "ters")):
        if step == 512:
            c = Guven.restore(a.dump())
        y, p = _choose(a, b, signals)
        if step >= 512:
            _must((y, p) == _choose(c, b, signals), "İleri adım aynı değil.")
            _learn(c, b, signals, y, int(y == feedback))
        _learn(a, b, signals, y, int(y == feedback))
    _must(a.dump() == c.dump(), "Devam farklı")
    return {"bayt": len(raw), "bozuk_red": 1024, "gecersiz_girdi_red": 5, "devam": 512,
            "bekleme_once": p0, "diger_baglam_2048_sonra": p1, "sirali_dengeli_500_sonra": p2}


def _batch(seeds):
    totals = defaultdict(lambda: defaultdict(_Stats))
    rows = []
    checks = 0
    for seed in seeds:
        measurements = {}
        traces = {}
        for case in _WINDOWS:
            events = list(_events(seed, case))
            for method in _METHOD:
                panels, code = _trial(method, events, case)
                if case == "ortak_dogru":
                    traces[method] = code
                if case == "ortak_ters":
                    _must(traces[method] == code, "İkiz dünyalar farklı girdi veya karar üretti.")
                    checks += 1
                for window, score in panels.items():
                    key = case + "_" + window
                    totals[key][method].add(score)
                    metrics = score.metrics()
                    measurements.setdefault(key, {})[method] = [
                        metrics["dogru"], round(metrics["brier"], 8), round(metrics["ece"], 8)]
        rows.append(dict(tohum=seed, olcum=measurements))
    return {
        "toplam": {panel: {m: scores.metrics(True) for m, scores in group.items()}
                   for panel, group in totals.items()},
        "ikiz_ayni": checks, "kokler": rows,
    }


def _gates(test, contract):
    full = test["toplam"]
    stationary = full["duragan_son512"]
    a = stationary["ag"]
    ref = stationary["sayac"]
    shift = full["ters_ilk128"]
    noisy = full["hata30_son512"]["ag"]
    checks = {}
    for name in ("esit", "baglamsiz"):
        baseline = stationary[name]
        checks["T132_" + name] = (a["eylem"] - baseline["eylem"] >= .10 and
                                   baseline["brier"] - a["brier"] >= .03)
    checks["T132_sayac"] = (ref["eylem"] - a["eylem"] <= .03 and
                             a["brier"] - ref["brier"] <= .025)
    checks["T132_kayit"] = contract["bayt"] <= 256 and contract["devam"] == 512
    checks["T133_ters"] = (shift["ag"]["eylem"] - shift["sayac"]["eylem"] >= .10 and
                           shift["sayac"]["brier"] - shift["ag"]["brier"] >= .05)
    checks["T133_hata30"] = noisy["eylem"] >= .70 and noisy["ece"] <= .05
    checks["T133_ortak"] = all(full[case+"_son512"]["ag"]["eylem"] >= .70 and
                                full[case+"_son512"]["ag"]["ece"] <= .05
                                for case in ("ortak_dogru", "ortak_ters"))
    return checks


def cpu():
    # Bir ısınma ve ardından beş ayrı çalıştırma. Veri önceden üretildi.
    examples = list(_events(13201, "ters"))
    timings = {}
    for method, constructor in _METHOD.items():
        trials = []
        for repeat in range(6):
            model = constructor()
            start = process_time_ns()
            for context, x, observed, _ in examples:
                b = 0 if method == "baglamsiz" else context
                a, _ = _choose(model, b, x)
                _learn(model, b, x, a, int(a == observed))
            elapsed = process_time_ns()-start
            if repeat:
                trials.append(elapsed / (len(examples)*1000))
        timings[method] = round(median(trials), 3)
    return timings


def run():
    plan = (_ROOT / "guven.md").read_bytes().split(b"\n## Sonu", 1)[0]
    _must(sha256(plan).hexdigest() == _PLAN, "Ön plan bölümü değişti.")
    contract = _checks()
    development = _batch(range(13201, 13209))
    blind = _batch(range(13301, 13317))
    gates = _gates(blind, contract)
    return {"on_plan": _PLAN, "denetim": contract, "gelistirme": development,
            "kor": blind, "kosullar": gates, "T132": all(v for k, v in gates.items() if k.startswith("T132")),
            "T133": all(v for k, v in gates.items() if k.startswith("T133"))}


if __name__ == "__main__":
    output = run()
    path = _ROOT / "sonuc" / "guven.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf-8")
    print(output["kosullar"])
    print("Yerel CPU, µs/karar", cpu())
