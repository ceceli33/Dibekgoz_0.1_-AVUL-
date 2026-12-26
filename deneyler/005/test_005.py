"""Yalnız geliştirme başlangıçları. Ana tarama ve doğrulama çalıştırılmaz."""
import json
import unittest
from unittest.mock import patch
import numpy as np
import avul005 as av


class Test005A(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = 5001
        rng = np.random.default_rng(cls.seed)
        cls.w = av.fit_writer()
        cls.truth = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        cls.used = set()
        cls.ev = av.atomic(rng, cls.truth, cls.used)

    def test_writer_input_and_shape(self):
        self.assertFalse(self.w.flags.writeable)
        self.assertTrue(np.isfinite(self.w).all())
        self.assertEqual(len(self.used), av.OPS * 96)
        for z in self.ev:
            self.assertEqual(z.shape, (av.OPS, 96, av.N))
            self.assertEqual(z.dtype, np.uint8)
            self.assertTrue((z <= 1).all())
            self.assertTrue((z.sum(-1) == av.K).all())

    def test_writer_is_causal_without_forced_quota(self):
        kept = av._write_mask(self.ev, self.w)
        for t in (1, 8, 24, 48, 81):
            prefix = tuple(z[:, :t] for z in self.ev)
            np.testing.assert_array_equal(kept[:, :t], av._write_mask(prefix, self.w))
        self.assertFalse(av._write_mask(self.ev, np.zeros_like(self.w)).any())
        constant = np.zeros_like(self.w)
        constant[0] = 1
        self.assertTrue(av._write_mask(self.ev, constant).all())

    def test_writer_matched_controls(self):
        masks = av._memory_masks(self.ev, self.w, self.seed)
        sizes = masks["learned"].sum(1)
        for name in ("agree", "random"):
            np.testing.assert_array_equal(masks[name].sum(1), sizes)
        self.assertTrue(masks["all"].all())
        maps, stats = av.memory(self.ev, self.w, self.seed)
        self.assertEqual(set(maps), {"learned", "agree", "random", "all"})
        json.dumps(stats, allow_nan=False)
        self.assertEqual(stats["kept"], masks["learned"].mean())
        for name, m in maps.items():
            self.assertEqual(m.shape, self.truth.shape)
            self.assertTrue(np.issubdtype(m.dtype, np.integer))
            self.assertTrue((np.sort(m, axis=1) == np.arange(av.N)).all())
            self.assertEqual(stats[name + "_writes"], masks[name].sum())

    def test_forward_map_and_stable_ties(self):
        x = self.ev[0]
        y = np.zeros_like(x)
        np.put_along_axis(y, self.truth[:, None, :], x, axis=2)
        maps, _ = av.memory((x, y, y), self.w, self.seed)
        np.testing.assert_array_equal(maps["all"], self.truth)
        zeros = np.zeros((av.N, av.N), np.int32)
        np.testing.assert_array_equal(av._assign_map(zeros), np.arange(av.N))


class Growth005(unittest.TestCase):
    def test_b_birth_decay_and_relearning(self):
        # Aynı adres son üç gözlemden ikisinde görülürse açılır.
        previous = (set(), set())
        banks = {k: {} for k in ("sparse", "full", "static")}

        def step(seen):
            nonlocal previous
            for k, graph in banks.items():
                banks[k] = av._b_update(graph, previous, seen, k)
            previous = previous[1], seen

        signal = {1, 2, 3, 4, 5}
        step(signal)
        self.assertFalse(banks["sparse"])
        step(set())
        step(signal)
        self.assertEqual(set(banks["sparse"]), signal)
        self.assertEqual(set(banks["static"]), {1, 2, 3})
        for _ in range(6):
            step({5})
        self.assertEqual(set(banks["sparse"]), {5})
        self.assertEqual(set(banks["full"]), signal)
        self.assertEqual(set(banks["static"]), {5})
        self.assertLess(banks["full"][1], .06)
        step(signal)
        self.assertEqual(set(banks["sparse"]), {5})
        self.assertGreaterEqual(banks["full"][1], .30)
        step(signal)
        self.assertEqual(set(banks["sparse"]), signal)

    def test_b_cost_and_counts(self):
        result = av.growth(5001)
        self.assertEqual(result, av.growth(5001))
        json.dumps(result, allow_nan=False)
        self.assertEqual(result["static_cost"], av.N * 120 * 3)
        self.assertAlmostEqual(result["savings"], 1-result["cost"]/result["full_cost"])
        self.assertTrue(0 < result["cost"] <= result["full_cost"] <= 120*av.N*(av.N-1))
        self.assertTrue(0 <= result["grown"]-result["pruned"] <= av.N*(av.N-1))
        self.assertTrue(0 <= result["revived"] <= result["lost"] <= result["possible"])
        self.assertTrue(4*av.N <= result["possible"] <= 7*av.N)
        for key, value in result.items():
            if key.endswith("f1"):
                self.assertTrue(0 <= value <= 1)


class Test005DGradient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(5001)
        cls.maps = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        x = av.groups(rng, 6, set()).reshape(2, 3, av.N)
        y = av.groups(rng, 6, set()).reshape(2, 3, av.N)
        cls.demo = av.Demo(x, y)
        cls.p = rng.dirichlet(np.ones(av.OPS + 1), size=(2, 3, av.DEPTH))

    def test_forward_transform(self):
        # İleri eşleme kaynak i'nin değerini hedef m[i]'ye yazar.
        x = self.demo.x
        expected = np.zeros_like(x)
        for i in range(len(x)):
            for src, dest in enumerate(self.maps[i]):
                expected[i, :, dest] = x[i, :, src]
        actual = av.transform(x, self.maps[:len(x)])
        np.testing.assert_array_equal(actual, expected)
        np.testing.assert_array_equal(av.transform(actual, self.maps[:len(x)].argsort(1)), x)

    def test_path_order_repetition_and_skip(self):
        s = av.SKIP
        code = np.array([[[s, s, s, s], [1, s, 0, s]],
                         [[s, 0, 1, s], [2, 2, s, 3]]])
        m = self.maps
        expected = np.array([[np.arange(av.N), m[0, m[1]]],
                             [m[1, m[0]], m[3, m[2, m[2]]]]])
        self.assertFalse(np.array_equal(expected[0, 1], expected[1, 0]))
        np.testing.assert_array_equal(av.read_paths(m, code), expected)
        np.testing.assert_array_equal(av.read_paths(m, code[:, 1]), expected[:, 1])

    def test_feedback_by_clamping_each_gate(self):
        # İleri amaç her kapının katsayılarında doğrusaldır. Tek bir kapının
        # birim vektörle değiştirilmesi o katsayının kısmi türevini verir.
        # Karşılaştırma geri yayılım veya read_paths kullanmaz.
        eye = np.eye(av.N)
        transition = np.concatenate((eye[self.maps], eye[None]), axis=0)
        expected = np.empty_like(self.p)
        for i, r, t, action in np.ndindex(self.p.shape):
            state = self.demo.x[i].astype(float)
            for j in range(av.DEPTH):
                edge = (transition[action] if j == t else
                        np.tensordot(self.p[i, r, j], transition, axes=1))
                state = state @ edge
            expected[i, r, t, action] = np.sum(state * self.demo.obs[i]) / (av.K * len(state))
        actual = av.feedback(self.p, self.maps, self.demo)
        np.testing.assert_allclose(actual, expected, atol=1e-12, rtol=0)


class TestProtocol(unittest.TestCase):
    def test_starts(self):
        all_seeds = av.DEV + av.SCAN + av.TEST + tuple(range(5010, 5021))
        self.assertEqual(len(all_seeds), len(set(all_seeds)))
        self.assertEqual((len(av.SCAN),len(av.TEST),len(set(av.MODES))), (8,8,22))

    def test_panels_and_totals(self):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), patch.object(av, "SCAN", av.DEV[:1]), \
             patch.object(av, "TEST", av.DEV[1:]):
            report = json.loads(json.dumps(av.run(), allow_nan=False))
        self.assertEqual([r["seed"] for r in report["runs"]], list(av.DEV))
        for tag, r in zip(("tarama", "dogrulama"), report["runs"]):
            self.assertEqual(set(r["arms"]), set(av.MODES))
            panel = report["results"][tag]
            self.assertEqual(panel, av.summarize([r]))
            self.assertEqual(len(panel["decision"]["checks"]), 14)
            self.assertTrue(all(type(v) is bool for v in panel["decision"]["checks"].values()))
            for item in panel["totals"].values():
                self.assertEqual(item["queries"], 16*av.QUERIES)
                self.assertTrue(0 <= item["perfect"] <= item["queries"])
            self.assertEqual(len(r["sample"]["truth"]), 4)
            self.assertLess(len(set(r["sample"]["truth"])), 4)
            self.assertEqual(len(r["sample"]["expected"]), av.K)
            self.assertEqual(len(r["sample"]["predicted"]), av.K)
            with self.assertRaises(ValueError):
                av.summarize([{"arms":{}}])

    def test_notebook_and_unchanged_drive(self):
        from pathlib import Path
        root = Path(__file__).parent
        def cell(path):
            nb = json.loads(path.read_text(encoding="utf-8"))
            code, = [c for c in nb["cells"] if c["cell_type"]=="code"]
            self.assertEqual(code["outputs"], [])
            self.assertIsNone(code["execution_count"])
            return "".join(code["source"])
        def save(text):
            return text[text.index("# Kayıt bileşenleri"):text.index("import matplotlib.pyplot as plt")]
        current = cell(root/"AVUL_005.ipynb")
        compile(current, "AVUL_005.ipynb", "exec")
        core = (root/"avul005.py").read_text(encoding="utf-8").split('if __name__=="__main__":')[0]
        self.assertIn(core.rstrip(), current)
        old = cell(root.parent/"004"/"AVUL_004.ipynb")
        self.assertEqual(save(current), save(old).replace("004","005"))
        self.assertEqual(current.count("= kayit_sor()"), 1)
        # Kısmi koşu başarılı kaydedilmiş gibi işaretlenmemeli.
        scope = dict(vars(av))
        exec(save(current).split("report, _avul_id")[0], scope)
        with self.assertRaises(RuntimeError):
            scope["avul_dosyalar"](dict(revision=av.REV, complete=False), "test")
        for answer, wanted in [("E",True),("evet",True),("h",False),("",False)]:
            self.assertEqual(scope["kayit_sor"](lambda _: answer), wanted)

    def test_probes_with_no_acceptance(self):
        rng = np.random.default_rng(5003)
        pool = av.probe_inputs(rng, set(), 1)
        demo = av.Demo(pool[:,0,:8], pool[:,1,:8])
        g = av.Guess([(1,)], av.EYE[None], np.array([False]), np.array([0.]))
        for active in (False, True):
            x = av.request(demo, g, pool, active)
            self.assertEqual(x.shape, (0,4,av.N))
            obs = av.probe_response(x, g.maps[g.take], 5003)
            self.assertFalse(av.veto(g, x, obs).take.any())


