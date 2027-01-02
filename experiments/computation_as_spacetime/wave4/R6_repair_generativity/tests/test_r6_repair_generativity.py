#!/usr/bin/env python3
"""Unit tests for the Wave-4/5 R6 repair-generativity audit (stdlib unittest).

These tests independently recompute the load-bearing checks (record bound,
T8 erratum, literal-vs-strict boundary, exhaustive label-regime counts) and
assert that the committed ``results.json`` is the live output of the script.
"""

import itertools
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

R6DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R6DIR))
import r6_repair_generativity as R6  # noqa: E402

RESULTS = None


def setUpModule():
    global RESULTS
    RESULTS = json.loads((R6DIR / "results.json").read_text())


def _deletion_records(states, deleted):
    surv = [i for i in range(len(states[0])) if i != deleted]
    return [tuple(s[i] for i in surv) for s in states]


class TestRecordBound(unittest.TestCase):
    def test_adversarial_single_bit_deletion_bound(self):
        adv = RESULTS["record_bound_audit"]["adversarial_all_single_bit_deletions"]
        # Independent exhaustive check for N=2,3 and pair-pigeonhole bound for N=4.
        for N in (2, 3):
            all_states = list(itertools.product("01", repeat=N))
            best = 0
            for bits in range(1 << len(all_states)):
                S = [all_states[k] for k in range(len(all_states)) if (bits >> k) & 1]
                if len(S) <= best:
                    continue
                if all(len(set(_deletion_records(S, d))) == len(S)
                       for d in range(N)):
                    best = len(S)
            self.assertEqual(best, 1 << (N - 1))
            self.assertEqual(adv[str(N)]["max_exactly_repairable_design_set_size"], best)
        # Pairing x with x xor e_i proves |S| <= 2^(N-1) for every N; parity attains.
        for N in (2, 3, 4):
            row = adv[str(N)]
            r = N - 1
            self.assertEqual(row["surviving_record_bits_r"], r)
            self.assertEqual(row["max_exactly_repairable_design_set_size"], 1 << r)
            self.assertEqual(row["max_chain_stages"], 1 << r)
            self.assertEqual(row["max_chain_index_n"], (1 << r) - 1)
            self.assertEqual(row["bound_2^r_minus_1"], (1 << r) - 1)
            self.assertTrue(row["tight"])
            # Recorded witness is a max code: min Hamming distance >= 2, single parity.
            witness = set(row["witness_states"])
            self.assertEqual(len(witness), 1 << r)
            for x, y in itertools.combinations(witness, 2):
                self.assertGreaterEqual(sum(a != b for a, b in zip(x, y)), 2)
            self.assertEqual(len(row["witness_parities"]), 1)
        self.assertEqual(adv["4"]["total_design_sets_exhaustively_checked"], 65536)

    def test_fixed_damage_channel_and_failure_beyond_bound(self):
        fixed = RESULTS["record_bound_audit"]["fixed_damage_channel"]
        for r in (1, 2, 3):
            row = fixed[str(r)]
            self.assertEqual(row["n_possible_records"], 1 << r)
            self.assertEqual(row["max_design_set_size_exhaustive"], 1 << r)
            self.assertEqual(row["max_chain_stages"], 1 << r)
            self.assertEqual(row["max_chain_index_n"], (1 << r) - 1)
            self.assertEqual(row["bound_2^r_minus_1"], (1 << r) - 1)
            self.assertTrue(row["tight"])
            # Decoder check: delete sacrificial bit, records distinct.
            states = ["".join(s["state"]) for s in row["stage_table"]]
            self.assertEqual(len(set(states)), 1 << r)
            self.assertEqual(len(set(_deletion_records(states, r))), 1 << r)
        fail = RESULTS["record_bound_audit"]["failure_beyond_bound"]
        self.assertEqual(fail["stages"], 3)
        self.assertEqual(fail["n_possible_records"], 2)
        self.assertEqual(fail["maps_enumerated"], 8)
        self.assertEqual(fail["injective_maps"], 0)
        self.assertFalse(fail["deterministic_exact_restoration_possible"])
        # Independent pigeonhole: no map from 3 stages to 2 records is injective.
        self.assertFalse(any(len(set(m)) == 3
                             for m in itertools.product(range(2), repeat=3)))

    def test_empty_states_vacuously_exact(self):
        self.assertTrue(R6.design_exact_under_masks([], [frozenset([0])]))


