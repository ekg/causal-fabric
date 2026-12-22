"""Tests for Round-11 lane B2 (`emergent-simulator`)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round11_simulator import catalog
from experiments.round11_simulator import core
from experiments.round11_simulator import simulator
from experiments.round11_simulator import trace_checker
from experiments.round11_simulator import validation

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round11_simulator"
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


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _datasets() -> dict:
    _, datasets = catalog.compile_all_datasets(ROOT)
    return datasets


def test_manifest_and_results_schema():
    manifest = _manifest()
    results = _results()
    assert manifest["lane"] == "round11_simulator"
    assert manifest["command"] == "python3 -m experiments.round11_simulator.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["parameters"] == results["caps"]
    assert results["lane"] == "round11_simulator"
    assert results["round"] == 11
    assert "exact integer/boolean" in results["evidence_type"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert want is not None, rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    for rel in (
        "experiments/round11_simulator/simulator.py",
        "experiments/round11_simulator/trace_checker.py",
        "experiments/round11_simulator/validation.py",
        "tests/test_round11_simulator.py",
        "experiments/round11_simulator/notes.md",
        "experiments/round11_simulator/claims.tsv",
    ):
        assert rel in manifest["source_sha256"]
    summary = results["summary"]
    assert summary["declared_configs_all_exact"] is True
    assert summary["failure_witnesses_all_expected"] is True
    assert summary["cost_scaling_all_exact"] is True


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) >= 10
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        assert cols[1], line
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round11-simulator", cols[7]
        assert cols[8] == "11", cols[8]


def test_core_primitives_and_kinematics():
    # Rule-110 truth table under the project convention.
    table = [
        core.rule_bit(110, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)
    ]
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    # Ring update agrees with the explicit rule for several rules and rows.
    for rule in (110, 54, 184):
        for x in (0, 1, 5, 13, 27, 91):
            n = 7
            row = [(x >> i) & 1 for i in range(n)]
            expected = 0
            for i in range(n):
                b = core.rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
                expected |= b << i
            assert core.step_ring(x, rule, n) == expected
    # Shift convention: shift_s(w)[i] = w[(i-s) mod p].
    assert core.shift_word("0001", 1) == "1000"
    assert core.shift_int(core.word_to_int("0001"), 1, 4) == core.word_to_int("1000")
    # Closed-form forward/backward kinematics are exact inverses.
    for steps, q in (([4, -1, -1], 3), ([-1, -1, 1, -1], 4), ([1, 0, 0, -1], 4)):
        for phase in range(q):
            for dt in range(-20, 21):
                ph1, pos1 = core.advance_species(steps, q, phase, 1000, dt)
                ph2, pos2 = core.advance_species(steps, q, ph1, pos1, -dt)
                assert ph2 == phase % q and pos2 == 1000
    # Species state period examples.
    assert core.species_state_period(7, [-11, -11, -11, -8, -9, -11, -9], 14, 1) == 7
    assert core.species_state_period(1, [1], 4, 4) == 4
    assert core.lcm(12, 21) == 84


def test_stage_a_data_and_reconciliation():
    results = _results()
    sources = results["stage_a_sources"]
    for key in (
        "collisions",
        "rule110_catalog",
        "object_discovery",
        "vacuum_discovery",
    ):
        src = sources[key]
        assert src["present"] is True
        p = ROOT / src["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == src["sha256"]
    rec = results["background_reconciliation"]["rule110"]
    assert rec["collisions_background"] == {
        "word": "00010011011111",
        "p": 14,
        "s": 10,
        "L": 7,
    }
    assert rec["matches_rule110_catalog"] is True
    assert rec["matches_vacuum_discovery"] is True


def test_reaction_tables_compiled_counts_and_consistency():
    results = _results()
    rt = results["reaction_tables"]
    r110 = rt["rule110"]
    assert r110["species_count"] == 11
    assert r110["settle_lag"] == 80
    assert set(r110["table_species_ids"]) == {
        "R110-S01",
        "R110-S03",
        "R110-S04",
        "R110-S05",
        "R110-S06",
        "R110-S07",
        "R110-S08",
    }
    by_outcome = {}
    for row in r110["reactions"]:
        assert row["inconsistent"] is None
        by_outcome[row["outcome"]] = by_outcome.get(row["outcome"], 0) + 1
    assert len(r110["reactions"]) == 14
    assert by_outcome == {"annihilation": 4, "emergent": 5, "unresolved": 5}
    assert by_outcome["unresolved"] == 5
    # Rule-54 and Rule-184 secondary reaction tables.
    r54 = rt["rule54"]
    assert r54["settle_lag"] == 1
    assert len(r54["reactions"]) == 3
    assert r54["derived_metadata"]["alignment_checks"][0]["species_id"] == "R54-N01"
    assert sorted(
        tuple(x) for x in r54["derived_metadata"]["alignment_checks"][0]["alignments"]
    ) == [(1, 1), (3, 3)]
    assert all(row["inconsistent"] is None for row in r54["reactions"])
    r184 = rt["rule184_alternating"]
    assert r184["settle_lag"] == 0
    assert len(r184["reactions"]) == 1
    assert r184["reactions"][0]["outcome"] == "annihilation"


def test_reaction_table_validation():
    results = _results()
    v = results["reaction_table_validation"]
    assert v["onset_checks"] == 556
    assert v["onset_matches"] == 556
    assert v["onset_failures"] == []
    assert v["pre_onset_checks"] == 23215
    assert v["pre_onset_failures"] == []
    assert v["resolved_entries"] == 346
    assert v["resolved_verified"] == 346
    assert v["resolved_failures"] == []
    assert v["unresolved_entries"] == 210
    assert v["all_onset_ok"] and v["all_pre_onset_ok"] and v["all_resolved_ok"]
    assert v["max_required_lag"]["rule110"] == 80
    assert v["max_required_lag"]["rule54"] == 1
    assert v["max_required_lag"]["rule184_alternating"] == 0
    # Recompute the validation independently here (bounded, deterministic).
    datasets = _datasets()
    bundle = catalog.load_stage_a_data(ROOT)
    redo = validation.validate_reaction_tables(datasets, bundle)
    assert redo["onset_matches"] == 556 and redo["resolved_verified"] == 346


def test_free_flow_validation():
    results = _results()
    ff = results["free_flow_validation"]
    assert ff["rule110"]["checks"] == 101
    assert ff["rule54"]["checks"] == 24
    assert ff["rule184_alternating"]["checks"] == 2
    for key in ff:
        assert ff[key]["failures"] == 0
        assert ff[key]["closure_failures"] == 0
        assert ff[key]["all_ok"] is True


def test_declared_configs_exact_trace():
    results = _results()
    sims = {row["name"]: row for row in results["config_simulations"]}
    expected = {
        "r110_free_equal_velocity": (0, []),
        "r110_annihilation_pair": (1, ["annihilation"]),
        "r110_emergent_pair": (1, ["emergent"]),
        "r110_two_annihilation_pairs": (2, ["annihilation", "annihilation"]),
        "r110_emergent_plus_spectator": (1, ["emergent"]),
        "r110_sequence_s05_s06_s01": (1, ["annihilation"]),
        "r54_annihilation_pair": (1, ["annihilation"]),
        "r54_emergent_pair": (1, ["emergent"]),
        "r54_free_stationary_pair": (0, []),
        "r184_annihilation_pair": (1, ["annihilation"]),
    }
    assert set(sims) == set(expected)
    for name, (n_events, outcomes) in expected.items():
        row = sims[name]
        trace = row["trace_check"]
        assert trace["exact_full_row_agreement"] is True, name
        assert trace["mismatch_count"] == 0, name
        assert trace["sample_checks_all_pass"] is True, name
        assert trace["window_rows_all_match"] is True, name
        events = row["simulator"]["events"]
        assert len(events) == n_events, name
        assert [e["outcome"] for e in events] == outcomes, name
        # Direct cost accounting coordinates are present and positive for T>0.
        cost = trace["cost_accounting"]
        assert cost["direct"]["cell_updates"] == row["N"] * row["horizon"]
        assert cost["event_operation_count"] >= 1
        assert cost["event_driven"]["events"] == n_events
        # The simulator claimed exact rows only outside recorded windows.
        assert trace["checked_free_times"] + trace["skipped_window_times"] == row["horizon"] + 1
    # Specific outcomes / windows verified in development.
    assert sims["r110_annihilation_pair"]["simulator"]["collision_windows"] == [[97, 177]]
    assert sims["r110_annihilation_pair"]["simulator"]["events"][0]["outgoing"] == []
    ev = sims["r110_emergent_pair"]["simulator"]["events"][0]
    assert ev["outgoing"][0]["species_id"] == "R110-N01"
    assert sims["r184_annihilation_pair"]["simulator"]["collision_windows"] == []
    assert sims["r54_annihilation_pair"]["simulator"]["collision_windows"] == [[11, 12]]
    # Final states after all events.
    assert sims["r110_annihilation_pair"]["simulator"]["segments"][-1]["particle_count"] == 0
    assert (
        sims["r110_sequence_s05_s06_s01"]["simulator"]["segments"][-1]["particle_count"] == 1
    )
    assert (
        sims["r54_emergent_pair"]["simulator"]["segments"][-1]["particle_count"] == 1
    )


def test_secondary_rules():
    results = _results()
    sims = {row["name"]: row for row in results["config_simulations"]}
    for name in ("r54_annihilation_pair", "r54_emergent_pair", "r184_annihilation_pair"):
        row = sims[name]
        assert row["dataset"] in ("rule54", "rule184_alternating")
        assert row["trace_check"]["exact_full_row_agreement"] is True
    assert "R54-N01" in [
        o["species_id"]
        for o in sims["r54_emergent_pair"]["simulator"]["events"][0]["outgoing"]
    ]
    # Direct re-run of the Rule-54 emergent configuration with the cached dataset.
    datasets = _datasets()
    d = datasets["rule54"]
    cfg = sims["r54_emergent_pair"]["initial_particles"]
    res = simulator.simulate(d, sims["r54_emergent_pair"]["N"], sims["r54_emergent_pair"]["horizon"], cfg)
    trace = trace_checker.check_trace(d, res, cfg, tag="retest_r54_emergent")
    assert trace["exact_full_row_agreement"] is True
    assert res.events[0]["outgoing"][0]["species_id"] == "R54-N01"


def test_simulator_does_not_step_lattice(monkeypatch):
    datasets = _datasets()
    d = datasets["rule110"]
    cfg = [
        {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
        {"species_id": "R110-S01", "phase": 0, "lab_anchor": 614},
    ]
    original = core.step_ring

    def _forbidden(*args, **kwargs):
        raise AssertionError("simulator must not call core.step_ring")

    monkeypatch.setattr(core, "step_ring", _forbidden)
    res = simulator.simulate(d, 14 * 140, 400, cfg)
    assert len(res.events) == 1
    # state_at and particle_list_at are also lattice-free.
    assert res.particle_list_at(50, d)[0]["species_id"] in ("R110-S05", "R110-S01")
    assert res.particle_list_at(300, d) == []
    monkeypatch.setattr(core, "step_ring", original)
    # Structural guard: simulator.py contains no step_ring call.
    src = (LANE / "simulator.py").read_text(encoding="utf-8")
    assert "step_ring(" not in src
    assert "from . import direct_ca" not in src


def test_cost_accounting_and_scaling():
    results = _results()
    scale = results["cost_scaling"]
    assert [row["horizon"] for row in scale] == [250, 500, 1000, 2000]
    assert all(row["exact_full_row_agreement"] for row in scale)
    assert all(row["event_operation_count"] == 1 for row in scale)
    direct = [row["direct_cell_updates"] for row in scale]
    assert direct == [490000, 980000, 1960000, 3920000]
    assert direct[-1] == 2 * direct[-2]
    # Colliding configurations have non-zero event-driven counts.
    sims = {row["name"]: row for row in results["config_simulations"]}
    cost = sims["r110_two_annihilation_pairs"]["trace_check"]["cost_accounting"]
    assert cost["event_driven"]["events"] == 2
    assert cost["event_operation_count"] > 0
    assert cost["direct"]["cell_updates"] == 2800 * 600
    # Determinism: re-running the same simulation reproduces the event log hash.
    datasets = _datasets()
    d = datasets["rule110"]
    spec = sims["r110_emergent_pair"]
    res1 = simulator.simulate(d, spec["N"], spec["horizon"], spec["initial_particles"])
    res2 = simulator.simulate(d, spec["N"], spec["horizon"], spec["initial_particles"])
    assert res1.events == res2.events
    assert res1.cost == res2.cost


def test_failure_witnesses():
    results = _results()
    witnesses = {w["name"]: w for w in results["failure_witnesses"]}
    expected = {
        "w_uncatalogued_species": "uncatalogued_species",
        "w_uncatalogued_collision": "uncatalogued_collision",
        "w_unresolved_collision": "unresolved_collision",
        "w_overlapping_collisions": "overlapping_collisions",
        "w_ring_wrap_aliasing": "ring_wrap_aliasing",
        "w_cap_species_width": "cap_exceeded",
        "w_cap_horizon": "cap_exceeded",
        "w_boundary_inconsistent": "boundary_inconsistent",
        "w_initial_overlap": "initial_overlap",
    }
    assert set(witnesses) == set(expected)
    for name, code in expected.items():
        w = witnesses[name]
        assert w["passed"] is True, name
        assert w["observed_code"] == code, name
        assert w["failure"]["code"] == code, name
    uncat = witnesses["w_uncatalogued_species"]["evidence"]
    assert uncat["species_in_rule110_catalog_lane"] is True
    assert uncat["species_in_compiled_collision_catalogue"] is False
    wrap = witnesses["w_ring_wrap_aliasing"]["evidence"]
    assert wrap["species_defect_width"] == 38
    assert wrap["ring_size"] == 28
    assert wrap["phase1_template_popcount_on_small_ring"] == 12
    assert wrap["phase1_expected_cells"] == 13
    overlap = witnesses["w_overlapping_collisions"]["failure"]["detail"]
    assert overlap["settle_lag"] == 80
    assert overlap["other_onset"] - overlap["primary_onset"] < 80
    unresolved = witnesses["w_unresolved_collision"]["failure"]["detail"]
    assert unresolved["pair"] == ["R110-S05", "R110-S03"]
    # Re-run one witness directly through the simulator API.
    datasets = _datasets()
    d = datasets["rule110"]
    with pytest.raises(simulator.DeclarativeFailure) as exc:
        simulator.simulate(
            d,
            14 * 140,
            200,
            [
                {"species_id": "R110-S02", "phase": 0, "lab_anchor": 489},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 544},
            ],
        )
    assert exc.value.code == "uncatalogued_collision"
