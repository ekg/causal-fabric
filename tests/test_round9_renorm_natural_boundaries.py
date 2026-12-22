"""Tests for the Round-9 natural subsystem boundaries lane."""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
from pathlib import Path

from experiments.round9_renorm_natural_boundaries import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round9_renorm_natural_boundaries"
CLAIM_COLUMNS = [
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
STATUS_LABELS = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _explicit_behavior_q(rule: int, width: int, horizon: int) -> int:
    outputs, nexts = core.build_mealy(rule, width)
    words = list(itertools.product(range(4), repeat=horizon))
    functions = set()
    for x in range(1 << width):
        signature = []
        for word in words:
            cur = x
            seq = [outputs[cur]]
            for u in word:
                cur = nexts[cur][u]
                seq.append(outputs[cur])
            signature.append(tuple(seq))
        functions.add(tuple(signature))
    return len(functions)


def test_rule_convention_and_known_values():
    assert core.eca_bit(90, 1, 0, 0) == 1
    assert core.eca_bit(90, 0, 0, 1) == 1
    assert core.eca_bit(90, 1, 0, 1) == 0
    assert core.eca_bit(90, 0, 1, 0) == 0
    assert core.eca_bit(170, 0, 0, 1) == 1  # right shift
    assert core.q_value(90, 4, 2) == 16
    assert core.q_value(204, 7, 3) == 4
    assert core.ceil_log2(1) == 0
    assert core.ceil_log2(2) == 1
    assert core.ceil_log2(12) == 4


def test_mealy_refinement_matches_explicit_behavior():
    for rule in (90, 30, 110, 184):
        for width in (1, 2, 3):
            for horizon in (0, 1, 2):
                assert core.q_value(rule, width, horizon) == _explicit_behavior_q(
                    rule, width, horizon
                )


def test_affine_rank_crosscheck():
    result = core.affine_rank_crosscheck()
    assert result["checks"] == 224
    assert result["failures"] == []


def test_known_nonlinear_quotients():
    assert core.q_value(30, 4, 1) == 12
    assert core.q_value(30, 5, 2) == 28
    assert core.q_value(110, 4, 1) == 12
    assert core.q_value(110, 6, 2) == 35
    assert core.q_value(184, 3, 1) == 7
    assert core.q_value(184, 5, 2) == 20
    assert core.q_value(45, 4, 1) == 12


def test_partition_coverage_counts():
    counts = {n: len(core.all_partitions(n)) for n in range(1, 9)}
    assert counts == {1: 1, 2: 2, 3: 4, 4: 8, 5: 16, 6: 32, 7: 64, 8: 128}
    assert sum(counts.values()) == 255
    assert len(core.SCAN_RULES) == 13
    assert list(core.ADDITIVE_RULES) == [0, 60, 90, 102, 150, 170, 204]
    assert list(core.NONLINEAR_RULES) == [22, 30, 45, 54, 110, 184]


def test_cost_vector_separation():
    cost = core.partition_cost(90, 1, (2, 2, 2))
    assert cost == {
        "num_regions": 3,
        "state_bits": 6,
        "state_count_sum": 12,
        "transition_entries": 48,
        "output_entries": 24,
        "program_bits": 120,
        "interface_bits_per_step": 4,
        "external_interface_bits_per_step": 2,
        "clock_bits_shared": 0,
        "clock_bits_per_region": 3,
        "encoder_bits_canonical": 0,
        "encoder_bits_noncanonical_map": 24,
    }
    no_cut = core.partition_cost(90, 1, (6,))
    assert no_cut["interface_bits_per_step"] == 0
    assert no_cut["external_interface_bits_per_step"] == cost["external_interface_bits_per_step"]
    assert cost["transition_entries"] == 4 * cost["state_count_sum"]
    assert no_cut["clock_bits_per_region"] == 1


def test_state_bits_subadditive_and_no_cut_dominance():
    result = core.state_objective_theorem_checks()
    assert result["subadditivity_checks"] == 1456
    assert result["subadditivity_failures"] == []
    assert result["dominance_checks"] == 13260
    assert result["dominance_failures"] == []
    assert result["beta_positive_uniqueness_checks"] == 12844
    assert result["beta_positive_uniqueness_failures"] == []
    assert result["beta_zero_gauged_config_count"] == 159
    assert len(result["beta_zero_gauged_examples"]) == 12


def test_composition_minimize_identity():
    result = core.composition_checks()
    assert result["checks"] == 1456
    assert result["failures"] == []
    assert result["strict_product_compression_count"] == 1168
    assert core.composed_minimized_q(90, 2, 3, 1) == core.q_value(90, 5, 1) == 16
    assert core.composed_minimized_q(30, 2, 2, 2) == core.q_value(30, 4, 2) == 16
    assert core.composed_minimized_q(90, 4, 4, 1) == 16 < 16 * 16


def test_component_choice_and_witnesses():
    witnesses = core.build_witnesses()
    trivial = witnesses["trivial_no_cut_optimum"]
    assert trivial["minimizers"] == [[8]]
    assert trivial["unique_no_cut"] is True
    assert trivial["no_cut_cost_vector"]["transition_entries"] == 64

    boundary = witnesses["nontrivial_boundary_aligned_optima"]
    expected = {
        (90, 1, 6): ([[2, 2, 2]], "52"),
        (150, 1, 6): ([[2, 2, 2]], "52"),
        (30, 2, 8): ([[2, 2, 2, 2]], "70"),
        (110, 2, 6): ([[2, 2, 2]], "52"),
        (184, 2, 8): ([[2, 2, 2, 2]], "70"),
    }
    for item in boundary:
        key = (item["rule"], item["T"], item["N"])
        assert (item["minimizers"], item["min_value"]) == expected[key]
        assert item["unique"] is True

    choices = {
        "state": ([[6]], "6"),
        "table": ([[2, 2, 2]], "52"),
        "program": ([[1, 1, 1, 1, 1, 1]], "70"),
    }
    for component, (mins, value) in choices.items():
        got_value, got_mins = core.minimizers_at_beta(90, 2, 6, component, 1)
        assert got_mins == mins
        assert core._beta_str(got_value) == value


def test_degenerate_gauge_witnesses():
    witnesses = core.build_witnesses()
    gauge = witnesses["degenerate_gauge_freedom"]
    tie = gauge["exact_weight_tie"]
    assert tie["minimizers"] == [[2, 2, 2], [3, 3]]
    assert tie["min_value"] == "80"
    assert gauge["table_objective_beta0_gauge"]["minimizer_count"] == 13
    assert gauge["state_objective_beta0_gauge"]["minimizer_count"] == 32
    ring = gauge["ring_translation_gauge"]
    assert ring["distinct_rotated_cut_sets"] == 6
    assert ring["rotation_count"] == 6
    assert ring["all_rotations_same_cost_vector"] is True
    assert ring["cost_vector"] == {
        "num_regions": 3,
        "state_bits": 6,
        "state_count_sum": 14,
        "transition_entries": 56,
        "program_bits": 162,
        "interface_bits_per_step": 6,
        "external_interface_bits_per_step": 0,
    }


def test_exact_weight_envelopes():
    envelopes = {(e["rule"], e["T"], e["N"], e["component"]): e for e in core.build_envelopes()}
    table90 = envelopes[(90, 2, 6, "table")]["segments"]
    assert [(s["beta_min"], s["beta_min_inclusive"], s["beta_max"], s["beta_max_inclusive"]) for s in table90] == [
        ("0", True, "0", True),
        ("0", False, "8", False),
        ("8", True, "8", True),
        ("8", False, "96", False),
        ("96", True, "96", True),
        ("96", False, "inf", False),
    ]
    assert [l["sample_partition"] for l in table90[0]["minimizer_lines"]] == [
        [2, 2, 2],
        [1, 1, 2, 2],
        [1, 1, 1, 1, 2],
        [1, 1, 1, 1, 1, 1],
    ]
    assert table90[1]["minimizer_lines"][0]["sample_partition"] == [2, 2, 2]
    assert {tuple(l["sample_partition"]) for l in table90[2]["minimizer_lines"]} == {
        (2, 2, 2),
        (3, 3),
    }
    assert table90[3]["minimizer_lines"][0]["sample_partition"] == [3, 3]
    assert {tuple(l["sample_partition"]) for l in table90[4]["minimizer_lines"]} == {
        (3, 3),
        (6,),
    }
    assert table90[5]["minimizer_lines"][0]["sample_partition"] == [6]
    assert table90[5]["minimizer_lines"][0]["base"] == 256
    assert table90[5]["minimizer_lines"][0]["interface"] == 0

    prog90 = envelopes[(90, 2, 6, "program")]["segments"]
    assert [s["beta_min"] for s in prog90] == ["0", "10", "10", "52", "52", "720", "720"]
    assert prog90[0]["minimizer_lines"][0]["sample_partition"] == [1, 1, 1, 1, 1, 1]
    assert prog90[2]["minimizer_lines"][0]["sample_partition"] == [2, 2, 2]
    assert prog90[4]["minimizer_lines"][0]["sample_partition"] == [3, 3]
    assert prog90[6]["minimizer_lines"][0]["sample_partition"] == [6]

    state90 = envelopes[(90, 2, 6, "state")]["segments"]
    assert len(state90) == 2
    assert state90[0]["beta_min"] == "0" and state90[0]["beta_max"] == "0"
    assert sum(l["partition_count"] for l in state90[0]["minimizer_lines"]) == 32
    assert state90[1]["beta_min"] == "0" and state90[1]["beta_max"] == "inf"
    assert state90[1]["minimizer_lines"][0]["sample_partition"] == [6]


def test_coarsening_fixed_points_and_greedy_trap():
    trap = core.analyze_coarsening(90, 1, 8, "table", 1)
    assert trap["greedy_trace"] == [
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 2],
        [1, 1, 1, 1, 2, 2],
        [1, 1, 2, 2, 2],
        [2, 2, 2, 2],
    ]
    assert trap["greedy_terminal"] == [2, 2, 2, 2]
    assert trap["greedy_terminal_value"] == "70"
    assert trap["global_min_value"] == "64"
    assert trap["global_minimizer_sample"] == [[8]]
    assert trap["greedy_terminal_is_global_minimizer"] is False
    assert trap["coarsening_fixed_point_count"] == 25
    assert trap["strict_stabilizer_count"] == 25
    assert trap["non_global_fixed_point_count"] == 24
    assert trap["tie_move_partition_count"] == 0


