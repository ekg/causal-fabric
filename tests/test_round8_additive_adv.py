"""Tests for Round-8 lane A5 independent additive/affine adversarial audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round8_additive_adv import checkers, core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round8_additive_adv"


def test_rule_classification_and_carry_automaton():
    assert core.AFFINE_RULES == (
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    )
    assert core.ADDITIVE_RULES == (0, 60, 90, 102, 150, 170, 204, 240)
    known = {
        0: (),
        60: (0, 1),
        90: (-1, 1),
        102: (-1, 0),
        150: (-1, 0, 1),
        170: (-1,),
        204: (0,),
        240: (1,),
    }
    for rule, terms in known.items():
        assert core.polynomial_terms(rule) == terms
    assert core.polynomial_terms(15) == (1,)
    assert core.affine_constant_bit(15, 2, core.polynomial_terms(15)) == 0
    assert core.affine_constant_bit(15, 1, core.polynomial_terms(15)) == 1
    # scalar carry DP agrees with exact support on a bounded grid
    for rule in core.ADDITIVE_RULES:
        D = core.polynomial_terms(rule)
        for T in range(0, 16):
            support = core.frobenius_support(D, T)
            for x in range(-8, 9):
                assert core.scalar_coefficient_infinite(D, T, x) == int(x in support)
            for N in (1, 2, 4, 8):
                rs = core.frobenius_support(D, T, modulus=N)
                for x in range(N):
                    assert core.scalar_coefficient_ring_dyadic(D, T, x, N) == int(x in rs)


def test_slp_size_canonical_shape_and_dyadic_blowup():
    r = checkers.audit_slp_size_and_canonical_shape()
    assert r["failure_count"] == 0
    assert [row["grammars"] for row in r["enumeration"]["rows"]] == [2, 2, 8, 44, 368]
    assert all(row["max_length"] == 1 << (row["g"] - 1) for row in r["enumeration"]["rows"])
    assert all(row["canonical_node_violations"] == 0 for row in r["enumeration"]["rows"])
    assert r["unused_rule_witness"]["total_g_bound_tight"] is False
    assert r["first_H_program_bits_beats_explicit"] == 8
    tail = r["fibonacci_padded_blowup"][-1]
    assert tail["N"] == 8192
    assert tail["reachable_nodes"] == 39
    assert tail["distinct_aligned_blocks"] == 205
    assert tail["blocks_equal_canonical_builder"] is True
    assert r["balanced_nondyadic_witness"]["canonical_dyadic"] is False
    assert r["balanced_nondyadic_witness"]["depth"] == 5


def test_fresh_dyadic_contraction_small_exhaustive_and_cost_claims():
    # Exhaustive all H=0,1,2 words, all affine rules, selected T, ring+infinite.
    for H in (0, 1, 2):
        N = 1 << H
        for x in range(1 << N):
            word = tuple((x >> k) & 1 for k in range(N))
            slp = core.slp_from_word(word)
            assert slp.canonical_dyadic()
            for rule in core.AFFINE_RULES:
                for T in (0, 1, 2, 3, 7, 16, 17):
                    ring = core.evolve_ring(rule, word, T)
                    for i in range(N):
                        assert core.dyadic_query(slp, rule, T, i, "ring")["bit"] == ring[i]
                    lo, hi = -N - 1, N + 1
                    inf = core.evolve_infinite_window(rule, word, T, lo, hi)
                    for i in range(lo, hi + 1):
                        assert core.dyadic_query(slp, rule, T, i, "infinite")["bit"] == inf[i - lo]

    # Infinite-line index bit-length cost witness.
    small = core.slp_dyadic_constant(1, 1)
    near = core.dyadic_query(small, 90, 1, 0, "infinite")
    far = core.dyadic_query(small, 90, 1, 2**100, "infinite")
    assert near["high_levels"] <= 8
    assert far["high_levels"] == 105
    assert far["high_levels"] > 4 * (len(small.reachable()) + 1 + 1 + 4)

    # Exponential term baseline vs dyadic fast path at H=21 binary T=2^20-1.
    H = 21
    N = 1 << H
    delta = core.slp_dyadic_delta(H, 0)
    T = (1 << 20) - 1
    i = T
    fast = core.dyadic_query(delta, 90, T, i, "ring")
    expected = core.scalar_coefficient_ring_dyadic(core.polynomial_terms(90), T, i, N)
    assert fast["bit"] == expected == 1
    assert fast["node_evals"] == 43 and fast["matrix_muls"] == 82
    assert fast["transition_levels"] == 21
    assert fast["declared_memory_bits"] == 1376
    try:
        core.frobenius_support(
            core.polynomial_terms(90), T, modulus=1 << 30, max_terms=4096
        )
        raise AssertionError("term cap should have raised")
    except core.ResourceLimitError:
        pass


def test_binary_high_bits_boundaries_and_cyclic_offsets():
    binary = checkers.audit_binary_time_and_high_bits()
    assert binary["failure_count"] == 0
    assert binary["even_high_zero_all_rows"]["mismatches"] == 0
    bad = binary["nondyadic_high_bit_counterexample"]
    assert (bad["N"], bad["rule"], bad["T"], bad["support"]) == (3, 60, 4, [0, 1])
    n1 = {row["rule"]: row for row in binary["N1_rows"]}
    assert n1[90]["first_T_map_zero"] == 1
    assert n1[150]["first_T_map_zero"] is None
    assert binary["rule150_big_binary_T"]["agree"] is True
    assert binary["rule150_big_binary_T"]["explicit_term_cap_raised"] is True

    bnd = checkers.audit_boundaries()
    assert bnd["failure_count"] == 0
    assert bnd["interior_agreement"]["mismatches"] == 0
    assert bnd["affine_constant_ring"]["mismatches"] == 0
    assert bnd["open_infinite_first_difference_inside"] == {
        "N": 1,
        "word": [0],
        "rule": 15,
        "T": 2,
        "i": 0,
        "open": 1,
        "infinite": 0,
    }
    naive = bnd["open_naive_frobenius_truncation"]
    assert (naive["checks"], naive["mismatches"]) == (73824, 4388)
    assert naive["first_counterexample"] == {
        "rule": 90,
        "N": 2,
        "T": 2,
        "x": 1,
        "i": 0,
        "exact": 1,
        "naive_truncated": 0,
    }
    assert bnd["affine_constant_open_nonuniform_first"] is not None
    assert bnd["rejects_open"] and bnd["rejects_nondyadic_ring"]

    cyc = checkers.audit_cyclic_offsets()
    assert cyc["failure_count"] == 0
    assert cyc["wide_formula_mismatches"] == 0
    first = cyc["first_support_gt_T_plus_1"]
    assert (first["rule"], first["T"], first["support_size"], first["T_plus_1"]) == (150, 1, 3, 2)
    nil = {row["N"]: row for row in cyc["nilpotence_period_rows"]}
    assert [nil[N]["rule90_nilpotency_index"] for N in (1, 2, 4, 8, 16)] == [1, 1, 2, 4, 8]
    assert [nil[N]["rule102_nilpotency_index"] for N in (1, 2, 4, 8, 16)] == [1, 2, 4, 8, 16]
    assert [nil[N]["rule150_period"] for N in (1, 2, 4, 8, 16)] == [1, 1, 2, 4, 8]
    assert cyc["nondyadic_high_bit_counterexample"]["N"] == 3


def test_automatic_kernel_offset_obstruction_and_lower_bound_checkers():
    k = checkers.audit_automatic_kernel_assumptions()
    assert k["failure_count"] == 0
    assert k["scalar_infinite"]["mismatches"] == 0 and k["scalar_ring"]["mismatches"] == 0
    assert all(set(v).issubset({-1, 0}) for v in k["carry_sets_by_rule"].values())
    w = k["offset_sensitive_witness"]
    assert w["offsets"] == [0, 3]
    assert w["offset_contributions"] == {"0": 1, "3": 0}
    assert w["contributions_differ"] is True
    rows = k["doubling_offset_count_rows"]
    assert all(row["pair_formula_matches"] for row in rows)
    assert rows[-1]["distinct_node_offset_pairs"] == 2**10 - 1

    lb = checkers.audit_lower_bounds_and_reductions()
    assert lb["failure_count"] == 0
    assert lb["decision_tree"]["checks"] == 216
    assert lb["decision_tree"]["mismatches"] == 0
    assert lb["base_oracle_bound_does_not_lift"]["B_greater_than_g"] is True
    assert lb["support_bound_model_specific"]["fast_evals_less_than_support"] is True
    rs = lb["reduction_spec_selftest"]
    assert rs["valid_toy"]["valid"] is True
    for name in (
        "varying_rule",
        "unary_time",
        "time_bits_nonpoly",
        "boundary_mismatch",
        "per_horizon_advice",
        "size_convention_mismatch",
        "not_explicit",
        "output_nonpoly",
    ):
        assert rs[name]["valid"] is False
    ac = lb["algorithm_contract_selftest"]
    assert ac["wrong_zero_algorithm"]["failures"]
    assert ac["correct_dyadic"]["failures"] == []

    small = checkers.audit_small_counterexamples()
    names = [row["name"] for row in small["counterexamples"]]
    assert names == [
        "support_exceeds_T_plus_1",
        "ring_vs_infinite",
        "open_vs_infinite",
        "wrap_2_pow_popcount_failure",
        "nondyadic_high_bit_shortcut",
        "padded_ring_candidate",
        "N1_rule90_N_over_2_edge",
    ]


def test_committed_results_and_manifest_hashes():
    results = json.loads((LANE / "data" / "results.json").read_text())
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert results["lane"] == "round8_additive_adv"
    assert results["round"] == 8
    assert results["verdict"]["defects_overclaims_found"] == 7
    assert all(v == 0 for v in results["failure_totals"].values())
    assert hashlib.sha256((LANE / "data" / "results.json").read_bytes()).hexdigest() == manifest["results_sha256"]
    for name, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((LANE / name).read_bytes()).hexdigest() == digest
    test_file = ROOT / "tests" / "test_round8_additive_adv.py"
    assert manifest["test_sha256"] == hashlib.sha256(test_file.read_bytes()).hexdigest()
    run_all.validate(results)


def test_run_all_reproduces_committed_certificates():
    results = run_all.build_results()
    run_all.validate(results)
    committed = json.loads((LANE / "data" / "results.json").read_text())
    assert results == committed
    serialized = json.dumps(results, indent=1, sort_keys=True) + "\n"
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert hashlib.sha256(serialized.encode()).hexdigest() == manifest["results_sha256"]
