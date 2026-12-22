"""Tests for Round-14 lane ``competitive-hunt``.

Covers schema/provenance/manifest, declared general-cycle background, exact
catalog A_2..A_12, A_4 witness and persistence, resource-injection formulas,
resource-recruited growth and component repair, phase-dependent and small-order
obstructions, region-damage table, sustained protocols, reproduction
obstruction, negative controls, bounded panel screen, scaling rings, and the
claims ledger.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round14_competitive_hunt import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_competitive_hunt"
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
    assert res["lane"] == "round14_competitive_hunt"
    assert res["owner"] == "round14-competitive-hunt"
    assert res["round"] == 14
    assert res["command"] == run_all.COMMAND
    assert res["checks"]["failed"] == 0
    assert res["checks"]["total"] == 21
    assert man["lane"] == "round14_competitive_hunt"
    assert man["owner"] == "round14-competitive-hunt"
    assert man["round"] == 14
    assert man["results_file"] == "data/results.json"
    assert man["command"] == run_all.COMMAND
    assert man["test_command"] == run_all.TEST_COMMAND
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == man["results_sha256"]
    assert len(raw) == man["results_bytes"]
    for rel, sha in man["source_sha256"].items():
        assert sha == _sha256(ROOT / rel), rel


def test_claims_ledger():
    claims = _claims()
    assert 8 <= len(claims) <= 15
    assert len({c["id"] for c in claims}) == len(claims)
    for c in claims:
        assert c["id"].isdigit() and not c["id"].startswith("R14")
        assert c["status"] in ALLOWED_STATUSES
        assert c["owner"] == "round14-competitive-hunt"
        assert c["round"] == "14"
        assert all(c[k].strip() for k in ("claim", "evidence", "source", "assumptions", "strongest_objection"))
        assert "\t" not in c["claim"]
    # Required negative / positive claims are present.
    joined = " ".join(c["claim"] for c in claims)
    assert "general temporal-cycle background" in joined
    assert "reproduction" in joined.lower()
    assert "refuted" in {c["status"] for c in claims}


def test_background_declaration():
    bg = _results()["background"]
    assert bg["background_words"] == ["1000", "1101", "0010", "0111"]
    assert bg["spatial_period_p"] == 4
    assert bg["temporal_period_L"] == 4
    assert bg["background_failures"] == []
    assert bg["background_checks"] == 4
    assert bg["period_checks"] == 4
    assert bg["minimal_spatial_period_4"] is True
    assert bg["pure_shift_applicable"] is False
    assert bg["pure_shift_s"] is None
    assert bg["F_of_1000"] == "1101"
    y = core.background_verification(80)
    assert y["background_failures"] == []
    assert y["pure_shift_applicable"] is False
    # Directly verify the pure-shift obstruction.
    b0 = core.word_to_int("1000")
    f0 = core.make_stepper(54, 4)(b0)
    assert f0 not in {core.shift_k_int(b0, k, 4) for k in range(4)}


def test_stepper_verification():
    checks = 0
    for rule in (54, 110, 184, 30, 90, 0, 255):
        for width in (1, 2, 3, 4):
            fast = core.make_stepper(rule, width)
            for x in range(1 << width):
                checks += 1
                assert fast(x) == core.step_naive(rule, x, width)
    assert checks == 7 * (2 + 4 + 8 + 16)


def test_catalog_and_A4_witness():
    res = _results()
    orders = res["organization_catalog"]["orders"]
    assert [o["order"] for o in orders] == list(range(2, 13))
    keys = set()
    for o in orders:
        assert o["period"] == 4
        assert o["nclasses"] == 4
        assert set(o["component_counts"]) == {o["order"]}
        assert o["component_counts"] == [o["order"]] * 4
        assert o["cycle_rows_sha256"]
        assert o["cycle_key_sha256"]
        keys.add(o["cycle_key_sha256"])
    assert len(keys) == 11
    # Rebuild catalog on a smaller cap but same N and compare A4 witness hashes.
    key_to_name, name_to_key, cycles = core.build_catalog(80, 6)
    a4 = cycles[4]
    sig = core.cycle_signature(a4[0], a4[1], 80)
    w = res["organization_witness_A4"]
    assert w["period"] == sig["period"] == 4
    assert w["component_counts"] == sig["component_counts"] == [4, 4, 4, 4]
    assert w["defect_counts"] == sig["defect_counts"] == [4, 5, 4, 5]
    assert core.rows_sha256(a4[0], 80) == w["cycle_rows_sha256"]
    assert core.cycle_key_sha256(core.cycle_key(a4[0], 80), 80) == w["cycle_key_sha256"]
    assert [core.int_to_word(x, 80) for x in a4[0]] == w["cycle_rows"]
    assert w["persistence"]["failures"] == 0
    assert w["persistence"]["checks"] == 8
    assert w["persistence"]["cell_comparisons"] == 640


def test_resource_injection():
    res = _results()
    ver = res["organization_catalog"]["resource_injection_verification"]
    assert ver["checks"] == 48
    assert ver["failures"] == []
    # Independent direct formula/trajectory check for M and P at t=0..3.
    key_to_name, _, cycles = core.build_catalog(80, 6)
    for species in ("M", "P"):
        ref_cycle, ref_start = cycles[species]
        for t in range(4):
            ref_cells = core.defect_cells(ref_cycle[t % len(ref_cycle)], 80, ref_start + t)
            assert sorted(ref_cells) == sorted(core.inject_cells(80, t, species, 0))
        for m in range(20):
            y = core.inject(core.bg_row(80, 0), 80, 0, species, m)
            label, _ = core.classify_state(core.make_stepper(54, 80), y, 80, key_to_name)
            assert label == species


def test_growth_chain():
    res = _results()
    g = res["resource_uptake_growth"]
    assert g["totals"]["checks"] == 255
    assert g["totals"]["success"] == 255
    assert g["totals"]["failures"] == []
    assert len(g["rows"]) == 10
    for row in g["rows"]:
        for sp in ("M", "P"):
            e = row["species"][sp]
            assert e["n_safe_anchors"] > 0
            assert e["all_safe_succeed"] is True
            assert e["success_to_next_order"] == e["n_safe_anchors"]
    key_to_name, _, cycles = core.build_catalog(80, 6)
    step = core.make_stepper(54, 80)
    cycle4, start4 = cycles[4]
    anchors = core.safe_anchors(cycle4[0], 80, start4, "M", core.SAFE_MARGIN)
    assert anchors
    for m in anchors[:3]:
        y = core.inject(cycle4[0], 80, start4, "M", m)
        label, _ = core.classify_state(step, y, 80, key_to_name)
        assert label == "A5"


def test_component_damage_and_repair():
    res = _results()
    rows = [r for r in res["component_damage_tables"]["A4_all_phases"] if r["phase"] == 0]
    assert len(rows) == 4
    assert [r["component_cells"] for r in rows] == [[0], [2], [4], [6]]
    m_total = p_total = m_succ = p_succ = 0
    for r in rows:
        assert r["alone_outcome"] == "A3"
        for sp in ("M", "P"):
            e = r["resources"][sp]
            assert e["n_safe_anchors"] > 0
            assert e["all_safe_succeed"] is True
            assert e["success_to_target"] == e["n_safe_anchors"]
            if sp == "M":
                m_total += e["n_safe_anchors"]
                m_succ += e["success_to_target"]
            else:
                p_total += e["n_safe_anchors"]
                p_succ += e["success_to_target"]
    assert (m_total, m_succ) == (58, 58)
    assert (p_total, p_succ) == (60, 60)
    assert m_succ + p_succ == 118


def test_phase_dependent_obstructions():
    res = _results()
    rows = res["component_damage_tables"]["A4_all_phases"]
    by_key = {(r["phase"], tuple(r["component_cells"])): r for r in rows}
    # Phase 1: [2] -> M, no repair; [6] -> OTHER, no repair.
    r = by_key[(1, (2,))]
    assert r["alone_outcome"] == "M"
    assert r["resources"]["M"]["success_to_target"] == 0
    assert r["resources"]["P"]["success_to_target"] == 0
    r = by_key[(1, (6,))]
    assert r["alone_outcome"] == "OTHER"
    assert r["resources"]["M"]["success_to_target"] == 0
    assert r["resources"]["P"]["success_to_target"] == 0
    # Phase 3: [4] -> P, no repair; [0] -> OTHER, no repair.
    r = by_key[(3, (4,))]
    assert r["alone_outcome"] == "P"
    assert r["resources"]["M"]["success_to_target"] == 0
    assert r["resources"]["P"]["success_to_target"] == 0
    r = by_key[(3, (0,))]
    assert r["alone_outcome"] == "OTHER"
    assert r["resources"]["M"]["success_to_target"] == 0
    # Phase 2 all components repairable.
    for (phase, comp), row in by_key.items():
        if phase == 2:
            assert row["alone_outcome"] == "A3"
            for sp in ("M", "P"):
                assert row["resources"][sp]["all_safe_succeed"] is True


def test_small_order_obstructions():
    res = _results()
    rows = res["component_damage_tables"]["phase0_by_order"]
    a2 = [r for r in rows if r["order"] == 2]
    assert len(a2) == 2
    for r in a2:
        assert r["alone_outcome"] == "BG"
        for sp in ("M", "P"):
            assert r["resources"][sp]["success_to_target"] == 0
            assert r["resources"][sp]["outcomes"] == {sp: r["resources"][sp]["n_safe_anchors"]}
    a3 = [r for r in rows if r["order"] == 3]
    mid = [r for r in a3 if r["component_cells"] == [2]]
    assert len(mid) == 1 and mid[0]["alone_outcome"] == "BG"
    assert mid[0]["resources"]["M"]["success_to_target"] == 0
    assert mid[0]["resources"]["P"]["success_to_target"] == 0
    a6 = [r for r in rows if r["order"] == 6]
    by_comp = {tuple(r["component_cells"]): r for r in a6}
    assert by_comp[(4,)]["alone_outcome"] == "A6"
    assert by_comp[(6,)]["alone_outcome"] == "A6"
    assert by_comp[(0,)]["alone_outcome"] == "A5"
    assert by_comp[(0,)]["resources"]["M"]["all_safe_succeed"] is True
    # A6 single-cell flip map summary.
    a6map = res["single_cell_maps"]["A6"]["outcome_counts"]
    assert a6map == {"A5": 4, "OTHER": 9, "A6": 33, "A3": 1, "A7": 4, "A9": 1, "A8": 28}


def test_region_damage_table():
    res = _results()
    tab = {r["length"]: r for r in res["region_repair_A4"]}
    assert tab[2]["autonomous_target"] == 0
    assert tab[2]["resource_repairable_any"] == 29
    assert tab[2]["all_safe_M_success_cases"] == 7
    assert tab[2]["all_safe_P_success_cases"] == 6
    assert tab[2]["all_safe_either_species_cases"] == 10
    assert tab[2]["family_persistence_without_resource"] == 38
    assert tab[2]["not_recovered_any"] == 51
    assert tab[3]["autonomous_target"] == 16
    assert tab[3]["resource_repairable_any"] == 1
    assert tab[3]["not_recovered_any"] == 63
    assert tab[4]["autonomous_target"] == 0
    assert tab[4]["resource_repairable_any"] == 0
    assert tab[4]["not_recovered_any"] == 80
    for r in tab.values():
        assert r["starts_scanned"] == 80
        assert sum(r["outcome_counts_alone"].values()) == 80


def test_sustained_protocols():
    res = _results()
    key_to_name, _, cycles = core.build_catalog(80, 6)
    for name, sequence in (
        ("all_M", ["M"] * 4),
        ("alternating_MP", ["M", "P", "M", "P"]),
    ):
        rec = res["sustained_protocols"][name]
        assert rec["ok"] is True
        assert rec["rounds_completed"] == 4
        assert rec["species_sequence"] == sequence
        assert rec["damage_events"] == 4
        assert rec["resource_uptake_events"] == 4
        assert rec["resource_cells_flipped"] == 8
        assert rec["tail_persistence_checks"] == 8
        assert rec["tail_persistence_total"] == 8
        assert rec["total_evolution_steps"] == (
            rec["wait_steps_total"] + rec["recovery_steps_total"] + 8
        )
        assert rec["cell_step_cost"] == rec["total_evolution_steps"] * 80
        assert all(r["component_count_after_recovery"] == 4 for r in rec["rounds"])
    # Independent re-run of the all-M protocol matches committed fields.
    again = run_all._sustained_protocol(80, key_to_name, cycles, 4, ["M"] * 4, 4)
    assert again["ok"] is True
    assert again["recovery_steps_total"] == res["sustained_protocols"]["all_M"]["recovery_steps_total"]
    assert again["trajectory_sha256"] == res["sustained_protocols"]["all_M"]["trajectory_sha256"]


def test_reproduction_obstruction():
    res = _results()
    rep = res["reproduction_search"]
    assert rep["trials_with_preexisting_A4"] == 480
    assert rep["background_resource_trials"] == 40
    assert rep["separated_multi_object_count"] == 31
    assert rep["separated_stationary_period4_count"] == 0
    assert rep["separated_declared_A_family_count"] == 0
    assert rep["reproduce_with_heritable_variation_found"] is False
    assert rep["viable_offspring_with_heritable_variation_found"] is False
    assert sorted({w["period"] for w in rep["separated_multi_object_witnesses"]}) == [32, 80]
    assert all(w["label"] == "OTHER" for w in rep["separated_multi_object_witnesses"])
    assert "not a separated viable offspring" in rep["reproduction_obstruction_statement"]


def test_negative_controls():
    res = _results()
    neg = res["negative_controls"]
    assert neg["rule0_all_zero_collapse"]["checks"] == 126
    assert neg["rule0_all_zero_collapse"]["failures"] == []
    assert neg["rule255_all_ones_collapse"]["checks"] == 126
    assert neg["rule255_all_ones_collapse"]["failures"] == []
    assert neg["rule204_identity"]["checks"] == 126
    assert neg["rule204_identity"]["failures"] == []
    assert neg["rule184_particle_number_conservation"]["checks"] == 126
    assert neg["rule184_particle_number_conservation"]["failures"] == []
    assert neg["rule30_spread"]["checks"] == 31
    assert neg["rule30_spread"]["failures"] == []
    assert neg["rule90_lucas_spread"]["checks"] == 33
    assert neg["rule90_lucas_spread"]["failures"] == []
    base = neg["rule54_homogeneous_baselines"]
    assert base["all_zero_fixed"] is True
    assert base["all_zero_in_A_catalog"] is False
    assert base["background_cycle_period"] == 4
    assert base["background_cycle_components"] == [0]
    assert base["background_class"] == ["BG"]
    assert base["excluded_from_organization"] is True


def test_panel_screen():
    res = _results()
    ps = res["competitive_panel_screen"]
    assert ps["panel_rules"] == [0, 22, 30, 45, 54, 90, 110, 184, 170, 204, 255]
    assert ps["total_dynamic_localized_candidates"] == 2
    assert ps["total_static_identity_candidates"] == 21
    per = {r["rule"]: r for r in ps["per_rule"]}
    assert per[54]["dynamic_localized_candidates"] == 2
    assert per[204]["dynamic_localized_candidates"] == 0
    assert per[204]["static_identity_candidates"] == 21
    for rule, r in per.items():
        if rule != 54:
            assert r["dynamic_localized_candidates"] == 0
    cands = [w for w in per[54]["dynamic_candidate_witnesses"]]
    assert len(cands) == 2
    assert sorted(w["segment_length"] for w in cands) == [4, 8]
    assert all(w["background_kind"] == "general" or w["background_kind"].startswith("named") for w in cands)
    assert all(w["phase_word"] == "0010" for w in cands)
    # Re-run the bounded screen and compare summary counts.
    again = core.panel_screen()
    assert again["total_dynamic_localized_candidates"] == ps["total_dynamic_localized_candidates"]
    assert again["total_static_identity_candidates"] == ps["total_static_identity_candidates"]
    assert again["per_rule"] == ps["per_rule"]


def test_scaling_rings():
    res = _results()
    rings = {r["ring_n"]: r for r in res["scaling_rings"]}
    assert set(rings) == {40, 80, 120}
    for n, r in rings.items():
        assert r["A4_period"] == 4
        assert r["A4_component_counts"] == [4, 4, 4, 4]
        assert r["A4_defect_counts"] == [4, 5, 4, 5]
        assert r["growth_A4_safe_resources"]["M"]["success_to_A5"] == r["growth_A4_safe_resources"]["M"]["safe_anchors"]
        assert r["growth_A4_safe_resources"]["P"]["success_to_A5"] == r["growth_A4_safe_resources"]["P"]["safe_anchors"]
        assert len(r["component_damage_A4"]) == 4
        for comp in r["component_damage_A4"]:
            assert comp["alone_outcome"] == "A3"
            for sp in ("M", "P"):
                e = comp["repair"][sp]
                assert e["success_to_A4"] == e["safe_anchors"]
    assert rings[40]["growth_A4_safe_resources"]["M"]["safe_anchors"] == 4
    assert rings[80]["growth_A4_safe_resources"]["M"]["safe_anchors"] == 14
    assert rings[120]["growth_A4_safe_resources"]["M"]["safe_anchors"] == 24


def test_prior_provenance():
    res = _results()
    prov = {p["path"]: p for p in res["prior_provenance"]["provenance"]}
    for rel in run_all.PRIOR_PATHS:
        assert rel in prov
        assert prov[rel]["sha256"] == _sha256(ROOT / rel)
        assert prov[rel]["bytes"] == (ROOT / rel).stat().st_size
    comp = res["prior_provenance"]["extracted"][run_all.PRIOR_PATHS[0]]
    assert comp["single_cell_scan"]["cells_scanned"] == 320
    assert comp["single_cell_scan"]["restored_count"] == 3
    assert comp["single_cell_scan"]["non_restored_count"] == 317
    assert comp["organization_witness"]["background"] == "00010111"
    assert comp["organization_witness"]["p"] == 8
    assert comp["organization_witness"]["ring_n"] == 320
    r12 = res["prior_provenance"]["extracted"][run_all.PRIOR_PATHS[2]]
    assert r12["recurrence_certificate"]["period"] == 250
    assert r12["recurrence_certificate"]["shift"] == 238
    r13 = res["prior_provenance"]["extracted"][run_all.PRIOR_PATHS[1]]
    assert r13["rule54_background"]["word"] == "00010111"
    assert r13["rule54_interface_charges"] == [1, 2, 4]