class Test005Blind(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = 5001
        rng = np.random.default_rng(cls.seed)
        cls.truth = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        # Tablo sızıntısını sınamak için kasıtlı olarak farklı bir öğrenci tablosu.
        cls.model = np.roll(cls.truth, 1, axis=1)
        used = set()
        # Yazıcı eğitimi gerekmez. Sabit test yazıcısı her gözlemi alır.
        w = np.zeros(9)
        w[0] = 1
        with patch.object(av, "groups", wraps=av.groups) as make_groups:
            cls.atomic_x = av.atomic(rng, cls.truth, used)[0]
            cls.demo, cls.exam = av.make_task(rng, av.laws(rng), cls.truth, used)
            cls.pool = av.probe_inputs(rng, used, len(cls.demo.x))
            with patch.object(av, "route", wraps=av.route) as route:
                cls.c = av.three_worlds(cls.seed, w, rng, used, cls.model, cls.truth)
                cls.c_calls = [call.args for call in route.call_args_list]
            cls.sizes = [call.args[1] for call in make_groups.call_args_list]
            cls.common_pool = all(call.args[2] is used for call in make_groups.call_args_list)
        cls.unique = len(used)

    def test_disjoint_inputs_across_sections_and_worlds(self):
        self.assertTrue(self.common_pool)
        self.assertEqual(self.unique, sum(self.sizes))
        x = np.vstack([v.reshape(-1, av.N)
                       for v in (self.atomic_x, self.demo.x, self.exam.x, self.pool)])
        self.assertEqual(len(np.unique(x, axis=0)), len(x))
        self.assertTrue((x.sum(1) == av.K).all())
        self.assertFalse(np.shares_memory(self.demo.x, self.exam.x))
        clean = av.transform(self.demo.x, self.exam.tables)
        self.assertTrue(np.isin(av.K-(clean*self.demo.obs).sum(-1), [1, 2]).all())

    def test_blind_prefix_ignores_later_observations(self):
        self.assertEqual(av.Demo._fields, ("x", "obs"))
        altered = av.Demo(self.demo.x.copy(), self.demo.obs.copy())
        altered.obs[:, 2:] = np.roll(altered.obs[:, 2:], 1, axis=-1)
        def guess(d):
            return av.route([(self.model, av.prefix(d, 2))], self.model, self.seed)
        first, other = guess(self.demo), guess(altered)
        self.assertEqual(first.paths, other.paths)
        for a, b in zip(first[1:], other[1:]):
            np.testing.assert_array_equal(a, b)

    def test_route_does_not_enumerate_paths(self):
        with patch.object(av, "choose", wraps=av.choose) as select:
            with patch.object(av, "exhaustive", side_effect=AssertionError), \
                    patch.object(av, "sampled", side_effect=AssertionError):
                av.route([(self.model, self.demo)], self.model, self.seed)
            av.sampled(self.demo, self.model, self.seed)
            av.exhaustive(self.demo, self.model, old=True)
            av.exhaustive(self.demo, self.model)
        banks = [call.args[0] for call in select.call_args_list]
        self.assertEqual([bank.shape[1] for bank in banks], [av.STARTS, 128, 30, 1554])
        old, full = ({av.compact(row) for row in bank[0]} for bank in banks[2:])
        self.assertTrue(old < full)
        self.assertTrue(all(len(p) == 2 and p[0] != p[1] for p in old))
        self.assertEqual([sum(len(p) == n for p in full) for n in range(1, 5)],
                         [6, 36, 216, 1296])

    def test_discover_keeps_exam_out_of_route_and_request(self):
        tables = dict.fromkeys(("learned", "random", "all", "agree"), self.model)
        with patch.object(av, "route", wraps=av.route) as route, \
                patch.object(av, "request", wraps=av.request) as req, \
                patch.object(av, "probe_response", wraps=av.probe_response) as env:
            av.discover(self.seed, tables, self.demo, self.exam, self.pool)
        self.assertGreaterEqual(len(route.call_args_list), len(av.SHOTS))
        for call in route.call_args_list:
            sources, target, seed = call.args
            self.assertIs(target, self.model)
            self.assertEqual(seed, self.seed)
            self.assertEqual(len(sources), 1)
            maps, demo = sources[0]
            self.assertIs(maps, self.model)
            np.testing.assert_array_equal(demo.x, self.demo.x[:, :demo.x.shape[1]])
        self.assertEqual((len(req.call_args_list), len(env.call_args_list)), (2, 2))
        for r, e in zip(req.call_args_list, env.call_args_list):
            d, guess, pool, active = r.args
            self.assertIs(pool, self.pool)
            np.testing.assert_array_equal(e.args[0], av.request(d, guess, pool, active))
            np.testing.assert_array_equal(e.args[1], self.exam.tables[guess.take])

    def test_ties_skips_and_empty_path(self):
        s = av.SKIP
        codes = np.array([[[0, s, 1, s], [s, 0, 1, s]],
                          [[0, s, 1, s], [1, 0, s, s]],
                          [[s, s, s, s], [s, 1, s, s]],
                          [[0, 1, s, s], [1, 0, s, s]]])
        scores = np.array([[14, 14], [14, 14], [25, 20], [13, 12]])
        got = av.choose(codes, scores, 25, self.model)
        np.testing.assert_array_equal(got.take, [True, False, False, False])

    def test_rejection_stays_in_denominator(self):
        ex = self.exam
        known = np.array(ex.kinds) == "known"
        accept = np.zeros(len(known), bool)
        accept[np.flatnonzero(known)[:3]] = True
        g = av.Guess(ex.paths, ex.tables, accept, np.ones(len(known)))
        stats = av.diagnostics(g, ex)["known"]
        self.assertEqual(stats["n"], 16)
        for k in ("accept", "recovered", "exact", "f1"):
            self.assertEqual(stats[k], 3/16)
        self.assertEqual((stats["path"], stats["forced"]), (1., 1.))

    def test_near_only_changed_queries_count(self):
        ex = self.exam
        near = np.array(ex.kinds) == "near"
        changed = ex.tables[near] != ex.original[near]
        self.assertTrue((changed.sum(1) == 2).all())
        # İki adresin ikisi de varsa veya ikisi de yoksa sonuç değişmez.
        n = int(((ex.x[near] * changed[:, None, :]).sum(2) == 1).sum())
        self.assertGreater(n, 0)
        self.assertLess(n, int(near.sum()) * av.QUERIES)
        for maps, expected in ((ex.original, 0), (ex.tables, n)):
            g = av.Guess(ex.paths, maps, near, np.ones(len(near)))
            stats = av.diagnostics(g, ex)["near"]
            self.assertEqual((stats["divergent"], stats["solved"]), (n, expected))

    def test_question_choice_and_veto(self):
        # Kimlik haritasında 0. adres sürekli kayıp. Havuzda yalnız 7. aday onu içeriyor.
        x = np.zeros((3, 2, av.N), np.uint8)
        x[:, :, :av.K] = 1
        demo = av.Demo(x, np.roll(x, 1, axis=2))
        pool = np.zeros((3, 4, 12, av.N), np.uint8)
        pool[..., 1:av.K+1] = 1
        pool[:, :, 7] = x[:, :1]
        g = av.Guess([()] * 3, np.tile(np.arange(av.N), (3, 1)),
                     np.array([True, False, True]), np.ones(3))
        active = av.request(demo, g, pool, True)
        np.testing.assert_array_equal(active, pool[[0, 2], :, 7])
        np.testing.assert_array_equal(av.request(demo, g, pool, False), pool[[0, 2], :, 0])
        obs = av.probe_response(active, g.maps[g.take], 5003)
        np.testing.assert_array_equal(av.veto(g, active, obs).take, g.take)
        # Üç hata ya da hiç hata gözlem modeline aykırı. Ret bir kez verilince açılmaz.
        for shift in (0, 3):
            altered = obs.copy()
            altered[1, 0] = np.roll(active[1, 0], shift)
            got = av.veto(g, active, altered)
            np.testing.assert_array_equal(got.take, [True, False, False])
        empty = g._replace(take=np.zeros(3, bool))
        questions = av.request(demo, empty, pool, True)
        self.assertEqual(questions.shape, (0, 4, av.N))
        self.assertFalse(av.veto(empty, questions, questions).take.any())

    def test_three_worlds_use_matched_budgets_and_targets(self):
        pooled, six, two, mixed, old = self.c_calls
        self.assertEqual([sum(d.x.shape[1] for _, d in src) for src, _, _ in self.c_calls],
                         [6, 6, 2, 6, 6])
        self.assertTrue(all(target is self.model for _, target, _ in self.c_calls[:-1]))
        self.assertEqual(len(set(seed for _, _, seed in self.c_calls)), 1)
        self.assertIs(old[0], pooled[0])
        self.assertIs(old[1], pooled[0][0][0])
        self.assertIsNot(old[1], self.model)
        for k in ("path", "recovered", "accept"):
            self.assertEqual(self.c["C_pool"]["known"][k], self.c["C_old"]["known"][k])
        np.testing.assert_array_equal(six[0][0][1].x[:, :2], two[0][0][1].x)
        for j, ((m, demo), (m2, other)) in enumerate(zip(pooled[0], mixed[0])):
            self.assertIs(m, m2)
            self.assertEqual(demo.x.shape[1], 2)
            for a, b in zip(demo, other):
                np.testing.assert_array_equal(b, np.roll(a, j, axis=0))


if __name__ == "__main__":
    unittest.main()
