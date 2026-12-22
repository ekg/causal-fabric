"""Tests for Round-13 lane C2 (`spec-adv`) — adversarial specification/axiom audit."""

from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round13_spec_adv import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_spec_adv"
RESULTS = json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def _lane_results() -> dict:
    return {
        spec["dir"]: json.loads((ROOT / "experiments" / spec["dir"] / "data/results.json").read_text(encoding="utf-8"))
        for spec in core.LANES
    }


def test_manifest_and_claims_schema():
    for key in ("lane", "results_file", "results_sha256", "source_sha256", "command"):
        assert key in MANIFEST
    assert MANIFEST["lane"] == "round13-spec-adv"
    assert MANIFEST["results_file"] == "data/results.json"
    assert MANIFEST["command"] == "python3 -m experiments.round13_spec_adv.run_all"
    results_path = LANE / "data/results.json"
    assert hashlib.sha256(results_path.read_bytes()).hexdigest() == MANIFEST["results_sha256"]
    assert MANIFEST["source_sha256"], "source map must be non-empty"
    for rel, digest in MANIFEST["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
    assert "tests/test_round13_spec_adv.py" in MANIFEST["source_sha256"]
    with (LANE / "claims.tsv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    assert rows[0] == core.CLAIMS_HEADER
    assert len(rows) > 5
    ids = []
    for row in rows[1:]:
        assert len(row) == 9
        assert all(field.strip() for field in row)
        assert row[2] in core.ALLOWED_STATUSES
        assert row[7] == "round13-spec-adv"
        assert row[8] == "13"
        ids.append(row[0])
    assert len(ids) == len(set(ids))
    assert all(not cid.startswith("round13") for cid in ids)


def test_committed_schema_audit_clean():
    schema = RESULTS["schema"]
    assert schema["lanes_audited"] == core.LANE_DIRS
    assert schema["checks_failed"] == 0
    assert schema["contract_violations"] == []
    assert schema["checks_total"] == 295
    assert schema["source_audit"]["claims_rows"] == 47
    assert schema["lean"]["lean_file_exists"] is True
    kinds = schema["deviations_by_kind"]
    assert kinds["cross_lane_duplicate_claim_ids"] == 1
    assert kinds["manifest_missing_test_command_key"] == 8
    assert kinds["manifest_lane_vs_dir"] == 1


def test_convention_table_and_witnesses():
    conv = RESULTS["conventions"]
    assert conv["checks_failed"] == 0
    assert len(conv["table"]) == 10
    for lane_rows in conv["table"].values():
        assert set(lane_rows.keys()) == set(core.CONVENTION_FIELDS)
        for row in lane_rows.values():
            assert row["declared"] or row["not_applicable"], row
    witness_ids = [w["id"] for w in conv["witnesses"]]
    assert witness_ids == [f"W{i:02d}" for i in range(1, 13)]
    verdicts = {w["id"]: w["verdict"] for w in conv["witnesses"]}
    for wid in ("W01", "W02", "W09", "W11"):
        assert verdicts[wid] == "consistent"
    for wid in ("W03", "W04", "W05", "W06", "W07", "W08", "W10", "W12"):
        assert verdicts[wid] == "needs_qualification"


def test_witness_recomputation_exact():
    basics = core._witness_basics()
    assert basics["diff_counts"] == [11, 67, 123, 179, 235, 291]
    assert basics["refdom_piecewise_failures"] == 0
    assert basics["topo_boundary_failures"] == 0
    assert basics["admissible_intervals_t0"] == [(281, 300), (281, 301), (281, 302), (281, 303)]
    assert basics["agree_cells_phases_0_and_6"] == 480
    assert basics["only_inside_range"] == [281, 299]
    assert basics["only_outside_min_at_or_above_300"] == 303
    assert basics["phase_identifiability"]["k_star"] == 5
    assert basics["phase_identifiability"]["examples"]["4"] == [{"word": "1111", "offsets": [9, 10]}]
    decomp = basics["single_bit_ambiguity"]["decompositions"]
    assert decomp["phase_plus_2"]["valid"] and decomp["phase_plus_8"]["valid"]
    assert (decomp["phase_plus_2"]["left_charge"], decomp["phase_plus_2"]["right_charge"]) == (2, 12)
    assert (decomp["phase_plus_8"]["left_charge"], decomp["phase_plus_8"]["right_charge"]) == (8, 6)
    assert basics["charges_phase_minus"]["sum_mod_p"] == 0
    assert basics["charges_phase_plus"]["sum_mod_p"] == 0
    assert basics["clocks"]["refdom_L_formula_equals_topo_a"] is True
    assert basics["window_core_counts"]["8"] == 8
    assert basics["interface_band_cells"] == 25


def test_phase_sign_identity_and_reduced_vehicles():
    w, p, s = core.ETHER_WORD, core.ETHER_P, core.ETHER_S_RAW
    assert all(
        core.phase_minus_bit(w, p, s, t, 8, i) == core.phase_plus_bit(w, p, s, t, 6, i)
        for t in range(0, 5)
        for i in range(1120)
    )
    assert Fraction(-1, 2) == Fraction(-2, 4)
    assert Fraction(2, 3) == Fraction(2, 3)


def test_pure_shift_census_and_background_selection():
    classes110 = core.pure_shift_classes(110, 14)
    assert len(classes110) == 5
    assert {c["p"] for c in classes110} == {1, 4, 8, 9, 14}
    ether = [c for c in classes110 if c["p"] == 14][0]
    assert ether["word"] == core.ETHER_WORD
    assert ether["s_raw"] == 10 and ether["s_signed"] == -4 and ether["L"] == 7
    assert len(core.pure_shift_classes(184, 14)) == 353
    classes110_8 = [c for c in classes110 if c["p"] <= 8]
    assert core.select_background(classes110_8)["p"] == 8
    assert core.select_background(core.pure_shift_classes(54, 8))["word"] == "00010111"
    assert core.select_background(core.pure_shift_classes(184, 8))["word"] == "00000001"
    # bench observation-selected disagreement word is a rule-derived pure-shift word
    w = "00001111010011"
    assert core.minimal_spatial_period(w) == 14
    assert any(
        "".join(w[(i - sh) % 14] for i in range(14)) == core.pure_shift_step(w, 30)
        for sh in range(14)
    )


def test_closure_and_unified_recomputation():
    results = _lane_results()
    section = core._rederive_closure_unified(results)
    assert section["checks_failed"] == 0
    prim = section["closure_chemistry_primary"]
    assert prim["species_total"] == 44
    assert (prim["molecules"], prim["interfaces"]) == (11, 33)
    assert (prim["elementary"], prim["composite"]) == (19, 25)
    assert prim["productive_reaction_rules"] == 131
    assert prim["generating_grammar_size"] == 150
    assert prim["round_new_species_counts"] == [13, 11, 1]
    assert prim["round_max_new_widths"] == [20, 27, 18]
    assert section["bench_closure_histories"] == {
        "0": [0],
        "110": [14, 36],
        "184": [91, 246, 256],
        "22": [38, 49],
        "255": [0],
        "30": [8, 20],
        "45": [35, 118, 169],
        "54": [24, 69, 105, 121],
        "90": [12, 33, 49],
    }
    assert section["unified_panel_mismatches"] == []


def test_nullspace_recomputation():
    results = _lane_results()
    section = core._rederive_nullspaces(results)
    assert section["checks_failed"] == 0
    r110 = section["rule110"]
    r54 = section["rule54"]
    assert r110["testable_entries"] == 353
    assert (r110["rank"], r110["nullity"]) == (7, 3)
    assert all(v == 3 for v in r110["mod_nullities"].values())
    assert r54["testable_entries"] == 16
    assert (r54["rank"], r54["nullity"]) == (3, 1)
    assert r54["mod_nullities"]["2"] == 2
    assert all(r54["mod_nullities"][p] == 1 for p in ("3", "5", "7"))
    assert r54["mod4_solution_count"] == 8


def test_identifiability_recomputation():
    results = _lane_results()
    section = core._rederive_identifiability(results)
    assert section["checks_failed"] == 0
    assert section["w5_rule184_decomposition_ambiguity"] == {
        "composite_template_101": True,
        "two_elementary_cars": True,
    }
    assert section["k_star"] == 5
    assert section["reflection_symmetric_rules_include_54_90_204_0_255_51"] is True
    assert section["reflection_asymmetric_rules_110_184_30_170"] is True


def test_long_horizon_recomputation():
    results = _lane_results()
    section = core._rederive_long_horizon(results)
    assert section["checks_failed"] == 0
    sus = section["sustained"]
    assert sus["rows_compared"] == 2001
    assert sus["mismatches"] == 0
    assert sus["recurrence_verified"] is True
    col = section["collision"]
    assert col["onset_t"] == 905 and col["t_react"] == 917
    assert col["onset_domain_length"] == 14
    assert col["uniform_phase8_after_react"] is True
    assert col["window"] == [[905, 917]]
    assert section["notes_hash_discrepancy"]["verdict"].startswith("notes.md section 6 quotes a stale hash")


def test_cybernetics_recomputation():
    results = _lane_results()
    section = core._rederive_cybernetics(results)
    assert section["checks_failed"] == 0
    assert section["glider_closed_form_block_times"] == 31
    assert section["glider_closed_form_ok"] is True
    assert section["rule184_car_closed_form_ok"] is True
    assert section["rule90_duplication_rules"] == [
        18, 26, 50, 58, 82, 90, 114, 122, 146, 154, 178, 186, 210, 218, 242, 250
    ]
    assert section["rule184_block_regulation_valid_policies"] == {
        "left_bit": 2, "parity": 2, "right_bit": 2, "word": 32
    }
    assert section["constant_open_loop_inputs"] == [1]


def test_axiom_and_overclaim_audits():
    ax = RESULTS["axioms"]
    assert ax["checks_failed"] == 0
    assert ax["flagged_claims"] == []
    assert ax["asymptotic_scan"]["unqualified"] == []
    assert ax["prohibited_scan"]["flagged"] == []
    assert ax["reference_free_claims"]["flagged"] == []
    assert ax["hidden_lattice_audit"]["domain_sim_prediction_path_lattice_calls"] == []
    assert ax["hidden_lattice_audit"]["domain_sim_domains_py_step_references"] == []
    assert ax["novelty_audit"]["consistent_with_source_audit"] is True
    assert ax["novelty_audit"]["strong_novelty_claims"] == []
    assert ax["breakdown_coverage"]["claims_rows_mentioning_breakdown"] == 0
    assert ax["claim_families"]["charge_conservation"]["matched_claims"] == 59


def test_verdict_ledger_consistency():
    ledger = RESULTS["verdict_ledger"]
    totals = RESULTS["totals"]
    assert len(ledger) == totals["ledger_entries"] == 27
    assert all(e["verdict"] in {"consistent", "needs_qualification", "counterexample"} for e in ledger)
    counts = {
        v: sum(1 for e in ledger if e["verdict"] == v)
        for v in ("consistent", "needs_qualification", "counterexample")
    }
    assert counts["consistent"] == totals["ledger_consistent"] == 17
    assert counts["needs_qualification"] == totals["ledger_needs_qualification"] == 10
    assert counts["counterexample"] == totals["ledger_counterexample"] == 0
    assert [e["id"] for e in ledger] == (
        [f"W{i:02d}" for i in range(1, 13)]
        + [f"RC{i:02d}" for i in range(1, 9)]
        + [f"AX{i:02d}" for i in range(1, 8)]
    )
    assert RESULTS["rederivation"]["checks_total"] == 84
    assert RESULTS["rederivation"]["checks_failed"] == 0
