"""Tests for Round-15 lane A4 (``minimal_conditions``).

Covers manifest/schema/claims, deterministic recomputation, canonical
conventions, the exhaustive requisite-variety/sensor-partition scan, the
2-state plant scan, the minimal thermostat and its ablations, memory necessity,
exogenous/endogenous separation, persistence-only separation, the plant-level
requisite-variety boundary, conservation/monotonicity/ejection obstructions,
Rule-184 conservation, and Round-14 Rule-54 provenance hashes/counts.
"""

from __future__ import annotations

import ast
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round15_minimal_conditions import core, models, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_minimal_conditions"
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


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


# ---------------------------------------------------------------------------
# Manifest, schema, claims, determinism, conventions
# ---------------------------------------------------------------------------


def test_manifest_schema_and_hashes():
    manifest = _manifest()
    assert manifest["lane"] == "round15_minimal_conditions"
    assert manifest["owner"] == "round15-minimal-conditions"
    assert manifest["round"] == 15
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == (
        "python3 -m experiments.round15_minimal_conditions.run_all"
    )
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round15_minimal_conditions.py"
    )
    results_path = LANE / "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    assert manifest["missing_source_files"] == []
    required_sources = {
        "experiments/round15_minimal_conditions/__init__.py",
        "experiments/round15_minimal_conditions/core.py",
        "experiments/round15_minimal_conditions/models.py",
        "experiments/round15_minimal_conditions/scans.py",
        "experiments/round15_minimal_conditions/run_all.py",
        "experiments/round15_minimal_conditions/notes.md",
        "experiments/round15_minimal_conditions/claims.tsv",
        "tests/test_round15_minimal_conditions.py",
    }
    assert required_sources <= set(manifest["source_sha256"])
    for rel, digest in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == digest, rel
    assert manifest["check_failures"] == 0
    assert manifest["claim_count"] == 18


def test_results_schema_and_no_float():
    results = _results()
    assert results["lane"] == "round15_minimal_conditions"
    assert results["owner"] == "round15-minimal-conditions"
    assert results["round"] == 15
    assert isinstance(results["evidence_type"], str) and results["evidence_type"]
    assert results["checks"]["failed"] == 0
    assert results["checks"]["total"] == len(results["checks"]["items"]) > 40
    assert all(item["passed"] for item in results["checks"]["items"])
    assert results["summary"]["theorem_count"] == len(results["theorems"]) == 18
    assert not _has_float(results)
    # no NaN/Infinity artifacts; deterministic canonical JSON round-trips
    text = json.dumps(results, sort_keys=True, separators=(",", ":"))
    assert core.canonical_json(results) == text


def test_claims_schema_and_content():
    rows = _claims()
    assert 12 <= len(rows) <= 18
    assert len(rows) == 18
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids)
    assert all(r["owner"] == "round15-minimal-conditions" for r in rows)
    assert all(r["round"] == "15" for r in rows)
    for r in rows:
        assert r["status"] in ALLOWED_STATUSES, r["id"]
        assert r["claim"].strip()
        assert r["evidence"].strip()
        assert r["source"].strip()
        assert r["assumptions"].strip()
        assert r["strongest_objection"].strip()
    text = (LANE / "claims.tsv").read_text(encoding="utf-8")
    lowered = text.lower()
    # prohibited absolute/agency overclaim phrasings must not appear in claims
    assert "first thermostat in the universe" not in lowered
    assert "proof of actual life" not in lowered
    assert "is a living organism" not in lowered
    assert "physical thermostat" in lowered or "physical-thermostat" in lowered


def test_conventions_and_definitions():
    results = _results()
    conv = results["conventions"]
    assert conv["eca_rule"] == "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1"
    assert "mu(c,sigma(x))" in conv["controller_loop"]
    definitions = results["definitions"]
    assert "X" in definitions["plant"]
    assert definitions["controller"]["endogenous"]
    assert "no access to d" in definitions["controller"]["endogenous"]
    assert definitions["requisite_variety_table"]["tau"]
    assert results["bounded_scope"]


def test_deterministic_recomputation_matches_committed_results():
    rebuilt = run_all.build_results()
    assert rebuilt == _results()


