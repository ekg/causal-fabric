from __future__ import annotations

from fractions import Fraction as Fr
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round10_qca_doubling import core
from experiments.round10_qca_doubling import run_all

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round10_qca_doubling"
RESULTS_PATH = BASE / "data/results.json"
MANIFEST_PATH = BASE / "manifest.json"
ACCEPTED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_model_conventions_and_definitions():
    # exact field Q(i, sqrt2)
    x = core.FieldNum(1, 2, 3, 4)
    assert x * x.inv() == core.F1
    assert core.FSQRT2 * core.FSQRT2 == core.F(2)
    assert core.FI * core.FI == core.F(-1)
    assert core.FieldNum(3, 0, -2, 0).real_sign() == 1  # 3 - 2 sqrt2 > 0
    assert core.FieldNum(2, 0, -2, 0).real_sign() == -1
    mu8 = core.eighth_roots_of_unity()
    assert len(set(mu8)) == 8
    assert all((r ** 8) == core.F1 for r in mu8)
    zeta = core.FieldNum(0, 0, Fr(1, 2), Fr(1, 2))
    assert zeta * zeta == core.FI

    # polynomial layer: cyclotomic and gcd
    assert core.cyclotomic_poly(1) == core.Poly({1: core.F1, 0: core.F(-1)})
    assert core.cyclotomic_poly(2) == core.Poly({1: core.F1, 0: core.F1})
    assert core.cyclotomic_poly(4) == core.Poly({2: core.F1, 0: core.F1})
    z = core.Poly.var()
    assert core.poly_gcd(z * z - core.Poly.one(), z ** 6 - core.Poly.one()).degree() == 2
    # Horner evaluation handles missing exponents
    p = core.Poly({2: core.F1, 0: core.F(-1)})
    assert p.evaluate(core.F1) == core.F0
    assert p.evaluate(core.F(-1)) == core.F0

    # declared Fourier/shift conventions: sin(theta) = (z-z^-1)/(2i)
    zin = core.MPoly.var(("z",), "z")
    zinv = core.MPoly.monomial(("z",), (-1,), core.F1)
    s = (zin - zinv) * core.FieldNum(0, Fr(-1, 2), 0, 0)
    assert s.evaluate_num({"z": core.F1}).is_zero()
    assert s.evaluate_num({"z": core.F(-1)}).is_zero()
    # sin(pi/2) = 1 at z = i
    assert s.evaluate_num({"z": core.FI}) == core.F1

    # declared coin normalisation c^2 + s^2 = 1
    C, c, sn = core.coin_from_t(Fr(1, 2))
    assert c == Fr(3, 5) and sn == Fr(4, 5)
    assert c * c + sn * sn == 1
    H = core.hadamard_coin()
    assert H[0][0] == core.INV_SQRT2
    assert H[1][1] == -core.INV_SQRT2


def test_naive_symbol_identities():
    for d in (1, 2, 3):
        cert = core.naive_torus_zero_certificate(d)
        for key, value in cert.items():
            if key.endswith("_ok"):
                assert value is True, (d, key)
    assert core.naive_torus_zero_certificate(1)["massless_nodes_expected"] == 2
    assert core.naive_torus_zero_certificate(2)["massless_nodes_expected"] == 4
    assert core.naive_torus_zero_certificate(3)["massless_nodes_expected"] == 8

    for d, four_comp in ((1, False), (2, False), (3, False), (3, True)):
        assert core.hermitean_symbol_checks(d, False, four_comp=four_comp)
    for d in (1, 2, 3):
        rec = core.wilson_identity_certificate(d, 1, four_comp=(d == 3))
        assert rec["H_squared_identity_ok"] is True
        assert rec["det_identity_ok"] is True

    assert core.naive_1d_det_factorization_check()["laurent_identity_ok"] is True
    assert core.naive_1d_det_factorization_check()["cyclotomic"]["all_cyclotomic"] is True
    rec2 = core.naive_2d_torus_factorization_check()
    assert rec2["laurent_identity_ok"] and rec2["torus_identity_ok"]
    w1 = core.wilson_1d_factorization_check(1)
    assert w1["m0_factorization_ok"] and w1["m_minus_2r_factorization_ok"]
    assert w1["m0_cyclotomic"]["factors"] == {"1": 2}
    assert w1["m_minus_2r_cyclotomic"]["factors"] == {"2": 2}
    w2 = core.wilson_1d_factorization_check(2)
    assert w2["m0_factorization_ok"] and w2["m_minus_2r_factorization_ok"]
    assert w2["extra_root_abs_sq_minus_1"] == "8"


