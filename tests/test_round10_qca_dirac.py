"""Tests for Round-10 lane `qca-dirac` exact QCA -> Dirac/Weyl derivations."""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round10_qca_dirac import core
from experiments.round10_qca_dirac.exact import CyclotomicField, QI

REPO = Path(__file__).resolve().parents[1]
LANE = REPO / "experiments/round10_qca_dirac"


@pytest.fixture(scope="module")
def res():
    return core.run_all()


def test_exact_algebra_sanity():
    for N in (4, 8, 16):
        F = CyclotomicField(N)
        x = F.x
        assert F.mul(F.i, F.i) == F.from_frac(-1)
        assert F.mul(F.conj(x), x) == F.one
        assert F.conj(F.conj(x)) == x
        assert F.pow_x(N) == F.one
    # Gaussian rationals
    assert QI(Fraction(1, 2), Fraction(1, 3)) * QI(Fraction(1, 2), Fraction(1, 3)) == \
        QI(Fraction(1, 4) - Fraction(1, 9), Fraction(1, 3))


def test_symbol_1d_exact(res):
    s = res["symbol_1d"]
    assert s["unitary"] and s["det_one"] and s["u_norm_one"]
    assert s["u_decomposition_exact"] and s["trace_equals_2_u0"] and s["coin_unit_norm"]
    d = res["dispersion_1d"]
    assert d["residual_cos_minus_P_zero"] and d["g_identity_g2S_eq_F"]
    F_terms = {tuple(e): c for e, c in d["Omega_squared_series_y_z"]}
    assert F_terms[(0, 1)] == "1" and F_terms[(1, 0)] == "1"
    assert F_terms[(1, 1)] == "-1/3"
    assert F_terms[(1, 2)] == "-1/45" and F_terms[(2, 1)] == "-1/45"
    assert F_terms[(2, 2)] == "4/945"
    assert F_terms[(1, 3)] == "-2/945" and F_terms[(3, 1)] == "-2/945"
    assert "cos(Omega) = cos(theta) cos(k)" in d["cos_equation"]
    assert d["mass_gap_continuum"] == "2 m c^2"


def test_continuum_series_bound(res):
    c = res["continuum_1d"]
    terms = {(t["pauli"], t["tau"], t["m"], t["p"]): t["coeff"]
             for t in c["H_eff_series_tau_m_p"]}
    assert terms[("x", 0, 1, 0)] == "1"
    assert terms[("z", 0, 0, 1)] == "1"
    assert terms[("y", 1, 1, 1)] == "1"
    assert terms[("x", 2, 1, 2)] == "-1/3"
    assert terms[("z", 2, 2, 1)] == "-1/3"
    assert terms[("x", 4, 1, 4)] == "-1/45"
    assert terms[("z", 4, 4, 1)] == "-1/45"
    assert c["bound_grid_size"] > 0
    for row in c["bound_grid_rows"]:
        # exact rational enclosure must be a valid bracket
        assert Fraction(row["bound_lo"]) <= Fraction(row["bound_hi"])
    num = c["numeric_scaling"]
    assert all(r["ratio"] <= 1.0 for r in num["rows"])
    # dimensionless (tau/hbar)||Delta H|| = a^2 p + O(a^3) at m=c=p=1
    assert all(0.9 < v < 1.2 for v in num["dimensionless_over_a2_samples"])
    # physical ||Delta H|| = O(a): ratio to a approaches 1
    assert abs(num["rows"][-1]["physical_H_norm_diff_over_a"] - 1.0) < 0.01
    assert all(r["err_over_tau2"] < 0.2 for r in num["dispersion_scaling"])
    assert "numerically supported" in num["label"]
    assert "sigma_z" in c["alpha_beta_matrices"]["alpha"]
    assert "sigma_x" in c["alpha_beta_matrices"]["beta"]


def test_finite_rings_exact(res):
    for key, min_checks in (("N=8", 1024), ("N=16", 4096)):
        r = res["finite_ring_1d"][key]
        assert r["unitary"]
        assert r["fourier_failures"] == 0
        assert r["fourier_checks"] == min_checks
        assert r["symbol_quadratic_relation"]
        assert r["field"] == f"Q(zeta_{r['N']})"


def test_weyl_2d(res):
    w = res["weyl_2d"]
    assert w["laurent_checks"]["unitary"] and w["laurent_checks"]["det_one"]
    t = w["finite_torus_N4"]
    assert t["unitary"] and t["fourier_failures"] == 0
    assert t["fourier_checks"] == 3072
    gap = {tuple(g["m"]): g for g in t["gapless_momenta"]}
    assert set(gap) == {(0, 0), (2, 0), (0, 2), (2, 2)}
    assert gap[(0, 0)]["U_equals_+I"] and gap[(0, 2)]["U_equals_-I"]
    assert gap[(2, 0)]["U_equals_-I"] and gap[(2, 2)]["U_equals_+I"]
    assert all(g["det_velocity_jacobian"] == "1" for g in t["gapless_momenta"])
    terms = {(tuple(x["entry"]), x["part"], x["tau"], x["px"], x["py"]): x["coeff"]
             for x in w["continuum_series"]["H_continuum_terms"]}
    # leading px sigma_x, py sigma_y
    assert terms[((0, 1), "re", 0, 1, 0)] == "1"
    assert terms[((0, 1), "im", 0, 0, 1)] == "-1"
    assert terms[((1, 0), "re", 0, 1, 0)] == "1"
    assert terms[((1, 0), "im", 0, 0, 1)] == "1"
    # O(tau) anisotropy sigma_z px py
    assert terms[((0, 0), "re", 1, 1, 1)] == "1"
    assert terms[((1, 1), "re", 1, 1, 1)] == "-1"
    assert "4 Weyl" in w["doubling"]


