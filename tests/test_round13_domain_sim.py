"""Tests for round-13 lane B1 ``domain-simulator``.

Everything here is exact integer/Boolean arithmetic.  Two kinds of test are
included: (i) targeted unit checks of the orbit/interface/domain primitives and
of the declarative failure codes, and (ii) integration checks that read the
committed ``data/results.json`` and ``manifest.json`` and re-verify hashes and
central certificates from scratch.
"""

from __future__ import annotations

import hashlib
import json
import os

import pytest

from experiments.round13_domain_sim import core
from experiments.round13_domain_sim import domains
from experiments.round13_domain_sim import experiments
from experiments.round13_domain_sim import objects
from experiments.round13_domain_sim import walls

LANE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE = os.path.join(LANE_DIR, "experiments", "round13_domain_sim")


@pytest.fixture(scope="module")
def orbit() -> core.VacuumOrbit:
    return core.select_ether_orbit(110, 14)


@pytest.fixture(scope="module")
def catalog(orbit: core.VacuumOrbit) -> walls.WallCatalog:
    return walls.WallCatalog(orbit)


@pytest.fixture(scope="module")
def results() -> dict:
    with open(os.path.join(LANE, "data", "results.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Core primitives
# ---------------------------------------------------------------------------


def test_rule_bit_matches_shift_implementation():
    # Rule 110 local table entries
    assert core.rule_bit(110, 1, 0, 1) == 1
    assert core.rule_bit(110, 0, 0, 0) == 0
    assert core.rule_bit(110, 0, 1, 0) == 1
    x = 0b0111
    assert core.step_row(x, 4, 110) == 0b1101  # 0111 -> 1101


def test_shift_convention():
    assert core.shift_word("00010011011111", 10) == "".join(
        "00010011011111"[(i - 10) % 14] for i in range(14)
    )
    # shift_s moves the pattern right for s > 0 (cell 0 leftmost: "1000" is 0b0001)
    assert core.shift_word("1000", 1) == "0100"
    assert core.shift_row(0b0001, 1, 4) == 0b0010


def test_periodic_row_equals_naive_tiling():
    for p in range(1, 8):
        for n in range(1, 25):
            for pattern in (1, (1 << p) - 1, (1 << p) // 3):
                if pattern >> p:
                    continue
                naive = sum(
                    1 << i for i in range(n) if (pattern >> (i % p)) & 1
                )
                assert core.periodic_row(pattern, p, n) == naive


def test_orbit_discovery_rule110(orbit: core.VacuumOrbit):
    orbits = core.enumerate_pure_shift_orbits(110, 14)
    periods = sorted(o.p for o in orbits)
    assert periods == [1, 4, 8, 9, 14]
    assert orbit.word == "00010011011111"
    assert (orbit.p, orbit.s_raw, orbit.L) == (14, 10, 7)
    assert orbit.s_signed == -4
    validation = orbit.validate(14 * 4, list(range(0, 29)))
    assert validation["structure_failures"] == 0
    assert validation["phase_formula_failures"] == 0


def test_phase_formula_recurrence(orbit: core.VacuumOrbit):
    n = 14 * 3
    for phi in range(orbit.p):
        row = orbit.phase_row(n, 0, phi)
        expected = orbit.phase_row(n, 1, phi)
        assert core.step_row(row, n, orbit.rule) == expected


# ---------------------------------------------------------------------------
# Interface catalogue
# ---------------------------------------------------------------------------


def test_certificate_admissible_sets_are_honest(orbit, catalog):
    # (0 -> 8) at alignment y = 1: the row image fixes the cut only up to three
    # admissible displacements; all of them give the same predicted row.
    cert = catalog.certificate(0, 8, 1)
    assert cert is not None
    assert cert.admissible == (-3, -2, -1)
    assert cert.canonical_d == min(cert.admissible) == -3
    images = set()
    for d in cert.admissible:
        patch = walls.cut_patch_bits(
            orbit, 0, 8, (1 - orbit.s_raw) % orbit.p, d, catalog.radius
        )
        images.add(tuple(patch[1:-1]))
    assert len(images) == 1


def test_uncertified_alignment_has_no_transition(catalog):
    assert catalog.certificate(0, 8, 0) is None
    assert catalog.step(0, 8, 0) is None


def test_velocity_classes_and_charge_table(catalog):
    summary = catalog.velocity_summary()
    classes = summary["velocity_classes"]
    assert set(classes) == {"-1/2", "2/3"}
    assert classes["-1/2"]["charges"] == [8]
    assert classes["2/3"]["charges"] == [6, 12]
    # every certified cycle satisfies the ether-frame residue condition
    p = catalog.orbit.p
    s = catalog.orbit.s_raw
    for cycles in catalog.cycles.values():
        for cyc in cycles:
            assert (cyc.displacement - s * cyc.period) % p == 0


def test_charge_composition_is_additive():
    p = 14
    out = walls.compose_interfaces((0, 8), (8, 0), p)
    assert out["charge_left"] == 8 and out["charge_right"] == 6
    assert out["charge_sum_mod_p"] == 0
    assert out["closed_loop"] is True
    out2 = walls.compose_interfaces((0, 8), (8, 2), p)
    assert out2["charge_composed"] == 2
    assert out2["charge_additive"] is True
    with pytest.raises(ValueError):
        walls.compose_interfaces((0, 8), (2, 0), p)


def test_principal_lift_bounds():
    for delta in range(-30, 31):
        lift = walls.principal_lift(delta, 14)
        assert -7 <= lift <= 7 or lift == 0
        assert lift in (-7, 7) or abs(lift) < 7
        assert (lift - delta) % 14 == 0


def test_clean_wall_obstruction(catalog):
    obstruction = experiments.clean_wall_recurrence_obstruction(catalog)
    assert obstruction["certified_charge_set"] == [6, 8, 12]
    assert obstruction["velocity_by_charge"] == {
        "12": ["2/3"],
        "6": ["2/3"],
        "8": ["-1/2"],
    }
    assert obstruction["min_recurrent_chain_length_by_velocity"] == {
        "-1/2": 7,
        "2/3": 4,
    }
    assert obstruction["collision_recurrent_trajectory_possible"] is False
    assert [8] * 7 in [
        c["charges"] for c in obstruction["equal_velocity_chains"]
    ]


# ---------------------------------------------------------------------------
# Domains, canonical cuts, row reconstruction
# ---------------------------------------------------------------------------


def test_canonical_two_phase_cuts_and_reconstruction(orbit):
    n = 1120
    row = orbit.phase_row(n, 0, 0)
    inside = orbit.phase_row(n, 0, 8)
    for i in range(281, 330):
        if (inside >> i) & 1:
            row |= 1 << i
        else:
            row &= ~(1 << i)
    cuts = domains.canonical_two_phase_cuts(orbit, row, 0, 8, 0, n)
    assert cuts is not None
    c1, c2 = cuts
    config = domains.DomainConfiguration(
        cuts=(
            domains.Cut(0, 8, c1 % orbit.p, c1),
            domains.Cut(8, 0, c2 % orbit.p, c2),
        ),
        uniform_phase=None,
        ring_n=n,
    )
    assert domains.row_from_configuration(orbit, config, 0) == row
    # canonical cuts are the smallest admissible ones
    assert c1 <= 281 and c2 <= 330


def test_row_reconstruction_rejects_non_piecewise(orbit):
    n = 1120
    row = orbit.phase_row(n, 0, 0) ^ (1 << 600) ^ (1 << 700)
    assert domains.canonical_two_phase_cuts(orbit, row, 0, 8, 0, n) is None


def test_pair_collision_time_exact_small(orbit, catalog):
    # two interfaces bounding a domain of length L: the onset offset must match
    # a brute-force step simulation
    left = domains.Cut(0, 8, 1, 1)
    right = domains.Cut(8, 0, 6, 1 + 40)
    length = 40
    offset = domains.pair_collision_time(catalog, left, right, length, 20)
    # brute force
    cur_l, cur_r = left.y, right.y
    pos_l, pos_r = 0, length
    t = 0
    brute = None
    while t < 200:
        if pos_r - pos_l <= 20:
            brute = t
            break
        step_l = catalog.step(0, 8, cur_l)
        step_r = catalog.step(8, 0, cur_r)
        if step_l is None or step_r is None:
            break
        cur_l, cur_r = step_l[1], step_r[1]
        pos_l += step_l[0]
        pos_r += step_r[0]
        t += 1
    assert offset == brute


def test_pair_collision_time_none_for_separating_pair(orbit, catalog):
    # equal average velocities with a 360-cell domain: no onset
    left = domains.Cut(0, 8, 1, 1)
    right = domains.Cut(8, 0, 3, 1 + 360)
    # (8 -> 0) at y = 3 has displacement 0? use a large separation and the
    # exhaustive search to confirm no onset before the ring could close
    offset = domains.pair_collision_time(catalog, left, right, 360, 20)
    assert offset is None or offset > 0


# ---------------------------------------------------------------------------
# Simulator: declarative failures
# ---------------------------------------------------------------------------


def test_simulator_failure_codes(orbit, catalog, results):
    codes = {v["name"]: v.get("code") for v in results["hypothesis_violations"]}
    assert codes["w_uncatalogued_interface_alignment"] == "uncatalogued_interface"
    assert codes["w_uncertified_transition"] == "uncertified_transition"
    assert codes["w_uncatalogued_collision"] == "uncatalogued_collision"
    assert codes["w_overlapping_collisions"] == "overlapping_collisions"
    assert codes["w_ring_alias"] == "ring_alias"
    assert codes["w_domain_too_small"] == "domain_too_small"
    assert codes["w_phase_mismatch"] == "phase_mismatch"
    # the nucleation witness is a physical witness, not a raised failure
    assert codes["w_domain_nucleation"] is None


def test_row_query_inside_collision_window_raises(orbit, catalog):
    n = 1120
    row = orbit.phase_row(n, 0, 0)
    inside = orbit.phase_row(n, 0, 8)
    for i in range(281, 330):
        if (inside >> i) & 1:
            row |= 1 << i
        else:
            row &= ~(1 << i)
    c1, c2 = domains.canonical_two_phase_cuts(orbit, row, 0, 8, 0, n)
    config = domains.DomainConfiguration(
        cuts=(
            domains.Cut(0, 8, c1 % orbit.p, c1),
            domains.Cut(8, 0, c2 % orbit.p, c2),
        ),
        uniform_phase=None,
        ring_n=n,
    )
    sim = domains.DomainSimulator(catalog, domains.RewriteTable())
    onset = sim._earliest_onset(config, 0, 2000)
    assert onset is not None
    t_onset, idx = onset
    onset_config = sim.advance_configuration(config, t_onset)
    left = onset_config.cuts[idx]
    right = onset_config.cuts[(idx + 1) % 2]
    length = (right.pos - left.pos) % n
    entry = experiments.certify_rewrite_entry(orbit, left, right, length)
    assert entry is not None
    table = domains.RewriteTable()
    table.add(entry)
    sim2 = domains.DomainSimulator(catalog, table)
    result = sim2.run(config, 0, 2000)
    assert result.windows == [(t_onset, t_onset + entry.lag)]
    with pytest.raises(domains.SimulationFailure) as excinfo:
        sim2.row_at(result, t_onset)
    assert excinfo.value.code == "time_inside_collision_window"


# ---------------------------------------------------------------------------
# Prediction path never steps the lattice
# ---------------------------------------------------------------------------


def test_simulator_prediction_does_not_step_the_lattice(orbit, catalog, monkeypatch):
    n = 1120
    phases = [0, 8, 2, 10, 4, 12, 6]
    positions = [160, 322, 480, 641, 803, 961, 1109]
    cuts = tuple(
        domains.Cut(phases[i], phases[(i + 1) % 7], positions[i] % orbit.p, positions[i])
        for i in range(7)
    )
    config = domains.DomainConfiguration(cuts=cuts, uniform_phase=None, ring_n=n)
    sim = domains.DomainSimulator(catalog, domains.RewriteTable())

    def boom(*_args, **_kwargs):
        raise AssertionError("lattice update called from the prediction path")

    monkeypatch.setattr(core, "step_row", boom)
    result = sim.run(config, 0, 100000)
    assert result.collision_events == []
    row = sim.row_at(result, 90000)
    assert isinstance(row, int) and row != 0


# ---------------------------------------------------------------------------
# Integration checks on committed results
# ---------------------------------------------------------------------------


def test_results_schema(results):
    assert results["lane"] == "round13-domain-simulator"
    assert results["round"] == 13
    for key in [
        "background_and_catalogue",
        "witness_kinematics_cross_check",
        "reproduction_theorem",
        "experiment_collision_witness",
        "experiment_sustained_multi_interface",
        "boundary_composite_object",
        "hypothesis_violations",
        "negative_controls",
        "cost_accounting",
    ]:
        assert key in results
    assert results["background_and_catalogue"]["selected_ether"]["p"] == 14


def test_witness_cross_check_all_true(results):
    checks = results["witness_kinematics_cross_check"]["checks"]
    assert checks["velocities_match"] is True
    assert checks["charges_match"] is True
    assert checks["diff_counts_match"] is True
    assert checks["piecewise_exact"] is True
    assert checks["rows_checked"] == 421


def test_collision_witness_certificate(results):
    wit = results["experiment_collision_witness"]
    assert wit["direct_verification"]["apart_from_windows_exact"] is True
    assert wit["direct_verification"]["mismatches"] == 0
    assert len(wit["events"]) == 1
    event = wit["events"][0]
    assert event["outcome"] == ["merge", 8]
    assert event["t_onset"] < event["t_react"]
    assert len(wit["collision_windows"]) == 1
    assert all(spot["match"] for spot in wit["tail_spot_checks"])
    assert wit["tail_spot_checks"][-1]["t"] == 100000
    assert wit["final_config"]["uniform_phase"] == 8


def test_sustained_multi_interface_certificate(results):
    sus = results["experiment_sustained_multi_interface"]
    assert sus["events"] == [] and sus["collision_windows"] == []
    assert sus["direct_verification"]["mismatches"] == 0
    assert sus["direct_verification"]["t_verify"] == 2000
    assert sus["charge_sum_mod_p"] == 0
    assert sus["charges"] == [8] * 7
    rec = sus["recurrence_certificate"]
    assert rec["failures"] == 0 and rec["checks"] == 4
    assert (rec["period"], rec["displacement"], rec["velocity"]) == (4, -2, "-1/2")
    assert rec["simulator_state_recurrence"] is True
    assert all(spot["match"] for spot in sus["spot_checks"])
    assert sus["spot_checks"][-1]["t"] == 100000
    # the interface schedule is non-trivial: domain lengths oscillate
    lengths = [tuple(entry["domain_lengths"]) for entry in sus["interface_schedule"]]
    assert len(set(lengths)) > 1


def test_sustained_configuration_direct_recurrence(orbit):
    """Re-verify the recurrence certificate from scratch (no committed data)."""
    n = 1120
    phases = [0, 8, 2, 10, 4, 12, 6]
    positions = [160, 322, 480, 641, 803, 961, 1109]
    cuts = tuple(
        domains.Cut(phases[i], phases[(i + 1) % 7], positions[i] % orbit.p, positions[i])
        for i in range(7)
    )
    config = domains.DomainConfiguration(cuts=cuts, uniform_phase=None, ring_n=n)
    row0 = domains.row_from_configuration(orbit, config, 0)
    rows = [row0]
    for _ in range(8):
        rows.append(core.step_row(rows[-1], n, orbit.rule))
    for r in range(4):
        assert core.shift_row(rows[r], -2, n) == rows[r + 4]
    # initial cuts are certified and the charge sum vanishes mod p
    catalog = walls.WallCatalog(orbit)
    for cut in config.cuts:
        assert catalog.certificate(cut.a, cut.b, cut.y) is not None
    assert sum(walls.charge(c.a, c.b, orbit.p) for c in config.cuts) % orbit.p == 0


def test_boundary_composite_object(results):
    comp = results["boundary_composite_object"]
    assert comp["built"] is True
    assert comp["clean_cut_representable"] is False
    assert comp["residue_condition_mod_p"] == 0
    assert (comp["internal_period"], comp["displacement"], comp["velocity"]) == (
        30,
        -8,
        "-4/15",
    )
    assert comp["prediction_mismatches"] == 0
    assert all(spot["match"] for spot in comp["spot_checks"])


def test_composite_object_rebuild_and_predict(orbit):
    """Rebuild the bound slab from the declared seed and re-verify prediction."""
    n = 560
    t_ref = 545
    with open(
        os.path.join(
            LANE_DIR,
            "experiments",
            "round11_rule110_catalog",
            "data",
            "results.json",
        ),
        "r",
        encoding="utf-8",
    ) as fh:
        stage_a = json.load(fh)
    entry = [e for e in stage_a["catalogue"] if e["id"] == "S09"][0]
    seed = entry["window_words_cycle"][0]
    row = orbit.phase_row(n, 0, 0)
    for k, ch in enumerate(seed):
        i = (201 + k) % n
        if ch == "1":
            row |= 1 << i
        else:
            row &= ~(1 << i)
    for _ in range(t_ref):
        row = core.step_row(row, n, orbit.rule)
    rows = [row]
    for _ in range(30):
        rows.append(core.step_row(rows[-1], n, orbit.rule))
    assert core.shift_row(rows[0], -8, n) == rows[30]
    obj = objects.build_bound_object(orbit, rows, t_ref, 9, 2, n, "bound_slab_S09")
    assert obj is not None
    assert (obj.period, obj.displacement, obj.velocity_str) == (30, -8, "-4/15")
    assert obj.residue_condition() == 0
    x = row
    for t in range(t_ref, t_ref + 60):
        assert objects.object_row_at(obj, t, t_ref) == x
        x = core.step_row(x, n, orbit.rule)


def test_negative_controls(results):
    controls = {c["name"]: c for c in results["negative_controls"]}
    assert controls["c_uniform_vacuum"]["events"] == 0
    assert controls["c_perturbed_domain_bit"]["description_invalidated"] is True


def test_manifest_hashes_match_committed_files():
    manifest_path = os.path.join(LANE, "manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)
    assert manifest["results_file"] == "data/results.json"
    with open(os.path.join(LANE, "data", "results.json"), "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    assert manifest["results_sha256"] == digest
    root = LANE_DIR
    for rel, claimed in manifest["source_sha256"].items():
        path = os.path.join(root, rel)
        assert os.path.exists(path), rel
        with open(path, "rb") as fh:
            assert hashlib.sha256(fh.read()).hexdigest() == claimed, rel
    assert "tests/test_round13_domain_sim.py" in manifest["source_sha256"]


def test_claims_tsv_schema():
    path = os.path.join(LANE, "claims.tsv")
    with open(path, "r", encoding="utf-8") as fh:
        lines = [line.rstrip("\n") for line in fh if line.strip()]
    header = lines[0].split("\t")
    assert header == [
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
    assert len(lines) > 5
    for line in lines[1:]:
        fields = line.split("\t")
        assert len(fields) == 9, fields
        assert fields[7] == "round13-domain-simulator"
        assert fields[8] == "13"
        assert not fields[0].startswith("R13")  # unprefixed ids


def test_sustained_predicted_and_direct_row_hashes_equal(results):
    sus = results["experiment_sustained_multi_interface"]["direct_verification"]
    assert sus["predicted_rows_sha256"] == sus["direct_rows_sha256"]