def test_weight_grid_and_coarsening_scan_counts():
    grid = core.weight_grid_summary()
    assert grid["configurations_scanned"] == 416
    assert grid["state_objective_unique_at_beta1"] == 416
    assert grid["state_objective_multiple_at_beta1"] == 0
    assert grid["state_objective_configs_changing_over_grid"] == 159
    assert grid["state_objective_configs_changing_over_positive_grid"] == 0
    assert grid["table_objective_unique_at_beta1"] == 328
    assert grid["table_objective_multiple_at_beta1"] == 88
    assert grid["table_objective_no_cut_minimizer_at_beta1"] == 253
    assert grid["table_objective_configs_changing_over_grid"] == 228
    assert grid["table_objective_configs_changing_over_positive_grid"] == 163

    scan = core.coarsening_scan()
    assert scan["config_count"] == 52
    assert scan["greedy_trap_count"] == 11
    assert scan["non_global_fixed_point_total"] == 1190
    assert scan["strict_stabilizer_config_stats"] == {"min": 1, "max": 57}
    trapped = {(r["rule"], r["horizon"]) for r in scan["records"] if not r["greedy_terminal_is_global_minimizer"]}
    assert trapped == {
        (60, 2),
        (90, 1),
        (102, 2),
        (150, 1),
        (170, 2),
        (22, 1),
        (30, 1),
        (45, 1),
        (54, 1),
        (110, 1),
        (184, 1),
    }


