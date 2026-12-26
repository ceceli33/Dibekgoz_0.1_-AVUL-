"""004 sonrası ek soru. Sınavda hiç deneyimi olmayan bir tablo ne yapar?"""
import numpy as np
import avul004 as av


def compare():
    w = av.fit_balance()
    correct = directions = 0
    totals = {k: [0, 0, 0] for k in ("ikili", "uclu")}
    for seed in av.TEST:
        world = av.make_world(seed)
        events, tests = av.budget_slice(world, av.MAIN)
        # Yeni öğrenci hiçbir gözlem almaz. Bağlam kuralı iki sabit yöndür.
        rng = np.random.default_rng(seed + 854000)
        empty = np.stack([rng.permutation(av.N) for _ in range(av.OPS)]).astype(np.uint8)
        state = av.State("birlesik", (empty.tobytes(),), bytes([0, 1]), seed, -1)
        for key, counts in totals.items():
            r = av.evaluate(state, {key: tests[key]})[key]
            for j, field in enumerate(("hit", "exact", "n")):
                counts[j] += r[field]
        # Doğru harita ve yönler yalnız öğrenme tamamlanınca karşılaştırılır.
        kept = av.select(events, "birlesik", w, seed)
        trained = av.train("birlesik", kept, world.lesson, seed)
        truth = np.random.default_rng(seed)
        maps = np.stack([truth.permutation(av.N) for _ in range(av.OPS)])
        order = truth.permutation([False, True])
        correct += int((av.materialize(trained)[0] == maps).sum())
        directions += int((np.frombuffer(trained.order, np.uint8) == order).sum())
    for key, (hits, exact, n) in totals.items():
        print(key, "deneyimsiz F1", round(hits / (av.K*n), 6), "tam", exact, "/", n)
    print("Doğru adres", correct, "/", len(av.TEST)*av.OPS*av.N)
    print("Doğru yön", directions, "/", len(av.TEST)*2)


if __name__ == "__main__":
    compare()
