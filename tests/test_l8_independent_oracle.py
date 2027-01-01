"""Tests for the L8 independent oracle for finite causal configuration families."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.computation_as_spacetime.wave2.L8_independent_oracle import core, run_all  # noqa: E402

LANE_DIR = ROOT / "experiments" / "computation_as_spacetime" / "wave2" / "L8_independent_oracle"
RESULTS_PATH = LANE_DIR / "results.json"
NOTE_PATH = ROOT / "notes" / "computation_as_spacetime" / "wave2" / "L8_independent_oracle.md"

RESULTS_TEXT = RESULTS_PATH.read_text(encoding="utf-8")
RESULTS = json.loads(RESULTS_TEXT)
REBUILT_TEXT = run_all.serialize_results(run_all.build_results())


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_rebuild_is_exact_and_deterministic():
    assert REBUILT_TEXT.encode("utf-8") == RESULTS_PATH.read_bytes()
    assert run_all.serialize_results(run_all.build_results()) == REBUILT_TEXT


def test_schema_summary_and_no_floats():
    assert RESULTS["lane"] == "L8_independent_oracle"
    assert RESULTS["program"] == "computation_as_spacetime_wave2"
    assert RESULTS["schema_version"] == 1
    assert RESULTS["stdlib_only"] is True
    assert RESULTS["command"] == (
        "python3 -m experiments.computation_as_spacetime.wave2.L8_independent_oracle.run_all"
    )
    summary = RESULTS["summary"]
    assert summary["check_count"] == len(RESULTS["theorem_checks"]) == 11
    assert summary["checks_passed"] == 11
    assert summary["all_checks_passed"] is True
    assert summary["benchmark_family_count"] == 10
    assert summary["named_poset_count"] == 8
    assert summary["covering_graph_count"] == 6
    assert summary["dynamics_instance_count"] == 8
    assert all(c["status"] == "passed" for c in RESULTS["theorem_checks"])
    assert not _has_float(RESULTS)


def test_stdlib_only_and_no_nondeterministic_imports():
    stdlib = set(sys.stdlib_module_names)
    local = {"core", "run_all"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root in stdlib or root in local, (path.name, root)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    if node.module:
                        assert node.module in local, (path.name, node.module)
                    else:
                        assert all(alias.name in local for alias in node.names), (path.name, node.names)
                else:
                    root = (node.module or "").split(".")[0]
                    assert root in stdlib, (path.name, root)
    banned = [
        "import random",
        "import numpy",
        "import scipy",
        "float(",
        "import time",
        "datetime",
        "math.sqrt",
        "math.log",
    ]
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        text = path.read_text(encoding="utf-8")
        for token in banned:
            assert token not in text, (path.name, token)


def test_configuration_family_enumeration_exact():
    enum = RESULTS["configuration_family_enumeration"]
    assert enum["antichain_counts_including_empty_antichain"] == [2, 3, 6, 20, 168, 7581]
    assert enum["rooted_hereditary_family_counts"] == [1, 2, 5, 19, 167, 7580]
    assert enum["dedekind_minus_one_matches"] is True
    assert enum["direct_bitset_rooted_hereditary_counts_n0_to_n4"] == [1, 2, 5, 19, 167]
    assert enum["bitset_matches_antichain_method_n0_to_n4"] is True
    assert enum["rooted_family_totals_n0_to_n4"] == [1, 2, 8, 128, 32768]
    assert enum["rooted_active_all_counts_bitset_n0_to_n4"] == [1, 1, 5, 109, 32297]
    assert enum["rooted_active_all_formula_n0_to_n4"] == [1, 1, 5, 109, 32297]
    assert enum["active_all_methods_agree_n0_to_n4"] is True
    assert enum["rooted_families_n3"] == {
        "total": 128,
        "all_events_active": 109,
        "hereditary": 19,
        "hereditary_and_all_active": 9,
    }


def test_forcing_order_exhaustive_n3_and_benchmark_families():
    n3 = RESULTS["forcing_checks"]["all_rooted_families_on_3_events"]
    assert n3["family_count"] == 128
    assert n3["forcing_preorder_count"] == 128
    assert n3["forcing_algorithms_agree_count"] == 128
    assert n3["quotient_partial_order_count"] == 128
    assert n3["all_configurations_lower_sets_count"] == 128
    assert n3["forcing_uniqueness_checked"] == 128
    assert n3["forcing_uniqueness_passed"] == 128
    assert n3["quotient_size_distribution"] == {"1": 2, "2": 18, "3": 108}
    assert n3["failures"] == []

    fams = RESULTS["benchmark_families"]
    assert set(fams) == {
        "empty_1",
        "coupled_pair_2",
        "conflicting_pair_2",
        "ternary_conflict_3",
        "vgp_example19_3",
        "disjunctive_cause_3",
        "chain_3_downsets",
        "diamond_downsets_4",
        "two_plus_two_downsets_4",
        "grid_2x3_downsets_6",
    }
    assert fams["empty_1"]["validation"]["active_events"] == []
    assert fams["coupled_pair_2"]["forcing"]["equivalence_classes"] == [[0, 1]]
    assert fams["coupled_pair_2"]["forcing"]["quotient_size"] == 1
    assert fams["conflicting_pair_2"]["forcing"]["conflict_pairs"] == [[0, 1]]
    assert fams["diamond_downsets_4"]["forcing"]["quotient_cover_edges"] == [[0, 1], [0, 2], [1, 3], [2, 3]]
    assert fams["diamond_downsets_4"]["validation"]["configuration_count"] == 6
    assert fams["grid_2x3_downsets_6"]["validation"]["configuration_count"] == 10
    assert fams["grid_2x3_downsets_6"]["forcing"]["quotient_cover_edges"] == [
        [0, 1],
        [0, 3],
        [1, 2],
        [1, 4],
        [2, 5],
        [3, 4],
        [4, 5],
    ]


def test_ternary_conflict_and_source_correction():
    tern = RESULTS["ternary_conflict"]
    assert tern["pairwise_complete"] is True
    assert tern["all_three_pairwise_compatible"] is True
    assert tern["triple_admissible"] is False
    assert tern["pairwise_compatible_but_jointly_inadmissible"] is True
    assert tern["forcing_is_discrete_identity"] is True
    assert tern["forcing_equivalence_classes"] == [[0], [1], [2]]
    assert tern["conflict_pairs"] == []
    pem = tern["prime_event_structure_model_search"]
    assert pem["labeled_posets_on_n_tested"] == 19
    assert pem["symmetric_irreflexive_conflict_relations_tested"] == 8
    assert pem["all_pairs_tested"] == 152
    assert pem["conflict_hereditary_pairs_tested"] == 98
    assert pem["prime_event_structure_models_found"] == 0
    assert tern["no_poset_plus_binary_conflict_reproduces_family"] is True

    ex = tern["vgp_example19_distinctness"]
    assert ex["example19_hereditary"] is False
    assert ex["example19_pairwise_complete"] is True
    assert ex["example19_triple_admissible"] is False
    assert ex["masks_in_ternary_not_example19"] == [4]
    assert ex["masks_in_example19_not_ternary"] == []

    sc = {row["id"]: row for row in RESULTS["source_checks"]}
    assert sc["SC-01"]["status"] == "corrected"
    assert "Example 1" in sc["SC-01"]["finding"]
    assert "Example 19" in sc["SC-01"]["finding"]


def test_disjunctive_causation_local_orders():
    fam = RESULTS["benchmark_families"]["disjunctive_cause_3"]
    assert fam["forcing"]["matrix"] == [
        [True, False, False],
        [False, True, False],
        [False, False, True],
    ]
    assert fam["validation"]["hereditary"] is False
    assert fam["local_orders"]["5"] == {"0,2": True, "2,0": False}
    assert fam["local_orders"]["6"] == {"1,2": True, "2,1": False}


def test_linear_extensions_exact():
    named = RESULTS["linear_extensions"]["named_posets"]
    expected = {
        "antichain_4": 24,
        "chain_4": 1,
        "diamond_4": 2,
        "fence_4": 5,
        "two_plus_two_4": 6,
        "grid_2x2": 2,
        "grid_2x3": 5,
        "grid_2x4": 14,
    }
    for name, count in expected.items():
        rep = named[name]
        assert rep["linear_extension_count_backtrack"] == count
        assert rep["linear_extension_count_dp"] == count
        assert rep["order_theorem_holds"] is True
    assert [row["linear_extensions_dp"] for row in RESULTS["linear_extensions"]["grid_hook_length_crosscheck"]] == [1, 2, 5, 14]
    assert all(row["all_equal"] for row in RESULTS["linear_extensions"]["grid_hook_length_crosscheck"])
    p3 = RESULTS["linear_extensions"]["all_labeled_posets_on_3_elements"]
    assert p3["poset_count"] == 19
    assert p3["backtracking_equals_dp_all"] is True
    assert p3["order_theorem_x_le_y_iff_precedes_in_every_extension_all"] is True
    assert p3["linear_extension_count_distribution"] == {"1": 6, "2": 6, "3": 6, "6": 1}


def test_parity_and_coloring_obstructions_exact():
    xor = RESULTS["parity_coloring"]["xor_cycle"]
    rows = xor["summary_by_n"]
    assert [r["solvable_pattern_count"] for r in rows] == [4, 8, 16, 32]
    assert [r["consistent_rank_values"] for r in rows] == [[2], [3], [4], [5]]
    assert [r["inconsistent_rank_values"] for r in rows] == [[2], [3], [4], [5]]
    assert [r["inconsistent_augmented_rank_values"] for r in rows] == [[3], [4], [5], [6]]
    assert all(r["brute_force_equals_gaussian"] and r["solvable_iff_even_parity"] for r in rows)
    assert all(r["solution_cardinalities"] == [2] for r in rows)
    assert all(d["every_pair_coordinate_determines_other"] for d in xor["determinacy_without_orientation_b_zero"])
    witness = xor["unsat_witness_n3_b111"]
    assert witness["bruteforce_solution_count"] == 0
    assert witness["gaussian"] == {"rank": 2, "augmented_rank": 3, "consistent": False, "solution_count": 0}

    col = RESULTS["parity_coloring"]["coloring"]
    assert col["graphs"]["K3"]["chromatic_polynomial_coefficients_low_to_high"] == [0, 2, -3, 1]
    assert col["graphs"]["K4"]["chromatic_polynomial_coefficients_low_to_high"] == [0, -6, 11, -6, 1]
    assert col["graphs"]["C5"]["chromatic_polynomial_coefficients_low_to_high"] == [0, 4, -10, 10, -5, 1]
    assert all(g["methods_agree_q0_to_q5"] for g in col["graphs"].values())
    assert col["graphs"]["K4"]["bruteforce_proper_colorings_q0_to_q5"] == [0, 0, 0, 0, 24, 120]
    assert col["graphs"]["K4"]["chromatic_number"] == 4
    assert col["graphs"]["C5"]["chromatic_number"] == 3
    local = col["K4_local_versus_global_3_coloring"]
    assert local["proper_3_colorings_of_K3"] == 6
    assert local["global_3_colorable_K4"] is False
    assert local["proper_4_colorings_K4"] == 24


def test_covering_views_exact():
    cov = RESULTS["covering_views"]
    graphs = cov["graphs"]
    assert set(graphs) == {"C3", "C4", "C5", "C6", "K4", "K33"}
    assert graphs["C3"]["bipartite"] is False
    assert graphs["C6"]["bipartite"] is True
    assert graphs["C3"]["girth"] == 3 and graphs["C6"]["girth"] == 6
    assert graphs["C3"]["diameter"] == 1 and graphs["C6"]["diameter"] == 3
    assert graphs["K4"]["girth"] == 3 and graphs["K33"]["girth"] == 4
    assert graphs["K4"]["n"] == 4 and graphs["K33"]["n"] == 6
    for name, g in graphs.items():
        assert len(g["view_hashes_depth_0_to_6_sha256_utf8"]) == 7
        assert len(g["view_strings_depth_0_to_3"]) == 4
        assert g["all_roots_have_same_view_at_each_depth_0_to_6"] is True
    assert graphs["C3"]["view_hashes_depth_0_to_6_sha256_utf8"] == graphs["C6"]["view_hashes_depth_0_to_6_sha256_utf8"]
    assert graphs["K4"]["view_hashes_depth_0_to_6_sha256_utf8"] == graphs["K33"]["view_hashes_depth_0_to_6_sha256_utf8"]
    assert graphs["C3"]["view_strings_depth_0_to_3"] == graphs["C6"]["view_strings_depth_0_to_3"]
    assert graphs["K4"]["view_strings_depth_0_to_3"] == graphs["K33"]["view_strings_depth_0_to_3"]
    assert cov["equivalence_classes_by_rooted_view_depth_6"] == [["C3", "C4", "C5", "C6"], ["K33", "K4"]]
    assert cov["cycles_all_share_views_depths_0_to_6"] is True
    c3c6 = cov["C3_vs_C6"]
    assert c3c6["views_equal_all_roots_depths_0_to_6"] is True
    assert all(v["differs"] for k, v in c3c6["invariant_comparison"].items() if k != "regular_degree")
    cover = c3c6["explicit_covering_C6_to_C3"]
    assert cover["mapping"] == [0, 1, 2, 0, 1, 2]
    assert cover["fiber_sizes"] == [2, 2, 2]
    assert cover["is_graph_covering_local_neighborhood_bijection"] is True
    k4k33 = cov["K4_vs_K33"]
    assert k4k33["views_equal_all_roots_depths_0_to_6"] is True
    assert k4k33["finite_covering_possible_by_vertex_order"] is False


def test_eventual_periodicity_exact():
    ev = RESULTS["eventual_periodicity"]
    assert ev["all_instances_passed"] is True
    expected_mu_lambda = {
        "rule90_n5_seed1": (1, 3),
        "rule90_n6_seed1": (1, 2),
        "rule90_n7_seed1": (1, 7),
        "rule110_n5_seed1": (5, 1),
        "rule110_n6_seed1": (2, 9),
        "rule110_n5_allones": (1, 1),
        "rotation_left_5": (0, 5),
        "zero_fill_shift_5": (5, 1),
    }
    for name, (mu, lam) in expected_mu_lambda.items():
        rep = ev["instances"][name]
        assert (rep["mu"], rep["lambda"]) == (mu, lam)
        assert rep["floyd_equals_orbit_repeat"] is True
        assert rep["cycle_closes"] is True
        assert rep["cycle_states_distinct"] is True
        assert rep["mu_plus_lambda_leq_state_count"] is True
        assert rep["all_states_floyd_equals_functional_graph"] is True
        assert rep["functional_graph"]["max_mu"] >= mu
        assert rep["functional_graph"]["max_lambda"] >= lam
    assert ev["instances"]["rule90_n5_seed1"]["orbit_sequence_to_repeat"] == [1, 18, 12, 30]
    assert ev["instances"]["rule110_n5_seed1"]["orbit_sequence_to_repeat"] == [1, 17, 25, 13, 31, 0]
    assert ev["instances"]["rule90_n7_seed1"]["functional_graph"]["cycle_count"] == 10
    assert ev["instances"]["rule110_n6_seed1"]["functional_graph"]["cycle_count"] == 3
    assert ev["rule_tables"]["rule90_outputs_by_nb_0_to_7"] == [0, 1, 0, 1, 1, 0, 1, 0]
    assert ev["rule_tables"]["rule110_outputs_by_nb_0_to_7"] == [0, 1, 1, 1, 0, 1, 1, 0]


def test_primary_source_evidence_and_note():
    sources = {s["id"]: s for s in RESULTS["sources"]}
    assert sources["SRC-01"]["kind"] == "external_primary"
    assert "Example 19 is NOT the ternary-conflict example" in sources["SRC-01"]["qualification"]
    assert "0912.4023" in sources["SRC-01"]["citation"]
    assert "A000372" in sources["SRC-02"]["url"]
    assert "ReadChromatic.pdf" in sources["SRC-03"]["url"]
    assert sources["SRC-04"]["kind"] == "external_metadata_only"

    assert NOTE_PATH.exists(), NOTE_PATH
    note = NOTE_PATH.read_text(encoding="utf-8")
    required = [
        "DIRECTION.md",
        "WAVE2_BRIEF.md",
        "van Glabbeek",
        "Example 1",
        "Example 19",
        "A000372",
        "Read",
        "Angluin",
        "C3",
        "C6",
        "K4",
        "Rule 90",
        "Rule 110",
        "results.json",
        "L8_independent_oracle",
    ]
    for token in required:
        assert token in note, token
    assert "python3 -m experiments.computation_as_spacetime.wave2.L8_independent_oracle.run_all" in note
    assert "python3 -m pytest -q tests/test_l8_independent_oracle.py" in note
