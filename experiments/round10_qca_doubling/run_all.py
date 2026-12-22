"""Round-10 lane W6 qca-doubling: deterministic exact certificate runner.

Run from the repository root:

    python3 -m experiments.round10_qca_doubling.run_all

Writes ``data/results.json`` and ``manifest.json`` (hashes of the committed
source files and of ``data/results.json``).  No floating point enters any
certificate; the ``numerically_supported`` section is clearly separated and
declares its tolerances.
"""

from __future__ import annotations

from fractions import Fraction as Fr
import hashlib
import json
import math
from pathlib import Path

from experiments.round10_qca_doubling import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"

SOURCE_PATHS = (
    "experiments/round10_qca_doubling/__init__.py",
    "experiments/round10_qca_doubling/core.py",
    "experiments/round10_qca_doubling/run_all.py",
    "experiments/round10_qca_doubling/notes.md",
    "experiments/round10_qca_doubling/claims.tsv",
    "tests/test_round10_qca_doubling.py",
)

BOUNDED_CAPS = {
    "ring_sites_N": [1, 2, 3, 4, 5, 6, 7, 8],
    "ring_charpoly_identity_N": [1, 2, 3, 4, 5, 6],
    "ring_2d_N": [2, 3],
    "rational_coin_t": ["0", "1/2", "-1/2", "1/3", "2", "-2", "1", "-1", "3/2", "infinity"],
    "rational_half_angle_t": ["0", "1/2", "1/3", "2", "1"],
    "wilson_r": ["-2", "-1", "-1/2", "1/2", "1", "2"],
    "wilson_m_scan": ["-4", "-3", "-2", "-1", "-1/2", "0", "1/2", "1", "2", "3", "4"],
    "naive_m_scan": ["-2", "-1", "-1/2", "0", "1/2", "1", "2"],
    "cyclotomic_order_cap": 16,
    "gcd_ring_N_cap": 12,
    "numerical_N": 16,
    "numerical_grid_points": 16,
    "mpmath_dps": 50,
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize(obj):
    if isinstance(obj, Fr):
        return str(obj)
    if isinstance(obj, core.FieldNum):
        return obj.to_str()
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, (bool, int, float, str)) or obj is None:
        return obj
    raise TypeError(f"non JSON-native result value: {type(obj)!r}")


# ---------------------------------------------------------------------------
# 1. Exact field arithmetic checks
# ---------------------------------------------------------------------------


def check_field_arithmetic() -> dict:
    checks = []
    samples = [
        core.FieldNum(1, 2, 3, 4),
        core.FieldNum(Fr(1, 2), Fr(-1, 3), Fr(2, 5), Fr(7, 4)),
        core.FieldNum(0, 0, 0, 0),
        core.FieldNum(0, 1, 0, 0),
        core.FieldNum(0, 0, 1, 0),
        core.FieldNum(0, 0, 0, 1),
    ]
    inv_ok = True
    add_mul_ok = True
    for x in samples:
        if x.is_zero():
            continue
        if not (x * x.inv() == core.F1):
            inv_ok = False
        if not (x + x == x * core.F(2)):
            add_mul_ok = False
        if not (x - x).is_zero():
            add_mul_ok = False
    # exact totality: (x*y)/y == x for nonzero y
    div_ok = True
    for x in samples:
        for y in samples:
            if y.is_zero():
                continue
            if not ((x * y) / y == x):
                div_ok = False
    # sqrt2^2 = 2, i^2 = -1, (i*sqrt2)^2 = -2
    sq_ok = (
        core.FSQRT2 * core.FSQRT2 == core.F(2)
        and core.FI * core.FI == core.F(-1)
        and core.FieldNum.isqrt2(1) * core.FieldNum.isqrt2(1) == core.F(-2)
    )
    # exact real signs in Q(sqrt2): 3 - 2 sqrt2 > 0 (since 9 > 8)
    sign_ok = (
        core.FieldNum(3, 0, -2, 0).real_sign() == 1
        and core.FieldNum(2, 0, -2, 0).real_sign() == -1
        and core.FieldNum(-1, 0, 0, 0).real_sign() == -1
        and core.FieldNum(0, 0, 1, 0).real_sign() == 1
    )
    # eighth roots of unity are distinct and multiply part of mu_8
    mu8 = core.eighth_roots_of_unity()
    mu8_ok = len({r for r in mu8}) == 8 and all((r ** 8) == core.F1 for r in mu8)
    return {
        "samples_nonzero": sum(1 for x in samples if not x.is_zero()),
        "inverse_ok": bool(inv_ok),
        "add_mul_identities_ok": bool(add_mul_ok),
        "division_totality_ok": bool(div_ok),
        "quadratic_relators_ok": bool(sq_ok),
        "real_sign_ok": bool(sign_ok),
        "eighth_roots_of_unity_ok": bool(mu8_ok),
    }


# ---------------------------------------------------------------------------
# 2. Symbolic identities and exact torus factorizations
# ---------------------------------------------------------------------------


