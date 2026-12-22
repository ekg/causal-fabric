"""Tests for Round-15 lane ``rule54-thermostat``.

Covers schema/provenance/manifest, declared background and stepper, exact
Round-14 identity reproduction, extended catalog and raw-orbit aliases,
unconditional safe uptake, state-dependent unsafe uptake, local token tables,
constructed damage-gated tokens and their bounded obstructions, autonomous
component-deletion restoration and region/multi-component obstructions,
overgrowth/saturation, externally scheduled sustained protocols, background
frame audit, negative controls, and the bounded overall verdict.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round15_rule54_thermostat import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_rule54_thermostat"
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
    assert res["lane"] == "round15_rule54_thermostat"
    assert res["owner"] == "round15-rule54-thermostat"
    assert res["round"] == 15
    assert res["command"] == run_all.COMMAND
    assert res["checks"]["failed"] == 0
    assert res["checks"]["total"] == 29
    assert man["lane"] == res["lane"]
    assert man["owner"] == res["owner"]
    assert man["round"] == 15
    assert man["command"] == run_all.COMMAND
    assert man["test_command"] == run_all.TEST_COMMAND
    assert man["results_file"] == "data/results.json"
    assert man["results_sha256"] == _sha256(LANE / "data/results.json")
    assert man["results_bytes"] == (LANE / "data/results.json").stat().st_size
    for rel, sha in man["source_sha256"].items():
        assert sha != "MISSING", rel
        assert sha == _sha256(ROOT / rel), rel


def test_claims_ledger():
    rows = _claims()
    assert 12 <= len(rows) <= 18
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert all(r["owner"] == "round15-rule54-thermostat" for r in rows)
    assert all(r["round"] == "15" for r in rows)
    assert all(r["status"] in ALLOWED_STATUSES for r in rows)
    assert all(r["claim"].strip() for r in rows)
    assert all(r["evidence"].strip() for r in rows)


def test_background_and_stepper():
    res = _results()
    bg = res["background"]
    assert bg["background_words"] == ["1000", "1101", "0010", "0111"]
    assert bg["spatial_period_p"] == 4
    assert bg["temporal_period_L"] == 4
    assert bg["background_checks"] == 4
    assert bg["period_checks"] == 4
    assert bg["background_failures"] == []
    assert bg["minimal_spatial_period_4"] is True
    assert bg["F_of_1000"] == "1101"
    assert bg["pure_shift_applicable"] is False
    assert bg["pure_shift_s"] is None and bg["signed_s"] is None
    sv = res["stepper_verification"]
    assert sv["checks"] == 434 and sv["failures"] == []
    # direct core checks
    own_bg = core.background_verification(80)
    assert own_bg["background_failures"] == []
    assert own_bg["pure_shift_applicable"] is False
    assert core.make_stepper(54, 7)(0b1010101) == core.step_naive(54, 0b1010101, 7)


def test_baseline_reproduction():
    res = _results()
    prov = res["provenance"]
    assert prov["sha256"] == (
        "23d1395c21d6d1669a2e4b20460c04d82cafa370b74f0af4cb93ab571a769afb"
    )
    assert prov["bytes"] == 138990
    br = res["baseline_reproduction"]
    assert br["catalog_orders_reproduced"] == 11
    assert br["catalog_orders_expected"] == 11
    assert br["named_class_count"] == 14
    assert br["resource_injection_verification"]["checks"] == 48
    assert br["resource_injection_verification"]["failures"] == []
    gr = br["growth_reproduction"]
    assert gr["checks"] == 255 and gr["success"] == 255 and gr["failures"] == []
    assert br["A4_witness"]["cycle_rows_sha256"] == (
        "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    )
    assert br["A4_witness"]["cycle_key_sha256"] == (
        "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"
    )
    # independent core check of the A4 witness hash
    cy, st, per = core.build_An_domain(80, 4)
    assert per == 4
    assert core.rows_sha256(cy, 80) == br["A4_witness"]["cycle_rows_sha256"]
    assert core.cycle_key_sha256(core.cycle_key(cy, 80), 80) == br["A4_witness"]["cycle_key_sha256"]


def test_extended_catalog_and_aliases():
    ce = _results()["catalog_extension"]
    assert len(ce["orders_2_to_38"]) == 37
    assert ce["anomalies"] == []
    assert all(r["aligned"] for r in ce["orders_2_to_38"])
    aliases = {tuple(pair) for pair in ce["raw_orbit_alias_pairs"]}
    assert len(aliases) == 18
    assert ("A2", "A38") in aliases
    assert ("A19", "A21") in aliases
    wraps = ce["wrap_orders"]
    assert [w["domain_order"] for w in wraps] == [39, 40]
    assert all(w["component_counts"] == [40, 40, 40, 40] for w in wraps)
    assert len({w["key_sha256"] for w in wraps}) == 1
    assert all(w["min_frame_component_counts"] == [0, 0, 0, 0] for w in wraps)
    assert all(w["min_frame_shift"] == 2 for w in wraps)
    assert ce["max_order_with_safe_M"] == 31
    assert ce["max_order_with_safe_P"] == 32
    for rec in ce["scaling_rings"]:
        assert rec["A4"]["component_counts"] == [4, 4, 4, 4]
        assert rec["A6"]["component_counts"] == [6, 6, 6, 6]
        assert rec["growth_A4_first_safe_M"]["raw_orbit_hit"] is True
        assert rec["growth_A4_first_safe_M"]["label"] == "A5"


def test_uptake_safe_unconditional():
    upt = _results()["uptake_safe_anchors_by_phase"]
    t = upt["totals"]
    assert t["trials"] == 1040
    assert t["raw_class_target"] == 1040
    assert t["aligned_readout_target"] == 1040
    assert t["misaligned_readout_trials"] == 0
    for row in upt["rows"]:
        for sp in ("M", "P"):
            d = row["species"][sp]
            assert d["raw_class_target"] == d["n_safe_anchors"]
            assert d["aligned_readout_target"] == d["n_safe_anchors"]
    # direct core check: A4 + safe M reaches A5 framed class
    cache = {}
    fm, om, cyc = core.build_extended_catalog(80, 6)
    step = core.make_stepper(54, 80)
    cy, st = cyc[4]
    x = cy[0]
    anchors = core.safe_anchors(x, 80, st, "M", 8)
    assert anchors
    y = core.inject(x, 80, st, "M", anchors[0])
    info = run_all._cycle_result(step, y, 80, fm, om, cache, t_abs=st)
    assert info["label"] == "A5" and info["framed_aligned"] is True


def test_all_anchor_state_dependence():
    ua = _results()["uptake_all_anchors"]
    assert ua["state_dependent_anchor_count"] == 35
    assert ua["order_dependent_anchor_count"] == 160
    assert ua["state_dependence_witnesses"]
    assert ua["order_dependence_witnesses"]
    # every safe outcome in the tables is the next order
    for table in ua["tables"]:
        order = table["order"]
        target = "A%d" % (order + 1)
        if table["n_safe"]:
            assert set(table["safe_outcomes"]) == {target}
        assert table["n_anchors"] == 20
        assert sum(table["safe_outcomes"].values()) + sum(
            table["unsafe_outcomes"].values()
        ) == 20


def test_local_token_tables():
    lt = _results()["local_token_uptake"]
    assert len(lt["rows"]) == 12
    for row in lt["rows"]:
        assert sum(row["on_oscillator_outcomes"].values()) == 80
        assert sum(row["on_background_outcomes"].values()) == 80
    row = next(
        r
        for r in lt["rows"]
        if r["order"] == 4 and r["phase"] == 0 and r["token_length"] == 1
    )
    assert row["on_oscillator_outcomes"]["A4"] == 33
    assert row["refused_count"] == 33
    bg1 = next(
        r
        for r in lt["rows"]
        if r["order"] == 4 and r["phase"] == 0 and r["token_length"] == 1
    )
    assert bg1["on_background_outcomes"] == {"BG": 80}


def test_damage_gated_pair_tokens():
    cg = _results()["conditional_gating"]
    assert cg["horizon"] == 120
    non_gauge = cg["damage_gated_framed_non_gauge_witnesses"]
    assert len(non_gauge) >= 2
    tokens = {tuple(w["token_cells"]) for w in non_gauge}
    assert (2, 12) in tokens and (8, 78) in tokens
    for w in non_gauge:
        assert w["order"] == 6
        assert w["framed_aligned_gated"] is True
        assert w["intact_framed_aligned"] is True
        assert w["damaged_framed_aligned"] is True
        assert w["intact_hit_steps"] > 0
        assert w["damaged_hit_steps"] > 0
        assert w["gauge_shift_t0"] is False
    results = cg["damage_gated_pair_results"]
    assert all(r["pairs_scanned"] == 3160 for r in results)
    # direct independent verification of the A6 phase0 token (2,12) witness
    cache = {}
    fm, om, cyc = core.build_extended_catalog(80, 6)
    step = core.make_stepper(54, 80)
    cy, st = cyc[6]
    x = cy[0]
    comps = core.defect_components(x, 80, st)
    xd = core.remove_components(x, comps, [4])
    target_orbit = core.orbit_all_rotations(cy, 80)
    T = core.token_pair(80, 2, 12)
    intact = run_all._target_status(
        step, x ^ T, st, 80, target_orbit, "A6", fm, om, 120, cache
    )
    damaged = run_all._target_status(
        step, xd ^ T, st, 80, target_orbit, "A6", fm, om, 120, cache
    )
    assert intact["raw_orbit_hit"] and intact["framed_aligned"]
    assert damaged["raw_orbit_hit"] and damaged["framed_aligned"]
    assert intact["hit_steps"] == 2
    assert damaged["hit_steps"] == 4


def test_localized_and_setpoint_obstructions():
    cg = _results()["conditional_gating"]
    for r in cg["localized_token_obstructions"]:
        assert r["contiguous_raw_gated_count"] == 0
        assert r["contiguous_framed_gated_count"] == 0
        assert r["window_raw_gated_count"] == 0
        assert r["window_framed_gated_count"] == 0
    for r in cg["setpoint_token_obstructions"]:
        assert r["tokens_scanned"] == 3480
        assert r["setpoint_raw_count"] == 0
        assert r["setpoint_framed_count"] == 0
    for r in cg["downreg_token_obstructions"]:
        assert r["tokens_scanned"] == 3480
        assert r["downreg_raw_count"] == 0
        assert r["downreg_framed_count"] == 0


def test_component_deletion_restoration():
    ar = _results()["autonomous_restoration"]
    tot = ar["component_deletion_totals"]
    assert tot["deletions"] == 308
    assert tot["restored_raw_orbit"] == 108
    assert tot["restored_framed_aligned"] == 108
    assert tot["restored_interior_components"] == 108
    assert tot["restored_boundary_components"] == 0
    assert ar["component_deletion_witnesses"]
    for row in ar["component_deletion_table"]:
        for ci in row["restored_component_indices"]:
            assert 2 <= ci <= row["order"] - 3
    # direct independent check A5 phase0 delete [4] -> 4 steps
    cache = {}
    fm, om, cyc = core.build_extended_catalog(80, 6)
    step = core.make_stepper(54, 80)
    cy, st = cyc[5]
    x = cy[0]
    comps = core.defect_components(x, 80, st)
    assert comps[2] == [4]
    xd = core.remove_components(x, comps, [2])
    stat = run_all._target_status(
        step, xd, st, 80, core.orbit_all_rotations(cy, 80), "A5", fm, om, 300, cache
    )
    assert stat["framed_aligned"] is True
    assert stat["hit_steps"] == 4


def test_region_and_multi_component_obstructions():
    ar = _results()["autonomous_restoration"]
    region = {
        (r["order"], r["phase"], r["length"]): r for r in ar["region_scan"]
    }
    for order in (4, 6):
        for phase in (0, 2):
            for length in (2, 4, 6, 7, 8):
                rec = region[(order, phase, length)]
                assert rec["raw_orbit_restored_count"] == 0
                assert rec["framed_aligned_restored_count"] == 0
            assert region[(order, phase, 1)]["raw_orbit_restored_count"] == 33
            assert region[(order, phase, 5)]["raw_orbit_restored_count"] == 1
    for rec in ar["multi_component_deletion"]:
        for row in rec["rows"]:
            if row["q"] >= 2:
                assert row["raw_orbit_restored"] == 0
                assert row["framed_aligned_restored"] == 0
    # single-cell background healing counts
    single = ar["single_cell_scans"]
    a4_0 = next(r for r in single if r["order"] == 4 and r["phase"] == 0)
    assert a4_0["raw_orbit_restored_count"] == 33
    assert a4_0["raw_defect_cell_restored"] == 0
    a6_0 = next(r for r in single if r["order"] == 6 and r["phase"] == 0)
    assert a6_0["raw_orbit_restored_count"] == 33
    assert a6_0["raw_defect_cell_restored"] == 2


def test_overgrowth_repeated_and_excess():
    og = _results()["overgrowth"]
    assert og["simultaneous_safe_prefix"]["all_matched_expected"] is True
    for sp_rec in og["simultaneous_safe_prefix"]["rows"]:
        for row in sp_rec["rows"]:
            assert row["matches_expected"] is True
            assert row["outcome"] == row["expected"]
    rep = {tuple(x["species_sequence"]): x for x in og["repeated_safe_supply"]}
    assert rep[("M",)]["rounds_completed"] == 28
    assert rep[("M",)]["final_order"] == 32
    assert rep[("M",)]["cell_step_cost"] == 17920
    assert rep[("M",)]["trajectory_sha256"] == (
        "7fefd5661b411eecbee533513cab51623f562b329ff0dda3bf160e3d8b2cf488"
    )
    assert rep[("P",)]["rounds_completed"] == 29
    assert rep[("P",)]["final_order"] == 33
    assert rep[("M", "P")]["final_order"] == 32
    assert all(
        r["hit_framed_aligned"] for x in og["repeated_safe_supply"] for r in x["rounds"]
    )
    exc = og["excess_all_anchor"]
    for r in exc:
        if r["order"] in (33, 38):
            assert r["n_safe_anchors"] == 0
            assert sum(r["outcomes"].values()) == 20
            assert any(
                k.startswith("OTHER") or k == "CAP" or k.startswith("FRAME_SHIFTED")
                for k in r["outcomes"]
            )
    sat = og["full_ring_saturation_A4"]
    assert sat["M"]["anchors_injected"] == 20
    assert sat["M"]["outcome"].startswith("FRAME_SHIFTED(BG")


def test_sustained_protocols():
    sf = _results()["sustained_fluctuations"]
    for p in sf["no_resource_persistence"]:
        assert p["checks"] == 320
        assert p["failures"] == 0
    prot = sf["scheduled_protocols"]
    good = prot["all_M_safe_damage_each_round"]
    assert good["all_rounds_raw_ok"] and good["all_rounds_framed_ok"]
    assert good["total_recovery_steps"] == 36
    assert good["cell_step_cost"] == 2880
    assert good["trajectory_sha256"] == (
        "f2bcf6a473404f9dd265e6b769f88dcfcef8b7e21bed23c83d2f07d23c407a9a"
    )
    assert good["externally_imposed_schedule"] is True
    assert good["endogenous_feedback"] is False
    alt = prot["alternating_MP_safe_damage_each_round"]
    assert alt["all_rounds_raw_ok"] and alt["all_rounds_framed_ok"]
    assert alt["total_recovery_steps"] == 148
    assert not prot["on_off_M_alternating_rounds"]["all_rounds_raw_ok"]
    assert not prot["no_resource_damage_each_round"]["all_rounds_raw_ok"]
    assert not prot["unsafe_anchor_M_damage_each_round"]["all_rounds_raw_ok"]
    assert not prot["resource_without_damage"]["all_rounds_raw_ok"]
    # frame audit
    readouts = {
        (f["temporal_delta"], f["background_shift"]): f["component_counts"]
        for f in sf["background_frame_readouts_A4"]
    }
    assert readouts[(0, 0)] == [4, 4, 4, 4]
    assert readouts[(1, 0)] == [36, 4, 36, 4]
    assert readouts[(0, 2)] == [36, 36, 36, 36]
    assert all(r["cycle_key_matches_A4"] for r in sf["raw_orbit_delay_invariance_A4"])


def test_negative_controls():
    nc = _results()["negative_controls"]
    assert nc["rule0_all_zero_collapse"]["checks"] == 126
    assert nc["rule0_all_zero_collapse"]["failures"] == []
    assert nc["rule255_all_ones_collapse"]["checks"] == 126
    assert nc["rule255_all_ones_collapse"]["failures"] == []
    assert nc["rule204_identity"]["checks"] == 126
    assert nc["rule204_identity"]["failures"] == []
    assert nc["rule184_particle_number_conservation"]["checks"] == 126
    assert nc["rule184_particle_number_conservation"]["failures"] == []
    assert nc["rule30_spread"]["checks"] == 31
    assert nc["rule30_spread"]["failures"] == []
    assert nc["rule90_lucas_spread"]["checks"] == 33
    assert nc["rule90_lucas_spread"]["failures"] == []
    assert nc["rule54_homogeneous_baselines"]["all_zero_in_A_catalog"] is False
    assert nc["rule54_homogeneous_baselines"]["background_in_A_catalog"] is True
    orient = nc["MP_orientation"]
    assert orient["M_key_equals_P_key"] is False
    assert orient["reflection_of_M_key_equals_P_key"] is True
    assert orient["M_cells_match_formula_t0"] is True
    assert orient["P_cells_match_formula_t0"] is True


def test_overall_verdict_bounded():
    res = _results()
    assert res["checks"]["failed"] == 0
    assert res["checks"]["total"] == 29
    # fixed-class consumption checks
    t = res["uptake_safe_anchors_by_phase"]["totals"]
    assert t["trials"] == t["raw_class_target"] == t["aligned_readout_target"]
    assert res["autonomous_restoration"]["component_deletion_totals"][
        "restored_boundary_components"
    ] == 0
    assert all(
        r["setpoint_framed_count"] == 0
        for r in res["conditional_gating"]["setpoint_token_obstructions"]
    )
    assert res["conditional_gating"]["damage_gated_framed_non_gauge_witnesses"]
    # bounded language scan: no absolute first-thermostat/biological overclaim
    text = (LANE / "notes.md").read_text(encoding="utf-8").lower()
    for phrase in ("first thermostat in the universe", "actual life", "biological agency"):
        assert phrase not in text
