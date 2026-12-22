"""Tests for Round-5 lane 5: hierarchical/grammar-compressed transducers."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round5_hierarchy_theory import checks as c
from experiments.round5_hierarchy_theory import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round5_hierarchy_theory"


def test_parity_cascade_theorem_and_exponential_separation():
    pc = ex.parity_cascade_examples(8)
    assert pc["all_minimal_equal_2_pow_k"] is True
    assert pc["all_errors_zero"] is True
    rows = {r["k"]: r for r in pc["rows"]}
    for k in range(1, 9):
        r = rows[k]
        assert r["raw_states"] == 2 ** k
        assert r["reachable_states"] == 2 ** k
        assert r["minimal_states"] == 2 ** k
        assert r["state_bits_runtime"] == k
        assert r["flat_table_entries"] == 2 ** (k + 1)
        assert r["unfolded_atom_leaves"] == k
        assert r["hier_atom_evals_per_symbol"] == k
        assert r["flat_lookup_per_symbol"] == 1
    r8 = rows[8]
    assert r8["repeat_program_nodes"] == 2
    assert r8["repeat_program_bits"] == 30
    assert r8["slp_program_nodes"] == 4
    assert r8["slp_program_bits"] == 43
    assert r8["flat_table_bits"] == 4629
    assert rows[1]["repeat_program_bits"] > rows[1]["flat_table_bits"]
    # GF(2) full-rank certificate for all checked k.
    rk = ex.parity_linear_rank_check(16)
    assert rk["full_rank_for_all_k"] is True
    assert all(r["controllability_rank"] == r["k"] for r in rk["rows"])
    assert all(r["observability_rank"] == r["k"] for r in rk["rows"])


def test_parity_circuit_and_shared_atom_update():
    p = ex.parity_circuit_examples(12)
    assert p["all_correct"] is True
    assert p["first_n_where_program_bits_less_than_flat"] == 8
    rows = {r["n"]: r for r in p["rows"]}
    assert rows[1]["program_bits"] > rows[1]["flat_table_bits"]
    assert rows[7]["program_bits"] > rows[7]["flat_table_bits"]
    assert rows[8]["program_bits"] < rows[8]["flat_table_bits"]
    assert rows[8]["program_bits"] == 204
    assert rows[8]["flat_table_bits"] == 264
    assert rows[8]["unfolded_tree_nodes"] == 43
    assert rows[12]["program_nodes"] == 18
    assert rows[12]["program_bits"] == 299
    assert rows[12]["flat_table_bits"] == 4104
    # All-input CSE work is much larger than flat table entries.
    assert rows[10]["all_inputs_cse_work"] == 36874
    assert rows[10]["flat_table_entries"] == 1024
    up = ex.parity_update_example(8)
    assert up["altered_dag_nodes"] == 1
    assert up["unfolded_atom_occurrences_of_patched_child"] == 7
    assert up["changed_flat_table_entries"] == 128
    assert up["program_nodes_before"] == up["program_nodes_after"] == 14
    assert up["program_bits_before"] == up["program_bits_after"] == 204
    assert up["all_patched_outputs_zero"] is True


def test_shared_input_cse_only_for_stateless():
    cse = ex.shared_input_cse_example()
    assert cse["outputs_equal"] is True
    assert cse["dag_nodes"] == 2
    assert cse["unfolded_tree_nodes"] == 3
    assert cse["cse_unique_node_input_evals"] == 2
    assert cse["unfolded_node_visits"] == 3
    # CSE is rejected for a stateful program.
    rep = ex.parity_cascade_program(2)
    from experiments.round5_hierarchy_theory.core import eval_word_dag_cse

    try:
        eval_word_dag_cse(rep, ((0,),))
    except ValueError:
        pass
    else:
        raise AssertionError("stateless DAG CSE must reject stateful programs")


def test_ca_layer_time_cone_and_rule90_shortcut():
    ca = ex.ca_examples()
    assert ca["cone_bruteforce_failures"] == 0
    assert ca["cone_bruteforce_checks"] == 992
    layers = {r["width"]: r for r in ca["layer_rows"]}
    assert layers[3]["local_wins_vs_flat"] is False
    assert layers[4]["local_wins_vs_flat"] is False
    assert layers[5]["local_wins_vs_flat"] is True
    assert layers[5]["layer_bits"] == 164
    assert layers[5]["flat_one_step_table_bits"] == 169
    assert layers[10]["layer_nodes"] == 20
    assert layers[10]["layer_bits"] == 384
    assert layers[10]["flat_one_step_table_bits"] == 10251
    assert all(r["table_wiring_exceeds_flat"] for r in ca["layer_rows"])
    times = {(r["width"], r["t"]): r for r in ca["time_rows"]}
    assert all(r["correct"] for r in ca["time_rows"])
    assert times[(5, 1)]["repeat_bits"] == 164
    assert times[(5, 2)]["repeat_bits"] == 173
    assert times[(5, 2)]["flat_t_step_table_bits"] == 169
    assert times[(5, 2)]["repeat_bits_exceed_flat"] is True
    assert times[(5, 16)]["repeat_bits"] == 176
    assert times[(5, 16)]["unrolled_circuit_gate_count"] == 80
    assert times[(6, 16)]["repeat_bits"] == 206
    assert times[(6, 16)]["flat_t_step_table_bits"] == 393
    assert times[(6, 16)]["repeat_bits_exceed_flat"] is False
    queries = {(r["width"], r["t"]): r for r in ca["query_rows"]}
    assert queries[(6, 8)]["cone_gate_evals_one_cell"] == 39
    assert queries[(6, 8)]["full_row_layer_gate_evals"] == 48
    assert queries[(6, 8)]["break_even_single_cell_queries_vs_table"] == 22
    assert queries[(6, 8)]["break_even_full_row_queries_vs_table"] == 18
    assert queries[(5, 2)]["break_even_single_cell_queries_vs_table"] == 64
    assert queries[(5, 1)]["break_even_single_cell_queries_vs_table"] is None
    assert ex.rule90_linear_shortcut_note()["failures"] == 0


def test_wiring_table_and_parameter_bank_erasure():
    w = ex.wiring_table_interface_example()
    assert w["any_table_wiring_loses_vs_flat"] is True
    rows = {r["width"]: r for r in w["rows"]}
    assert rows[4]["table_wiring_program_bits"] == 290
    assert rows[4]["flat_layer_table_bits"] == 73
    assert rows[4]["local_wiring_program_bits"] == 124
    assert all(r["table_loses_vs_flat"] for r in w["rows"])
    pb = ex.parameter_bank_example(k=8, n_max=160)
    assert pb["template_bits"] == 13
    assert pb["flat_instance_bits"] == 15
    assert pb["first_distinct_loss_n_ge_2"] == 2
    assert pb["last_distinct_win_n"] == 64
    assert pb["shared_distinct_loss_n_count"] == 97
    assert pb["pairwise_inequivalent_pairs_checked"] == 28
    rows2 = {r["n"]: r for r in pb["rows"]}
    assert rows2[2]["shared_distinct_total_bits"] == 31
    assert rows2[2]["flat_total_bits"] == 30
    assert rows2[64]["shared_distinct_total_bits"] == 909
    assert rows2[64]["flat_total_bits"] == 960
    assert rows2[128]["shared_distinct_total_bits"] == 1933
    assert rows2[128]["flat_total_bits"] == 1920
    assert rows2[160]["shared_identical_total_bits"] == 21
    assert rows2[160]["shared_identical_saves_bits"] == 2379


def test_feedback_fixture_and_exposed_parameter():
    fb = ex.feedback_example()
    assert fb["all_errors_zero"] is True
    assert fb["program_bits_unchanged_by_d0"] is True
    assert fb["behavior_changes_with_d0"] is True
    for r in fb["rows"]:
        assert r["raw_states"] == 4
        assert r["reachable_states"] == 4
        assert r["minimal_states"] == 4
        assert r["program_nodes"] == 2
        assert r["program_bits"] == 48
        assert r["flat_table_bits"] == 33
        assert r["exposed_parameter_bits"] == 1
    assert fb["rows"][0]["sample_outputs"] != fb["rows"][1]["sample_outputs"]


def test_slp_doubling_bound_and_state_growth():
    slp = ex.slp_doubling_family(6)
    assert slp["all_tight"] is True
    rows = {r["series_nodes_m"]: r for r in slp["rows"]}
    assert rows[6]["dag_nodes"] == 7
    assert rows[6]["copies_k"] == 64
    assert rows[6]["unfolded_tree_nodes"] == 127
    assert rows[6]["bound_2_pow_m_minus_1"] == 127
    assert rows[6]["raw_states"] == 2 ** 64
    assert rows[6]["raw_state_log2"] == 64


def test_bounded_enumeration_and_closure_checks():
    enum = c.dag_bounds_enumeration(max_size=4, cap_size4=800)
    assert enum["checked_terms"] == 1525
    assert enum["failures_count"] == 0
    assert enum["by_size_checked"] == {"1": 4, "2": 56, "3": 665, "4": 800}
    assert enum["truncation"][4] == {"eligible": 7988, "kept": 800}
    assert enum["total_program_nodes"] == 5292
    assert enum["total_unfolded_tree_nodes"] == 5981
    assert enum["total_atom_leaves"] == 2071
    assert enum["exhaustive_sizes"] == ["1", "2", "3"]
    assert enum["capped_size"] == "4"
    cb = c.closure_battery()
    assert cb["checked_cases"] == 7
    assert cb["errors_total"] == 0
    ft = c.feedback_total_check()
    assert ft["failures"] == 0
    assert ft["wrapper_raw_states"] == 4
    cone = c.ca_cone_bounded_checks()
    assert cone["checks"] == 744
    assert cone["failures"] == 0


def test_committed_results_and_claims_are_consistent():
    results_path = LANE / "data" / "results.json"
    assert results_path.exists()
    results = json.loads(results_path.read_text())
    assert results["parity_cascade"]["rows"][7]["flat_table_bits"] == 4629
    assert results["parity_circuit"]["first_n_where_program_bits_less_than_flat"] == 8
    assert results["ca_rule30"]["layer_rows"][2]["local_wins_vs_flat"] is True
    assert results["checks"]["dag_bounds_enumeration"]["failures_count"] == 0
    claims_path = LANE / "claims.tsv"
    rows = list(csv.reader(claims_path.open(), delimiter="\t"))
    assert rows[0] == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert len(rows) == 16
    assert all(len(r) == 9 for r in rows)
    assert [r[0] for r in rows[1:]] == [f"L5-C{i}" for i in range(1, 16)]
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    assert all(r[2] in allowed for r in rows[1:])
    assert all(r[7] == "lane5" and r[8] == "5" for r in rows[1:])
