"""C6 tests: finite exact kernels, worlds, targets, ambiguity and result invariants."""
from __future__ import annotations

import json
import math
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import c6_core as C  # noqa: E402

DATA = ROOT / "data"


class TestKernels(unittest.TestCase):
    def test_h360_g36_counts_and_swap(self):
        h = C.h360_kernels()
        self.assertEqual(len(h), 360)
        g = C.g36_kernels()
        self.assertEqual(len(g), 36)
        hsig = {C.kernel_signature(K) for _, K, _ in h}
        gsig = {C.kernel_signature(K) for _, K in g}
        self.assertTrue(gsig.issubset(hsig))
        for _, K, _ in h:
            C.validate_kernel(K)
            for row in K.values():
                self.assertEqual(sum(row.values()), Fraction(1))
        from collections import Counter

        sk = Counter(C.support_skeleton(K) for _, K in g)
        self.assertEqual(sk, {(1, 1, 1): 16, (1, 2, 1): 8, (2, 1, 1): 8, (2, 2, 1): 4})

    def test_r2_named_and_new_outside(self):
        named, src = C.r2_named_rules()
        new = C.new_q_rules()
        self.assertEqual(set(named), {
            "stay", "all0", "all1", "copy0", "copy1", "flipboth", "swap",
            "complement", "noisy_stay", "voter", "split", "biased_voter",
            "noisy_copy1", "random_structural_a", "random_structural_b",
        })
        self.assertEqual(set(new), {
            "q_voter_stay", "q_split_stay", "q_copy0_stay", "q_copy1_stay",
            "q_biased_contest", "q_swap_stay", "q_pair_flip", "q_noisy_voter",
        })
        self.assertEqual(set(src), {"random_structural_a", "random_structural_b"})
        hsig = {C.kernel_signature(K) for _, K, _ in C.h360_kernels()}
        gsig = {C.kernel_signature(K) for _, K in C.g36_kernels()}
        for rn in ("random_structural_a", "random_structural_b"):
            self.assertIn(C.kernel_signature(named[rn]), gsig)
        for n, K in new.items():
            self.assertNotIn(C.kernel_signature(K), hsig, n)
            C.validate_kernel(K)
        outside = {n for n, K in {**named, **new}.items() if C.kernel_signature(K) not in hsig}
        self.assertEqual(len(outside), 11)

    def test_profile_class_exact(self):
        named, _ = C.r2_named_rules()
        new = C.new_q_rules()
        self.assertEqual(len(C.weight_profile_class(named["stay"])), 16)
        self.assertEqual(len(C.weight_profile_class(named["split"])), 16)
        self.assertEqual(len(C.weight_profile_class(named["voter"])), 24)
        self.assertEqual(len(C.weight_profile_class(named["biased_voter"])), 48)
        self.assertEqual(len(C.weight_profile_class(new["q_split_stay"])), 16)
        self.assertEqual(len(C.weight_profile_class(new["q_noisy_voter"])), 24)
        for K in (named["voter"], new["q_biased_contest"], new["q_pair_flip"]):
            prof = C.weight_profile_class(K)
            self.assertIn(C.kernel_signature(K), {C.kernel_signature(Q) for Q in prof})
            for Q in prof:
                self.assertEqual(C.support_skeleton(Q), C.support_skeleton(K))
                for a, b in ((0, 0), (1, 1), (0, 1)):
                    self.assertEqual(sorted(Q[(a, b)].values()), sorted(K[(a, b)].values()))