def test_naive_zero_modes_and_chirality():
    r1 = core.corner_charges(1, False, 0, 0)
    assert r1["distinct_momenta"] == 2
    assert r1["weyl_positive"] == 1 and r1["weyl_negative"] == 1
    assert r1["net_chirality"] == 0
    assert [(n["theta_over_pi"], n["charge_per_weyl"]) for n in r1["nodes"]] == [
        ([0], 1), ([1], -1)
    ]
    r2 = core.corner_charges(2, False, 0, 0)
    assert r2["distinct_momenta"] == 4
    assert r2["weyl_positive"] == 2 and r2["weyl_negative"] == 2
    assert r2["net_chirality"] == 0
    charges2 = {(tuple(n["n"])): n["charge_per_weyl"] for n in r2["nodes"]}
    assert charges2 == {
        (0, 0): 1, (0, 1): -1, (1, 0): -1, (1, 1): 1
    }
    r3w = core.corner_charges(3, False, 0, 0, four_comp=False)
    assert r3w["distinct_momenta"] == 8
    assert r3w["weyl_positive"] == 4 and r3w["weyl_negative"] == 4
    assert r3w["kernel_dimension_total"] == 16
    assert r3w["net_chirality"] == 0
    r3d = core.corner_charges(3, False, 0, 0, four_comp=True)
    assert r3d["distinct_momenta"] == 8
    assert r3d["weyl_positive"] == 8 and r3d["weyl_negative"] == 8
    assert r3d["kernel_dimension_total"] == 32
    assert all(n["weyl_charges"] == [n["charge_per_weyl"], -n["charge_per_weyl"]]
               for n in r3d["nodes"])
    for d, four_comp in ((1, False), (2, False), (3, True)):
        rec = core.corner_charges(d, False, Fr(1, 2), 0, four_comp=four_comp)
        assert rec["distinct_momenta"] == 0
        assert rec["kernel_dimension_total"] == 0


def test_constant_mass_obstruction_and_wilson_counterexample():
    # O1 holds exactly for the declared naive families (net chirality zero).
    for d, four_comp in ((1, False), (2, False), (3, False), (3, True)):
        rec = core.corner_charges(d, False, 0, 0, four_comp=four_comp)
        assert rec["net_chirality"] == 0
        assert rec["weyl_positive"] == rec["weyl_negative"] > 0
        assert rec["distinct_momenta"] == 2 ** d

    # Wilson zero-mode corner criterion m + 2 r K = 0
    for d in (1, 2, 3):
        for r in (Fr(1, 2), Fr(1), Fr(2)):
            for K in range(d + 1):
                m = -2 * r * K
                rec = core.corner_charges(d, True, m, r, four_comp=(d == 3))
                expected = sorted(
                    tuple((bits >> j) & 1 for j in range(d))
                    for bits in range(1 << d)
                    if sum((bits >> j) & 1 for j in range(d)) == K
                )
                assert [tuple(n["n"]) for n in rec["nodes"]] == expected
                if d <= 2:
                    assert rec["net_chirality"] == len(expected) * (-1) ** K
                else:
                    assert rec["net_chirality"] == 0

    # fixed-mass m=0 Wilson d=1,2: single zero mode, net chirality +1
    for d in (1, 2):
        rec = core.corner_charges(d, True, 0, 1)
        assert rec["distinct_momenta"] == 1
        assert rec["net_chirality"] == 1
        assert rec["nodes"][0]["theta_over_pi"] == [0] * d
    # mass-axis balance is still zero for d=1,2,3
    for d in (1, 2, 3):
        summ = core.mass_axis_corner_summary(d, 1, four_comp=(d == 3))
        assert summ["mass_axis_net_chirality"] == 0
        assert summ["mass_axis_weyl_positive"] == summ["mass_axis_weyl_negative"]
        if d == 1:
            assert summ["per_mass"]["0"]["net_chirality"] == 1
            assert summ["per_mass"]["-2"]["net_chirality"] == -1

    # exact 1D Wilson spectral chiral symmetry {sigma_y, H_W} = 0 yet one zero mode
    Hw, vw = core.wilson_dirac_symbol(1, 1)
    sy = core.mp_mat_coerce(core.sigma_y(), vw)
    anti = core.mp_mat_add(core.mp_mat_mul(sy, Hw), core.mp_mat_mul(Hw, sy))
    assert core.mp_mat_eq(anti, core.mp_mat_zero(2, 2, vw))