def test_claims_ledger_header_and_rows():
    path = LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 9
    ids = []
    for row in rows:
        assert all(row[col] is not None and row[col].strip() != "" for col in CLAIM_COLUMNS)
        assert row["id"].startswith("NB-")
        assert row["status"] in STATUS_LABELS
        assert row["owner"] == "round9-renorm-natural-boundaries"
        assert row["round"] == "9"
        ids.append(row["id"])
    assert len(ids) == len(set(ids))


def test_committed_results_and_manifest():
    results_path = LANE / "data/results.json"
    committed = json.loads(results_path.read_text(encoding="utf-8"))
    recomputed = run_all.build_results()
    assert json.loads(json.dumps(recomputed, sort_keys=True)) == committed

    assert committed["scan"]["configurations"] == 416
    assert committed["scan"]["total_partition_evaluations"] == 13260
    assert committed["checks"]["affine_rank_crosscheck"] == {"checks": 224, "failures": []}
    assert committed["checks"]["state_objective_theorem"]["dominance_failures"] == []
    assert committed["checks"]["composition_minimize"]["failures"] == []
    assert committed["checks"]["composition_minimize"]["strict_product_compression_count"] == 1168
    assert committed["witnesses"]["greedy_coarsening_trap"]["greedy_terminal"] == [2, 2, 2, 2]

    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round9_renorm_natural_boundaries"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round9_renorm_natural_boundaries.run_all"
    assert manifest["results_sha256"] == _sha(results_path)
    expected_sources = set(run_all.SOURCE_FILES)
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, digest in manifest["source_sha256"].items():
        assert digest == _sha(ROOT / rel), rel
    test_rel = "tests/test_round9_renorm_natural_boundaries.py"
    assert manifest["test_file"] == test_rel
    assert manifest["test_sha256"] == _sha(ROOT / test_rel)
