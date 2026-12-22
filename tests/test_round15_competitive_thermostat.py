"""Tests for Round-15 lane ``competitive-thermostat``.

Covers schema/provenance/manifest, claims ledger, Rule-54 background/catalog/
unconditional uptake/fixed-channel/component-damage/localized-refusal-scan,
negative controls, and the declared 4-state radius-3 construct's rule table,
primitive checks, properties 1-4, causal intervention separation, minimality
ablations, and witness trajectory hash consistency.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round15_competitive_thermostat import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_competitive_thermostat"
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
    assert res["lane"] == "round15_competitive_thermostat"
    assert res["owner"] == "round15-competitive-thermostat"
    assert res["round"] == 15
    assert res["command"] == run_all.COMMAND
    assert res["checks"]["total"] == 30
    assert res["checks"]["failed"] == 0
    assert len(res["checks"]["items"]) == 30
    assert man["lane"] == "round15_competitive_thermostat"
    assert man["owner"] == "round15-competitive-thermostat"
    assert man["round"] == 15
    assert man["results_file"] == "data/results.json"
    assert man["command"] == run_all.COMMAND
    assert man["test_command"] == run_all.TEST_COMMAND
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == man["results_sha256"]
    assert len(raw) == man["results_bytes"]
    expected_sources = set(run_all.SOURCE_FILES)
    assert set(man["source_sha256"]) == expected_sources
    for rel, sha in man["source_sha256"].items():
        assert sha == _sha256(ROOT / rel), rel
    assert "witness_summary" in res


def test_claims_ledger():
    claims = _claims()
    assert 10 <= len(claims) <= 15
    assert len({c["id"] for c in claims}) == len(claims)
    for c in claims:
        assert c["id"].isdigit() and not c["id"].startswith("R15")
        assert c["status"] in ALLOWED_STATUSES
        assert c["owner"] == "round15-competitive-thermostat"
        assert c["round"] == "15"
        assert all(
            c[k].strip()
            for k in ("claim", "evidence", "source", "assumptions", "strongest_objection")
        )
        assert "\t" not in c["claim"]
    joined = " ".join(c["claim"] for c in claims).lower()
    assert "rule-54" in joined or "rule54" in joined
    assert "thermostat" in joined
    assert "construct" in joined
    assert "refus" in joined
    assert "overgrowth" in joined
    assert "refuted" in {c["status"] for c in claims}


def test_prior_provenance():
    res = _results()
    prov = res["prior_provenance"]
    for rel in (run_all.PRIOR_RESULTS, run_all.PRIOR_MANIFEST):
        path = ROOT / rel
        rec = prov["files"][rel]
        assert rec["sha256"] == _sha256(path)
        assert rec["bytes"] == path.stat().st_size
    extracted = prov["extracted_read_only"]
    assert extracted["lane"] == "round14_competitive_hunt"
    order4 = next(o for o in res["rule54"]["catalog"]["orders"] if o["order"] == 4)
    assert extracted["A4_cycle_rows_sha256"] == order4["cycle_rows_sha256"]
    assert extracted["A4_cycle_key_sha256"] == order4["cycle_key_sha256"]
    cmp = res["rule54"]["catalog"]["prior_round14_comparison"]
    assert cmp["checked"] == 11
    assert cmp["matched"] == list(range(2, 13))
    assert cmp["mismatched"] == []
    assert cmp["A4_match"] is True
    assert res["witness_summary"]["rule54_A4_cycle_rows_sha256"] == order4["cycle_rows_sha256"]


def test_rule54_background_and_stepper():
    res = _results()
    bg = res["rule54"]["background"]
    assert bg["background_words"] == ["1000", "1101", "0010", "0111"]
    assert bg["background_checks"] == 4
    assert bg["period_checks"] == 4
    assert bg["background_failures"] == []
    assert bg["minimal_spatial_period_4"] is True
    assert bg["F_of_1000"] == "1101"
    assert bg["pure_shift_applicable"] is False
    assert bg["pure_shift_s"] is None
    live = core.background_verification(80)
    assert live["background_failures"] == []
    assert live["pure_shift_applicable"] is False
    b0 = core.word_to_int("1000")
    f0 = core.make_stepper(54, 4)(b0)
    assert f0 == core.word_to_int("1101")
    assert f0 not in {core.shift_k_int(b0, k, 4) for k in range(4)}
    sv = res["rule54"]["stepper_verification"]
    assert sv["checks"] == 240
    assert sv["failures"] == []
    live_sv = core.verify_stepper_rules([54, 184, 204], [1, 2, 3])
    assert live_sv["failures"] == []


def test_rule54_catalog_and_prior_match():
    res = _results()
    cat = res["rule54"]["catalog"]
    orders = cat["orders"]
    assert [o["label"] for o in orders] == ["A%d" % n for n in range(2, 21)]
    assert len(orders) == 19
    assert cat["named_class_count"] == 22
    assert cat["all_orders_distinct"] is True
    key_to_label, cycles = core.build_catalog(80, 6)
    assert len(cycles) == 8
    for order in range(2, 7):
        rec = next(o for o in orders if o["order"] == order)
        cyc, start = cycles["A%d" % order]
        assert core.rows_sha256(cyc, 80) == rec["cycle_rows_sha256"]
        assert core.cycle_key_sha256(core.cycle_key(cyc, 80), 80) == rec["cycle_key_sha256"]


def test_rule54_resource_injection():
    res = _results()
    ver = res["rule54"]["resource_injection_verification"]
    assert ver["checks"] == 48
    assert ver["failures"] == []
    _, cycles = core.build_catalog(80, 6)
    for species in ("M", "P"):
        ref_cycle, ref_start = cycles[species]
        for t in range(4):
            ref_cells = core.defect_cells(ref_cycle[t % len(ref_cycle)], 80, ref_start + t)
            assert sorted(ref_cells) == sorted(core.inject_cells(80, t, species, 0))


def test_rule54_unconditioned_uptake():
    res = _results()
    sec = res["rule54"]["unconditioned_uptake_phase_scan"]
    t = sec["totals"]
    assert t["checks"] == 1122
    assert t["success_to_next_order"] == 1122
    assert t["refusal_same_order"] == 0
    assert t["failures"] == []
    # Independent sample: every safe P anchor on A4 phase 1 gives A5.
    key_to_label, cycles = core.build_catalog(80, 5)
    step = core.make_stepper(54, 80)
    cyc, start = cycles["A4"]
    x = cyc[1]
    phase = 1
    time = start + phase
    anchors = core.safe_anchors(x, 80, time, "P", core.SAFE_MARGIN)
    assert anchors
    for m in anchors:
        lab, _ = core.classify_state(step, core.inject(x, 80, time, "P", m), 80, key_to_label, cap=1200)
        assert lab == "A5"


def test_rule54_fixed_channel():
    res = _results()
    fcs = res["rule54"]["fixed_channel_supply"]
    for sp in ("M", "P"):
        d = fcs[sp]
        assert d["outcome_labels"] == ["A%d" % n for n in range(5, 15)]
        assert d["order_sequence"] == list(range(5, 15))
        assert d["strictly_increasing_order"] is True
        assert d["refusal_or_same_order_events"] == 0
        assert len(d["history"]) == 10
    # Independent check of the first fixed-channel injection on M and P.
    key_to_label, cycles = core.build_catalog(80, 6)
    step = core.make_stepper(54, 80)
    cyc, start = cycles["A4"]
    for sp, c, base in (("M", 33, 1), ("P", 42, 2)):
        t = start
        x = cyc[0]
        wait = 0
        while not ((c - base + t) % 4 == 0 if sp == "M" else (c - 2 - t) % 4 == 0):
            x = step(x)
            t += 1
            wait += 1
        val = (c - 1 + t) % 80 if sp == "M" else (c - 2 - t) % 80
        m = (val // 4) % 20
        assert core.inject_cells(80, t, sp, m) == (c, c + 1)
        lab, _ = core.classify_state(step, core.inject(x, 80, t, sp, m), 80, key_to_label, cap=600)
        assert lab == "A5"


def test_rule54_component_damage():
    res = _results()
    cd = res["rule54"]["component_damage"]
    assert cd["phase0_totals"]["checks"] == 118
    assert cd["phase0_totals"]["success_to_target"] == 118
    assert cd["phase0_totals"]["failures"] == []
    per_phase = []
    for ph in cd["phases"]:
        tot = sum(d["n_safe_anchors"] for row in ph["rows"] for d in row["resources"].values())
        succ = sum(d["success_to_target"] for row in ph["rows"] for d in row["resources"].values())
        per_phase.append((tot, succ))
    assert per_phase == [(118, 118), (115, 58), (118, 118), (115, 58)]
    assert cd["interior_flip_totals"]["alone"] == 4
    assert cd["interior_flip_totals"]["resource_trials"] == 115
    assert cd["interior_flip_totals"]["repaired_to_target"] == 0
    # Independent check: flipping interior cell 1 of A4 phase 0 does not give A4.
    key_to_label, cycles = core.build_catalog(80, 5)
    step = core.make_stepper(54, 80)
    cyc, start = cycles["A4"]
    y = cyc[0] ^ (1 << 1)
    lab, _ = core.classify_state(step, y, 80, key_to_label, cap=1200)
    assert lab != "A4"
    assert next(r for r in cd["interior_flips"] if r["cell"] == 1)["alone_outcome"] == lab


def test_rule54_localized_refusal_scan():
    res = _results()
    scan = res["rule54"]["localized_refusal_scan"]
    t = scan["totals"]
    assert t["candidates"] == 24
    assert t["candidates_A_family"] == 7
    assert t["candidates_other_localized"] == 17
    assert t["safe_injections"] == 2541
    assert t["REFUSAL_SAME"] == 0
    assert t["CAP"] == 0
    assert t["GROWTH"] == 2485
    assert t["OTHER_NON_GROWTH"] == 56
    assert t["GROWTH"] + t["OTHER_NON_GROWTH"] + t["REFUSAL_SAME"] + t["CAP"] == t["safe_injections"]
    assert len(scan["candidates"]) == 24
    assert all(c["outcomes"]["REFUSAL_SAME"] == 0 for c in scan["candidates"])
    assert sum(c["safe_injections"] for c in scan["candidates"]) == 2541
    seed = scan["declared_seed_space"]
    assert seed["seed_window_cells"] == 12
    assert seed["window_masks"] == 4096
    assert seed["max_cycle_period"] == 4
    assert seed["span_max"] == 20
    assert seed["injection_cycle_cap"] == 6000


def test_negative_controls():
    res = _results()
    neg = res["negative_controls"]
    assert set(neg) == {
        "rule0_all_zero_collapse",
        "rule255_all_ones_collapse",
        "rule204_identity",
        "rule184_particle_number_conservation",
    }
    for name, rec in neg.items():
        assert rec["checks"] == 126
        assert rec["failures"] == []
    for n in (1, 2, 3, 4):
        step = core.make_stepper(184, n)
        for x in range(1 << n):
            assert bin(step(x)).count("1") == bin(x).count("1")


def test_construct_definition_and_rule_table():
    res = _results()
    prim = res["construct"]["primitive_checks"]
    table = prim["rule_table"]
    live = core.construct_rule_table()
    assert table == live
    assert table["neighborhood_entries"] == 16384
    assert table["states"] == 4
    assert table["radius"] == 3
    assert table["rule_table_sha256"] == res["witness_summary"]["construct_rule_table_sha256"]
    assert table["output_counts"] == {"0": 8015, "1": 4785, "2": 1792, "3": 1792}
    assert prim["failures"] == []
    assert prim["checks"] == {
        "all_zero_fixed": 4,
        "target_stable_rings": 4,
        "translation_covariance": 25,
    }
    assert prim["free_particle_motion"]["checks"] == 576
    assert prim["free_particle_motion"]["failures"] == []
    for n in (16, 24, 32, 40):
        assert core.construct_step(0, n) == 0
        tgt, _ = core.construct_target_state(n)
        assert core.construct_is_target(core.construct_step(tgt, n), n)
    # Independent free-particle sample.
    n = 24
    for site in (0, 5, 23):
        x = core.C_P << (2 * site)
        xc = x
        for t in range(6):
            got = [i for i in range(n) if core.construct_get(xc, i, n) == core.C_P]
            assert got == [(site + t) % n]
            xc = core.construct_step(xc, n)


def test_construct_property1():
    res = _results()
    sec = res["construct"]["property_1_state_conditioned_uptake"]
    summ = sec["summary"]
    assert summ["internal_state_conditioned"] is True
    assert summ["fixed_external_action"] == {
        "site": 2,
        "species": "P",
        "initial_time": 0,
        "horizon": 30,
    }
    assert summ["intact_outcome"]["final_target_class"] is True
    assert summ["intact_outcome"]["max_s_run"] == 3
    assert summ["intact_outcome"]["resource_consumed"] is True
    assert summ["intact_outcome"]["outcome"] == "REFUSAL_OR_STABLE_AT_SETPOINT"
    assert summ["boundary_damaged_outcome"]["s_count_change"] == [2, 3]
    assert summ["boundary_damaged_outcome"]["outcome"] == "RESTORED_TO_SETPOINT"
    assert summ["outcome_counts"] == {
        "REFUSAL_OR_STABLE_AT_SETPOINT": 3,
        "RESTORED_TO_SETPOINT": 7,
        "SHED_TO_SETPOINT": 6,
        "NOT_RESTORED": 5,
    }
    rows = {
        (r["internal_state"], r["external_action"]): r
        for r in sec["state_action_table"]
    }
    intact = rows[("intact_setpoint", "inject_P_at_fixed_site")]
    damaged = rows[("boundary_left_deleted", "inject_P_at_fixed_site")]
    assert intact["initial_s_count"] == 3 and intact["final_s_count"] == 3
    assert damaged["initial_s_count"] == 2 and damaged["final_s_count"] == 3
    assert rows[("overgrown_left", "inject_P_at_fixed_site")]["outcome"] == "SHED_TO_SETPOINT"
    # Re-simulate stored trajectory words and verify hash consistency.
    n = 24
    words = intact["trajectory_words"]
    assert len(words) == 31
    x = core.construct_from_word(words[0], n)
    traj = core.construct_simulate(core.construct_step, x, n, 30)
    assert [core.construct_word(y, n) for y in traj] == words
    assert core.construct_rows_sha256(traj, n) == intact["trajectory_sha256"]
    assert intact["trajectory_sha256"] == res["witness_summary"][
        "construct_property1_intact_P_trajectory_sha256"
    ]


def test_construct_property2():
    res = _results()
    sec = res["construct"]["property_2_damage_restoration"]
    agg = sec["translation_aggregate"]
    assert agg["none_interior_restored"] == 24
    assert agg["none_interior_total"] == 24
    assert agg["P_boundary_restored"] == 48 == agg["P_boundary_total"]
    assert agg["M_boundary_restored"] == 48 == agg["M_boundary_total"]
    assert sec["translation_failures"] == []
    table = {(r["damage"], r["supply_mode"]): r for r in sec["damage_supply_table"]}
    assert table[("boundary_left_delete", "none")]["outcome"] == "NOT_RESTORED"
    assert table[("boundary_left_delete", "ambient_P")]["outcome"] == "RESOURCE_ASSISTED_RESTORED"
    assert table[("interior_middle_delete", "none")]["steps_to_organization_intact"] == 1
    assert table[("interior_middle_delete", "none")]["outcome"] == "AUTONOMOUS_1STEP_RESTORED"
    assert table[("overgrowth_left_add", "none")]["outcome"] == "SHED_TO_SETPOINT"
    for supply in ("none", "ambient_P", "ambient_M"):
        assert table[("double_delete_adjacent", supply)]["outcome"] == "NOT_RESTORED"
    # Independent interior-hole simulation and stored witness hash.
    n = 24
    tgt, b0 = core.construct_target_state(n)
    hole = core.construct_set(tgt, b0 + 1, core.C_BG, n)
    assert core.construct_step(hole, n) == tgt
    rec = table[("interior_middle_delete", "none")]
    traj = core.construct_simulate(core.construct_step, hole, n, 30)
    assert core.construct_rows_sha256(traj, n) == rec["trajectory_sha256"]
    assert [core.construct_word(y, n) for y in traj] == rec["trajectory_words"]


def test_construct_property3():
    res = _results()
    sec = res["construct"]["property_3_overgrowth_resistance"]
    batches = sec["batch_records"]
    assert [(b["species"], b["k"]) for b in batches] == [
        ("P", 1), ("P", 2), ("P", 4), ("P", 8),
        ("M", 1), ("M", 2), ("M", 4), ("M", 8),
    ]
    assert sec["failures"] == []
    for b in batches:
        assert b["overgrowth_resisted"] is True
        assert b["max_s_run_over_trajectory"] == 3
        assert b["final_resource_count"] == 0
        assert b["final_target_class"] is True
    assert sec["mixed_batch"]["overgrowth_resisted"] is True
    assert sec["mixed_batch"]["max_s_run_over_trajectory"] == 3
    cont = sec["continuous_channel"]
    assert cont["overgrowth_resisted"] is True
    assert cont["injections"] == 160
    assert cont["max_s_run_over_trajectory"] == 3
    for rec in sec["overgrowth_shedding"]:
        length = rec["initial_block_length"]
        assert rec["shed_ok"] is True
        assert rec["steps_to_target_class"] == length - 3
    assert all(r["ok"] for r in sec["ring_scaling"])
    assert [r["ring_n"] for r in sec["ring_scaling"]] == [16, 24, 32, 40]
    # Re-simulate stored excess P k=4 witness.
    b4 = next(b for b in batches if b["species"] == "P" and b["k"] == 4)
    words = b4["trajectory_words"]
    n = 24
    x = core.construct_from_word(words[0], n)
    traj = core.construct_simulate(core.construct_step, x, n, len(words) - 1)
    assert [core.construct_word(y, n) for y in traj] == words
    assert core.construct_rows_sha256(traj, n) == b4["trajectory_sha256"]
    assert b4["trajectory_sha256"] == res["witness_summary"][
        "construct_property3_excess_P_k4_trajectory_sha256"
    ]


def test_construct_property4():
    res = _results()
    sec = res["construct"]["property_4_fluctuation_persistence"]
    comb = sec["combined_supply_and_damage_schedule"]
    assert comb["persistence_ok"] is True
    assert comb["checkpoints"] == 12
    assert comb["intact_checkpoints"] == 12
    assert comb["events"] == {"injections": 83, "damage_events": 6, "recoveries": 6}
    assert comb["max_s_run_over_trajectory"] == 4
    assert comb["final_organization_intact"] is True
    assert len(comb["checkpoint_words"]) == 12
    alt = sec["alternating_supply_schedule"]
    assert alt["persistence_ok"] is True
    assert alt["checkpoints"] == 10 == alt["intact_checkpoints"]
    assert alt["max_s_run_over_trajectory"] == 3
    assert len(alt["checkpoint_words"]) == 10
    per = sec["periodic_damage_repair"]
    assert per["persistence_ok"] is True
    assert per["ok_rounds"] == 12 == per["rounds"]
    assert per["recovery_steps"] == [7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1]
    assert per["total_steps"] == 48
    assert per["total_cell_steps"] == 48 * 24
    assert per["final_target_class"] is True
    assert all(r["final_organization_intact"] for r in sec["ring_scaling_persistence"])
    # Independent check of first periodic repair round.
    n = 24
    tgt, b0 = core.construct_target_state(n)
    p_site = (b0 - 6) % n
    damaged = core.construct_set(tgt, b0, core.C_BG, n)
    x = core.construct_set(damaged, p_site, core.C_P, n)
    steps = 0
    while not core.construct_is_target(x, n) and steps < 40:
        x = core.construct_step(x, n)
        steps += 1
    assert steps == per["recovery_steps"][0] == 7


def test_construct_intervention_separation():
    res = _results()
    sec = res["construct"]["causal_intervention_separation"]
    rows = sec["rows"]
    assert sec["summary"]["internal_do_rows"] == 3
    assert sec["summary"]["external_supply_rows"] == 2
    assert sec["summary"]["external_forcing_or_actuator_rows"] == 2
    assert sec["summary"]["readout_or_gauge_rows"] == 2
    endogenous_classes = {
        "internal_do",
        "external_resource_supply",
        "readout_gauge",
        "background_gauge",
    }
    for r in rows:
        if r["intervention_class"] in endogenous_classes:
            assert r["endogenous_dynamics"] is True
            assert r["external_writes_after_initial"] == 0
        else:
            assert r["endogenous_dynamics"] is False
            assert r["external_writes_after_initial"] == 1
    assert any(r["name"] == "external_script_reset_missing_S" for r in rows)
    assert any(r["name"] == "external_actuator_clear_resources" for r in rows)


def test_construct_minimality():
    res = _results()
    sec = res["construct"]["minimality_diagnostics"]
    abl = {a["variant"]: a for a in sec["ablations"]}
    assert list(abl) == ["full", "no_refusal", "no_repair", "no_hole_fill", "no_shedding", "radius2"]
    assert abl["full"]["passed"] == 5
    assert abl["no_refusal"]["passed"] == 3
    assert abl["no_refusal"]["refusal_intact_P"] is False
    assert abl["no_refusal"]["excess_supply_resistance"] is False
    assert abl["no_repair"]["passed"] == 4
    assert abl["no_repair"]["repair_boundary_P"] is False
    assert abl["no_hole_fill"]["passed"] == 4
    assert abl["no_hole_fill"]["autonomous_interior_hole_fill"] is False
    assert abl["no_shedding"]["passed"] == 4
    assert abl["no_shedding"]["shedding_overgrowth"] is False
    assert abl["radius2"]["passed"] == 2
    assert abl["radius2"]["refusal_intact_P"] is False
    rad = sec["radius_diagnostic"]
    assert rad["radius2_identical_window"] is True
    assert rad["radius3_window_differs"] is True
    assert rad["intact_window_radius2"] == rad["damaged_window_radius2"] == [0, 0, 0, 3, 1, 1, 0]
    st = sec["state_count_diagnostic"]
    assert st["P_only_3_state_subautomaton_closed"] is True
    assert st["P_only_subautomaton_M_cell_occurrences"] == 0
    assert st["states"] == 4
