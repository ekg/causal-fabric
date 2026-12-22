"""Tests for Round-13 lane A5 (topo-charges)."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round13_topo_charges import analysis, core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round13_topo_charges"
RESULTS = BASE / "data/results.json"
MANIFEST = BASE / "manifest.json"
CLAIMS = BASE / "claims.tsv"


def _load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def test_manifest_and_results_schema():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    results = _load_results()
    assert manifest["lane"] == "round13_topo_charges"
    assert manifest["command"] == "python3 -m experiments.round13_topo_charges.run_all"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == core.sha256_file(RESULTS)
    assert manifest["results_bytes"] == RESULTS.stat().st_size
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert core.sha256_file(p) == want, f"hash mismatch for {rel}"
    assert results["lane"] == "round13_topo_charges"
    assert results["owner"] == "round13-topo-charges"
    assert results["round"] == 13
    for key in (
        "phase_charge_theory",
        "domain_wall_and_interface_witnesses",
        "collision_table_comparison",
        "microscopic_searches",
        "bridges_and_obstructions",
        "sausedo_solorio_access",
    ):
        assert key in results
    # Claims file header and rows.
    lines = CLAIMS.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0].split("\t") == [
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
    assert len(lines) > 1
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9
        assert cols[7] == "round13-topo-charges"
        assert cols[8] == "13"
        assert cols[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


def test_phase_charge_algebra_and_gauge():
    alg = core.exhaustive_charge_algebra([2, 3, 4, 5, 7, 14], 5)
    assert alg["total_checks"] == 45739
    assert alg["total_failures"] == 0
    for p in ("2", "3", "4", "5", "7", "14"):
        assert alg["by_modulus"][p]["failures"] == 0
    gauge = core.gauge_invariance_checks(14, 10, 7)
    assert gauge["checks"] == 6860
    assert gauge["failures"] == 0
    # Winding/lift examples.
    pair = core.lift_loop_charges([0, 6], 14)
    assert pair["charges_mod_p"] == [6, 8]
    assert pair["charge_sum_mod_p"] == 0
    assert pair["raw_lift_sum"] == 14 and pair["raw_winding"] == 1
    assert pair["balanced_representatives"] == [6, -6]
    assert pair["balanced_lift_sum"] == 0 and pair["balanced_winding"] == 0
    walk = core.lifted_phase_walk([0, 6], 14, "balanced")
    assert walk["lifted_phase_walk"] == [0, 6, 0]
    assert walk["closure_defect"] == 0 and walk["winding"] == 0
    raw_walk = core.lifted_phase_walk([0, 6], 14, "raw")
    assert raw_walk["closure_defect"] == 14 and raw_walk["winding"] == 1
    assert core.phase_fraction(6, 14) == {"numerator": 6, "denominator": 14, "string": "6/14"}
    # Phase groups and non-compatible endpoints.
    groups = analysis.phase_group_and_gauge_tests()
    assert groups["rule110_primary_ether_group"]["phase_group_order"] == 14
    assert groups["rule110_primary_ether_group"]["phase_group_is_Z_p"] is True
    assert groups["rule184_alternating_group"]["phase_group_order"] == 2
    r54e = groups["rule54_round11_ether_group"]
    assert r54e["pure_shift"] is False
    assert r54e["symmetry_subgroup_H"] == [[0, 0], [2, 2]]
    assert r54e["phase_group_order"] == 8
    assert groups["rule54_pure_shift_p4_group"]["phase_group_is_Z_p"] is True
    assert groups["rule110_pure_shift_p4_group"]["phase_group_order"] == 4
    w = groups["rule54_ether_distinct_temporal_phase_witness"]
    assert w["same_naive_spatial_offset_mod_p"] is True
    assert w["equivalent_under_H"] is False
    assert w["distinct_from_every_temporal_phase_0_spatial_shift"] is True


def test_rule110_ring1120_witness():
    w = core.rule110_ring1120_witness()
    assert w["background"]["verified"] is True
    assert w["background"]["p"] == 14
    assert w["background"]["s_raw"] == 10
    assert w["background"]["L"] == 7
    assert w["piecewise_exact_all_t"] is True
    assert w["left_formula_failures"] == 0
    assert w["right_formula_failures"] == 0
    assert w["piecewise_checked_time_steps"] == 421
    assert w["diff_counts_at_sampled_times"] == {
        "0": 11,
        "84": 67,
        "168": 123,
        "252": 179,
        "336": 235,
        "420": 291,
    }
    charges = w["charges"]
    assert charges["left_interface"] == 6
    assert charges["right_interface"] == 8
    assert charges["sum_mod_p"] == 0
    assert charges["balanced_representatives"] == [6, -6]
    assert charges["raw_lift_sum"] == 14
    assert w["left_boundary_engine"]["q"] == 2
    assert w["left_boundary_engine"]["e"] == -1
    assert w["left_boundary_engine"]["ether_frame_residue_mod_p"] == 7
    assert w["right_boundary_engine"]["q"] == 3
    assert w["right_boundary_engine"]["e"] == 2
    assert w["right_boundary_engine"]["ether_frame_residue_mod_p"] == 0
    assert w["boundary_records"]["0"]["chosen_a"] == 281
    assert w["boundary_records"]["0"]["chosen_b"] == 303
    assert w["boundary_records"]["84"]["chosen_a"] == 239
    assert w["boundary_records"]["84"]["chosen_b"] == 359


def test_rule184_rule54_domain_walls():
    r184 = core.rule184_alternating_domain_witness()
    assert r184["background"]["verified"] is True
    assert r184["clean_piecewise_checks"] == 20
    assert r184["clean_piecewise_failures"] == 0
    assert r184["charges"] == {
        "left_interface": 1,
        "right_interface": 1,
        "sum_mod_p": 0,
    }
    assert r184["particle_count_checked_steps"] == 41
    assert r184["particle_count_conserved_all_checked"] is True
    assert r184["boundary_records"]["0"]["a"] == 30
    assert r184["boundary_records"]["19"]["b"] == 59
    r54 = core.rule54_pure_shift_domain_wall_negative()
    assert r54["background"]["verified"] is True
    assert r54["first_piecewise_failure_t"] == 1
    assert r54["records"]["0"]["piecewise_valid"] is True
    assert r54["records"]["1"]["piecewise_valid"] is False


def test_ambiguity_nucleation_three_domain():
    pid = core.phase_identification_profile("00010011011111", 14)
    assert pid["phase_identification_length_k_star"] == 5
    ex = pid["witness_ambiguous_window_at_k_star_minus_1"]["examples"]
    assert {"word": "1111", "offsets": [9, 10]} in ex
    amb = core.phase_ambiguity_interface_witness()
    assert amb["differing_cells_from_reference"] == [300]
    assert amb["ambiguity_present"] is True
    d2 = amb["decompositions"]["2"]
    d8 = amb["decompositions"]["8"]
    assert d2["valid"] and d8["valid"]
    assert (d2["left_charge"], d2["right_charge"]) == (2, 12)
    assert (d8["left_charge"], d8["right_charge"]) == (8, 6)
    assert amb["distinct_left_charges"] == [2, 8]
    nuc = core.rule110_single_bit_nucleation_witness()
    assert nuc["seed_flipped_single_cell"] is True
    assert nuc["initial_diff_cells"] == [500]
    assert nuc["records"]["50"]["run_length"] == 57
    assert nuc["records"]["100"]["run_length"] == 119
    assert nuc["records"]["200"]["run_length"] == 234
    assert nuc["records"]["420"]["run_length"] == 494
    assert nuc["records"]["420"]["phase12_cellwise_run"] == [290, 783]
    c = nuc["charges_of_nucleated_domain_pair"]
    assert c["left"] == 12 and c["right"] == 2 and c["sum_mod_p"] == 0
    assert c["raw_lift_sum"] == 14 and c["balanced_lift_sum"] == 0
    three = core.three_domain_static_telescoping_witness()
    assert three["segmentation_checks"] == 210
    assert three["segmentation_failures"] == 0
    assert three["interface_charges_mod_p"] == [6, 4, 4]
    assert three["charge_sum_mod_p"] == 0
    assert three["raw_lift_sum"] == 14
    assert three["balanced_lift_sum"] == 14


def test_table_comparison_and_bridges():
    results = _load_results()
    tc = results["collision_table_comparison"]
    r110 = tc["datasets"]["rule110"]
    assert r110["entries"] == 353
    assert r110["species_count"] == 10
    assert r110["count_system"]["rank"] == 7
    assert r110["count_system"]["nullity"] == 3
    assert r110["count_system"]["basis_vectors"] == [
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 1, 1, 0, 0, 1, 0, 0, 0, 0],
        [1, 1, -1, 1, 0, 0, -1, -1, -1, -1],
    ]
    assert r110["count_system"]["verification_failures"] == 0
    assert r110["count_system"]["round11_basis_failures"] == 0
    assert r110["count_system"]["spans_match_round11_q"] is True
    assert r110["count_velocity_system"]["nullity"] == 0
    assert r110["all_species_generalized_phase_locked"] is True
    assert r110["ether_residue_sum_vacuous"] is True
    assert r110["alignment_template_charge_test"]["well_defined_constant_per_species"] is False
    assert r110["width_mod_p_candidate"]["conserved"] is False
    assert r110["width_mod_p_candidate"]["violations"] == 334
    assert r110["topological_species_charge"]["topological_charge_vector"] == [0] * 10
    m14 = tc["rule110_mod14_charge_module"]
    assert m14["solution_module_size"] == 2744
    assert m14["span_module_size_mod14"] == 2744
    assert m14["mod14_solution_module_equals_reduced_rational_basis_span"] is True

    r54 = tc["datasets"]["rule54"]
    assert r54["entries"] == 16
    assert r54["count_system"]["rank"] == 3
    assert r54["count_system"]["nullity"] == 1
    assert r54["count_system"]["basis_vectors"] == [[1, 0, 1, 0]]
    assert r54["count_velocity_system"]["nullity"] == 1
    assert r54["modular_nullspaces"]["2"]["nullity"] == 2
    assert r54["all_species_generalized_phase_locked"] is False
    locked = sorted(
        s for s, v in r54["species_phase_lock_audit"].items() if v["generalized_phase_locked"]
    )
    assert locked == ["R54-N01", "R54-S02"]
    m4 = tc["rule54_mod4_charge_module"]
    assert m4["solution_count"] == 8
    assert m4["integer_q_basis_span_mod4_size"] == 4
    assert m4["all_solutions_in_q_basis_span_mod4"] is False

    r184 = tc["datasets"]["rule184_alternating"]
    assert r184["entries"] == 5
    assert r184["count_system"]["basis_vectors"] == [[1, -1]]
    assert r184["alignment_template_charge_test"]["weights"] == {
        "R184-S01": 1,
        "R184-S02": -1,
    }
    assert r184["alignment_template_charge_test"]["conserved"] is True
    assert r184["alignment_template_charge_test"]["tested_entries"] == 5
    r184z = tc["datasets"]["rule184_zero"]
    assert r184z["alignment_template_charge_test"]["weights"] == {"R184Z-S01": 1}
    assert r184z["alignment_template_charge_test"]["conserved"] is True
    bridges = results["bridges_and_obstructions"]
    assert bridges["rule184_bridge_proved"]["bridge_holds"] is True
    assert bridges["rule110_obstruction"]["microscopic_invariants_in_caps"][
        "q_additive_nontrivial_dimensions_k1_to_6"
    ] == [0, 0, 0, 0, 0, 0]
    assert bridges["rule54_obstruction"]["phase_group_obstruction"][
        "phase_group_is_Z_p"
    ] is False


def test_microscopic_searches():
    results = _load_results()
    micro = results["microscopic_searches"]
    assert micro["gf2_linear_invariants"]["184"]["nullity_sequence"] == [1] * 10
    assert micro["gf2_linear_invariants"]["54"]["nullity_sequence"] == [0, 2, 0, 0, 0, 0, 0, 0, 0, 0]
    assert micro["gf2_linear_invariants"]["110"]["nullity_sequence"] == [0] * 10
    assert micro["q_coboundary_additive_charges"]["184"]["nontrivial_dimensions"] == [1] * 6
    assert micro["q_coboundary_additive_charges"]["54"]["nontrivial_dimensions"] == [0] * 6
    assert micro["q_coboundary_additive_charges"]["110"]["nontrivial_dimensions"] == [0] * 6
    for rule in ("184", "54", "110"):
        assert micro["direct_ring_crosscheck"][rule]["failures"] == 0
        assert micro["direct_ring_crosscheck"][rule]["checks"] == 3
    r184 = micro["rule184_particle_number"]
    assert r184["local_failures"] == 0
    assert r184["ring_states"] == 8190 and r184["ring_failures"] == 0
    assert r184["open_states"] == 8190 and r184["open_failures"] == 0
    assert r184["witness_open_n4_0001"] == {
        "input": "0001",
        "output": "0000",
        "input_count": 1,
        "output_count": 0,
    }
    assert r184["rule110_total_ones_witness"]["output"] == "1001"
    assert r184["rule54_total_ones_witness"]["output"] == "1101"
    # Independent transfer-graph spot checks using core code.
    pot = core.de_bruijn_transfer_potential(184, 1, [0, 1])
    assert pot["consistent"] is True and pot["gradient_failures"] == 0
    neg = core.de_bruijn_transfer_potential(110, 1, [0, 1])
    assert neg["consistent"] is False and neg["gradient_failures"] > 0
    assert core.local_additive_charge_coboundary(184, 2)["nontrivial_dimension"] == 1
    assert core.local_additive_charge_coboundary(110, 2)["nontrivial_dimension"] == 0


def test_sausedo_and_claims():
    results = _load_results()
    s = results["sausedo_solorio_access"]
    assert s["reading_status"] == "abstract_only_full_text_paywalled_not_obtained"
    assert s["reference"]["doi"] == "10.1142/S0129183110015579"
    assert len(s["attempts"]) >= 5
    assert "No agreement or disagreement" in s["exact_limitation"]
    assert s["comparison_to_computed_charges"]
