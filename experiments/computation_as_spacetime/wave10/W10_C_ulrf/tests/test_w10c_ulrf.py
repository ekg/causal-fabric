#!/usr/bin/env python3
"""Independent checker for W10-C lab.  Re-implements stepping from serialized
tables; does NOT import the producer.  Finite diagnostics only."""
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(os.path.dirname(HERE), "tables")


def load(name):
    with open(os.path.join(TABLES, name), encoding="utf-8") as f:
        return json.load(f)


class TestW10C(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v1 = load("V1_petri.json")
        cls.buchi = load("Buchi_example.json")

    def fire_v1(self, word):
        m = list(self.v1["initial"])
        for ch in word:
            t = next(t for t in self.v1["transitions"] if t["label"] == ch)
            for i in range(len(m)):
                if m[i] < t["pre"][i]:
                    return None
            m = [m[i] - t["pre"][i] + t["post"][i] for i in range(len(m))]
        return m

    def test_v1_invariant_and_counts(self):
        # enumerate all fireable words up to length 6 and check marking formula
        frontier = [""]
        counts = [1]
        for n in range(1, 7):
            nxt = []
            for w in frontier:
                for ch in "abc":
                    w2 = w + ch
                    m = self.fire_v1(w2)
                    if m is not None:
                        exp = [1, w2.count("a") - w2.count("b"),
                               w2.count("b") - w2.count("c")]
                        self.assertEqual(m, exp, msg=w2)
                        nxt.append(w2)
            counts.append(len(nxt))
            frontier = nxt
        self.assertEqual(counts, [1, 1, 2, 4, 9, 21, 51])

    def test_ordered_prefix_cap(self):
        for p in range(4):
            for q in range(4):
                for r in range(4):
                    w = "a" * p + "b" * q + "c" * r
                    ok = self.fire_v1(w) is not None
                    self.assertEqual(ok, p >= q >= r, msg=(p, q, r))

    def test_periodic_omega_words(self):
        for period, reps in (("a", 15), ("ab", 15), ("abc", 15)):
            m = self.fire_v1(period * reps)
            self.assertIsNotNone(m, msg=period)
            self.assertEqual(m[0], 1)
            self.assertGreaterEqual(min(m), 0)

    def test_pumping_finite_diagnostic(self):
        n = 5
        w = "a" * n + "b" * n + "c" * n
        L = len(w)
        survivors = 0
        total = 0
        for start in range(L):
            for end in range(start + 1, min(L, start + n) + 1):
                for p in range(start, end + 1):
                    for q in range(p, end + 1):
                        v, x, y = w[start:p], w[p:q], w[q:end]
                        if not v and not y:
                            continue
                        total += 1
                        ok_both = True
                        for i in (0, 2):
                            wp = w[:start] + v * i + x + y * i + w[end:]
                            pa, pb, pc = wp.count("a"), wp.count("b"), wp.count("c")
                            if not (pa >= pb >= pc):
                                ok_both = False
                        if ok_both:
                            survivors += 1
        self.assertGreater(total, 0)
        self.assertEqual(survivors, 0)

    def test_buchi_pump(self):
        def run(word):
            q = self.buchi["initial_state"]
            c = list(self.buchi["initial_counter"])
            tr = [(q, tuple(c))]
            for ch in word:
                t = next(t for t in self.buchi["transitions"] if t["label"] == ch)
                if t["from"] != q or any(c[i] < t["pre"][i] for i in range(len(c))):
                    return None
                c = [c[i] - t["pre"][i] + t["post"][i] for i in range(len(c))]
                q = t["to"]
                tr.append((q, tuple(c)))
            return tr

        word = "a" * 4 + "b" + "c" * 5
        tr = run(word)
        self.assertIsNotNone(tr)
        fpos = [i for i, (q, _) in enumerate(tr) if q == "f"]
        self.assertEqual(len(fpos), 6)
        pair = None
        for ii in range(len(fpos)):
            for jj in range(ii + 1, len(fpos)):
                i, j = fpos[ii], fpos[jj]
                if all(tr[i][1][k] <= tr[j][1][k] for k in range(len(tr[i][1]))):
                    pair = (i, j)
                    break
            if pair:
                break
        self.assertIsNotNone(pair)
        i, j = pair
        block = word[i:j]
        cur = list(tr[j][1])
        for _ in range(5):
            q = "f"
            for ch in block:
                t = next(t for t in self.buchi["transitions"] if t["label"] == ch)
                self.assertEqual(t["from"], q)
                self.assertFalse(any(cur[k] < t["pre"][k] for k in range(len(cur))))
                cur = [cur[k] - t["pre"][k] + t["post"][k] for k in range(len(cur))]
                q = t["to"]
            self.assertEqual(q, "f")

    def test_v1_dickson_replay(self):
        m = list(self.v1["initial"])
        tr = [tuple(m)]
        word = "ab" * 6
        for ch in word:
            t = next(t for t in self.v1["transitions"] if t["label"] == ch)
            m = [m[i] - t["pre"][i] + t["post"][i] for i in range(len(m))]
            tr.append(tuple(m))
        even = list(range(0, len(tr), 2))
        pair = None
        for ii in range(len(even)):
            for jj in range(ii + 1, len(even)):
                i, j = even[ii], even[jj]
                if all(tr[i][k] <= tr[j][k] for k in range(len(tr[i]))):
                    pair = (i, j)
                    break
            if pair:
                break
        self.assertIsNotNone(pair)
        i, j = pair
        block = word[i:j]
        cur = list(tr[j])
        for _ in range(5):
            for ch in block:
                t = next(t for t in self.v1["transitions"] if t["label"] == ch)
                self.assertFalse(any(cur[k] < t["pre"][k] for k in range(len(cur))))
                cur = [cur[k] - t["pre"][k] + t["post"][k] for k in range(len(cur))]

    def test_tables_have_required_fields(self):
        self.assertEqual(self.v1["places"], ["q", "A", "B"])
        self.assertEqual(self.v1["initial"], [1, 0, 0])
        self.assertEqual(len(self.v1["transitions"]), 3)
        self.assertEqual(set(self.buchi["accepting_states"]), {"f"})
        self.assertEqual(len(self.buchi["transitions"]), 3)


if __name__ == "__main__":
    unittest.main()
