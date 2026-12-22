"""Tests for Round-15 lane A1 (``homeostasis-formalism``).

Covers manifest/schema/claims, deterministic recomputation, exact data model
and axiom census, predicate truth table and headline coverage, positive and
negative synthetic witnesses, external-control ablation, CA gauge/do()
intervention witnesses, readout/relabel gauge sensitivity, CA uptake probe and
prior-artifact provenance.
"""

from __future__ import annotations

import ast
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round15_homeo_formalism import cases, core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_homeo_formalism"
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
ALLOWED_STATUSES = {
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


@lru_cache(maxsize=None)
def _claims() -> list:
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").strip().split("\n")
    assert lines[0].split("\t") == CLAIMS_HEADER
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        assert len(cells) == 9, line
        rows.append(dict(zip(CLAIMS_HEADER, cells)))
    return rows


# ---------------------------------------------------------------------------
# Schema, manifest, claims, deterministic recomputation
# ---------------------------------------------------------------------------


def test_manifest_and_results_schema():
    manifest = _manifest()
    assert manifest["lane"] == "round15_homeo_formalism"
    assert manifest["owner"] == "round15-homeostasis-formalism"
    assert manifest["round"] == 15
    assert manifest["command"] == "python3 -m experiments.round15_homeo_formalism.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round15_homeo_formalism.py"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    res = _results()
    assert manifest["parameters"] == res["caps"]
    assert res["lane"] == "round15_homeo_formalism"
    assert res["owner"] == "round15-homeostasis-formalism"
    assert res["round"] == 15
    assert "exact integer" in res["evidence_type"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    for required in (
        "tests/test_round15_homeo_formalism.py",
        "experiments/round15_homeo_formalism/notes.md",
        "experiments/round15_homeo_formalism/claims.tsv",
        "experiments/round15_homeo_formalism/core.py",
        "experiments/round15_homeo_formalism/run_all.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_tsv_schema():
    rows = _claims()
    assert 10 <= len(rows) <= 15
    assert len(rows) == 15
    assert [r["id"] for r in rows] == [f"{i:02d}" for i in range(1, len(rows) + 1)]
    for row in rows:
        assert row["status"] in ALLOWED_STATUSES, row
        assert row["owner"] == "round15-homeostasis-formalism"
        assert row["round"] == "15"
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["source"].strip()
        assert row["assumptions"].strip()
        assert row["strongest_objection"].strip()
    assert any(row["status"] == "refuted" for row in rows)


def test_notes_and_scope_statements_present():
    text = (LANE / "notes.md").read_text(encoding="utf-8")
    for needle in (
        "finite control schema",
        "ECA ring schema",
        "Internal state/readout",
        "Target/set-point class",
        "Disturbance/environment schedule",
        "REG_INTERNAL",
        "RESTORE",
        "OVERGROWTH_RESIST",
        "FLUCT_PERSIST",
        "ENDOGENOUS",
        "EXOGENOUS",
        "PERSIST_ONLY",
        "MAINTAIN",
        "Gauge / identifiability witnesses",
        "no biological-agency",
        "Limitations",
        "Next step",
    ):
        assert needle.lower() in text.lower(), needle


def test_deterministic_recomputation():
    recomputed = json.loads(json.dumps(run_all.build_results(), sort_keys=True))
    assert recomputed == _results()
    again = json.loads(json.dumps(run_all.build_results(), sort_keys=True))
    assert again == recomputed
    assert (
        hashlib.sha256(
            (json.dumps(recomputed, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8")
        ).hexdigest()
        == _manifest()["results_sha256"]
    )


def test_checks_all_pass():
    res = _results()
    checks = res["checks"]
    assert checks["total"] == len(checks["items"])
    assert checks["total"] >= 80
    assert checks["failures"] == 0
    assert checks["failed_keys"] == []
    assert checks["all_passed"] is True
    assert res["summary"]["checks_total"] == checks["total"]
    assert res["summary"]["checks_failures"] == 0
    assert res["summary"]["all_checks_passed"] is True


# ---------------------------------------------------------------------------
# Formalism, caps, axiom census, provenance
# ---------------------------------------------------------------------------


def test_formalism_schema_and_axiom_census():
    res = _results()
    formalism = res["formalism"]
    assert set(formalism) == {
        "schemas",
        "readout_target_gauge",
        "disturbance_environment",
        "uptake_and_control",
        "predicates",
        "causal_interventions",
        "exogenous_endogenous",
    }
    assert "finite_control" in formalism["schemas"]
    assert "eca_ring" in formalism["schemas"]
    for needle in ("translation", "temporal origin", "background", "readout", "window"):
        assert needle in " ".join(formalism["readout_target_gauge"]["gauge_components"]).lower()
    for key in ("do_internal", "do_structure", "do_env", "do_damage", "do_actuator", "do_readout", "do_background"):
        assert key in formalism["causal_interventions"]["semantics"]
    for key in ("ENDOGENOUS", "EXOGENOUS", "MAINTAIN", "PERSIST_ONLY", "HOMEOSTATIC_REGULATION"):
        assert key in formalism["predicates"]["predicate_formulas"]
    assert formalism["predicates"]["base_atoms"] == list(core.BASE_ATOMS)
    assert formalism["predicates"]["derived_predicates"] == list(core.DERIVED_PREDICATES)
    control = formalism["uptake_and_control"]["reference_positive_control_table"]
    assert len(control["transition_rows"]) == 5 * 2 * 3
    assert "INTERNAL->UPTAKE" in control["causal_graph_edges"]
    assert control["causal_graph_loop"] == "INTERNAL->UPTAKE->STRUCT->INTERNAL"
    assert control["actuator_control_table"]["response_table"]["H"]["nominal"] == 2
    census = res["axiom_census"]
    ids = [entry["id"] for entry in census]
    assert ids == [f"A{i}" for i in range(1, 21)]
    assert all(entry["statement"].strip() and entry["role"].strip() for entry in census)


def test_caps_declared_and_finite():
    caps = _results()["caps"]
    assert caps == _manifest()["parameters"]
    assert caps["truth_table_assignments_total"] == 256
    assert caps["base_atoms"] == 8
    assert caps["derived_predicates"] == 5
    assert caps["deterministic_seed"].startswith("none")
    int_caps = [v for k, v in caps.items() if isinstance(v, int)]
    assert len(int_caps) >= 12
    assert all(v > 0 and v < 10**6 for v in int_caps)


def test_prior_provenance_and_no_overclaim():
    res = _results()
    prior = res["prior_artifact_provenance"]
    for item in prior["files"]:
        assert item["exists"] is True
        actual = hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest()
        assert actual == item["sha256"]
    baseline = prior["round14_competitive_hunt_baseline_summary"]
    assert baseline["parsed"] is True
    assert baseline["background_words"] == ["1000", "1101", "0010", "0111"]
    assert baseline["background_spatial_period_p"] == 4
    assert baseline["background_temporal_period_L"] == 4
    assert baseline["background_pure_shift_applicable"] is False
    assert baseline["background_pure_shift_s"] is None
    assert baseline["named_class_count"] == 14
    assert baseline["resource_growth_success_total"] == 255
    assert baseline["resource_growth_safe_anchors_total"] == 255
    assert baseline["sustained_all_M"]["ok"] is True
    assert baseline["sustained_all_M"]["rounds_completed"] == 4
    assert baseline["sustained_all_M"]["cell_step_cost"] == 12400
    assert prior["round14_org_formalism_summary"]["truth_table_models_total"] == 128
    assert prior["round14_cybernetic_summary"]["truth_table_implication_count"] == 54
    assert prior["round14_cybernetic_summary"]["truth_table_non_implication_count"] == 366
    limitations = " ".join(res["limitations"]).lower()
    assert "no biological-agency" in limitations
    assert "no ca closure theorem" in limitations
    assert "no readout-free" in limitations


# ---------------------------------------------------------------------------
# Reference models and predicates
# ---------------------------------------------------------------------------


def test_reference_models_expected_vectors():
    evals = _results()["reference_model_evaluations"]
    assert len(evals) == 11
    expected_atoms = {
        "endogenous_positive": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "persist_only_fixed": {
            "PERSIST": True, "REG_INTERNAL": False, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "structure_only": {
            "PERSIST": True, "REG_INTERNAL": False, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "no_sensor": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "overgrowth_susceptible": {
            "PERSIST": False, "REG_INTERNAL": True, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "slow_recovery": {
            "PERSIST": True, "REG_INTERNAL": False, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "fluct_no_overgrowth": {
            "PERSIST": False, "REG_INTERNAL": False, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
        "exogenous_forced": {
            "PERSIST": False, "REG_INTERNAL": False, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": True,
            "EXT_CONTROL_REQUIRED": True,
        },
        "external_restore": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": False, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": True,
            "EXT_CONTROL_REQUIRED": True,
        },
        "external_redundant": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": True,
            "EXT_CONTROL_REQUIRED": False,
        },
        "relabeled_positive": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False,
        },
    }
    for name, atoms in expected_atoms.items():
        ev = evals[name]
        assert ev["atoms"] == atoms, name
        assert ev["axiom_violations"] == [], name
        assert ev["derived"] == core.derive_predicates(atoms), name
    assert evals["endogenous_positive"]["derived"]["HOMEOSTATIC_REGULATION"] is True
    assert evals["persist_only_fixed"]["derived"]["PERSIST_ONLY"] is True
    assert evals["structure_only"]["derived"]["MAINTAIN"] is False
    assert evals["no_sensor"]["derived"]["MAINTAIN"] is True
    assert evals["no_sensor"]["derived"]["ENDOGENOUS"] is False
    assert evals["overgrowth_susceptible"]["derived"]["ENDOGENOUS"] is True
    assert evals["overgrowth_susceptible"]["derived"]["MAINTAIN"] is False
    assert evals["external_restore"]["derived"]["EXOGENOUS"] is True
    assert evals["external_redundant"]["derived"]["ENDOGENOUS"] is False
    assert evals["external_redundant"]["derived"]["EXOGENOUS"] is False


def test_positive_endogenous_model():
    ev = _results()["reference_model_evaluations"]["endogenous_positive"]
    assert ev["derived"]["MAINTAIN"] is True
    assert ev["derived"]["ENDOGENOUS"] is True
    assert ev["derived"]["HOMEOSTATIC_REGULATION"] is True
    uptake = ev["evidence"]["uptake"]
    assert uptake["delta_table"] == {
        "H": {"none": -1, "nominal": 1, "excess": 1},
        "S": {"none": -1, "nominal": 0, "excess": 0},
    }
    assert uptake["response_table"] == {
        "H": {"none": 0, "nominal": 2, "excess": 2},
        "S": {"none": 0, "nominal": 1, "excess": 1},
    }
    trials = ev["evidence"]["restore_autonomous"]["trials"]
    assert [(t["trial_id"], t["steps_to_return"]) for t in trials] == [
        ("drop_to_0_at_t2", 3),
        ("drop_to_1_at_t2", 2),
    ]
    assert all(t["damaged_out_of_target"] and t["returned_within_T"] and t["stayed_in_class"] for t in trials)
    over = ev["evidence"]["overgrowth"]
    assert over["sizes"] == [2] * 9
    assert over["refusal_or_decay_steps"] == list(range(8))
    fluct = ev["evidence"]["fluctuation"]
    assert fluct["episodes_passed"] == 3
    assert all(e["passed"] for e in fluct["episodes"])
    graph = ev["evidence"]["causal_graph"]
    assert graph["internal_feedback"] is True
    assert set(graph["edges"]) >= {"STRUCT->INTERNAL", "INTERNAL->UPTAKE", "UPTAKE->STRUCT"}
    assert graph["loop"] == "INTERNAL->UPTAKE->STRUCT->INTERNAL"


def test_negative_and_exogenous_witnesses():
    evals = _results()["reference_model_evaluations"]
    # Structure-only responder refutes MAINTAIN composition.
    so = evals["structure_only"]
    assert so["atoms"]["PERSIST"] and so["atoms"]["RESTORE"] and so["atoms"]["OVERGROWTH_RESIST"] and so["atoms"]["FLUCT_PERSIST"]
    assert not so["atoms"]["REG_INTERNAL"] and not so["derived"]["MAINTAIN"]
    # No-sensor open loop refutes MAINTAIN => ENDOGENOUS.
    ns = evals["no_sensor"]
    assert ns["derived"]["MAINTAIN"] and not ns["atoms"]["INTERNAL_FEEDBACK"] and not ns["derived"]["ENDOGENOUS"]
    # Endogenous feedback without set-point refutes ENDOGENOUS => MAINTAIN.
    og = evals["overgrowth_susceptible"]
    assert og["derived"]["ENDOGENOUS"] and og["atoms"]["INTERNAL_FEEDBACK"] and not og["derived"]["MAINTAIN"]
    assert og["evidence"]["overgrowth"]["in_target_all"] is False
    # Overgrowth and fluctuation persistence are independent.
    assert evals["slow_recovery"]["atoms"]["OVERGROWTH_RESIST"] and not evals["slow_recovery"]["atoms"]["FLUCT_PERSIST"]
    assert evals["fluct_no_overgrowth"]["atoms"]["FLUCT_PERSIST"] and not evals["fluct_no_overgrowth"]["atoms"]["OVERGROWTH_RESIST"]
    # Externally forced target: ablation gains PERSIST and RESTORE.
    ef = evals["exogenous_forced"]
    assert ef["derived"]["EXOGENOUS"] and not ef["derived"]["ENDOGENOUS"]
    gained = ef["evidence"]["external_control_ablation"]["gained_with_control"]
    assert set(gained) >= {"PERSIST", "RESTORE"}
    # Exogenous with internal feedback: restore only with control.
    er = evals["external_restore"]
    assert er["atoms"]["REG_INTERNAL"] and er["atoms"]["INTERNAL_FEEDBACK"]
    assert not er["atoms"]["RESTORE"] and er["atoms"]["EXT_CONTROL_REQUIRED"]
    assert "RESTORE" in er["evidence"]["external_control_ablation"]["gained_with_control"]
    # Redundant external control gap.
    red = evals["external_redundant"]
    assert red["derived"]["MAINTAIN"]
    assert red["atoms"]["EXT_CONTROL_PRESENT"] and not red["atoms"]["EXT_CONTROL_REQUIRED"]
    assert not red["derived"]["ENDOGENOUS"] and not red["derived"]["EXOGENOUS"]


# ---------------------------------------------------------------------------
# Truth table and headline coverage
# ---------------------------------------------------------------------------


def test_truth_table_and_headline_coverage():
    res = _results()
    tt = res["truth_table"]
    assert tt["models_total"] == 256
    assert tt["admissible_models"] == 142
    assert tt["inadmissible_models"] == 114
    assert tt["implication_count"] == 21
    assert tt["non_implication_count"] == 135
    valid_pairs = {(e["lhs"], e["rhs"]) for e in tt["implications"]}
    invalid_pairs = {(e["lhs"], e["rhs"]) for e in tt["non_implications"]}
    for pair in (
        ("INTERNAL_FEEDBACK", "REG_INTERNAL"),
        ("ENDOGENOUS", "REG_INTERNAL"),
        ("ENDOGENOUS", "INTERNAL_FEEDBACK"),
        ("MAINTAIN", "PERSIST"),
        ("MAINTAIN", "REG_INTERNAL"),
        ("MAINTAIN", "RESTORE"),
        ("MAINTAIN", "OVERGROWTH_RESIST"),
        ("MAINTAIN", "FLUCT_PERSIST"),
        ("PERSIST_ONLY", "PERSIST"),
        ("HOMEOSTATIC_REGULATION", "MAINTAIN"),
        ("HOMEOSTATIC_REGULATION", "ENDOGENOUS"),
        ("EXOGENOUS", "EXT_CONTROL_PRESENT"),
    ):
        assert pair in valid_pairs, pair
    for pair in (
        ("PERSIST", "RESTORE"),
        ("PERSIST", "MAINTAIN"),
        ("REG_INTERNAL", "RESTORE"),
        ("REG_INTERNAL", "MAINTAIN"),
        ("REG_INTERNAL", "ENDOGENOUS"),
        ("RESTORE", "REG_INTERNAL"),
        ("RESTORE", "MAINTAIN"),
        ("OVERGROWTH_RESIST", "FLUCT_PERSIST"),
        ("FLUCT_PERSIST", "OVERGROWTH_RESIST"),
        ("INTERNAL_FEEDBACK", "MAINTAIN"),
        ("INTERNAL_FEEDBACK", "ENDOGENOUS"),
        ("ENDOGENOUS", "MAINTAIN"),
        ("MAINTAIN", "ENDOGENOUS"),
        ("MAINTAIN", "INTERNAL_FEEDBACK"),
        ("EXOGENOUS", "MAINTAIN"),
        ("EXOGENOUS", "RESTORE"),
    ):
        assert pair in invalid_pairs, pair
    coverage = res["headline_coverage"]
    assert coverage["ledger_entries"] == 59
    assert coverage["valid_entries"] == 27
    assert coverage["invalid_entries"] == 32
    assert coverage["invalid_covered_by_concrete_model"] == 32
    assert coverage["invalid_uncovered"] == 0
    assert coverage["valid_entries_with_concrete_violations"] == 0
    assert coverage["valid_entries_not_truth_table_valid"] == 0
    assert res["summary"]["concrete_axiom_violations"] == 0


# ---------------------------------------------------------------------------
# Gauge and CA witnesses
# ---------------------------------------------------------------------------


def test_gauge_and_identifiability_witnesses():
    gw = _results()["gauge_witnesses"]
    ca = gw["ca_ring_witness"]
    assert ca["rule"] == 170
    assert ca["n"] == 8
    assert ca["pure_shift_check"]["pure_shift_verified"] is True
    assert ca["pure_shift_check"]["temporal_period_L"] == 2
    assert ca["rows"] == [
        "01100101",
        "11001010",
        "10010101",
        "00101011",
        "01010110",
        "10101100",
        "01011001",
    ]
    assert ca["trajectory_sha256"] == "2c4f3ab33251e020810601c298ca1827f4a6395aa43678439897f34af7101325"
    assert ca["target_all_times"] is True
    trans = ca["translation"]
    assert trans["all_commute"] is True
    assert trans["all_raw_hashes_differ"] is True
    assert trans["all_normalized_equal"] is True
    assert trans["all_target_invariant"] is True
    assert [r["shift"] for r in trans["records"]] == [1, 2, 3]
    temp = ca["temporal_origin"]
    assert temp["t_shift"] == 2
    assert temp["subtrajectory_matches"] is True
    assert temp["raw_trajectory_hashes_differ"] is True
    assert temp["target_class_invariant"] is True
    win = ca["window_sensitivity"]
    assert win["available"] is True
    assert win["full_window_target_all_times"] is True
    assert win["narrow_window_target_all_times"] is False
    assert win["verdict_changes_with_window"] is True
    assert win["narrow_failure_times"] == [0, 1, 3, 4, 5, 6]
    phase = ca["background_phase"]
    assert phase["available"] is True
    assert phase["raw_defect_sets_differ"] is True
    assert phase["gap_signature_invariant_under_phase_mismatch"] is False
    do = ca["do_interventions"]
    assert do["damage_changes_trajectory"] is True
    assert do["actuator_changes_trajectory"] is True
    assert do["damage_rows"] != do["base_rows"]
    # Readout/target-class sensitivity on one identical finite trajectory.
    readout = gw["readout_target_class_sensitivity"]
    assert readout["trajectory_states_identical"] is True
    assert readout["fine_persist"] is False
    assert readout["coarse_persist"] is True
    assert readout["verdict_changes_with_readout"] is True
    assert readout["state_sequence_sha256_fine"] == readout["state_sequence_sha256_coarse"]
    # Representation relabeling gauge.
    rel = gw["representation_relabel"]
    assert rel["predicate_vector_equal"] is True
    assert rel["state_labels_differ"] is True
    assert rel["raw_trajectory_hashes_differ"] is True


def test_ca_gauge_and_do_interventions():
    model = cases.ca_gauge_model()
    gauge = core.ca_gauge_cases(model)
    assert gauge["base"]["rows"] == [
        "01100101",
        "11001010",
        "10010101",
        "00101011",
        "01010110",
        "10101100",
        "01011001",
    ]
    assert gauge["translation"]["all_commute"] is True
    assert gauge["translation"]["all_normalized_equal"] is True
    assert gauge["translation"]["all_raw_hashes_differ"] is True
    assert gauge["temporal_origin"]["subtrajectory_matches"] is True
    assert gauge["window_sensitivity"]["verdict_changes_with_window"] is True
    assert gauge["background_phase"]["raw_defect_sets_differ"] is True
    bg = core.verify_pure_shift_background(170, "01", -1, 0, 8, 6)
    assert bg["pure_shift_verified"] is True
    assert bg["mismatches"] == 0
    do = core.ca_do_interventions(model)
    assert do["damage_changes_trajectory"] is True
    assert do["actuator_changes_trajectory"] is True


def test_ca_uptake_probe():
    model = cases.ca_uptake_model()
    up = core.evaluate_uptake_table(model)
    assert up["evaluated"] is True
    assert up["kind"] == "eca_ring"
    assert up["reg_internal"] is True
    assert up["delta_table"] == {
        "internal_marker_off": {"none": 0, "nominal": 1},
        "internal_marker_on": {"none": 1, "nominal": 1},
    }
    assert up["response_table"] == {
        "internal_marker_off": {"none": 0, "nominal": 1},
        "internal_marker_on": {"none": 0, "nominal": 0},
    }
    assert up["witness_pairs"]
    assert up["witness_pairs"][0]["supply"] == "nominal"
    assert up["witness_pairs"][0]["response_a"] != up["witness_pairs"][0]["response_b"]


# ---------------------------------------------------------------------------
# Exactness / ownership audit
# ---------------------------------------------------------------------------


def test_no_sibling_lane_imports_and_stdlib_only():
    for rel in (
        "experiments/round15_homeo_formalism/core.py",
        "experiments/round15_homeo_formalism/cases.py",
        "experiments/round15_homeo_formalism/run_all.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.round1"), (rel, alias.name)
                    assert alias.name not in ("random", "time", "datetime"), (rel, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    assert not node.module.startswith("experiments.round1"), (rel, node.module)
                    assert node.module not in ("random", "time", "datetime"), (rel, node.module)
    for rel in (
        "experiments/round15_homeo_formalism/core.py",
        "experiments/round15_homeo_formalism/cases.py",
        "experiments/round15_homeo_formalism/run_all.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail(f"float literal in {rel}: {node.value}")
