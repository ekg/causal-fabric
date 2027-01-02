#!/usr/bin/env python3
"""Independent checker for the W7-A ULRF lab.

Recomputes the finite combinatorial/syntactic facts from scratch without
importing w7a_ulrf.py and cross-checks the recorded results.json summary.
It does NOT verify Kolmogorov complexity, Martin-Lof randomness, or any
infinite-limit/universality claim.
"""

import hashlib
import json
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
LAB_DIR = os.path.dirname(HERE)
RESULTS = os.path.join(LAB_DIR, "results.json")
BITS = ("0", "1")


def load_results():
    with open(RESULTS, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# independent helpers
# ---------------------------------------------------------------------------

def extensions(word, rules):
    out = []
    for ri, (lhs, rhs) in enumerate(rules):
        for j in range(len(word) - len(lhs) + 1):
            if word[j:j + len(lhs)] == lhs:
                out.append((ri, word[:j] + rhs + word[j + len(lhs):]))
    return out


def prefix_free(codes):
    s = set(codes)
    for w in s:
        for i in range(len(w)):
            if w[:i] in s:
                return False
    return True


def type_code(w):
    return "1" * len(w) + "0" + w


def reachable_cycle_lasso(n, edges, start):
    """Independently find a lasso or return None.

    Brute force: enumerate all walks from start of length <= n, and look for
    a first repeated state; a walk v0...vk with vk=vj (j<k) gives prefix
    v0...vj and cycle vj...vk.
    """
    adj = {q: [] for q in range(n)}
    for q, a, q2 in edges:
        adj[q].append((a, q2))
    # BFS over (state, walk_states, walk_labels) up to depth n+1
    from collections import deque
    dq = deque([(start, [start], [])])
    while dq:
        q, states, labels = dq.popleft()
        for a, q2 in adj[q]:
            if q2 in states:
                j = states.index(q2)
                return states[:j], labels[:j], labels[j:] + [a], states[j:]
            if len(states) <= n:
                dq.append((q2, states + [q2], labels + [a]))
    return None


def simulate_lasso(edges, start, lasso, steps=6):
    pre_s, pre_l, cyc_l, cyc_s = lasso
    es = set(edges)
    q = start
    for i, a in enumerate(pre_l):
        nxt = pre_s[i + 1] if i + 1 < len(pre_s) else cyc_s[0]
        if (q, a, nxt) not in es:
            return False
        q = nxt
    if q != cyc_s[0]:
        return False
    for _ in range(steps):
        for i, a in enumerate(cyc_l):
            nxt = cyc_s[(i + 1) % len(cyc_s)]
            if (q, a, nxt) not in es:
                return False
            q = nxt
        if q != cyc_s[0]:
            return False
    return True


def has_zero_run(n, edges, start):
    adj = {q: [] for q in range(n)}
    for q, a, q2 in edges:
        if a == "0":
            adj[q].append(q2)
    seen = {start}
    stack = [start]
    while stack:
        q = stack.pop()
        for q2 in adj[q]:
            if q2 not in seen:
                seen.add(q2)
                stack.append(q2)
    # cycle among seen?
    def dfs(q, onstack, done):
        onstack.add(q)
        for q2 in adj[q]:
            if q2 not in seen:
                continue
            if q2 in onstack:
                return True
            if q2 not in done and dfs(q2, onstack, done):
                return True
        onstack.remove(q)
        done.add(q)
        return False
    done = set()
    for q in list(seen):
        if q not in done and dfs(q, set(), done):
            return True
    return False


# ---------------------------------------------------------------------------
# tests
# ---------------------------------------------------------------------------

class TestW7AUlrf(unittest.TestCase):

    def test_c4_explicit_semithue_ulrf(self):
        r = load_results()["checks"]["c4_ulrf"]
        alphabet = ("B", "0", "1")
        rules = [("B", "0B"), ("B", "1B")]
        self.assertEqual(set(alphabet), set(r["alphabet"]))
        self.assertEqual(rules, [tuple(x) for x in r["rules"]])
        self.assertEqual(r["seed"], "B")
        self.assertEqual(r["rule_count"], 2)
        self.assertLessEqual(max(len(l) for l, _ in rules), 1)
        self.assertLessEqual(max(len(x) for _, x in rules), 2)

        # finite derivation tree depth 6
        depth = 6
        hist = [("B", "")]
        nodes = [1]
        dead = 0
        for d in range(depth):
            nxt = []
            for word, bits in hist:
                exts = extensions(word, rules)
                if not exts:
                    dead += 1
                self.assertEqual(len(exts), 2)
                for ri, new in exts:
                    bit = rules[ri][1][0]
                    self.assertEqual(new, bits + bit + "B")
                    nxt.append((new, bits + bit))
            hist = nxt
            nodes.append(len(hist))
        self.assertEqual(dead, 0)
        self.assertEqual(nodes, [2 ** d for d in range(depth + 1)])
        self.assertEqual(set(bits for _w, bits in hist),
                         set("".join(b) for b in product(BITS, repeat=depth)))

        # type codes: injective at depth, prefix-free, length 2n+1
        codes_final = [type_code(bits) for _w, bits in hist]
        self.assertEqual(len(set(codes_final)), 2 ** depth)
        all_codes = set()
        for d in range(depth + 1):
            for bits in ("".join(b) for b in product(BITS, repeat=d)):
                all_codes.add(type_code(bits))
                self.assertEqual(len(type_code(bits)), 2 * d + 1)
        self.assertTrue(prefix_free(all_codes))
        # zero branch present and ultimately periodic
        self.assertIn(("0" * depth + "B", "0" * depth), hist)
        # compare with results.json
        self.assertEqual(r["dead_ends"], 0)
        self.assertEqual(r["nodes_by_depth"], [2 ** d for d in range(9)])

    def test_bounded_volume_lasso_enumeration(self):
        r = load_results()["checks"]["bounded_volume_graphs"]
        rows = {row["states"]: row for row in r["rows"]}
        for n in (1, 2):
            universe = [(q, a, q2) for q in range(n) for a in BITS
                        for q2 in range(n)]
            total = nonempty = verified = zero_runs = 0
            for mask in range(1 << len(universe)):
                edges = [universe[i] for i in range(len(universe))
                         if (mask >> i) & 1]
                for start in range(n):
                    total += 1
                    lasso = reachable_cycle_lasso(n, edges, start)
                    if lasso is None:
                        continue
                    nonempty += 1
                    if simulate_lasso(edges, start, lasso):
                        verified += 1
                    if has_zero_run(n, edges, start):
                        zero_runs += 1
            row = rows[n]
            self.assertEqual(row["start_graphs_total"], total)
            self.assertEqual(row["nonempty_infinite_path_set"], nonempty)
            self.assertEqual(row["lasso_verified"], verified)
            self.assertEqual(row["lasso_failures"], 0)
            self.assertEqual(row["every_nonempty_has_ultimately_periodic_path"],
                             nonempty == verified)
            self.assertEqual(row["graphs_with_infinite_all_zero_run"], zero_runs)
        # explicit one-state two-loop graph: all words of length 5 are paths
        edges = [(0, "0", 0), (0, "1", 0)]
        for bits in product(BITS, repeat=5):
            self.assertIn((0, bits[0], 0), edges)
        lasso = reachable_cycle_lasso(1, edges, 0)
        self.assertIsNotNone(lasso)
        self.assertTrue(simulate_lasso(edges, 0, lasso))
        self.assertTrue(has_zero_run(1, edges, 0))
        self.assertTrue(r["one_state_two_loop_graph"]["all_words_len5_are_paths"])
        self.assertTrue(r["one_state_two_loop_graph"]["zero_run_exists"])

    def test_static_port_bounds(self):
        r = load_results()["checks"]["static_ports"]
        cases = {(c["q"], c["m"]): c for c in r["cases"]}
        for q, m in [(2, 1), (2, 2), (3, 1), (3, 2), (4, 1)]:
            nm = sum(q ** j for j in range(m + 1))
            self.assertEqual(cases[(q, m)]["N_m"], nm)
            self.assertEqual(int(cases[(q, m)]["num_relations_bound"]),
                             2 ** (nm * nm))
        # longest inclusion chain in the 9-element relation lattice: 10
        n_pairs = 9
        dp = [1] * (1 << n_pairs)
        for mask in range(1, 1 << n_pairs):
            best = 0
            for i in range(n_pairs):
                if (mask >> i) & 1:
                    best = max(best, dp[mask ^ (1 << i)])
            dp[mask] = best + 1
        self.assertEqual(max(dp), n_pairs + 1)
        self.assertEqual(max(dp), 10)
        self.assertEqual(r["q2_m1_exact_enumeration"]["num_relations"], 512)
        self.assertEqual(r["q2_m1_exact_enumeration"]["longest_inclusion_chain"], 10)

    def test_kraft_antichain_bounds(self):
        r = load_results()["checks"]["kraft_antichains"]
        # independent recursive antichain enumeration on the binary tree <= 3
        def words_upto(n):
            out = [""]
            for d in range(1, n + 1):
                out.extend("".join(b) for b in product(BITS, repeat=d))
            return out

        # build antichains recursively by depth boundaries
        def gen_antichains(prefix, max_len):
            # antichains inside subtree rooted at prefix, as extensions
            if len(prefix) == max_len:
                return [frozenset(), frozenset([prefix])]
            left = gen_antichains(prefix + "0", max_len)
            right = gen_antichains(prefix + "1", max_len)
            out = [frozenset([prefix])]
            for a in left:
                for b in right:
                    out.append(a | b)
            return out

        acs = gen_antichains("", 3)
        # deduplicate (the recursion above uniquely generates each antichain)
        self.assertEqual(len(acs), len(set(acs)))
        self.assertEqual(len(acs), r["num_prefix_free_sets"])
        self.assertEqual(len(acs), 677)
        by_size = {}
        max_k = Fraction(0, 1)
        for S in acs:
            by_size[len(S)] = by_size.get(len(S), 0) + 1
            self.assertTrue(prefix_free(S))
            k = sum((Fraction(1, 2 ** len(d)) for d in S), Fraction(0, 1))
            self.assertLessEqual(k, 1)
            max_k = max(max_k, k)
            for c in (1, 2, 3):
                bound = sum((Fraction(1, 2 ** (len(d) + c + 1)) for d in S),
                            Fraction(0, 1))
                self.assertLessEqual(bound, Fraction(1, 2 ** c))
        self.assertEqual(by_size, {int(k): v for k, v in r["counts_by_size"].items()})
        self.assertEqual(f"{max_k.numerator}/{max_k.denominator}",
                         r["max_kraft_sum"])
        self.assertTrue(r["kraft_le_1_and_bad_bounds_ok"])

    def test_tm_semithue_compilation(self):
        r = load_results()["checks"]["tm_to_semithue"]
        sigma = ("_", "0", "1")
        delta = {("q0", "0"): ("q0", "1", "R"),
                 ("q0", "1"): ("q0", "0", "R")}

        def H(q, a):
            return ("H", q, a)

        rules = []
        for (q, a), (q2, b, d) in delta.items():
            for c in sigma:
                rules.append(((H(q, a), c), (b, H(q2, c))))
            rules.append(((H(q, a), "$"), (b, H(q2, "_"), "$")))
        self.assertEqual(len(rules), 8)
        self.assertEqual(r["num_rules"], 8)
        self.assertLessEqual(max(len(l) for l, _ in rules), 2)
        self.assertLessEqual(max(len(r) for _, r in rules), 3)

        def start(w):
            return (("$", H("q0", w[0])) + tuple(w[1:]) + ("$",)) if w else (
                "$", H("q0", "_"), "$")

        def step(cfg):
            outs = []
            for lhs, rhs in rules:
                for j in range(len(cfg) - len(lhs) + 1):
                    if tuple(cfg[j:j + len(lhs)]) == lhs:
                        outs.append(tuple(cfg[:j]) + rhs + tuple(cfg[j + len(lhs):]))
            idx = [i for i, s in enumerate(cfg) if isinstance(s, tuple)]
            if len(idx) != 1:
                return None, outs
            i = idx[0]
            _t, q, a = cfg[i]
            if (q, a) not in delta:
                return None, outs
            q2, b, d = delta[(q, a)]
            L = list(cfg)
            L[i] = b
            if d == "R":
                if i + 1 < len(L) and L[i + 1] != "$":
                    c = L[i + 1]
                    L[i + 1] = H(q2, c)
                else:
                    L.insert(i + 1, H(q2, "_"))
            return tuple(L), outs

        outputs = {}
        configs = 0
        for w in ["", "0", "1", "00", "01", "10", "11", "000", "101"]:
            cfg = start(w)
            while True:
                configs += 1
                nxt, outs = step(cfg)
                if nxt is None:
                    self.assertEqual(outs, [])
                    break
                self.assertEqual(len(outs), 1)
                self.assertEqual(outs[0], nxt)
                cfg = nxt
            outputs[w if w else "<empty>"] = "".join(
                s for s in cfg if isinstance(s, str) and s in ("0", "1"))
        expected = {w if w else "<empty>": "".join("1" if b == "0" else "0" for b in w)
                    for w in ["", "0", "1", "00", "01", "10", "11", "000", "101"]}
        self.assertEqual(outputs, expected)
        self.assertEqual(outputs, r["outputs"])
        self.assertEqual(configs, r["configs_checked"])

    def test_toy_ks_tree(self):
        r = load_results()["checks"]["toy_ks_tree"]
        outs = sorted(format(x, "04b") for x in range(16)
                      if format(x, "04b")[:2] in ("00", "01"))
        machine = {format(x, "03b"): outs[x] for x in range(8)}
        self.assertEqual(machine, r["machine_outputs"])

        def K_s(x, s):
            if x == "":
                return 0
            vals = [len(d) for d, o in machine.items() if len(d) <= s and o == x]
            return min(vals) if vals else None

        def in_T(w, c):
            for n in range(1, len(w) + 1):
                for s in range(0, len(w) + 1):
                    k = K_s(w[:n], s)
                    if k is not None and k < n - c:
                        return False
            return True

        # K_s monotone (as a partial value: None means infinity)
        for w in ["".join(b) for n in range(1, 5) for b in product(BITS, repeat=n)]:
            vals = [K_s(w, s) for s in range(0, 6)]
            for a, b in zip(vals, vals[1:]):
                if a is not None:
                    self.assertTrue(b is not None and b <= a)
        rows = {row["c"]: row for row in r["Tc_rows"]}
        for c in (0, 1, 2):
            T = {"".join(b) for n in range(0, 5) for b in product(BITS, repeat=n)
                 if in_T("".join(b), c)}
            self.assertEqual(len(T), rows[c]["size"])
            for n in range(5):
                self.assertEqual(sum(1 for w in T if len(w) == n),
                                 rows[c]["size_by_length"][str(n)])
            dead = sorted(w for w in T if len(w) < 4
                          and (w + "0") not in T and (w + "1") not in T)
            self.assertEqual(dead, rows[c]["dead_ends_within_depth"])
            self.assertTrue(all(all(w[:i] in T for i in range(len(w) + 1)) for w in T))
        self.assertEqual(rows[0]["dead_ends_within_depth"],
                         ["000", "001", "010", "011"])
        self.assertTrue(r["K_s_monotone_in_s"])
        self.assertTrue(r["T_c_monotone_in_c"])

    def test_producer_determinism_and_hash(self):
        proc = subprocess.run([sys.executable, os.path.join(LAB_DIR, "w7a_ulrf.py")],
                              cwd=LAB_DIR, capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        stdout = proc.stdout.strip().splitlines()
        sha_line = stdout[-2]
        pass_line = stdout[-1]
        self.assertTrue(pass_line.endswith("True"))
        payload = "\n".join(stdout[:-2])
        h = hashlib.sha256((payload + "\n").encode("utf-8")).hexdigest()
        self.assertEqual(sha_line, "RESULTS_SHA256 " + h)
        with open(RESULTS, "r", encoding="utf-8") as f:
            disk = f.read()
        self.assertEqual(json.loads(disk), json.loads(payload))
        self.assertEqual(hashlib.sha256(disk.encode("utf-8")).hexdigest(), h)


if __name__ == "__main__":
    unittest.main()
