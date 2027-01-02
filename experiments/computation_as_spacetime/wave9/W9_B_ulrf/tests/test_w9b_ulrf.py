#!/usr/bin/env python3
"""Independent checker for the W9-B ULRF lab.

Reads tables/E2_ulrf.json, tables/VASS_example.json and results.json,
re-implements semi-Thue stepping, the branch-tree enumeration, the VASS
simulation and the sample TM/semi-Thue correspondence from scratch (does
not import w9b_ulrf.py).  It checks only finite facts; it does NOT verify
non-context-freeness, Kolmogorov complexity, randomness, noncomputability
or any infinite-branch limit.
"""

import hashlib
import json
import os
import unittest
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
E2_PATH = os.path.join(LAB, "tables", "E2_ulrf.json")
VASS_PATH = os.path.join(LAB, "tables", "VASS_example.json")
RESULTS_PATH = os.path.join(LAB, "results.json")

DEPTH = 6
DET_CAP = 200


def load_json(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


# -------------------- independent semi-Thue machinery --------------------

def sites(word, lhs):
    n = len(lhs)
    return [j for j in range(len(word) - n + 1) if word[j:j + n] == lhs]


def all_apps(word, rules):
    out = []
    for r in rules:
        for j in sites(word, r["lhs"]):
            out.append((r, j))
    return out


def rewrite(word, r, j):
    return word[:j] + list(r["rhs"]) + word[j + len(r["lhs"]):]


def kind_of(word, rules):
    apps = all_apps(word, rules)
    if not apps:
        return "dead", []
    br = [(r, j) for (r, j) in apps if r["branch"]]
    de = [(r, j) for (r, j) in apps if not r["branch"]]
    if br and de:
        return "mixed", apps
    if br:
        labs = [r["label"] for (r, j) in br]
        if len(labs) != len(set(labs)):
            return "dup", br
        return "branch", br
    if len(de) == 1:
        return "det", de[0]
    return "nondet", de


def close_det(word, rules, cap=DET_CAP):
    w = list(word)
    steps = 0
    while steps <= cap:
        k, info = kind_of(w, rules)
        if k in ("branch", "dead"):
            return k, w, info, steps
        if k != "det":
            return "error-" + k, w, info, steps
        r, j = info
        w = rewrite(w, r, j)
        steps += 1
    return "cap", w, [], steps


def rec_of(word):
    # record is the prefix before the first '|'
    if "|" not in word:
        return None
    return tuple(word[:word.index("|")])


def analytic_prefix(w):
    n = len(w)
    if all(c == "0" for c in w):
        return True
    if all(c == "3" for c in w):
        return True
    i = 0
    runs = []
    for sym in ("0", "1", "2", "3"):
        c = 0
        while i < n and w[i] == sym:
            c += 1
            i += 1
        runs.append(c)
    if i != n:
        return False
    a, b, c, e = runs
    if a == 0:
        return False
    if c == 0 and e == 0 and 1 <= b <= a:
        return True
    if b == a and 1 <= c <= a and e == 0:
        return True
    if b == a and c == a and e >= 0:
        return True
    return False


def walk(labels, rules, seed):
    w = list(seed)
    k, info = kind_of(w, rules)
    if k != "branch":
        return "bad-seed", w
    for lab in labels:
        hit = [(r, j) for (r, j) in info if r["label"] == lab]
        if not hit:
            return "invalid", w
        r, j = hit[0]
        w = rewrite(w, r, j)
        k2, w2, i2, _ = close_det(w, rules)
        if k2 != "branch":
            return k2, w2
        w = w2
        k, info = kind_of(w, rules)
    return "branch", w


BIN4 = {"0": "00", "1": "01", "2": "10", "3": "11"}


def code_of(w):
    enc = "".join(BIN4[c] for c in w)
    return "1" * len(enc) + "0" + enc


class TestW9B(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e2 = load_json(E2_PATH)
        cls.vass = load_json(VASS_PATH)
        cls.res = load_json(RESULTS_PATH)
        cls.rules = cls.e2["rules"]
        cls.seed = cls.e2["seed"]
        cls.alpha = cls.e2["alphabet"]
        cls.phases = set(cls.e2["branch_phase_symbols"])
        cls.rules_sorted = sorted(cls.rules, key=lambda r: r["id"])

    # ---- E2 ----

    def test_01_e2_schema(self):
        self.assertEqual(len(self.alpha), 15)
        self.assertEqual(len(set(self.alpha)), 15)
        self.assertEqual(len(self.rules), 15)
        self.assertEqual(sum(1 for r in self.rules if r["branch"]), 8)
        self.assertEqual(sum(1 for r in self.rules if not r["branch"]), 7)
        self.assertEqual(max(len(r["lhs"]) for r in self.rules), 3)
        self.assertEqual(max(len(r["rhs"]) for r in self.rules), 4)
        ids = [r["id"] for r in self.rules]
        self.assertEqual(len(ids), len(set(ids)))
        for r in self.rules:
            self.assertTrue(set(r["lhs"]) <= set(self.alpha))
            self.assertTrue(set(r["rhs"]) <= set(self.alpha))
            self.assertTrue(len(r["lhs"]) >= 1)
            if r["branch"]:
                self.assertIn(r["label"], self.e2["record_symbols"])
            else:
                self.assertIsNone(r["label"])
        self.assertTrue(all(s in self.alpha for s in self.seed))
        for ph in self.phases:
            labs = [r["label"] for r in self.rules if r["branch"] and ph in r["lhs"]]
            self.assertEqual(len(labs), len(set(labs)), "per-phase labels not unique")
        self.assertFalse(self.res["checks"]["branch_labels_unique_global"])
        self.assertTrue(self.res["checks"]["branch_labels_unique_per_phase"])

    def test_02_e2_branch_tree_prefix(self):
        records = {d: set() for d in range(DEPTH + 1)}
        records[0].add(())
        frontier = [tuple(self.seed)]
        dead = []
        max_steps = 0
        for d in range(DEPTH):
            nxt = []
            for wt in frontier:
                w = list(wt)
                k, info = kind_of(w, self.rules)
                self.assertEqual(k, "branch", f"non-branch frontier state {w}")
                for (r, j) in info:
                    w1 = rewrite(w, r, j)
                    k2, w2, _i2, steps = close_det(w1, self.rules)
                    max_steps = max(max_steps, steps)
                    self.assertIn(k2, ("branch", "dead"))
                    if k2 == "dead":
                        dead.append(tuple(w2))
                    else:
                        rec = rec_of(w2)
                        records[d + 1].add(rec)
                        nxt.append(tuple(w2))
            frontier = nxt
        self.assertEqual(dead, [])
        self.assertEqual(self.res["checks"]["dead_ends_reachable_count"], 0)
        self.assertEqual(max_steps, self.res["checks"]["max_deterministic_steps_seen"])
        for d in range(DEPTH + 1):
            expected = {
                w for w in product(self.e2["record_symbols"], repeat=d)
                if analytic_prefix(w)
            }
            self.assertEqual(records[d], expected, f"depth {d}")
            self.assertEqual(len(records[d]), d + 1)
            self.assertEqual(self.res["checks"]["records_at_depth"][str(d)], d + 1)

    def test_03_e2_lassos_and_invalid(self):
        samples = [
            (["0"] * 12, "0" * 12),
            (["3"] * 12, "3" * 12),
            (["0", "0", "1", "1", "2", "2"] + ["3"] * 6, "001122" + "3" * 6),
            (["0", "1", "2"] + ["3"] * 9, "012" + "3" * 9),
            (["0", "0", "0", "1", "1", "1", "2", "2", "2"] + ["3"] * 3,
             "000111222" + "3" * 3),
        ]
        for labels, expected in samples:
            k, w = walk(labels, self.rules, self.seed)
            self.assertEqual(k, "branch", labels)
            self.assertEqual("".join(rec_of(w)), expected)
        invalid = [
            ["0", "0", "1", "1", "1"],
            ["0", "0", "1", "2"],
            ["0", "1", "2", "2"],
            ["0", "0", "1", "1", "2", "3"],
            ["0", "1", "0"],
            ["0", "0", "3"],
        ]
        for labels in invalid:
            k, _w = walk(labels, self.rules, self.seed)
            self.assertEqual(k, "invalid", labels)

    def test_04_e2_type_codes(self):
        recs = []
        for d in range(DEPTH + 1):
            recs.extend(
                w for w in product(self.e2["record_symbols"], repeat=d)
                if analytic_prefix(w)
            )
        codes = [code_of(w) for w in recs]
        self.assertEqual(len(codes), len(set(codes)))
        cset = set(codes)
        for c in codes:
            self.assertEqual(len(c), 4 * ((len(c) - 1) // 4) + 1)
            assert c.count("0") >= 1
            pos = c.find("0")
            self.assertTrue(pos == (len(c) - 1) // 2)
            self.assertTrue(all(ch in "01" for ch in c))
            for i in range(1, len(c)):
                self.assertNotIn(c[:i], cset)

    # ---- VASS / Dickson ----

    def _fire(self, m, t):
        self.assertTrue(all(m[i] >= t["pre"][i] for i in range(len(m))))
        return tuple(m[i] - t["pre"][i] + t["post"][i] for i in range(len(m)))

    def _sim(self, word, start):
        m = tuple(start)
        out = [m]
        trans = {t["label"]: t for t in self.vass["transitions"]}
        for lab in word:
            t = trans[lab]
            if not all(m[i] >= t["pre"][i] for i in range(len(m))):
                return None, out
            m = self._fire(m, t)
            out.append(m)
        return m, out

    def test_05_vass_monotonicity(self):
        trans = self.vass["transitions"]
        n = len(self.vass["places"])
        count = 0
        for m in product(range(4), repeat=n):
            for mp in product(range(4), repeat=n):
                if not all(m[i] <= mp[i] for i in range(n)):
                    continue
                for t in trans:
                    if not all(m[i] >= t["pre"][i] for i in range(n)):
                        continue
                    count += 1
                    self.assertTrue(all(mp[i] >= t["pre"][i] for i in range(n)))
                    fm = tuple(m[i] - t["pre"][i] + t["post"][i] for i in range(n))
                    fmp = tuple(mp[i] - t["pre"][i] + t["post"][i] for i in range(n))
                    self.assertTrue(all(fm[i] <= fmp[i] for i in range(n)))
        self.assertEqual(count, 1320)
        self.assertEqual(self.res["checks"]["vass_monotonicity_checks"], 1320)

    def test_06_vass_dickson_replay(self):
        m0 = tuple(self.vass["initial_marking"])
        word = []
        for k in range(1, 11):
            word += list("a" * k + "b" * k + "c" * k)
        end, marks = self._sim(word, m0)
        self.assertEqual(end, m0)
        # marking at each block boundary (after a^k b^k c^k, k=1..10)
        pos = 0
        boundaries = [m0]
        for k in range(1, 11):
            pos += 3 * k
            boundaries.append(marks[pos])
        self.assertTrue(all(b == m0 for b in boundaries))
        # find first i<j with m_i <= m_j
        pair = None
        for i in range(len(boundaries)):
            for j in range(i + 1, len(boundaries)):
                if all(boundaries[i][p] <= boundaries[j][p]
                       for p in range(len(m0))):
                    pair = (i, j)
                    break
            if pair:
                break
        self.assertEqual(pair, (0, 1))
        block = word[0:3]
        self.assertEqual(block, list("abc"))
        # replay block from m_j for many periods
        m = boundaries[pair[1]]
        trans = {t["label"]: t for t in self.vass["transitions"]}
        for _ in range(100):
            for lab in block:
                m = self._fire(m, trans[lab])
        self.assertEqual(m, m0)
        # replay a single 'a' from the marking after one 'a'
        m, _ = self._sim("a", m0)
        for _ in range(50):
            m = self._fire(m, trans["a"])
        self.assertEqual(m, (1, 51, 0))

    def test_07_vass_finite_return_windows(self):
        m0 = tuple(self.vass["initial_marking"])
        for n in range(1, 4):
            ordered = 0
            total = 0
            for tup in product("abc", repeat=3 * n):
                w = "".join(tup)
                end, _ = self._sim(w, m0)
                if end == m0:
                    total += 1
                    if w == "a" * n + "b" * n + "c" * n:
                        ordered += 1
            self.assertEqual(ordered, 1)
            self.assertEqual(self.res["checks"]["vass_finite_return_windows"][str(n)]
                             ["total_returning_words"], total)
        self.assertEqual(self.res["checks"]["vass_finite_return_windows"]["2"]
                         ["total_returning_words"], 5)
        self.assertEqual(self.res["checks"]["vass_finite_return_windows"]["3"]
                         ["total_returning_words"], 42)

    # ---- TM -> semi-Thue sample ----

    def test_08_tm_semi_thue_sample(self):
        tape = ["0", "1", "_"]
        delta = {
            ("q0", "0"): ("q1", "1", "R"),
            ("q0", "1"): ("q1", "0", "R"),
            ("q0", "_"): ("H", "0", "R"),
            ("q1", "0"): ("q1", "1", "R"),
            ("q1", "1"): ("q0", "0", "L"),
            ("q1", "_"): ("H", "1", "R"),
        }

        def hd(q, a):
            return "(" + q + "," + a + ")"

        rules = []
        for (q, a), (q2, b, d) in sorted(delta.items()):
            h = hd(q, a)
            for c in tape:
                if d == "R":
                    rules.append(([h, c], [b, hd(q2, c)]))
                else:
                    rules.append(([c, h], [hd(q2, c), b]))
            if d == "R":
                rules.append(([h, "$"], [b, hd(q2, "_"), "$"]))
            else:
                rules.append((["$", h], ["$", hd(q2, "_"), b]))
        self.assertEqual(len(rules), 24)
        self.assertEqual(max(len(l) for l, _ in rules), 2)
        self.assertEqual(max(len(r) for _, r in rules), 3)

        def tm_step(word):
            hs = [(i, s) for i, s in enumerate(word)
                  if s.startswith("(") and s.endswith(")")]
            self.assertEqual(len(hs), 1)
            hp, hsym = hs[0]
            q, a = hsym[1:-1].split(",")
            if q == "H" or (q, a) not in delta:
                return None
            q2, b, d = delta[(q, a)]
            if d == "R":
                if word[hp + 1] == "$":
                    return word[:hp] + [b, hd(q2, "_"), "$"]
                c = word[hp + 1]
                return word[:hp] + [b, hd(q2, c)] + word[hp + 2:]
            if word[hp - 1] == "$":
                return word[:hp - 1] + ["$", hd(q2, "_"), b] + word[hp + 1:]
            c = word[hp - 1]
            return word[:hp - 1] + [hd(q2, c), b] + word[hp + 1:]

        def st_step(word):
            out = []
            for lhs, rhs in rules:
                n = len(lhs)
                for j in range(len(word) - n + 1):
                    if word[j:j + n] == lhs:
                        out.append(word[:j] + list(rhs) + word[j + n:])
            return out

        w_tm = ["$", "(q0,0)", "1", "0", "$"]
        w_st = list(w_tm)
        steps = 0
        while True:
            nxt = tm_step(w_tm)
            choices = st_step(w_st)
            if nxt is None:
                self.assertEqual(choices, [])
                break
            self.assertEqual(len(choices), 1)
            self.assertEqual(choices[0], nxt)
            w_tm = nxt
            w_st = choices[0]
            steps += 1
            self.assertLess(steps, 30)
        self.assertEqual(steps, 6)
        self.assertEqual(w_tm, ["$", "0", "1", "1", "1", "(H,_)", "$"])

    # ---- results consistency ----

    def test_09_results_and_hashes(self):
        with open(E2_PATH, "r", encoding="utf-8") as f:
            e2_text = f.read()
        with open(VASS_PATH, "r", encoding="utf-8") as f:
            vass_text = f.read()
        e2_sha = hashlib.sha256(e2_text.encode("utf-8")).hexdigest()
        vass_sha = hashlib.sha256(vass_text.encode("utf-8")).hexdigest()
        c = self.res["checks"]
        self.assertEqual(c["E2_table_sha256"], e2_sha)
        self.assertEqual(c["VASS_table_sha256"], vass_sha)
        self.assertEqual(c["alphabet_size"], 15)
        self.assertEqual(c["rule_count"], 15)
        self.assertEqual(c["branch_rule_count"], 8)
        self.assertEqual(c["deterministic_rule_count"], 7)
        self.assertEqual(c["max_lhs_len"], 3)
        self.assertEqual(c["max_rhs_len"], 4)
        self.assertEqual(c["dead_ends_reachable_count"], 0)
        self.assertEqual(c["bad_states_seen"], 0)
        self.assertEqual(c["tm_steps_simulated"], 6)
        self.assertEqual(c["tm_rule_count"], 24)
        self.assertTrue(c["ALL_CHECKS_PASS"])
        self.assertTrue(c["records_match_analytic_prefix"])
        self.assertTrue(c["invalid_extensions_all_invalid"])
        self.assertTrue(c["lasso_samples_all_match"])
        self.assertTrue(c["type_codes_injective_depths_0_D"])
        self.assertTrue(c["type_codes_prefix_free_depths_0_D"])
        self.assertTrue(c["vass_monotonicity_ok"])
        self.assertTrue(c["vass_period_valid"])
        self.assertTrue(c["vass_ordered_return_windows_ok"])
        self.assertTrue(c["tm_step_correspondence_ok"])
        self.assertTrue(c["tm_halted"])


if __name__ == "__main__":
    unittest.main()
