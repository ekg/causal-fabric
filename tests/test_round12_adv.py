"""Tests for Round-12 adversarial lane C1 (closure-adv).

Fast checks: own physical primitives, AST import audit, committed manifest and
lightweight independent recomputations for A1, a stratified subset of the 544
Rule-110 entries, A3/A6 panel+bench, B1 Rule-110 sustained prefix, B2
conservation micro-searches, B3 truth table/panel predicates and B4 DAGs +
witness replays.  Heavy full-horizon certificates are executed by ``run_all``
and checked through committed results.json fields.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round12_adv import (
    closure_adv,
    conservation_adv,
    core,
    criteria_adv,
    run_all,
    sustained_adv,
)

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round12_adv"


def _load(name):
    return core.load_target(name)["data"]


def _committed():
    return json.loads((BASE / "data/results.json").read_text(encoding="utf-8"))


def test_core_primitives():
    assert core.rule_bit(110, 1, 1, 0) == 1
    assert core.rule_bit(110, 0, 1, 0) == 1
    assert core.rule_bit(54, 0, 0, 1) == 1
    assert core.reflected_rule(110) == 124
    assert core.reflected_rule(54) == 54
    assert core.reflected_rule(90) == 90
    assert core.shift_word("100", 1) == "010"
    # step_ring matches a direct truth-table loop for several rules/rings
    for rule in (0, 22, 30, 54, 90, 110, 170, 184, 204, 255):
        for n in (1, 2, 3, 5):
            mask = (1 << n) - 1
            for x in range(1 << n):
                direct = 0
                for i in range(n):
                    l = (x >> ((i - 1) % n)) & 1
                    c = (x >> i) & 1
                    h = (x >> ((i + 1) % n)) & 1
                    if core.rule_bit(rule, l, c, h):
                        direct |= 1 << i
                assert core.step_ring(x, rule, n) == direct & mask
    # de Bruijn nullities for k=1 known values
    rows, nvars = conservation_adv._debruijn_cycle_constraints(184, 1)
    assert nvars == 2
    assert conservation_adv._incremental_rank_mod(rows, nvars, conservation_adv.PRIME) in (0, 1, 2)


def test_ast_import_audit_clean():
    audit = run_all.ast_import_audit()
    assert audit["passed"] is True
    assert audit["forbidden_count"] == 0
    assert not any(
        imp.startswith("experiments.round12_")
        and not imp.startswith("experiments.round12_adv")
        for imp in audit["imports"]
    )


def test_manifest_and_results_consistent():
    results = _committed()
    manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    results_bytes = (BASE / "data" / "results.json").read_bytes()
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    assert manifest["lane"] == "round12-closure-adv"
    assert manifest["command"] == "python3 -m experiments.round12_adv.run_all"
    for rel, sha in manifest["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == sha
    assert manifest["missing_source_files"] == []
    assert results["lane"] == "round12-closure-adv"
    assert results["file_field_crosscheck_counts"]["total_mismatches"] == 0
    assert results["ast_import_audit"]["passed"] is True
    verdicts = {v["target_lane_or_object"]: v["verdict"] for v in results["verdict_ledger"]}
    assert verdicts["round12_closure_model"] == "replicated"
    assert verdicts["round12_rule110_closure"] == "replicated"
    assert verdicts["round12_conserved_bridge"] == "replicated_with_one_qualified_audit"
    assert verdicts["round12_cybernetic"] == "replicated"


def test_closure_model_replication():
    a1 = closure_adv.verify_closure_model(
        _load("round12_closure_model"),
        _load("round11_collisions"),
        _load("round11_conserved"),
        _load("round11_rule110_catalog"),
    )
    assert a1["mismatches"] == 0
    assert a1["own_collision_classes"] == 17 == a1["a1_collision_classes"]
    assert a1["mapping_row_field_failures"] == 0
    assert a1["collision_record_structural_failures"] == 0
    assert a1["round11_outcome_counts"] == {
        "emergent_resolved": 238, "annihilation": 96, "unresolved": 210
    }
    assert a1["realdata_count_rank"] == 7 and a1["realdata_count_nullity"] == 3
    assert a1["committed_basis_failures"] == 0
    assert a1["rule54_mirror_merge"] == {
        "without_reflection_equal": False, "with_reflection_equal": True
    }
    assert "q4_d_minus2_absent_from_catalog" not in a1["mismatch_examples"]


def test_rule110_direct_replay_stratified_subset():
    col = _load("round11_collisions")
    entries = col["rule110"]["collision_table"]["entries"]
    picks = []
    for kind in ("annihilation", "emergent_resolved", "unresolved"):
        idxs = [i for i, e in enumerate(entries) if e["outcome_kind"] == kind]
        picks.extend(idxs[:3])
    caps = _load("round12_rule110_closure")["caps"]
    stats = closure_adv.verify_round11_rule110_table(col, caps, entry_indices=picks)
    assert stats["entries"] == 9
    assert stats["onset_mismatches"] == 0
    assert stats["residual_cells_mismatches"] == 0
    assert stats["residual_span_mismatches"] == 0
    assert stats["classification_mismatches"] == 0
    assert stats["annihilation_mismatches"] == 0
    assert stats["unresolved_last_window_mismatches"] == 0


def test_rule110_closure_committed_counts():
    a2 = _load("round12_rule110_closure")
    run = a2["primary_closure_run"]
    assert run["rounds_run"] == 2
    assert run["history"][0]["species_before"] == 8
    assert run["history"][0]["species_after"] == 15
    assert run["history"][1]["species_after"] == 30
    assert run["status"]["primary"] == "non_closure"
    assert run["domain_escape_witness"]["domain_size"] == 68790
    assert a2["round11_exact_reproduction"]["exact_matches"] == 544
    res = _committed()["rule110_closure"]
    assert res["mismatches"] == 0
    assert res["round11_replay"]["classification_mismatches"] == 0
    assert res["round11_replay"]["own_classification_counts"] == {
        "emergent_resolved": 238, "annihilation": 96, "unresolved": 210
    }


def test_panel_and_bench_replication():
    a3 = closure_adv.verify_panel_and_bench(_load("round12_panel_closure"), _load("round12_bench"))
    assert a3["mismatches"] == 0
    assert a3["affine_rules"] == [0, 60, 90, 102, 170, 204, 255]
    assert a3["rule184_ring_states_checked"] == 510
    assert a3["rule184_ring_failures"] == 0
    assert a3["rule184_signed_charge_failures"] == 0
    assert a3["rule54_panel_reflection_classes"] == {"baseline": 5, "with_reflection": 3}
    assert {d["rule"] for d in a3["panel_vs_bench_disagreements"]} == {22, 45, 54}


def test_sustained_rule110_replication():
    r = sustained_adv.verify_rule110_sustained(
        _load("round12_sustained"), _load("round13_domain_sim"), _load("round11_collisions")
    )
    assert r["mismatches"] == 0
    assert r["recurrence_failures"] == 0
    assert r["negative_control_flip_575"] == {"mismatch_cells": 2, "t": 1}
    assert all(r["spot_hash_matches"].values()) and len(r["spot_hash_matches"]) == 4
    assert r["extended_sample_failures"] == 0
    # committed heavy Rule-54 full-horizon certificate consistency
    res = _committed()["sustained"]["rule54"]
    assert res["mismatches"] == 0
    assert res["tail"]["rows_checked"] == 9700 and res["tail"]["mismatches"] == 0
    assert res["prefix"]["rows_compared_outside_window"] == 213
    assert res["prefix"]["first_mismatch_any"] == 32


def test_conservation_replication():
    b2 = conservation_adv.verify_conservation(
        _load("round12_conserved_bridge"), _load("round11_collisions"), _load("round11_conserved")
    )
    assert b2["mismatches"] == 0
    assert b2["raw_spin_mismatches"] == 0
    assert b2["local_additive_mismatches"] == 0
    assert b2["open_block_checks"] == 27 and b2["open_block_failures"] == 0
    assert b2["rule184_ring"] == {"states_checked": 8190, "failures": 0}
    assert b2["rule184_superposition"]["failures"] == 0
    assert b2["kp_q1_counterexample"]["Q1_initial"] == 2
    assert b2["kp_q1_counterexample"]["Q1_next"] == 0
    assert b2["rule110_table"]["count_nullity"] == 3
    assert b2["rule110_table"]["count_velocity_nullity"] == 0
    assert b2["sausedo_solorio"]["zero_residual_relations"] == 76
    assert b2["sausedo_solorio"]["extra_inconsistent"] == {
        "B \u2295H \u2192Ebar": 4,
        "Bbar8 \u2295C1 \u2192A + 2 Ebar": 14,
        "C1 \u2295G \u21923A + F": -14,
        "C3 \u2295Ebar \u21922C1": -14,
    }
    assert b2["sausedo_solorio"]["velocity_moment_audit"]["replicated"] is False


def test_cybernetic_and_hierarchy_replication():
    b3 = criteria_adv.verify_cybernetic(
        _load("round12_cybernetic"), _load("round11_collisions"), _load("round12_bench")
    )
    assert b3["mismatches"] == 0
    assert b3["verdict_model_counts"] == {
        "vacuous": 64, "strong_closure": 1, "non_closure_foreign": 32,
        "hierarchy_bounded": 16, "weak_closure": 2, "undetermined_within_caps": 13,
    }
    assert b3["implication_count"] == 15
    assert b3["rule184_touching"]["1"]["defect_cells"] == 82
    b4 = criteria_adv.verify_hierarchy(
        _load("round12_hierarchy"), _load("round12_closure_model"),
        _load("round12_rule110_closure"), _load("round11_collisions"),
    )
    assert b4["mismatches"] == 0
    assert b4["rule54_round_widths"] == [7, 8, 26, 19]
    assert b4["rule54_round_depths"] == [1, 2, 3, 4]
    assert all(w["match"] for w in b4["witness_replays"])
    assert b4["A1_mapping_gap"]["A1_mapping_contains_R54_N01"] is False
    assert b4["H_ALIAS_01"]["source_inspection_ignores_rule_background"] is True


def test_cross_lane_namespace_witnesses():
    ns = closure_adv.canonical_id_namespaces(
        _load("round12_closure_model"), _load("round12_rule110_closure"),
        _load("round12_panel_closure"), _load("round12_bench"),
        _load("round12_sustained"), _load("round12_cybernetic"),
    )
    assert ns["distinct_namespace_witnesses"] >= 7
    kin_110 = [w for w in ns["witnesses"] if w["kinematics"] == {"rule": 110, "q": 3, "d": 2, "width": 7}]
    assert kin_110
    ids = kin_110[0]["ids_by_lane"]
    assert ids["closure-model/rule110-closure/panel-closure"] == "R110-d0db176d2662"
    assert ids["bench/cybernetic"] == "R110-5ae936beac9d"
