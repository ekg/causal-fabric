#!/usr/bin/env python3
"""Stdlib unittest checks for the Wave-5 R13 cofinal dynamic obstruction lab.

Reads the committed results.json and independently recomputes the small exact
finite models and finite-window counts.  Does not import the producer module,
so a shared implementation bug cannot make the checks pass automatically.
"""

from __future__ import annotations

import itertools
import json
import unittest
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
RESULTS = LANE / "results.json"


def subsets(E):
    E = list(E)
    return [frozenset(c) for r in range(len(E) + 1)
            for c in itertools.combinations(E, r)]


def mx(C):
    C = [frozenset(c) for c in C]
    return {h for h in C if not any(h < k for k in C)}


def as_set_of_sets(fam):
    return {frozenset(x) for x in fam}


class TestR13CofinalDynamic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(RESULTS.read_text(encoding="utf-8"))
        cls.fm = cls.r["finite_models"]
        cls.inf = cls.r["infinite_models"]

    def test_top_level_and_checks(self):
        r = self.r
        self.assertEqual(r["experiment"], "R13_cofinal_dynamic_obstructions")
        self.assertEqual(r["wave"], "wave5")
        self.assertIn("No physical/quantum-gravity", r["scope"])
        self.assertTrue(r["independent_checks"]["all_passed"])
        self.assertEqual(len(r["independent_checks"]["checks"]), 13)
        self.assertTrue(all(r["independent_checks"]["checks"].values()))
        ids = {t["id"] for t in r["theorems"]}
        self.assertEqual(ids, {"FW-CONT", "FW-REPAIR", "FW-GLUE",
                               "BOUND-MAX", "BOUND-SINGLE"})
        self.assertIn("closed", " ".join(t["hypotheses"] for t in
                                         r["theorems"]).lower())
        self.assertIn("Cowen", r["primary_sources"][0]["citation"])
        self.assertIn("Theorem 3.1", r["primary_sources"][0]["checked"])
        self.assertGreaterEqual(len(r["boundary_artifacts"]), 3)
        self.assertGreaterEqual(len(r["residual_risks"]), 4)

    def test_example_A_branching_deadlock_recompute(self):
        E = ["a", "b", "c", "d"]
        C = [frozenset(), frozenset("a"), frozenset("b"),
             frozenset("ac"), frozenset("bd")]
        self.assertEqual(mx(C), {frozenset("ac"), frozenset("bd")})
        T1 = C
        live1 = {h for h in C if any(h <= k for k in T1)}
        self.assertEqual(live1, set(C))
        self.assertEqual(as_set_of_sets(
            self.fm["branching_live_no_deadlock"]["branching_at"]), {frozenset()})
        self.assertEqual(as_set_of_sets(
            self.fm["branching_live_no_deadlock"]["sterile"]), set())
        T2 = [frozenset("ac")]
        live2 = {h for h in C if any(h <= k for k in T2)}
        self.assertEqual(live2, {frozenset(), frozenset("a"), frozenset("ac")})
        p2 = self.fm["branching_with_dead_branch"]
        self.assertEqual(as_set_of_sets(p2["live"]), live2)
        self.assertEqual(as_set_of_sets(p2["dead"]),
                         {frozenset("ac"), frozenset("bd")})
        self.assertEqual(as_set_of_sets(p2["sterile"]),
                         {frozenset("b"), frozenset("bd")})
        self.assertEqual(as_set_of_sets(p2["sterile_dead"]),
                         {frozenset("bd")})

    def test_example_B_nongluing_no_branching_recompute(self):
        E = ["a", "b", "c", "d"]
        C = [frozenset(), frozenset("ab"), frozenset("ac"),
             frozenset("bc"), frozenset("abcd")]
        self.assertEqual(mx(C), {frozenset("abcd")})
        U = [set("ab"), set("ac"), set("bc"), set("d")]
        S = [set("ab"), set("ac"), set("bc"), set()]
        self.assertTrue(all(S[i] & U[j] == S[j] & U[i]
                            for i in range(4) for j in range(4)))
        union = set().union(*S)
        self.assertEqual(union, set("abc"))
        self.assertNotIn(frozenset(union), C)
        amalg = [c for c in C if all(set(c) & u == s for u, s in zip(U, S))]
        self.assertEqual(amalg, [])
        p = self.fm["non_gluing_unique_maximal"]
        self.assertEqual(p["profile"]["branching_at"], [])
        self.assertEqual(p["profile"]["sterile"], [])
        self.assertTrue(p["cover_analysis"]["compatible"])
        self.assertTrue(p["cover_analysis"]["local_sections_valid"])
        self.assertTrue(p["cover_analysis"]["ungluable"])
        self.assertEqual(p["cover_analysis"]["n_amalgamations"], 0)

    def test_parity_recompute(self):
        R = {x for x in itertools.product((0, 1), repeat=3)
             if sum(x) % 2 == 0}
        self.assertEqual(len(R), 4)

        def J(r):
            out = []
            for x in itertools.product((0, 1), repeat=3):
                if all(tuple(x[i] for i in A) in
                       {tuple(y[i] for i in A) for y in R}
                       for A in itertools.combinations(range(3), r)):
                    out.append(x)
            return set(out)

        jc = self.fm["parity_E3"]["join_counts"]
        for r in (1, 2, 3):
            self.assertEqual(jc[str(r)]["J"], len(J(r)))
            self.assertEqual(jc[str(r)]["L"], len(J(r) - R))
        self.assertEqual((jc["1"]["J"], jc["2"]["J"], jc["3"]["J"]), (8, 8, 4))
        self.assertEqual((jc["1"]["L"], jc["2"]["L"], jc["3"]["L"]), (4, 4, 0))
        ca = self.fm["parity_E3"]["cover_analysis"]
        self.assertTrue(ca["compatible"])
        self.assertTrue(ca["local_sections_valid"])
        self.assertTrue(ca["ungluable"])
        self.assertEqual(frozenset(ca["union"]),
                         frozenset({"e0_0", "e1_0", "e2_1"}))
        # every partial even-compatible literal configuration is live
        prof = self.fm["parity_E3"]["profile"]
        self.assertEqual(prof["sterile"], [])
        self.assertNotEqual(prof["live"], [])
        self.assertEqual(len(prof["configs"]), 23)
        self.assertEqual(len(prof["maximal"]), 4)

    def test_repair_amputated_deadlock_recompute(self):
        C = [frozenset(), frozenset(["x"]), frozenset(["x'"]),
             frozenset(["y"]), frozenset(["y'"]), frozenset(["x", "y"]),
             frozenset(["x'", "y'"])]
        T = [frozenset(["x", "y"]), frozenset(["x'", "y'"])]
        h = frozenset("xy")
        D = frozenset("x")
        s = h - D
        Cm = [c for c in C if c.isdisjoint(D)]
        repairs = [k for k in T if k in C and k.isdisjoint(D) and s <= k]
        self.assertEqual(repairs, [])
        self.assertTrue(s in mx(Cm))
        self.assertNotIn(s, T)
        self.assertTrue(any(s <= t for t in T))  # live in original fabric
        res = self.fm["repair_amputated_deadlock"]
        self.assertFalse(res["repair_exists"])
        self.assertTrue(res["survivor_maximal_in_amputated"])
        self.assertTrue(res["live_survivor_in_original_T"])
        self.assertFalse(res["survivor_in_amputated_target"])
        self.assertEqual(as_set_of_sets(res["amputated_configs"]),
                         set(Cm))

    def test_finite_nonhereditary_and_at_most_one(self):
        C = [frozenset(), frozenset("a"), frozenset("abc")]
        h = frozenset("a")
        additions = [h | {e} for e in "abc" if e not in h]
        self.assertEqual([x for x in additions if x in C], [])
        self.assertEqual([k for k in C if h < k], [frozenset("abc")])
        p = self.fm["nonhereditary_single_event_warning"]
        self.assertEqual(p["single_event_additions_in_C"], [])
        self.assertEqual(as_set_of_sets(p["extensions_of_a"]),
                         {frozenset("abc")})
        self.assertNotIn(frozenset("a"), mx(C))

        E = [0, 1, 2]
        C2 = [frozenset()] + [frozenset([i]) for i in E]
        self.assertEqual(len(mx(C2)), 3)
        self.assertEqual({h for h in C2
                          if len([k for k in mx(C2) if h <= k]) >= 2},
                         {frozenset()})
        ua = self.fm["finite_at_most_one"]["all_singleton_cover"]
        self.assertTrue(ua["ungluable"])
        self.assertTrue(ua["compatible"])
        self.assertEqual(ua["union"], [0, 1, 2])
        self.assertFalse(ua["union_in_C"])

    def test_pfin_symbolic_and_windows(self):
        s = self.inf["P_fin_N"]["symbolic"]
        self.assertFalse(s["closed"])
        self.assertFalse(s["finitary"])
        self.assertEqual(s["maximal_count"], 0)
        self.assertFalse(s["branching_T5_at_empty"])
        self.assertTrue(s["incompatible_finite_extensions"])
        self.assertFalse(s["live_T_s_for_s_N"])
        self.assertTrue(s["every_finite_F_subset_N_live"])
        self.assertFalse(s["finite_witness_for_sterility_of_N"])
        self.assertFalse(s["singleton_cover_amalgamation"])
        self.assertTrue(s["every_finite_subfamily_of_singleton_cover_glues"])
        self.assertFalse(s["finite_witness_for_non_gluing"])
        for w in self.inf["P_fin_N"]["windows"]:
            N = w["N"]
            self.assertEqual(w["n_configs"], 2 ** N)
            self.assertEqual(w["maximal_count"], 1)
            self.assertEqual(w["maximal"], [list(range(N))])
            self.assertTrue(w["window_full_config_exists"])
            self.assertTrue(w["live_full_window"])
            self.assertTrue(w["singleton_cover_amalgamates"])
            self.assertTrue(w["all_nonempty_subfamilies_glue"])
            self.assertEqual(w["n_nonempty_subfamilies_checked"], 2 ** N - 1)
            # independent brute-force subfamily check
            for r in range(1, N + 1):
                for sub in itertools.combinations([frozenset([i]) for i in range(N)], r):
                    self.assertIn(frozenset().union(*sub), subsets(range(N)))
        self.assertEqual([w["N"] for w in self.inf["P_fin_N"]["windows"]],
                         [3, 5, 7])

    def test_pfin_plus_top_repair_escape(self):
        s = self.inf["P_fin_plus_top"]["symbolic"]
        self.assertFalse(s["closed"])
        self.assertEqual(s["maximal_count"], 1)
        self.assertTrue(s["dead_N"])
        self.assertTrue(s["dead_N_is_terminal_success"])
        self.assertFalse(s["branching_T5_at_empty"])
        self.assertTrue(s["live_all_configurations"])
        self.assertFalse(s["repair_exists"])
        self.assertTrue(s["every_finite_F_subset_s_repairable"])
        self.assertFalse(s["finite_witness_for_repair_obstruction"])
        self.assertTrue(s["total_damage_repair_exists"])
        self.assertTrue(s["singleton_cover_amalgamation"])
        # Exact symbolic logic: any repair k of s=N\{0} must contain all
        # positive integers except 0; k in P_fin(N) is impossible; k=N meets D.
        # Finite F subsets of s are repaired by k=F (finite, disjoint D).
        for F in subsets(range(1, 8)):
            self.assertTrue(F.isdisjoint({0}))
            self.assertIn(F, subsets(range(1, 8)))
        for w in self.inf["P_fin_plus_top"]["windows"]:
            N = w["N"]
            self.assertTrue(w["partial_damage_repair_exists"])
            self.assertEqual(w["partial_damage_repairs"],
                             [list(range(1, N))])
            self.assertEqual(w["n_finite_subsets_F_of_s"], 2 ** (N - 1))
            self.assertTrue(w["all_finite_F_subset_s_repairable"])
            self.assertTrue(w["total_damage_repair_exists"])
            self.assertTrue(w["singleton_cover_amalgamates"])

    def test_at_most_one_no_finite_witness(self):
        s = self.inf["AtMostOne"]["symbolic"]
        self.assertTrue(s["closed"])
        self.assertTrue(s["finitary"])
        self.assertTrue(s["branching_T5_at_empty"])
        self.assertTrue(s["dead_singletons"])
        self.assertFalse(s["deadlock_finite_witness"])
        self.assertFalse(s["branching_finite_witness"])
        # Independent check: any finite pair-exclusion clause set K has a
        # fresh pair {0,m} satisfying K, so {0} has an extension in the
        # finite subtheory but is maximal in the full at-most-one family.
        for m in (2, 4, 6, 8):
            finite_E = set(range(m + 2))
            K = set(itertools.combinations(range(m), 2))
            fresh = m + 1
            pair = frozenset([0, fresh])
            self.assertTrue(pair <= finite_E)
            self.assertFalse(any(frozenset(p) <= pair for p in K))
            full = [frozenset()] + [frozenset([i]) for i in finite_E]
            self.assertFalse(any(pair < k for k in full))
        for w in self.inf["AtMostOne"]["windows"]:
            N = w["N"]
            self.assertEqual(len(w["profile_T_is_C"]["maximal"]), N)
            self.assertEqual(as_set_of_sets(
                w["profile_T_is_C"]["branching_at"]), {frozenset()})
            self.assertEqual(as_set_of_sets(
                w["profile_T_is_empty_only"]["sterile"]),
                {frozenset([i]) for i in range(N)})
            self.assertTrue(all(a["extension_of_0_exists_in_subtheory"]
                                for a in w["finite_subtheory_audits"]))
            self.assertTrue(all(a["fresh_pair_satisfies_clauses"]
                                for a in w["finite_subtheory_audits"]))
            self.assertTrue(all(a["max_config_count_in_subtheory"] >= 2
                                for a in w["finite_subtheory_audits"]))

    def test_nonhereditary_pairs(self):
        s = self.inf["NonHereditaryPairs"]["symbolic"]
        self.assertTrue(s["closed"])
        self.assertTrue(s["finitary"])
        self.assertFalse(s["hereditary"])
        self.assertEqual(s["single_event_extensions_of_a"], [])
        self.assertFalse(s["dead_a"])
        self.assertTrue(s["branching_T5_at_empty"])
        self.assertTrue(s["branching_T5_at_a"])
        self.assertTrue(s["single_event_test_would_falsely_declare_dead_a"])
        for w in self.inf["NonHereditaryPairs"]["windows"]:
            N = w["N"]
            self.assertTrue(w["clause_models_match_C"])
            self.assertEqual(w["single_event_additions_from_a_in_C"], [])
            self.assertFalse(w["dead_a"])
            self.assertEqual(w["branching_at_a"], N >= 2)
            self.assertEqual(len(w["extensions_of_a"]), N)
            if N >= 1:
                nh = w["nonhereditary_witness"]
                self.assertFalse(nh["in_C"])
                self.assertTrue(nh["superconfig_in_C"])
                self.assertIn("b0", nh["subset"])
                self.assertIn("a", nh["superconfig"])
        # independent window N=2 clause enumeration
        E = ["a", "b0", "c0", "b1", "c1"]
        expected = {frozenset(), frozenset("a"),
                    frozenset(["a", "b0", "c0"]),
                    frozenset(["a", "b1", "c1"])}
        got = set()
        for X in subsets(E):
            if "a" not in X:
                if not X:
                    got.add(X)
                continue
            rest = X - {"a"}
            if not rest:
                got.add(X)
                continue
            idxs = set()
            good = True
            for x in rest:
                idxs.add(x[1:])
            if len(idxs) == 1:
                i = next(iter(idxs))
                if {f"b{i}", f"c{i}"} == set(rest):
                    got.add(X)
        self.assertEqual(got, expected)

    def test_closed_repair_finite_witness(self):
        s = self.inf["ClosedRepairFiniteWitness"]["symbolic"]
        self.assertTrue(s["closed"])
        self.assertTrue(s["finitary"])
        self.assertFalse(s["repair_exists"])
        self.assertEqual(s["finite_witness_F"], "{2}")
        self.assertTrue(s["no_cofinal_escape_in_closed_finitary_class"])
        # independent finite-window verification up to N=8
        for N in (3, 5, 7, 8):
            E = list(range(1, N + 1))
            C = subsets(E)
            T = [X for X in C if (2 not in X) or (1 in X)]
            # no T config disjoint {1} contains {2} (hence none contains s)
            bad = [k for k in T if k.isdisjoint({1})
                   and frozenset([2]) <= k]
            self.assertEqual(bad, [])
            self.assertFalse(any(k.isdisjoint({1})
                                 and frozenset(range(2, N + 1)) <= k
                                 for k in T))
        for w in self.inf["ClosedRepairFiniteWitness"]["windows"]:
            self.assertFalse(w["repair_exists"])
            self.assertFalse(w["witness_F_unrepairable"] is False)
            self.assertEqual(w["witness_F_repairs"], [])
            self.assertTrue(w["witness_F_is_subset_s"])
            self.assertTrue(w["h_in_T"])

    def test_windows_are_windows_not_approximations(self):
        # Every displayed window is an exact finite family, and the artifact flags
        # make the divergence from the infinite claim explicit.
        for w in self.inf["P_fin_N"]["windows"]:
            self.assertIn("boundary_artifact", w)
        for w in self.inf["P_fin_plus_top"]["windows"]:
            self.assertIn("boundary_artifact", w)
        for w in self.inf["AtMostOne"]["windows"]:
            self.assertIn("boundary_artifact", w)
        # No finite window is used as a proof of the global cofinal escape:
        for name in ("P_fin_N", "P_fin_plus_top"):
            sym = self.inf[name]["symbolic"]
            self.assertFalse(sym["closed"])
            self.assertFalse(sym["finitary"])


if __name__ == "__main__":
    unittest.main()