class TestT8WitnessCorrection(unittest.TestCase):
    def test_printed_witness_was_not_an_erasure(self):
        t = RESULTS["t8_witness_correction"]
        # T8 Prop. 3.3 printed {00,11} / {01,10}; first-bit deletion is injective.
        self.assertTrue(t["printed_witness_00_11"]["injective"])
        self.assertTrue(t["printed_witness_01_10"]["injective"])
        self.assertEqual(t["printed_witness_00_11"]["records"],
                         {"['0']": [["0", "0"]], "['1']": [["1", "1"]]})
        # Corrected erasure witnesses collapse to one record.
        for key, expected in (("corrected_witness_00_10", [["0", "0"]]),
                              ("corrected_witness_01_11", [["0", "1"]])):
            self.assertFalse(t[key]["injective"])
            self.assertEqual(len(t[key]["collisions"]), 1)
            self.assertEqual(t[key]["functional_repair_closure"], expected)
        # Records are keyed by surviving records, not by state indices.
        for key in ("printed_witness_00_11", "corrected_witness_00_10"):
            for rec in t[key]["records"]:
                self.assertTrue(rec.startswith("['"))

    def test_independent_erasure(self):
        self.assertEqual(len(set(_deletion_records(["00", "11"], 0))), 2)
        self.assertEqual(len(set(_deletion_records(["00", "10"], 0))), 1)


class TestStrictInteriorBoundary(unittest.TestCase):
    def test_three_leaf_fork_literal_collapse(self):
        b = RESULTS["boundary_common_lower_bound_witness"]
        self.assertTrue(b["boundary_is_common_lower_bound"])
        ev = b["evaluation"]
        self.assertEqual(ev["n_realizations"], 3)
        self.assertEqual(ev["n_replacement_edges_literal"], 6)
        self.assertEqual(ev["n_replacement_edges_strict"], 0)
        self.assertEqual(ev["max_progressive_chain_edges_literal"], 2)
        self.assertEqual(ev["max_progressive_chain_edges_strict"], 0)
        self.assertTrue(ev["generative_step_literal"])
        self.assertTrue(ev["CG2_literal"])
        self.assertFalse(ev["generative_step_strict"])
        self.assertFalse(ev["CG2_strict"])
        # Every literal pair passes condition (iii) only through the shared s.
        for row in b["pair_condition_table"]:
            self.assertTrue(row["boundary_same"])
            self.assertTrue(row["interiors_disjoint"])
            self.assertTrue(row["B_support_in_future_A_support"])
            self.assertFalse(row["B_interior_in_future_A_interior"])

    def test_independent_fork_conditions(self):
        fabric = R6.build_named_fabrics()["fork3_distinct"]
        schema = R6.build_named_schemas()["chain2_rooted_source"]
        reals = R6.enumerate_realizations(fabric, schema)
        self.assertEqual(len(reals), 3)
        lit = strict = 0
        for A in reals:
            for B in reals:
                if A is B:
                    continue
                if A.mapping[0] != B.mapping[0] or (A.interior & B.interior):
                    continue
                if B.support <= fabric.future(A.support):
                    lit += 1
                if B.interior <= fabric.future(A.interior):
                    strict += 1
        self.assertEqual((lit, strict), (6, 0))


