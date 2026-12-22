"""Tests for Round-7 lane 7: hardness models and reductions for compressed CA prediction."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from itertools import product

import pytest

from experiments.round7_hardness import checks as c
from experiments.round7_hardness import core
from experiments.round7_hardness import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7_hardness"
RESULTS = json.loads((LANE / "data/results.json").read_text())


def test_committed_results_and_manifest_reproduce_exactly():
    manifest = json.loads((LANE / "manifest.json").read_text())
    raw = (LANE / "data/results.json").read_bytes()
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert RESULTS["lane"] == "round7_hardness"
    for name, block in RESULTS["checks"].items():
        assert block["failure_count"] == 0, name
    assert manifest["parameters"]["explicit_to_slp_exhaustive_n_max"] == 4
    assert manifest["parameters"]["periodic_blocks_p_max"] == 3
    assert manifest["parameters"]["input_size_max_k"] == 20


def test_rule_symmetry_orbits_transfers_and_slp_transform():
    orbits = RESULTS["examples"]["all_rule_orbits"]
    assert orbits["orbit_count"] == 88
    assert orbits["orbit_size_distribution"] == {"1": 8, "2": 36, "4": 44}
    assert orbits["rule_110_orbit"] == [110, 124, 137, 193]
    assert orbits["rule_30_orbit"] == [30, 86, 135, 149]
    assert orbits["orbit_intersection"] == []
    sym = RESULTS["checks"]["rule_symmetry_transfer"]
    assert sym["failure_count"] == 0
    assert sym["involution_checks"] == 1024
    assert sym["reflect_checks"] == 75264
    assert sym["complement_checks"] == 75264
    assert sym["orbit_intersection_empty"] is True
    assert sym["all_orbits_close_under_group"] is True

    transform = RESULTS["examples"]["slp_transform"]
    assert transform["all_nodes_not_increased"] is True
    assert transform["all_depths_not_increased"] is True
    assert transform["all_expansions_ok"] is True
    assert len(transform["rows"]) == 8

    # Direct core check on a small instance.
    row = (1, 0, 0, 1, 1, 1, 0, 1)
    slp = core.SLP()
    root = slp.from_word(row, balanced=True)
    new_slp, new_root = core.transform_slp(slp, root, reverse=True, complement=True)
    expected = tuple(1 ^ b for b in reversed(row))
    assert new_slp.expand(new_root) == expected
    assert new_slp.node_count(new_root) <= slp.node_count(root)


def test_explicit_to_slp_reduction_and_doubling_chain():
    block = RESULTS["checks"]["explicit_to_slp_reduction"]
    assert block["failure_count"] == 0
    assert block["predictions_checked_all_rules"] == 75264
    assert block["larger_case_predictions"] == 9216
    assert block["formula_checks"] == 168960
    assert block["size_bound_checks"] == 30
    assert block["doubling_chain_rows"] == 12
    assert block["slp_transform_rows"] == 8
    assert block["doubling_chain_ok"] and block["slp_transform_ok"]

    doubling = RESULTS["examples"]["doubling_chain"]
    assert doubling["all_attain_bound"] and doubling["all_depth_g"] and doubling["all_expansions_ok"]
    last = doubling["rows"][-1]
    assert last["g"] == 12
    assert last["expanded_length"] == 2048 == 2 ** 11
    assert last["depth"] == 12
    assert last["nodes"] == 12
    assert last["total_bits"] == 129
    assert last["query_visits_at_zero"] == 12
    assert last["query_visits_at_last"] == 12

    explicit = {r["name"]: r for r in RESULTS["examples"]["explicit_to_slp"]["rows"]}
    assert explicit["n16_aperiodic"]["balanced_nodes"] == 13
    assert explicit["n16_aperiodic"]["balanced_depth"] == 5
    assert explicit["n16_aperiodic"]["balanced_total_bits"] == 125
    assert explicit["n16_aperiodic"]["left_nodes"] == 17
    assert explicit["n16_aperiodic"]["left_depth"] == 16
    assert explicit["n16_constant"]["balanced_nodes"] == 5
    assert general_balanced_bound_ok()

    # Direct check: every small row encodes with at most 2N-1 nodes.
    for n in range(1, 5):
        for word in product((0, 1), repeat=n):
            slp = core.SLP()
            root = slp.from_word(word, balanced=True)
            assert slp.expand(root) == word
            assert slp.node_count(root) <= 2 * n - 1
            assert slp.depths[root] <= core.ceil_log2(n) + 1


def general_balanced_bound_ok() -> bool:
    rows = RESULTS["examples"]["explicit_to_slp"]["rows"]
    return all(
        r["balanced_nodes"] <= 2 * len(r["word"]) - 1
        and r["balanced_depth"] <= r["depth_bound_balanced"]
        for r in rows
    )


def test_window_padding_and_periodic_slp_sizes():
    window = RESULTS["checks"]["window_padding"]
    assert window["failure_count"] == 0
    assert window["ring_vs_window_checks"] == 40960
    assert window["cone_flip_checks"] == 133120
    assert window["periodic_seed_window_checks"] == 864

    periodic = RESULTS["checks"]["periodic_slp_and_collapse"]
    assert periodic["failure_count"] == 0
    assert periodic["periodic_ring_checks"] == 278528
    assert periodic["cycle_checks"] == 3584
    assert periodic["huge_t_cycle_checks"] == 90
    assert periodic["slp_checks"] == 99
    assert periodic["expansion_checks"] == 22

    slp_rows = RESULTS["examples"]["periodic_slp"]["rows"]
    assert RESULTS["examples"]["periodic_slp"]["all_queries_ok"]
    assert RESULTS["examples"]["periodic_slp"]["all_expansions_ok"]
    b10 = {r["count"]: r for r in slp_rows if r["block"] == "b_10"}
    big = b10[1 << 40]
    assert big["total_length"] == 2 * (1 << 40)
    assert big["explicit_row_bits"] == 2 * (1 << 40)
    assert big["slp_nodes"] == 43
    assert big["slp_total_bits"] == 628
    assert big["count_bits"] == 41

    seed = RESULTS["examples"]["periodic_seed_slp"]
    assert seed["all_queries_ok"] and seed["all_expansions_ok"]
    huge_seed = seed["rows"][-1]
    assert huge_seed["left_count"] == 1 << 30
    assert huge_seed["right_count"] == 1 << 20
    assert huge_seed["total_length"] == 3225419781
    assert huge_seed["slp_nodes"] == 61
    assert huge_seed["slp_total_bits"] == 870
    assert huge_seed["explicit_row_bits"] == 3225419781

    collapse = RESULTS["examples"]["constant_period_collapse"]
    assert collapse["periodic_ring_failures"] == 0
    assert collapse["periodic_ring_checks"] == 5148
    assert collapse["all_ether_same_cycle"]
    assert collapse["all_ether_within_state_bound"]
    ether = {r["rule"]: r for r in collapse["ether_rows"]}
    assert ether[110]["preperiod"] == 0 and ether[110]["period"] == 7
    assert ether[30]["preperiod"] == 51 and ether[30]["period"] == 1428
    assert ether[30]["preperiod"] + ether[30]["period"] <= 2 ** 14

    # Direct core check of the window lemma and periodic prediction.
    row = (1, 0, 1, 1, 0, 0, 1, 0, 1)
    for rule in [110, 30, 90]:
        for steps in [1, 2]:
            center = 4
            opened = core.open_prediction(row, rule, center, steps)
            slice_row = row[center - steps : center + steps + 1]
            assert core.evolve_ring(slice_row, rule, steps)[steps] == opened
            flipped = list(row)
            flipped[0] ^= 1
            assert core.open_prediction(flipped, rule, center, steps) == opened
    block = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)
    value, pre, per = core.periodic_predict(block, 110, 0, 1 << 40)
    assert (pre, per) == (0, 7)
    assert value in (0, 1)


def test_model_matrix_lift_and_citation_boundaries():
    matrix = {row["model"]: row for row in RESULTS["examples"]["model_matrix"]}
    assert set(matrix) == {
        "M1_explicit_unary",
        "M2_slp_unary",
        "M3_explicit_binary",
        "M4_slp_binary",
        "M5_constant_period_binary",
        "M6_rule_as_input",
    }
    assert "P for every fixed elementary rule" in matrix["M1_explicit_unary"]["upper_bound"]
    assert "PSPACE" in matrix["M3_explicit_binary"]["upper_bound"]
    assert "EXPTIME for every fixed rule" in matrix["M4_slp_binary"]["upper_bound"]
    assert "P for each fixed constant p" in matrix["M5_constant_period_binary"]["upper_bound"]
    assert "conditional" in matrix["M4_slp_binary"]["status"]
    assert "open" in matrix["M3_explicit_binary"]["status"]

    lift = RESULTS["examples"]["lift_table"]
    assert lift["all_poly_degree_bounds_hold"] is True
    assert len(lift["rows"]) == 8
    n4d4 = [r for r in lift["rows"] if r["n"] == 4 and r["overhead_degree"] == 4][0]
    assert n4d4["t_ca_bits"] == 78
    assert n4d4["explicit_row_len_bits"] == 91
    assert n4d4["slp_nodes_bound"] == 11056
    assert n4d4["slp_nodes_bits"] == 14
    lift_check = RESULTS["checks"]["lift_arithmetic"]
    assert lift_check["failure_count"] == 0
    assert lift_check["lift_arithmetic_checks"] == 32
    assert lift_check["window_node_checks"] == 5
    assert len(lift_check["large_slp_rows"]) == 4

    citations = {row["item"]: row for row in RESULTS["examples"]["citation_boundary_table"]}
    assert "Neary-Woods Theorem 1" in citations
    assert "P in unary" in citations["Neary-Woods Theorem 1"]["statement"] or "logspace-complete for P" in citations["Neary-Woods Theorem 1"]["statement"]
    assert "Rule 30 hardness" in citations
    assert "open" in citations["Rule 30 hardness"]["status"].lower()
    assert "not re-verified" in citations["Neary-Woods Theorem 1"]["scope_here"] or "not reproved" in citations["Neary-Woods Theorem 1"]["scope_here"]

    certs = {row["id"]: row for row in RESULTS["examples"]["reduction_certificate_table"]}
    assert set(certs) == {
        "R1_explicit_to_slp",
        "R2_reflect_complement",
        "R3_window_padding",
        "R4_periodic_block_slp",
        "U4_constant_period_cycle",
        "L_succinct_lift",
        "H1_structural_premise",
        "H_sim30_conditional",
    }
    assert certs["L_succinct_lift"]["status"].startswith("conditional theorem")
    assert certs["H1_structural_premise"]["status"].startswith("conjectural")
    assert certs["H_sim30_conditional"]["status"].startswith("open")

    # Direct arithmetic check independent of the stored JSON.
    arith = core.lift_arithmetic(n=4, machine_time_exponent_bits=16, overhead_degree=4, q_bits=36)
    assert arith["t_ca_bits"] == 78
    assert arith["slp_nodes_bits"] == 14


def test_structural_guards_and_citation_boundaries():
    guards = RESULTS["checks"]["structural_guards"]
    assert guards["failure_count"] == 0
    assert guards["linear_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert guards["affine_rule_count"] == 16
    assert guards["rule_110_orbit"] == [110, 124, 137, 193]
    assert guards["rule_30_orbit"] == [30, 86, 135, 149]
    assert guards["rule30_left_permutive"] is True
    assert guards["rule110_left_permutive"] is False
    assert guards["rule30_affine"] is False
    assert guards["rule110_affine"] is False

    additive = RESULTS["examples"]["additive_rule_table"]
    assert additive["linear_count"] == 8
    assert additive["affine_count"] == 16
    assert additive["linear_in_110_orbit"] == []
    assert additive["affine_in_110_orbit"] == []
    assert additive["linear_in_30_orbit"] == []
    assert additive["affine_in_30_orbit"] == []

    # Direct core checks.
    assert core.is_left_permutive(30) and not core.is_left_permutive(110)
    assert not core.is_affine_rule(30) and not core.is_affine_rule(110)
    assert set(core.rule_orbit(110)).isdisjoint(core.rule_orbit(30))


def test_cone_formula_core_and_upper_bound_arithmetic():
    for n in range(1, 9):
        for steps in range(0, 7):
            value, evals, init = core.cone_query_ring((0,) * n, 110, n // 2, steps)
            assert evals == core.cone_eval_count_formula(n, steps)
            assert init == core.cone_init_count_formula(n, steps)
    for t in range(0, 20):
        assert core.cone_eval_count_formula(2 * t + 1, t) == t * t
        assert core.cone_init_count_formula(2 * t + 1, t) == 2 * t + 1
    upper = RESULTS["checks"]["upper_bound_arithmetic"]
    assert upper["failure_count"] == 0
    assert upper["cone_count_checks"] == 288
    assert upper["no_wrap_t_squared_checks"] == 25
    assert upper["all_space_bounds_linear"] is True
    input_table = RESULTS["examples"]["input_size_table"]
    assert input_table["first_k_unary_exceeds_binary"] == 2
    assert input_table["t_2_20_unary_bits"] == 1048576
    assert input_table["t_2_20_binary_bits"] == 21
    assert input_table["t_2_20_cone_rule_evals"] == 2 ** 40


def test_all_check_batteries_zero_failures_directly():
    checks = c.collect_checks()
    for name, block in checks.items():
        assert block["failure_count"] == 0, name