def test_coined_walk_exact_gap_classification():
    # t = 0: identity coin, 2 gap-closing pairs / 2 momenta
    r0 = core.coined_walk_report(0)
    assert r0["distinct_gap_closing_pairs"] == 2
    assert r0["distinct_gap_closing_momenta"] == 2
    assert {(g["z"], g["lam"]) for g in r0["gap_closings"]} == {("1", "+1"), ("-1", "-1")}
    assert all(g["det_root_multiplicity"] == 2 and g["symbol_kernel_dim"] == 2
               for g in r0["gap_closings"])
    assert r0["gaps"]["+1"]["cyclotomic"]["factors"] == {"1": 2}
    assert r0["gaps"]["-1"]["cyclotomic"]["factors"] == {"2": 2}

    # t = infinity: C = -I, swapped quasienergies
    rinf = core.coined_walk_report(None)
    assert rinf["distinct_gap_closing_pairs"] == 2
    assert {(g["z"], g["lam"]) for g in rinf["gap_closings"]} == {("-1", "+1"), ("1", "-1")}

    # generic rational t: no gap closings and exact positive gap
    for t in (Fr(1, 2), Fr(-1, 2), Fr(1, 3), Fr(2), Fr(-2), Fr(3, 2)):
        rep = core.coined_walk_report(t)
        assert rep["distinct_gap_closing_pairs"] == 0
        assert rep["distinct_gap_closing_momenta"] == 0
        for lam_label in ("+1", "-1"):
            gap = rep["gaps"][lam_label]
            assert gap["factorization_verified"] is True
            assert gap["expected_poly_identity_ok"] is True
            assert gap["charpoly_identity_ok"] is True
            assert all(not r["on_unit_circle"] for r in gap["roots"])
            assert gap["cyclotomic"]["all_cyclotomic"] is False
        assert "arccos(" in rep["band_structure"]["gap_at_quasienergy_0"]
    # t = 1/2 explicit roots and gap 3/5
    rep_half = core.coined_walk_report(Fr(1, 2))
    assert rep_half["c"] == "3/5"
    assert rep_half["gaps"]["+1"]["roots"][0]["root"] == "3"
    assert rep_half["gaps"]["+1"]["roots"][1]["root"] == "1/3"
    assert rep_half["band_structure"]["cos_gap_times_tau"] == "3/5"

    # c = 0 case (theta_c = +-pi/2): flat bands, no gap closings
    rep_flat = core.coined_walk_report(1)
    assert rep_flat["distinct_gap_closing_pairs"] == 0
    assert rep_flat["band_structure"]["gap_at_quasienergy_0"] == "pi/(2 tau) (flat bands)"

    # exact Laurent unitarity and symbolic charpoly identity
    for t in (0, Fr(1, 2), 1, None):
        coin = core.coin_from_t(t)[0]
        assert core.qca_unitarity_laurent_check(coin) is True
    assert core.coined_walk_gap_analysis(Fr(1, 2), core.F1)["charpoly_identity_ok"] is True

    # exact gcd(P_lambda(z), z^N - 1) cyclotomic/root-of-unity checks
    zN = core.Poly({6: core.F1, 0: core.F(-1)})
    P0_plus, _ = (core.qca_gap_laurent(core.qca_symbol_laurent(core.coin_from_t(0)[0]), core.F1)
                  * core.MPoly.var(("z",), "z")).to_uni_poly()
    P0_minus, _ = (core.qca_gap_laurent(core.qca_symbol_laurent(core.coin_from_t(0)[0]), core.F(-1))
                   * core.MPoly.var(("z",), "z")).to_uni_poly()
    assert core.poly_gcd(P0_plus, zN).degree() == 1
    assert core.poly_gcd(P0_minus, zN).degree() == 1
    Pgen_plus, _ = (core.qca_gap_laurent(core.qca_symbol_laurent(core.coin_from_t(Fr(1, 2))[0]), core.F1)
                    * core.MPoly.var(("z",), "z")).to_uni_poly()
    assert core.poly_gcd(Pgen_plus, zN).degree() == 0


