"""AVUL 006 · Gözlem, öğrenme, kalıcı kayıt ve dış değerlendirme denetimleri."""
from collections import Counter
import json
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal

import avul006 as av


def _loop_rows(*members):
    x = np.zeros((len(members), av.N), np.uint8)
    for row, indices in zip(x, members):
        row[list(indices)] = 1
    return x


class Test006Loop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = 6001
        cls.use, cls.training, cls.exam = av.world(cls.seed)
        cls.env = av.interact(cls.seed, cls.use, cls.training, cls.exam.after)

    def test_world_disjoint_inputs_including_history(self):
        draws = []
        generate = av.groups

        def record(*args, **kwargs):
            x = generate(*args, **kwargs)
            draws.append(x.copy())
            return x

        with patch.object(av, "groups", side_effect=record):
            use, _, exam = av.world(6007)
        all_rows = np.concatenate(draws)
        self.assertTrue((all_rows <= 1).all())
        self.assertTrue((all_rows.sum(1) == av.K).all())
        self.assertEqual(len(np.unique(np.packbits(all_rows, axis=1), axis=0)), len(all_rows))
        self.assertEqual(use.initial.shape, (len(av.KINDS), av.INITIAL, av.N))
        self.assertEqual(use.pool.shape[1], av.ASK + av.RECHECK + 2 * av.AUDIT)
        self.assertEqual(use.pool.shape[2:], (av.OPTIONS, av.N))
        self.assertEqual(exam.x.shape, (len(av.KINDS), av.NEW, av.N))
        self.assertEqual(exam.replay.shape, (len(av.KINDS), av.REPLAY, av.N))

    def test_histogram_and_changed_addresses(self):
        e, train = self.exam, self.training
        self.assertEqual(Counter(e.kinds), dict(swap=8, cycle=4, double=4, same=8,
                                                temporary=4, far=4))
        for table in (e.before, train, e.after, self.use.old):
            self.assertTrue((np.sort(table, axis=1) == np.arange(av.N)).all())
        for kind, size in (("swap", 2), ("cycle", 3), ("double", 4),
                           ("same", 0), ("temporary", 2)):
            rows = e.kinds == kind
            self.assertTrue(((train[rows] != e.before[rows]).sum(1) == size).all())
        temp = e.kinds == "temporary"
        assert_array_equal(e.after[temp], e.before[temp])
        assert_array_equal(e.after[~temp], train[~temp])

    def test_optimal_assignment_and_forward_move(self):
        # En büyük tek hücreyi seçmek toplam 10, doğru iki seçim toplam 17 verir.
        scores = np.eye(av.N, dtype=int) * 20
        scores[:2, :2] = [[10, 9], [8, 0]]
        expected = np.arange(av.N)
        expected[:2] = [1, 0]
        assert_array_equal(av.assign(scores[None])[0], expected)
        table = np.roll(np.arange(av.N), 3)
        x = np.eye(av.N, dtype=np.uint8)
        y = x[table]
        assert_array_equal(av.move(x[None], table[None]), y[None])
        assert_array_equal(av.initial_map(x[None], y[None]), table[None])

    def test_support_keeps_integer_counts(self):
        # Uzun bir akışta uint8 taşmasını ayırt et.
        x = np.tile(_loop_rows((0, 1, 2, 3, 4)), (1, 300, 1))
        z = np.roll(x, 5, axis=2)
        counts = av.support(x, z)
        expected = np.zeros_like(counts, dtype=int)
        expected[0, :5, 5:10] = 300
        assert_array_equal(counts, expected)

    def test_locate_from_independent_disagreement_counts(self):
        u, e = self.use, self.exam
        hits = []
        for i in np.flatnonzero(e.kinds == "swap"):
            z = self.env.first[i][:, u.old[i]]
            x = u.initial[i]
            score = np.count_nonzero(x != z, axis=0) / (1 + x.sum(0))
            order = sorted(range(av.N), key=lambda j: -score[j])[:2]
            hits.append(e.before[i, order] != e.after[i, order])
        result = av.locate(u, self.env.first, e)
        self.assertEqual(result["pair"], np.all(hits, axis=1).mean())
        self.assertEqual(result["one"], np.asarray(hits)[:, 0].mean())
        self.assertEqual(result["recall"], np.mean(hits))

    def test_ask_audit_counts_and_current_pool_only(self):
        # Erişim sırasını ortam yanıt verdikçe ilerlet. Ek havuzları kapat.
        use, env = self.use, self.env
        for budget in (0, 4, 8, av.ASK):
            expected = [("ask", i) for i in range(budget)] + [
                ("audit", i) for i in range(av.AUDIT)]
            calls = []

            class Guard:
                def __getitem__(_, key):
                    kind, step = expected[len(calls)]
                    t = step if kind == "ask" else av.ASK + step
                    self.assertEqual(key, (slice(None), t))
                    return use.pool[:, t]

            def reply(kind, fn):
                def checked(x, step):
                    self.assertEqual(expected[len(calls)], (kind, step))
                    t = step if kind == "ask" else av.ASK + step
                    pool = use.pool[:, t]
                    self.assertTrue((pool == x[:, None]).all(-1).any(1).all())
                    calls.append((kind, step))
                    return fn(x, step)
                return checked

            host = av.Environment(env.first, reply("ask", env.training), reply("audit", env.audit))
            log = []
            av.learn(use._replace(pool=Guard()), host, budget=budget, log=log)
            self.assertEqual(calls, expected)
            self.assertEqual([r[0] for r in log], [r[0] for r in expected])

    def test_learning_has_no_exam_or_future_observations(self):
        self.assertEqual(av.Use._fields, ("old", "initial", "pool"))
        self.assertEqual(av.Environment._fields, ("first", "training", "audit"))
        use = self.use
        pool = use.pool.copy()
        pool[:, 4:] = np.roll(pool[:, 4:], 1, axis=-1)
        logs = [[], []]
        av.learn(use, self.env, log=logs[0])
        # İlk dört yanıt ve havuz aynı. Sınav ve gelecek cevapları erişime açma.
        with patch.object(av, "assess", side_effect=AssertionError("sınav okundu")), \
             patch.object(av, "locate", side_effect=AssertionError("etiket okundu")):
            av.learn(use._replace(pool=pool), self.env, log=logs[1])
        for left, right in zip(logs[0][:4], logs[1][:4]):
            assert_array_equal(left[1], right[1])
            assert_array_equal(left[2], right[2])

    def test_next_question_responds_to_feedback(self):
        # Aynı soruya alınan ilk yanıtı değiştir. Sabit kol soruları değiştirmemeli.
        env = self.env

        def altered(x, t):
            obs = env.training(x, t)
            return np.roll(obs, 1, axis=1) if t == 0 else obs

        for policy in ("main", "static"):
            logs = [[], []]
            av.learn(self.use, env, policy, log=logs[0])
            av.learn(self.use, env._replace(training=altered), policy, log=logs[1])
            x, y = [np.stack([q for stage, q, _ in log if stage == "ask"]) for log in logs]
            assert_array_equal(x[0], y[0])
            if policy == "main":
                self.assertTrue(np.any(x[1] != y[1]))
            else:
                assert_array_equal(x, y)

    def test_replies_use_the_right_map_and_noise(self):
        for kind, x, obs in [("ask", self.use.initial, self.env.first)] + [
                ("ask", self.use.pool[:, 0, :1], self.env.training(self.use.pool[:, 0, 0], 0)[:, None]),
                ("audit", self.use.pool[:, av.ASK, :1],
                 self.env.audit(self.use.pool[:, av.ASK, 0], 0)[:, None])]:
            table = self.training if kind == "ask" else self.exam.after
            clean = av.move(x, table)
            self.assertTrue((obs.sum(-1) == av.K).all())
            self.assertTrue(np.isin((clean * obs).sum(-1), (av.K-2, av.K-1)).all())

    def test_audit_distinguishes_both_addresses_from_one(self):
        old = np.arange(av.N)[None]
        alt = old.copy()
        alt[0, :2] = [1, 0]
        # İki adresi birlikte taşımak değişimi gizler. Tekini yoklamak açığa çıkarır.
        pool = _loop_rows((0, 1, 2, 3, 4), (2, 3, 4, 5, 6), (0, 2, 3, 4, 5))[None]
        assert_array_equal(av.pick_audit(pool, alt, old, False), pool[:, 2])
        assert_array_equal(av.pick_audit(pool, alt, old, True), pool[:, 0])

    def test_audit_threshold_and_rollback(self):
        old = np.tile(np.arange(av.N), (3, 1))
        alt = old.copy()
        alt[:, :2] = [1, 0]
        pair = _loop_rows((0, 2, 3, 4, 5), (1, 2, 3, 4, 5))
        first = np.tile(pair, (3, av.INITIAL // 2, 1))
        pool = np.tile(pair[0], (3, av.ASK + av.AUDIT, av.OPTIONS, 1))
        use = av.Use(old, first, pool)

        def audit(x, t):
            # Dört turda toplam öneri avantajları sırasıyla +2, +1, -2.
            choices = ((1, 1, 1, 0), (1, 1, 2, 0), (1, 0, 0, 0))
            replies = _loop_rows((0, 2, 3, 4, 6), (1, 2, 3, 4, 6), (2, 3, 4, 5, 6))
            return replies[[row[t] for row in choices]]

        env = av.Environment(av.move(first, alt), None, audit)
        result = av.learn(use, env, budget=0)
        unchecked = av.learn(use, env, policy="noaudit", budget=0)
        assert_array_equal(result.proposal, alt)
        assert_array_equal(unchecked.proposal, result.proposal)
        assert_array_equal(result.saved[0], alt[0])
        assert_array_equal(result.saved[1:], old[1:])
        assert_array_equal(result.rollback, [False, True, True])
        assert_array_equal(unchecked.saved, alt)

    def test_packed_write_roundtrip_and_overwrite(self):
        old = np.tile(np.arange(av.N), (4, 1))
        alt = old.copy()
        for i, size in enumerate((2, 3, 4)):
            alt[i, :size] = np.roll(alt[i, :size], 1)
        ok = np.array([True, False, True, True])
        baseline, expected = old.copy(), np.where(ok[:, None], alt, old)
        out = av.write(old, alt, ok)
        blind = av.write(old, alt, ok, overwrite=True)
        alt.fill(-1)
        old.fill(-1)
        assert_array_equal(out.slots, [2, 0, 4, 0])
        assert_array_equal(out.changed, [True, True, True, False])
        assert_array_equal(out.rollback, [False, True, False, False])
        assert_array_equal(out.saved, expected)
        assert_array_equal(out.old, baseline)
        assert_array_equal(blind.old, expected)
        self.assertFalse(np.shares_memory(out.saved, out.old))

    def test_retry_only_reopens_rolled_back_rows(self):
        log = []
        main = av.learn(self.use, self.env, log=log)
        retry = np.flatnonzero(main.rollback)
        self.assertGreater(len(retry), 0)
        stats = av.history_stats(main, self.exam)
        self.assertEqual(stats["retried"], len(retry))
        local = np.isin(self.exam.kinds, av.LOCAL)
        changed = main.saved[local] != self.use.old[local]
        self.assertEqual(stats["payload"], 2 * changed.sum(1).mean())
        stable = (self.exam.before == self.exam.after)[local]
        retained = (main.saved[local] == self.exam.before[local])[stable]
        self.assertEqual(stats["preserved"], retained.mean())

        for random in (False, True):
            calls = []

            def audit(x, step, ix):
                assert_array_equal(ix, retry)
                self.assertEqual(step, av.AUDIT + len(calls))
                pool = self.use.pool[ix, av.ASK + step]
                self.assertTrue((pool == x[:, None]).all(-1).any(1).all())
                calls.append(step)
                return self.env.audit(x, step, ix)

            host = self.env._replace(training=None, audit=audit)
            final = av.retry(self.use, host, main, log, random=random)
            self.assertEqual(len(calls), av.AUDIT + av.RECHECK)
            self.assertEqual(stats["retry_queries"], len(calls) * len(retry))
            assert_array_equal(final.saved[~main.rollback], main.saved[~main.rollback])
            assert_array_equal(final.old, self.use.old)

    def test_target_denominator_and_replay_from_saved_record(self):
        old = np.tile(np.arange(av.N), (3, 1))
        alt = old.copy()
        alt[:2, :2] = [1, 0]
        active = _loop_rows((0, 2, 3, 4, 5), (1, 2, 3, 4, 5), (0, 2, 3, 4, 6))
        stable = _loop_rows((0, 1, 2, 3, 4), (2, 3, 4, 5, 6), (2, 3, 4, 5, 7))
        x = np.stack((np.vstack((active, stable[:1])),
                      np.vstack((active[:1], stable)), np.vstack((active[:1], stable))))
        exam = av.Exam(np.array(["swap", "swap", "same"]), old, alt, x, x)
        ok = np.array([True, False, False])
        out = av.write(old, alt, ok)
        # Öneri doğru olsa da ikinci değişiklik geri alındı. Üç doğru / dört ayrışma.
        rates = av.assess(out, exam)
        row = rates["local"]
        self.assertEqual((row["cases"], row["divergence"], row["fixed"]), (2, 4, 3))
        self.assertEqual(row["targeted"], .75)
        self.assertEqual(row["exact"], 7/8)
        self.assertEqual(row["stable"], 1.)
        self.assertEqual(row["address"], .5)
        self.assertEqual(row["restored"], .5)
        self.assertEqual(row["recalled"], 1.)
        self.assertEqual(rates["same"]["divergence"], 0)
        self.assertEqual(rates["same"]["targeted"], 0.)
        overwrite = av.write(old, alt, ok, overwrite=True)
        self.assertEqual(av.assess(overwrite, exam)["local"]["recalled"], 5/8)


class TestChunks006(unittest.TestCase):
    def test_c_bank_budget_and_lengths(self):
        lib = [divmod(i, av.OPS) for i in range(8)]
        learned = av.c_candidates(6001, lib)
        plain = av.c_candidates(6001, [])
        for bank in (learned, plain):
            self.assertEqual(len(bank), 1152)
            self.assertEqual(len(set(bank)), 1152)
            self.assertEqual([sum(len(p) == n for p in bank) for n in (4, 5, 6)],
                             [384, 384, 384])
            self.assertTrue(all(0 <= j < av.OPS for p in bank for j in p))
        self.assertTrue(set(av.c_join(lib, 4)).issubset(learned))
        self.assertTrue(set(plain[:96]).issubset(learned))
        self.assertEqual(learned, av.c_candidates(6001, list(reversed(lib))))

    def test_c_learns_pairs_without_intermediate_labels(self):
        rng = np.random.default_rng(6007)
        maps = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        lib = [divmod(i, av.OPS) for i in range(8)]
        paths = lib*4 + [(5, 5)]
        rng.shuffle(paths)
        x = av.groups(rng, len(paths)*4, set()).reshape(len(paths), 4, av.N)
        y = np.zeros_like(x)
        for j, (a,b) in enumerate(paths):
            for src in range(av.N):
                y[j, :, maps[b, maps[a, src]]] = x[j, :, src]
        self.assertEqual(set(av.c_learn((x, y), maps)), set(lib))
        duplicate = av.c_tables([paths[0], paths[0]], maps)
        self.assertFalse(av.c_rank((x[:1], y[:1]), duplicate)[1].any())

    def test_c_tasks_disjoint_and_frozen(self):
        rng = np.random.default_rng(6001)
        maps = np.stack([rng.permutation(av.N) for _ in range(av.OPS)])
        used = set()
        warm, _ = av.c_examples(rng, used, [(1,2), (2,1)], maps, 4, 0)
        bank = av.c_candidates(6007, [])
        paths = [bank[i] for i in (0, 384, 768, 1, 385, 769)]
        demo, query = av.c_examples(rng, used, paths, maps, 8, 24)
        inputs = np.vstack([x.reshape(-1, av.N) for x in (warm[0], demo[0], query[0])])
        self.assertEqual(len(used), len(inputs))
        self.assertEqual(len(np.unique(inputs, axis=0)), len(inputs))
        patterned = np.arange(len(paths)) < 3
        def grades(y):
            return av.c_measure(bank, maps, demo, (query[0], y), paths, patterned, "a")
        a, b = grades(query[1]), grades(np.zeros_like(query[1]))
        for name in ("a", "flat_a"):
            self.assertEqual(a[name], b[name])
            self.assertEqual(a[name+"_coverage"], 1.)
            self.assertGreater(a[name+"_exact"], b[name+"_exact"])

    def test_c_summary(self):
        z = av.chunks(6001)
        json.dumps(z, allow_nan=False)
        self.assertEqual(z["budget"], 1152)
        self.assertTrue(all(0 <= v <= 1 for k,v in z.items() if k != "budget"))
        for name in ("learned", "random", "atomic"):
            for k in (name, "flat_"+name):
                self.assertAlmostEqual(z[k], sum(z[k+"_"+str(n)] for n in (4,5,6))/3)
                self.assertLessEqual(z[k], z[k+"_coverage"])
                self.assertLessEqual(z[k+"_exact"], z[k+"_f1"])
                self.assertLessEqual(z[k]+z[k+"_wrong"], 1.00000001)


class Protocol006(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import io
        import contextlib
        with patch.object(av,"SCAN",av.DEV[:1]), patch.object(av,"TEST",av.DEV[1:]), \
             contextlib.redirect_stdout(io.StringIO()):
            cls.demo = json.loads(json.dumps(av.run(), allow_nan=False))

    def test_rebuild_and_control_counts(self):
        for name, row in zip(("tarama","dogrulama"), self.demo["runs"]):
            rebuilt = av.summarize([row])
            self.assertEqual(rebuilt, self.demo["results"][name])
            self.assertEqual(set(row["arms"]), set(av.MODES))
            self.assertEqual(len(rebuilt["decision"]["checks"]),14)
            self.assertEqual(len(set(av.MODES)),22)
            self.assertEqual(rebuilt["totals"]["D_main"]["local"]["cases"],16)
            self.assertEqual(rebuilt["totals"]["D_before"]["local"]["corrected"],0)
            for k, kinds in rebuilt["totals"].items():
                for item in kinds.values():
                    self.assertTrue(0 <= item["corrected"] <= item["opportunities"] <= item["divergence"])
                    self.assertTrue(0 <= item["fixed"] <= item["divergence"])
                    self.assertEqual(item["commits"]+item["reverted"],item["proposed"])
            for k in ("D_overwrite", "D_noaudit", "D_retry", "D_retry_random"):
                self.assertEqual(row["arms"][k]["local"]["opportunities"],
                                 row["arms"]["D_main"]["local"]["opportunities"])
            self.assertEqual(row["arms"]["D_overwrite"]["local"]["recovery"],
                             row["arms"]["D_main"]["local"]["recovery"])

    def test_opportunities_exclude_already_correct(self):
        original = np.arange(av.N)[None]
        moved = original.copy()
        moved[0, :2] = [1,0]
        x = _loop_rows((0,2,3,4,5), (0,1,2,3,4))[None]
        exam = av.Exam(np.array(["swap"]),original,moved,x,x)
        ok = np.array([True])
        out = av.write(original,moved,ok)
        row = av.assess(out, exam, original)["local"]
        self.assertEqual([row[k] for k in ("divergence","opportunities","corrected")],[1,1,1])
        row = av.assess(out, exam, moved)["local"]
        self.assertEqual([row[k] for k in ("divergence","opportunities","corrected")],[1,0,0])

    def test_protocol_seeds_and_limit(self):
        seeds = av.SCAN+av.TEST+av.DEV
        self.assertEqual(len(set(seeds)),18)
        self.assertEqual([r["seed"] for r in self.demo["runs"]],list(av.DEV))
        with self.assertRaises(ValueError):
            av.learn(None, None, budget=av.ASK+1)
        with self.assertRaises(ValueError):
            av.learn(None, None, budget=-1)
        with self.assertRaises(ValueError):
            av.summarize([dict(arms={})])

    def test_notebook_is_self_contained_and_save_block_matches(self):
        from pathlib import Path
        directory = Path(__file__).parent
        def code(path):
            doc = json.loads(path.read_text(encoding="utf8"))
            c, = [c for c in doc["cells"] if c["cell_type"]=="code"]
            self.assertEqual(c["outputs"],[])
            self.assertIsNone(c["execution_count"])
            return "".join(c["source"])
        def saving(s):
            return s[s.index("# Kayıt bileşenleri"):s.index("import matplotlib.pyplot as plt")]
        source = code(directory/"AVUL_006.ipynb")
        compile(source, "AVUL_006.ipynb", "exec")
        before = code(directory.parent/"005"/"AVUL_005.ipynb")
        self.assertEqual(saving(source),saving(before).replace("005","006"))
        self.assertEqual(source.count("= kayit_sor()"),1)
        py = (directory/"avul006.py").read_text(encoding="utf8")
        self.assertIn(py.split('if __name__=="__main__":')[0].rstrip(),source)
        scope = dict(vars(av))
        exec(saving(source).split("report, _avul_id")[0], scope)
        with self.assertRaises(RuntimeError):
            scope["avul_dosyalar"](self.demo,"test")
        for answer, truth in [("E",True),("evet",True),("H",False),("",False)]:
            self.assertIs(scope["kayit_sor"](lambda _: answer),truth)


if __name__ == "__main__":
    unittest.main()