class TestTopologiesAndTargets(unittest.TestCase):
    def test_topology_shapes(self):
        for n, names in ((7, C.TOPOS_N7), (8, C.TOPOS_N8)):
            expected = {
                7: {"cycle": 7, "complete": 21, "path": 6, "star": 6,
                    "circulant2": 14, "K2_5": 10, "wheel": 12, "binary_tree": 6},
                8: {"cycle": 8, "complete": 28, "circulant2": 16, "path": 7, "star": 7},
            }[n]
            for name in names:
                edges = C.topology_edges(n, name)
                m = C.topology_metrics(n, edges)
                self.assertEqual(m["edge_count"], expected[name])
                self.assertTrue(all(u < v for u, v in edges))

    def test_toy_definitions(self):
        named, _ = C.r2_named_rules()
        # swap on complete4 from state with two active sites: 6-state mixed SCC
        tr = C.build_transitions(4, C.topology_edges(4, "complete"), named["swap"])
        adj = C.support_adjacency(4, tr)
        p = C.evaluate_state(4, adj, 0b0011)
        self.assertTrue(p["target_map"]["DYN"])
        self.assertTrue(p["target_map"]["PN"])
        self.assertFalse(p["target_map"]["FROZEN"])
        self.assertFalse(p["target_map"]["C2_PERSISTENT"])
        self.assertEqual(p["c2_class"], "active_noncore")
        self.assertEqual(p["stats"]["max_terminal_size"], 6)
        # identity on path3: all0 extinct; one-active frozen/persistent_static
        tr = C.build_transitions(3, C.topology_edges(3, "path"), named["stay"])
        adj = C.support_adjacency(3, tr)
        p0 = C.evaluate_state(3, adj, 0)
        self.assertEqual(p0["c2_class"], "extinct")
        self.assertEqual(p0["stats"]["terminal_count"], 1)
        self.assertFalse(p0["target_map"]["ACTIVE"])
        p1 = C.evaluate_state(3, adj, 1)
        self.assertTrue(p1["target_map"]["FROZEN"])
        self.assertTrue(p1["target_map"]["PN"])
        self.assertTrue(p1["target_map"]["C2_PERSISTENT"])
        self.assertFalse(p1["target_map"]["C2_GENERATIVE"])
        self.assertEqual(p1["c2_class"], "persistent_static")
        self.assertTrue(p1["target_map"]["P_DYNAMIC_CORE"] is False)

    def test_horizon_truncation_flip(self):
        named, _ = C.r2_named_rules()
        tr = C.build_transitions(7, C.topology_edges(7, "cycle"), named["split"])
        adj = C.support_adjacency(7, tr)
        full = C.evaluate_state(7, adj, 0)
        self.assertTrue(full["target_map"]["DYN"])
        self.assertFalse(full["target_map"]["FROZEN"])
        t1 = C.truncated_profile(7, tr, adj, 0, 1)
        self.assertFalse(t1["target_map"]["DYN"])
        self.assertTrue(t1["target_map"]["FROZEN"])
        self.assertTrue(t1["target_map"]["C2_PERSISTENT"])

    def test_canonical_key_relabel_invariance(self):
        named, _ = C.r2_named_rules()
        K = named["voter"]
        edges = C.topology_edges(7, "path")
        tr = C.build_transitions(7, edges, K)
        adj = C.support_adjacency(7, tr)
        obs = C.partial_observation(tr, adj, 7, 0, 2)
        key = C.canonical_observation_key(obs)
        # action order permutation (reverse edges) must not change unlabeled key
        tr_rev = C.build_transitions(7, list(reversed(edges)), K)
        adj_rev = C.support_adjacency(7, tr_rev)
        obs_rev = C.partial_observation(tr_rev, adj_rev, 7, 0, 2)
        self.assertEqual(key, C.canonical_observation_key(obs_rev))
        # site relabeling of the graph (initial all0 fixed) must not change key
        perm = [3, 0, 6, 2, 5, 1, 4]
        edges_rel = sorted(tuple(sorted((perm[u], perm[v]))) for u, v in edges)
        tr_rel = C.build_transitions(7, edges_rel, K)
        adj_rel = C.support_adjacency(7, tr_rel)
        obs_rel = C.partial_observation(tr_rel, adj_rel, 7, 0, 2)
        self.assertEqual(key, C.canonical_observation_key(obs_rel))


class TestResultsInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(DATA / "c6_results.json", encoding="utf-8") as f:
            cls.res = json.load(f)

    def test_results_checks(self):
        res = self.res
        self.assertEqual(res["design"]["n_primary"], 7)
        self.assertEqual(res["design"]["kernel_counts"]["H360"], 360)
        self.assertEqual(res["design"]["kernel_counts"]["G36"], 36)
        self.assertEqual(res["design"]["kernel_counts"]["primary_distinct_kernels"], 371)
        self.assertEqual(res["target_counts_n7"]["primary_all_worlds"]["of"], 5936)
        # C2 class sums
        c2 = res["measurement_sensitivity"]["c2_class"]
        self.assertEqual(sum(c2["primary_all_worlds"].values()), c2["primary_all_of"])
        # exact identity of C2_RECURRENT_ACTIVE and ACTIVE
        idx = {t: i for i, t in enumerate(res["design"]["target_names"])}
        p = res["target_counts_n7"]["primary_all_worlds"]["counts"]
        self.assertEqual(p[idx["ACTIVE"]], p[idx["C2_RECURRENT_ACTIVE"]])
        # canonical ambiguity H4 pattern persists at n=7 declared corpus
        can = res["ambiguity"]["canonical_unlabeled_observation"]
        self.assertGreater(can["1"]["per_target"]["DYN"]["conflict_groups"], 0)
        self.assertEqual(can["2"]["per_target"]["DYN"]["conflict_groups"], 0)
        # null controls pattern (C4 H3): random reset active broad, DYN/PN/CORE zero
        hp = res["null_comparison"]["H360"]["pooled"]
        self.assertGreater(hp["ACTIVE"]["count"], hp["DYN"]["count"])
        rr = res["hypotheses"]["E6_null_comparison"]["random_reset_pooled"]
        self.assertEqual(rr["ACTIVE"], 16)
        self.assertEqual(rr["GEN_INC"], 8)
        self.assertEqual(rr["DYN"], 0)
        self.assertEqual(rr["PN"], 0)
        self.assertEqual(rr["CORE"], 0)
        # H360/G36 include exact 360/36; DYN minority
        self.assertLess(hp["DYN"]["count"] / hp["DYN"]["of"], 0.10)
        # profile class sizes agree with null_comparison
        for rule, sz in res["hypotheses"]["E6_null_comparison"]["profile_class_sizes"].items():
            self.assertEqual(
                sz, res["null_comparison"]["profile_class_null"][rule]["profile_class_size"]
            )
        # P_DYNAMIC_CORE exact zero across primary worlds
        self.assertEqual(p[idx["P_DYNAMIC_CORE"]], 0)
        # disagreement matrix symmetric zero diagonal
        dis = res["measurement_sensitivity"]["pairwise_disagreement"]["counts"]
        for a in res["design"]["target_names"]:
            self.assertEqual(dis[a][a], 0)
            for b in res["design"]["target_names"]:
                self.assertEqual(dis[a][b], dis[b][a])
        # verification record if present
        vpath = DATA / "verification.json"
        if vpath.exists():
            with open(vpath, encoding="utf-8") as f:
                v = json.load(f)
            self.assertEqual(v["status"], "PASS")
            self.assertEqual(v["n_errors"], 0)


if __name__ == "__main__":
    unittest.main()
