"""Tests for Round-11 lane B3 (`rule110-long-horizon`)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round11_rule110_long import core
from experiments.round11_rule110_long import scattering
from experiments.round11_rule110_long import simulator

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_rule110_long"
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
ALLOWED_STATUS = {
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
def _recomputed() -> dict:
    committed = core.load_committed()
    return simulator.run_declared_experiment(committed)


def test_manifest_and_results_schema():
    manifest = _manifest()
    assert manifest["lane"] == "round11-rule110-long-horizon"
    assert manifest["command"] == "python3 -m experiments.round11_rule110_long.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["parameters"] == _results()["caps"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    res = _results()
    assert res["lane"] == "round11-rule110-long-horizon"
    assert res["round"] == 11
    assert res["rule"] == 110
    assert "exact integer/boolean" in res["conventions"]["evidence_type"]
    assert res["committed_artifacts"]["experiments/round11_collisions/data/results.json"]["sha256"] == (
        "4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf"
    )
    assert res["committed_artifacts"]["experiments/round11_rule110_catalog/data/results.json"]["sha256"] == (
        "703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891"
    )
    assert res["rule110_fast_path_verification"]["failures"] == 0
    assert res["rule110_fast_path_verification"]["checks"] == 510


def test_committed_background_and_species():
    res = _results()
    bg = res["background"]
    assert bg["word"] == "00010011011111"
    assert (bg["p"], bg["s"], bg["L"]) == (14, 10, 7)
    assert bg["cycle_failures"] == 0
    assert bg["phase_formula_failures"] == 0
    assert bg["phase_formula_checks"] == 98
    assert bg["minimal_spatial_period"] == 14
    assert bg["minimal_temporal_period"] == 7
    assert bg["catalogue_ether_agrees"] is True
    assert bg["word_sha256"] == "3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479"
    sp = res["declared_species"]
    assert sp["R110-S06"]["q"] == 3 and sp["R110-S06"]["e"] == 2
    assert sp["R110-S06"]["ether_frame_residue_mod_p"] == 0
    assert sp["R110-S06"]["catalogue_cross_reference"]["catalog_id"] == "S05"
    assert sp["R110-S01"]["q"] == 4 and sp["R110-S01"]["e"] == -2
    assert sp["R110-S01"]["ether_frame_residue_mod_p"] == 0
    assert sp["R110-S01"]["catalogue_cross_reference"] is None


def test_certified_scattering_table():
    res = _results()
    st = res["scattering_table"]
    assert st["entry_count"] == 24
    assert st["hashes_verified_count"] == 24
    assert st["hash_failures"] == []
    assert st["scale0_count"] == 12
    assert st["all_scale0_annihilation"] is True
    for e in st["entries"]:
        assert e["outcome_kind"] == "annihilation"
        assert e["hashes_verified"] is True
        assert e["defect_empty_after_t_ann"] is True
        assert e["t_ann"] is not None
        assert e["hashes_computed"] == e["hashes_committed"]
    focus = [e for e in st["entries"] if e["tag"] == "R110-00235"][0]
    assert focus["alignment_key"] == [1, 12, 3, 9]
    assert focus["separation_actual"] == 39
    assert focus["collision_onset_t"] == 26
    assert focus["t_ann"] == 57
    # the same table is rebuilt deterministically by the lane code
    rebuilt = scattering.build_scattering_table(core.load_committed())
    assert rebuilt["entry_count"] == 24
    assert rebuilt["hashes_verified_count"] == 24
    assert rebuilt["hash_failures"] == []


def test_first_contact_uniqueness():
    fc = _results()["scattering_table"]["first_contact_uniqueness"]
    assert fc["checks"] == 96
    assert fc["failures"] == 0
    assert fc["unique_key"] is True
    assert fc["keys_seen"] == [[1, 12, 3, 9]]


def test_initial_configuration_preconditions():
    res = _results()
    ic = res["initial_configuration"]
    assert ic["ring_size"] == 2240
    assert ic["ring_periods"] == 160
    assert ic["species_multiset"] == {"R110-S01": 3, "R110-S06": 5}
    assert len(ic["particles"]) == 8
    assert ic["initial_defect_cells"] == 64
    pc = ic["precondition_check"]
    assert pc["valid"] is True
    assert pc["violations"] == []
    assert pc["min_initial_anchor_distance"] == 101
    assert pc["declared_min_anchor_separation"] == 60
    assert pc["disjoint_supports"] is True
    assert pc["sum_particle_defect_cells"] == 64
    assert ic["initial_row_sha256"] == (
        "b535899ba5798f8d31dd7396cb9efd6490338153815654dc05511e5ef8ae4fe5"
    )
    assert ic["initial_defect_sha256"] == (
        "9b97b7822bd617c3a21da225dabf7af3453661a9793756a667736493f7812ce5"
    )
    assert len(ic["initial_row_bits"]) == 2240
    assert hashlib.sha256(ic["initial_row_bits"].encode("utf-8")).hexdigest() == ic["initial_row_sha256"]


def test_event_schedule_and_prediction():
    res = _results()
    pred = res["prediction"]
    assert pred["lattice_updates_in_prediction"] == 0
    events = pred["events"]
    assert len(events) == 3
    assert [e["t_event"] for e in events] == [72, 181, 288]
    assert [e["t_completion"] for e in events] == [129, 238, 345]
    assert [e["entry_tag"] for e in events] == ["R110-00235"] * 3
    assert all(e["alignment_key"] == [1, 12, 3, 9] for e in events)
    assert all(e["separation_actual"] == 39 for e in events)
    assert [e["min_other_anchor_distance"] for e in events] == [183, 313, 202]
    assert pred["prelude_final_time"] == 345
    tail = pred["final_particles"]
    assert [(p["id"], p["species_id"], p["phase"], p["anchor"]) for p in tail] == [
        (0, "R110-S06", 1, 1880),
        (5, "R110-S06", 1, 662),
    ]
    assert pred["query_times"] == [500, 1000, 10000, 50000, 100000]
    qs = {q["t"]: q for q in pred["query_records"]}
    assert qs[500]["directly_verified"] is True
    assert qs[500]["match"] is True
    assert qs[100000]["predicted_row_sha256"] == (
        "711005a87fe418dfbf40e938caaafa6c1bb4674df843ab3936a00ceebe2cae22"
    )
    assert qs[100000]["predicted_defect_cells"] == 10
    # exact recurrence extrapolation identity for a far query time
    committed = core.load_committed()
    table = scattering.build_scattering_table(committed)
    particles = [dict(p) for p in simulator.INITIAL_CONFIGURATION]
    events = [dict(e) for e in events]
    T_pre = pred["prelude_final_time"]
    q = 3
    e = 2
    base_r = 1
    k = (100000 - (T_pre + base_r)) // q
    assert T_pre + base_r + q * k == 100000
    base_row = simulator.predict_row_at(T_pre + base_r, particles, events, table, 2240)
    extrap = core.shift_int(base_row, e * k, 2240)
    direct_pred = simulator.predict_row_at(100000, particles, events, table, 2240)
    assert extrap == direct_pred


def test_direct_verification_zero_mismatches():
    dv = _results()["direct_verification"]
    assert dv["T_verify"] == 500
    assert dv["rows_compared"] == 501
    assert dv["mismatch_count"] == 0
    assert dv["first_mismatch"] is None
    assert dv["sequence_hashes_equal"] is True
    assert dv["direct_rows_sha256"] == dv["predicted_rows_sha256"]
    assert dv["direct_cell_steps"] == 2240 * 500 == 1120000


def test_tail_recurrence_and_inductive_certificate():
    res = _results()
    ic = res["inductive_certificate"]
    assert ic["status"] == "proved"
    assert ic["prelude_collision_events"] == 3
    assert ic["recurrence_block_collision_events"] == 0
    assert "finite certified collision prelude" in ic["collision_schedule_character"]
    pre = ic["prelude"]
    assert pre["event_count"] == 3
    assert pre["prelude_final_time"] == 345
    assert pre["all_events_certified_annihilation_entries"] is True
    assert pre["separation_hypotheses_checked_exactly"] is True
    assert pre["temporal_gap_required"] == 50
    tail = ic["tail"]
    assert tail["final_particle_species"] == ["R110-S06"]
    assert tail["final_particle_count"] == 2
    assert tail["q"] == 3 and tail["e"] == 2
    assert tail["direct_recurrence_checks"] == 153
    assert tail["direct_recurrence_failures"] == 0
    assert tail["predicted_recurrence_checks"] == 153
    assert tail["predicted_recurrence_failures"] == 0
    assert tail["tail_support_disjoint"] is True
    assert tail["tail_min_anchor_distance"] == 1022
    sc = ic["species_cycle_verification"]
    assert sc["R110-S06"]["checks"] == 21 and sc["R110-S06"]["failures"] == 0
    assert sc["R110-S06"]["translation_checks"] == 21
    assert sc["R110-S06"]["translation_failures"] == 0
    assert sc["R110-S01"]["checks"] == 36 and sc["R110-S01"]["failures"] == 0
    assert sc["R110-S01"]["translation_checks"] == 36
    assert sc["R110-S01"]["translation_failures"] == 0
    assert ic["entry_hash_verification"] == {
        "entries": 24,
        "verified": 24,
        "failures": [],
    }
    assert ic["first_contact_uniqueness"]["failures"] == 0


def test_cost_accounting():
    c = _results()["costs"]
    assert c["ring_size"] == 2240
    assert c["T_declared"] == 100000
    assert c["T_verify"] == 500
    assert c["hypothetical_direct_simulation_cell_steps_full_T"] == 2240 * 100000 == 224000000
    assert c["hypothetical_direct_simulation_cell_values_full_T"] == 2240 * 100001 == 224002240
    assert c["direct_verification_cell_steps_used"] == 1120000
    assert c["direct_verification_rows_compared"] == 501
    assert c["table_certification_cell_steps"] == 24 * 980 * 220 == 5174400
    assert c["species_cycle_verification_cell_steps"] == 35000
    assert c["event_count"] == 3
    assert c["event_driven_lattice_updates"] == 0
    assert c["event_driven_prediction_counters"]["lattice_updates"] == 0
    assert c["event_driven_prediction_counters"]["pair_scans_total"] == 26
    assert c["event_driven_prediction_counters"]["tau_probes_total"] == 312
    assert c["query_row_evaluations"] == 5


def test_negative_controls():
    controls = {c["name"]: c for c in _results()["negative_controls"]}
    assert set(controls) == {
        "uncatalogued_single_cell_perturbation",
        "overlapping_valid_alignment_pair",
        "unsupported_species_pair_S03_S01",
    }
    a = controls["uncatalogued_single_cell_perturbation"]
    assert a["precondition_check"]["valid"] is False
    assert any("initial_defect_not_decomposable" in v for v in a["precondition_check"]["violations"])
    assert a["first_mismatch_vs_declared_prediction"]["t"] == 0
    b = controls["overlapping_valid_alignment_pair"]
    assert b["precondition_check"]["valid"] is False
    assert any("overlapping_initial_supports" in v for v in b["precondition_check"]["violations"])
    assert any("initial_anchor_separation" in v for v in b["precondition_check"]["violations"])
    assert b["naive_table_simulator_probe"]["naive_event_simulation"] == (
        "produced_events_without_precondition_check"
    )
    mm = b["naive_table_simulator_probe"]["first_mismatch_vs_naive_prediction"]
    assert mm["t"] == 1 and mm["diff_cells"] == 3
    c = controls["unsupported_species_pair_S03_S01"]
    assert c["precondition_check"]["valid"] is False
    assert c["simulator_action"].startswith("rejected:unsupported species")
    assert c["committed_collision_table_pair_S03_S01_outcomes"] == {"emergent_resolved": 56}


def test_claims_tsv_schema():
    path = LANE / "claims.tsv"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) >= 11
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        assert cols[2] in ALLOWED_STATUS, cols[2]
        assert cols[7] == "round11-rule110-long-horizon"
        assert cols[8] == "11"


def test_recomputation_matches_committed_results():
    res = _results()
    rec = _recomputed()
    for key in (
        "background",
        "declared_species",
        "initial_configuration",
        "scattering_table",
        "prediction",
        "direct_verification",
        "inductive_certificate",
        "costs",
        "negative_controls",
    ):
        assert rec[key] == res[key], key