class TestRepairGenerativityControls(unittest.TestCase):
    def test_controls_cover_four_quadrants_and_vacuity(self):
        c = RESULTS["named_controls"]
        V = c["V_uniform::chain2_rooted_source"]
        self.assertTrue(V["exact_closed"])
        self.assertTrue(V["functional_closed"])
        self.assertTrue(V["record_deterministic_closed"])
        self.assertFalse(V["generative_step_strict"])
        self.assertEqual(V["n_cases"], 2)

        single = c["single_pair::chain2_rooted_source"]
        self.assertFalse(single["exact_closed"])
        self.assertFalse(single["functional_closed"])
        self.assertFalse(single["generative_step_strict"])
        self.assertEqual(single["n_cases"], 1)

        chain = c["chain3_distinct::chain2_rooted_source"]
        self.assertFalse(chain["exact_closed"])
        self.assertTrue(chain["generative_step_strict"])
        self.assertEqual(chain["max_chain_strict"], 1)

        layered = c["layered_copies::chain2_rooted_source"]
        self.assertTrue(layered["exact_closed"])
        self.assertTrue(layered["functional_closed"])
        self.assertTrue(layered["generative_step_strict"])
        self.assertTrue(layered["CG2_strict"])
        self.assertEqual(layered["max_chain_strict"], 2)
        self.assertFalse(layered["record_deterministic_closed"])
        self.assertEqual(layered["n_ambiguous_records"], 2)

        vac = c["antichain3::chain2_rooted_source"]
        self.assertEqual(vac["n_realizations"], 0)
        self.assertEqual(vac["n_cases"], 0)
        self.assertFalse(vac["exact_closed"])
        self.assertFalse(vac["functional_closed"])
        self.assertFalse(vac["record_deterministic_closed"])

        fork = c["fork3_distinct::chain2_rooted_source"]
        self.assertFalse(fork["exact_closed"])
        self.assertTrue(fork["functional_closed"])
        self.assertFalse(fork["generative_step_strict"])
        self.assertEqual(fork["n_ambiguous_records"], 1)

    def test_all_nonempty_equals_one_event_for_single_interior(self):
        c = RESULTS["named_controls"]
        a = c["layered_copies::chain2_rooted_source"]
        b = c["layered_copies::chain2_rooted_source::all_nonempty"]
        for key in ("n_realizations", "max_chain_strict", "n_cases",
                    "n_ambiguous_records"):
            self.assertEqual(a[key], b[key])

    def test_strict_chain_witness_and_schema_dependence(self):
        full = RESULTS["named_controls_full"]["layered_copies::chain2_rooted_source"]
        types = [r["type_key"] for r in full["realizations"]]
        # 0 -> 2 -> 4 is (s,x1) -> (s,y1) -> (s,z1), distinct types.
        self.assertIn([0, 2], full["replacement_edges_strict"])
        self.assertIn([2, 4], full["replacement_edges_strict"])
        self.assertEqual(len({types[0], types[2], types[4]}), 3)
        sd = RESULTS["schema_interface_dependence"]["schemas"]
        self.assertEqual(sd["point_free"]["n_realizations"], 7)
        self.assertEqual(sd["point_free"]["max_chain_strict"], 3)
        self.assertEqual(sd["chain2_rooted_source"]["n_realizations"], 18)
        self.assertEqual(sd["chain2_rooted_source"]["n_replacement_edges_strict"], 20)
        self.assertEqual(sd["chain2_rooted_source"]["n_replacement_edges_literal"], 58)
        self.assertEqual(sd["chain2_rooted_target"]["n_replacement_edges_strict"], 20)
        self.assertEqual(sd["chain2_rooted_target"]["n_replacement_edges_literal"], 20)
        self.assertEqual(sd["chain2_rooted_typed_SX"]["n_realizations"], 2)
        self.assertEqual(sd["chain2_rooted_typed_SX"]["n_replacement_edges_strict"], 0)
        self.assertTrue(sd["chain2_rooted_typed_SX"]["record_deterministic_closed"])
        self.assertFalse(sd["chain2_rooted_typed_SX"]["generative_step_strict"])
        self.assertEqual(sd["chain3_rooted_source"]["max_chain_strict"], 1)
        self.assertEqual(sd["chain3_rooted_source"]["max_chain_literal"], 2)
        self.assertFalse(sd["chain3_rooted_source"]["CG2_strict"])
        self.assertTrue(sd["chain3_rooted_source"]["CG2_literal"])
        fork = RESULTS["schema_interface_dependence"]["fork3_boundary_variants"]
        self.assertEqual(fork["point_free"]["max_chain_strict"], 1)
        self.assertEqual(fork["chain2_rooted_source"]["max_chain_strict"], 0)
        self.assertEqual(fork["chain2_rooted_source"]["max_chain_literal"], 2)
        self.assertTrue(fork["chain2_rooted_source"]["functional_closed"])


