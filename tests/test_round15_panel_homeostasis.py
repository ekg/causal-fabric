"""Tests for Round-15 lane A3 (panel-homeostasis)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round15_panel_homeostasis import core
from experiments.round15_panel_homeostasis import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_panel_homeostasis"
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
EXPECTED_RULE_CATEGORIES = {
    110: "unresolved/non_closure",
    54: "persistent_only",
    184: "persistent_only",
    30: "non_regulating",
    45: "non_regulating",
    22: "non_regulating",
    90: "non_regulating",
    0: "non_regulating",
    255: "non_regulating",
    170: "persistent_only",
    204: "persistent_only",
    60: "non_regulating",
    102: "non_regulating",
    232: "persistent_only",
    8: "non_regulating",
}
EXPECTED_CATEGORY_COUNTS = {
    "non_regulating": 9,
    "persistent_only": 5,
    "unresolved/non_closure": 1,
}
A4_ROWS_SHA = "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
A4_KEY_SHA = "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def _by_rule() -> dict:
    return {int(r["rule"]): r for r in _results()["panel_results"]}


def _witness(name: str) -> dict:
    for w in _results()["cap_background_readout_reflection_gauge_witnesses"]:
        if w["name"] == name:
            return w
    raise AssertionError(f"missing witness {name}")


def test_manifest_and_schema():
    manifest = _manifest()
    results = _results()
    assert manifest["lane"] == "round15_panel_homeostasis"
    assert manifest["owner"] == "round15-panel-homeostasis"
    assert manifest["round"] == 15
    assert manifest["command"] == "python3 -m experiments.round15_panel_homeostasis.run_all"
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round15_panel_homeostasis.py"
    )
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert len(raw) == manifest["results_bytes"]
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert manifest["parameters"]["panel"] == list(core.PANEL)
    assert manifest["parameters"]["caps"] == results["caps"]
    assert manifest["parameters"]["categories"] == run_all.CATEGORIES
    assert results["lane"] == "round15_panel_homeostasis"
    assert results["owner"] == "round15-panel-homeostasis"
    assert results["round"] == 15
    assert "exact finite Boolean/integer" in results["evidence_type"]
    assert "no floating point" in results["evidence_type"]
    assert results["panel"] == list(core.PANEL)
    assert set(results["definitions"]["categories"]) == set(run_all.CATEGORIES)
    assert results["checks_summary"]["failed_count"] == 0
    assert results["checks_summary"]["failed_items"] == []
    assert results["checks_summary"]["total_checks"] == 7724
    assert results["checks_summary"]["items_total"] == 102


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert 10 <= len(lines) - 1 <= 15
    ids = set()
    statuses = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        ids.add(cols[0])
        assert cols[2] in STATUS_LABELS, cols[2]
        statuses.add(cols[2])
        assert cols[7] == "round15-panel-homeostasis"
        assert cols[8] == "15"
        for col in cols:
            assert col.strip() != ""
    assert len(ids) == len(lines) - 1
    assert "proved" in statuses
    assert "independently reproduced" in statuses


def test_panel_rule_categories_and_counts():
    results = _results()
    by_rule = _by_rule()
    assert [int(r["rule"]) for r in results["panel_results"]] == list(core.PANEL)
    for rule, expected in EXPECTED_RULE_CATEGORIES.items():
        assert by_rule[rule]["category"] == expected, rule
    assert results["panel_category_counts"] == EXPECTED_CATEGORY_COUNTS
    assert by_rule[0]["vacuous_rule"] is True
    assert by_rule[255]["vacuous_rule"] is True
    assert by_rule[8]["vacuous_rule"] is True
    assert by_rule[54]["vacuous_rule"] is False
    assert results["bounded_counts"]["endogenous_homeostatic_candidates"] == 0
    assert results["bounded_counts"]["declared_general_cycle_construct_category"] == (
        "externally_controlled_only"
    )
    assert results["bounded_counts"]["panel_rule_category_counts"] == (
        EXPECTED_CATEGORY_COUNTS
    )


def test_primary_backgrounds_and_species_counts():
    by_rule = _by_rule()
    expected = {
        110: ("00010011011111", 14, 10),
        54: ("00010111", 8, 5),
        184: ("01", 2, 1),
        170: ("0", 1, 0),
        204: ("0", 1, 0),
        232: ("000011", 6, 0),
    }
    for rule, (word, p, s) in expected.items():
        bg = by_rule[rule]["primary_background"]
        assert bg["canonical_word"] == word, rule
        assert bg["p"] == p, rule
        assert bg["shift_s"] == s, rule
        assert bg["pure_shift"] is True, rule
    assert by_rule[54]["primary_background"]["signed_shift"] == -3
    assert by_rule[110]["primary_background"]["signed_shift"] == -4
    assert by_rule[110]["species_count"] == 2
    assert by_rule[54]["species_count"] == 4
    assert by_rule[184]["species_count"] == 6
    assert by_rule[170]["species_count"] == 8
    assert by_rule[204]["species_count"] == 8
    assert by_rule[232]["species_count"] == 13
    assert results_total_species() == 41


def results_total_species() -> int:
    return sum(int(r["species_count"]) for r in _results()["panel_results"])


def test_rule54_general_cycle_and_reproduction():
    general = _results()["rule54_general_cycle"]
    bg = general["background"]
    assert bg["words"] == ["1000", "1101", "0010", "0111"]
    assert bg["spatial_period_p"] == 4
    assert bg["temporal_period_L"] == 4
    assert bg["pure_shift"] is False
    assert bg["shift_s"] is None
    assert bg["signed_shift"] is None
    assert bg["F_of_1000"] == "1101"
    assert bg["pure_shift_applicable"] is False
    assert bg["background_failures"] == 0
    assert bg["background_checks"] == 5
    assert len(general["catalog_orders"]) == 11
    a4 = general["A4_witness"]
    assert a4["period"] == 4
    assert a4["component_counts"] == [4, 4, 4, 4]
    assert a4["defect_counts"] == [4, 5, 4, 5]
    assert a4["cycle_rows_sha256"] == A4_ROWS_SHA
    assert a4["cycle_key_sha256"] == A4_KEY_SHA
    assert a4["persistence"]["failures"] == 0
    assert a4["persistence"]["checks"] == 31
    assert general["growth"]["totals"] == {
        "checks": 255,
        "success": 255,
        "failures": 0,
    }
    assert general["component_repair_A4_phase0"]["totals"] == {
        "checks": 118,
        "success": 118,
        "failures": 0,
    }
    assert general["prior_reproduction"]["failures"] == []
    assert general["prior_reproduction"]["checks"] == 73
    assert general["gauge_invariance"] == {"checks": 84, "failures": 0}


def test_rule54_a4_category_is_external_not_endogenous():
    general = _results()["rule54_general_cycle"]
    crit = general["criteria"]
    assert general["category"] == "externally_controlled_only"
    assert crit["persistent"] is True
    assert crit["external_restoration_witness"] is True
    assert crit["external_growth_witness"] is True
    assert crit["autonomous_restoration"] is False
    assert crit["state_conditioned_uptake"] is False
    assert crit["overgrowth_resistance"] is False
    assert crit["fluctuation_persistence"] is False
    assert crit["unresolved_outcome_count"] == 0
    assert [s["outcome"] for s in general["overgrowth_excess"]["scenarios"]] == [
        "A6",
        "A6",
        "A4",
    ]
    assert general["overgrowth_excess"]["overgrowth_resistance"] is False
    assert general["state_conditioned_uptake_safe"]["safe_state_conditioned"] is False
    assert general["fluctuation_schedule"]["fluctuation_persistence"] is False
    assert [r["recovered"] for r in general["fluctuation_schedule"]["records"]] == [
        False,
        False,
        False,
    ]
    assert core.classify_construct(crit) == "externally_controlled_only"


def test_structural_lemmas_exact_counts():
    s = _results()["structural_lemmas"]
    assert s["stepper_verification"] == {"checks": 930, "failures": 0}
    assert s["rule0_255_vacuity"]["per_rule"]["0"] == {"checks": 510, "failures": 0}
    assert s["rule0_255_vacuity"]["per_rule"]["255"] == {"checks": 510, "failures": 0}
    r8 = s["rule8_nilpotence"]
    assert r8["checks"] == 510 and r8["failures"] == 0
    assert r8["adjacency_checks"] == 510 and r8["adjacency_failures"] == 0
    r184 = s["rule184_conservation_obstruction"]
    assert r184["ring_state_checks"] == 510
    assert r184["ring_state_failures"] == 0
    assert r184["local_identity_checks"] == 8
    assert r184["local_identity_failures"] == 0
    r90 = s["rule90_linear_spreading"]
    assert r90["ring_identity_checks"] == 510
    assert r90["ring_identity_failures"] == 0
    assert r90["open_line"]["checks"] == 33
    assert r90["open_line"]["failures"] == 0
    assert r90["affine_representation"] == {
        "constant": 0,
        "left": 1,
        "center": 0,
        "right": 1,
    }
    rigid = s["rule170_204_rigid_identities"]["rules"]
    assert rigid["170"] == {
        "identity": "F_170(x) = shift_{-1}(x)",
        "checks": 510,
        "failures": 0,
    }
    assert rigid["204"] == {"identity": "F_204(x) = x", "checks": 510, "failures": 0}


def test_rule110_and_rule232_witnesses():
    probe = _results()["rule110_interface_probe"]
    assert probe["outcome"] == "unresolved_or_spreading"
    assert probe["found_rigid_cycle"] is None
    assert probe["defect_span_max"] == 97
    assert probe["horizon"] == 60
    by_rule = _by_rule()
    assert by_rule[110]["unresolved_outcome_count"] == 56
    uniforms = _results()["rule232_uniform_witness"]
    for word in ("0", "1"):
        rec = uniforms[word]
        assert rec["category"] == "persistent_only"
        assert rec["criteria"]["autonomous_restoration"] is True
        assert rec["criteria"]["fluctuation_persistence"] is True
        assert rec["criteria"]["overgrowth_resistance"] is False
        assert rec["criteria"]["state_conditioned_uptake"] is False
        assert rec["damage_outcomes"] == ["target"]
        assert rec["excess_outcomes"] == ["other_localized_cycle"]
        assert [r["recovered"] for r in rec["fluctuation_rounds"]] == [True, True, True]


def test_category_logic_synthetic_examples():
    data = _results()["category_logic_synthetic_examples"]
    assert data["all_passed"] is True
    assert len(data["construct_cases"]) == 12
    assert len(data["aggregation_cases"]) == 5
    for case in data["construct_cases"]:
        assert core.classify_construct(case["criteria"]) == case["expected"]
    base = {
        "persistent": True,
        "autonomous_restoration": True,
        "state_conditioned_uptake": True,
        "overgrowth_resistance": True,
        "fluctuation_persistence": True,
        "external_restoration_witness": False,
        "external_growth_witness": False,
        "unresolved_outcome_count": 0,
    }
    assert core.classify_construct(base) == "endogenous_homeostatic_candidate"
    for key in (
        "autonomous_restoration",
        "state_conditioned_uptake",
        "overgrowth_resistance",
        "fluctuation_persistence",
    ):
        near = dict(base)
        near[key] = False
        assert core.classify_construct(near) == "persistent_only", key
    assert core.aggregate_rule_category(["persistent_only"], vacuous=True) == (
        "non_regulating"
    )
    assert core.aggregate_rule_category([]) == "non_regulating"
    assert core.aggregate_rule_category(
        ["persistent_only", "externally_controlled_only"]
    ) == "externally_controlled_only"


def test_cap_background_readout_reflection_gauge_witnesses():
    names = {
        "cap_background_scan_max_rule110",
        "background_rule54_pure_shift_vs_general_cycle",
        "background_rule110_zero_vs_ether",
        "readout_rule54_fixed_phase_misalignment",
        "reflection_rule54_general_cycle_species",
        "reflection_rule_symmetry",
        "cap_cycle_detection_2_A4",
        "gauge_translation_temporal_origin",
    }
    witnesses = _results()["cap_background_readout_reflection_gauge_witnesses"]
    assert {w["name"] for w in witnesses} == names
    flipped = {w["name"] for w in witnesses if w["category_flipped"]}
    assert flipped == {
        "cap_background_scan_max_rule110",
        "background_rule54_pure_shift_vs_general_cycle",
        "background_rule110_zero_vs_ether",
        "readout_rule54_fixed_phase_misalignment",
        "cap_cycle_detection_2_A4",
    }
    w = _witness("cap_background_scan_max_rule110")
    assert w["base"]["rule_category"] == "unresolved/non_closure"
    assert w["alternative"]["rule_category"] == "non_regulating"
    assert w["alternative"]["primary_background"] == "0"
    w = _witness("background_rule54_pure_shift_vs_general_cycle")
    assert w["base"]["rule_category"] == "persistent_only"
    assert w["alternative"]["rule_category"] == "externally_controlled_only"
    w = _witness("readout_rule54_fixed_phase_misalignment")
    assert w["base"]["spans"] == [7, 8, 7, 8]
    assert w["alternative"]["spans"] == [7, 78, 71, 78]
    w = _witness("reflection_rule54_general_cycle_species")
    assert w["base"]["species_count"] == 5
    assert w["alternative"]["class_count"] == 3
    assert len(w["alternative"]["merged_pairs"]) == 2
    w = _witness("gauge_translation_temporal_origin")
    assert w["alternative"]["checks"] == 84
    assert w["alternative"]["failures"] == 0
    w = _witness("cap_cycle_detection_2_A4")
    assert w["alternative"]["A4_label"] == "CAP"
    assert w["alternative"]["rule_category"] == "unresolved/non_closure"


def test_prior_provenance_and_comparison():
    results = _results()
    prov = results["prior_provenance"]
    for key, rel in run_all.INPUT_FILES.items():
        path = ROOT / rel
        assert prov[key]["path"] == rel
        assert prov[key]["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert prov[key]["bytes"] == path.stat().st_size
    assert prov["round14_competitive_hunt_results"]["sha256"] == (
        "23d1395c21d6d1669a2e4b20460c04d82cafa370b74f0af4cb93ab571a769afb"
    )
    comparison = results["prior_comparison"]["rows"]
    assert len(comparison) == 15
    by_rule = {int(r["rule"]): r for r in comparison}
    assert by_rule[110]["round14_panel_org_primary_background"] == "00010011011111"
    assert by_rule[110]["round14_panel_org_species_count"] == 2
    assert by_rule[54]["round14_panel_org_category"] == "dynamically_closed_no_maintenance"
    assert by_rule[184]["round14_panel_org_species_count"] == 6


def test_determinism_and_recomputation():
    # Recompute the A_n catalog and A4 hashes from scratch.
    cat = core.build_An_catalog(80, 12, 6000)
    stored = {
        int(o["order"]): o
        for o in _results()["rule54_general_cycle"]["catalog_orders"]
    }
    for order in range(2, 13):
        rec = cat["orders"][order]
        assert rec["period"] == stored[order]["period"]
        assert rec["component_counts"] == stored[order]["component_counts"]
        assert rec["defect_counts"] == stored[order]["defect_counts"]
        assert rec["cycle_rows_sha256"] == stored[order]["cycle_rows_sha256"]
        assert rec["cycle_key_sha256"] == stored[order]["cycle_key_sha256"]
    # Recompute exact small primitive checks.
    checks = 0
    for rule in (0, 8, 54, 90, 110, 170, 184, 204, 232, 255):
        for n in range(1, 5):
            for x in range(1 << n):
                checks += 1
                assert core.ring_step(x, rule, n) == core.fast_ring_step(x, rule, n)
    assert checks > 0
    # Category logic and vacuity overrides are pure deterministic functions.
    assert core.classify_construct(
        {
            "persistent": True,
            "autonomous_restoration": False,
            "state_conditioned_uptake": False,
            "overgrowth_resistance": False,
            "fluctuation_persistence": False,
            "external_restoration_witness": False,
            "external_growth_witness": False,
            "unresolved_outcome_count": 0,
        }
    ) == "persistent_only"


def test_negative_controls_present():
    results = _results()
    names = {n["name"] for n in results["negative_controls"]}
    assert {
        "vacuous_rules_0_255",
        "rule8_nilpotence",
        "rule184_conservation",
        "rule90_linear_spreading",
        "rule170_204_rigid",
        "rule232_overgrowth_failure",
        "near_miss_endogenous_negative_controls",
        "rule110_background_zero_and_scan_cap",
    } <= names
    assert results["definitions"]["intervention_semantics"]["do_semantics_note"]
    assert (
        results["definitions"]["intervention_semantics"]["external_resource_injection"]
    )