def test_split_step_and_hadamard_walks():
    for th in (0, Fr(1, 2), Fr(1, 3), 2, 1):
        rep = core.split_step_identity_check(th)
        assert rep["symbolic_charpoly_identity_ok"] is True
        assert core.qca_unitarity_laurent_check(core.coin_from_t(th)[0]) is True
    rep0 = core.split_step_identity_check(0)
    assert sum(len(v["roots_on_unit_circle"]) for v in rep0["gap_closings"].values()) == 2
    reph = core.split_step_identity_check(Fr(1, 2))
    assert sum(len(v["roots_on_unit_circle"]) for v in reph["gap_closings"].values()) == 0
    rep1 = core.split_step_identity_check(1)
    assert sum(len(v["roots_on_unit_circle"]) for v in rep1["gap_closings"].values()) == 2

    had = core.hadamard_gap_analysis()
    assert had["unitary_ok"] and had["det_minus_one_ok"] and had["trace_ok"]
    assert had["distinct_gap_closing_pairs"] == 4
    assert had["distinct_momenta"] == 2
    assert {(g["z"], g["lam"]) for g in had["gap_closings"]} == {
        ("1", "+1"), ("1", "-1"), ("-1", "+1"), ("-1", "-1")
    }
    assert all(g["kernel_dim"] == 1 for g in had["gap_closings"])
    assert had["coin_eigenvectors"]["H_v_plus_eq_v_plus"] is True
    assert had["coin_eigenvectors"]["H_v_minus_eq_minus_v_minus"] is True
    for lam_label in ("+1", "-1"):
        gap = had["gaps"][lam_label]
        assert gap["gap_identity_ok"] and gap["factorization_verified"]
        assert gap["roots"] == ["1", "-1"]
        assert gap["kernel_dims"] == {"1": 1, "-1": 1}


def test_qca_structure_and_antiperiodicity():
    coins = [
        core.coin_from_t(0)[0],
        core.coin_from_t(Fr(1, 2))[0],
        core.coin_from_t(1)[0],
        core.coin_from_t(None)[0],
        core.hadamard_coin(),
    ]
    for coin in coins:
        assert core.qca_unitarity_laurent_check(coin) is True
        assert core.qca_staggered_antiperiodicity_check(coin) is True
        assert core.qca_staggered_antiperiodicity_check(coin, split_step=True) is True


def test_finite_ring_exact_certificates():
    # 1D Hamiltonian ring nullity vs symbol
    for N in (1, 2, 3, 4, 5, 6):
        rec = core.hamiltonian_ring_nullity_from_symbol_1d(N, 0)
        assert rec["ok"] is True
        assert rec["ring_nullity"] == (4 if N % 2 == 0 else 2)
        rec_mass = core.hamiltonian_ring_nullity_from_symbol_1d(N, 1)
        assert rec_mass["ok"] and rec_mass["ring_nullity"] == 0
        rec_w = core.hamiltonian_ring_nullity_from_symbol_1d(N, 0, 1)
        assert rec_w["ok"] and rec_w["ring_nullity"] == 2
        rec_w2 = core.hamiltonian_ring_nullity_from_symbol_1d(N, -2, 1)
        assert rec_w2["ok"]
        assert rec_w2["ring_nullity"] == (2 if N % 2 == 0 else 0)

    # 2D Hamiltonian ring nullity
    for N, expected in ((2, 8), (3, 2)):
        H = core.finite_ring_hamiltonian_2d(N, 0)
        assert core.num_mat_is_hermitian(H)
        assert len(core.num_mat_nullspace(H)) == expected

    # exact resultant charpoly identity (bounded to N <= 4 in tests)
    for N in (1, 2, 3, 4):
        assert core.finite_ring_hamiltonian_charpoly_identity_1d(N, 0)["identity_ok"]
        assert core.finite_ring_hamiltonian_charpoly_identity_1d(N, 0, 1)["identity_ok"]
        assert core.finite_ring_qca_charpoly_identity(N, core.hadamard_coin())["identity_ok"]
        assert core.finite_ring_qca_charpoly_identity(N, core.coin_from_t(0)[0])["identity_ok"]

    # QCA ring nullities vs symbol
    C0 = core.coin_from_t(0)[0]
    Ch = core.coin_from_t(Fr(1, 2))[0]
    Had = core.hadamard_coin()
    for N in (1, 2, 3, 4):
        r0 = core.qca_ring_nullity_from_symbol(N, C0)
        assert r0["unitary"] and r0["witness_ok"]
        assert r0["lam"]["+1"]["ok"] and r0["lam"]["-1"]["ok"]
        assert r0["lam"]["+1"]["ring_nullity"] == 2
        assert r0["lam"]["-1"]["ring_nullity"] == (2 if N % 2 == 0 else 0)
        rh = core.qca_ring_nullity_from_symbol(N, Ch)
        assert rh["lam"]["+1"]["ring_nullity"] == 0
        assert rh["lam"]["-1"]["ring_nullity"] == 0
        rd = core.qca_ring_nullity_from_symbol(N, Had)
        assert rd["unitary"] and rd["witness_ok"]
        assert rd["lam"]["+1"]["ring_nullity"] == (2 if N % 2 == 0 else 1)
        assert rd["lam"]["-1"]["ring_nullity"] == (2 if N % 2 == 0 else 1)

    # explicit exact witnesses
    w_naive = core.finite_ring_hamiltonian_nullity_1d(4, 0)
    assert w_naive["nullity"] == 4
    assert w_naive["nullspace_basis"][0] == ["1", "0", "0", "0", "1", "0", "0", "0"]
    w_wilson = core.finite_ring_hamiltonian_nullity_1d(4, 0, 1)
    assert w_wilson["nullity"] == 2
    assert w_wilson["nullspace_basis"][0] == ["1", "0", "1", "0", "1", "0", "1", "0"]
    w_had = core.finite_ring_qca_gap_nullity(4, Had)
    assert w_had["unitary"] and w_had["witness_ok_+1"] and w_had["witness_ok_-1"]
    assert w_had["nullity_+1"] == 2 and w_had["nullity_-1"] == 2


