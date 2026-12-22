"""Tests for Round-12 lane A3 ``panel-closure`` (ECA panel closure classification)."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round12_closure_model import core as closure_core
from experiments.round12_closure_model import language as closure_language
from experiments.round12_panel_closure import closure, core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round12_panel_closure"
RESULTS_PATH = LANE / "data/results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
NOTES_PATH = LANE / "notes.md"
TEST_PATH = ROOT / "tests/test_round12_panel_closure.py"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@lru_cache(maxsize=None)
def _results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _by_rule(results):
    return {int(row["rule"]): row for row in results["panel_results"]}


def test_rule_conventions_and_fast_step():
    assert core.PANEL == (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102)
    assert core.rule_output(110, 0, 0, 0) == 0
    assert core.rule_output(110, 1, 1, 0) == 1
    table110 = [core.rule_output(110, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]
    assert table110 == [0, 1, 1, 1, 0, 1, 1, 0]
    # Bitwise fast_ring_step must agree with the A1 generic ring step.
    for rule in core.PANEL:
        for n in (1, 2, 3, 4):
            for x in range(1 << n):
                assert core.fast_ring_step(x, rule, n) == closure_core.step_ring(x, rule, n)
    # shift_s moves patterns right for s > 0
    assert closure_core.int_to_word(core.shift_int(closure_core.word_to_int("001", 3), 1, 3), 3) == "100"
    assert closure_core.int_to_word(core.shift_int(closure_core.word_to_int("100", 3), -1, 3), 3) == "001"
    # Exact affine/nonlinear split of the declared panel.
    affine = sorted(rule for rule in core.PANEL if core.affine_representation(rule) is not None)
    assert affine == [0, 60, 90, 102, 170, 204, 255]
    assert core.affine_representation(184) is None
    assert core.affine_representation(110) is None
    assert core.affine_representation(170) == {"constant": 0, "left": 0, "center": 0, "right": 1}


def test_background_census_and_primary_selection():
    res = _results()
    bc = res["counts"]
    assert bc["background_orbits_total"] == 3564
    assert bc["background_states_enumerated_total"] == 425958
    assert bc["backgrounds_scanned_total"] == 120
    assert bc["seeds_tested_total"] == 1300
    assert bc["seeds_accepted_total"] == 134
    assert res["checks_summary"]["background_canonicalization_failures"] == 0
    expected_orbits = {
        110: 11,
        54: 25,
        184: 157,
        30: 6,
        45: 7,
        22: 19,
        90: 30,
        0: 1,
        255: 1,
        170: 747,
        204: 2538,
        60: 11,
        102: 11,
    }
    expected_primary_words = {
        110: "00010011011111",
        54: "0001",
        184: "01",
        30: "0",
        45: "000001110011",
        22: "0000000101",
        90: "0",
        0: "0",
        255: "1",
        170: "0",
        204: "0",
        60: "0",
        102: "0",
    }
    by_rule = _by_rule(res)
    for rule, count in expected_orbits.items():
        assert by_rule[rule]["background_census"]["orbits_total"] == count
        assert (
            by_rule[rule]["primary_background"]["canonical_words"][0]
            == expected_primary_words[rule]
        )
    # Rule-110 ether and Rule-54 temporal cycle are recovered from the rule alone.
    bg110 = by_rule[110]["primary_background"]
    assert (bg110["p"], bg110["L"], bg110["pure_shift"], bg110["shift_s"]) == (14, 7, True, 10)
    bg54 = by_rule[54]["primary_background"]
    assert (bg54["p"], bg54["L"], bg54["pure_shift"]) == (4, 4, False)
    assert bg54["canonical_words"] == ["0001", "1011", "0100", "1110"]
    # Primary selection prefers velocity-class richness then species count.
    assert by_rule[110]["primary_score"]["velocity_classes"] == ["0/1", "2/3"]
    assert by_rule[184]["primary_score"]["velocity_classes"] == ["-1/1", "1/1"]
    assert by_rule[54]["primary_score"]["velocity_classes"] == ["-1/1", "0/1", "1/1"]
    # Direct recomputation of the Rule-110 ether discovery agrees with committed data.
    census110 = core.census_backgrounds(110)
    assert census110["stats"]["orbits_total"] == 11
    prim110 = core.select_primary_background(110, census110)
    assert prim110["primary_background"]["canonical_sha256"] == bg110["canonical_sha256"]
    assert sorted(prim110["species"]) == ["R110-36c51d6909ef", "R110-d0db176d2662"]
    assert prim110["scan"]["seeds_tested"] == 364
    assert prim110["scan"]["seeds_accepted"] == 2


def test_per_rule_closure_classification():
    res = _results()
    by_rule = _by_rule(res)
    expected_status = {
        110: "weak_closure",
        54: "weak_closure",
        184: "strong_closure",
        45: "strong_closure",
        22: "strong_closure",
        170: "strong_closure",
        204: "strong_closure",
        30: "vacuous",
        90: "vacuous",
        0: "vacuous",
        255: "vacuous",
        60: "vacuous",
        102: "vacuous",
    }
    assert {r: by_rule[r]["closure"]["primary"] for r in expected_status} == expected_status
    counts = res["counts"]
    assert counts["closure_status_counts"] == {
        "strong_closure": 5,
        "vacuous": 6,
        "weak_closure": 2,
    }
    assert counts["non_vacuous_rules"] == [110, 54, 184, 45, 22, 170, 204]
    assert counts["vacuous_rules"] == [30, 90, 0, 255, 60, 102]
    assert counts["degenerate_strong_closure_rules"] == [45, 22, 170, 204]
    assert counts["initial_species_total"] == 33
    assert counts["final_species_total_raw"] == 35
    assert counts["final_species_total_minimized"] == 15
    assert counts["collision_keys_total_raw"] == 50
    assert counts["discovery_edges_total_raw"] == 8
    assert counts["outcome_counts_total_raw_final_tables"] == {
        "annihilation": 7,
        "emergent_resolved": 0,
        "resolved_known": 18,
        "non_colliding": 0,
        "unresolved": 25,
        "foreign": 0,
    }
    # Rule 110: two species (moving q3 and stationary q7), 21 unresolved approaching pairs.
    r110 = by_rule[110]
    assert r110["discovery"]["species_count"] == 2
    assert r110["closure"]["status"]["coverage"]["expected_keys"] == 21
    assert r110["closure"]["collision_class_summary"] == {
        "annihilation": 0,
        "emergent_resolved": 0,
        "resolved_known": 0,
        "non_colliding": 0,
        "unresolved": 21,
        "foreign": 0,
    }
    assert r110["closure"]["rounds_run"] == 2
    assert r110["closure"]["termination"] == "round_fixed_point"
    assert r110["closure"]["conservation"]["a1_stored_rank"] == 0
    assert r110["closure"]["conservation"]["a1_stored_nullity"] == 2
    # Rule 54: one growth round with two new stationary species, then fixed point.
    r54 = by_rule[54]
    assert r54["discovery"]["species_count"] == 5
    assert r54["closure"]["final_species_count"] == 7
    assert r54["closure"]["rounds_run"] == 3
    assert r54["closure"]["collision_class_summary"] == {
        "annihilation": 2,
        "emergent_resolved": 0,
        "resolved_known": 14,
        "non_colliding": 0,
        "unresolved": 4,
        "foreign": 0,
    }
    first_round = r54["closure"]["per_round"][0]
    assert first_round["new_species_count"] == 2
    assert first_round["new_species_widths"] == [7, 8]
    assert first_round["outcome_counts"] == {
        "annihilation": 2,
        "emergent_resolved": 8,
        "resolved_known": 2,
    }
    assert r54["closure"]["conservation"]["a1_stored_rank"] == 7
    assert r54["closure"]["conservation"]["a1_stored_nullity"] == 0
    assert r54["closure_minimized"]["final_species_count"] == 5
    assert r54["closure_minimized"]["conservation"]["a1_stored_rank"] == 4
    assert r54["closure_minimized"]["conservation"]["a1_stored_nullity"] == 1
    # Rule 184: strong closure on six raw species, primitive quotient reduces to two.
    r184 = by_rule[184]
    assert r184["discovery"]["species_count"] == 6
    assert r184["closure"]["collision_class_summary"] == {
        "annihilation": 5,
        "emergent_resolved": 0,
        "resolved_known": 4,
        "non_colliding": 0,
        "unresolved": 0,
        "foreign": 0,
    }
    assert r184["closure"]["conservation"]["a1_stored_rank"] == 5
    assert r184["closure"]["conservation"]["a1_stored_nullity"] == 1
    assert r184["closure_minimized"]["final_species_ids"] == [
        "R184-3748105d3de8",
        "R184-d92e18594a01",
    ]
    assert r184["closure_minimized"]["conservation"]["a1_stored_rank"] == 1
    assert r184["closure_minimized"]["conservation"]["a1_stored_nullity"] == 1
    # Rules 170/204: affine rigid species, empty approaching domain, all counts conserved trivially.
    for rule in (170, 204):
        row = by_rule[rule]
        assert row["discovery"]["species_count"] == 8
        assert row["closure"]["primary"] == "strong_closure"
        assert row["closure"]["interaction_domain_empty"] is True
        assert row["closure"]["conservation"]["a1_stored_rank"] == 0
        assert row["closure"]["conservation"]["a1_stored_nullity"] == 8
        assert row["closure_minimized"]["final_species_count"] == 1
    # Rules 45 and 22: bounded species on general temporal-cycle backgrounds, empty domain.
    assert by_rule[45]["discovery"]["species_count"] == 1
    assert by_rule[22]["discovery"]["species_count"] == 3
    for rule in (45, 22):
        assert by_rule[rule]["closure"]["interaction_domain_empty"] is True
        assert by_rule[rule]["closure"]["primary"] == "strong_closure"
    # Vacuous rules have zero species and zero closure rounds.
    for rule in (30, 90, 0, 255, 60, 102):
        row = by_rule[rule]
        assert row["discovery"]["species_count"] == 0
        assert row["closure"]["rounds_run"] == 0
        assert row["closure"]["termination"] == "vacuous_no_species"
        assert row["closure"]["conservation"]["a1_stored_nullity"] == 0


def test_exact_checks_conservation_and_structural_lemmas():
    res = _results()
    cs = res["checks_summary"]
    assert cs["fast_step_vs_a1_checks"] == 806
    assert cs["fast_step_vs_a1_failures"] == 0
    assert cs["shift_convention_ok"] is True
    assert cs["affine_superposition_checks"] == 3584
    assert cs["affine_superposition_failures"] == 0
    assert cs["canonicalization_checks"] == 66
    assert cs["canonicalization_failures"] == 0
    assert cs["alignment_zero_valid_species"] == 0
    assert cs["patch_consistency_failures"] == 0
    assert cs["conservation_crosscheck_mismatches"] == 0
    assert cs["non_colliding_residual_audit_failures"] == 0
    assert cs["rule184_particle_number_checks"] == 510
    assert cs["rule184_particle_number_failures"] == 0
    assert cs["rule184_signed_charge_checks"] == 336
    assert cs["rule184_signed_charge_failures"] == 0
    lemmas = res["lemmas"]
    affine = lemmas["affine_superposition"]
    assert [r["rule"] for r in affine["affine_rules"]] == [90, 0, 255, 170, 204, 60, 102]
    assert sorted(r["rule"] for r in affine["nonlinear_rules"]) == [22, 30, 45, 54, 110, 184]
    assert all(r["superposition_witness"] is not None for r in affine["nonlinear_rules"])
    r184 = lemmas["rule184_particle_hole_conservation"]
    assert r184["microscopic_particle_number"]["conserved"] is True
    assert r184["microscopic_signed_background_charge"]["conserved"] is True
    assert r184["raw_table"]["conservation_nullity"] == 1
    assert r184["raw_table"]["charge_match"]["matches_species_charge"] is True
    assert r184["minimized_table"]["species_ids"] == [
        "R184-3748105d3de8",
        "R184-d92e18594a01",
    ]
    assert r184["minimized_table"]["charge_match"]["matches_species_charge"] is True
    assert r184["minimized_table"]["charge_match"]["basis_vector"] == ["-1/1", "1/1"]
    r54 = lemmas["rule54_charges_and_closure"]
    assert r54["baseline_raw"]["primary"] == "weak_closure"
    assert r54["baseline_raw"]["conservation_nullity"] == 0
    assert r54["minimized"]["primary"] == "weak_closure"
    assert r54["minimized"]["conservation_nullity"] == 1
    assert r54["minimized"]["basis_vector"] == ["0/1", "1/1", "0/1", "1/1", "0/1"]
    assert r54["minimized"]["basis_equals_round11_stationary_content"] is True
    assert r54["minimized"]["basis_equals_all_stationary_content"] is False
    assert r54["minimized"]["extra_bounded_stationary_species_zero_weight"] == [
        "R54-fb683b83b5ad"
    ]
    assert r54["naive_observables"]["naive_particle_number_violations"] == 7
    assert r54["naive_observables"]["resolved_rows"] == 7
    assert r54["round11_stationary_charge_comparison"]["our_basis_equals_round11_stationary_content"] is True
    r110 = lemmas["rule110_obstruction"]
    assert r110["primary_verdict"] == "weak_closure"
    assert r110["all_final_species_in_a1_mapping"] is True
    assert r110["approaching_pair_keys"] == 21
    assert r110["outcome_counts"]["unresolved"] == 21
    mapped = r110["canonical_id_matches_in_a1_round11_mapping"]
    assert mapped["R110-d0db176d2662"]["round11_catalog_ids"] == ["S01"]
    assert mapped["R110-d0db176d2662"]["round11_collision_ids"] == ["R110-S05"]
    assert mapped["R110-36c51d6909ef"]["round11_catalog_ids"] == ["S09"]
    assert mapped["R110-36c51d6909ef"]["round11_collision_ids"] == ["R110-S03"]
    assert r110["round11_rule110_collision_obstruction"] == {
        "committed_entries": 544,
        "unresolved": 210,
        "resolved_known_elastic": 0,
    }


def test_cap_and_equivalence_witnesses():
    res = _results()
    w = res["cap_and_equivalence_witnesses"]
    assert w["rule110_scan_q_max_4"]["baseline"]["primary"] == "weak_closure"
    assert w["rule110_scan_q_max_4"]["variant"]["primary"] == "strong_closure"
    assert w["rule110_scan_q_max_4"]["variant"]["species_ids"] == ["R110-d0db176d2662"]
    assert w["rule110_scan_q_max_4"]["variant"]["approaching_keys"] == 0
    assert w["rule110_scan_q_max_4"]["verdict_changed"] is True
    assert w["rule110_background_choice_zero"]["baseline_background"]["primary"] == "weak_closure"
    assert w["rule110_background_choice_zero"]["variant_background"]["primary"] == "vacuous"
    assert w["rule110_background_choice_zero"]["variant_background"]["species_count"] == 0
    assert w["rule110_background_choice_zero"]["verdict_changed"] is True
    assert w["rule54_width_max_7"]["baseline_primary"] == "weak_closure"
    assert w["rule54_width_max_7"]["variant_primary"] == "non_closure"
    assert w["rule54_width_max_7"]["variant_outcome_counts"]["foreign"] == 4
    assert len(w["rule54_width_max_7"]["escape_witnesses"]) == 4
    assert w["rule54_width_max_7"]["escape_witnesses"][0]["emergent_id"] == "R54-fb683b83b5ad"
    assert w["rule54_width_max_7"]["escape_witnesses"][0]["width"] == 8
    assert w["rule54_width_max_7"]["verdict_changed"] is True
    exp = w["rule54_expanded_caps_hierarchy"]
    assert exp["baseline_primary"] == "weak_closure"
    assert exp["variant_primary"] == "hierarchy"
    assert exp["variant_rounds_run"] == 4
    assert exp["variant_termination"] == "max_rounds_cap"
    assert exp["variant_final_species_count"] == 14
    assert exp["growth"]["new_species_per_round"] == [2, 2, 2, 3]
    assert exp["growth"]["max_new_width_per_round"] == [8, 14, 12, 30]
    assert exp["hierarchy"] is True
    assert exp["bounded_evidence_only"] is True
    assert exp["verdict_changed"] is True
    pure = w["rule54_pure_shift_background_family_only"]
    assert pure["baseline_primary"] == "weak_closure"
    assert pure["variant_primary"] == "strong_closure"
    assert pure["variant_primary_background"]["pure_shift"] is True
    assert pure["variant_primary_background"]["canonical_words"][0] == "00010111"
    assert pure["variant_species_count"] == 4
    assert pure["variant_outcome_counts"] == {
        "annihilation": 0,
        "emergent_resolved": 0,
        "resolved_known": 0,
        "non_colliding": 0,
        "unresolved": 0,
        "foreign": 0,
    }
    assert pure["verdict_changed"] is True
    refl = w["rule54_reflection_equivalence"]
    assert refl["rule_reflection_symmetric"] is True
    assert refl["variant_initial_species_count"] == 3
    assert refl["left_right_mover_ids_equal_under_reflection"] is True
    assert refl["left_right_mover_merged_id_under_reflection"] == "R54-866334033162"
    assert refl["left_and_right_present_in_baseline_species"] is True
    assert refl["baseline_primary"] == "weak_closure"
    assert refl["variant_primary"] == "weak_closure"
    assert refl["baseline_outcome_counts"]["annihilation"] == 2
    assert refl["variant_outcome_counts"]["annihilation"] == 0
    assert refl["variant_outcome_counts"]["unresolved"] == 2
    conv = w["window_and_readout_conventions"]
    assert conv["readout_changes_species_id"] is True
    assert conv["rule110_species_id_default_readout"] == "R110-d0db176d2662"
    assert conv["rule110_species_id_changed_readout"] == "R110-d03c0e9d8154"
    assert conv["readout_change_preserves_q_d_width"] is True
    assert conv["rule110_stationary_periodic_min_width"] == 14
    assert conv["rule110_stationary_balanced_min_width"] == 15


def test_round11_and_wolfram_comparison():
    res = _results()
    comp = res["round11_comparison"]
    rows = {int(r["rule"]): r for r in comp["row_table"]}
    assert len(rows) == 13
    assert rows[110]["round11_vacuum"]["role"] == "required_primary_ether"
    assert rows[110]["round11_vacuum"]["background_classes_total"] == 26
    assert rows[110]["round11_object_discovery"] == {
        "classification": "primary_rule",
        "species_count": 1,
        "seeds_tested": 364,
        "seeds_accepted": 1,
    }
    assert rows[110]["round11_intrinsic_boundaries"]["r110_glider_a"][
        "c1_intrinsic_constant_window_width"
    ] == 7
    assert rows[110]["round11_intrinsic_boundaries"]["r110_stationary"][
        "c1_intrinsic_constant_window_width"
    ] == 14
    assert rows[184]["round11_intrinsic_boundaries"]["r184_car"][
        "c1_intrinsic_constant_window_width"
    ] == 1
    assert rows[30]["round11_intrinsic_boundaries"]["r30_spread"][
        "c1_intrinsic_constant_window_width"
    ] is None
    assert rows[22]["round11_object_discovery"]["species_count"] == 0
    assert rows[22]["our_species_count"] == 3
    assert rows[45]["round11_object_discovery"]["species_count"] == 0
    assert rows[45]["our_species_count"] == 1
    assert comp["round11_negative_vs_ours"]["our_bounded_discoveries_on_those_rules"] == {
        "22": 3,
        "30": 0,
        "45": 1,
        "90": 0,
    }
    assert comp["intrinsic_w2_background_dependence_agreement"][
        "our_rule110_background_zero_witness"
    ]["variant_background"]["species_count"] == 0
    # Canonical ID overlap with the A1 Round-11 mapping.
    assert sorted(rows[110]["canonical_id_overlap_with_a1_round11_mapping"]) == [
        "R110-36c51d6909ef",
        "R110-d0db176d2662",
    ]
    assert sorted(rows[54]["canonical_id_overlap_with_a1_round11_mapping"]) == [
        "R54-17802c6b1eaa",
        "R54-8f61ae9554d1",
        "R54-ae7824a19380",
    ]
    assert sorted(rows[184]["canonical_id_overlap_with_a1_round11_mapping"]) == [
        "R184-3748105d3de8",
        "R184-d92e18594a01",
    ]
    # Wolfram class (reported qualitative label) does not determine the closure verdict.
    split = comp["wolfram_class_split"]
    assert split["4"]["closure_primaries"] == {"110": "weak_closure", "54": "weak_closure"}
    assert split["2"]["closure_primaries"] == {
        "184": "strong_closure",
        "170": "strong_closure",
        "204": "strong_closure",
    }
    assert split["3"]["closure_primaries"] == {
        "30": "vacuous",
        "45": "strong_closure",
        "22": "strong_closure",
        "90": "vacuous",
        "60": "vacuous",
        "102": "vacuous",
    }
    assert split["1"]["closure_primaries"] == {"0": "vacuous", "255": "vacuous"}
    # Class-2 and class-3 rules split between strong (including empty-domain) and vacuous.
    assert len(set(split["2"]["closure_primaries"].values())) == 1
    assert len(set(split["3"]["closure_primaries"].values())) == 2
    assert len(res["counterexamples"]) == 8
    assert {ce["id"] for ce in res["counterexamples"]} == {
        "CE1",
        "CE2",
        "CE3",
        "CE4",
        "CE5",
        "CE6",
        "CE7",
        "CE8",
    }


def test_end_to_end_recomputation_of_rule54_and_manifest_integrity():
    # Recompute Rule-54 discovery and closure from the rule alone and compare to data.
    res = _results()
    committed = _by_rule(res)[54]
    census = core.census_backgrounds(54)
    assert census["stats"]["orbits_total"] == 25
    primary = core.select_primary_background(54, census)
    assert primary["primary_background"]["canonical_sha256"] == committed[
        "primary_background"
    ]["canonical_sha256"]
    assert sorted(primary["species"]) == [
        "R54-163254ca09b1",
        "R54-17802c6b1eaa",
        "R54-446eb0f09127",
        "R54-8f61ae9554d1",
        "R54-ae7824a19380",
    ]
    recomputed = closure.run_panel_closure(
        54, primary, core.COLLISION_CAPS, core.MAX_ROUNDS, minimize=False
    )
    assert recomputed["primary"] == "weak_closure"
    assert recomputed["rounds_run"] == 3
    assert recomputed["termination"] == "round_fixed_point"
    assert recomputed["collision_class_summary"] == committed["closure"][
        "collision_class_summary"
    ]
    assert recomputed["final_species_ids"] == committed["closure"]["final_species_ids"]
    assert recomputed["state_hash"] == committed["closure"]["state_hash"]
    assert recomputed["projection_hash"] == committed["closure"]["projection_hash"]
    # Reflection canonicalization exact merge check (no data dependence).
    bg = {
        "rule": 54,
        "p": 4,
        "L": 4,
        "canonical_words": ["0001", "1011", "0100", "1110"],
        "pure_shift": False,
        "shift_s": None,
        "canonical_sha256": committed["primary_background"]["canonical_sha256"],
    }
    left = closure_core.canonicalize_species(
        rule=54, background=bg, q=1, d=-1, shapes=[[0, 1]], steps=[-1], allow_reflection=True
    )
    right = closure_core.canonicalize_species(
        rule=54, background=bg, q=1, d=1, shapes=[[0, 1]], steps=[1], allow_reflection=True
    )
    assert left["id"] == right["id"] == "R54-866334033162"
    assert closure_core.is_reflection_symmetric(54) is True
    assert closure_core.is_reflection_symmetric(110) is False
    # Manifest / results / source / claims integrity.
    manifest = _manifest()
    assert manifest["lane"] == "round12-panel-closure"
    assert manifest["command"] == "python3 -m experiments.round12_panel_closure.run_all"
    assert manifest["results_file"] == "data/results.json"
    results_bytes = RESULTS_PATH.read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    assert manifest["parameters"]["panel"] == list(core.PANEL)
    assert set(manifest["source_sha256"]) == {
        "experiments/round12_panel_closure/__init__.py",
        "experiments/round12_panel_closure/core.py",
        "experiments/round12_panel_closure/closure.py",
        "experiments/round12_panel_closure/run_all.py",
        "experiments/round12_panel_closure/notes.md",
        "experiments/round12_panel_closure/claims.tsv",
        "tests/test_round12_panel_closure.py",
    }
    assert manifest["missing_source_files"] == []
    for rel, expected in manifest["source_sha256"].items():
        assert _sha256_file(ROOT / rel) == expected
    assert NOTES_PATH.exists() and NOTES_PATH.stat().st_size > 0
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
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
    assert len(rows) >= 8
    for row in rows[1:]:
        assert len(row) == 9
        assert row[7] == "round12-panel-closure"
        assert row[8] == "12"
        assert row[2] in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
