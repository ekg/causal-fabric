"""Tests for Round-14 lane ``competitive-org`` (competitive spatial organization probe).

Covers schema/provenance/manifest, the independently reproduced Rule-54
organization witness, exact perturbation/repair scans, exogenous recruitment,
the reproduction obstruction, algebraic closure and predicate separation, the
bounded structured search with low-cap vacuity, negative controls, and the
claims ledger.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round14_competitive_org import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_competitive_org"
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


# ---------------------------------------------------------------------------
# Schema, provenance, manifest, claims
# ---------------------------------------------------------------------------


def test_manifest_and_results_schema():
    manifest = _manifest()
    assert manifest["lane"] == "round14_competitive_org"
    assert manifest["owner"] == "round14-competitive-org"
    assert manifest["round"] == 14
    assert manifest["command"] == "python3 -m experiments.round14_competitive_org.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    res = _results()
    assert manifest["parameters"] == res["caps"]
    assert res["lane"] == "round14_competitive_org"
    assert res["owner"] == "round14-competitive-org"
    assert res["round"] == 14
    assert "exact integer" in res["evidence_type"]
    assert "no floating point" in res["evidence_type"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    for required in [
        "experiments/round14_competitive_org/__init__.py",
        "experiments/round14_competitive_org/core.py",
        "experiments/round14_competitive_org/run_all.py",
        "experiments/round14_competitive_org/notes.md",
        "experiments/round14_competitive_org/claims.tsv",
        "tests/test_round14_competitive_org.py",
    ]:
        assert required in manifest["source_sha256"]


def test_claims_schema_and_coverage():
    rows = _claims()
    assert 8 <= len(rows) <= 15
    assert len({row["id"] for row in rows}) == len(rows)
    statuses = set()
    for row in rows:
        assert row["owner"] == "round14-competitive-org"
        assert row["round"] == "14"
        assert row["status"] in ALLOWED_STATUSES, row["status"]
        assert not row["id"].startswith("R14")
        for key in CLAIMS_HEADER:
            assert row[key].strip(), (row["id"], key)
        statuses.add(row["status"])
    assert {"proved", "independently reproduced", "refuted", "conjectural"} <= statuses


def test_prior_provenance_hashes_match_files():
    provenance = _results()["prior_provenance"]["provenance"]
    assert len(provenance) == 2
    for rel, entry in provenance.items():
        p = ROOT / rel
        raw = p.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == entry["sha256"], rel
        assert len(raw) == entry["bytes"], rel


def test_internal_checks_all_pass():
    checks = _results()["checks"]
    assert checks["failed"] == 0
    assert checks["failed_keys"] == []
    assert checks["total"] >= 35
    assert all(checks["verdicts"].values())


# ---------------------------------------------------------------------------
# CA primitives and backgrounds
# ---------------------------------------------------------------------------


def test_eca_rule_and_ring_primitives():
    assert core.rule_bit(90, 0, 1, 0) == 0
    assert core.rule_bit(90, 0, 1, 1) == 1
    assert core.rule_bit(110, 1, 1, 1) == 0
    # Rule 54 on the declared p=8 background
    x = core.row_to_int("00010111")
    y = core.ring_step(x, 54, 8)
    assert y == core.rotate_int(x, 5, 8)
    assert core.int_to_word(y, 8) == "10111000"
    # min_rotation is invariant under shifts and is a canonical representative
    sample = core.row_to_int("1101001010")
    c = core.min_rotation(sample, 10)
    for s in range(10):
        assert core.min_rotation(core.shift_row(sample, s, 10), 10) == c


def test_pure_shift_background_certificates():
    cert = core.check_pure_shift_background(54, "00010111")
    assert cert["pure_shift"] is True
    assert cert["p"] == 8
    assert cert["s_raw"] == 5
    assert cert["s_signed"] == -3
    assert cert["temporal_period"] == 8
    cert110 = core.check_pure_shift_background(110, "00010011011111")
    assert cert110["pure_shift"] is True
    assert cert110["p"] == 14
    assert cert110["s_raw"] == 10
    assert cert110["s_signed"] == -4
    assert cert110["temporal_period"] == 7
    # non-background word returns pure_shift False
    assert core.check_pure_shift_background(54, "0001")["pure_shift"] is False


# ---------------------------------------------------------------------------
# Rule-54 organization witness
# ---------------------------------------------------------------------------


def test_rule54_organization_witness_recomputed():
    org = _results()["rule54_organization"]
    n = core.RULE54_RING_N
    x0 = core.rule54_org_row()
    assert core.sha256_text(core.int_to_word(x0, n)) == org["initial_row_sha256"]
    assert org["initial_row_matches_prior_round12"] is True
    assert org["x250_matches_prior_round12"] is True
    assert org["background_certificate"]["pure_shift"] is True
    assert org["recurrence"]["period"] == 250
    assert org["recurrence"]["shift"] == 238
    assert org["recurrence"]["checks"] == 2251
    assert org["recurrence"]["cell_comparisons"] == 2251 * n
    assert org["recurrence"]["failures"] == 0
    assert org["canonical_classes_in_cycle"] == 250
    assert org["initial_interface_inventory"]["cluster_count"] == 5
    assert org["initial_species_multiset"] == {"I4": 1, "I1": 4}
    assert org["interaction_episodes"]["episode_count"] == 4
    assert all(row["onset_inside_episode"] for row in org["episode_prior_alignment"])
    assert org["episode_endpoints_all_elastic_same_multiset"] is True
    # fresh local recomputation of recurrence for a short prefix
    rows = [x0]
    for _ in range(260):
        rows.append(core.ring_step(rows[-1], 54, n))
    assert all(
        rows[t + 250] == core.shift_row(rows[t], 238, n) for t in range(0, 11)
    )


def test_rule54_interface_detector_and_episodes():
    phases = core.rule54_phase_patterns()
    x0 = core.rule54_org_row()
    inv = core.interface_inventory(x0, 320, phases, 8, 10)
    assert inv["cluster_count"] == 5
    assert inv["charges_cyclic"] == [4, 1, 1, 1, 1]
    rows = [x0]
    for _ in range(250):
        rows.append(core.ring_step(rows[-1], 54, 320))
    ep = core.interaction_episodes(rows[:250], 320, phases, 8, 10)
    assert ep["free_interface_count"] == 5
    assert ep["episodes"] == [(36, 51), (81, 96), (126, 141), (157, 172)]
    assert ep["episode_count"] == 4
    assert ep["max_count"] == 5


# ---------------------------------------------------------------------------
# Perturbation / repair
# ---------------------------------------------------------------------------


def test_single_cell_perturbation_scan_recomputed():
    pert = _results()["perturbation_repair"]["single_cell_scan"]
    assert pert["cells_scanned"] == 320
    assert pert["horizon"] == 2500
    assert pert["restored_count"] == 3
    assert pert["initial_gauge_count"] == 0
    assert pert["dynamic_restored_count"] == 3
    assert pert["exact_dynamic_restoration_count"] == 2
    assert pert["gauge_dynamic_restoration_count"] == 1
    assert pert["non_restored_count"] == 317
    cells = sorted(r["cell"] for r in pert["restorations"])
    assert cells == [39, 41, 43]
    by_cell = {r["cell"]: r for r in pert["restorations"]}
    assert by_cell[39]["t_restore"] == 2
    assert by_cell[39]["time_offset"] == 0 and by_cell[39]["spatial_shift"] == 0
    assert by_cell[41]["t_restore"] == 4
    assert by_cell[41]["time_offset"] == 0 and by_cell[41]["spatial_shift"] == 0
    assert by_cell[43]["t_restore"] == 1
    assert by_cell[43]["time_offset"] == 3 and by_cell[43]["spatial_shift"] == 1
    # fresh direct check of the three restoring cells
    x0 = core.rule54_org_row()
    rows = [x0]
    for _ in range(250):
        rows.append(core.ring_step(rows[-1], 54, 320))
    cycle = rows[:250]
    state_map = core.build_shifted_state_map(cycle, 320)
    assert len(state_map) == 250 * 320
    for cell, trest in [(39, 2), (41, 4), (43, 1)]:
        y = x0 ^ (1 << cell)
        for _ in range(trest):
            y = core.ring_step(y, 54, 320)
        assert y in state_map
    # a domain-interior cell does not restore
    y = x0 ^ (1 << 300)
    for _ in range(100):
        y = core.ring_step(y, 54, 320)
    assert y not in state_map


def test_region_perturbation_scan_recomputed():
    reg = _results()["perturbation_repair"]["region_scan"]
    assert reg["regions_scanned"] == 18
    assert reg["restored_count"] == 3
    assert reg["initial_gauge_count"] == 1
    assert reg["dynamic_restored_count"] == 2
    assert reg["exact_dynamic_restoration_count"] == 1
    restored = {(e["start"], e["length"]): e for e in reg["restorations"]}
    assert set(restored) == {(39, 3), (41, 2), (42, 2)}
    assert restored[(41, 2)]["t_restore"] == 0
    assert restored[(42, 2)]["t_restore"] == 4
    assert restored[(42, 2)]["time_offset"] == 0
    assert restored[(39, 3)]["t_restore"] == 5
    assert restored[(39, 3)]["time_offset"] == -3
    # slack-zone and I1-wall summaries
    pert = _results()["perturbation_repair"]
    assert pert["restored_cells_inside_i4_slack_zone"] is True
    assert pert["i1_wall_adjacent_restorations"] == 0
    assert pert["restored_cells"] == [39, 41, 43]
    assert len(pert["prefix_witnesses"]) == 3


# ---------------------------------------------------------------------------
# Recruitment
# ---------------------------------------------------------------------------


def test_recruitment_charge_scan_and_q4_witness():
    rec = _results()["recruitment"]
    scan = {e["charge"]: e for e in rec["charge_scan"]}
    assert sorted(scan) == [1, 2, 3, 4, 5, 6, 7]
    for q in [1, 2, 3, 5, 6, 7]:
        assert scan[q]["cycle"]["kind"] == "cap_no_cycle"
    assert scan[4]["cycle"]["kind"] == "cycle"
    assert scan[4]["cycle"]["period"] == 252
    assert scan[4]["cycle"]["shift"] == 240
    assert scan[5]["sample_interface_counts_window8"]["20"] == 8
    assert rec["vocabulary_admissible_charges"] == [4]
    q4 = rec["q4_recruited_organization"]
    assert q4["initial_row_sha256"] == core.sha256_text(
        core.int_to_word(
            core.insert_phase_droplet(
                core.rule54_org_pairs(),
                280,
                8,
                4,
                320,
                core.rule54_phase_patterns(),
                8,
            ),
            320,
        )
    )
    assert q4["initial_interface_inventory"]["cluster_count"] == 7
    assert q4["initial_species_multiset"] == {"I4": 3, "I1": 4}
    assert q4["recurrence"]["failures"] == 0
    assert q4["recurrence"]["period"] == 252
    assert q4["recurrence"]["shift"] == 240
    assert q4["canonical_classes_in_cycle"] == 252
    assert q4["free_time_count_window_cycle"] == 108
    assert list(q4["free_time_charge_multiset_counts"].values()) == [108]
    assert q4["free_time_cyclic_sequence_distinct"] >= 2


def test_recruitment_iterated_and_position_length():
    rec = _results()["recruitment"]
    it = rec["iterated_recruitment"]
    assert [row["insert_position"] for row in it] == [100, 20]
    for row in it:
        assert row["cycle"]["kind"] == "cycle"
        assert row["cycle"]["period"] == 254
        assert row["cycle"]["shift"] == 242
        assert row["initial_interface_inventory"]["cluster_count"] == 9
        assert row["initial_interface_inventory"]["charge_multiset"] == {
            "Q1": 4,
            "Q4": 5,
        }
        assert row["recurrence"]["failures"] == 0
        assert row["canonical_classes_in_cycle"] == 254
    pl = rec["position_length_scan_q4"]
    assert len(pl) == 9
    for row in pl:
        if row["length"] == 4:
            assert row["cycle"]["kind"] == "cap_no_cycle"
        else:
            assert row["cycle"]["kind"] == "cycle"
            assert row["cycle"]["period"] == 252
            assert row["cycle"]["shift"] == 240


# ---------------------------------------------------------------------------
# Algebraic closure, predicate separation, reproduction obstruction
# ---------------------------------------------------------------------------


def test_algebraic_closure_demos():
    alg = _results()["algebraic_closure"]
    assert alg["closure_from_seeds_I1_I4"]["closure"] == ["I1", "I4"]
    assert alg["closure_from_seeds_I1_I4"]["stabilized"] is True
    assert alg["closure_from_seeds_I1_I4"]["nonempty_rounds"] == 0
    assert alg["closure_from_seeds_I1_only"]["closure"] == ["I1"]
    syn = alg["synthetic_grammar_demo"]
    assert syn["ground_stabilized_with_zero_new_rounds"] is True
    assert syn["two_step_closure"] == ["A", "B", "C", "D"]
    assert syn["two_step_nonempty_rounds"] == 2
    assert syn["unbounded_doubling_cap_truncated"] is True
    assert len(syn["unbounded_doubling_species_counts_by_round"]) == 6


def test_predicate_separation_table():
    pred = _results()["predicate_separation"]
    rows = {row["id"]: row for row in pred["rows"]}
    assert len(rows) == 7
    assert rows["rule54_org_5wall"]["organizational_maintenance"] is True
    assert rows["rule54_org_5wall"]["algebraic_member"] is True
    assert rows["rule54_org_5wall"]["dynamically_realized"] is True
    assert rows["rule54_recruited_org_7wall"]["organizational_maintenance"] is True
    assert rows["rule54_isolated_i4_droplet"]["dynamically_realized"] is True
    assert rows["rule54_isolated_i4_droplet"]["organizational_maintenance"] is False
    assert rows["rule54_pure_ether_background"]["algebraic_member"] is False
    assert rows["rule54_pure_ether_background"]["dynamically_realized"] is True
    assert rows["rule54_i4_from_i1_only_grammar"]["algebraic_member"] is False
    assert rows["rule54_i4_from_i1_only_grammar"]["dynamically_realized"] is True
    assert rows["synthetic_grammar_D"]["algebraic_member"] is True
    assert rows["synthetic_grammar_D"]["dynamically_realized"] is False
    assert rows["synthetic_unrealized_nonmember_Z"]["algebraic_member"] is False
    checks = pred["logical_checks"]
    for key in [
        "organizational_implies_dynamical",
        "algebraic_without_dynamical_witness",
        "dynamical_without_algebraic_witness",
        "dynamical_without_organizational_witness",
        "algebraic_and_dynamical_without_organizational_witness",
        "organizational_witness_exists",
    ]:
        assert checks[key] is True, key
    triples = {
        (t["algebraic"], t["dynamical"], t["organizational"])
        for t in pred["observed_triples"]
    }
    assert triples == {
        (False, False, False),
        (False, True, False),
        (True, False, False),
        (True, True, False),
        (True, True, True),
    }


def test_reproduction_obstruction():
    rep = _results()["reproduction_obstruction"]
    assert rep["algebraic_closure_of_members"]["closure"] == ["I1", "I4"]
    assert rep["base_cycle_free_time_multiset_unique"] is True
    assert rep["recruited_cycle_free_time_multiset_unique"] is True
    assert rep["episode_endpoint_checks_all_2to2_conserving"] is True
    bs = rep["bounded_self_reproduction_search"]
    assert bs["two_copy_organization_found"] is False
    assert bs["count_increasing_reaction_observed"] is False
    assert bs["self_produced_heritable_variation_found"] is False
    assert bs["max_persistent_member_count_observed"] == 9
    assert bs["bounded_only"] is True


# ---------------------------------------------------------------------------
# Bounded search, controls, vacuity
# ---------------------------------------------------------------------------


def test_bounded_structured_search_and_vacuity():
    search = _results()["bounded_search"]
    totals = search["totals"]
    assert totals["backgrounds"] == 107
    assert totals["seeds"] == 1092
    assert totals["shift_fixed_point"] == 546
    assert totals["nontranslational_cycle"] == 458
    assert totals["cap_no_cycle"] == 88
    per_rule = {row["rule"]: row["counts"] for row in search["per_rule"]}
    assert set(per_rule) == {110, 54, 184, 22, 45, 170, 204, 0, 255, 30, 90}
    for rule in [0, 255, 184, 170, 204]:
        assert per_rule[rule]["nontranslational_cycle"] == 0
    assert per_rule[0]["seeds"] == 1 and per_rule[255]["seeds"] == 1
    vac = search["low_cap_vacuity_run"]
    assert vac["horizon"] == 1
    assert vac["vacuity"] is True
    assert vac["totals"]["nontranslational_cycle"] == 0
    assert vac["totals"]["seeds"] == 1092


def test_negative_controls():
    ctrl = _results()["negative_controls"]
    assert ctrl["rule0_absorbs_to_zero_one_step"] is True
    assert ctrl["rule255_absorbs_to_ones_one_step"] is True
    r30 = ctrl["rule30_spread_negative_control"]
    assert r30["spans_equal_2t_plus_1"] is True
    assert r30["spans"] == [2 * t + 1 for t in range(31)]
    r90 = ctrl["rule90_additive_spread_negative_control"]
    assert r90["counts_equal_lucas_2_popcount"] is True
    assert r90["nonzero_counts"] == [1 << bin(t).count("1") for t in range(33)]
    census = ctrl["small_ring_exhaustive_census"]
    assert len(census) == 11 * 3
    for row in census:
        if row["rule"] in (0, 255):
            assert row["nontranslational_cycles"] == 0
            assert row["fixed_point_cycles"] == 1
            assert row["state_count"] == 1 << row["ring_n"]
        if row["rule"] in (184, 170, 204):
            assert row["nontranslational_cycles"] == 0
    # fresh recomputation of one census entry
    fresh = core.exhaustive_ring_census(184, 8)
    stored = next(
        row
        for row in census
        if row["rule"] == 184 and row["ring_n"] == 8
    )
    assert fresh == stored


def test_summary_matches_sections():
    res = _results()
    summary = res["summary"]
    assert summary["organization_witness"]["interfaces"] == 5
    assert summary["organization_witness"]["recurrence_period"] == 250
    assert summary["single_cell_perturbation"]["restored"] == 3
    assert summary["region_perturbation"]["restored"] == 3
    assert summary["recruitment"]["charges_absorbed"] == [4]
    assert summary["recruitment"]["iterated_interface_counts"] == [5, 7, 9]
    assert summary["recruitment"]["iterated_cycle_periods"] == [250, 252, 254]
    assert summary["recruitment"]["iterated_cycle_shifts"] == [238, 240, 242]
    assert summary["checks_total"] == res["checks"]["total"]
    assert summary["checks_failed"] == 0