def test_no_sibling_lane_imports():
    allowed = {
        "__future__",
        "collections",
        "dataclasses",
        "hashlib",
        "itertools",
        "json",
        "math",
        "os",
        "pathlib",
        "typing",
    }
    for name in ("core.py", "models.py", "scans.py", "run_all.py"):
        tree = ast.parse((LANE / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] in allowed, (name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    assert node.module in (None, "core", "models", "scans"), (
                        name,
                        node.module,
                    )
                else:
                    assert node.module is not None
                    assert node.module.split(".")[0] in allowed, (name, node.module)


# ---------------------------------------------------------------------------
# Requisite variety / good regulator finite theorem scan
# ---------------------------------------------------------------------------


def test_requisite_variety_scan():
    scan = _results()["requisite_variety_scan"]
    totals = scan["totals"]
    assert scan["all_checks_passed"] is True
    assert totals["tables"] == 5050
    assert totals["tables_with_empty_admissible_set"] == 2126
    assert totals["tables_with_regulator"] == 2924
    assert totals["tables_min_used_actions_equals_tau"] == 2924
    assert totals["tables_min_sensor_cells_equals_tau"] == 2924
    assert totals["tables_tau_eq_d_iff_pairwise_disjoint"] == 2924
    assert totals["tables_pairwise_compatible_but_joint_empty"] == 66
    assert totals["tables_policy_formula_verified"] == 5050
    assert totals["tables_policy_scan_capped"] == 0
    assert totals["valid_policies_scanned_total"] > 0
    assert scan["tau_histogram"] == {"1": 994, "2": 1792, "3": 138}
    helly = scan["helly_witnesses"]
    assert helly
    witness = helly[0]
    assert witness["tau"] == 2
    assert witness["m"] == 3 and witness["k"] == 3
    sets = [set(s) for s in witness["admissible_sets"]]
    assert all(sets[i] & sets[j] for i in range(3) for j in range(i + 1, 3))
    assert not (sets[0] & sets[1] & sets[2])


def test_requisite_variety_core_identities():
    # Single disturbance, single action
    assert core.min_hitting_set_size([1]) == 1
    # Empty admissible set -> None
    assert core.min_hitting_set_size([0]) is None
    # Helly triangle: pairwise intersecting, joint empty, tau = 2
    masks = [0b011, 0b110, 0b101]
    assert core.min_hitting_set_size(masks) == 2
    analysis = core.analyze_requisite_variety(masks, 3)
    assert analysis["tau"] == 2
    assert analysis["pairwise_compatible_all"] is True
    assert analysis["joint_intersection_nonempty"] is False
    assert analysis["pairwise_compatible_but_joint_empty"] is True
    assert analysis["min_sensor_cells"] == 2
    assert analysis["min_used_actions"] == 2
    # Disjoint admissible sets -> tau = |D|
    disjoint = [0b001, 0b010, 0b100]
    a2 = core.analyze_requisite_variety(disjoint, 3)
    assert a2["tau"] == 3
    assert a2["tau_equals_disturbances_iff_pairwise_disjoint"] is True
    # Overlapping admissible sets -> tau < |D|
    overlap = [0b011, 0b011, 0b011]
    a3 = core.analyze_requisite_variety(overlap, 2)
    assert a3["tau"] == 1
    assert a3["tau_equals_n_disturbances"] is False
    assert a3["pairwise_disjoint_admissible"] is False


def test_action_compatibility_joint_vs_pairwise():
    required = [
        frozenset({0, 1}),
        frozenset({1, 2}),
        frozenset({0, 2}),
    ]
    single_cell = core.action_compatibility(required, ((0, 1, 2),))
    assert single_cell["pairwise_compatible"] is True
    assert single_cell["joint_intersection_nonempty"] is False
    assert single_cell["compatible"] is False
    two_cells = core.action_compatibility(required, ((0, 1), (2,)))
    assert two_cells["compatible"] is True


# ---------------------------------------------------------------------------
# Minimal thermostat
# ---------------------------------------------------------------------------


def test_minimal_thermostat():
    t3 = _results()["minimal_thermostat"]
    assert t3["classification"] == "endogenous_regulated"
    assert t3["minimal_parameters"] == {
        "min_sensor_values": 2,
        "min_controller_memory_states": 1,
        "min_actions_used": 2,
        "memoryless_sufficient": True,
    }
    scan = t3["memoryless_scan"]
    assert scan["partitions_scanned"] == 5
    assert scan["policies_scanned"] == 22
    assert scan["valid_policies_total"] == 4
    valid_by_partition = {
        tuple(tuple(b) for b in e["partition"]): e["n_valid"]
        for e in scan["per_partition"]
    }
    assert valid_by_partition[((0,), (1, 2))] == 1
    assert valid_by_partition[((0, 2), (1,))] == 1
    assert valid_by_partition[((0,), (1,), (2,))] == 2
    assert valid_by_partition[((0, 1), (2,))] == 0
    assert valid_by_partition[((0, 1, 2),)] == 0
    assert t3["required_action_compatibility"][
        "min_sensor_cells_for_compatibility"
    ] == 2
    assert all(
        r["valid_policies_total"] == 0 for r in t3["ablations"]["single_action"]
    )
    assert (
        t3["ablations"]["action_independent_delta"]["valid_policies_total"] == 0
    )
    assert t3["ablations"]["no_refusal_baseline"]["valid_policies_total"] == 0
    witness = t3["canonical_witness"]
    spec = witness["spec_record"]
    assert spec["invariance_all_D"]["checks"] == 14
    assert spec["invariance_all_D"]["violations"] == 0
    assert spec["invariance_nominal"]["checks"] == 3
    assert spec["invariance_excess"]["checks"] == 3
    assert spec["restore_from_damage"]["checks"] == 7
    assert spec["restore_from_damage"]["violations"] == 0
    assert spec["damage_at_times"]["checks"] == 21
    assert spec["damage_at_times"]["violations"] == 0
    assert all(v["holds"] for v in spec.values() if isinstance(v, dict))


# ---------------------------------------------------------------------------
# Memory necessity and exogenous separation
# ---------------------------------------------------------------------------


def test_memory_necessity():
    mem = _results()["memory_necessity"]
    assert mem["classification"] == "memory_required_under_declared_sensor"
    assert mem["declared_partition_memoryless"]["n_policies"] == 4
    assert mem["declared_partition_memoryless"]["n_valid"] == 0
    assert mem["declared_partition_memory2"]["controllers_scanned"] == 256
    assert mem["declared_partition_memory2"]["controller_space_size"] == 256
    assert mem["declared_partition_memory2"]["n_valid"] == 8
    assert mem["declared_partition_memory2"]["canonical_witness"] is not None
    const = mem["constant_sensor_exhaustive_up_to_3"]
    assert const["1"] == {"controllers_scanned": 2, "valid": 0}
    assert const["2"] == {"controllers_scanned": 16, "valid": 0}
    assert const["3"] == {"controllers_scanned": 216, "valid": 0}
    minimality = mem["minimality"]
    assert minimality["declared_partition_min_memory_states"] == 2
    assert minimality["all_partitions_min_sensor_cells_memoryless"] == 2
    assert minimality["declared_partition_refinement_memoryless_min_cells"] == 3
    assert [[0], [1], [2]] in minimality["memoryless_working_partitions"]
    # validate the canonical 2-state memory witness directly
    plant = models.memory_necessity_plant()
    witness = mem["declared_partition_memory2"]["canonical_witness"]
    ctrl = core.Controller(
        n_mem=witness["n_mem"],
        c0=witness["c0"],
        mu=tuple(tuple(r) for r in witness["mu"]),
        lam=tuple(tuple(r) for r in witness["lam"]),
    )
    part = models.MEMORY_DECLARED_PARTITION
    rec = models._memory_spec(plant, part, ctrl)
    assert rec["holds"] is True


def test_exogenous_separation():
    exo = _results()["exogenous_separation"]
    const = exo["endogenous_constant_sensor_exhaustive"]
    assert const["1"] == {"controllers_scanned": 2, "valid": 0}
    assert const["2"] == {"controllers_scanned": 16, "valid": 0}
    assert const["3"] == {"controllers_scanned": 216, "valid": 0}
    assert exo["open_loop_clocked_sequences"] == {
        "sequences_scanned": 16,
        "valid": 0,
    }
    notify = exo["exogenous_notification_policy"]
    assert notify["valid"] is True
    assert len(notify["per_damage_time"]) == 3
    for rec in notify["per_damage_time"]:
        assert rec["restores_target"] is True
        assert rec["final_state"] == "target"
        assert rec["actions"].count(1) == 1
    assert exo["sensor_refinement"]["min_sensor_cells_memoryless"] == 2
    assert [[0], [1, 2]] in exo["sensor_refinement"]["two_cell_valid_partitions"]


def test_persistence_only_and_rv_plant():
    persist = _results()["persistence_only_separation"]
    assert persist["nominal_invariance"]["holds"] is True
    assert persist["nominal_invariance"]["checks"] == 3
    assert persist["excess_invariance"]["holds"] is False
    assert persist["excess_invariance"]["violations"] == 3
    assert persist["restore_from_damage"]["holds"] is False
    assert persist["restore_from_damage"]["violations"] == 7
    assert persist["one_step_nominal_admissible_actions"]["off_target"] == []
    assert persist["classification"] == {
        "persistence_only_nominal": True,
        "overgrowth_resistant": False,
        "damage_restorable": False,
        "endogenous_homeostatic": False,
    }

    rvp = _results()["rv_plant_witness"]
    assert rvp["requisite_variety"]["tau_hitting_number"] == 2
    assert rvp["requisite_variety"]["disjoint_required_actions_at_states_1_2"] is True
    assert rvp["minimality"] == {
        "min_sensor_cells": 2,
        "min_actions_used": 2,
        "min_memory_states": 1,
        "memoryless_sufficient": True,
    }
    scan = rvp["memoryless_all_partitions_scan"]
    assert scan["partitions_scanned"] == 5
    assert scan["valid_policies_total"] == 4
    assert all(r["valid_policies_total"] == 0 for r in rvp["single_action_restrictions"])


# ---------------------------------------------------------------------------
# Obstructions and Rule-184 conservation
# ---------------------------------------------------------------------------


def test_obstructions():
    obs = _results()["obstructions"]
    cons = obs["conservation"]
    assert cons["obstruction_holds"] is True
    assert cons["conservation"]["checks"] == 8
    assert cons["conservation"]["violations"] == 0
    assert cons["conservation"]["conserved"] is True
    assert cons["controlled_reachable_from_damage_image"] == ["q1a", "q1b"]
    assert cons["target_reachable_from_damage_image"] is False
    assert cons["all_memoryless_policies_restore"]["valid_policies_total"] == 0
    assert cons["all_memoryless_policies_restore"]["policies_scanned"] == 94

    mono = obs["monotonicity"]
    assert mono["obstruction_holds"] is True
    assert mono["monotone_nondecreasing_under_excess"]["checks"] == 8
    assert mono["monotone_nondecreasing_under_excess"]["violations"] == 0
    assert mono["forced_growth_below_cap"] == {
        "checks": 6,
        "violations": 0,
        "holds": True,
    }
    assert (
        mono["target_invariance_under_excess_all_memoryless"]["valid_policies_total"]
        == 0
    )

    ej = obs["universal_ejection"]
    assert ej["obstruction_holds"] is True
    assert ej["universal_ejection_witness"]["witness_exists"] is True
    assert ej["universal_ejection_witness"]["action_checks"] == 3
    assert ej["all_memoryless_policies_invariant"]["valid_policies_total"] == 0
    assert ej["all_memoryless_policies_invariant"]["policies_scanned"] == 57

    reset = obs["transitive_reset"]
    assert reset["obstruction_holds"] is True
    assert reset["reset_map_verification"] == {
        "checks": 18,
        "violations": 0,
        "holds": True,
    }
    assert reset["all_memoryless_policies_invariant"]["valid_policies_total"] == 0

    act = obs["actuator_authority"]
    assert act["obstruction_holds"] is True
    assert act["controlled_reachable_from_damage_image"] == ["damaged"]
    assert act["target_reachable_from_damage_image"] is False
    assert act["all_memoryless_policies_restore"]["valid_policies_total"] == 0
    assert act["all_memoryless_policies_restore"]["policies_scanned"] == 6


def test_rule184_conservation():
    cert = _results()["obstructions"]["rule184_conservation"]
    assert cert["rule"] == 184
    assert cert["ring_n"] == 12
    assert cert["background_word"] == "01"
    assert cert["spatial_period_p"] == 2
    assert cert["background_pure_shift"] is True
    assert cert["shift_s_raw"] == 1
    assert cert["shift_s_signed"] == 1
    assert cert["temporal_period_L"] == 2
    assert cert["conservation_checks"] == 4096
    assert cert["conservation_violations"] == 0
    assert cert["particle_number_conserved"] is True
    assert cert["background_popcount"] == 6
    assert cert["damage_trials_count"] == 12
    assert cert["damage_trials_popcount_change"] == 12
    for trial in cert["damage_trials"]:
        assert trial["damaged_popcount"] in (5, 7)
        assert trial["target_reachable_by_evolution"] is False
    # direct recomputation of a small prefix
    assert core.eca_popcount(core.eca_ring_step(184, 0b101010101010, 12)) == 6


# ---------------------------------------------------------------------------
# Two-state plant scan
# ---------------------------------------------------------------------------


def test_plant_scan_2state():
    scan = _results()["plant_scan_2state"]
    c = scan["counters"]
    assert c["tables"] == 256
    assert c["valid_memoryless_const"] == 31
    assert c["valid_memoryless_identity"] == 49
    assert c["valid_memory2_const"] == 31
    assert c["valid_memory2_identity"] == 49
    assert c["valid_memoryless_any"] == 49
    assert c["valid_memory2_any"] == 49
    assert c["sensor_needed_const_fails_identity_works"] == 18
    assert c["memory_needed_identity_sensor"] == 0
    assert c["impossible_under_all_scanned"] == 207
    assert scan["controller_space_sizes"] == {
        "n_mem=1_n_y=1": 2,
        "n_mem=1_n_y=2": 4,
        "n_mem=2_n_y=1": 16,
        "n_mem=2_n_y=2": 256,
    }


# ---------------------------------------------------------------------------
# Round-14 Rule-54 provenance
# ---------------------------------------------------------------------------


def test_rule54_provenance():
    rp = _results()["rule54_provenance"]
    assert rp["available"] is True
    assert all(rp["checks"].values())
    assert rp["background"] == {
        "words": ["1000", "1101", "0010", "0111"],
        "spatial_period_p": 4,
        "temporal_period_L": 4,
        "pure_shift_s": None,
        "pure_shift_applicable": False,
        "F_of_1000": "1101",
    }
    assert rp["catalog"]["named_class_count"] == 14
    assert rp["catalog"]["orders_present"] == list(range(2, 13))
    assert all(v == 4 for v in rp["catalog"]["periods"].values())
    assert rp["A4_witness"]["period"] == 4
    assert rp["A4_witness"]["component_counts"] == [4, 4, 4, 4]
    assert rp["A4_witness"]["defect_counts"] == [4, 5, 4, 5]
    assert rp["resource_growth"]["totals"] == {
        "checks": 255,
        "success": 255,
        "failures": [],
    }
    dmg = rp["A4_component_damage_phase0"]
    assert dmg["all_alone_outcomes_A3"] is True
    assert dmg["repair_success_to_target_total"] == 118
    assert dmg["repair_trials_total"] == 118
    assert dmg["M_success_total"] == 58
    assert dmg["P_success_total"] == 60
    assert rp["resource_growth"]["rows_of_interest"]["A4->A5"] == {
        "M_success": 14,
        "M_total": 14,
        "P_success": 15,
        "P_total": 15,
    }
    assert rp["sustained_protocols"]["all_M"]["ok"] is True
    assert rp["sustained_protocols"]["alternating_MP"]["ok"] is True
    assert rp["negative_control_rule184"] == {
        "checks": 126,
        "failures": [],
        "note": "single-cell flips change particle number and cannot return to the same ring class",
    }
    # prior provenance hash matches committed file
    entries = {
        e["path"]: e for e in _results()["prior_provenance"]
    }
    key = "experiments/round14_competitive_hunt/data/results.json"
    assert entries[key]["exists"] is True
    assert entries[key]["sha256"] == _sha256(ROOT / key)


# ---------------------------------------------------------------------------
# Theorems and classification ledger
# ---------------------------------------------------------------------------


def test_theorem_ledger_and_classification():
    results = _results()
    theorem_ids = [t["id"] for t in results["theorems"]]
    assert theorem_ids == [f"T{i}" for i in range(1, 19)]
    for t in results["theorems"]:
        assert t["status"] in ALLOWED_STATUSES
        assert t["statement"].strip()
        assert t["hypotheses"]
    ledger = results["classification_ledger"]
    assert len(ledger) == 11
    by_id = {entry["model_id"]: entry for entry in ledger}
    assert by_id["minimal_thermostat"]["classification"] == "endogenous_regulated"
    assert by_id["persistence_only"]["classification"] == "persistence_only"
    assert by_id["memory_necessity"]["classification"] == (
        "memory_required_under_declared_sensor"
    )
    assert by_id["exogenous_separation"]["classification"][
        "with_external_damage_notification"
    ] == "exogenous_controlled"
    for obstacle in (
        "conservation_obstruction",
        "monotonicity_obstruction",
        "universal_ejection",
        "transitive_reset",
        "actuator_authority_failure",
    ):
        assert by_id[obstacle]["obstruction_holds"] is True
    # every check item name unique and passes
    names = [i["name"] for i in results["checks"]["items"]]
    assert len(set(names)) == len(names)
    assert all(i["passed"] for i in results["checks"]["items"])
