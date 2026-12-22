"""Tests for Round-13 lane B3 (unified classification and reconciliation)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round13_unified import classify
from experiments.round13_unified import core
from experiments.round13_unified import reconcile
from experiments.round13_unified import run_all
from experiments.round13_unified import sources

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_unified"
CLAIMS_HEADER = [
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
STATUS_LABELS = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_results_and_claims_schema():
    manifest = _manifest()
    results = _results()
    assert manifest["lane"] == "round13_unified"
    assert manifest["owner"] == "round13-unified"
    assert manifest["command"] == "python3 -m experiments.round13_unified.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert results["lane"] == "round13_unified"
    assert results["round"] == 13
    assert results["owner"] == "round13-unified"
    assert "exact integer" in results["evidence_type"]
    assert "no floating point" in results["evidence_type"]
    # Stage-A inputs are recorded with matching hashes in results and manifest.
    prov = results["provenance"]
    for name, meta in manifest["parameters"]["stage_a_inputs"].items():
        assert prov[name]["path"] == meta["path"]
        assert prov[name]["sha256"] == meta["sha256"]
        assert prov[name]["bytes"] == meta["bytes"]
        path = ROOT / meta["path"]
        assert path.exists()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == meta["sha256"]
    assert results["caps"]["panel"] == run_all.PANEL
    assert results["caps"]["required_panel"] == run_all.REQUIRED_PANEL
    assert manifest["parameters"]["own_caps"] == results["caps"]["own_computation"]
    assert results["caps"]["own_computation"]["ring1120_horizon"] == 420
    assert results["caps"]["own_computation"]["transitive_closure_max_iterations"] == 64

    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) == 13
    ids = set()
    statuses = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        ids.add(cols[0])
        assert cols[2] in STATUS_LABELS, cols[2]
        statuses.add(cols[2])
        assert cols[7] == "round13-unified"
        assert cols[8] == "13"
        for col in cols:
            assert col.strip() != ""
    assert len(ids) == len(lines) - 1
    assert "proved" in statuses
    assert "independently reproduced" in statuses
    assert "refuted" in statuses


def test_core_rule_and_reconciliation_primitives():
    # Bitwise ring step agrees with the naive cell loop for all 8-bit states.
    for rule in (110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204):
        for x in range(1 << 8):
            assert core.ring_step_int(x, rule, 8) == core.ring_step_naive(x, rule, 8)
    # Exact truth-table predicates for the panel.
    assert core.reflected_rule(110) == 124
    assert core.reflected_rule(184) == 226
    assert core.reflected_rule(30) == 86
    assert core.reflected_rule(170) == 240
    assert core.reflected_rule(8) == 64
    assert core.affine_gf2(90) and core.linear_gf2(90)
    assert core.affine_gf2(170) and core.linear_gf2(170)
    assert core.affine_gf2(204) and core.linear_gf2(204)
    assert core.affine_gf2(0) and core.affine_gf2(255)
    assert not core.linear_gf2(255)
    assert not core.affine_gf2(110) and not core.affine_gf2(54)
    assert not core.affine_gf2(184) and not core.affine_gf2(8)
    assert core.center_only(0) and core.center_only(204) and core.center_only(255)
    assert not core.center_only(110) and not core.center_only(90)
    assert core.is_reflection_symmetric(54)
    assert core.is_reflection_symmetric(90)
    assert core.is_reflection_symmetric(22)
    assert not core.is_reflection_symmetric(110)
    assert not core.is_reflection_symmetric(184)
    assert not core.is_reflection_symmetric(30)
    assert not core.is_reflection_symmetric(170)
    assert not core.quiescent(45)
    assert core.quiescent(110)
    # Signed shift conventions.
    assert core.signed_shift(10, 14) == -4
    assert core.signed_shift(5, 8) == -3
    assert core.signed_shift(7, 8) == -1
    assert core.signed_shift(2, 4) == 2
    assert core.signed_shift(1, 2) == 1
    assert core.balanced_charge(8, 14) == -6
    assert core.balanced_charge(6, 14) == 6
    assert core.reduced_fraction_string(-2, 4) == "-1/2"
    assert core.reduced_fraction_string(2, 3) == "2/3"

    # Independent domain-aware transitive closure matches committed bench histories.
    results = _results()
    expected = {
        110: [14, 36],
        54: [24, 69, 105, 121],
        184: [91, 246, 256],
        30: [8, 20],
        45: [35, 118, 169],
        22: [38, 49],
        90: [12, 33, 49],
        0: [0],
        255: [0],
    }
    for rule, history in expected.items():
        row = results["unified_classification"][str(rule)][
            "closure_classification"
        ]["C4_domain_aware_closure"]
        assert row["evaluated"] is True
        assert row["history_sizes"] == history
        assert row["recomputed_history_sizes"] == history
        assert row["recomputation_exact"] is True


def test_ring1120_independent_certificate():
    results = _results()
    cert = results["reconciliation"]["ring1120_independent_certificate"]
    assert cert["all_checks_passed"] is True
    assert cert["word"] == "00010011011111"
    assert cert["p"] == 14 and cert["s"] == 10 and cert["signed_s"] == -4
    assert cert["L"] == 7 and cert["ring_size"] == 1120
    assert cert["interval"] == [281, 302]
    assert cert["horizon"] == 420
    assert cert["phase_minus_interior_label"] == 8
    assert cert["phase_plus_interior_label"] == 6
    assert cert["construction_conventions_agree"] is True
    assert cert["convention_equal_checks"] == 421
    assert cert["convention_equal_failures"] == 0
    assert (
        cert["initial_row_sha256"]
        == "a343ca15062dcd31cfa1e5bac4824c19283db8664d85f97883b2be11dab8b023"
    )
    assert (
        cert["final_row_sha256"]
        == "d8ea22917034709c509af980c6c338011f778d1e7f318b908d981c5f79d49382"
    )
    assert cert["diff_counts"] == {
        "0": 11,
        "84": 67,
        "168": 123,
        "252": 179,
        "336": 235,
        "420": 291,
    }
    assert cert["piecewise_checks"] == 421
    assert cert["piecewise_failures"] == 0
    assert cert["left_recurrence"]["q"] == 2
    assert cert["left_recurrence"]["d"] == -1
    assert cert["left_recurrence"]["velocity"] == "-1/2"
    assert cert["right_recurrence"]["q"] == 3
    assert cert["right_recurrence"]["d"] == 2
    assert cert["right_recurrence"]["velocity"] == "2/3"
    assert cert["charges_phase_minus"]["left_0_to_8"] == 8
    assert cert["charges_phase_minus"]["right_8_to_0"] == 6
    assert cert["charges_phase_minus"]["sum_mod_p"] == 0
    assert cert["charges_phase_minus"]["raw_lift_sum"] == 14
    assert cert["charges_phase_plus"]["left_0_to_6"] == 6
    assert cert["charges_phase_plus"]["right_6_to_0"] == 8
    assert cert["charges_phase_plus"]["sum_mod_p"] == 0
    assert cert["charges_phase_plus"]["raw_lift_sum"] == 14
    assert cert["charges_balanced_phase_minus"] == [-6, 6]
    assert cert["charges_balanced_phase_plus"] == [6, -6]
    # Recompute once directly to confirm determinism of the certificate.
    direct = core.ring1120_independent_witness()
    assert direct["all_checks_passed"] is True
    assert direct["initial_row_sha256"] == cert["initial_row_sha256"]
    assert direct["final_row_sha256"] == cert["final_row_sha256"]


def test_phase_velocity_and_background_reconciliation():
    results = _results()
    ether = results["reconciliation"]["rule110_primary_ether"]
    assert ether["all_checks_passed"] is True
    assert ether["canonical"] == {
        "word": "00010011011111",
        "p": 14,
        "s_raw": 10,
        "signed_s": -4,
        "L": 7,
    }
    for lane in (
        "closure_chemistry",
        "bench",
        "refdom_formalism",
        "topo_charges",
        "refdom_discovery",
        "unified_independent_recomputation",
    ):
        rec = ether["lanes"][lane]
        assert rec["word"] == "00010011011111"
        assert rec["p"] == 14 and rec["L"] == 7
        assert rec["s_raw"] == 10 and rec["signed_s"] == -4

    bg = results["reconciliation"]["background_selection"]
    assert bg["all_checks_passed"] is True
    assert bg["counts"] == {"agree": 5, "differ": 4, "bench_absent": 3}
    assert bg["agreements"] == [110, 54, 45, 0, 255]
    assert bg["disagreements"] == [184, 30, 22, 90]
    assert bg["bench_absent"] == [8, 170, 204]
    assert bg["rows"]["184"]["closure_primary"]["word"] == "00000001"
    assert bg["rows"]["184"]["bench_observation_primary"]["word"] == "01"
    assert bg["rows"]["30"]["closure_primary"]["word"] == "00111"
    assert bg["rows"]["30"]["bench_observation_primary"]["word"] == "00001111010011"
    assert bg["rows"]["22"]["bench_observation_primary"]["word"] == "0"
    assert bg["rows"]["90"]["closure_primary"]["word"] == "0010111"
    assert bg["closures"]["selection_p_max"] == 8

    orbits = results["reconciliation"]["orbit_census"]
    assert orbits["all_checks_passed"] is True
    assert orbits["rows"]["184"]["exact_equal"] is True
    assert orbits["rows"]["184"]["refdom_discovery"]["classes_total"] == 353
    assert orbits["rows"]["184"]["intrinsic_id"]["n_orbits"] == 353
    assert orbits["rows"]["110"]["exact_equal"] is False
    assert orbits["rows"]["110"]["refdom_discovery"]["classes_total"] == 20
    assert orbits["rows"]["110"]["intrinsic_id"]["n_orbits"] == 12

    pv = results["reconciliation"]["phase_velocity_witness"]
    assert pv["all_checks_passed"] is True
    assert pv["canonical_interfaces"]["canonical_charges_phase_minus"] == {
        "left": 8,
        "right": 6,
        "sum_mod_14": 0,
        "raw_lift_sum": 14,
    }
    assert pv["canonical_interfaces"]["canonical_charges_phase_plus"] == {
        "left": 6,
        "right": 8,
        "sum_mod_14": 0,
        "raw_lift_sum": 14,
    }
    assert pv["lanes"]["closure_chemistry"]["left_charge"] == 8
    assert pv["lanes"]["closure_chemistry"]["right_charge"] == 6
    assert pv["lanes"]["topo_charges"]["left_charge"] == 6
    assert pv["lanes"]["topo_charges"]["right_charge"] == 8
    assert pv["lanes"]["intrinsic_id"]["left_charge"] == 6
    assert pv["lanes"]["intrinsic_id"]["right_charge"] == 8
    assert pv["lanes"]["refdom_discovery"]["left_charge"] == 8
    assert pv["lanes"]["refdom_discovery"]["right_charge"] == 6
    assert pv["lanes"]["closure_chemistry"]["left_clock_q"] == 4
    assert pv["lanes"]["topo_charges"]["left_clock_q"] == 2
    assert pv["lanes"]["closure_chemistry"]["right_clock_q"] == 3
    for lane in (
        "closure_chemistry",
        "topo_charges",
        "intrinsic_id",
        "refdom_discovery",
        "bench",
    ):
        assert pv["lanes"][lane]["left_velocity"] == "-1/2"
        assert pv["lanes"][lane]["right_velocity"] == "2/3"
    assert pv["checks"]["phi_minus_8_equals_phi_plus_6_mod14"] is True
    assert pv["checks"]["left_clock_q_is_2_topo_vs_4_segmentation"] is True

    labels = results["reconciliation"]["species_labels"]
    assert labels["all_checks_passed"] is True
    counts = labels["mapping_counts"]
    assert counts["primary_species_total"] == 44
    assert counts["mapping_rows"] == 44
    assert counts["mapped"] == 7
    assert counts["unmapped_molecules"] == 4
    assert counts["unmapped_interfaces"] == 33
    assert counts["unmapped_rows_total"] == 37
    assert counts["round11_ids_total"] == 11
    assert counts["descriptor_checks_passed"] == 7
    assert set(counts["mapped_round11_ids"]) == {
        "R110-N03",
        "R110-S03",
        "R110-S04",
        "R110-S05",
        "R110-S06",
        "R110-S07",
        "R110-S08",
    }
    assert set(counts["unmapped_round11_ids"]) == {
        "R110-N01",
        "R110-N02",
        "R110-S01",
        "R110-S02",
    }
    assert labels["checks"]["all_interfaces_unmapped"] is True
    assert labels["checks"]["topo_table_species_order_size_10"] is True
    assert results["reconciliation"]["gauge_groups"]["all_checks_passed"] is True


def test_unified_classification_panel():
    results = _results()
    records = results["unified_classification"]
    assert set(records) == {str(r) for r in run_all.PANEL}
    expected_classes = {
        "110": "open_combinatorial_chemistry_within_caps",
        "54": "weak_fixed_point_with_unresolved",
        "184": "ballistic_no_products_within_caps",
        "170": "ballistic_no_products_within_caps",
        "204": "ballistic_no_products_within_caps",
    }
    for rule in (0, 255, 8, 30, 45, 22, 90):
        expected_classes[str(rule)] = "vacuous"
    for rule_s, cls in expected_classes.items():
        c1 = records[rule_s]["closure_classification"]["C1_reference_free_closure"]
        assert c1["unified_class"] == cls
        assert c1["class_crosswalk_agrees"] is True
    # Exact species/grammar numbers.
    r110 = records["110"]
    assert r110["hierarchy_growth_summary"]["species_total"] == 44
    assert r110["hierarchy_growth_summary"]["elementary"] == 19
    assert r110["hierarchy_growth_summary"]["composite"] == 25
    assert r110["hierarchy_growth_summary"]["generating_grammar_size"] == 150
    assert r110["hierarchy_growth_summary"]["distinct_productive_reaction_rules"] == 131
    assert r110["hierarchy_growth_summary"]["round_new_species_counts"] == [13, 11, 1]
    assert r110["hierarchy_growth_summary"]["round_max_new_widths"] == [20, 27, 18]
    assert r110["closure_classification"]["C1_reference_free_closure"]["self_constructing"] == {
        "witness_count": 4,
        "unique_signature_count": 2,
    }
    assert r110["hierarchy_growth_summary"]["three_body_novel_witness_count"] == 4
    assert r110["recomputation"]["closure_chemistry_primary_recompute"][
        "grammar_matches_committed"
    ] is True
    assert r110["recomputation"]["closure_chemistry_primary_recompute"][
        "experiments_total"
    ] == 1757
    r54 = records["54"]
    assert r54["hierarchy_growth_summary"]["species_total"] == 11
    assert r54["hierarchy_growth_summary"]["elementary"] == 10
    assert r54["hierarchy_growth_summary"]["composite"] == 1
    assert r54["hierarchy_growth_summary"]["generating_grammar_size"] == 14
    assert r54["hierarchy_growth_summary"]["round_new_species_counts"] == [1, 0]
    assert r54["closure_classification"]["C1_reference_free_closure"][
        "finite_closure_certified"
    ] is False
    r184 = records["184"]
    assert r184["hierarchy_growth_summary"]["species_total"] == 61
    assert r184["hierarchy_growth_summary"]["elementary"] == 61
    assert r184["hierarchy_growth_summary"]["composite"] == 0
    assert r184["hierarchy_growth_summary"]["generating_grammar_size"] == 61
    for rule in (170, 204):
        rec = records[str(rule)]
        assert rec["hierarchy_growth_summary"]["species_total"] == 16
        assert rec["hierarchy_growth_summary"]["elementary"] == 16
        assert rec["hierarchy_growth_summary"]["composite"] == 0
    for rule in (0, 255, 8, 30, 45, 22, 90):
        rec = records[str(rule)]
        assert rec["hierarchy_growth_summary"]["species_total"] == 0
    # All closure-chemistry recomputations pass for all 12 rules.
    for rule in run_all.PANEL:
        assert records[str(rule)]["recomputation"][
            "closure_chemistry_all_checks_passed"
        ] is True
    assert results["summary"]["closure_chemistry_recomputed_exact_rules"] == run_all.PANEL
    assert results["summary"]["domain_aware_closure_recomputed_exact_rules"] == [
        110,
        54,
        184,
        30,
        45,
        22,
        90,
        0,
        255,
    ]
    assert results["summary"]["unified_reference_free_class_counts"] == {
        "ballistic_no_products_within_caps": 3,
        "open_combinatorial_chemistry_within_caps": 1,
        "vacuous": 7,
        "weak_fixed_point_with_unresolved": 1,
    }


def test_criteria_comparison_and_divergences():
    results = _results()
    crit = results["criteria_comparison"]
    matrix = crit["verdict_matrix"]
    assert len(matrix) == 12
    assert results["summary"]["c2_evaluated_rules"] == [110, 54, 184]
    assert results["summary"]["c3_evaluated_rules"] == [
        110,
        54,
        184,
        30,
        90,
        0,
        255,
        170,
        204,
    ]
    assert results["summary"]["c4_evaluated_rules"] == [
        110,
        54,
        184,
        30,
        45,
        22,
        90,
        0,
        255,
    ]
    assert matrix["110"]["C2"]["evaluated"] is True
    assert "partial_closure_round1_adds_3_emergent_species" in matrix["110"]["C2"]["label"]
    assert matrix["54"]["C2"]["evaluated"] is True
    assert "adds_R54_N01" in matrix["54"]["C2"]["label"]
    assert matrix["184"]["C2"]["evaluated"] is True
    assert "closed_round0_annihilation_only" in matrix["184"]["C2"]["label"]
    for rule in (30, 45, 22, 90, 0, 255, 8, 170, 204):
        assert matrix[str(rule)]["C2"]["evaluated"] is False
        assert matrix[str(rule)]["C2"]["label"] == "not_evaluated"
    for rule in (45, 22, 8):
        assert matrix[str(rule)]["C3"]["evaluated"] is False
    assert matrix["170"]["C3"]["label"] == "orbit_library_and_reflection_evaluated_only"
    assert matrix["204"]["C3"]["label"] == "center_only_universal_zero_influence_cut"
    for rule in (8, 170, 204):
        assert matrix[str(rule)]["C4"]["evaluated"] is False

    # Exact divergence cases and their causes.
    divergences = {(d["pair"], d["rule"]): d for d in crit["divergences"]}
    for rule in (30, 45, 22, 90):
        d = divergences[("C1_vs_C4", rule)]
        assert "nonzero_domain_closure_vs_vacuous_reference_free_species" in d["status"]
        assert any("C4 finite_track_closure" in c for c in d["causes"])
    for rule in (110, 54, 184):
        d = divergences[("C1_vs_C4", rule)]
        assert "finite_graph_closure_vs_not_globally_closed_species_closure" in d["status"]
    assert ("C1_vs_C2", 54) in divergences
    assert ("C1_vs_C3", 184) in divergences
    assert ("C1_vs_C3", 204) in divergences
    assert ("C3_vs_C4", 30) in divergences
    assert ("C3_vs_C4", 90) in divergences
    assert "composition_ambiguity" in divergences[("C1_vs_C3", 184)]["status"]
    assert "static_species_vs_no_causal_influence" in divergences[("C1_vs_C3", 204)]["status"]

    agreements = crit["agreements"]
    agreement_keys = {(a["pair"], a["rule"]) for a in agreements}
    assert ("C1_vs_C2", 110) in agreement_keys
    assert ("C1_vs_C2", 184) in agreement_keys
    assert ("C1_vs_C4", 0) in agreement_keys
    assert ("C1_vs_C4", 255) in agreement_keys
    assert ("C1_vs_C3", 30) in agreement_keys
    assert ("C1_vs_C3", 90) in agreement_keys
    assert crit["agreement_count"] == len(agreements) == 16
    assert crit["divergence_count"] == len(crit["divergences"]) == 12

    # C3 exact identifiability witnesses.
    c3_110 = results["unified_classification"]["110"]["closure_classification"][
        "C3_intrinsic_identifiability"
    ]
    assert c3_110["w1_alternative_background"]["verdict_changes"] is True
    assert c3_110["w1_alternative_background"]["selected_max_defect"] == 5
    assert c3_110["w1_alternative_background"]["alternative_max_defect"] == 163
    assert c3_110["w3_indistinguishable_templates"][
        "max_common_cyclic_substring_length"
    ] == 12
    c3_184 = results["unified_classification"]["184"]["closure_classification"][
        "C3_intrinsic_identifiability"
    ]
    w5 = c3_184["w5_decomposition_ambiguity"]
    assert w5["both_exact"] is True
    assert w5["decomposition_A"]["width"] == 3
    assert w5["decomposition_B"]["widths"] == [1, 1]
    assert w5["trajectory_sha256"] == (
        "7768b1d86f50b8eef9d4df02155a12bf77e78bf7cdfe24e26b19938aab4ee68a"
    )
    assert c3_184["w2_template_alias_r184"]["n"] == 24
    c3_30 = results["unified_classification"]["30"]["closure_classification"][
        "C3_intrinsic_identifiability"
    ]
    assert c3_30["presentations"]["r30_spread"]["gap_tracking"]["gap_widths_first_last"] == [
        1,
        49,
    ]
    assert c3_30["presentations"]["r30_spread"]["gap_tracking"]["rigid_recurrence"][
        "rigid"
    ] is False
    assert c3_30["presentations"]["r30_spread"]["influence_cuts"][
        "zero_influence_pairs"
    ] == 0
    assert results["checks_summary"]["failed"] == 0
    assert results["checks_summary"]["total"] >= 400


def test_coarse_comparison_and_negative_controls():
    results = _results()
    coarse = results["coarse_comparison"]
    assert coarse["all_checks_passed"] is True
    r11 = coarse["round11_object_discovery_particle_existence"]
    assert r11["agreements"] == [110, 54, 184, 30, 45, 22, 90]
    assert r11["disagreements"] == []
    assert r11["not_evaluated"] == [0, 255, 8, 170, 204]
    assert r11["round11_primary_rules_not_in_stage_a_panel"] == [106]
    assert r11["rows"]["110"]["round11_verdict"] == "reference_biased_particles_found"
    assert r11["rows"]["30"]["round11_verdict"] == "no_particle_found_in_caps"
    assert r11["rows"]["30"]["round11_accepted_translation_checks"] == 0
    assert r11["rows"]["110"]["round11_certificate_present"] is True

    alg = coarse["exact_algebraic_predicates"]
    assert alg["sets"]["affine_gf2"] == [0, 90, 170, 204, 255]
    assert alg["sets"]["center_only"] == [0, 204, 255]
    assert alg["sets"]["reflection_symmetric"] == [0, 22, 54, 90, 204, 255]
    assert alg["sets"]["non_quiescent"] == [45, 255]
    assert alg["sets"]["nonaffine"] == [8, 22, 30, 45, 54, 110, 184]
    assert alg["per_rule"]["110"]["truth_table_lex_000_to_111"] == "01110110"
    assert alg["per_rule"]["110"]["reflected_rule"] == 124
    assert alg["per_rule"]["110"]["algebraic_degree"] == 3
    assert alg["class_counts_by_predicate"]["affine_gf2"] == {
        "ballistic_no_products_within_caps": 2,
        "vacuous": 3,
    }
    assert coarse["wolfram_classes"]["used"] is False

    neg = results["negative_controls"]
    assert neg["all_checks_passed"] is True
    assert all(neg["checks"].values())
    assert results["checks_summary"]["failed"] == 0
    bounds = results["bounds_and_limits"]
    assert len(bounds) >= 8
    joined = " ".join(bounds).lower()
    assert "unbounded" in joined
    assert "wolfram" in joined
    assert "declared" in joined
    assert "no floating point" not in joined  # bounds is prose, not the evidence label
    # Notes state the honest scope and refutations.
    notes = (LANE / "notes.md").read_text(encoding="utf-8")
    assert "does not" in notes.lower()
    assert "Wolfram classes are not used" in notes
    assert "refuted" in notes
    # Independent recomputation helpers produce the same reconciliation counts.
    loaded = sources.load_sources(ROOT)
    own = core.ring1120_independent_witness()
    assert reconcile.background_selection_comparison(loaded["data"])["counts"] == {
        "agree": 5,
        "differ": 4,
        "bench_absent": 3,
    }
    assert own["all_checks_passed"] is True
    assert classify.unified_reference_free_class(
        "capped_open",
        {"hierarchy_widths_strictly_increase": False},
        productive_rounds=2,
    ) == "open_combinatorial_chemistry_within_caps"
