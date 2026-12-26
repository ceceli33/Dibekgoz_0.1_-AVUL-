"""AVUL 000 • bağımsız denetimler. python3 -m unittest -v"""
import hashlib
import json
import unittest
from pathlib import Path

import avul as a
import numpy as np


class Check(unittest.TestCase):
    def test_mesh(self):
        g = a.grid()
        self.assertEqual(int(g.sum()), 108)
        self.assertEqual(int(g[a.C].sum()), 6)
        for seed in a.SEEDS:
            m = a.rewire(g, np.random.default_rng(seed + 20000))
            self.assertFalse(np.array_equal(m, g))
            np.testing.assert_array_equal(m, m.T)
            np.testing.assert_array_equal(g.sum(0), m.sum(0))
            np.testing.assert_array_equal(a.distances(g, [a.C]), a.distances(m, [a.C]))

    def test_all_input_patterns(self):
        for seed in a.SEEDS:
            rng = np.random.default_rng(seed)
            enc = {m: a.Encoder(seed, m) for m in a.MODES}
            for mask in range(16):
                x = rng.normal(size=(4, 8))
                x[[not mask & (1 << i) for i in range(4)]] = 0
                h, cost = enc["secici"].encode(x)
                for mode in ("tam", "sabit"):
                    h2, _ = enc[mode].encode(x)
                    np.testing.assert_allclose(h, h2, rtol=0, atol=1e-12)
                self.assertEqual(cost[0], enc["rastgele"].encode(x)[1][0])
                self.assertLess(cost[0], 108)
                self.assertEqual(cost[0], sum(len(w) for _, w in enc["secici"].routes[mask][1]))
                self.assertEqual(enc["tam"].encode(x)[1][0], 108)

    def test_world(self):
        for seed in a.SEEDS:
            tr = list(a.scenes(seed))
            ev = list(a.scenes(seed, True))
            self.assertEqual((len(tr), len(ev)), (768, 384))
            self.assertTrue(set(x.tobytes() for x, _, _ in tr).isdisjoint(
                            x.tobytes() for x, _, _ in ev))
            for data in (tr, ev):
                o = np.array([v for _, v, _ in data])
                for i in range(4):
                    np.testing.assert_array_equal(np.bincount(o[:, i]), [len(o)//4]*4)
                self.assertTrue(all(x[y < 2].any(1).all() for x, y, _ in data))

    def test_feedback(self):
        b = a.Brain(41, "secici")
        b.observe(next(a.scenes(41))[0])
        b.learn(2, np.array([0.3, 0.]))
        self.assertTrue(b.w[2].any())
        self.assertFalse(b.w[[0, 1, 3]].any())

    def test_hold_and_no_test_updates(self):
        b = a.Brain(41, "secici")
        a.train(b, 41)
        data = list(a.scenes(41, True))
        b.observe(data[0][0])
        trace, w, p = b.trace.copy(), b.w.copy(), b.p.copy()
        b.wait(32)
        np.testing.assert_array_equal(b.trace, trace)
        report = a.evaluate(b, data)
        np.testing.assert_array_equal(w, b.w)
        np.testing.assert_array_equal(p, b.p)
        self.assertEqual(report["erased"], 0.25)
        self.assertLessEqual(report["neutral"], 0.5)

    def test_run_record(self):
        path = Path(__file__).with_name("sonuc.json")
        if not path.exists():
            self.skipTest("Arşiv sonucu yok")
        record = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(record["source_sha256"], hashlib.sha256(
            Path(a.__file__).read_bytes()).hexdigest())
        self.assertEqual(record["seeds"], list(a.SEEDS))
        for row in record["runs"]:
            self.assertEqual(row["dense_choice_mismatch"], 0)
            self.assertEqual(row["static_choice_mismatch"], 0)
            self.assertEqual(row["arms"]["secici"]["erased"], 0.25)
            self.assertEqual(row["arms"]["secici"]["cells"], row["arms"]["rastgele"]["cells"])


if __name__ == "__main__":
    unittest.main()