class TestExhaustiveSmallFabrics(unittest.TestCase):
    def test_label_regime_counts(self):
        e = RESULTS["exhaustive_small_fabrics"]
        self.assertEqual(e["unlabeled_poset_counts_n1_to_n4"],
                         {"1": 1, "2": 2, "3": 5, "4": 16})
        self.assertEqual(e["classes_by_regime"],
                         {"uniform": 24, "binary": 233, "distinct": 242})
        expected_per_n = {
            "uniform": {1: 1, 2: 2, 3: 5, 4: 16},
            "binary": {1: 2, 2: 7, 3: 32, 4: 192},
            "distinct": {1: 1, 2: 3, 3: 19, 4: 219},
        }
        for reg, row in e["regimes"].items():
            per_n = Counter(r["poset"]["n"] for r in row["records"])
            self.assertEqual(dict(per_n), expected_per_n[reg])
            self.assertEqual(row["n_fabrics"], sum(expected_per_n[reg].values()))

    def test_quadrants_and_repair_generativity_separation(self):
        e = RESULTS["exhaustive_small_fabrics"]["regimes"]
        # No small fabric (<=4 events, this schema) has exact repair + generativity.
        for reg in ("uniform", "binary", "distinct"):
            quad = e[reg]["quadrants_exact_x_generative"]
            self.assertNotIn("exact=True,generative=True", quad)
            self.assertEqual(e[reg]["record_deterministic_closed_and_generative"], 0)
        # Uniform: no generative step at all (every realization has one type).
        self.assertNotIn("exact=False,generative=True",
                         e["uniform"]["quadrants_exact_x_generative"])
        self.assertEqual(e["uniform"]["n_fabrics"], 24)
        # Distinct: no exact restoration (fresh events cannot carry erased labels).
        self.assertNotIn("exact=True,generative=False",
                         e["distinct"]["quadrants_exact_x_generative"])
        self.assertNotIn("exact=True,generative=True",
                         e["distinct"]["quadrants_exact_x_generative"])
        # Binary: all three nonempty exact quadrants; functional both quadrants.
        self.assertEqual(e["binary"]["quadrants_exact_x_generative"],
                         {"exact=False,generative=False": 145,
                          "exact=False,generative=True": 62,
                          "exact=True,generative=False": 26})
        self.assertEqual(e["binary"]["quadrants_functional_x_generative"],
                         {"functional=False,generative=False": 132,
                          "functional=False,generative=True": 54,
                          "functional=True,generative=False": 39,
                          "functional=True,generative=True": 8})
        # Aggregate strict/literal/CG2 counts.
        for reg, exp in (("uniform", (0, 0, 0)),
                         ("binary", (62, 87, 0)),
                         ("distinct", (138, 187, 24))):
            recs = e[reg]["records"]
            got = (sum(r["generative_step_strict"] for r in recs),
                   sum(r["generative_step_literal"] for r in recs),
                   sum(r["CG2_strict"] for r in recs))
            self.assertEqual(got, exp)


class TestReproducibility(unittest.TestCase):
    def test_committed_results_match_live_run(self):
        proc = subprocess.run(
            [sys.executable, str(R6DIR / "r6_repair_generativity.py")],
            cwd=str(R6DIR), capture_output=True, text=True, check=True)
        self.assertEqual(proc.returncode, 0)
        live = json.loads((R6DIR / "results.json").read_text())
        self.assertEqual(live, RESULTS)


if __name__ == "__main__":
    unittest.main()
