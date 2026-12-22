"""Tests for Round-15 lane B3 (``cybernetic-requisite``).

Covers manifest/claims/schema/imports, deterministic recomputation, the exact
predicate truth table and concrete models, requisite-variety and good-regulator
scans, feedback/polarity/obstruction certificates, exogenous/endogenous
separation, sufficiency/composition, gauge/representation witnesses, the
bounded ECA panel classification and the Rule-54 general-cycle reproduction.
"""

from __future__ import annotations

import ast
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round15_cybernetic import core, criteria, obstructions, panel, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_cybernetic"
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
ALLOWED_STATUSES = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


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


def _model(model_id: str) -> dict:
    for m in _results()["criteria"]["concrete_models"]:
        if m["model_id"] == model_id:
            return m
    raise KeyError(model_id)


# ---------------------------------------------------------------------------
# Manifest, schema, claims, determinism, conventions
# ---------------------------------------------------------------------------


def test_manifest_schema_and_hashes():
    m = _manifest()
    assert m["lane"] == "round15_cybernetic"
    assert m["owner"] == "round15-cybernetic"
    assert m["round"] == 15
    assert m["results_file"] == "data/results.json"
    assert m["command"] == "python3 -m experiments.round15_cybernetic.run_all"
    assert m["test_command"] == "python3 -m pytest -q tests/test_round15_cybernetic.py"
    results_path = LANE / "data/results.json"
    assert m["results_sha256"] == _sha256(results_path)
    assert m["results_bytes"] == results_path.stat().st_size
    assert m["missing_source_files"] == []
    required = {
        "experiments/round15_cybernetic/__init__.py",
        "experiments/round15_cybernetic/core.py",
        "experiments/round15_cybernetic/criteria.py",
        "experiments/round15_cybernetic/obstructions.py",
        "experiments/round15_cybernetic/panel.py",
        "experiments/round15_cybernetic/run_all.py",
        "experiments/round15_cybernetic/notes.md",
        "experiments/round15_cybernetic/claims.tsv",
        "tests/test_round15_cybernetic.py",
    }
    assert required <= set(m["source_sha256"])
    for rel, digest in m["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == digest, rel
    assert m["check_failures"] == 0
    assert m["claim_count"] == 17
    assert m["theorem_count"] == 12


def test_results_schema_and_no_float():
    r = _results()
    assert r["lane"] == "round15_cybernetic"
    assert r["owner"] == "round15-cybernetic"
    assert r["round"] == 15
    assert isinstance(r["evidence_type"], str) and r["evidence_type"]
    assert r["checks"]["failed"] == 0
    assert r["checks"]["total"] == len(r["checks"]["items"]) > 80
    assert all(item["passed"] for item in r["checks"]["items"])
    assert r["summary"]["theorem_count"] == len(r["theorems"]) == 12
    assert len(r["gauge_witnesses"]) == 5
    assert not _has_float(r)
    text = json.dumps(r, sort_keys=True, separators=(",", ":"))
    assert core.canonical_json(r) == text


def test_claims_schema_and_content():
    rows = _claims()
    assert 12 <= len(rows) <= 18
    assert len(rows) == 17
    ids = [row["id"] for row in rows]
    assert len(set(ids)) == len(ids)
    assert all(row["owner"] == "round15-cybernetic" for row in rows)
    assert all(row["round"] == "15" for row in rows)
    for row in rows:
        assert row["status"] in ALLOWED_STATUSES, row["id"]
        for field in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert row[field].strip(), (row["id"], field)
    lowered = (LANE / "claims.tsv").read_text(encoding="utf-8").lower()
    assert "first thermostat in the universe" not in lowered
    assert "proof of actual life" not in lowered
    assert "is a living organism" not in lowered
    assert "physical thermostat" in lowered or "physical-thermostat" in lowered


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
    own = {"core", "criteria", "obstructions", "panel", "run_all"}
    for name in ("core.py", "criteria.py", "obstructions.py", "panel.py", "run_all.py"):
        tree = ast.parse((LANE / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] in allowed, (name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    assert node.module in own or node.module is None, (name, node.module)
                else:
                    assert node.module is not None
                    assert node.module.split(".")[0] in allowed, (name, node.module)


def test_conventions_and_definitions():
    r = _results()
    conv = r["conventions"]
    assert conv["eca_rule"] == "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1"
    assert "mu(c,sigma(x))" in conv["controller_loop"]
    assert conv["general_temporal_cycle_background"].count("1000") == 1
    d = r["definitions"]
    assert "X" in d["plant"]
    assert "no clock" in d["controller"]["endogenous"] or "no clock" in d["controller"]["endogenous"]
    assert d["requisite_variety_table"]["tau"]
    assert "FEEDBACK" in d["predicate_formulas"]
    assert r["limitations"]


# ---------------------------------------------------------------------------
# Core identities and predicate truth table
# ---------------------------------------------------------------------------


def test_core_eca_and_hitting_set_identities():
    assert core.rule_bit(54, 1, 1, 0) == (54 >> (4 + 2 + 0)) & 1
    bg = core.verify_pure_shift_background(170, "01")
    assert bg["p"] == 2 and bg["shift_s_raw"] == 1 and bg["shift_s_signed"] == 1 and bg["L"] == 2
    assert core.cyclic_components([0, 1, 4, 7], 8) == [(7, 3), (4, 1)]
    assert core.min_hitting_set_size([0b011, 0b110, 0b101]) == 2
    assert core.min_hitting_set_size([0b011, 0b110, 0b101, 0b000]) is None
    assert core.min_hitting_set_size([0b11, 0b11, 0b11, 0b11]) == 1
    assert len(core.partitions_of(4)) == 15
    assert len(core.partitions_of(3)) == 5


def test_truth_table_and_headline_ledger():
    r = _results()
    crit = r["criteria"]
    tt = crit["truth_table"]
    assert tt["assignments_total"] == 4096
    assert tt["admissible_models"] == 1020
    assert tt["inadmissible_models"] == 3076
    assert tt["ordered_pairs"] == 306
    assert tt["valid_implication_count"] == 36
    assert tt["non_implication_count"] == 270
    assert crit["concrete_model_count"] == 10
    assert crit["axiom_violations_total"] == 0
    ledger = crit["headline_ledger"]
    assert ledger["entry_count"] == 44
    assert ledger["valid_entries"] == 23
    assert ledger["invalid_entries"] == 21
    assert ledger["invalid_covered_by_concrete"] == 21
    assert ledger["all_invalid_covered"] is True
    assert ledger["all_valid_no_concrete_violation"] is True
    assert all(entry["status"] != "invalid_uncovered" for entry in ledger["entries"])


def test_predicate_formulas_directly():
    base = {
        "INTERNAL": True,
        "SENSOR": True,
        "ACTUATOR": True,
        "MEMORY": False,
        "SETPOINT": True,
        "PERSIST": True,
        "RESTORE": True,
        "OVERGROWTH_RESIST": True,
        "FLUCT_PERSIST": True,
        "REQUISITE": True,
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    p = core.evaluate_predicate_formulas(base)
    assert p["FEEDBACK"] and p["ENDOGENOUS"] and p["MAINTAIN"] and p["HOMEOSTATIC_REGULATION"]
    assert not p["EXOGENOUS"] and not p["PERSIST_ONLY"]
    assert core.semantic_axiom_violations(p) == []
    base2 = dict(base, INTERNAL=False, SENSOR=False, ACTUATOR=False, RESTORE=False, OVERGROWTH_RESIST=False, FLUCT_PERSIST=False)
    p2 = core.evaluate_predicate_formulas(base2)
    assert p2["PERSIST_ONLY"] and not p2["ENDOGENOUS"] and not p2["HOMEOSTATIC_REGULATION"]


def test_concrete_model_vectors_and_separations():
    row = {
        k: _model(k)["predicates"]
        for k in (
            "m_thermostat",
            "m_memory_required",
            "m_structure_only",
            "m_wrong_polarity",
            "m_one_action",
            "m_exogenous_scripted",
            "m_ca_rule54_uptake",
        )
    }
    t = row["m_thermostat"]
    assert t["HOMEOSTATIC_REGULATION"] and t["MAINTAIN"] and t["REQUISITE"] and t["FEEDBACK"]
    assert not t["MEMORY"] and not t["EXT_CONTROL_PRESENT"]
    mem = row["m_memory_required"]
    assert mem["MEMORY"] and mem["RESTORE"] and not mem["HOMEOSTATIC_REGULATION"]
    mem_model = _model("m_memory_required")
    assert mem_model["specs"]["memoryless_scan"]["valid"] == 0
    assert mem_model["specs"]["memory2_scan"]["valid"] == 8
    assert mem_model["specs"]["memory2_scan"]["controllers_scanned"] == 256
    st = row["m_structure_only"]
    assert st["PERSIST"] and st["RESTORE"] and st["OVERGROWTH_RESIST"] and st["FLUCT_PERSIST"]
    assert not st["FEEDBACK"] and not st["ENDOGENOUS"] and st["MAINTAIN"] and not st["HOMEOSTATIC_REGULATION"]
    wr = row["m_wrong_polarity"]
    assert wr["FEEDBACK"] and wr["ENDOGENOUS"] and wr["REQUISITE"]
    assert not wr["RESTORE"] and not wr["OVERGROWTH_RESIST"]
    one = row["m_one_action"]
    assert one["PERSIST"] and one["RESTORE"] and not one["OVERGROWTH_RESIST"] and not one["REQUISITE"]
    ex = row["m_exogenous_scripted"]
    assert ex["EXOGENOUS"] and ex["EXT_CONTROL_PRESENT"] and ex["EXT_CONTROL_REQUIRED"]
    assert not ex["FEEDBACK"] and not ex["ENDOGENOUS"] and not ex["RESTORE"]
    assert _model("m_exogenous_scripted")["specs"]["restore_with_external"]["holds"] is True
    ca = row["m_ca_rule54_uptake"]
    assert ca["FEEDBACK"] and ca["ENDOGENOUS"] and not ca["HOMEOSTATIC_REGULATION"]
    ca_model = _model("m_ca_rule54_uptake")
    assert ca_model["specs"]["response_table"]["off"]["supply"] == 1
    assert ca_model["specs"]["response_table"]["on"]["supply"] == 0


# ---------------------------------------------------------------------------
# Requisite variety / good regulator
# ---------------------------------------------------------------------------


def test_requisite_variety_scan():
    scan = _results()["requisite_variety_scan"]
    t = scan["totals"]
    assert scan["all_checks_passed"] is True
    assert scan["mismatch_count"] == 0
    assert scan["faithful_good_violations"] == 0
    assert t["tables"] == 5050
    assert t["empty_admissible"] == 2126
    assert t["regulator_tables"] == 2924
    assert t["valid_policies_scanned"] == 22964
    assert t["policy_formula_verified"] == 2924
    assert t["min_used_actions_equals_tau"] == 2924
    assert t["min_sensor_cells_equals_tau"] == 2924
    assert t["tau_eq_d_iff_pairwise_disjoint"] == 2924
    assert t["pairwise_compatible_but_joint_empty"] == 66
    assert scan["tau_histogram"] == {"1": 994, "2": 1792, "3": 138}
    assert t["good_partitions_total"] == 25185
    assert t["faithful_partitions_total"] == 5773
    assert t["good_but_not_faithful_partitions"] == 19412
    assert t["constant_regulator_good_tables"] == 994
    helly = scan["helly_witnesses"][0]
    sets = [set(s) for s in helly["admissible_sets"]]
    assert helly["tau"] == 2
    assert all(sets[i] & sets[j] for i in range(3) for j in range(i + 1, 3))
    assert not (sets[0] & sets[1] & sets[2])
    witness = scan["good_not_faithful_witness"]
    assert witness is not None
    assert witness["admissible_sets"] == [[0, 1], [0]]
    assert witness["partition"] == [[0, 1]]
    assert witness["response_classes"] == [[0], [1]]
    cw = scan["constant_regulator_good_witness"]
    assert cw is not None and cw["admissible_sets"] == [[0], [0]]


def test_good_regulator_separations():
    models = {m["model_id"]: m["predicates"] for m in _results()["criteria"]["concrete_models"]}
    assert models["m_wrong_polarity"]["FEEDBACK"] is True
    assert models["m_wrong_polarity"]["RESTORE"] is False
    assert models["m_exogenous_scripted"]["EXOGENOUS"] is True
    assert models["m_exogenous_scripted"]["FEEDBACK"] is False
    assert models["m_structure_only"]["MAINTAIN"] is True
    assert models["m_structure_only"]["ENDOGENOUS"] is False
    t5 = next(t for t in _results()["theorems"] if t["id"] == "T5")
    assert all(t5["checks"].values())


# ---------------------------------------------------------------------------
# Feedback / obstructions / exogenous / sufficiency / gauges
# ---------------------------------------------------------------------------


def test_feedback_and_polarity():
    fb = _results()["feedback_and_polarity"]
    assert fb["partitions_scanned"] == 5
    assert fb["valid_policies_total"] == 4
    assert fb["min_sensor_cells_for_valid"] == 2
    assert fb["used_action_counts"] == [2]
    assert fb["polarity"] == {
        "valid_with_required_polarity": 4,
        "valid_with_wrong_polarity": 0,
        "required": "refuse at target under excess; uptake at below under supply",
    }
    assert all(v == 0 for v in (r["valid_policies"] for r in fb["single_action_ablations"]))
    assert fb["action_independent_ablation_valid"] == 0
    assert fb["requisite_characterization"]["tau"] == 2
    assert all(fb["checks"].values())


def test_obstruction_certificates():
    o = _results()["obstruction_certificates"]
    assert o["rule184_conservation"]["proved"] is True
    assert o["rule184_conservation"]["local_checks"] == 8
    assert o["rule184_conservation"]["ring_states_checked"] == 510
    assert o["rule184_conservation"]["ring_failures"] == []
    assert o["conservation_obstruction"]["proved"] is True
    assert o["conservation_obstruction"]["valid_policies"] == 0
    assert o["conservation_obstruction"]["policies_scanned"] == 94
    assert o["conservation_obstruction"]["controlled_reachable_from_damage"] == [1, 2]
    assert o["monotonicity_obstruction"]["proved"] is True
    assert o["monotonicity_obstruction"]["valid_policies"] == 0
    assert o["monotonicity_obstruction"]["excess_invariance_checks"] == 188
    ue = o["universal_ejection"]
    assert ue["proved"] is True
    assert ue["memoryless_policies_scanned"] == 22 and ue["memoryless_valid"] == 0
    assert ue["two_state_mealy"] == {
        "constant": {"controllers_scanned": 16, "valid": 0},
        "identity": {"controllers_scanned": 4096, "valid": 0},
    }
    assert o["actuator_authority"]["proved"] is True
    assert o["actuator_authority"]["policies_scanned"] == 6
    assert all(v == {"checks": 126, "failures": 0} for v in o["eca_negative_controls"].values())


def test_exogenous_separation():
    exo = _results()["exogenous_separation"]
    assert all(exo["checks"].values())
    assert exo["endogenous_constant_sensor_scan"] == {
        "1": {"controllers_scanned": 2, "valid": 0},
        "2": {"controllers_scanned": 16, "valid": 0},
        "3": {"controllers_scanned": 216, "valid": 0},
    }
    assert exo["open_loop_clocked"] == {"T": 4, "sequences_scanned": 16, "valid": 0}
    info = exo["external_notification_policy"]
    assert info["external_bits_per_step"] == 1
    assert info["minimal_external_information_bits"] == 1
    assert info["valid"] is True
    assert all(row["restores_target"] for row in info["rows"])
    ref = exo["sensor_refinement"]
    assert ref["min_sensor_cells_memoryless"] == 2
    assert sorted(ref["two_cell_working_partitions"]) == ["[[0, 2], [1]]", "[[0], [1, 2]]"]
    alias = exo["scripted_alias"]
    assert alias["same_observed_trajectory"] is True
    assert alias["endogenous_repairs_heldout_damage"] is True
    assert alias["script_repairs_heldout_damage"] is False


def test_sufficiency_and_composition():
    sc = _results()["sufficiency_composition"]
    assert sc["all_checks_passed"] is True
    p = sc["product"]
    assert p["states"] == 9 and p["disturbances"] == 9 and p["actions"] == 4
    assert p["product_controller_cells"] == 4
    assert p["all_hold"] is True
    assert sc["cycle_criterion"]["small_map_checks"] == 202
    assert sc["cycle_criterion"]["mismatches"] == 0
    assert sc["cycle_criterion"]["proved"] is True
    assert sc["thermostat_recovery_subset"]["enters_target_and_stays"] is True


def test_gauge_witnesses():
    gs = _results()["gauge_witnesses"]
    assert len(gs) == 5
    for g in gs:
        assert g.get("checks")
        assert all(bool(v) for v in g["checks"].values()), g["id"]
    r170 = gs[0]
    assert r170["background"]["p"] == 2
    assert r170["background"]["shift_s_raw"] == 1
    assert r170["background_failures"] == 0
    assert r170["defect_counts"] == [2, 2, 2, 2, 2, 2, 2]
    assert all(t["commutes"] for t in r170["translation_gauge"])
    assert all(t["raw_hash_differs"] for t in r170["translation_gauge"])
    assert all(t["canonical_hash_equal"] for t in r170["translation_gauge"])
    assert all(t["target_invariant"] for t in r170["translation_gauge"])
    assert r170["temporal_origin"]["matches_shifted_tail"] is True
    assert r170["window_sensitivity"]["full_window_target"] is True
    assert r170["window_sensitivity"]["narrow_window_0_2_target"] is False
    assert r170["background_phase_sensitivity"]["phase_dependent"] is True
    assert r170["readout_target_class_flip"]["defect_count_2_target_holds"] is True
    assert r170["readout_target_class_flip"]["exact_row_equals_seed_holds"] is False
    rel = gs[1]
    assert rel["action_relabeling"]["spec_holds_equal"] is True
    assert rel["action_relabeling"]["plant_hash_differs"] is True
    assert rel["memory_relabeling"]["controller_hash_differs"] is True
    assert rel["memory_relabeling"]["behavior_preserved"] is True
    assert rel["memory_relabeling"]["behavior_checks"] == 9
    flip = gs[3]
    assert flip["PERSIST_fine"] is False and flip["PERSIST_coarse"] is True
    assert gs[4]["checks"]["heldout_diverges"] is True


# ---------------------------------------------------------------------------
# Panel and Rule-54
# ---------------------------------------------------------------------------


def test_panel_classification():
    p = _results()["panel"]
    assert len(p["rule_results"]) == 15
    assert p["background_exact_match_count"] == 15
    assert p["axiom_violations_total"] == 0
    assert p["category_counts"] == {
        "conditional_response_not_homeostatic": 10,
        "persistence_only": 2,
        "non_regulating": 3,
    }
    assert p["category_counts"].get("endogenous_homeostatic_candidate", 0) == 0
    by_rule = {r["rule"]: r for r in p["rule_results"]}
    for rule in (0, 255, 8):
        assert by_rule[rule]["category"] == "non_regulating"
    for rule in (170, 204):
        assert by_rule[rule]["category"] == "persistence_only"
        assert by_rule[rule]["predicates"]["ACTUATOR"] is False
        assert by_rule[rule]["predicates"]["REQUISITE"] is False
        assert by_rule[rule]["predicates"]["PERSIST"] is True
    assert all(r["axiom_violations"] == [] for r in p["rule_results"])
    assert all(r["background_matches_stage_a"] and all(r["background_matches_stage_a"].values()) for r in p["rule_results"])
    controls = _results()["panel_negative_controls"]
    assert set(controls) == {"0", "184", "204", "255"}
    assert all(v["failures"] == 0 for v in controls.values())


def test_rule54_general_cycle():
    r = _results()["rule54_general_cycle"]
    bg = r["background"]
    assert bg["spatial_period_p"] == 4 and bg["temporal_period_L"] == 4
    assert bg["pure_shift_applicable"] is False
    assert bg["F_of_1000"] == "1101"
    assert bg["background_failures"] == 0
    assert r["provenance_matched_orders"] == 11
    assert r["provenance_compared_orders"] == 11
    a4 = r["a4_witness"]
    assert a4["matches_stage_a"] is True
    assert a4["period"] == 4
    assert a4["component_counts"] == [4, 4, 4, 4]
    assert a4["defect_counts"] == [4, 5, 4, 5]
    assert a4["rows_sha256"] == "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    assert a4["key_sha256"] == "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"
    up = r["uptake"]
    assert up["trials"] == 286 and up["growth"] == 286
    assert up["same_order_refusals"] == 0 and up["other"] == 0 and up["capped"] == 0
    assert up["unconditional_safe_uptake"] is True
    de = r["deletion"]
    assert de["trials"] == 30
    assert de["interior_total"] == 6 and de["interior_restored"] == 5
    assert de["boundary_total"] == 24 and de["boundary_restored"] == 0
    assert de["all_declared_damage_restored"] is False
    assert de["readout_alias_pairs_opposite_repair"] == 2
    ex = r["excess"]
    assert ex["overgrowth_resisted"] is False
    assert [rec["outcome"] for rec in ex["records"]] == ["A6", "A6"]
    assert r["fluctuation"]["all_pass"] is False
    flags = r["base_flags"]
    assert flags["ACTUATOR"] is False and flags["REQUISITE"] is False
    assert flags["PERSIST"] is True and flags["OVERGROWTH_RESIST"] is False
    assert r["category"] == "persistence_only"
    assert r["requisite_detail"]["observed_modes"] == ["uptake"]
    assert r["requisite_detail"]["tau"] == 2
    assert r["requisite_detail"]["holds"] is False
    assert r["axiom_violations"] == []


def test_provenance_hashes_recorded():
    prov = _results()["prior_provenance"]
    assert len(prov) == 6
    for key, entry in prov.items():
        assert entry["path"].startswith("experiments/round15_")
        assert len(entry["sha256"]) == 64
        assert entry["bytes"] > 0
        assert entry["parsed_as"].startswith("read-only data")
