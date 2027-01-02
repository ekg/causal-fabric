#!/usr/bin/env python3
"""
Independent unittest checker for the W8-A deterministic lab.

This module does NOT import w8a_lab.py.  It rebuilds the finite objects from
their definitions (block codes, survivor-variation dependence, small-code
enumeration, staged truncation, joint-checksum padding, chromatic complexes,
carried maps and task refinement) and compares the recomputed values with the
persisted results.json summary.

Run from the lab directory:
    python3 -m unittest discover -s tests -v
or directly:
    python3 tests/test_w8a_lab.py
"""

from itertools import combinations, product
import json
import os
import unittest


# ---------------------------------------------------------------------------
# Independent helpers: block codes and survivor-variation dependence
# ---------------------------------------------------------------------------

def survivors_of(W, D, k):
    out = {}
    for w in W:
        u = tuple(None if i in D else w[i] for i in range(k))
        out.setdefault(u, []).append(w)
    return out


def dep_bruteforce(W, k, D_family, obs):
    """Compute Dep by explicit pairwise codeword comparison.

    j in Dep(i) iff there are D with i in D, j not in D and codewords w,w'
    whose D-damaged survivors agree outside j and whose repairs differ at i.
    Repairs are the unique codeword in W extending the survivor.
    """
    repairs = {}
    for D in D_family:
        D = frozenset(D)
        surv = survivors_of(W, D, k)
        for u, ws in surv.items():
            assert len({obs(w) for w in ws}) == 1, "type conflict on survivor"
            ext = [w for w in W if all(u[i] is None or w[i] == u[i]
                                      for i in range(k))]
            assert len(ext) == 1, "repair not unique"
            repairs[(D, u)] = ext[0]
    dep = {i: set() for i in range(k)}
    for i in range(k):
        for D in D_family:
            D = frozenset(D)
            if i not in D:
                continue
            for j in range(k):
                if j in D or j == i:
                    continue
                surv = survivors_of(W, D, k)
                for u in surv:
                    for u2 in surv:
                        if all(u[t] == u2[t] for t in range(k)
                               if t not in D and t != j):
                            if repairs[(D, u)][i] != repairs[(D, u2)][i]:
                                dep[i].add(j)
    return {i: sorted(v) for i, v in dep.items()}


def bits(w, k):
    return tuple((w >> (k - 1 - i)) & 1 for i in range(k))


# ---------------------------------------------------------------------------
# Independent helpers: chromatic complexes and carried maps
# ---------------------------------------------------------------------------

def faces(s):
    s = tuple(sorted(s))
    return [tuple(sorted(c)) for r in range(1, len(s) + 1)
            for c in combinations(s, r)]


def close(simps):
    out = set()
    for s in simps:
        out.update(faces(s))
    return out


def maximal(K):
    K = set(K)
    return sorted(s for s in K if not any(set(s) < set(t) for t in K))


def colors(s):
    return {v[0] for v in s}


def ch_subdivision(max_simps):
    """Standard chromatic subdivision (HKR Def. 3.6.3), rebuilt independently."""
    K = close(max_simps)
    out = set()
    for f in maximal(K):
        verts = [(v[0], sub) for sub in faces(f) for v in sub]
        for r in range(1, len(verts) + 1):
            for tup in combinations(verts, r):
                if len({c for c, _ in tup}) < r:
                    continue
                taus = [t for _, t in tup]
                if not all(set(a) <= set(b) or set(b) <= set(a)
                           for a, b in combinations(taus, 2)):
                    continue
                mp = {c: t for c, t in tup}
                good = True
                for c, tau in tup:
                    for d in {c2 for c2, _ in tup}:
                        if d in colors(tau) and not set(mp[d]) <= set(tau):
                            good = False
                if good:
                    out.add(tuple(sorted(tup)))
    return close(out)


def carrier(simplex, I):
    union = set()
    for _, tau in simplex:
        union.update(tau)
    cands = [f for f in I if set(union) <= set(f)]
    cands.sort(key=len)
    return cands[0]