def check_symbolic_identities() -> dict:
    naive = {}
    for d in (1, 2, 3):
        naive[str(d)] = core.naive_torus_zero_certificate(d)
    wilson = {}
    for d in (1, 2, 3):
        recs = []
        for r in (Fr(1, 2), Fr(1), Fr(2)):
            recs.append(core.wilson_identity_certificate(d, r, four_comp=(d == 3)))
        wilson[str(d)] = recs
    hermitean = {
        "naive_d1": core.hermitean_symbol_checks(1, False),
        "naive_d2": core.hermitean_symbol_checks(2, False),
        "naive_d3_weyl_2comp": core.hermitean_symbol_checks(3, False),
        "naive_d3_dirac_4comp": core.hermitean_symbol_checks(3, False, four_comp=True),
        "wilson_d1_r1": core.hermitean_symbol_checks(1, True, r=1),
        "wilson_d2_r1": core.hermitean_symbol_checks(2, True, r=1),
        "wilson_d3_r1": core.hermitean_symbol_checks(3, True, r=1),
    }
    factorizations = {
        "naive_1d_det": core.naive_1d_det_factorization_check(),
        "naive_2d_det": core.naive_2d_torus_factorization_check(),
        "wilson_1d_r1": core.wilson_1d_factorization_check(1),
        "wilson_1d_r2": core.wilson_1d_factorization_check(2),
        "wilson_1d_r_half": core.wilson_1d_factorization_check(Fr(1, 2)),
    }
    return {
        "naive": naive,
        "wilson": wilson,
        "hermitean": hermitean,
        "factorizations": factorizations,
    }


# ---------------------------------------------------------------------------
# 3. Naive zero-mode lists, degeneracies, chirality
# ---------------------------------------------------------------------------