def test_counterexamples_refute_universal_claims():
    rec = core.counterexample_records()
    assert rec["translation_qca_t0"]["gap_closing_momenta"] == 2
    assert rec["translation_qca_t0"]["gap_closing_pairs"] == 2
    assert rec["hadamard_walk"]["gap_closing_momenta"] == 2
    assert rec["hadamard_walk"]["gap_closing_pairs"] == 4
    assert rec["coined_walk_t_half"]["gap_closing_momenta"] == 0
    assert rec["coined_walk_t_half"]["gap_closing_pairs"] == 0
    assert rec["wilson_d1_m0"]["distinct_zero_momenta"] == 1
    assert rec["wilson_d1_m0"]["net_chirality_at_fixed_m0"] == 1
    assert rec["wilson_d1_m0"]["spectral_chiral_symmetry_anticommutator_zero_ok"] is True
    assert rec["wilson_d1_m0"]["mass_axis_net_chirality"] == 0
    assert rec["wilson_d2_m0"]["distinct_zero_momenta"] == 1
    assert rec["wilson_d2_m0"]["net_chirality_at_fixed_m0"] == 1


def test_numerically_supported_section_labels():
    num = run_all.check_numerically_supported()
    assert num["status"].startswith("numerically supported only")
    assert num["dispersion_all_ok"] is True
    assert num["ring_hamiltonian_all_ok"] is True
    assert num["ring_qca_all_ok"] is True
    for rec in num["dispersion_checks"]:
        assert rec["ok"] is True
        assert rec["tolerance"] == "1e-40"
    for rec in num["ring_hamiltonian_checks"]:
        assert rec["ok"] is True and rec["tolerance"] == 1e-10


def test_manifest_and_results_contract():
    assert RESULTS_PATH.exists()
    assert MANIFEST_PATH.exists()
    results = json.loads(RESULTS_PATH.read_text())
    manifest = json.loads(MANIFEST_PATH.read_text())
    assert results["lane"] == "round10-qca-doubling"
    assert manifest["lane"] == "round10-qca-doubling"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_qca_doubling.run_all"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    # all exact totals are booleans true or zero failures
    for key, value in results["totals"].items():
        if key.endswith("_failures"):
            assert value == 0, (key, value)
        else:
            assert value is True, (key, value)
    # manifest source hashes match the committed files
    for rel, expected in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == expected, rel
    for rel in run_all.SOURCE_PATHS:
        assert rel in manifest["source_sha256"], rel
    # claims.tsv contract
    import csv

    with (BASE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == [
            "id", "claim", "status", "evidence", "source", "assumptions",
            "strongest_objection", "owner", "round",
        ]
        rows = list(reader)
    assert rows
    for row in rows:
        assert row["status"] in ACCEPTED_STATUSES
        assert row["owner"] == "round10-qca-doubling"
        assert row["round"] == "10"
        assert row["id"].startswith("D")
        assert not row["id"].startswith("R10")
