"""Tests for Round 5 lane 10 operational-economics benchmark.

Covers the exact circuit synthesis convention, algebraic crossover helper,
held-out amortized streaming examples and negative regimes, hierarchical
partition composition and DAG sharing, correlated boundary-process
witnesses and monotonicity, placement witnesses, compiled-program summary,
and the committed results manifest/hashes.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.contextual_use import core as base
from experiments.context4_use import core as c4
from experiments.round5_use import core as r5

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round5_use"
RESULTS_PATH = LANE / "results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
NOTES_PATH = LANE / "notes.md"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text())


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _task1_row(results, config: str, rule: int):
    return next(
        r for r in results["task1_amortized_streaming"]["rows"]
        if r["config"] == config and r["rule"] == rule
    )


def _task2_row(results, config: str, rule: int):
    return next(
        r for r in results["task2_partition_hierarchy"]["rows"]
        if r["config"] == config and r["rule"] == rule
    )


def _task3_row(results, config: str, rule: int, process: str):
    return next(
        r for r in results["task3_correlated_processes"]["rows"]
        if r["config"] == config and r["rule"] == rule and r["process"] == process
    )


def _task4_row(results, config: str, rule: int, process: str):
    return next(
        r for r in results["task4_placement"]["rows"]
        if r["config"] == config and r["rule"] == rule and r["process"] == process
    )


def _env(rule: int, w: int, h: int, N: int, kind: str) -> dict:
    if kind == "free":
        return base.free_environment(h)
    if kind == "fixed0":
        return base.fixed_boundary_environment(0, h)
    if kind == "ring":
        return base.ring_environment([rule] * N, list(range(w)), h, init_q_states=None)
    if kind == "ring_ext0":
        return base.ring_environment(
            [rule] * w + [0] * (N - w), list(range(w)), h, init_q_states=None
        )
    raise ValueError(kind)


def test_committed_results_manifest_hashes_and_verification(results, manifest):
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["seed"] == 20250510
    assert manifest["source_sha256"]["core.py"] == _sha256(LANE / "core.py")
    assert manifest["source_sha256"]["run_benchmark.py"] == _sha256(LANE / "run_benchmark.py")
    assert manifest.get("test_sha256") == _sha256(Path(__file__))
    assert results["metadata"]["seed"] == 20250510
    assert results["metadata"]["held_out_rules"] == [
        20, 38, 57, 58, 75, 77, 78, 87, 92, 102, 118, 147, 178, 184, 187, 235
    ]
    assert results["metadata"]["counts"] == {
        "task1_rows": 128, "task2_rows": 128,
        "task3_rows": 672, "task4_rows": 384,
    }
    v1 = results["verification"]["task1"]
    assert v1["rows"] == 128
    assert v1["response_baseline_mismatches"] == 0
    assert v1["quotient_structure_errors"] == 0
    assert v1["quotient_minimality_errors"] == 0
    assert v1["quotient_structure_checks"] > 1000
    assert v1["quotient_minimality_pairs"] > 1000
    assert v1["quotient_allowed_rollout_checks"] > 10000
    assert v1["rank_gap_rows"] > 0
    assert v1["affine_rank_exact_rows"] == 8
    v2 = results["verification"]["task2"]
    assert v2["rows"] == 128
    assert v2["composition_errors"] == 0
    assert v2["quotient_errors"] == 0
    assert v2["composition_checks"] > 500
    assert v2["quotient_minimality_pairs"] > 1000
    assert v2["quotient_allowed_rollout_checks"] > 5000
    v3 = results["verification"]["task3"]
    assert v3["rows"] == 672
    assert v3["rollout_errors"] == 0
    assert v3["minimality_errors"] == 0
    assert v3["transition_well_defined_errors"] == 0
    assert v3["alphabet_monotonicity_violations"] == 0
    assert v3["alphabet_response_matches_quotient_mismatches"] == 0
    assert v3["rollout_checks"] > 100000
    assert v3["minimality_pairs"] > 100000
    v4 = results["verification"]["task4"]
    assert v4["rows"] == 384
    assert v4["sensor_optimal_mask_errors"] == 0
    assert v4["actuator_bruteforce_errors"] == 0
    assert v4["actuator_bruteforce_mask_checks"] == 78
    assert v4["sensor_trajectories_checked"] > 10000


def test_anf_circuit_synthesis_and_expanded_horizon_circuit():
    # ANF terms for canonical small functions (input assignment index bits).
    assert r5._anf_terms(0b10, 1) == [1]              # x0
    assert r5._anf_terms(0b1000, 2) == [3]           # x0 & x1
    assert r5._anf_terms(0b0110, 2) == [1, 2]        # x0 xor x1
    assert r5._anf_terms(0b11, 1) == [0]             # constant 1
    assert r5._anf_terms(0b01, 1) == [0, 1]          # NOT x0 = 1 xor x0
    assert r5._anf_terms(0b00, 2) == []              # constant 0

    c_const1 = r5.compile_function_circuit(2, [0b1111])
    assert c_const1["gates"] == 0
    c_x0 = r5.compile_function_circuit(2, [0b1010, 0b1100])  # x0, x1
    assert c_x0["gates"] == 0
    c_and = r5.compile_function_circuit(2, [0b1000])
    assert c_and["gates"] == 1 and c_and["and_gates"] == 1 and c_and["xor_gates"] == 0
    c_xor = r5.compile_function_circuit(2, [0b0110])
    assert c_xor["gates"] == 1 and c_xor["and_gates"] == 0 and c_xor["xor_gates"] == 1
    c_not = r5.compile_function_circuit(1, [0b01])   # NOT x0 = 1 xor x0
    assert c_not["gates"] == 1 and c_not["xor_gates"] == 1
    # x0x1 xor x1x2: two monomial ANDs + one XOR.
    # x0&x1 truth assignments 3,7,11,15; x1&x2 6,7,14,15;
    # xor = {3,6,11,14}.
    mask = sum(1 << i for i in (3, 6, 11, 14))
    c_2mon = r5.compile_function_circuit(3, [mask])
    assert c_2mon["gates"] == 3
    assert c_2mon["and_gates"] == 2 and c_2mon["xor_gates"] == 1
    for c in (c_const1, c_x0, c_and, c_xor, c_not, c_2mon):
        width = c["width"]
        expected = (
            c["gates"] * (2 + 2 * width)
            + c["n_outputs"] * width
            + 2 * width
        )
        assert c["netlist_bits"] == expected

    # Rule program accounting: one distinct homogeneous rule costs 8 table bits.
    rp = r5.rule_program_costs([20, 20, 20])
    assert rp["distinct_rules"] == 1
    assert rp["rule_table_program_bits"] == 8
    assert rp["rule_circuit_gates"] > 0
    rp2 = r5.rule_program_costs([20, 0])
    assert rp2["distinct_rules"] == 2
    assert rp2["rule_table_program_bits"] == 16 + 2  # 2 cells * 1 mapping bit

    # Expanded horizon circuit covers exactly declared rows and uses the
    # declared netlist formula.
    env = _env(20, 3, 3, 4, "ring")
    c = r5.compile_expanded_horizon_circuit(
        20, 3, 3, env["B"], [0], False,
        env_state_bits=env["env_state_bits"],
        interface_bits=env["interface_table_bits"],
    )
    expected_rows = 1
    for bt in env["B"]:
        expected_rows *= len(bt)
    assert c["declared_rows"] == expected_rows == 8
    assert c["domain_rows"] == 1 << 9
    assert c["n_inputs"] == 9 and c["n_outputs"] == 6
    assert c["netlist_bits"] == (
        c["gates"] * (2 + 2 * c["width"]) + c["n_outputs"] * c["width"] + 2 * c["width"]
    )
    assert c["compile_ops"] > 0
    assert c["program_bits"] == c["netlist_bits"] + env["interface_table_bits"]


def test_affine_crossover_formula():
    # Even split: 20 + 2n vs 8 + 4n: tie at n=6, strict at n=7.
    cr = r5.affine_crossover(20, 2, 8, 4)
    assert cr["a_le_b_first_n"] == 6
    assert cr["a_lt_b_first_n"] == 7
    assert cr["b_lt_a_first_n"] == 1
    # Indivisible split: 53 + 4n vs 8 + 6n: 45/2 -> strict at n=23.
    cr = r5.affine_crossover(53, 4, 8, 6)
    assert cr["a_le_b_first_n"] == 23 and cr["a_lt_b_first_n"] == 23
    # Strict immediate win: 12 + 0n vs 10 + 4n at n=1.
    cr = r5.affine_crossover(12, 0, 10, 4)
    assert cr["a_le_b_first_n"] == 1 and cr["a_lt_b_first_n"] == 1
    # Equal state slope and larger program => never wins.
    cr = r5.affine_crossover(46, 2, 28, 2)
    assert cr["a_lt_b_first_n"] is None
    assert cr["relation_at_1"] == "gt"
    assert cr["relation_at_1000"] == "gt"
    # Equal state slope and smaller program => wins from 1.
    cr = r5.affine_crossover(12, 0, 32, 0)
    assert cr["a_lt_b_first_n"] == 1
    # Tie for all n if both program and state equal.
    cr = r5.affine_crossover(5, 3, 5, 3)
    assert cr["a_lt_b_first_n"] is None and cr["b_lt_a_first_n"] is None
    assert cr["relation_at_1"] == "eq" and cr["relation_at_1000"] == "eq"


def test_amortized_streaming_exact_heldout_examples(results):
    # Rule 20 at (3,3,4), zero init, final interior false, ring.
    row = _task1_row(results, "w3h3N4_zero_f0_ring", 20)
    assert row["class_counts"] == [1, 2, 2, 1]
    assert row["persistent_block_bits"] == 1
    assert row["persistent_memory_bits"] == 2
    assert row["transition_output_bits"] == 16
    assert row["all_layer_encoder_bits"] == 6
    assert row["interface_table_bits"] == 24
    assert row["full_description_bits"] == 48
    reps = row["representations"]
    assert (reps["shared_minimized_tables"]["program_bits"],
            reps["shared_minimized_tables"]["per_instance_bits"]) == (46, 2)
    assert (reps["per_instance_minimized_tables"]["program_bits"],
            reps["per_instance_minimized_tables"]["per_instance_bits"]) == (0, 48)
    assert (reps["full_state_on_the_fly"]["program_bits"],
            reps["full_state_on_the_fly"]["per_instance_bits"]) == (8, 4)
    assert (reps["full_state_reachable_table"]["program_bits"],
            reps["full_state_reachable_table"]["per_instance_bits"]) == (42, 4)
    assert (reps["full_state_circuit"]["program_bits"],
            reps["full_state_circuit"]["per_instance_bits"]) == (62, 4)
    assert (reps["shared_uncontextual_tables"]["program_bits"],
            reps["shared_uncontextual_tables"]["per_instance_bits"]) == (28, 2)
    c = row["comparisons"]
    assert c["shared_vs_per_instance_tables"]["a_lt_b_first_n"] == 2
    assert c["shared_vs_per_instance_tables"]["relation_at_1"] == "eq"
    assert c["shared_ctx_vs_uncontextual_tables"]["a_lt_b_first_n"] is None
    assert c["shared_ctx_vs_uncontextual_tables"]["relation_at_1000"] == "gt"
    assert c["shared_ctx_vs_full_on_the_fly"]["a_le_b_first_n"] == 19
    assert c["shared_ctx_vs_full_on_the_fly"]["a_lt_b_first_n"] == 20
    assert c["shared_ctx_vs_full_reachable_table"]["a_le_b_first_n"] == 2
    assert c["shared_ctx_vs_full_reachable_table"]["a_lt_b_first_n"] == 3
    assert c["shared_ctx_vs_full_circuit"]["a_lt_b_first_n"] == 1
    assert c["shared_ctx_vs_raw_response_table"]["a_lt_b_first_n"] == 1
    assert c["shared_ctx_vs_expanded_horizon_circuit"]["a_lt_b_first_n"] == 1
    # Rule 57 has 2 persistent bits, full state needs 4: strict crossover 51.
    row57 = _task1_row(results, "w3h3N4_zero_f0_ring", 57)
    assert row57["class_counts"] == [1, 2, 4, 1]
    assert row57["persistent_block_bits"] == 2
    assert row57["comparisons"]["shared_ctx_vs_full_on_the_fly"]["a_le_b_first_n"] == 50
    assert row57["comparisons"]["shared_ctx_vs_full_on_the_fly"]["a_lt_b_first_n"] == 51
    assert row57["comparisons"]["shared_ctx_vs_raw_response_table"]["a_lt_b_first_n"] == 1

    # ring_ext0 rule 77: context beats uncontextual in both program and state.
    row77 = _task1_row(results, "w3h3N5_zero_f1_ring_ext0", 77)
    assert row77["persistent_block_bits"] == 2
    assert row77["representations"]["shared_minimized_tables"]["program_bits"] == 130
    assert row77["representations"]["shared_uncontextual_tables"]["program_bits"] == 235
    assert row77["comparisons"]["shared_ctx_vs_uncontextual_tables"]["relation_at_1"] == "lt"
    assert row77["comparisons"]["shared_ctx_vs_full_on_the_fly"]["a_le_b_first_n"] == 109
    assert row77["comparisons"]["shared_ctx_vs_full_on_the_fly"]["a_lt_b_first_n"] == 110
    assert row77["comparisons"]["shared_ctx_vs_raw_response_table"]["a_le_b_first_n"] == 42
    assert row77["comparisons"]["shared_ctx_vs_raw_response_table"]["a_lt_b_first_n"] == 43

    # Fixed-zero degenerate task: p=0, minimized wins full state from n=1.
    row20f = _task1_row(results, "w4h3N6_zero_f1_fixed0", 20)
    assert row20f["class_counts"] == [1, 1, 1, 1]
    assert row20f["persistent_block_bits"] == 0
    assert row20f["comparisons"]["shared_ctx_vs_full_on_the_fly"]["a_lt_b_first_n"] == 1
    assert row20f["comparisons"]["shared_ctx_vs_raw_response_table"]["a_lt_b_first_n"] == 1

    # Negative regime: all-initial-state ring has p=w, so full state wins all n.
    row20a = _task1_row(results, "w3h3N5_all_f1_ring", 20)
    assert row20a["persistent_block_bits"] == 3
    assert row20a["comparisons"]["shared_ctx_vs_full_on_the_fly"]["a_lt_b_first_n"] is None
    assert row20a["comparisons"]["shared_ctx_vs_full_on_the_fly"]["relation_at_1000"] == "gt"
    # Nonlinear rank strict gap vs affine equality.
    assert row20a["rank_bits"] == 7 and row20a["persistent_block_bits"] == 3
    row102 = _task1_row(results, "w3h3N5_all_f1_ring", 102)
    assert row102["affine_rule"] is True
    assert row102["rank_bits"] == row102["persistent_block_bits"] == 3
    # Circuit storage bits beat the minimized table program in this affine row.
    assert row102["representations"]["shared_minimized_circuit"]["program_bits"] == 315
    assert row102["representations"]["shared_minimized_tables"]["program_bits"] == 508
    # No row has observability-rank proxy state below persistent bits.
    assert all(
        r["rank_bits"] >= r["persistent_block_bits"]
        for r in results["task1_amortized_streaming"]["rows"]
    )
    # Aggregate exact threshold counts.
    agg = results["task1_amortized_streaming"]["aggregate"]["comparisons"]
    assert agg["shared_vs_per_instance_tables"]["n_star_histogram"] == {"2": 128}
    assert agg["shared_ctx_vs_full_on_the_fly"]["finite_crossover_rows"] == 73
    assert agg["shared_ctx_vs_full_on_the_fly"]["no_finite_crossover_rows"] == 55
    assert agg["shared_ctx_vs_uncontextual_tables"]["n_star_histogram"] == {
        "1": 53, "32": 1, "9": 2, "None": 72
    }


def test_recomputed_heldout_streaming_row_matches_committed(results):
    rule, w, h, N = 20, 3, 3, 4
    env = _env(rule, w, h, N, "ring")
    init = [0]
    q = base.build_quotient(rule, w, h, env["B"], init, False)
    r = c4.response_function_analysis(rule, w, h, env["B"], init, False)
    assert c4.compare_response_to_quotient(r, q)["matches"]
    bundle = r5.build_task_representations(
        q, r, env, [rule], charge_interface=True,
        include_expanded_horizon=True,
    )
    free = r5.build_free_reference_representations(
        rule, w, h, init, False, env["env_state_bits"]
    )
    reps = dict(bundle["representations"])
    reps.update(free["representations"])
    row = _task1_row(results, "w3h3N4_zero_f0_ring", 20)
    for name, rep in reps.items():
        assert rep["program_bits"] == row["representations"][name]["program_bits"], name
        assert rep["per_instance_bits"] == row["representations"][name]["per_instance_bits"], name


def test_partition_hierarchy_examples_and_composition(results):
    res20 = r5.ring_partition_analysis(20, 2, 2, 4, "zero", False)
    assert res20["composition_ok"] and not res20["verify_errors"]
    assert res20["k"] == 2 and res20["unique_block_count"] == 1
    assert res20["sum_block_states"] == 2
    assert res20["dag_program_bits"] == 20
    assert res20["expanded_tree_program_bits"] == 40
    assert res20["dag_program_savings_bits"] == 20
    reps = res20["representations"]
    assert (reps["partition_shared_block_tables"]["program_bits"],
            reps["partition_shared_block_tables"]["per_instance_bits"]) == (20, 2)
    assert (reps["partition_shared_with_interface"]["program_bits"],
            reps["partition_shared_with_interface"]["per_instance_bits"]) == (68, 2)
    assert (reps["full_ring_on_the_fly"]["program_bits"],
            reps["full_ring_on_the_fly"]["per_instance_bits"]) == (8, 4)
    cr = r5.compare_representations(
        reps, "partition_shared_block_tables", "full_ring_on_the_fly"
    )
    assert cr["a_le_b_first_n"] == 6 and cr["a_lt_b_first_n"] == 7
    cr_if = r5.compare_representations(
        reps, "partition_shared_with_interface", "full_ring_on_the_fly"
    )
    assert cr_if["a_le_b_first_n"] == 30 and cr_if["a_lt_b_first_n"] == 31

    # Rule 87 collapses to zero block state bits; sharing pays from n=2
    # against expanded per-block tables and ties full ring at n=1.
    res87 = r5.ring_partition_analysis(87, 2, 2, 4, "zero", False)
    assert res87["sum_block_states"] == 0
    assert res87["dag_program_bits"] == 12
    cr87 = r5.compare_representations(
        res87["representations"], "partition_shared_block_tables", "full_ring_on_the_fly"
    )
    assert cr87["relation_at_1"] == "eq" and cr87["a_lt_b_first_n"] == 2
    cr_if87 = r5.compare_representations(
        res87["representations"], "partition_shared_with_interface", "full_ring_on_the_fly"
    )
    assert cr_if87["a_le_b_first_n"] == 13 and cr_if87["a_lt_b_first_n"] == 14
    cr_exp = r5.compare_representations(
        res87["representations"], "partition_shared_block_tables", "partition_expanded_per_block_tables"
    )
    assert cr_exp["relation_at_1"] == "gt" and cr_exp["a_le_b_first_n"] == 2

    # k=3 hierarchy: N=6,w=2 rule20 has exact DAG ratio 3.
    res20k3 = r5.ring_partition_analysis(20, 2, 2, 6, "zero", False)
    assert res20k3["k"] == 3 and res20k3["sum_block_states"] == 3
    assert res20k3["dag_program_bits"] == 20
    assert res20k3["expanded_tree_program_bits"] == 60
    cr = r5.compare_representations(
        res20k3["representations"], "partition_shared_block_tables", "full_ring_on_the_fly"
    )
    assert cr["a_le_b_first_n"] == 4 and cr["a_lt_b_first_n"] == 5

    # Held-out h=3 final interior: rule 187, P53,s4 vs full P8,s6 -> strict 23;
    # with interface P177,s4 -> strict 85; expanded per-block P0,s94 -> strict 1.
    res187 = r5.ring_partition_analysis(187, 3, 3, 6, "zero", True)
    assert res187["composition_ok"]
    assert res187["sum_block_states"] == 4
    cr = r5.compare_representations(
        res187["representations"], "partition_shared_block_tables", "full_ring_on_the_fly"
    )
    assert cr["a_lt_b_first_n"] == 23
    cr = r5.compare_representations(
        res187["representations"], "partition_shared_with_interface", "full_ring_on_the_fly"
    )
    assert cr["a_lt_b_first_n"] == 85
    cr = r5.compare_representations(
        res187["representations"], "partition_shared_block_tables", "partition_expanded_per_block_tables"
    )
    assert cr["a_lt_b_first_n"] == 1

    # Committed verification and aggregate invariants.
    v2 = results["verification"]["task2"]
    assert v2["composition_errors"] == 0 and v2["quotient_errors"] == 0
    assert all(r["composition_ok"] for r in results["task2_partition_hierarchy"]["rows"])
    assert all(r["unique_block_count"] == 1 for r in results["task2_partition_hierarchy"]["rows"])
    assert all(r["dag_program_savings_bits"] > 0 for r in results["task2_partition_hierarchy"]["rows"])
    agg2 = results["task2_partition_hierarchy"]["aggregate"]["comparisons"]
    assert agg2["shared_partition_vs_full_ring_on_the_fly"]["finite_crossover_rows"] == 76
    assert agg2["shared_partition_with_interface_vs_full_ring_on_the_fly"]["min_finite_n_star"] == 14
    assert agg2["full_ring_circuit_vs_full_ring_table"]["relation_at_1"] == {"eq": 0, "gt": 128, "lt": 0}
    assert results["task2_partition_hierarchy"]["aggregate"]["dag_program_savings_positive_rows"] == 128
    assert results["task2_partition_hierarchy"]["aggregate"]["dag_program_savings_total_bits"] == 7371


def test_correlated_boundary_processes_exact_witnesses(results):
    p_const = r5.process_const03()
    p_alt = r5.process_alt03()
    p_alpha = r5.process_alphabet03()
    p_caid = r5.process_ca_identity()
    p_cacomp = r5.process_ca_complement()
    # Same per-time alphabets; different trace languages; same Q/Q0/env bits.
    for p in (p_const, p_alt, p_alpha):
        assert p["Q"] == 2 and p["Q0"] == (0, 1)
        assert p["outputs"] == (0, 3) and p["env_state_bits"] == 1
        assert r5.process_alphabet_projection(p, 3) == [(0, 3), (0, 3), (0, 3)]
    assert sorted({w for q0 in p_const["Q0"] for w in r5.words_from_state(p_const, q0, 3)}) == [
        (0, 0, 0), (3, 3, 3)
    ]
    assert sorted({w for q0 in p_alt["Q0"] for w in r5.words_from_state(p_alt, q0, 3)}) == [
        (0, 3, 0), (3, 0, 3)
    ]
    assert sorted({w for q0 in p_alpha["Q0"] for w in r5.words_from_state(p_alpha, q0, 3)}) == sorted(
        list(__import__("itertools").product((0, 3), repeat=3))
    )
    for p in (p_caid, p_cacomp):
        assert p["Q"] == 4 and p["Q0"] == (0, 3)
        assert p["env_state_bits"] == 2
        assert r5.process_alphabet_projection(p, 3) == [(0, 3), (0, 3), (0, 3)]
    assert sorted({w for q0 in p_caid["Q0"] for w in r5.words_from_state(p_caid, q0, 3)}) == [
        (0, 0, 0), (3, 3, 3)
    ]
    assert sorted({w for q0 in p_cacomp["Q0"] for w in r5.words_from_state(p_cacomp, q0, 3)}) == [
        (0, 3, 0), (3, 0, 3)
    ]

    # Known initial state memory substitution: rule 20 at (3,3) zero init.
    res = r5.process_response_analysis(20, 3, 3, p_const, [0], False, verify=True)
    assert res["persistent_block_bits"] == 0
    assert res["full_description_bits"] == 23
    assert res["program_full_bits"] == 22
    assert res["verification"]["rollout_errors"] == []
    assert res["verification"]["minimality_errors"] == []
    alpha = r5.alphabet_product_task(
        20, 3, 3, [(0, 3)] * 3, [0], False,
        env_state_bits=1, interface_bits=p_const["interface_bits"],
    )
    assert alpha["persistent_block_bits"] == 1
    assert alpha["full_description_bits"] == 34
    assert alpha["program_full_bits"] == 32
    cr = r5.affine_crossover(22, 1, 32, 2)
    assert cr["a_lt_b_first_n"] == 1

    # Held-out rule 57 at w=4,h=2 init all final false: predictability lowers
    # block bits 4 -> 3 but process tables are larger, so shared storage has
    # an exact crossover n=25 (tie n=24) against matched alphabet tables.
    row = _task3_row(results, "w4h2_initall_f0", 57, "const03")
    assert row["persistent_block_bits"] == 3
    assert row["persistent_memory_bits"] == 4
    assert row["program_full_bits"] == 234
    assert row["alphabet_product"]["persistent_block_bits"] == 4
    assert row["alphabet_product"]["program_full_bits"] == 210
    assert row["deltas_vs_matched_alphabet"]["block_bits"] == 1
    assert row["process_vs_matched_alphabet"]["a_le_b_first_n"] == 24
    assert row["process_vs_matched_alphabet"]["a_lt_b_first_n"] == 25
    assert row["process_total_minus_zero_env_alphabet_blocks"] == 0  # env bit offsets saving vs zero-state alphabet
    assert row["process_vs_per_instance"]["a_lt_b_first_n"] == 2

    # Same per-time alphabet, different deterministic trace: rule 57 at w=4,h=3
    # init all final false changes full description 455 vs 491 with block bits equal.
    r_const = _task3_row(results, "w4h3_initall_f0", 57, "const03")
    r_alt = _task3_row(results, "w4h3_initall_f0", 57, "alt03")
    assert r_const["persistent_block_bits"] == r_alt["persistent_block_bits"] == 4
    assert r_const["full_description_bits"] == 455
    assert r_alt["full_description_bits"] == 491

    # Exhaustive witness search counts from committed results.
    searches = {
        (s["w"], s["h"], s["init"]): s
        for s in results["task3_correlated_processes"]["exhaustive_witness_search"]["searches"]
    }
    s3 = searches[(3, 3, "zero")]
    assert s3["block_lt_matched_alphabet_rows"] == {
        "alphabet03": 0, "alt03": 216, "ca_complement": 216,
        "ca_identity": 216, "const03": 216,
    }
    s4 = searches[(4, 3, "all")]
    assert s4["const_vs_alt_differ_rows"] == 12
    assert s4["ca_identity_vs_complement_differ_rows"] == 12
    assert s4["block_lt_matched_alphabet_rows"] == {
        "alphabet03": 4, "alt03": 12, "ca_complement": 12,
        "ca_identity": 16, "const03": 16,
    }
    # Recompute the minimal width-4 witness rows: rule 2 const3<4; rule10 alt3<const4.
    r2_const = r5.process_response_analysis(
        2, 4, 3, p_const, list(range(16)), False, verify=False
    )
    r2_alpha = r5.alphabet_product_task(2, 4, 3, [(0, 3)] * 3, list(range(16)), False)
    assert r2_const["persistent_block_bits"] == 3
    assert r2_alpha["persistent_block_bits"] == 4
    r10_const = r5.process_response_analysis(
        10, 4, 3, p_const, list(range(16)), False, verify=False
    )
    r10_alt = r5.process_response_analysis(
        10, 4, 3, p_alt, list(range(16)), False, verify=False
    )
    assert r10_const["persistent_block_bits"] == 4
    assert r10_alt["persistent_block_bits"] == 3

    # Rank baseline: never below persistent bits; strict gaps on nonlinear rows;
    # affine rule 102 process classes have exact GF(2) rank matches.
    agg = results["task3_correlated_processes"]["aggregate"]
    assert agg["gf2_rank_less_than_persistent_rows"] == 0
    assert agg["gf2_rank_strict_gap_rows"] == 300
    assert all(
        r["gf2_rank_matches_class_counts"]
        for r in results["task3_correlated_processes"]["rows"]
        if r["rule"] == 102 and r["process"] == "const03"
    )
    # Monotonicity: all committed rows have zero violations and process block
    # bits never exceed matched alphabet product bits.
    assert all(
        r["alphabet_product"]["monotonicity_violations"] == 0
        for r in results["task3_correlated_processes"]["rows"]
    )
    assert all(
        r["persistent_block_bits"] <= r["alphabet_product"]["persistent_block_bits"]
        for r in results["task3_correlated_processes"]["rows"]
    )
    assert agg["matched_alphabet_persistent_memory_savings"]["const03"]["max"] == 3
    assert agg["matched_alphabet_persistent_memory_savings"]["const03"]["positive_rows"] == 33
    assert agg["process_total_vs_zero_env_alphabet_blocks"]["const03"] == {
        "lt": 17, "eq": 16, "gt": 63
    }


def test_placement_correlated_witnesses_and_accounting(results):
    p_const = r5.process_const03()
    p_alt = r5.process_alt03()
    p_alpha = r5.process_alphabet03()
    p_caid = r5.process_ca_identity()
    p_cacomp = r5.process_ca_complement()
    # Rule 57 at w=3,h=3: sensor min 2 (const/alt) vs 3 (alphabet branch);
    # actuator min 1 under alt vs 2 under const/alphabet; plan bits 48 vs 384.
    words_const = sorted({
        w for q0 in p_const["Q0"] for w in r5.words_from_state(p_const, q0, 3)
    })
    words_alt = sorted({w for q0 in p_alt["Q0"] for w in r5.words_from_state(p_alt, q0, 3)})
    words_alpha = sorted({w for q0 in p_alpha["Q0"] for w in r5.words_from_state(p_alpha, q0, 3)})
    init = list(range(1 << 3))
    for words, expected_sensor, expected_mask in [
        (words_const, 2, 3), (words_alt, 2, 3), (words_alpha, 3, 7)
    ]:
        tr = r5.allowed_trajectories(57, 3, 3, words, init)
        ss = r5.sensor_search_exact(tr, 3, 3)
        assert ss["exact_min_sensor_count"] == expected_sensor
        assert expected_mask in ss["optimal_masks"]
        assert r5.sensor_metrics(tr, expected_mask, 3, 3)["identifies"]
        acc = r5.sensor_plan_accounting(ss, tr, 3, 3, expected_mask,
                                        interface_bits=10)
        if words is words_const:
            assert acc["decoder_table_bits"] == 48
        if words is words_alpha:
            assert acc["decoder_table_bits"] == 192
    for words, expected_count in [(words_const, 2), (words_alt, 1), (words_alpha, 2)]:
        aseg = r5.general_actuator_search(57, 3, 3, words, init)
        assert aseg["exact_min_actuator_count"] == expected_count
        mask = aseg["optimal_masks"][0]
        acc = r5.actuator_plan_accounting_general(
            aseg, 3, 3, mask, words, init, env_state_bits=1, interface_bits=10
        )
        if words is words_const:
            assert acc["plan_table_bits"] == 96
        if words is words_alt:
            assert acc["plan_table_bits"] == 48
        if words is words_alpha:
            assert acc["plan_table_bits"] == 384
    # Brute-force check the 1-actuator alternation mask on rule 57.
    aseg_alt = r5.general_actuator_search(57, 3, 3, words_alt, init)
    mask_alt = aseg_alt["optimal_masks"][0]
    bf = r5.verify_general_actuator_bruteforce(57, 3, 3, words_alt, init, mask_alt)
    assert bf["ok"] and bf["pairs_checked"] == 16

    # Reversal witness: rule 178 at w=3,h=3 needs 1 under const/CA identity
    # but 2 under alt/CA complement.
    row_const = _task4_row(results, "w3h3_initall", 178, "const03")
    row_alt = _task4_row(results, "w3h3_initall", 178, "alt03")
    row_caid = _task4_row(results, "w3h3_initall", 178, "ca_identity")
    row_cacomp = _task4_row(results, "w3h3_initall", 178, "ca_complement")
    assert row_const["actuator_min_count"] == 1
    assert row_alt["actuator_min_count"] == 2
    assert row_caid["actuator_min_count"] == 1
    assert row_cacomp["actuator_min_count"] == 2

    # Rule 57 sensor witness at w=4,h=2: alt/CA complement 3 sensors vs const 4.
    r_c = _task4_row(results, "w4h2_initall", 57, "const03")
    r_a = _task4_row(results, "w4h2_initall", 57, "alt03")
    r_cc = _task4_row(results, "w4h2_initall", 57, "ca_complement")
    assert r_c["sensor_min_count"] == 4
    assert r_a["sensor_min_count"] == 3
    assert r_cc["sensor_min_count"] == 3
    assert r_c["sensor_chosen_mask"] == 15 and r_a["sensor_chosen_mask"] == 11

    # Committed aggregate monotonicity/gains: correlated processes never need
    # more sensors or actuators than alphabet branching on these rows.
    agg = results["task4_placement"]["aggregate"]
    assert agg["sensor_witness_count"] == 3
    assert agg["actuator_witness_count"] == 13
    assert agg["sensor_min_lt_full_observation_rows"] == 121
    assert agg["actuator_min_lt_full_actuation_rows"] == 372
    for pname, counts in agg["sensor_vs_alphabet03"].items():
        assert counts["gt"] == 0, pname
    for pname, counts in agg["actuator_vs_alphabet03"].items():
        assert counts["gt"] == 0, pname
    assert agg["sensor_vs_alphabet03"]["alt03"] == {"lt": 3, "eq": 61, "gt": 0}
    assert agg["actuator_vs_alphabet03"]["alt03"] == {"lt": 10, "eq": 54, "gt": 0}
    assert agg["actuator_vs_alphabet03"]["const03"] == {"lt": 4, "eq": 60, "gt": 0}
    # Plan sharing thresholds: same plan shared vs per-instance strict n=2;
    # predictable process shared plan beats alphabet per-instance plan at n=1.
    for pname in ("const03", "alt03", "ca_identity", "ca_complement"):
        assert agg["shared_vs_per_instance_plan_first_strict_n"][pname]["sensor"] == {"2": 64}
        assert agg["shared_vs_per_instance_plan_first_strict_n"][pname]["actuator"] == {"2": 64}
        assert agg["plan_shared_vs_alpha_per_instance"][pname]["n_star_histogram"] == {"1": 64}
    assert results["verification"]["task4"]["actuator_bruteforce_errors"] == 0


def test_compiled_program_and_expanded_circuit_summary(results):
    t5 = results["task5_compiled_programs"]
    assert t5["streaming_rows"] == 128
    assert t5["minimized_circuit_netlist_bits_vs_minimized_table_program_bits"] == {"gt": 126, "lt": 2}
    assert t5["expanded_horizon_circuit_vs_minimized_table_program_bits"] == {"gt": 64}
    assert t5["shared_circuit_vs_per_instance_circuit_first_strict_n"] == {"2": 128}
    assert t5["hierarchical_partition_rows"] == 128
    assert t5["dag_program_savings_positive_rows"] == 128
    assert t5["dag_program_savings_bits_total"] == 7371
    assert t5["hierarchical_dag_vs_expanded_tree_program_ratio"]["min_expanded_over_dag"] == 2.0
    assert t5["hierarchical_dag_vs_expanded_tree_program_ratio"]["max_expanded_over_dag"] == 3.0
    assert t5["minimized_circuit_gate_counts"]["min"] == 0
    assert t5["minimized_circuit_gate_counts"]["max"] == 261
    assert t5["minimized_circuit_gate_counts"]["sum"] == 6660
    assert t5["circuit_compile_ops_total"] == 97418
    assert t5["runtime_gate_eval_worst_case_min_max"] == [0, 93]
    assert t5["runtime_gate_evals_vs_full_state_cell_evals"] == {"eq": 3, "gt": 112, "lt": 13}
    # The two circuit-storage wins are the affine rule 102 all-init rows.
    row = _task1_row(results, "w3h3N5_all_f1_ring", 102)
    assert row["representations"]["shared_minimized_circuit"]["program_bits"] == 315
    assert row["representations"]["shared_minimized_circuit"]["per_instance_bits"] == 5
    assert row["representations"]["shared_minimized_circuit_runtime"]["program_bits"] == 254
    # Expanded horizon circuit on rule 20 (3,3,4) zero final false.
    row20 = _task1_row(results, "w3h3N4_zero_f0_ring", 20)
    assert row20["expanded_horizon_circuit"]["gates"] == 766
    assert row20["expanded_horizon_circuit"]["program_bits"] == 16956
    assert row20["comparisons"]["shared_ctx_vs_expanded_horizon_circuit"]["a_lt_b_first_n"] == 1
    # Uncontextual sharing comparison summary is present and exact.
    agg1 = results["task1_amortized_streaming"]["aggregate"]["comparisons"]
    assert agg1["shared_ctx_vs_uncontextual_tables"]["relation_at_1"] == {"eq": 32, "gt": 43, "lt": 53}
    assert agg1["shared_ctx_vs_uncontextual_tables"]["relation_at_1000"] == {"eq": 32, "gt": 40, "lt": 56}
    assert agg1["shared_ctx_vs_shared_circuit_storage"]["relation_at_1"] == {"eq": 0, "gt": 2, "lt": 126}
    assert agg1["shared_ctx_vs_raw_response_table"]["relation_at_1"] == {"eq": 0, "gt": 26, "lt": 102}


def test_notes_claims_and_no_placeholder_files():
    assert NOTES_PATH.exists() and NOTES_PATH.stat().st_size > 1000
    assert CLAIMS_PATH.exists()
    lines = [ln for ln in CLAIMS_PATH.read_text().splitlines() if ln.strip()]
    assert len(lines) >= 5
    header = lines[0].split("\t")
    for col in ("id", "claim", "status", "evidence", "source", "assumptions", "strongest_objection", "owner", "round"):
        assert col in header
    valid_status = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for ln in lines[1:]:
        parts = ln.split("\t")
        assert len(parts) == len(header), ln
        rec = dict(zip(header, parts))
        assert rec["status"] in valid_status, rec["status"]
        assert rec["id"].startswith("L10R5-")