def check_naive_zero_modes() -> dict:
    massless = {}
    for d in (1, 2):
        rec = core.corner_charges(d, False, 0, 0, four_comp=False)
        massless[str(d)] = rec
    massless_w3 = core.corner_charges(3, False, 0, 0, four_comp=False)
    massless_d3 = core.corner_charges(3, False, 0, 0, four_comp=True)
    massless["3_weyl_2comp"] = massless_w3
    massless["3_dirac_4comp"] = massless_d3
    massive_none = {}
    for d in (1, 2):
        rec = core.corner_charges(d, False, Fr(1, 2), 0, four_comp=False)
        massive_none[str(d)] = {
            "m": "1/2",
            "distinct_momenta": rec["distinct_momenta"],
            "kernel_dimension_total": rec["kernel_dimension_total"],
        }
    rec = core.corner_charges(3, False, Fr(1, 2), 0, four_comp=True)
    massive_none["3_dirac_4comp"] = {
        "m": "1/2",
        "distinct_momenta": rec["distinct_momenta"],
        "kernel_dimension_total": rec["kernel_dimension_total"],
    }
    summary = {}
    for key, rec in (
        ("d1_2comp", massless["1"]),
        ("d2_2comp", massless["2"]),
        ("d3_weyl_2comp", massless_w3),
        ("d3_dirac_4comp", massless_d3),
    ):
        summary[key] = {
            "distinct_momenta": rec["distinct_momenta"],
            "weyl_positive": rec["weyl_positive"],
            "weyl_negative": rec["weyl_negative"],
            "net_chirality": rec["net_chirality"],
            "kernel_dimension_total": rec["kernel_dimension_total"],
        }
    return {
        "massless": massless,
        "massive_generic_no_zero_modes": massive_none,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# 4. Wilson corner classification and mass-axis spectral-flow balance
# ---------------------------------------------------------------------------


def check_wilson_zero_modes() -> dict:
    r_values = [Fr(-2), Fr(-1), Fr(-1, 2), Fr(1, 2), Fr(1), Fr(2)]
    m_values = [Fr(x) for x in (-4, -3, -2, -1, Fr(-1, 2), 0, Fr(1, 2), 1, 2, 3, 4)]
    scan = []
    failures = []
    for d in (1, 2, 3):
        for r in r_values:
            for m in m_values:
                rec = core.corner_charges(d, True, m, r, four_comp=(d == 3))
                # expected corners: n in {0,1}^d with m + 2 r |n| = 0
                expected = [
                    tuple((bits >> j) & 1 for j in range(d))
                    for bits in range(1 << d)
                    if m + 2 * r * sum((bits >> j) & 1 for j in range(d)) == 0
                ]
                got = [tuple(rec_n["n"]) for rec_n in rec["nodes"]]
                if sorted(expected) != sorted(got):
                    failures.append({"d": d, "r": str(r), "m": str(m),
                                     "expected": expected, "got": got})
                if expected:
                    scan.append({
                        "d": d, "r": str(r), "m": str(m),
                        "distinct_momenta": rec["distinct_momenta"],
                        "net_chirality": rec["net_chirality"],
                        "weyl_positive": rec["weyl_positive"],
                        "weyl_negative": rec["weyl_negative"],
                    })
    mass_axis = {}
    for d in (1, 2, 3):
        for r in (Fr(1, 2), Fr(1), Fr(2)):
            mass_axis[f"d{d}_r{r}"] = core.mass_axis_corner_summary(
                d, r, four_comp=(d == 3)
            )
    fixed_mass_counterexamples = {
        "d1_r1_m0": core.corner_charges(1, True, 0, 1),
        "d2_r1_m0": core.corner_charges(2, True, 0, 1),
        "d3_r1_m0": core.corner_charges(3, True, 0, 1, four_comp=True),
    }
    return {
        "scan_cases": len(r_values) * len(m_values) * 3,
        "scan_nonempty_zero_mode_cases": len(scan),
        "scan_failures": failures,
        "mass_axis": mass_axis,
        "fixed_mass_records": fixed_mass_counterexamples,
    }


# ---------------------------------------------------------------------------
# 5. Coined-walk QCA family
# ---------------------------------------------------------------------------


def check_qca_coined_family() -> dict:
    t_values = [Fr(0), Fr(1, 2), Fr(-1, 2), Fr(1, 3), Fr(2), Fr(-2),
                Fr(1), Fr(-1), Fr(3, 2), None]
    reports = []
    unitarity_all = True
    factorization_all = True
    charpoly_all = True
    expected_counts = []
    for t in t_values:
        C, c, s = core.coin_from_t(t)
        unit = core.qca_unitarity_laurent_check(C)
        rep = core.coined_walk_report(t)
        rep["unitary_laurent"] = bool(unit)
        unitarity_all = unitarity_all and unit
        for lam_label in ("+1", "-1"):
            ana = rep["gaps"][lam_label]
            factorization_all = factorization_all and ana["factorization_verified"] \
                and ana["expected_poly_identity_ok"] \
                and ana["charpoly_identity_ok"]
            charpoly_all = charpoly_all and ana["charpoly_identity_ok"]
        # expected gap-closing content from exact c = cos(theta_c)
        if t is None:
            exp_pairs = 2
            exp_mom = 2
        else:
            tt = Fr(t)
            if tt == 0:
                exp_pairs = 2
                exp_mom = 2
            elif c == 0:
                exp_pairs = 0
                exp_mom = 0
            else:
                exp_pairs = 0
                exp_mom = 0
        expected_counts.append({
            "t": "infinity" if t is None else str(Fr(t)),
            "expected_pairs": exp_pairs,
            "expected_momenta": exp_mom,
            "got_pairs": rep["distinct_gap_closing_pairs"],
            "got_momenta": rep["distinct_gap_closing_momenta"],
            "ok": bool(rep["distinct_gap_closing_pairs"] == exp_pairs
                       and rep["distinct_gap_closing_momenta"] == exp_mom),
        })
        reports.append(rep)

    # exact gcd(P_lam(z), z^N - 1) cyclotomic / root-of-unity check
    gcd_checks = []
    us = (core.coin_from_t(0)[0], core.coin_from_t(Fr(1, 2))[0],
          core.coin_from_t(1)[0], core.hadamard_coin())
    gcd_all_ok = True
    for ci, coin in enumerate(us):
        label = ("C(0)", "C(1/2)", "C(1)", "Hadamard")[ci]
        for N in range(1, 13):
            for lam_label, lam in (("+1", core.F1), ("-1", core.F(-1))):
                gap_mp = core.qca_gap_laurent(core.qca_symbol_laurent(coin), lam)
                P_mp = gap_mp * core.MPoly.var(("z",), "z")
                P, _ = P_mp.to_uni_poly()
                zN = core.Poly({N: core.F1, 0: core.F(-1)})
                g = core.poly_gcd(P, zN)
                expected = 1
                if label == "C(0)":
                    # lam=+1: root z=1; lam=-1: root z=-1 (only if N even)
                    expected = 1 if (lam == core.F1 or N % 2 == 0) else 0
                elif label == "Hadamard":
                    expected = 2 if N % 2 == 0 else 1
                else:
                    expected = 0
                ok = (g.degree() == expected)
                gcd_all_ok = gcd_all_ok and ok
                if not ok or N in (1, 2, 6):
                    gcd_checks.append({
                        "coin": label, "N": N, "lam": lam_label,
                        "gcd_degree": g.degree(), "expected_gcd_degree": expected,
                        "ok": bool(ok), "gcd": g.to_str("z"),
                    })
    return {
        "t_reports": reports,
        "unitarity_all_ok": bool(unitarity_all),
        "factorization_and_gap_identity_all_ok": bool(factorization_all),
        "charpoly_identity_all_ok": bool(charpoly_all),
        "expected_count_checks": expected_counts,
        "expected_count_all_ok": bool(all(x["ok"] for x in expected_counts)),
        "gcd_cyclotomic_checks_all_ok": bool(gcd_all_ok),
        "gcd_checks_selected": gcd_checks,
    }


# ---------------------------------------------------------------------------
# 6. Split-step QCA family
# ---------------------------------------------------------------------------


def check_qca_split_step_family() -> dict:
    t_half_values = [Fr(0), Fr(1, 2), Fr(1, 3), Fr(2), Fr(1)]
    reports = []
    all_ok = True
    for th in t_half_values:
        rep = core.split_step_identity_check(th)
        rep["unitary_laurent"] = bool(
            core.qca_unitarity_laurent_check(core.coin_from_t(th)[0])
        )
        # expected gap closings for the corresponding full coin angle:
        # cos(theta_c) = c_h^2 - s_h^2 is +-1 only when theta_c in {0, pi}
        # (th = 0 or th = 1 in the declared rational half-angle grid), else
        # |cos(theta_c)| < 1 and there are no gap closings.
        C_h, c_h, s_h = core.coin_from_t(th)
        c_full = c_h * c_h - s_h * s_h
        exp_pairs = 2 if abs(c_full) == 1 else 0
        got_pairs = sum(len(v["roots_on_unit_circle"])
                        for v in rep["gap_closings"].values())
        rep["expected_gap_closing_pairs"] = exp_pairs
        rep["got_gap_closing_pairs"] = got_pairs
        rep["count_ok"] = bool(
            exp_pairs == got_pairs
            and rep["symbolic_charpoly_identity_ok"]
            and rep["unitary_laurent"]
        )
        all_ok = all_ok and rep["count_ok"]
        reports.append(rep)
    return {"reports": reports, "all_ok": bool(all_ok)}


# ---------------------------------------------------------------------------
# 7. Hadamard walk
# ---------------------------------------------------------------------------


def check_qca_hadamard() -> dict:
    rec = core.hadamard_gap_analysis()
    # compare also the split-step interpretation: Hadamard has 4 gap-closing pairs
    rec["expected_gap_closing_pairs"] = 4
    rec["expected_distinct_momenta"] = 2
    rec["count_ok"] = bool(
        rec["distinct_gap_closing_pairs"] == 4 and rec["distinct_momenta"] == 2
    )
    # cyclotomic content of the cleared gap polynomials
    z = core.MPoly.var(("z",), "z")
    U = core.qca_symbol_laurent(core.hadamard_coin())
    cyclo = {}
    for label, lam in (("+1", core.F1), ("-1", core.F(-1))):
        P_mp = core.qca_gap_laurent(U, lam) * z
        P, _ = P_mp.to_uni_poly()
        cyclo[label] = core.cyclotomic_factorization(P)
    rec["cyclotomic"] = cyclo
    return rec


# ---------------------------------------------------------------------------
# 8. Finite-ring exact certificates: Hamiltonians
# ---------------------------------------------------------------------------


def check_finite_ring_hamiltonians() -> dict:
    # 1D ring nullity vs symbol for N = 1..8
    nullity_checks = []
    nullity_all_ok = True
    cases_1d = []
    for m in (Fr(0), Fr(1), Fr(-1), Fr(1, 2)):
        cases_1d.append((f"naive_m{m}", m, None))
    for r in (Fr(1), Fr(1, 2)):
        for m in (Fr(0), -2 * r, Fr(1)):
            cases_1d.append((f"wilson_r{r}_m{m}", m, r))
    for N in range(1, 9):
        for label, m, wr in cases_1d:
            rec = core.hamiltonian_ring_nullity_from_symbol_1d(N, m, wr)
            nullity_all_ok = nullity_all_ok and rec["ok"]
            nullity_checks.append({
                "N": N, "case": label,
                "ring_nullity": rec["ring_nullity"],
                "symbol_predicted_nullity": rec["symbol_predicted_nullity"],
                "ok": rec["ok"],
            })
    # 2D ring nullity for N = 2, 3
    ring_2d = []
    ring_2d_ok = True
    for N in (2, 3):
        for label, m, wr in (("naive_m0", Fr(0), None), ("naive_m1", Fr(1), None),
                             ("wilson_r1_m0", Fr(0), Fr(1))):
            H = core.finite_ring_hamiltonian_2d(N, m, wr)
            basis = core.num_mat_nullspace(H)
            # expected: symbol zero corners z_j^2 = 1 within the N-th roots
            corners_on_ring = 2 if N % 2 == 0 else 1
            if wr is None:
                expected = 2 * (corners_on_ring ** 2) if m == 0 else 0
            else:
                expected = 2 if m == 0 else 0
            ok = (len(basis) == expected and core.num_mat_is_hermitian(H))
            ring_2d_ok = ring_2d_ok and ok
            ring_2d.append({
                "N": N, "case": label, "matrix_dim": len(H),
                "nullity": len(basis), "expected_nullity": expected,
                "hermitian": core.num_mat_is_hermitian(H), "ok": bool(ok),
            })
    # charpoly resultant identity for selected (N, case)
    charpoly_checks = []
    charpoly_all_ok = True
    for N in (1, 2, 3, 4, 5, 6):
        for label, m, wr in (("naive_m0", Fr(0), None),
                             ("naive_m_half", Fr(1, 2), None),
                             ("wilson_r1_m0", Fr(0), Fr(1)),
                             ("wilson_r1_m_minus2", Fr(-2), Fr(1))):
            rec = core.finite_ring_hamiltonian_charpoly_identity_1d(N, m, wr)
            charpoly_all_ok = charpoly_all_ok and rec["identity_ok"]
            charpoly_checks.append({
                "N": N, "case": label, "identity_ok": rec["identity_ok"],
            })
    # explicit nullspace witnesses
    witnesses = {}
    for label, N, m, wr in (
        ("naive_N4_m0", 4, Fr(0), None),
        ("naive_N3_m0", 3, Fr(0), None),
        ("naive_N6_m0", 6, Fr(0), None),
        ("wilson_r1_N4_m0", 4, Fr(0), Fr(1)),
        ("wilson_r1_N4_m_minus2", 4, Fr(-2), Fr(1)),
    ):
        witnesses[label] = core.finite_ring_hamiltonian_nullity_1d(N, m, wr)
    return {
        "nullity_1d_checks": len(nullity_checks),
        "nullity_1d_all_ok": bool(nullity_all_ok),
        "nullity_1d_selected": [r for r in nullity_checks
                                if r["N"] in (1, 2, 3, 4)][:16],
        "ring_2d_checks": len(ring_2d),
        "ring_2d_all_ok": bool(ring_2d_ok),
        "ring_2d": ring_2d,
        "charpoly_resultant_checks": len(charpoly_checks),
        "charpoly_resultant_all_ok": bool(charpoly_all_ok),
        "charpoly_resultant_samples": [r for r in charpoly_checks
                                       if r["case"] in ("naive_m0", "wilson_r1_m0")][:12],
        "explicit_witnesses": witnesses,
    }


# ---------------------------------------------------------------------------
# 9. Finite-ring exact certificates: QCA
# ---------------------------------------------------------------------------


def check_finite_ring_qca() -> dict:
    coins = [
        ("C(0)", core.coin_from_t(0)[0]),
        ("C(1/2)", core.coin_from_t(Fr(1, 2))[0]),
        ("C(-1/3)", core.coin_from_t(Fr(-1, 3))[0]),
        ("C(2)", core.coin_from_t(2)[0]),
        ("C(1)", core.coin_from_t(1)[0]),
        ("C(-1)", core.coin_from_t(-1)[0]),
        ("C(pi)", core.coin_from_t(None)[0]),
        ("Hadamard", core.hadamard_coin()),
    ]
    checks = []
    all_ok = True
    for label, coin in coins:
        for N in range(1, 9):
            rec = core.qca_ring_nullity_from_symbol(N, coin)
            ok = (rec["unitary"] and rec["witness_ok"]
                  and rec["lam"]["+1"]["ok"] and rec["lam"]["-1"]["ok"])
            all_ok = all_ok and ok
            checks.append({
                "coin": label, "N": N,
                "ring_nullity_+1": rec["lam"]["+1"]["ring_nullity"],
                "predicted_nullity_+1": rec["lam"]["+1"]["symbol_predicted_nullity"],
                "ring_nullity_-1": rec["lam"]["-1"]["ring_nullity"],
                "predicted_nullity_-1": rec["lam"]["-1"]["symbol_predicted_nullity"],
                "unitary": rec["unitary"], "witness_ok": rec["witness_ok"],
                "ok": bool(ok),
            })
    charpoly_checks = []
    charpoly_all_ok = True
    selected_coins = (("C(0)", coins[0][1]),
                      ("C(1/2)", coins[1][1]),
                      ("Hadamard", coins[7][1]))
    for label, coin in selected_coins:
        for N in (1, 2, 3, 4, 5, 6):
            rec = core.finite_ring_qca_charpoly_identity(N, coin)
            charpoly_all_ok = charpoly_all_ok and rec["identity_ok"]
            charpoly_checks.append({
                "coin": label, "N": N, "identity_ok": rec["identity_ok"],
            })
    witnesses = {}
    for label, N, coin in (
        ("C(0)_N4", 4, coins[0][1]),
        ("C(1/2)_N4", 4, coins[1][1]),
        ("Hadamard_N4", 4, coins[7][1]),
        ("Hadamard_N3", 3, coins[7][1]),
        ("C(0)_N2", 2, coins[0][1]),
    ):
        witnesses[label] = core.finite_ring_qca_gap_nullity(N, coin)
    return {
        "ring_checks": len(checks),
        "ring_all_ok": bool(all_ok),
        "ring_selected": [r for r in checks if r["N"] in (1, 2, 3, 4)],
        "charpoly_resultant_checks": len(charpoly_checks),
        "charpoly_resultant_all_ok": bool(charpoly_all_ok),
        "charpoly_resultant_all_selected": charpoly_checks,
        "explicit_witnesses": witnesses,
    }


# ---------------------------------------------------------------------------
# 10. Counterexamples to naive universal claims
# ---------------------------------------------------------------------------


def check_counterexamples() -> dict:
    return core.counterexample_records()


def check_qca_structure_identities() -> dict:
    coins = [
        ("C(0)", core.coin_from_t(0)[0]),
        ("C(1/2)", core.coin_from_t(Fr(1, 2))[0]),
        ("C(1)", core.coin_from_t(1)[0]),
        ("C(-2)", core.coin_from_t(-2)[0]),
        ("C(pi)", core.coin_from_t(None)[0]),
        ("Hadamard", core.hadamard_coin()),
    ]
    anti_coined = {}
    anti_split = {}
    unitarity_coined = {}
    unitarity_split = {}
    for label, coin in coins:
        anti_coined[label] = core.qca_staggered_antiperiodicity_check(coin)
        anti_split[label] = core.qca_staggered_antiperiodicity_check(
            coin, split_step=True
        )
        unitarity_coined[label] = core.qca_unitarity_laurent_check(coin)
        # split-step with the same parameter is a different symbol but still unitary
        U2 = core.qca_split_step_symbol_laurent(coin)
        U2_dag = core.mp_mat_torus_dagger(U2, ("z",))
        unitarity_split[label] = bool(
            core.mp_mat_eq(core.mp_mat_mul(U2_dag, U2), core.mp_mat_eye(2, ("z",)))
        )
    return {
        "staggered_antiperiodicity_coined": anti_coined,
        "staggered_antiperiodicity_split": anti_split,
        "unitarity_coined": unitarity_coined,
        "unitarity_split": unitarity_split,
        "all_ok": bool(
            all(anti_coined.values()) and all(anti_split.values())
            and all(unitarity_coined.values()) and all(unitarity_split.values())
        ),
        "declared_identity": (
            "U(theta + pi) = -U(theta) for every momentum-independent 1-step "
            "coin (coined and symmetric split-step); hence gap closings pair "
            "(theta, lambda) <-> (theta + pi, -lambda)."
        ),
    }


# ---------------------------------------------------------------------------
# 11. Numerically supported (not certificate) cross-checks
# ---------------------------------------------------------------------------


def _fieldnum_to_complex(x: core.FieldNum) -> complex:
    return complex(float(x.a), float(x.b)) + complex(float(x.c), float(x.d)) * complex(
        math.sqrt(2.0), 0.0
    )


def _mat_to_numpy(M):
    import numpy as np
    return np.array([[_fieldnum_to_complex(x) for x in row] for row in M], dtype=complex)


def check_numerically_supported() -> dict:
    import mpmath as mp
    import numpy as np

    mp.mp.dps = int(BOUNDED_CAPS["mpmath_dps"])
    tol_mp = mp.mpf("1e-40")
    tol_np = 1e-10
    grid = int(BOUNDED_CAPS["numerical_grid_points"])
    N_num = int(BOUNDED_CAPS["numerical_N"])

    def coin_mp(coin):
        return mp.matrix([[_mp_val(x) for x in row] for row in coin])

    def _mp_val(x: core.FieldNum):
        # evaluate exact FieldNum in mpmath
        val = mp.mpf(x.a.numerator) / mp.mpf(x.a.denominator)
        val += 1j * mp.mpf(x.b.numerator) / mp.mpf(x.b.denominator)
        sq2 = mp.sqrt(2)
        val += sq2 * mp.mpf(x.c.numerator) / mp.mpf(x.c.denominator)
        val += 1j * sq2 * mp.mpf(x.d.numerator) / mp.mpf(x.d.denominator)
        return val

    # (a) coined walk dispersion cos(omega tau) = c cos(theta)
    dispersion = []
    dispersion_all_ok = True
    for t in (Fr(1, 2), Fr(-1, 3), Fr(0), Fr(1)):
        C_coin, c, s = core.coin_from_t(t)
        Cm = coin_mp(C_coin)
        cm = mp.mpf(c.numerator) / c.denominator
        max_err = mp.mpf(0)
        max_unit = mp.mpf(0)
        for j in range(grid):
            theta = 2 * mp.pi * j / grid
            S = mp.matrix([[mp.e ** (1j * theta), 0],
                           [0, mp.e ** (-1j * theta)]])
            U = S * Cm
            I2 = mp.eye(2)
            unit_res = U.H * U - I2
            for r in range(2):
                for q in range(2):
                    max_unit = max(max_unit, abs(unit_res[r, q]))
            evals, _ = mp.eig(U)
            for ev in evals:
                err = abs(mp.re(ev) - cm * mp.cos(theta))
                max_err = max(max_err, err)
        ok = (max_err < tol_mp and max_unit < tol_mp)
        dispersion_all_ok = dispersion_all_ok and ok
        dispersion.append({
            "t": str(t),
            "declared_cos_theta_c": str(c),
            "max_abs_cos_dispersion_error": mp.nstr(max_err, 8),
            "max_abs_unitarity_error": mp.nstr(max_unit, 8),
            "tolerance": "1e-40",
            "ok": bool(ok),
        })

    # (b) exact gap values arccos(|c|)/tau for declared rational coins
    gap_values = []
    for t in (Fr(1, 2), Fr(1, 3), Fr(2)):
        C_coin, c, s = core.coin_from_t(t)
        cm = mp.mpf(abs(c.numerator)) / c.denominator
        gap = mp.acos(cm)
        gap_values.append({
            "t": str(t),
            "abs_cos_theta_c": str(abs(c)),
            "gap_times_tau_decimal_50dps": mp.nstr(gap, 30),
            "declared_tolerance": "1e-40",
        })

    # (c) finite-ring 1D Hamiltonian spectra vs symbol values (N=16)
    ring_ham = []
    ring_ham_all_ok = True
    for label, m, wr in (("naive_m0", Fr(0), None), ("naive_m_half", Fr(1, 2), None),
                         ("wilson_r1_m0", Fr(0), Fr(1))):
        H_exact = core.finite_ring_hamiltonian_1d(N_num, m, wr)
        H_np = _mat_to_numpy(H_exact)
        herm_err = float(np.max(np.abs(H_np - H_np.conj().T)))
        evals_num = np.sort(np.linalg.eigvalsh(H_np))
        mm = float(m)
        rr = None if wr is None else float(wr)
        symbol_evals = []
        for j in range(N_num):
            theta = 2.0 * math.pi * j / N_num
            if rr is None:
                mass = mm
            else:
                mass = mm + rr * (1.0 - math.cos(theta))
            e = math.sqrt(math.sin(theta) ** 2 + mass * mass)
            symbol_evals.extend([-e, e])
        symbol_evals = np.sort(np.array(symbol_evals))
        max_diff = float(np.max(np.abs(evals_num - symbol_evals)))
        ok = (max_diff < tol_np and herm_err < tol_np)
        ring_ham_all_ok = ring_ham_all_ok and ok
        ring_ham.append({
            "case": label, "N": N_num,
            "max_abs_eigenvalue_diff": max_diff,
            "max_abs_hermiticity_error": herm_err,
            "tolerance": tol_np, "ok": bool(ok),
        })

    # (d) finite-ring QCA N=16: unitarity residual and min singular values of
    # U_N - lam I (numerical support only)
    ring_qca = []
    ring_qca_all_ok = True
    for label, coin in (("C(0)", core.coin_from_t(0)[0]),
                        ("C(1/2)", core.coin_from_t(Fr(1, 2))[0]),
                        ("Hadamard", core.hadamard_coin())):
        U_exact = core.finite_ring_qca(N_num, coin)
        U_np = _mat_to_numpy(U_exact)
        unit_err = float(np.max(np.abs(U_np.conj().T @ U_np - np.eye(2 * N_num))))
        sv_plus = float(np.min(np.linalg.svd(U_np - np.eye(2 * N_num), compute_uv=False)))
        sv_minus = float(np.min(np.linalg.svd(U_np + np.eye(2 * N_num), compute_uv=False)))
        # expected: C(0): sv_plus ~ 0, sv_minus ~ 0 (N even); C(1/2): both > 0;
        # Hadamard: both ~ 0 (N even)
        if label == "C(1/2)":
            ok = unit_err < tol_np and sv_plus > 0.1 and sv_minus > 0.1
        else:
            ok = unit_err < tol_np and sv_plus < 1e-8 and sv_minus < 1e-8
        ring_qca_all_ok = ring_qca_all_ok and ok
        ring_qca.append({
            "coin": label, "N": N_num,
            "min_singular_U_minus_I": sv_plus,
            "min_singular_U_plus_I": sv_minus,
            "max_abs_unitarity_error": unit_err,
            "tolerance": tol_np, "ok": bool(ok),
        })

    return {
        "status": "numerically supported only; not certificates",
        "mpmath_dps": int(BOUNDED_CAPS["mpmath_dps"]),
        "dispersion_checks": dispersion,
        "dispersion_all_ok": bool(dispersion_all_ok),
        "gap_values": gap_values,
        "ring_hamiltonian_checks": ring_ham,
        "ring_hamiltonian_all_ok": bool(ring_ham_all_ok),
        "ring_qca_checks": ring_qca,
        "ring_qca_all_ok": bool(ring_qca_all_ok),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def run_all() -> dict:
    field = check_field_arithmetic()
    symbolic = check_symbolic_identities()
    naive = check_naive_zero_modes()
    wilson = check_wilson_zero_modes()
    coined = check_qca_coined_family()
    split = check_qca_split_step_family()
    hadamard = check_qca_hadamard()
    ring_ham = check_finite_ring_hamiltonians()
    ring_qca = check_finite_ring_qca()
    counter = check_counterexamples()
    structure = check_qca_structure_identities()
    numerical = check_numerically_supported()

    model = {
        "lane": "round10-qca-doubling",
        "arithmetic_field": "Q(i, sqrt2) exact FieldNum; exact Poly/MPoly; no floats in certificates",
        "lattice_conventions": {
            "dimensionless_momentum": "theta_j = k_j * a; Brillouin zone T^d = R^d/(2*pi*Z)^d",
            "fourier": "|k> = sum_n exp(-i k a n)|n>; right shift (T psi)_n = psi_{n-1} has symbol z=exp(i theta)",
            "sin_cos": "sin(theta) = (z - z^{-1})/(2 i); cos(theta) = (z + z^{-1})/2",
            "lattice_spacing_a": "symbols written with a = 1; restoring a multiplies sin(theta_j) by 1/a",
            "speed_unit": "c = a / tau; QCA eigenvalues exp(-i omega tau)",
        },
        "declared_hamiltonian_symbols": {
            "naive_d1": "2x2: sin(theta_1) sigma_x + m sigma_z",
            "naive_d2": "2x2: sin(theta_1) sigma_x + sin(theta_2) sigma_y + m sigma_z",
            "naive_d3_weyl_2comp": "2x2: sin(theta_1) sigma_x + sin(theta_2) sigma_y + sin(theta_3) sigma_z",
            "naive_d3_dirac_4comp_chiral": "4x4: [[-sigma.s, m I_2], [m I_2, sigma.s]], gamma_5 = diag(-I_2, I_2)",
            "wilson": "replace m by M(theta) = m + r * sum_j (1 - cos(theta_j)) in beta part",
        },
        "declared_qca_symbols": {
            "shift": "S(theta) = diag(z, z^{-1})",
            "coin_C_t": "C(t) = cos(theta_c) I - i sin(theta_c) sigma_x, t = tan(theta_c/2) rational, C(infinity) = -I",
            "coined_walk": "U_1(t) = S(theta) C(t)",
            "split_step": "U_2(t_h) = C(t_h) S(theta) C(t_h)",
            "hadamard_walk": "U_H = S(theta) H, H = (1/sqrt2)[[1,1],[1,-1]]",
        },
        "definitions": {
            "zero_mode_hamiltonian": "theta in T^d with det H(theta) = 0",
            "gap_closing_qca": "theta in T^d with det(U(theta) - lambda I) = 0 for declared quasienergy lambda in {+1, -1} (phi in {0, pi}/tau)",
            "kernel_dimension": "dim ker H(theta) or dim ker(U(theta) - lambda I) at an exact torus point",
            "node_chirality_2comp": "for H = h_x sigma_x + h_y sigma_y + (m+g) sigma_z: chi = sign det d(h_x,h_y,m+g)/d(theta_1,theta_2,m) at a zero (d=2), sign d h_x/dtheta * d h_z/dm at a zero (d=1), sign det d(s_1,...,s_d)/d(theta_1,...,theta_d) for 3D Weyl",
            "doubler_count_declared": "number of distinct zero-mode momenta at fixed mass (Hamiltonian) or distinct gap-closing momentum/quasienergy pairs (QCA); reported together with kernel dimensions and determinant multiplicities",
        },
        "bounded_caps": BOUNDED_CAPS,
    }

    totals = {
        "field_arithmetic_ok": bool(all(v for k, v in field.items() if isinstance(v, bool))),
        "naive_symbol_identities_ok": bool(
            symbolic["naive"]["1"]["H_squared_identity_ok"]
            and symbolic["naive"]["2"]["H_squared_identity_ok"]
            and symbolic["naive"]["3"]["weyl_2comp_H_squared_identity_ok"]
            and symbolic["naive"]["3"]["dirac_4comp_H_squared_identity_ok"]
            and symbolic["naive"]["1"]["det_identity_ok"]
            and symbolic["naive"]["2"]["det_identity_ok"]
            and symbolic["naive"]["3"]["weyl_2comp_det_identity_ok"]
            and symbolic["naive"]["3"]["dirac_4comp_det_identity_ok"]
        ),
        "wilson_symbol_identities_all_ok": bool(all(
            rec["H_squared_identity_ok"] and rec["det_identity_ok"]
            for d in symbolic["wilson"].values() for rec in d
        )),
        "symbol_hermiticity_all_ok": bool(all(symbolic["hermitean"].values())),
        "naive_zero_mode_net_chirality_zero_all": bool(
            all(naive["summary"][k]["net_chirality"] == 0 for k in naive["summary"])
        ),
        "naive_zero_mode_node_counts_ok": bool(
            naive["summary"]["d1_2comp"]["distinct_momenta"] == 2
            and naive["summary"]["d1_2comp"]["weyl_positive"] == 1
            and naive["summary"]["d1_2comp"]["weyl_negative"] == 1
            and naive["summary"]["d2_2comp"]["distinct_momenta"] == 4
            and naive["summary"]["d2_2comp"]["weyl_positive"] == 2
            and naive["summary"]["d2_2comp"]["weyl_negative"] == 2
            and naive["summary"]["d3_weyl_2comp"]["distinct_momenta"] == 8
            and naive["summary"]["d3_weyl_2comp"]["weyl_positive"] == 4
            and naive["summary"]["d3_weyl_2comp"]["weyl_negative"] == 4
            and naive["summary"]["d3_weyl_2comp"]["kernel_dimension_total"] == 16
            and naive["summary"]["d3_dirac_4comp"]["distinct_momenta"] == 8
            and naive["summary"]["d3_dirac_4comp"]["weyl_positive"] == 8
            and naive["summary"]["d3_dirac_4comp"]["weyl_negative"] == 8
            and naive["summary"]["d3_dirac_4comp"]["kernel_dimension_total"] == 32
        ),
        "wilson_scan_failures": len(wilson["scan_failures"]),
        "wilson_mass_axis_net_chirality_zero_all": bool(all(
            rec["mass_axis_net_chirality"] == 0 for rec in wilson["mass_axis"].values()
        )),
        "qca_coined_unitarity_all_ok": coined["unitarity_all_ok"],
        "qca_coined_factorization_all_ok": coined["factorization_and_gap_identity_all_ok"],
        "qca_coined_expected_counts_all_ok": coined["expected_count_all_ok"],
        "qca_coined_gcd_cyclotomic_all_ok": coined["gcd_cyclotomic_checks_all_ok"],
        "qca_split_step_all_ok": split["all_ok"],
        "qca_hadamard_ok": bool(
            hadamard["unitary_ok"] and hadamard["det_minus_one_ok"]
            and hadamard["trace_ok"] and hadamard["count_ok"]
            and all(g["gap_identity_ok"] and g["factorization_verified"]
                    for g in hadamard["gaps"].values())
            and all(hadamard["coin_eigenvectors"][k] for k in
                    ("H_v_plus_eq_v_plus", "H_v_minus_eq_minus_v_minus"))
        ),
        "ring_hamiltonian_nullity_all_ok": ring_ham["nullity_1d_all_ok"],
        "ring_hamiltonian_2d_all_ok": ring_ham["ring_2d_all_ok"],
        "ring_hamiltonian_charpoly_all_ok": ring_ham["charpoly_resultant_all_ok"],
        "ring_qca_nullity_all_ok": ring_qca["ring_all_ok"],
        "ring_qca_charpoly_all_ok": ring_qca["charpoly_resultant_all_ok"],
        "qca_structure_identities_ok": structure["all_ok"],
        "counterexample_checks_ok": bool(
            counter["translation_qca_t0"]["gap_closing_momenta"] == 2
            and counter["hadamard_walk"]["gap_closing_momenta"] == 2
            and counter["coined_walk_t_half"]["gap_closing_momenta"] == 0
            and counter["wilson_d1_m0"]["distinct_zero_momenta"] == 1
            and counter["wilson_d1_m0"]["net_chirality_at_fixed_m0"] == 1
            and counter["wilson_d1_m0"]["spectral_chiral_symmetry_anticommutator_zero_ok"]
            and counter["wilson_d2_m0"]["distinct_zero_momenta"] == 1
        ),
        "numerically_supported_all_ok": bool(
            numerical["dispersion_all_ok"]
            and numerical["ring_hamiltonian_all_ok"]
            and numerical["ring_qca_all_ok"]
        ),
    }
    return {
        "lane": "round10-qca-doubling",
        "model": model,
        "field_arithmetic": field,
        "symbolic_identities": symbolic,
        "naive_zero_modes": naive,
        "wilson_zero_modes": wilson,
        "qca_coined_family": coined,
        "qca_split_step_family": split,
        "qca_hadamard": hadamard,
        "finite_ring_hamiltonians": ring_ham,
        "finite_ring_qca": ring_qca,
        "qca_structure_identities": structure,
        "counterexamples": counter,
        "numerically_supported": numerical,
        "totals": totals,
    }


def main() -> None:
    results = run_all()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(sanitize(results), indent=2, sort_keys=True) + "\n")
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": "round10-qca-doubling",
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round10_qca_doubling.run_all",
        "deterministic": True,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    totals = results["totals"]
    print(
        "round10_qca_doubling:",
        "field_ok", totals["field_arithmetic_ok"],
        "naive_symbols_ok", totals["naive_symbol_identities_ok"],
        "wilson_ok", totals["wilson_symbol_identities_all_ok"],
        "herm_ok", totals["symbol_hermiticity_all_ok"],
        "naive_net_chi_zero", totals["naive_zero_mode_net_chirality_zero_all"],
        "wilson_scan_failures", totals["wilson_scan_failures"],
        "wilson_mass_axis_zero", totals["wilson_mass_axis_net_chirality_zero_all"],
        "coined_ok", totals["qca_coined_unitarity_all_ok"] and totals["qca_coined_factorization_all_ok"] and totals["qca_coined_expected_counts_all_ok"] and totals["qca_coined_gcd_cyclotomic_all_ok"],
        "split_ok", totals["qca_split_step_all_ok"],
        "hadamard_ok", totals["qca_hadamard_ok"],
        "structure_ok", totals["qca_structure_identities_ok"],
        "ring_ham_ok", totals["ring_hamiltonian_nullity_all_ok"] and totals["ring_hamiltonian_2d_all_ok"] and totals["ring_hamiltonian_charpoly_all_ok"],
        "ring_qca_ok", totals["ring_qca_nullity_all_ok"] and totals["ring_qca_charpoly_all_ok"],
        "counter_ok", totals["counterexample_checks_ok"],
        "numerical_ok", totals["numerically_supported_all_ok"],
    )


if __name__ == "__main__":
    main()