def test_dirac_3d(res):
    d = res["dirac_3d"]
    assert d["laurent_unitary"]
    t = d["finite_torus_N2"]
    assert t["unitary"] and t["fourier_failures"] == 0
    assert t["fourier_checks"] == 2048
    deg1 = d["continuum_series_Htilde_by_degree"]["1"]
    assert len(deg1) == 16
    lookup = {(r, c, part, label): coeff for r, c, part, label, coeff in deg1}
    # beta = diag(1,1,-1,-1): theta entries
    assert lookup[(0, 0, "re", "theta")] == "1"
    assert lookup[(2, 2, "re", "theta")] == "-1"
    # alpha_1 = tau_x (x) sigma_x: k1 entries at (0,3),(3,0)
    assert lookup[(0, 3, "re", "k1")] == "1"
    assert lookup[(3, 0, "re", "k1")] == "1"
    # alpha_2 = tau_x (x) sigma_y: 0,3 gets -i k2
    assert lookup[(0, 3, "im", "k2")] == "-1"
    # alpha_3 = tau_x (x) sigma_z: 0,2 gets k3
    assert lookup[(0, 2, "re", "k3")] == "1"
    deg2 = d["continuum_series_Htilde_by_degree"]["2"]
    assert len(deg2) > 0
    assert any(label == "k1*k2" and coeff == "1" for _, _, _, label, coeff in deg2)
    assert "coin dimension >= 4" in d["obstruction_dimension"]


def test_mpo(res):
    m = res["mpo"]
    assert m["shift_channel_rank"] == 2
    assert m["shift_channel_rank_dual"] == 2
    assert m["minimal_bond_dimension_symbol"] == 2
    assert m["finite_ring_flattening_ranks"]["N=4"]["cut_ranks"] == [2, 2]
    assert m["finite_ring_flattening_ranks"]["N=8"]["cut_ranks"] == [2, 3, 2]


def test_clifford(res):
    c = res["clifford_gf2"]
    assert c["rational_coin_3_5_4_5"]["is_clifford"] is False
    assert c["rational_coin_3_5_4_5"]["Zc_image_is_pauli"] is False
    assert c["rational_coin_3_5_4_5"]["Zc_image_nonzero_entries"] > 0
    pi4 = c["angle_pi_over_4"]
    assert pi4["unitary"] and pi4["is_clifford"]
    assert pi4["all_generators_map_to_pauli"]
    assert pi4["gf2_linear"] and pi4["symplectic_preserved"]
    assert len(pi4["generator_images"]) == 9
    lc = c["local_coin_criterion"]
    assert lc["rational_coin_identity_holds"]
    assert lc["rational_coin_cos2_sin2"] == ["-7/25", "24/25"]
    assert lc["theta_pi_over_4_identity_holds"] and lc["theta_pi_over_4_CZC_is_minus_Y"]
    assert lc["theta_pi_over_4_cos2_sin2"] == ["0", "1"]
    sh = {x["N"]: x for x in c["shift_affine_ring"]}
    assert sh[4]["affine_over_GF2"] is True
    assert sh[8]["affine_over_GF2"] is False
    assert sh[8]["witness_bad_inputs"]


def test_parity_and_corrections(res):
    p = res["parity_and_corrections"]
    assert p["parity_1d_sigma_x_inversion"]
    assert p["parity_2d_sigma_z_inversion"]
    assert "p_x p_y" in p["anisotropy_2d_note"]
    assert "sigma_y" in p["chirality_note"]
    assert res["checks"]["failures"] == []


def test_determinism(res):
    again = core.run_all()
    assert json.dumps(res, sort_keys=True) == json.dumps(again, sort_keys=True)


def test_manifest_hashes():
    manifest_path = LANE / "manifest.json"
    assert manifest_path.exists(), "run_all.py must be executed to create manifest.json"
    manifest = json.loads(manifest_path.read_text())
    assert manifest["lane"] == "round10-qca-dirac"
    assert manifest["command"] == "python3 -m experiments.round10_qca_dirac.run_all"
    assert manifest["results_file"] == "data/results.json"

    def sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    assert sha(LANE / "data/results.json") == manifest["results_sha256"]
    srcs = manifest["source_sha256"]
    for key in (
        "experiments/round10_qca_dirac/exact.py",
        "experiments/round10_qca_dirac/core.py",
        "experiments/round10_qca_dirac/run_all.py",
        "experiments/round10_qca_dirac/notes.md",
        "experiments/round10_qca_dirac/claims.tsv",
        "tests/test_round10_qca_dirac.py",
    ):
        assert key in srcs, key
        assert sha(REPO / key) == srcs[key], key
