"""AVUL 005 · Sonradan yapılan iki tanısal kontrol.

Çalıştırma: python3 ek_kontrol.py
Sadece sentetik doğrulama dünyalarını yeniden kurar, toplu sonuçları yazdırır.
Ana deneyin önceden belirlenen kararlarını değiştirmez.
"""
from collections import Counter
import json

import numpy as np
import avul005 as av


REPEATS = 1000


def measure(guess, exam):
    """Bilinen işaretlerde yol ve çıktı kaybını ayrı say. Ret sıfır puan alır."""
    kind = np.asarray(exam.kinds)
    known = kind == "known"
    accepted = known & guess.take
    recovered = accepted & np.array([p == q for p, q in zip(guess.paths, exam.paths)])
    length = np.array([len(p) for p in exam.paths])
    hit = (av.transform(exam.x, guess.maps) * exam.y).sum(-1)
    counts = Counter(
        signs=int(known.sum()),
        queries=int(known.sum()) * hit.shape[1],
        recovered=int(recovered.sum()),
        rejected=int((known & ~guess.take).sum()),
        perfect=int((accepted[:, None] & (hit == av.K)).sum()),
        missed_on_correct_path=int((recovered[:, None] & (hit < av.K)).sum()),
        hits=int(hit[accepted].sum()),
        near_accepted=int(((kind == "near") & guess.take).sum()),
    )
    for n in range(1, av.DEPTH + 1):
        counts[f"missed_length_{n}"] = int((known & ~recovered & (length == n)).sum())
    return counts, recovered


def repeat_noise(seed, demo, exam, guess, pool, vetoes):
    """Her yöntemin dört sorusu sabit. Yalnız yanıt gürültüsünü eşlenik yenile."""
    kinds = np.asarray(exam.kinds)[guess.take]
    near, known = kinds == "near", kinds == "known"
    truth = exam.tables[guess.take]
    for name, active in (("D_probe", True), ("D_randprobe", False)):
        questions = av.request(demo, guess, pool, active)
        for i, row in enumerate(vetoes[name]):
            # Aynı tekrarda iki kol aynı rastgele sayı dizisini kullanır.
            obs = av.probe_response(questions, truth, seed + 1_000_000 + 3000 * i)
            revoked = ~av.veto(guess, questions, obs).take[guess.take]
            row[0] += (revoked & near).sum()
            row[1] += (revoked & known).sum()


def run():
    writer = av.fit_writer()
    totals = {name: Counter() for name in ("D_8", "D_8_true", "D_1554", "D_1554_true")}
    vetoes = {name: np.zeros((REPEATS, 2), int) for name in ("D_probe", "D_randprobe")}
    errors = addresses = missed_both = 0
    for seed in av.TEST:
        # Üretim sırası, gösterimler ve kapı başlangıçları ana deneyle aynıdır.
        rng = np.random.default_rng(seed)
        used = set()
        truth = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        tables, _ = av.memory(av.atomic(rng, truth, used), writer, seed)
        learned = tables["learned"]
        addresses += truth.size
        errors += int((learned != truth).sum())
        demo, exam = av.make_task(rng, av.laws(rng), truth, used)
        demo = av.prefix(demo, av.PRIMARY)
        pool = av.probe_inputs(np.random.default_rng(seed + 750000), used, len(demo.x))

        # _true yalnız temel adresleri hazır alır. Gizli sıra her kolda aranır.
        normal = av.route([(learned, demo)], learned, seed)
        guesses = {
            "D_8": normal,
            "D_8_true": av.route([(truth, demo)], truth, seed),
            "D_1554": av.exhaustive(demo, learned),
            "D_1554_true": av.exhaustive(demo, truth),
        }
        recovered = {}
        for name, guess in guesses.items():
            result, recovered[name] = measure(guess, exam)
            totals[name].update(result)
        known = np.asarray(exam.kinds) == "known"
        missed_both += int((known & ~recovered["D_8"] & ~recovered["D_8_true"]).sum())
        repeat_noise(seed, demo, exam, normal, pool, vetoes)

    for counts in totals.values():
        counts["f1"] = counts.pop("hits") / (av.K * counts["queries"])
    # Bir tekrar sekiz dünyanın toplamıdır. Yeni dünya sayısını artırmaz.
    means = {name: dict(near_revoked=float(v[:, 0].mean()), known_revoked=float(v[:, 1].mean()))
             for name, v in vetoes.items()}
    return dict(worlds=len(av.TEST), addresses=addresses, address_errors=errors,
                missed_by_both_D_8=missed_both, comparisons=totals,
                noise_repeats=REPEATS, mean_revoked_per_panel=means)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
