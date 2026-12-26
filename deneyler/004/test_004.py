"""AVUL 004 yazılım kontrolleri. Dünyalar ve seçici yalnız DEV ile kurulur."""
from collections import Counter
from itertools import permutations
import unittest

import numpy as np
from numpy.testing import assert_array_equal

import avul004 as av


def row_keys(x):
    rows = x.reshape(-1, av.N)
    assert_array_equal(rows.sum(axis=1), np.full(len(rows), av.K))
    assert_array_equal(rows, rows.astype(bool))
    return [row.tobytes() for row in np.packbits(rows.astype(np.uint8), axis=1)]


def edges(ops):
    return {tuple(sorted((int(i), int(j)))) for row in ops for i, j in zip(row, row[1:])}


def fixed_state(maps):
    return av.State("birlesik", (np.asarray(maps, np.uint8).tobytes(),),
                    bytes([0, 1]), av.DEV[0], -1)


class Test004(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = av.DEV[0]
        cls.w = av.fit_balance((av.DEV[1],))
        cls.world = av.make_world(cls.seed)
        cls.events, cls.tests = av.budget_slice(cls.world, av.MAIN)
        cls.kept = av.select(cls.events, "birlesik", cls.w, cls.seed)
        cls.result = av.run_seed(cls.seed, cls.w)

    def state(self, mode="birlesik"):
        return av.train(mode, self.kept, self.world.lesson, self.seed)

    def test_panels_and_frozen_selector(self):
        seeds = av.DEV + av.META + av.SCAN + av.TEST
        self.assertEqual(len(set(seeds)), len(seeds))
        self.assertFalse(self.w.flags.writeable)
        self.assertTrue(np.isfinite(self.w).all())
        assert_array_equal(self.w, av.fit_balance((av.DEV[1],)))

    def test_inputs_disjoint_except_paired_controls(self):
        # Eski örnekler eğitim girdileridir. Kuralsız dal, ikili ile aynı soruyu sorar.
        world = self.world
        assert_array_equal(world.events.x.reshape(-1, av.N), world.tests["eski"][0].x)
        q, y = world.tests["ikili"]
        other, negative = world.tests["kuralsiz"]
        for a, b in zip(q, other):
            assert_array_equal(a, b)
        self.assertFalse(np.array_equal(y, negative))
        (demo, _, exam), _ = world.blind
        parts = [world.events.x, world.lesson[0].x[::2], world.tests["tek"][0].x,
                 demo, exam]
        parts.extend(world.tests[k][0].x[::2] for k in ("tanidik", "ikili", "uclu"))
        keys = [key for x in parts for key in row_keys(x)]
        self.assertEqual(len(keys), len(set(keys)))

    def test_pair_and_triple_split(self):
        lesson = self.world.lesson[0]
        q = {k: v[0] for k, v in self.tests.items()}
        familiar = edges(lesson.ops)
        unseen = edges(q["ikili"].ops)
        self.assertEqual(edges(q["tanidik"].ops), familiar)
        self.assertEqual(edges(q["uclu"].ops), unseen)
        self.assertFalse(familiar & unseen)
        self.assertEqual(len(familiar | unseen), av.OPS * (av.OPS-1)//2)
        for query in (lesson, q["tanidik"], q["ikili"], q["uclu"]):
            assert_array_equal(query.context, np.tile([0, 1], len(query.x)//2))
            assert_array_equal(query.x[::2], query.x[1::2])
            assert_array_equal(query.ops[::2], query.ops[1::2])
        labels, _ = self.world.blind[1]
        known = [tuple(z) for z in labels if z[0] >= 0]
        self.assertCountEqual(known, [pair for i, j in unseen for pair in ((i, j), (j, i))])
        self.assertEqual(len(known)*2, len(labels))
        assert_array_equal(labels[labels[:, 0] < 0], np.full((len(known), 2), -1))

    def test_selector_never_reads_future_blocks(self):
        for policy in ("birlesik", "rastgele", "uyum", "son", "ters_deger"):
            full = av.select(self.world.events, policy, self.w, self.seed)
            for n in av.CURVE:
                prefix, tests = av.budget_slice(self.world, n)
                assert_array_equal(prefix.x.reshape(-1, av.N), tests["eski"][0].x)
                short = av.select(prefix, policy, self.w, self.seed)
                for x, y in zip(short, full):
                    assert_array_equal(x, y[:, :n])
                # Her blokta aynı olayın iki duyusu ve girdisi birlikte seçilmeli.
                match = np.all(prefix.x == short.x[:, :, None], axis=-1)
                assert_array_equal(match.sum(axis=-1), np.ones((av.OPS, n)))
                for pool, chosen in zip(prefix, short):
                    assert_array_equal(pool[match].reshape(chosen.shape), chosen)

    def test_scramble_preserves_observation_pairs(self):
        mixed = av.select(self.events, "karisik", self.w, self.seed)
        assert_array_equal(mixed.x, self.kept.x)
        self.assertFalse(np.array_equal(mixed.a, self.kept.a))
        for i in range(av.OPS):
            def paired(events):
                return Counter(zip(row_keys(events.a[i]), row_keys(events.b[i])))
            self.assertEqual(paired(mixed), paired(self.kept))

    def test_context_direction_by_hand(self):
        # İlk iki işlem sırasıyla 0 ile 1'i, 1 ile 2'yi değiştirir.
        maps = np.tile(np.arange(av.N), (av.OPS, 1))
        maps[0, [0, 1]] = [1, 0]
        maps[1, [1, 2]] = [2, 1]
        st = fixed_state(maps)
        x = np.zeros((2, av.N))
        x[:, [0, 3, 4, 5, 6]] = 1
        q = av.Query(x, np.array([[0, 1], [0, 1]]), np.array([0, 1]))
        y = x.copy()
        y[:, 0] = 0
        y[0, 2] = y[1, 1] = 1
        assert_array_equal(av.predict(st, q), y)
        self.assertEqual(av.learn_order(st, (q, y)), bytes([0, 1]))
        self.assertEqual(av.learn_order(st, (q, y[::-1])), bytes([1, 0]))
        exact = av.evaluate(st, {"oyuncak": (q, y)})["oyuncak"]
        self.assertEqual((exact["pairs"], exact["both"]), (1, 1))
        tied = av.evaluate(st, {"oyuncak": (q, x)})["oyuncak"]
        self.assertEqual((tied["pairs"], tied["both"]), (0, 0))

    def test_targets_are_not_prediction_inputs(self):
        st = self.state()
        q, y = self.tests["ikili"]
        pred = av.predict(st, q)
        old = y.copy()
        try:
            y[:] = np.roll(y, 1, axis=1)
            assert_array_equal(av.predict(st, q), pred)
            self.assertEqual(self.state(), st)
            self.assertEqual(av.evaluate(st, {"test": (q, pred)})["test"]["exact"], len(q.x))
        finally:
            y[:] = old
        assert_array_equal(av.predict(self.state("sil"), q), q.x)

    def test_archive_costs_and_reconstruction(self):
        arms = self.result["arms"]
        self.assertEqual(arms["sil"]["archive"], 0)
        self.assertEqual(arms["birlesik"]["archive"], av.OPS * av.N + 2)
        self.assertEqual(arms["butce_iz"]["archive"], arms["birlesik"]["archive"])
        self.assertEqual(arms["yeniden"]["tasks"], arms["birlesik"]["tasks"])
        self.assertEqual(arms["once"]["archive"],
                         arms["yeniden"]["archive"] + av.OPS*av.N)
        for v, original in zip(av.unpack_examples(av.pack_examples(self.kept)), self.kept):
            assert_array_equal(v, original)
        for mode in ("cok", "tek_merkez", "dogrudan"):
            self.assertEqual(arms[mode]["archive"], av.OPS*av.N**2 + 2)
        for mode, dims in (("cok", av.DIMS), ("tek_merkez", av.SINGLE)):
            books = av.codebook(self.seed, dims)
            self.assertEqual(arms[mode]["codebook"], sum(a.nbytes+b.nbytes for a,b in books))
        self.assertEqual(arms["tum"]["accepted"], av.OPS*av.MAIN*av.WIDTH)
        self.assertEqual(arms["birlesik"]["accepted"], av.OPS*av.MAIN)

    def test_missing_center_really_erased_after_training(self):
        full = self.state("cok")
        for i in range(len(av.DIMS)):
            partial = self.state(f"eksik_{i+1}")
            self.assertEqual(partial.order, full.order)
            self.assertEqual(partial.missing, i)
            self.assertEqual(partial.payload, tuple(b"" if j == i else p
                                                    for j, p in enumerate(full.payload)))
            scores = av.decode(full.payload, self.seed, av.DIMS, skip=i)
            expected = np.stack([av.mapping(z) for z in scores])
            assert_array_equal(av.materialize(partial)[0], expected)

    def test_blind_shots_ignore_later_demonstrations(self):
        signals, _ = self.world.blind
        x, obs, queries = signals
        st = self.state()
        baseline = av.blind_guess(st, signals)
        for n in av.SHOTS[:-1]:
            altered = obs.copy()
            altered[:, n:] = np.roll(obs[:, n:], 1, axis=-1)
            got = av.blind_guess(st, (x, altered, queries))[n]
            for a, b in zip(got, baseline[n]):
                assert_array_equal(a, b)
        # Sınavın sorgu girdileri bile işaretin yorumunu veya kabulünü değiştirmemeli.
        flipped = av.blind_guess(st, (x, obs, queries[:, ::-1]))
        for n, (code, out, take) in baseline.items():
            assert_array_equal(flipped[n][0], code)
            assert_array_equal(flipped[n][1], out[:, ::-1])
            assert_array_equal(flipped[n][2], take)

    def test_all_ordered_candidates_and_ambiguous_control(self):
        # Eğitim başarısından bağımsız yazılım sınaması. Verilen tablolarda sıra biliniyor.
        rng = np.random.default_rng(self.seed)
        pairs = np.array(list(permutations(range(av.OPS), 2)))
        maps = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        x = av.groups(rng, len(pairs)*12, set()).reshape(len(pairs), 12, av.N)
        y = np.zeros_like(x)
        for row, (i, j) in enumerate(pairs):
            for address in range(av.N):
                y[row, :, maps[j, maps[i, address]]] = x[row, :, address]
        signals = (x[:, :8], y[:, :8], x[:, 8:])
        codes, out, take = av.blind_guess(fixed_state(maps), signals)[8]
        assert_array_equal(codes, pairs)
        assert_array_equal(out, y[:, 8:])
        self.assertTrue(take.all())
        # Tüm işlem çiftleri tam eşleşse bile aralarında fark yoksa reddet.
        identity = fixed_state(np.tile(np.arange(av.N), (av.OPS, 1)))
        ties = av.blind_guess(identity, (x[:, :8], x[:, :8], x[:, 8:]))
        self.assertFalse(any(v[2].any() for v in ties.values()))

    def test_decisions_and_rejection_denominator(self):
        row = self.result
        panel = av.summarize([row])
        checks = av.decide([row], panel)
        for v in checks["contrasts"].values():
            self.assertIn(v["wins"], (0, 1))
            self.assertAlmostEqual(v["avg_abs_pp"], abs(v["pp"]))
        self.assertTrue(all(isinstance(v, bool) for v in checks["checks"].values()))
        signals, (labels, truth) = self.world.blind
        known = labels[:, 0] >= 0
        for n, (codes, pred, accept) in av.blind_guess(self.state(), signals).items():
            raw = row["arms"]["birlesik"]["blind"][str(n)]
            pub = panel["blind"]["birlesik"][str(n)]
            matched = np.all(codes == labels, axis=1)
            self.assertAlmostEqual(pub["correct_accepted"], (accept & matched)[known].mean(), 6)
            self.assertAlmostEqual(pub["false_accept"], accept[~known].mean(), 6)
            perfect = np.all(pred == truth, axis=2)
            self.assertAlmostEqual(raw["accepted_exact"],
                                   (perfect & accept[:, None])[known].mean())
            recalled = (pred[known] * truth[known]).sum(axis=2)
            self.assertAlmostEqual(raw["accepted_f1"],
                                   recalled[accept[known]].sum() / (av.K * recalled.size))

    def test_repeat_and_ranges(self):
        other = av.run_seed(self.seed, self.w)
        for k in ("arms", "curve", "retention"):
            self.assertEqual(other[k], self.result[k])
        for mode, arm in self.result["arms"].items():
            self.assertEqual(set(arm["tasks"]), set(av.TASKS))
            for task, z in arm["tasks"].items():
                self.assertEqual(z["n"], len(self.tests[task][0].x))
                self.assertTrue(0 <= z["exact"]*av.K <= z["hit"] <= z["n"]*av.K)
                if "pairs" in z:
                    self.assertTrue(0 <= z["both"] <= z["pairs"] <= z["n"]//2)
                    self.assertLessEqual(z["both"]*2, z["exact"])
            if mode in av.BLIND:
                for v in arm["blind"].values():
                    self.assertTrue(0 <= v["false_accept"] <= v["unknown"])
                    self.assertTrue(0 <= v["correct_accepted"] <= v["correct"] <= v["known"])
                    self.assertTrue(v["correct_accepted"] <= v["accepted"] <= v["known"])
                    self.assertTrue(0 <= v["accepted_exact"] <= v["exact"] <= 1)
                    self.assertTrue(0 <= v["accepted_f1"] <= v["f1"] <= 1)



class TestNotebook(unittest.TestCase):
    def test_single_cell_and_drive(self):
        from pathlib import Path
        import json
        root=Path(__file__).parent
        def code(path):
            nb=json.loads(path.read_text(encoding="utf-8"))
            cell,=[c for c in nb["cells"] if c["cell_type"]=="code"]
            self.assertEqual(cell["outputs"],[])
            self.assertIsNone(cell["execution_count"])
            return "".join(cell["source"])
        def save_block(text):
            return text[text.index("# Kayıt bileşenleri"):text.index("import matplotlib.pyplot as plt")]
        src=code(root/"AVUL_004.ipynb")
        compile(src,"AVUL_004.ipynb","exec")
        core=(root/"avul004.py").read_text(encoding="utf-8").split('if __name__=="__main__":')[0]
        self.assertIn(core.rstrip(),src)
        old=code(root.parent/"003"/"AVUL_003.ipynb")
        self.assertEqual(save_block(src),save_block(old).replace("003","004").replace("20 kol","22 kol"))
        self.assertEqual(src.count("= kayit_sor()"),1)

    def test_report_rebuilt_from_raw(self):
        import json
        from unittest.mock import patch
        import contextlib
        import io
        with patch.object(av,"SCAN",av.DEV[:1]), patch.object(av,"TEST",av.DEV[1:]), \
             patch.object(av,"fit_balance",return_value=av.fit_balance(av.DEV[1:])), contextlib.redirect_stdout(io.StringIO()):
            report=json.loads(json.dumps(av.run(),allow_nan=False))
        self.assertEqual([r["seed"] for r in report["runs"]],list(av.DEV))
        for name,row in zip(("tarama","dogrulama"),report["runs"]):
            tab=av.summarize([row])
            tab.update(n=1,decision=av.decide([row],tab))
            self.assertEqual(report["results"][name],tab)


if __name__ == "__main__":
    unittest.main()
