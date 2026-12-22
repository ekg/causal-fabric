"""Tests for Round-13 lane B2 (cybernetics-chemistry).

Covers schema/provenance/manifest, exact independent re-computation of every
construction and obstruction, the Stage-A data ingest (recomputed from the
committed JSON with recorded hashes), and the claims ledger.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round13_cybernetics import (
    ca,
    chemistry,
    cybernetics,
    run_all,
    stage_a,
    transducers,
)

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_cybernetics"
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
    assert manifest["lane"] == "round13_cybernetics"
    assert manifest["owner"] == "round13-cybernetics"
    assert manifest["round"] == 13
    assert manifest["command"] == "python3 -m experiments.round13_cybernetics.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    res = _results()
    assert manifest["parameters"] == res["caps"]
    assert res["lane"] == "round13_cybernetics"
    assert res["owner"] == "round13-cybernetics"
    assert res["round"] == 13
    assert "exact integer" in res["evidence_type"]
    assert "no floating point" in res["evidence_type"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    assert "tests/test_round13_cybernetics.py" in manifest["source_sha256"]
    assert "experiments/round13_cybernetics/notes.md" in manifest["source_sha256"]
    assert "experiments/round13_cybernetics/claims.tsv" in manifest["source_sha256"]
    assert "experiments/round13_cybernetics/run_all.py" in manifest["source_sha256"]


def test_claims_schema_and_coverage():
    rows = _claims()
    assert len(rows) >= 12
    assert len({row["id"] for row in rows}) == len(rows)
    statuses = set()
    for row in rows:
        assert row["owner"] == "round13-cybernetics"
        assert row["round"] == "13"
        assert row["status"] in ALLOWED_STATUSES, row["status"]
        for key in CLAIMS_HEADER:
            assert row[key].strip(), (row["id"], key)
        statuses.add(row["status"])
    assert {"proved", "independently reproduced", "refuted", "conjectural"} <= statuses


def test_stage_a_provenance_hashes_match_files():
    provenance = _results()["stage_a_provenance"]["provenance"]
    assert len(provenance) == 7
    loaded = stage_a.load_stage_a(ROOT)
    for key, entry in provenance.items():
        rel = entry["path"]
        path = ROOT / rel
        raw = path.read_bytes()
        assert len(raw) == entry["bytes"]
        assert hashlib.sha256(raw).hexdigest() == entry["sha256"]
        assert loaded[key]["sha256"] == entry["sha256"]


# ---------------------------------------------------------------------------
# CA conventions and background phase formula
# ---------------------------------------------------------------------------


def test_eca_rule_convention_and_background():
    # Rule 110 truth table bits: f(111)=0, f(110)=1, f(000)=0, f(010)=1, f(100)=0
    assert ca.rule_bit(110, 1, 1, 1) == 0
    assert ca.rule_bit(110, 1, 1, 0) == 1
    assert ca.rule_bit(110, 0, 0, 0) == 0
    assert ca.rule_bit(110, 0, 1, 0) == 1
    assert ca.rule_bit(110, 1, 0, 0) == 0
    cert = ca.pure_shift_certificate(110, "00010011011111")
    assert cert["pure_shift"] is True
    assert cert["s"] == 10
    assert cert["L"] == 7
    assert cert["p"] == 14
    # background_row matches direct line evolution with time-dependent padding
    width = 70
    rows = [ca.background_row("00010011011111", 10, t, width) for t in range(6)]
    for t in range(5):
        left, right = ca.background_boundary_bits(
            "00010011011111", 10, t, width
        )
        assert ca.line_step(110, rows[t], width, left, right) == rows[t + 1]
    # shift convention shift_s(w)[i] = w[(i-s) mod p]
    x = ca.chars_to_int("100")
    assert ca.bits_to_word(ca.ring_shift(x, 3, 1), 3) == "010"


# ---------------------------------------------------------------------------
# Abstract chemistry demos
# ---------------------------------------------------------------------------


def test_abstract_closure_and_grammar_demos():
    fg = chemistry.finite_ground_table_demo()
    assert fg["closed"] is True
    assert fg["closure"]["P"] == ["a", "b", "c"]
    assert fg["closure"]["strict_rounds"] == 1
    concat = chemistry.concatenation_schema_demo(4)
    assert concat["grammar_size"] == 2
    assert concat["constant_grammar_growing_species"] is True
    assert len(concat["rounds"]) == 5
    for row in concat["rounds"]:
        assert row["species_count"] == (1 << row["round"])
        assert row["max_width"] == (1 << row["round"])
    assert concat["truncated_fixed_point_not_global"] is True
    assert concat["truncated_width_2_fixed_point"] is True
    assert concat["truncated_ignored_next_round"] == [3, 4]
    exh = chemistry.finite_closure_exhaustive_check(2)
    assert exh["holds"] is True
    assert exh["grammars_enumerated"] == 16
    assert exh["orbits_checked"] == 64
    assert exh["failures"] == 0
    for n in (4, 8):
        tight = chemistry.chain_grammar_tightness(n)
        assert tight["tight"] is True
        assert tight["strict_rounds"] == n - 1


# ---------------------------------------------------------------------------
# Reaction network and panel classification from committed data
# ---------------------------------------------------------------------------


def test_reaction_network_recomputed_from_committed_data():
    loaded = stage_a.load_stage_a(ROOT)
    cc = loaded["closure_chemistry"]["data"]
    primary = cc["primary_rule110"]
    net = chemistry.analyze_reaction_network(
        primary["experiments"], primary["species"], modulus=14
    )
    out = _results()["level2_chemistry"]["reaction_network_rule110"]
    assert net["total_experiments"] == 1757
    assert net["resolved_experiments"] == 1258
    assert net["unresolved_or_foreign_experiments"] == 499
    assert net["distinct_multiset_rules"] == 256
    assert net["ambiguous_incoming_multisets_count"] == 10
    assert net["catalytic_reaction_count"] == 42
    assert net["autocatalytic_reaction_count"] == 4
    assert net["catalytic_synthesis_count"] == 40
    assert net["coarse_template_class_transition_count"] == 412
    assert net["resolved_charge_checks"] == 1258
    assert net["resolved_charge_failures"] == 0
    assert net["unresolved_or_foreign_charge_failures"] == 133
    assert net["self_sustaining_core_size"] == 21
    assert net["self_sustaining_pruning_iterations"] == 7
    assert net["self_sustaining_core_product_leaks"] == 0
    assert net["self_sustaining_core_rule_count"] == 108
    assert net["elementary_never_produced_count"] == 6
    # values must match the committed results.json section
    for key in (
        "distinct_multiset_rules",
        "catalytic_reaction_count",
        "autocatalytic_reaction_count",
        "self_sustaining_core_size",
        "resolved_charge_checks",
        "coarse_template_class_transition_count",
    ):
        assert net[key] == out[key]


def test_panel_classification_from_committed_data():
    loaded = stage_a.load_stage_a(ROOT)
    panel = loaded["closure_chemistry"]["data"]["panel"]
    cls = chemistry.classify_panel(panel)
    assert cls["entry_count"] == 12
    assert cls["agreement_count"] == 12
    assert cls["all_agree"] is True
    assert cls["class_counts"] == {
        "vacuum_no_species": 7,
        "ballistic_no_reaction": 3,
        "weak_partial_fixed_point": 1,
        "open_growing_combinatorial": 1,
    }
    out = _results()["level2_chemistry"]["panel_classification"]
    assert out["agreement_count"] == 12
    assert out["class_counts"] == cls["class_counts"]


def test_self_constructing_witness_charges_recomputed():
    loaded = stage_a.load_stage_a(ROOT)
    primary = loaded["closure_chemistry"]["data"]["primary_rule110"]
    res = run_all._self_constructing_witness_charges(primary, 14)
    assert res["witness_count"] == 4
    assert res["charge_checks"] == 4
    assert res["charge_failures"] == 0
    assert res["all_charge_balanced"] is True
    out = _results()["level2_chemistry"]["self_constructing_witness_charges"]
    assert out["witness_count"] == 4
    assert out["all_charge_balanced"] is True


# ---------------------------------------------------------------------------
# Transducers: canonical controls and block cybernetics
# ---------------------------------------------------------------------------


def test_canonical_transducer_controls():
    controls = cybernetics.canonical_transducer_controls()
    assert controls["feedthrough"]["sensor_channels"]["0"]["differ_step"] == 0
    assert controls["feedthrough"]["actuator_channels"]["0"]["kind"] == "feedthrough"
    assert controls["feedthrough"]["memory"]["hidden_memory"] is False
    assert controls["delay2_memory"]["sensor_channels"]["0"]["differ_step"] == 2
    assert (
        controls["delay2_memory"]["actuator_channels"]["0"]["kind"]
        == "state_controlled"
    )
    assert controls["delay2_memory"]["memory"]["hidden_memory"] is True
    assert controls["delay2_memory"]["memory"]["q_io_signature_classes"] == 2
    assert controls["delay2_memory"]["memory"]["q_eventual"] == 4
    assert controls["latch_accumulator"]["sensor_channels"]["0"]["differ_step"] == 1
    assert controls["latch_accumulator"]["memory"]["hidden_memory"] is False


def test_rule184_block_cybernetics_recomputed():
    bc = cybernetics.rule184_block_cybernetics(1)
    assert all(row["is_sensor"] for row in bc["sensor_channels"].values())
    assert all(row["differ_step"] == 1 for row in bc["sensor_channels"].values())
    assert all(
        row["kind"] == "state_controlled"
        for row in bc["actuator_channels"].values()
    )
    assert bc["memory"]["q_io_signature_classes"] == 4
    assert bc["memory"]["q_eventual"] == 4
    assert bc["memory"]["hidden_memory"] is False
    env = bc["environment_dependency"]
    assert env["invariant_under_background"] is False
    assert env["min_perturbation_hamming_weight"] == 0
    assert bc["zero_input_open_loop_fails"] is True
    # exhaustive regulation policy counts
    counts = {
        k: v["valid_policy_count"]
        for k, v in bc["regulation_policy_searches"].items()
    }
    assert counts == {"word": 32, "parity": 2, "left_bit": 2, "right_bit": 2}
    cert = bc["regulation_policy_searches"]["word"]["first_valid_policy"]
    assert cert["all_invariant"] is True
    assert cert["all_enter_within_k"] is True
    # honest open-loop result: constant input u=1 already works without sensing
    assert bc["constant_inputs_maintaining_A_without_sensing"] == [1]
    assert (
        bc["regulation_policy_searches"]["word"][
            "valid_constant_inputs_without_sensing"
        ]
        == [1]
    )
    # compare with committed results.json
    out = _results()["level3_cybernetics"]["rule184_block_cybernetics"]
    assert out["constant_inputs_maintaining_A_without_sensing"] == [1]
    assert out["regulation_policy_searches"]["word"]["valid_policy_count"] == 32


# ---------------------------------------------------------------------------
# Persistent modes, induction certificates, perturbations
# ---------------------------------------------------------------------------


def test_induction_certificates_and_direct_simulation():
    glider = cybernetics.glider_induction_certificate(
        110, "00010011011111", 10, 0, 3, 2, [152, 154, 155]
    )
    assert glider["verified"] is True
    assert glider["residue_class_count"] == 1
    assert glider["total_mismatches"] == 0
    assert glider["total_comparisons"] == 16
    sim = cybernetics.simulate_localized_defect(
        110, "00010011011111", 10, 0, [152, 154, 155], 400, 20
    )
    cf = cybernetics.closed_form_check(
        sim, "00010011011111", 10, 0, 3, 2, [152, 154, 155]
    )
    assert cf["matches_closed_form"] is True
    car = cybernetics.glider_induction_certificate(184, "0", 0, 0, 1, 1, [20])
    assert car["verified"] is True
    assert car["total_comparisons"] == 5
    sim_car = cybernetics.simulate_localized_defect(184, "0", 0, 0, [20], 120, 30)
    cf_car = cybernetics.closed_form_check(sim_car, "0", 0, 0, 1, 1, [20])
    assert cf_car["matches_closed_form"] is True
    # results.json records match
    pm = _results()["level3_cybernetics"]["persistent_modes"]
    assert pm["rule110_glider"]["induction_certificate"]["verified"] is True
    assert pm["rule184_car"]["induction_certificate"]["verified"] is True


def test_perturbation_scans_and_rule30_negative():
    g = cybernetics.perturbation_scan(
        110,
        "00010011011111",
        10,
        0,
        [152, 154, 155],
        400,
        30,
        [156, 157],
        7,
    )
    assert g["restored_to_identical"] == 0
    assert g["annihilated"] >= 1
    out_g = _results()["level3_cybernetics"]["persistent_modes"]["rule110_glider"][
        "perturbation_scan"
    ]
    assert out_g["restored_to_identical"] == 0
    assert out_g["outcome_counts"] == {"annihilates": 1, "spreading": 7}
    c = cybernetics.perturbation_scan(
        184, "0", 0, 0, [20], 120, 30, [19, 20, 21], 6
    )
    assert c["annihilated"] == 1
    assert sum(
        1 for row in c["perturbations"] if row["final_defect_count"] == 1
    ) == 0
    scan = cybernetics.rigidity_scan(30, "0", 0, 0, [60], 120, 20, 4, 4)
    assert scan["rigid_candidates"] == []
    sim = cybernetics.simulate_localized_defect(30, "0", 0, 0, [60], 120, 20)
    spans = [ca.support_summary(d, 120)["span"] for d in sim["defects"]]
    assert spans == [2 * t + 1 for t in range(21)]


def test_rule184_alternating_domain_wall_recomputed():
    dw = cybernetics.rule184_alternating_domain_wall(80, (30, 40), 45)
    assert dw["piecewise_two_domain_all_checked"] is True
    assert dw["piecewise_checked_steps"] == 20
    assert dw["particle_count_conserved"] is True
    assert dw["particle_count"] == 40
    assert dw["eventual_cycle"]["transient_length"] == 35
    assert dw["eventual_cycle"]["cycle_length"] == 2
    assert dw["eventual_cycle"]["cycle_is_pure_alternating_background"] is True
    out = _results()["level3_cybernetics"]["persistent_modes"][
        "rule184_alternating_domain_wall"
    ]
    assert out["eventual_cycle"]["transient_length"] == 35
    assert out["eventual_cycle"]["cycle_length"] == 2


# ---------------------------------------------------------------------------
# Self-modification, self-reproduction construction and obstructions
# ---------------------------------------------------------------------------


def test_self_modification_machine_recomputed():
    sm = cybernetics.program_machine()
    assert sm["self_modification_step"] == 3
    assert sm["program_sequence_all_ones"] == [0, 0, 0, 1, 1, 1, 1]
    assert sm["input_sequences_checked"] == 32
    assert sm["input_sequences_with_same_program_timing"] == 32
    assert sm["program_dynamics_input_independent"] is True
    assert sm["program_laws_differ"] is True
    assert sm["negative_control_zero_self_modification"] is True
    out = _results()["level3_cybernetics"]["self_modification"]
    assert out["self_modification_step"] == 3


def test_rule90_scan_and_lucas_certificate():
    scan = cybernetics.rule90_duplication_scan()
    assert scan["rules_scanned"] == 256
    assert scan["duplicating_rule_count"] == 16
    assert scan["bit_characterisation_matches_scan"] is True
    assert scan["rule90_duplicates_in_one_step"] is True
    assert scan["rule90_rows"][:3] == [
        "000010000",
        "000101000",
        "001000100",
    ]
    assert scan["rule90_one_counts"] == [1, 2, 2, 4]
    lucas = cybernetics.rule90_lucas_certificate(16, 90)
    assert lucas["matches_lucas_closed_form"] is True
    assert lucas["time_steps_checked"] == 17
    out = _results()["level3_cybernetics"]["self_reproduction"][
        "rule90_duplication_scan"
    ]
    assert out["duplicating_rule_count"] == 16


def test_reproduction_obstructions_recomputed():
    cons = cybernetics.rule184_conservation_obstruction(6)
    assert cons["obstruction_holds"] is True
    assert cons["ring_conservation_failures"] == 0
    assert cons["single_particle_failures"] == 0
    assert cons["open_line_loss_identity_failures"] == 0
    mod = cybernetics.modular_charge_obstruction((2, 4, 7, 14))
    assert (
        mod["p14_nonzero_charge_single_copy_duplication_impossible"] is True
    )
    assert mod["p14_single_copy_duplication_allowed_charges"] == [0]
    mass = cybernetics.mass_multiplicity_obstruction_check()
    assert mass["obstructions_hold"] is True
    assert mass["can_reach_two_copies_by_mass_balance"] is False
    assert mass["can_reach_two_copies_multiplicity_nonincreasing"] is False
    assert mass["resource_rule_mass_balanced"] is True
    assert mass["resource_reaches_two_copies"] is True


# ---------------------------------------------------------------------------
# Internal checks and negative-control summary
# ---------------------------------------------------------------------------


def test_internal_checks_and_negative_controls():
    res = _results()
    checks = res["checks"]
    assert checks["total"] >= 45
    assert checks["failed"] == 0
    assert checks["failed_keys"] == []
    neg = res["negative_controls"]
    assert neg["vacuous_panel_rules"] == [0, 8, 22, 30, 45, 90, 255]
    assert neg["rule30_no_bound_state_within_caps"] is True
    assert neg["zero_background_open_loop_block_regulation_fails"] is True
    assert neg["single_bit_perturbations_restore_modes"] == {
        "rule110_glider": 0,
        "rule184_car": 0,
    }
    assert neg["truncated_width_cap_not_global_closure"] is True
    assert neg["unresolved_rows_excluded_from_charge_check"] is True
    assert neg["fixed_program_machine_zero_self_modification"] is True
