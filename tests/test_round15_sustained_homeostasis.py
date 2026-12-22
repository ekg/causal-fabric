"""Tests for Round-15 lane ``sustained-homeostasis``.

Covers schema/provenance/manifest, claims ledger, Rule-54 independent
reproduction and obstruction, construct primitive/rule-table reproduction,
organization/schedule declarations, certified local lookup and event-driven
prediction (including a monkeypatch guard against lattice stepping in the
prediction path), long-horizon recurrence/spot certificate, internal-state
probes, overgrowth resistance, negative controls, cost accounting and scope.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round15_sustained_homeostasis import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_sustained_homeostasis"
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
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        assert len(cells) == 9, line
        rows.append(dict(zip(CLAIMS_HEADER, cells)))
    return rows


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_schema_manifest_and_checks():
    res = _results()
    man = _manifest()
    assert res["lane"] == "round15_sustained_homeostasis"
    assert res["owner"] == "round15-sustained-homeostasis"
    assert res["round"] == 15
    assert res["command"] == run_all.COMMAND
    assert res["checks"]["total"] == 33
    assert res["checks"]["failed"] == 0
    assert len(res["checks"]["items"]) == 33
    assert all(c["passed"] for c in res["checks"]["items"])
    assert man["lane"] == "round15_sustained_homeostasis"
    assert man["owner"] == "round15-sustained-homeostasis"
    assert man["round"] == 15
    assert man["results_file"] == "data/results.json"
    assert man["command"] == run_all.COMMAND
    assert man["test_command"] == run_all.TEST_COMMAND
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == man["results_sha256"]
    assert len(raw) == man["results_bytes"]
    assert set(man["source_sha256"]) == set(run_all.SOURCE_FILES)
    for rel, sha in man["source_sha256"].items():
        assert sha == _sha256(ROOT / rel), rel
    assert "witness_summary" in res
    assert res["cost_accounting"]["coordinates_separate"] is True
    # Source hygiene: no sibling-lane imports in this lane's implementation.
    for rel in (
        "experiments/round15_sustained_homeostasis/core.py",
        "experiments/round15_sustained_homeostasis/run_all.py",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "from experiments.round15_rule54_thermostat" not in text
        assert "from experiments.round15_competitive_thermostat" not in text
        assert "round15_rule54_thermostat import" not in text
        assert "round15_competitive_thermostat import" not in text
        assert "import random" not in text
        assert "import time" not in text


def test_claims_ledger():
    claims = _claims()
    assert 10 <= len(claims) <= 15
    assert len({c["id"] for c in claims}) == len(claims)
    for c in claims:
        assert c["id"].isdigit() and not c["id"].startswith("R15")
        assert c["status"] in ALLOWED_STATUSES
        assert c["owner"] == "round15-sustained-homeostasis"
        assert c["round"] == "15"
        assert all(
            c[k].strip()
            for k in (
                "claim",
                "evidence",
                "source",
                "assumptions",
                "strongest_objection",
            )
        )
        assert "\t" not in c["claim"]
    joined = " ".join(c["claim"] for c in claims).lower()
    for needle in (
        "rule-54",
        "construct",
        "sustained",
        "homeostas",
        "refus",
        "overgrowth",
        "obstruction",
        "refuted",
    ):
        assert needle in joined, needle
    assert "first thermostat in the universe" not in joined


def test_prior_provenance():
    res = _results()
    prov = res["prior_provenance"]
    for rel, rec in prov["files"].items():
        path = ROOT / rel
        assert rec["sha256"] == _sha256(path)
        assert rec["bytes"] == path.stat().st_size
    extracted = prov["extracted_read_only"]
    r54 = extracted["rule54_thermostat"]
    assert r54["lane"] == "round15_rule54_thermostat"
    assert r54["background"]["F_of_1000"] == "1101"
    assert r54["background"]["pure_shift_applicable"] is False
    assert r54["stepper_verification"]["checks"] == 434
    assert r54["uptake_safe_totals"]["trials"] == 1040
    assert r54["uptake_safe_totals"]["raw_class_target"] == 1040
    assert r54["component_deletion_totals"] == {
        "deletions": 308,
        "restored_boundary_components": 0,
        "restored_framed_aligned": 108,
        "restored_interior_components": 108,
        "restored_raw_orbit": 108,
    }
    comp = extracted["competitive_thermostat"]
    assert comp["unconditioned_uptake_totals"]["checks"] == 1122
    assert comp["localized_refusal_scan_totals"]["REFUSAL_SAME"] == 0
    assert comp["localized_refusal_scan_totals"]["safe_injections"] == 2541
    assert comp["fixed_channel_supply"]["M"]["outcome_labels"] == [
        "A%d" % k for k in range(5, 15)
    ]
    prim = comp["construct_primitive"]
    assert prim["rule_table"]["rule_table_sha256"] == (
        "3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c"
    )
    assert prim["free_particle_motion"]["checks"] == 576
    r14 = extracted["round14_competitive_hunt"]
    assert r14["organization_witness_A4"]["cycle_rows_sha256"] == (
        "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    )


def test_rule54_independent_reproduction():
    res = _results()
    r54 = res["rule54_independent"]
    assert r54["background"]["background_failures"] == []
    assert r54["background"]["F_of_1000"] == "1101"
    assert r54["background"]["pure_shift_applicable"] is False
    assert r54["background"]["pure_shift_s"] is None
    assert r54["stepper_verification"]["checks"] == 434
    assert r54["stepper_verification"]["failures"] == []
    assert r54["A4"]["cycle_rows_sha256"] == (
        "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    )
    assert r54["A4"]["cycle_key_sha256"] == (
        "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"
    )
    assert r54["A4"]["component_counts"] == [4, 4, 4, 4]
    assert r54["A4"]["defect_counts"] == [4, 5, 4, 5]
    assert r54["A4_uptake_totals"] == {
        "trials": 114,
        "hits_A5_raw_orbit": 114,
        "refusal_same_order": 0,
    }
    assert r54["region_scan_A4_phase0"] == {
        "1": 33, "2": 0, "3": 16, "4": 0,
        "5": 1, "6": 0, "7": 0, "8": 0,
    }
    assert [r["raw_orbit_restored_count"] for r in r54["A5_component_deletion"]] == [
        1, 1, 1, 0
    ]
    assert all(
        r["restored_component_indices"] == ([2] if r["raw_orbit_restored_count"] else [])
        for r in r54["A5_component_deletion"]
    )
    assert all(r54["comparisons"].values())
    assert r54["bounded_rule54_verdict"]["status"] == "refuted"
    reps = r54["repeated_safe_supply"]
    assert [r["rounds_completed"] for r in reps] == [28, 29, 28]
    assert [r["final_order"] for r in reps] == [32, 33, 32]
    assert [r["trajectory_sha256"] for r in reps] == [
        "7fefd5661b411eecbee533513cab51623f562b329ff0dda3bf160e3d8b2cf488",
        "20b3f4fb815ebabb25c4fd19ca814d53accddd2af071109d3308404f33444433",
        "46ffbfe3dc978988f487921032174c46ea1083c4e05473502b80c07cac4b12af",
    ]
    # Live independent recomputation of A4 identity.
    cy4, st4, _ = core.build_domain_cycle(80, 4)
    assert core.rows_sha256(cy4, 80) == r54["A4"]["cycle_rows_sha256"]
    assert core.cycle_key_sha256(core.cycle_key(cy4, 80), 80) == r54["A4"]["cycle_key_sha256"]


def test_construct_rule_table_and_primitives():
    res = _results()
    sec = res["construct_independent"]
    live = core.construct_rule_table()
    assert live == sec["rule_table"]
    assert live["rule_table_sha256"] == (
        "3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c"
    )
    assert live["output_counts"] == {"0": 8015, "1": 4785, "2": 1792, "3": 1792}
    assert sec["background"]["spatial_period_p"] == 1
    assert sec["background"]["pure_shift_s"] == 0
    assert sec["background"]["signed_s"] == 0
    assert sec["background"]["temporal_period_L"] == 1
    assert sec["background"]["all_zero_fixed_rings"] == 4
    assert sec["free_particle_motion"] == {"checks": 576, "failures": []}
    assert sec["translation_covariance"] == {"checks": 25, "failures": []}
    assert sec["free_kinematics_scaling"]["failures"] == []
    assert sec["interaction_lookup"]["checks"] == 8
    assert sec["interaction_lookup"]["failures"] == []
    assert all(sec["comparisons"].values())
    # Live primitive probes.
    for n in (16, 24, 32, 40):
        assert core.construct_step(0, n) == 0
        tgt, _ = core.target_state(n)
        assert core.is_target(core.construct_step(tgt, n), n)
    n = 24
    for site in (0, 5, 23):
        x = core.C_P << (2 * site)
        for t in range(6):
            assert core.resource_cells(x, n) == [(site + t) % n]
            x = core.construct_step(x, n)


def test_schedule_and_organization():
    res = _results()
    sched = res["long_horizon_certificate"]["schedule"]
    assert sched["period"] == 50
    assert sched["events_per_block"] == 9
    assert sched["active_transient_rows_per_block"] == 33
    assert sched["event_windows_disjoint"] is True
    assert sched["resource_on_phases"] == [4, 9, 13, 17, 22, 35, 42]
    assert sched["resources_per_block"] == 11
    assert sched["P_resources_per_block"] == 6
    assert sched["M_resources_per_block"] == 5
    assert sched["damage_writes_per_block"] == 4
    live_sched = core.schedule_summary()
    assert live_sched == sched
    assert core.event_at_phase(0)["id"] == "overgrowth_add"
    assert core.active_event_at_row_phase(5)[0]["id"] == (
        "boundary_left_delete_P_repair"
    )
    assert core.active_event_at_row_phase(1) is None
    n = 24
    tgt, b = core.target_state(n)
    assert b == 8
    assert core.construct_word(tgt, n) == "........SSS............."
    assert core.is_target(tgt, n)
    assert core.internal_state_readout(tgt, n)["max_s_run"] == 3
    left = core.construct_set(tgt, b, core.C_BG)
    hole = core.construct_set(tgt, b + 1, core.C_BG)
    over = core.construct_set(tgt, b - 1, core.C_S)
    assert core.internal_state_readout(left, n)["max_s_run"] == 2
    assert core.internal_state_readout(hole, n)["n_runs"] == 2
    assert core.internal_state_readout(over, n)["max_s_run"] == 4


def test_event_lookup_and_predictor_no_lattice_stepping(monkeypatch):
    res = _results()
    sec = res["construct_independent"]
    lookup = core.event_patch_lookup()
    committed_lookup = {
        event: [{int(k): v for k, v in patch.items()} for patch in patches]
        for event, patches in sec["event_patch_lookup"].items()
    }
    assert {k: [dict(p) for p in v] for k, v in lookup.items()} == committed_lookup
    cert = sec["event_patch_lookup_certification"]
    assert set(cert) == {"16", "24", "32", "40"}
    assert all(r["rows_checked"] == 51 and r["mismatches"] == 0 for r in cert.values())

    # Prediction path must not call construct_step / construct_ring_step.
    def boom(*args, **kwargs):  # pragma: no cover - should never be called
        raise AssertionError("lattice stepping in prediction path")

    monkeypatch.setattr(core, "construct_step", boom)
    monkeypatch.setattr(core, "construct_ring_step", boom)
    n = 24
    spots = {s["t"]: s for s in res["long_horizon_certificate"]["spots"]}
    for t, s in spots.items():
        row = core.predict_row(t, n, lookup)
        assert core.construct_word(row, n) == s["row_word"]
        assert core.is_target(row, n) == s["is_target_class"]
        assert core.organization_intact(row, n) == s["organization_intact"]
    # Representative intermediate rows through T and other rings.
    for t in (0, 1, 2, 3, 4, 5, 6, 9, 11, 13, 15, 17, 19, 22, 32, 35, 41, 42, 48, 49, 50):
        assert core.predict_row(t, n, lookup) == core.predict_row(t + 50, n, lookup)
    for rn in (16, 24, 32, 40):
        assert core.predict_row(0, rn, lookup) == core.predict_row(50, rn, lookup)


def test_long_horizon_recurrence_and_base_block():
    res = _results()
    cert = res["long_horizon_certificate"]
    maint = cert["maintenance"]
    assert maint["T"] == 100000
    assert maint["T_verify"] == 2500
    assert maint["period"] == 50
    assert maint["blocks"] == 2000
    assert maint["base_block_return_X50_eq_X0"] is True
    assert maint["pre_event_target_checks"] == 9
    assert maint["event_recovery_checks"] == 9
    assert maint["prefix_rows_checked"] == 2501
    assert maint["prefix_mismatches"] == 0
    assert maint["full_direct_vs_prediction_rows"] == 100001
    assert maint["full_direct_vs_prediction_mismatches"] == 0
    assert maint["recurrence_checks"] == 99951
    assert maint["recurrence_failures"] == 0
    assert maint["spot_checks"] == 14
    assert maint["spot_mismatches"] == 0
    assert maint["block_boundaries_checked"] == 2000
    assert maint["block_boundary_rows_target_all"] is True
    assert maint["maintenance_verdict"] is True
    assert maint["main_direct_flags"]["target_rows"] == 34000
    assert maint["main_direct_flags"]["max_s_run_over_rows"] == 4
    assert maint["base_block_direct_sha256"] == (
        "006bb2c6efdd2e9e0aa4dc58b3b309b559770ff5b4eab743c097a37f97c6c920"
    )
    assert maint["base_block_direct_sha256"] == maint["base_block_prediction_sha256"]
    assert maint["full_horizon_direct_sha256"] == (
        "bf84c0d335a3649c608366c034d865ba94dea09609f129eafb4df8deb35ca90a"
    )
    assert maint["induction_certificate"]["base_block_return_exact"] is True
    assert maint["induction_certificate"]["status"] == "proved"
    # Live base-block direct evolution and recurrence.
    lookup = core.event_patch_lookup()
    n = 24
    rows, counts = core.run_direct(n, 50)
    assert counts["lattice_steps"] == 50
    assert counts["cell_steps"] == 50 * n
    assert rows[50] == rows[0]
    assert core.construct_rows_sha256(rows, n) == maint["base_block_direct_sha256"]
    for t in range(51):
        assert core.predict_row(t, n, lookup) == rows[t]
    for idx, ev in enumerate(core.SCHEDULE_EVENTS):
        p = int(ev["phase"])
        d = int(ev["duration"])
        pre = rows[49] if p == 0 else core.construct_step(rows[p - 1], n)
        assert core.is_target(pre, n)
        assert core.is_target(rows[p + d], n)
    # Ring scaling certificate.
    scaling = cert["ring_scaling"]
    assert [r["ring_n"] for r in scaling] == [16, 24, 32, 40]
    assert all(
        r["prefix_mismatches"] == 0
        and r["block_mismatches"] == 0
        and r["period_50_return"] is True
        for r in scaling
    )


def test_internal_state_conditioned_probes():
    res = _results()
    probes = res["long_horizon_certificate"]["internal_state_conditioned_probes"]
    assert probes["internal_state_conditioned"] is True
    assert probes["intact_P_refusal"]["final_target"] is True
    assert probes["intact_P_refusal"]["steps_to_target"] == 2
    assert probes["left_boundary_damage_P_repair"]["final_target"] is True
    assert probes["left_boundary_damage_P_repair"]["steps_to_target"] == 3
    assert probes["intact_M_refusal"]["final_target"] is True
    assert probes["intact_M_refusal"]["steps_to_target"] == 2
    assert probes["right_boundary_damage_M_repair"]["final_target"] is True
    assert probes["right_boundary_damage_M_repair"]["steps_to_target"] == 2
    for name in (
        "intact_P_refusal",
        "left_boundary_damage_P_repair",
        "intact_M_refusal",
        "right_boundary_damage_M_repair",
    ):
        assert probes[name]["resource_consumed"] is True
    # Live re-simulation of the intact P refusal witness.
    n = 24
    words = probes["intact_P_refusal"]["trajectory_words"]
    x = core.construct_from_word(words[0], n)
    rows = [x]
    for _ in range(6):
        x = core.construct_step(x, n)
        rows.append(x)
    assert [core.construct_word(r, n) for r in rows] == words
    assert core.construct_rows_sha256(rows, n) == probes["intact_P_refusal"][
        "trajectory_sha256"
    ]


def test_overgrowth_and_negative_controls():
    res = _results()
    cert = res["long_horizon_certificate"]
    over = cert["overgrowth_resistance"]
    exc = over["excess_continuous_control"]
    assert exc["horizon"] == 100000
    assert exc["overgrowth_resisted"] is True
    assert exc["max_s_run"] == 3
    assert exc["flags"]["organization_intact_rows"] == 100001
    assert over["main_schedule_excess_batch_max_s_run"] == 3
    assert over["main_schedule_full_max_s_run"] == 4

    neg = cert["negative_controls"]
    nores = neg["no_resources"]
    assert nores["maintenance_fails"] is True
    assert nores["flags"]["target_rows"] == 2
    assert nores["block_boundary_target_hits"] == 0
    forced = neg["external_forced_actuator"]
    assert forced["forced_schedule_restores_target"] is True
    assert forced["endogenous_mechanism"] is False
    assert forced["external_repair_writes"] == 4000
    assert neg["main_endogenous_vs_forced"][
        "main_external_actuator_repair_writes"
    ] == 0
    assert neg["main_endogenous_vs_forced"]["main_endogenous_mechanism"] is True
    oot = neg["out_of_target_obstruction"]
    assert oot["all_not_restored"] is True
    assert len(oot["cases"]) == 15
    assert oot["max_s_count_over_all_cases"] == 1
    assert all(
        c["target_hits"] == 0 and c["final_s_count"] == 0 for c in oot["cases"]
    )
    gauge = neg["background_and_gauge"]
    assert gauge["background_spatial_period_p"] == 1
    assert gauge["translation_covariance_checks"] == 25
    assert gauge["translation_covariance_failures"] == 0

    # Live out-of-target obstruction sample: delete (0,1), ambient M at +3.
    n = 24
    tgt, b = core.target_state(n)
    x = tgt
    for off in (0, 1):
        x = core.construct_set(x, (b + off) % n, core.C_BG)
    x = core.construct_set(x, (b + 3) % n, core.C_M)
    for _ in range(10):
        x = core.construct_step(x, n)
    assert core.internal_state_readout(x, n)["s_count"] == 0
    assert core.is_target(x, n) is False


def test_cost_accounting_and_scope():
    res = _results()
    costs = res["cost_accounting"]
    direct = costs["direct_cell_steps"]
    ops = costs["event_and_prediction_operations"]
    assert ops["prediction_lattice_steps"] == 0
    assert ops["prediction_event_patch_lookups"] == 66001
    assert ops["prediction_baseline_rows"] == 34000
    assert ops["prediction_period_reductions"] == 100001
    assert ops["recurrence_blocks"] == 2000
    assert ops["event_starts_inclusive_T"] == 18001
    assert ops["resources_injected_exclusive_T"] == 22000
    assert ops["damage_writes_exclusive_T"] == 8000
    assert ops["damage_writes_inclusive_T"] == 8001
    assert ops["main_external_actuator_repair_writes"] == 0
    assert ops["forced_external_actuator_repair_writes"] == 4000
    assert direct["main_full_horizon_direct"] == 2400000
    assert direct["main_full_horizon_steps"] == 100000
    assert direct["no_resources_full_horizon_direct"] == 2400000
    assert direct["external_forced_full_horizon_direct"] == 2400000
    assert direct["excess_continuous_full_horizon_direct"] == 2400000
    assert direct["ring_scaling_direct_cell_steps"] == 28000
    scope = res["scope"]
    assert "non-ECA" in scope["positive_witness_class"]
    assert "not Rule 54" in scope["positive_witness_class"]
    assert scope["bounded_caps"] is True
    assert "no biological-agency" in scope["forbidden_overclaims"].lower()
    assert "absolute" in scope["forbidden_overclaims"].lower()
    # Witness summary hashes are consistent with results.
    ws = res["witness_summary"]
    assert ws["construct_base_block_direct_sha256"] == (
        "006bb2c6efdd2e9e0aa4dc58b3b309b559770ff5b4eab743c097a37f97c6c920"
    )
    assert ws["construct_full_horizon_direct_sha256"] == (
        "bf84c0d335a3649c608366c034d865ba94dea09609f129eafb4df8deb35ca90a"
    )
    assert ws["prediction_lattice_steps"] == 0