def carried_maps(P, I, O, delta):
    Pv = sorted(s[0] for s in P if len(s) == 1)
    Ov = sorted(s[0] for s in O if len(s) == 1)
    opts = [[w for w in Ov if w[0] == v[0] and (w,) in delta(v[1])]
            for v in Pv]
    total = 1
    for o in opts:
        total *= len(o)
    good = 0
    for choice in product(*opts):
        m = dict(zip(Pv, choice))
        ok = True
        for rho in maximal(P):
            img = tuple(sorted(m[v] for v in rho))
            if img not in delta(carrier(rho, I)):
                ok = False
                break
        if ok:
            good += 1
    return total, good


def refinements(O1, I, d1, O2, d2):
    V1 = sorted(s[0] for s in O1 if len(s) == 1)
    V2 = sorted(s[0] for s in O2 if len(s) == 1)
    O2c = close(O2)
    opts = [[w for w in V2 if w[0] == v[0]] for v in V1]
    total = 1
    for o in opts:
        total *= len(o)
    good = 0
    for choice in product(*opts):
        f = dict(zip(V1, choice))
        if not all(tuple(sorted(f[v] for v in s)) in O2c for s in O1):
            continue
        ok = True
        for sigma in I:
            for t in d1(sigma):
                if tuple(sorted(f[v] for v in t)) not in d2(sigma):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            good += 1
    return total, good


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestW8A(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        here = os.path.dirname(os.path.abspath(__file__))
        cls.results_path = os.path.join(os.path.dirname(here), "results.json")
        with open(cls.results_path, "r", encoding="utf-8") as f:
            cls.res = json.load(f)

    # ---- A ----
    def test_parity_vs_replica_dependence(self):
        D = [frozenset(), frozenset({0}), frozenset({1}), frozenset({2})]
        Wpar = [(a, b, a ^ b) for a in (0, 1) for b in (0, 1)]
        Wrep = [(s, s, s) for s in (0, 1, 2, 3)]
        dpar = dep_bruteforce(Wpar, 3, D, lambda w: 2 * w[0] + w[1])
        drep = dep_bruteforce(Wrep, 3, D, lambda w: w[0])
        self.assertEqual(dpar, {0: [1, 2], 1: [0, 2], 2: [0, 1]})
        self.assertEqual(drep, {0: [], 1: [], 2: []})
        # same observed type set size
        self.assertEqual({2 * w[0] + w[1] for w in Wpar}, {0, 1, 2, 3})
        self.assertEqual({w[0] for w in Wrep}, {0, 1, 2, 3})

    def test_multi_block_coordinate_injective_counterexample(self):
        # Lemma 2.6(b) single-block-erasure hypothesis is load-bearing.
        W = [(0, 0, 0), (1, 1, 1)]
        obs = lambda w: w[0]
        # all blocks coordinate-injective
        for i in range(3):
            self.assertEqual(len({w[i] for w in W}), len(W))
        D_all = [frozenset(), frozenset({0}), frozenset({1}), frozenset({2}),
                 frozenset({0, 1}), frozenset({0, 2}), frozenset({1, 2})]
        dep_all = dep_bruteforce(W, 3, D_all, obs)
        self.assertEqual(dep_all, {0: [1, 2], 1: [0, 2], 2: [0, 1]})
        # exact witness D={0,1}, j=2: 2 in Dep(0)
        dep_pair = dep_bruteforce(W, 3, [frozenset({0, 1})], obs)
        self.assertEqual(dep_pair, {0: [2], 1: [2], 2: []})
        self.assertIn(2, dep_pair[0])
        # with only single-block erasures, Dep is empty
        D_single = [frozenset(), frozenset({0}), frozenset({1}), frozenset({2})]
        dep_single = dep_bruteforce(W, 3, D_single, obs)
        self.assertEqual(dep_single, {0: [], 1: [], 2: []})

    # ---- B ----
    def test_three_block_rigidity_enumeration(self):
        repairable = []
        total = 0
        for sub in combinations(range(8), 4):
            total += 1
            W = [bits(w, 3) for w in sub]
            ok = True
            for i in range(3):
                keep = [t for t in range(3) if t != i]
                proj = [tuple(w[t] for t in keep) for w in W]
                if len(set(proj)) != 4:
                    ok = False
                    break
            if ok:
                repairable.append(sub)
        self.assertEqual(total, 70)
        self.assertEqual(len(repairable), 2)
        # the two parity cosets
        self.assertEqual(repairable, [(0, 3, 5, 6), (1, 2, 4, 7)])
        D = [frozenset({0}), frozenset({1}), frozenset({2})]
        for sub in repairable:
            W = [bits(w, 3) for w in sub]
            dep = dep_bruteforce(W, 3, D, lambda w: w)
            self.assertEqual(dep, {0: [1, 2], 1: [0, 2], 2: [0, 1]})

    def test_two_block_and_replica_bounds(self):
        # length 3, two codewords, single-erasure repair: complements only
        codes3 = []
        for pair in combinations(range(8), 2):
            W = [bits(w, 3) for w in pair]
            if all(W[0][i] != W[1][i] for i in range(3)):
                codes3.append(W)
        self.assertEqual(len(codes3), 4)
        D3 = [frozenset({0}), frozenset({1}), frozenset({2})]
        for W in codes3:
            dep = dep_bruteforce(W, 3, D3, lambda w: w)
            self.assertEqual(dep, {0: [], 1: [], 2: []})
        # length 2, two codewords: degree 1 only
        codes2 = []
        for pair in combinations(range(4), 2):
            W = [bits(w, 2) for w in pair]
            if all(W[0][i] != W[1][i] for i in range(2)):
                codes2.append(W)
        self.assertEqual(len(codes2), 2)
        D2 = [frozenset({0}), frozenset({1})]
        for W in codes2:
            dep = dep_bruteforce(W, 2, D2, lambda w: w)
            self.assertEqual(max(len(v) for v in dep.values()), 1)

    # ---- C ----
    def test_staged_parity_vs_replica(self):
        leaves = [format(i, "04b") for i in range(16)]
        choices = [None, 0, 1, 2]
        Dfam = []
        for a, b in product(choices, choices):
            D = set()
            if a is not None:
                D.add(a)
            if b is not None:
                D.add(3 + b)
            Dfam.append(frozenset(D))
        self.assertEqual(len(Dfam), 16)

        def par_triple(x, y):
            return (x, y, x ^ y)

        def complete_par(u):
            for x in (0, 1):
                for y in (0, 1):
                    w = par_triple(x, y)
                    if all(u[i] is None or w[i] == u[i] for i in range(3)):
                        return w
            raise AssertionError("no completion")

        def cfg_par(p):
            return par_triple(int(p[0]), int(p[1])) + \
                   par_triple(int(p[2]), int(p[3]))

        def obs_par(w):
            return "%d%d%d%d" % (w[0], w[1], w[3], w[4])

        def rep_cfg(p):
            s1 = 2 * int(p[0]) + int(p[1])
            s2 = 2 * int(p[2]) + int(p[3])
            return (s1, s1, s1, s2, s2, s2)

        def obs_rep(w):
            s1, s2 = w[0], w[3]
            return "%d%d%d%d" % ((s1 >> 1) & 1, s1 & 1,
                                 (s2 >> 1) & 1, s2 & 1)

        def repair_rep(u):
            vals = []
            for base in (0, 3):
                surv = [s for s in u[base:base + 3] if s is not None]
                assert len(set(surv)) == 1
                vals.extend([surv[0]] * 3)
            return tuple(vals)

        cpar = [cfg_par(p) for p in leaves]
        crep = [rep_cfg(p) for p in leaves]
        self.assertEqual({obs_par(w) for w in cpar},
                         {obs_rep(w) for w in crep})
        # adversarial damage campaign, brute force pairwise Dep
        for w in cpar:
            for D in Dfam:
                u = tuple(None if i in D else w[i] for i in range(6))
                rep = complete_par(u[0:3]) + complete_par(u[3:6])
                self.assertEqual(rep, w)
        for w in crep:
            for D in Dfam:
                u = tuple(None if i in D else w[i] for i in range(6))
                self.assertEqual(repair_rep(u), w)
        dpar = dep_bruteforce(cpar, 6, Dfam, obs_par)
        drep = dep_bruteforce(crep, 6, Dfam, obs_rep)
        self.assertEqual(dpar, {0: [1, 2], 1: [0, 2], 2: [0, 1],
                                3: [4, 5], 4: [3, 5], 5: [3, 4]})
        self.assertEqual(drep, {i: [] for i in range(6)})

    # ---- D ----
    def test_padding_has_no_separable_partition(self):
        X = [(a, b) for a in (0, 1) for b in (0, 1)]
        Th = (0, 1)
        J = {(x, t): (x[0], x[1], t, (x[0] ^ x[1]) ^ t)
             for x in X for t in Th}
        FB = {(x, t): (x[0], x[1], t) for x in X for t in Th}
        self.assertEqual(len(set(J.values())), 8)

        def partitions(mapping, n):
            out = []
            pairs = list(mapping.items())
            for r in range(n + 1):
                for S in combinations(range(n), r):
                    S = set(S)
                    C = set(range(n)) - S
                    old_det = all(mapping[(x, t)][i] == mapping[(x2, t2)][i]
                                  for ((x, t), _), ((x2, t2), _) in
                                  product(pairs, pairs)
                                  if x == x2 for i in S)
                    fresh_det = all(mapping[(x, t)][i] == mapping[(x2, t2)][i]
                                    for ((x, t), _), ((x2, t2), _) in
                                    product(pairs, pairs)
                                    if t == t2 for i in C)
                    if old_det and fresh_det:
                        out.append(sorted(S))
            return out

        self.assertEqual(partitions(J, 4), [])
        self.assertEqual(partitions(FB, 3), [[0, 1]])
        # mixed coordinate statistics
        old3 = all(J[(x, t)][3] == J[(x2, t2)][3]
                   for (x, t), (x2, t2) in product(J, J) if x == x2)
        fresh3 = all(J[(x, t)][3] == J[(x2, t2)][3]
                     for (x, t), (x2, t2) in product(J, J) if t == t2)
        self.assertFalse(old3)
        self.assertFalse(fresh3)

    # ---- E ----
    def test_task_refinement_chain_and_AB(self):
        P, Q = 0, 1
        I_edges = [((P, 0), (Q, 0)), ((P, 0), (Q, 1)),
                   ((P, 1), (Q, 0)), ((P, 1), (Q, 1))]
        I = close(I_edges)
        Ch = ch_subdivision(I_edges)
        self.assertEqual(len([s for s in Ch if len(s) == 1]), 12)
        self.assertEqual(len([s for s in Ch if len(s) == 2]), 12)

        O_cons = close([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

        def d_cons(sigma):
            vals = {v[1] for v in sigma}
            if len(sigma) == 1:
                return {sigma}
            if vals == {0}:
                return close([((P, 0), (Q, 0))])
            if vals == {1}:
                return close([((P, 1), (Q, 1))])
            return O_cons

        O_quasi = close([((P, 0), (Q, 0)), ((P, 1), (Q, 0)),
                         ((P, 1), (Q, 1))])

        def d_quasi(sigma):
            vals = {v[1] for v in sigma}
            if len(sigma) == 1:
                return {sigma}
            if vals == {0}:
                allowed = [((P, 0), (Q, 0))]
            elif vals == {1}:
                allowed = [((P, 1), (Q, 1))]
            else:
                allowed = [((P, 0), (Q, 0)), ((P, 1), (Q, 0)),
                           ((P, 1), (Q, 1))]
            out = set()
            for e in allowed:
                out.update(faces(e))
            return out

        O_const = close([((P, 0), (Q, 0))])

        def d_const(sigma):
            nm = {v[0] for v in sigma}
            return {t for t in O_const if {v[0] for v in t} <= nm}

        self.assertEqual(carried_maps(Ch, I, O_cons, d_cons), (16, 0))
        self.assertEqual(carried_maps(Ch, I, O_quasi, d_quasi), (16, 3))
        self.assertEqual(carried_maps(Ch, I, O_const, d_const), (1, 1))

        # strict refinement chain consensus <_ref quasi <_ref const
        self.assertGreaterEqual(refinements(O_cons, I, d_cons, O_quasi, d_quasi)[1], 1)
        self.assertEqual(refinements(O_quasi, I, d_quasi, O_cons, d_cons)[1], 0)
        self.assertGreaterEqual(refinements(O_quasi, I, d_quasi, O_const, d_const)[1], 1)
        self.assertEqual(refinements(O_const, I, d_const, O_quasi, d_quasi)[1], 0)

        # W7-J same-full-edge tasks A/B
        edge = ((P, 0), (Q, 1))
        Ie = close([edge])
        Oab = close([((P, 0), (Q, 0)), ((P, 1), (Q, 1))])

        def dA(sigma):
            return {sigma} if len(sigma) == 1 else Oab

        def dB(sigma):
            if len(sigma) == 1:
                return {((P, 0),)} if sigma[0] == (P, 0) else {((Q, 0),)}
            return Oab

        Che = ch_subdivision([edge])
        self.assertEqual(carried_maps(Che, Ie, Oab, dA), (4, 0))
        self.assertEqual(carried_maps(Che, Ie, Oab, dB), (4, 1))
        self.assertEqual(refinements(Oab, Ie, dA, Oab, dB)[1], 1)
        self.assertEqual(refinements(Oab, Ie, dB, Oab, dA)[1], 0)

    # ---- results.json consistency ----
    def test_results_json_summary(self):
        r = self.res
        self.assertTrue(r["all_checks_pass"])
        self.assertEqual(r["n_checks"], 56)
        self.assertEqual(r["n_failed"], 0)
        self.assertEqual(
            r["part_A_repair_dependence"]["code_parity"]["audit"]["Dep"],
            {"0": [1, 2], "1": [0, 2], "2": [0, 1]})
        self.assertEqual(
            r["part_A_repair_dependence"]["code_replica"]["audit"]["Dep"],
            {"0": [], "1": [], "2": []})
        mb = r["part_A_repair_dependence"]["multi_block_replica_counterexample"]
        self.assertTrue(all(mb["audit_at_most_two_erased"]["coord_injective"]))
        self.assertEqual(mb["audit_witness_D01"]["Dep"],
                         {"0": [2], "1": [2], "2": []})
        self.assertTrue(mb["audit_single_block_only"]["dep_empty"])
        self.assertEqual(
            r["part_B_rigidity"]["length3_size4"]["repairable_count"], 2)
        self.assertTrue(r["part_C_staged_truncation"]["parity"]["audit"]
                        ["dep_is_K3_within_stages"])
        self.assertTrue(r["part_C_staged_truncation"]["replica"]["audit"]
                        ["dep_empty"])
        self.assertEqual(r["part_D_padding"]["separable_partitions_J"], [])
        self.assertEqual(r["part_D_padding"]["separable_partitions_FB"], [[0, 1]])
        self.assertEqual(r["part_E_task_refinement"]["carried_maps"]["consensus"]["valid"], 0)
        self.assertEqual(r["part_E_task_refinement"]["carried_maps"]["quasi"]["valid"], 3)
        self.assertTrue(r["part_E_task_refinement"]["checks"]["AB_strict_A_to_B"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
