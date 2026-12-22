"""Tests for Round-15 lane A5 (``bench``): exact homeostatic-regulation benchmark."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round15_bench import core, eca, fsm, model, panel, r54_family

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round15_bench"

EXPECTED_PANEL_KINDS = {
    "0": "vacuous_collapse",
    "8": "vacuous_collapse",
    "255": "vacuous_collapse",
    "22": "unresolved_cap",
    "30": "unresolved_cap",
    "45": "unresolved_cap",
    "54": "localized_cycle",
    "90": "spreading",
    "110": "spreading",
    "170": "localized_cycle",
    "184": "localized_cycle",
    "204": "localized_cycle",
}


@lru_cache(maxsize=None)
def _results():
    return core.collect()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_conventions_and_eca_primitives():
    assert eca.PANEL_RULES == (110, 54, 184, 30, 45, 22, 90, 0, 255)
    assert eca.CONTROL_RULES == (8, 170, 204)
    table110 = [
        eca.rule_output(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    assert table110 == [0, 1, 1, 1, 0, 1, 1, 0]
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert eca.rule_output(90, l, c, h) == (l ^ h)
                assert eca.rule_output(0, l, c, h) == 0
                assert eca.rule_output(255, l, c, h) == 1
    # shift_s moves patterns right by s.
    assert eca.int_to_word(eca.shift_k_int(eca.word_to_int("001"), 1, 3), 3) == "100"
    assert eca.int_to_word(eca.shift_k_int(eca.word_to_int("100"), -1, 3), 3) == "001"
    # Bitwise ring stepper matches independent tuple stepper.
    for rule in eca.ALL_RULES:
        for n in (1, 4, 5):
            step = eca.make_stepper(rule, n)
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = eca.tuple_ring_step(row, rule)
                exp_int = sum(b << i for i, b in enumerate(expected))
                assert step(x) == exp_int
    # Declared background selection policy reproduces known selected words.
    sel110 = eca.select_pure_shift_background(110, 14)
    assert (sel110["word"], sel110["p"], sel110["s"], sel110["temporal_period"]) == (
        "00010011011111",
        14,
        10,
        7,
    )
    sel54 = eca.select_pure_shift_background(54, 8)
    assert (sel54["word"], sel54["p"], sel54["s"], sel54["temporal_period"]) == (
        "00010111",
        8,
        5,
        8,
    )
    sel0 = eca.select_pure_shift_background(0, 8)
    assert (sel0["word"], sel0["p"], sel0["temporal_period"]) == ("0", 1, 1)
    # Rule-54 general temporal cycle is declared and is not pure-shift.
    bg = eca.r54_background_verification(80)
    assert bg["background_words"] == ["1000", "1101", "0010", "0111"]
    assert bg["F_of_1000"] == "1101"
    assert bg["pure_shift_applicable"] is False
    assert bg["pure_shift_s"] is None and bg["signed_s"] is None
    assert bg["checks"] == 8 and bg["failures"] == []
    assert eca.panel_ring_width(14, 48) == 42
    assert eca.panel_ring_width(8, 48) == 48


def test_r54_catalog_and_provenance():
    res = _results()
    r54 = res["r54_family"]
    assert r54["catalog_summary"]["named_class_count"] == 14
    orders = {r["label"]: r for r in r54["catalog_summary"]["orders"]}
    for order in range(2, 13):
        rec = orders["A%d" % order]
        assert rec["period"] == 4
        assert rec["component_counts"] == [order] * 4
        if order % 2 == 0:
            assert rec["defect_counts"] == [order, order + 1, order, order + 1]
        else:
            assert rec["defect_counts"] == [order + 2, order, order, order]
    a4 = r54["a4_record"]
    assert a4["cycle_rows_sha256"] == (
        "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    )
    assert a4["cycle_key_sha256"] == (
        "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"
    )
    assert a4["period"] == 4
    assert a4["component_counts"] == [4, 4, 4, 4]
    assert a4["defect_counts"] == [4, 5, 4, 5]
    assert len(a4["cycle_rows"]) == 4
    prov = r54["provenance"]
    assert prov["comparison_count"] == 8
    assert prov["failure_count"] == 0
    assert all(c["match"] for c in prov["comparisons"])
    assert "experiments/round14_competitive_hunt/data/results.json" in prov["files"]


def test_r54_growth_and_repair_conditioning():
    res = _results()
    r54 = res["r54_family"]
    growth = r54["growth_chain"]
    assert growth["total_checks"] == 255
    assert growth["total_success"] == 255
    assert growth["total_failures"] == 0
    assert len(growth["rows"]) == 10
    repair = r54["component_repair"]
    assert repair["total_safe_trials"] == 466
    assert repair["total_success"] == 352
    assert repair["total_failures"] == 114
    assert repair["phase_totals"] == {
        "0": {"n_safe_trials": 118, "success_to_target": 118},
        "1": {"n_safe_trials": 115, "success_to_target": 58},
        "2": {"n_safe_trials": 118, "success_to_target": 118},
        "3": {"n_safe_trials": 115, "success_to_target": 58},
    }
    cond = repair["conditioning"]
    assert cond["repairable_state_count"] == 12
    assert cond["non_repairable_state_count"] == 4
    assert cond["outcome_depends_on_internal_state"] is True
    suff = cond["readout_sufficiency"]
    assert suff["phase_and_component_index"]["sufficient"] is True
    assert suff["phase_and_component_index"]["alias_pair_count"] == 0
    assert suff["phase_and_component_index"]["bits"] == 4
    assert suff["defect_count"]["sufficient"] is False
    assert suff["defect_count"]["alias_pair_count"] == 8
    assert suff["defect_count"]["distinct_values"] == 2
    assert suff["component_count"]["sufficient"] is False
    assert suff["component_count"]["alias_pair_count"] == 48
    assert suff["phase"]["sufficient"] is False
    assert suff["phase"]["alias_pair_count"] == 8
    assert suff["damaged_row_sha256"]["sufficient"] is True
    single = r54["single_cell_map"]
    assert single["outcome_counts"] == {
        "A3": 4,
        "A4": 33,
        "A5": 4,
        "A6": 30,
        "A7": 1,
        "OTHER": 8,
    }
    assert single["target_class_cell_count"] == 33
    assert single["target_cells_in_defect_components"] == []
    assert len(single["target_cells_in_background"]) == 33
    assert single["cycle_class_readout_aliases_background_flips"] is True


def test_r54_overgrowth_and_fluctuation_protocols():
    res = _results()
    r54 = res["r54_family"]
    over = r54["overgrowth"]
    labels = {
        (r["construct"], r["k"]): r["outcome_label"]
        for r in over["rows"]
        if r["construct"].startswith("A4_intact") or r["construct"].startswith("A4_damaged")
    }
    for k in range(1, 5):
        assert labels[("A4_intact_M", k)] == "A%d" % (4 + k)
        assert labels[("A4_intact_P", k)] == "A%d" % (4 + k)
    assert labels[("A4_intact_mixed_MP", 4)] == "OTHER"
    assert labels[("A4_intact_mixed_MP", 2)] == "A4"
    assert labels[("A4_damaged_comp0_M", 0)] == "A3"
    assert labels[("A4_damaged_comp0_M", 1)] == "A4"
    assert labels[("A4_damaged_comp0_M", 2)] == "A5"
    assert over["overgrowth_resistant"] is False
    assert over["intact_A4_same_species_labels"] == ["A5", "A6", "A7", "A8"]
    fluct = r54["fluctuations"]["protocols"]
    assert fluct["all_M"]["rounds_completed"] == 4
    assert [r["recovery_steps"] for r in fluct["all_M"]["rounds"]] == [9, 59, 11, 7]
    assert fluct["all_P"]["rounds_completed"] == 4
    assert fluct["alternating_MP"]["rounds_completed"] == 4
    assert [r["recovery_steps"] for r in fluct["alternating_MP"]["rounds"]] == [
        9,
        63,
        9,
        65,
    ]
    assert fluct["no_resource"]["rounds_completed"] == 0
    assert fluct["all_M_short_horizon_8"]["rounds_completed"] == 0
    assert fluct["all_M_no_phase_wait"]["rounds_completed"] == 2
    assert fluct["alternating_MP"]["cell_steps"] == 12240


def test_r54_ring_sizes_cycle_cap_margin_and_background_flip():
    res = _results()
    r54 = res["r54_family"]
    ring_rows = {r["ring_n"]: r for r in r54["ring_sizes"]["ring_rows"]}
    assert sorted(ring_rows) == [16, 20, 24, 32, 40, 48, 80, 120]
    assert all(r["built"] for r in ring_rows.values())
    for n in (16, 20):
        for sp in ("M", "P"):
            assert ring_rows[n]["phase0_repair"][sp]["n_safe_anchors"] == 0
            assert ring_rows[n]["phase0_repair"][sp]["success_to_target"] == 0
        assert ring_rows[n]["repairable_phase0"] is False
    for n in (24, 32, 40, 48, 80, 120):
        for sp in ("M", "P"):
            rep = ring_rows[n]["phase0_repair"][sp]
            assert rep["all_safe_succeed"] is True
            assert rep["n_safe_anchors"] > 0
        assert ring_rows[n]["repairable_phase0"] is True
    assert ring_rows[80]["phase0_repair"]["M"]["n_safe_anchors"] == 58
    assert ring_rows[80]["phase0_repair"]["P"]["n_safe_anchors"] == 60
    caps = r54["ring_sizes"]["cycle_cap_sweep"]
    assert [(c["cycle_cap"], c["label"]) for c in caps] == [
        (3, "CAP"),
        (4, "CAP"),
        (5, "A4"),
        (8, "A4"),
        (6000, "A4"),
    ]
    margins = r54["ring_sizes"]["safe_margin_sweep"]
    assert [m["margin"] for m in margins] == [0, 2, 4, 8, 12, 16, 20]
    assert [m["M"]["n_safe_anchors"] for m in margins] == [20, 18, 17, 15, 13, 11, 9]
    assert margins[0]["M"]["success_to_target"] == 18
    for m in margins[1:]:
        assert m["M"]["success_to_target"] == m["M"]["n_safe_anchors"]
        assert m["P"]["success_to_target"] == m["P"]["n_safe_anchors"]
    bg = r54["background_readout_flip"]
    assert bg["same_row_sequence"] is True
    assert bg["classification_flips"] is True
    assert bg["general_background_classification"] == "localized_A4"
    assert bg["pure_shift_background_classification"] == "not_localized"
    assert [r["general_background"]["component_count"] for r in bg["rows"]] == [4] * 4
    assert [r["pure_shift_background"]["component_count"] for r in bg["rows"]] == [
        12,
        28,
        12,
        28,
    ]
    assert [r["general_background"]["max_gap"] for r in bg["rows"]] == [73, 72, 73, 72]
    assert [r["pure_shift_background"]["max_gap"] for r in bg["rows"]] == [2] * 4


def test_fsm_controls_and_scripted_aliases():
    res = _results()
    fsm_constructs = res["fsm_constructs"]
    homeo = fsm_constructs["fsm_homeostat"]
    assert homeo["classification"] == "endogenous_homeostatic"
    assert homeo["coordinates"]["persistence"] is True
    assert homeo["coordinates"]["restoration"] is True
    assert homeo["coordinates"]["overgrowth_resistance"] is True
    assert homeo["coordinates"]["fluctuation_persistence"] is True
    assert homeo["coordinates"]["internal_state_conditioned_uptake"] is True
    assert homeo["coordinates"]["minimal_condition_satisfied"] is True
    assert homeo["persistence"]["checks"] == 8
    assert homeo["persistence"]["failures"] == 0
    assert homeo["restoration"]["experiments"] == 9
    assert homeo["restoration"]["successes"] == 8
    assert homeo["restoration"]["disturbance_recovery_step"] == 2
    assert homeo["overgrowth_resistance"]["successes"] == 3
    assert homeo["overgrowth_resistance"]["experiments"] == 3
    assert homeo["fluctuation_persistence"]["rounds_ok"] == 4
    assert homeo["fluctuation_persistence"]["states"] == [1, 0, 1, 0, 1, 0, 1, 0, 1]
    assert [r["uptake"] for r in homeo["uptake_conditioning"]["rows"]] == [1, 0, 0]
    assert homeo["minimal_conditions"]["sufficient_alphabet"] is True
    assert homeo["minimal_conditions"]["disturbance_count"] == 3
    insuff = fsm_constructs["fsm_insufficient_variety"]
    assert insuff["variety"]["sufficient_alphabet"] is False
    assert insuff["variety"]["missing_responses"] == ["decay_-1"]
    assert insuff["restricted_states"]["unreachable_from_states"] == [2]
    assert insuff["classification"] != "endogenous_homeostatic"
    accum = fsm_constructs["fsm_overgrowth_accumulator"]
    assert accum["successes"] == 0
    assert accum["coordinates"]["overgrowth_resistance"] is False
    assert accum["coordinates"]["internal_state_conditioned_uptake"] is False
    assert accum["classification"] != "endogenous_homeostatic"
    fsm_alias = fsm_constructs["fsm_scripted_alias"]
    assert fsm_alias["same_observed_trajectory"] is True
    assert fsm_alias["classification_differs"] is True
    assert fsm_alias["endogenous"]["classification"] == "endogenous_homeostatic"
    assert fsm_alias["exogenous_scripted"]["classification"] == "exogenous_scripted"
    assert fsm_alias["cost"]["endogenous_interface_bits_per_step"] == 0
    assert fsm_alias["cost"]["exogenous_interface_bits_per_step"] == 2
    assert fsm_alias["cost"]["exogenous_script_actions"] == 8
    ca_alias = res["r54_family"]["ca_scripted_alias"]
    assert ca_alias["same_observed_rows"] is True
    assert ca_alias["trajectory_sha256"] == ca_alias["scripted_trajectory_sha256"]
    assert ca_alias["trajectory_sha256"] == (
        "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
    )
    assert ca_alias["script_flips_per_step"] == [59, 20, 59, 20]
    assert ca_alias["classification_differs"] is True
    assert ca_alias["endogenous_classification"] == res["r54_family"]["classification"]
    assert ca_alias["exogenous_scripted_classification"] == "exogenous_scripted"


def test_panel_pipeline_and_negative_controls():
    res = _results()
    panel_res = res["panel_results"]
    assert panel_res["panel"]["required"] == [110, 54, 184, 30, 45, 22, 90, 0, 255]
    assert panel_res["panel"]["controls"] == [8, 170, 204]
    ext = panel_res["background_selection"]["external_comparison"]
    assert ext["comparison_count"] == 48
    assert ext["failure_count"] == 0
    assert all(c["match"] for c in ext["comparisons"])
    kinds = {
        rkey: rec["kind"]
        for rkey, rec in panel_res["pipeline"]["per_rule"].items()
    }
    assert kinds == EXPECTED_PANEL_KINDS
    for rkey, rec in panel_res["pipeline"]["per_rule"].items():
        if rec["kind"] == "vacuous_collapse":
            assert rec["classification"] == "vacuous_background_target"
            assert rec["localized"] is None
        elif rec["kind"] == "spreading":
            assert rec["classification"] == "spreading"
            assert rec["localized"] is None
        elif rec["kind"] == "unresolved_cap":
            assert rec["classification"] == "unresolved_cap"
            assert rec["localized"] is None
        else:
            assert rec["localized"] is not None
            loc = rec["localized"]
            assert loc["persistence"]["failures"] == 0
            assert "coordinates" in loc
    rec54 = panel_res["pipeline"]["per_rule"]["54"]
    assert rec54["localized"]["damage"]["outcomes"] == {
        "CAP": 1,
        "other": 1,
        "target": 1,
    }
    assert rec54["localized"]["resource"]["outcomes"] == {"other": 3}
    assert rec54["localized"]["overgrowth"] == [
        {"k": 1, "outcome": "other"},
        {"k": 2, "outcome": "other"},
        {"k": 3, "outcome": "other"},
    ]
    rec184 = panel_res["pipeline"]["per_rule"]["184"]
    assert rec184["localized"]["damage"]["outcomes"] == {"other": 4}
    assert rec184["localized"]["coordinates"]["restoration"] is False
    cons = panel_res["conservation_obstruction"]
    assert cons["checks"] == 1530
    assert cons["failures"] == []
    assert cons["rule184_cycle_popcounts"] == [8]
    assert cons["rule184_single_cell_flips"] == 48
    assert cons["rule184_flips_preserving_popcount"] == 0
    caps = panel_res["cap_sensitivity"]
    assert caps["alt_background_flip_count"] == 1
    assert caps["threshold_flip_count"] == 2
    for row in caps["alt_background_rows"]:
        assert row["alt_background_valid_pure_shift"] is True
    row54 = next(r for r in caps["alt_background_rows"] if r["rule"] == 54)
    assert row54["primary_kind"] == "localized_cycle"
    assert row54["alt_kind"] == "spreading"
    assert row54["classification_flips"] is True


def test_minimal_conditions_and_cost_vectors():
    res = _results()
    mc = res["minimal_conditions"]
    assert mc["r54_conditioning_summary"]["outcome_depends_on_internal_state"] is True
    suff = mc["r54_readout_sufficiency"]
    assert suff["phase_and_component_index"]["sufficient"] is True
    assert suff["defect_count"]["sufficient"] is False
    assert suff["phase_and_defect_count"]["alias_pair_count"] == 4
    pos = mc["fsm_requisite_variety_positive"]
    neg = mc["fsm_requisite_variety_negative"]
    assert pos["sufficient_alphabet"] is True
    assert neg["sufficient_alphabet"] is False
    assert mc["fsm_feedback_polarity"]["polarity_ok"] is True
    assert mc["fsm_feedback_polarity"]["failures"] == []
    assert mc["rule184_conservation_obstruction"]["checks"] == 1530
    # Cost-vector schema and separation (no scalar ranking).
    schema = set(model.COST_VECTOR_KEYS)
    assert "complexity" not in schema and "score" not in schema
    for name, vec in res["cost_vectors"].items():
        assert set(vec.keys()) == schema, name
        assert vec["canonical_hash_bits"] == 256
        assert vec["record_json_bytes"] > 0
        assert isinstance(vec["cell_steps"], int)
    r54c = res["r54_family"]["cost_vectors"]
    assert r54c["r54_A4_repair"]["restoration_experiments"] == 466
    assert r54c["r54_A4_repair"]["overgrowth_experiments"] == 0
    assert r54c["r54_excess_resources"]["overgrowth_experiments"] == 35
    assert r54c["r54_fluctuation_protocols"]["fluctuation_experiments"] == 24
    assert r54c["r54_single_cell_map"]["restoration_experiments"] == 80
    homeo_cost = res["cost_vectors"]["fsm_homeostat"]
    assert homeo_cost["readout_bits"] == 2
    assert homeo_cost["actuator_bits"] == 2
    assert homeo_cost["memory_bits"] == 2
    assert homeo_cost["controller_table_entries"] == 3
    assert homeo_cost["interface_bits_per_step"] == 0
    assert homeo_cost["environment_bits_per_step"] == 3


def test_heldout_determinism_manifest_and_claims():
    res = _results()
    ho = res["heldout_checks"]
    assert ho["eca_primitive_bitwise_vs_tuple"]["checks"] == 600
    assert ho["r54_ring_replays"]["checks"] == 40
    assert ho["fsm_transition_table"]["checks"] == 18
    assert ho["fsm_two_step_exhaustive"]["checks"] == 216
    assert ho["panel_conservation"]["checks"] == 1530
    assert ho["panel_alternate_width_replays"]["checks"] == 11
    assert res["counts"]["heldout_checks_total"] == 2423
    assert res["counts"]["heldout_failures_total"] == 0
    assert res["counts"]["checks_failures_total"] == 0
    assert res["counts"]["checks_total"] == 2482
    # Deterministic re-run equality.
    payload = json.dumps(res, indent=2, sort_keys=True) + "\n"
    digest1 = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    res2 = core.collect()
    payload2 = json.dumps(res2, indent=2, sort_keys=True) + "\n"
    assert digest1 == hashlib.sha256(payload2.encode("utf-8")).hexdigest()
    # Committed results/manifest integrity.
    data_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    assert data_path.exists() and manifest_path.exists()
    data = json.loads(data_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    assert data["determinism"]["rerun_equal"] is True
    assert data["determinism"]["digest_sha256"] == data["determinism"]["rerun_digest_sha256"]
    assert manifest["lane"] == "round15_bench"
    assert manifest["owner"] == "round15-bench"
    assert manifest["round"] == 15
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round15_bench.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round15_bench.py"
    assert manifest["results_sha256"] == _sha256(data_path)
    assert manifest["results_bytes"] == data_path.stat().st_size
    assert manifest["missing_source_files"] == []
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want
    # Claims ledger schema and content bounds.
    claims_path = LANE / "claims.tsv"
    rows = list(csv.reader(claims_path.open(newline=""), delimiter="\t"))
    assert rows[0] == [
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
    body = rows[1:]
    assert 8 <= len(body) <= 12
    ids = [r[0] for r in body]
    assert len(ids) == len(set(ids))
    for r in body:
        assert len(r) == 9
        assert r[7] == "round15-bench"
        assert r[8] == "15"
        assert r[2] in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
    text = claims_path.read_text().lower() + (LANE / "notes.md").read_text().lower()
    for forbidden in (
        "first thermostat in the universe",
        "actual life",
        "biological agency",
        "physical constant",
        "completed theory of regulation",
    ):
        assert forbidden not in text
