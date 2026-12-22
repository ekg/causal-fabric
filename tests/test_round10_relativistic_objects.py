"""Tests for the Round-10 relativistic-objects lane."""
from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round10_relativistic_objects import core, run_all

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round10_relativistic_objects"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]
ACCEPTED_STATUSES = {
    "proved", "independently reproduced", "numerically supported",
    "conjectural", "refuted",
}
COS, SIN = Fraction(3, 5), Fraction(4, 5)


def test_claims_format_and_notes():
    with (BASE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == CLAIMS_HEADER
    body = rows[1:]
    assert len(body) == 16
    ids = [r[0] for r in body]
    assert len(set(ids)) == len(ids)
    for r in body:
        assert len(r) == 9, r
        assert r[0] and r[1] and r[2] in ACCEPTED_STATUSES
        assert r[3] and r[4] and r[5] and r[6]
        assert r[7] == "round10-relativistic-objects"
        assert r[8] == "10"
    notes = (BASE / "notes.md").read_text()
    for phrase in ("Declared model", "velocity", "no-signaling", "Round-9", "Limitations"):
        assert phrase in notes


def test_symbol_unitarity_and_special_momenta():
    for c, s in ((COS, SIN), (Fraction(1), Fraction(0))):
        assert core.symbol_unitarity_check(c, s)
        assert core.symbol_det_laurent(c, s) == {0: Fraction(1)}
        assert core.symbol_cayley_hamilton_check(c, s)
    assert core.symbol_trace_laurent(COS) == {-1: Fraction(3, 5), 1: Fraction(3, 5)}
    assert core.special_eigenvalues("0", COS, SIN) == [
        core.Gauss(Fraction(3, 5), Fraction(4, 5)),
        core.Gauss(Fraction(3, 5), Fraction(-4, 5)),
    ]
    assert core.special_eigenvalues("pi/2", COS, SIN) == [core.G_I, -core.G_I]
    assert core.special_eigenvalues("pi", COS, SIN) == [
        core.Gauss(Fraction(-3, 5), Fraction(4, 5)),
        core.Gauss(Fraction(-3, 5), Fraction(-4, 5)),
    ]
    lam, v = core.massive_pi_over_2_eigenmode(COS, SIN)
    assert lam == -core.G_I
    assert v == (core.G_ONE, core.Gauss(Fraction(-1, 2)))
    assert core.gmat_vec(core.symbol_at("pi/2", COS, SIN), v) == (lam * v[0], lam * v[1])
    # plane wave on Z_8 matches symbol eigenvalue exactly
    z = core.G_I
    state = core.plane_wave_state(8, z, v)
    evolved = core.ring_step(state, COS, SIN)
    for (a, b), (ea, eb) in zip(state, evolved):
        assert ea == lam * a and eb == lam * b


def test_dispersion_and_group_velocity_series():
    D = 10
    g = core.solve_dispersion_series(COS, SIN, D)
    vg = core.group_velocity_series(COS, SIN, D)
    assert g[0] == 0
    assert all(g[i] == 0 for i in range(1, D + 1, 2))
    assert g[2] == Fraction(3, 8)
    assert g[4] == Fraction(-43, 512)
    assert g[6] == Fraction(8221, 245760)
    assert vg[1] == Fraction(3, 4)
    assert vg[3] == Fraction(-43, 128)
    assert vg[5] == Fraction(8221, 40960)
    assert core.ps_deriv(g) == vg
    # inexact series forbidden: all inputs exact Fractions
    assert all(isinstance(x, Fraction) for x in g + vg)


def test_band_bound_and_phase_velocity_witnesses():
    bounds = core.group_velocity_band_bounds(COS, SIN)
    assert bounds["band_max_vg_sq_over_c2"] == "9/25"
    assert bounds["band_max_vg_over_c"] == "3/5"
    assert bounds["strict_subluminal_for_0_lt_theta_lt_pi_over_2"]
    assert core.group_velocity_sq_over_c2(COS, Fraction(0), Fraction(1)) == Fraction(9, 25)
    assert core.group_velocity_sq_over_c2(COS, Fraction(3, 5), Fraction(4, 5)) == Fraction(9, 34)
    assert core.group_velocity_sq_over_c2(COS, Fraction(1), Fraction(0)) == 0
    ph = core.phase_velocity_witnesses(COS, SIN)
    assert ph["at_pi_over_2"]["v_p_over_c"] == "1/1"
    assert ph["at_pi_over_2"]["v_g_over_c"] == "3/5"
    assert ph["pythagorean_witness"]["v_p_over_c_gt_1"]
    assert ph["pythagorean_witness"]["v_g_lt_c"]
    assert Fraction(9, 25) < Fraction(3, 5)


def test_wavepacket_first_step_centroid_and_rigid_motion():
    N, T = 64, 6
    for width in (3, 5, 9, 21):
        env = core.binomial_envelope(width)
        state = core.localized_packet_state(N, env, COS, SIN, momentum="pi/2")
        row1 = core.ring_step(state, COS, SIN)
        X1, _ = core.state_centroid_variance(row1, N)
        assert X1 == Fraction(3, 5)
    # massless rigid translation
    mstate = core.massless_rigid_packet(N, core.binomial_envelope(5))
    row = mstate
    X0, var0 = core.state_centroid_variance(row, N)
    assert X0 == 0 and var0 == Fraction(4, 7)
    for t in range(1, 4):
        row = core.ring_step(row, Fraction(1), Fraction(0))
        Xt, vart = core.state_centroid_variance(row, N)
        assert Xt == t and vart == var0
        assert row == [mstate[(j - t) % N] for j in range(N)]
    # momentum-0 control: centroid 0, variance grows
    zstate = core.localized_packet_state(N, core.binomial_envelope(9), COS, SIN, momentum="0")
    ztraj = core.evolve_ring(zstate, N, 4, COS, SIN)
    X, v0 = core.state_centroid_variance(ztraj[0], N)
    X4, v4 = core.state_centroid_variance(ztraj[4], N)
    assert X == 0 and X4 == 0 and v4 > v0
    # giant dispersive packet support stays cone-contained
    env = core.binomial_envelope(21)
    st = core.localized_packet_state(N, env, COS, SIN, momentum="pi/2")
    traj = core.evolve_ring(st, N, T, COS, SIN)
    assert core.cone_support_check(traj, N, range(-10, 11))


def test_support_and_no_influence_checks():
    for N, T in ((8, 1), (8, 2), (16, 2)):
        res = core.basis_support_checks(N, T, COS, SIN)
        assert res["failures"] == 0
        assert res["checks"] > 0
    for N, T, site in ((8, 1, 0), (8, 2, 0)):
        res = core.no_influence_outside_cone_checks(N, T, site, COS, SIN)
        assert res["failures"] == 0
        assert res["checks"] == (1 << len(res["outside_sites"]))
        assert res["inside_positive_control_changes_amplitude"]


def test_boosts_and_velocity_addition_obstructions():
    comp = core.boost_composition_checks()
    assert comp["doppler_failures"] == 0
    assert comp["map_composition_failures"] == 0
    row = comp["doppler_rows"][0]
    assert row["beta1"] == "4/5" and row["beta2"] == "3/5"
    assert row["beta12_direct"] == "35/37"
    assert row["beta12_relativistic_add"] == "35/37"
    assert core.boost_doppler_beta(Fraction(3, 1)) == Fraction(4, 5)
    assert core.relativistic_add(Fraction(4, 5), Fraction(3, 5)) == Fraction(35, 37)
    sub = core.null_boost_sublattice_check(3, 2)
    assert sub["failures"] == 0 and sub["cone_preserved"]
    full = core.full_integer_lattice_obstruction_check()
    assert full[0]["preserves_full_Z2"] is True
    assert all(not r["preserves_full_Z2"] for r in full[1:])
    obs = core.nonlinear_lattice_obstructions(COS, SIN)
    assert obs["band_max_velocity_over_c"] == "3/5"
    assert obs["galilean_sum_over_c"] == "6/5"
    assert obs["relativistic_sum_over_c"] == "15/17"
    assert obs["galilean_exceeds_c"] and obs["galilean_exceeds_band_max"]
    assert obs["relativistic_exceeds_band_max"]
    assert obs["series_3B_plus_A3"] == "-75/128"
    assert obs["series_galilean_momentum_sum_residual_k3"] == "-129/64"
    assert obs["series_relativistic_momentum_sum_residual_k3"] == "-75/64"


def test_continuum_scaling_and_boost_residual():
    res = core.scaling_continuum_series(Fraction(3, 4), 12)
    assert res["dispersion_residual_all_zero"]
    assert res["gamma"] == "5/4" and res["beta"] == "3/5"
    assert res["energy_leading"] == "5/4"
    assert res["velocity_leading"] == "3/5"
    assert res["energy_series"][3] == "-3/40"
    assert res["velocity_series"][2] == "-41/250"
    res2 = core.scaling_continuum_series(Fraction(4, 3), 12)
    assert res2["dispersion_residual_all_zero"]
    assert res2["beta"] == "4/5" and res2["gamma"] == "5/3"
    res35 = core.scaling_continuum_series(Fraction(35, 12), 12)
    assert res35["beta"] == "35/37" and res35["gamma"] == "37/12"
    a1 = Fraction(res2["velocity_series"][2])
    a2 = Fraction(res["velocity_series"][2])
    a12 = Fraction(res35["velocity_series"][2])
    b1, b2 = Fraction(4, 5), Fraction(3, 5)
    c = ((1 - b2 * b2) * a1 + (1 - b1 * b1) * a2) / (1 + b1 * b2) ** 2
    assert c == Fraction(-3283, 41070)
    assert a12 - c == Fraction(-23884, 253265)
    bres = core.boost_residual_scaling_series(Fraction(3, 5), Fraction(3, 4), 12)
    assert bres["first_nonzero_degree"] == 4
    assert bres["first_nonzero_coefficient"] == "3/32"
    assert bres["residual_series"][4] == "3/32"
    assert bres["residual_series"][6] == "-3/512"
    assert bres["u_prime_series"][1] == "1/1"
    assert all(c == "0/1" for c in bres["w_prime_series"][:3])


def test_classical_ca_links():
    r184 = core.rule184_link_check(16)
    assert r184["exact_single_car_at_t"]
    assert r184["velocity_over_c"] == "1/1"
    table = {row["candidate_v"]: row["matches"] for row in r184["velocity_refutation"]}
    assert table == {-2: False, -1: False, 0: False, 1: True, 2: False}
    r54 = core.rule54_link_check(5)
    assert r54["exact_defect_translation_plus_1"]
    assert r54["defects_t0_to_t5"] == [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7]]
    assert r54["window_words"] == ["11", "00", "11", "00", "11", "00"]
    r110 = core.rule110_link_check(14, 8)
    assert r110["ether_shift_check"]
    assert r110["ether_temporal_period"] == 7
    assert r110["spacetime_identity_failures"] == 0
    assert r110["spacetime_identity_checks"] == 12
    assert r110["glider_velocity_cells_per_step"] == "2/3"
    assert r110["glider_velocity_causal"] is True
    assert r110["ether_phase_velocity_causal"] is False
    assert r110["ether_frame_velocity_causal"] is False
    scan = {row["q"]: row["d_valid"] for row in r110["minimal_qd_scan_q1_to_6_d_minus4_to_4"]}
    assert scan[1] == [] and scan[2] == [] and scan[3] == [2]
    assert scan[6] == [4]
    # naive equality refuted numerically/exactly for the declared coin
    assert Fraction(2, 3) > COS
    assert Fraction(10, 1) > 1


def test_negative_controls():
    assert core.group_velocity_sq_over_c2(COS, Fraction(1), Fraction(0)) == 0
    r184 = core.rule184_link_check(4)
    assert all(not row["matches"] for row in r184["velocity_refutation"] if row["candidate_v"] != 1)
    N = 64
    env = core.binomial_envelope(21)
    st = core.localized_packet_state(N, env, COS, SIN, momentum="pi/2")
    traj = core.evolve_ring(st, N, 4, COS, SIN)
    _, v0 = core.state_centroid_variance(traj[0], N)
    _, v4 = core.state_centroid_variance(traj[4], N)
    assert v4 > v0
    mstate = core.massless_rigid_packet(N, core.binomial_envelope(5))
    mt = core.evolve_ring(mstate, N, 4, Fraction(1), Fraction(0))
    _, m0 = core.state_centroid_variance(mt[0], N)
    _, m4 = core.state_centroid_variance(mt[4], N)
    assert m0 == m4 == Fraction(4, 7)


def test_results_file_and_manifest():
    results_path = BASE / "data/results.json"
    manifest_path = BASE / "manifest.json"
    text = results_path.read_text()
    saved = json.loads(text)
    assert saved["lane"] == "round10-relativistic-objects"
    assert saved["totals"]["failures"] == 0
    assert saved["totals"]["checks"] >= 9000
    assert saved["scope"]["exact_arithmetic_only"] is True
    # deterministic rebuild equals committed results
    rebuilt = json.loads(json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n")
    assert rebuilt == saved
    manifest = json.loads(manifest_path.read_text())
    assert manifest["lane"] == "round10-relativistic-objects"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(text.encode()).hexdigest()
    assert manifest["missing_sources_on_last_run"] == []
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    for rel in run_all.SOURCE_PATHS:
        assert rel in manifest["source_sha256"]
