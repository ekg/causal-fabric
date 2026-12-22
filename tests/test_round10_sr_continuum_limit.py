from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round10_sr_continuum_limit import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round10_sr_continuum_limit"
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
CLAIMS_PATH = BASE / "claims.tsv"

ACCEPTED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_symbol_unitarity_det_and_dispersion():
    mu, nu = core.rational_coin_params(Fraction(1, 2))
    assert (mu, nu) == (Fraction(4, 5), Fraction(3, 5))
    assert mu * mu + nu * nu == 1
    for t in (Fraction(0), Fraction(1, 3), Fraction(1, 2), Fraction(2)):
        m, n = core.rational_coin_params(t)
        assert m * m + n * n == 1
    # t = 0 is the massless boundary (mu, nu) = (0, 1)
    assert core.rational_coin_params(Fraction(0)) == (Fraction(0), Fraction(1))

    cert = core.symbol_certificate(mu, nu)
    assert cert["matches_closed_form"] is True
    assert cert["unitarity_U_Udag_is_identity"] is True
    assert cert["unitarity_Udag_U_is_identity"] is True
    assert cert["det_is_one"] is True
    assert cert["trace_matches_closed_form"] is True
    assert cert["radius"] == 1
    assert cert["mu_squared_plus_nu_squared_is_one"] is True

    # explicit entries and trace Laurent coefficients
    U = core.dirac_symbol(mu, nu)
    assert core.lp_eq(U[0][0], {1: Fraction(9, 25), 0: Fraction(-16, 25)})
    assert core.lp_eq(U[0][1], {1: Fraction(-12, 25), 0: Fraction(-12, 25)})
    assert core.lp_eq(U[1][0], {0: Fraction(12, 25), -1: Fraction(12, 25)})
    assert core.lp_eq(U[1][1], {-1: Fraction(9, 25), 0: Fraction(-16, 25)})
    assert core.lp_eq(core.mat_trace(U), {1: Fraction(9, 25), -1: Fraction(9, 25), 0: Fraction(-32, 25)})

    # invalid non-circle parameters raise
    with pytest.raises(ValueError):
        core.dirac_symbol(Fraction(1, 2), Fraction(1, 2))


def test_cyclotomic_points_and_exact_dispersion():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    cert = core.cyclotomic_dispersion_points(mu, nu)
    assert cert["checks"] == 28
    assert cert["failures"] == []
    # exact rational-cos points
    lookup = {(p["x_over_pi"], p["ring"]): p for p in cert["points"]}
    p_third = lookup[("1/3", "Q(zeta_6)")]
    assert p_third["cos_x"] == "1/2"
    assert p_third["cos_y"] == "-23/50"
    assert p_third["trace_value"] == "-23/25"
    p_half = lookup[("1/2", "Q(zeta_4)")]
    assert p_half["cos_x"] == "0"
    assert p_half["cos_y"] == "-16/25"
    assert p_half["trace_value"] == "-32/25"
    p_two_thirds = lookup[("2/3", "Q(zeta_3)")]
    assert p_two_thirds["cos_x"] == "-1/2"
    assert p_two_thirds["cos_y"] == "-41/50"
    assert p_two_thirds["trace_value"] == "-41/25"
    p_pi = lookup[("1", "Q(zeta_2)")]
    assert p_pi["cos_x"] == "-1"
    assert p_pi["cos_y"] == "-1"
    # trace identity at all points: trace = 2*cos_y, cos_y = nu^2 cos_x - mu^2
    for p in cert["points"]:
        if p["cos_x"] is not None:
            cx = Fraction(p["cos_x"])
            cy = Fraction(p["cos_y"])
            assert cy == nu * nu * cx - mu * mu
            assert Fraction(p["trace_value"]) == 2 * cy


def test_fixed_mu_series_and_transcendental_nonvanishing():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    series = core.fixed_mu_dispersion_series(mu, nu, 12)
    delta = {int(k): Fraction(v) for k, v in series["delta_coefficients"].items()}
    assert delta[2] == Fraction(3, 16)
    assert delta[4] == Fraction(-43, 4096)
    assert delta[6] == Fraction(8221, 7864320)
    assert delta[8] == Fraction(-3822463, 28185722880)
    assert delta[10] == Fraction(3186307321, 162349763788800)
    # general formula r2 = nu/(4 mu)
    assert delta[2] == nu / (4 * mu)
    # odd powers vanish
    assert all(k % 2 == 0 for k in delta)
    # y^2 coefficients
    y0c = {int(c["power"]): c for c in series["y_sq_coefficients"]}
    assert y0c[2]["rational_part"] == "0"
    assert y0c[2]["y0_coefficient"] == "3/8"
    assert y0c[4]["rational_part"] == "9/256"
    assert y0c[4]["y0_coefficient"] == "-43/2048"
    assert y0c[6]["rational_part"] == "-129/32768"
    assert y0c[6]["y0_coefficient"] == "8221/3932160"
    # c4 exact nonzero symbolic form: rational part != 0 and y0 coefficient != 0
    assert Fraction(y0c[4]["rational_part"]) != 0
    assert Fraction(y0c[4]["y0_coefficient"]) != 0
    # independent exact rational coin point t = 1/3: general formula r2 = nu/(4 mu)
    m3, n3 = core.rational_coin_params(Fraction(1, 3))
    d3 = core.dispersion_delta_series(m3, n3, 6)
    assert d3[2] == n3 / (4 * m3)
    assert series["c2_formula"].startswith("c2 = 2*y0*r2")


def test_bivariate_series_and_massless_boundary():
    b = core.dispersion_bivariate_series(8)
    assert b["pure_x_part_is_x_squared"] is True
    coeffs = {(c["x_power"], c["mu_power"]): Fraction(c["value"]) for c in b["coefficients"]}
    assert coeffs[(2, 0)] == 1
    assert coeffs[(0, 2)] == 4
    assert coeffs[(0, 4)] == Fraction(4, 3)
    assert coeffs[(2, 2)] == Fraction(-1, 3)
    assert coeffs[(4, 2)] == Fraction(-1, 180)
    assert coeffs[(2, 4)] == Fraction(-2, 15)
    assert coeffs[(0, 6)] == Fraction(32, 45)
    assert coeffs.get((4, 0), 0) == 0
    assert coeffs.get((6, 0), 0) == 0
    # g coefficients
    assert core.g_coeff(1) == 4
    assert core.g_coeff(2) == Fraction(4, 3)
    assert core.g_coeff(3) == Fraction(32, 45)

    massless = core.massless_boundary_certificate()
    assert massless["is_diagonal_decoupled_chiral_shifts"] is True
    assert massless["positive_energy_dispersion"] == "omega(k) = c |k| on |x| < pi, c = a/tau"
    assert "not real-analytic" in massless["non_analytic_at_k0"]


def test_remainder_bounds_and_series_consistency():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    rem = core.remainder_bound_certificate(mu, nu)
    assert rem["sinh_half_bound_verified"] is True
    assert rem["F_disk_lt_3_4"] is True
    assert rem["F_disk_le_49_64"] is True
    assert rem["F_disk_upper"] == "29569/40000"
    assert rem["arcsin_7_8_bound_verified"] is True
    assert rem["M_G_upper_fraction"] == "11449/2500"
    assert rem["Cauchy_C4_fraction"] == "11449/1250"
    assert rem["Cauchy_C6_fraction"] == "11449/1250"
    assert Fraction(rem["Cauchy_C4_fraction"]) <= 10
    assert Fraction(rem["Cauchy_C6_fraction"]) <= 10

    # rational bound helpers are sound on tiny test values
    assert core.sinh_upper(Fraction(1, 2), 8) > Fraction(521, 1000)
    assert core.sinh_upper(Fraction(1, 2), 8) < Fraction(526, 1000)
    assert core.arcsin_upper(Fraction(1, 2), 20) > Fraction(523, 1000)
    assert core.arcsin_upper(Fraction(1, 2), 20) < Fraction(524, 1000)

    # independent consistency: bivariate series substituted with mu=1/10, x=1/10
    # should be within the remainder bound converted to the same polynomial
    b = core.dispersion_bivariate_series(8)
    vals = {(c["x_power"], c["mu_power"]): Fraction(c["value"]) for c in b["coefficients"]}
    x = Fraction(1, 10)
    m = Fraction(1, 10)
    trunc = sum(v * (x ** i) * (m ** j) for (i, j), v in vals.items())
    # leading y^2 approx x^2 + 4 m^2 <= trunc; exact numeric at this tiny point is close
    # (numerical supporting check only)
    import math

    y_num = 2.0 * math.asin(math.sqrt(float(m * m + (1 - m * m) * math.sin(float(x) / 2.0) ** 2)))
    assert abs(float(trunc) - y_num * y_num) < 1e-4


def test_scaling_expansion_coefficients_and_remainder_bound():
    sc = core.scaling_expansion()
    assert sc["box_conditions_ok"] is True
    assert sc["box_F_sum_le_1"] is True
    assert sc["exact_polynomial_e_cancellation_through_a4"] is True
    assert sc["exact_a4_coefficient_in_h"]["beta_4_coefficient"] == "4/3"
    assert sc["exact_a4_coefficient_in_h"]["beta_2_p_2_coefficient"] == "-1/3"
    rb = sc["residual_bound"]
    assert Fraction(rb["C_polynomial_E"]) + Fraction(rb["C_sin_truncation"]) == Fraction(rb["C_E_total"])
    assert Fraction(rb["C_E_total"]) + Fraction(rb["C_tail_G"]) == Fraction(rb["C6_total"])
    assert Fraction(rb["C6_total"]) > 0
    assert rb["statement"].startswith("|y^2 - (p^2 a^2 + 4 beta^2 a^2")

    # independent numerical sanity on the declared box: a = 1/8, beta = 1, p = 2
    import math

    a = 1.0 / 8.0
    beta = 1.0
    p = 2.0
    mu = beta * a
    x = p * a
    F = mu * mu + (1 - mu * mu) * math.sin(x / 2.0) ** 2
    y2 = 4.0 * math.asin(math.sqrt(F)) ** 2
    P = p * p * a * a + 4 * beta * beta * a * a + a ** 4 * ((4.0 / 3.0) * beta ** 4 - (1.0 / 3.0) * beta ** 2 * p ** 2)
    assert abs(y2 - P) <= float(Fraction(rb["C6_total"])) * a ** 6


def test_group_velocity_identities_and_bound():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    gv = core.group_velocity_certificate(mu, nu)
    assert gv["identities_verified_exactly"] is True
    assert gv["bound_strong"] == "|d omega / dk| <= nu * c = (cos theta) * (a/tau)"
    assert gv["bound_corollary"] == "|d omega / dk| <= c = a/tau (subluminal)"
    assert gv["max_group_velocity_over_c_static"] == "3/5"
    assert gv["slope_at_zero"] == "0"
    assert gv["limit_slope_at_pi_squared"] == "9/25"
    assert gv["strict_for_0_lt_mu_lt_1"] is True
    # independent exact slope at x = pi/2: (y')^2 = nu^4/(1 - mu^4) = 81/369 = 9/41
    assert Fraction(gv["slope_squared_at_pi_over_2"]) == nu ** 4 / (1 - mu ** 4)
    assert Fraction(gv["slope_squared_at_pi_over_2"]) == Fraction(9, 41)
    # independent random rational-cos identity checks
    for u in (Fraction(-7, 8), Fraction(-1, 3), Fraction(1, 5), Fraction(4, 7)):
        lhs = 1 - (nu * nu * u - mu * mu) ** 2
        rhs = nu * nu * (1 - u * u) + mu * mu * nu * nu * (1 + u) ** 2
        assert lhs == rhs


def test_poincare_commutators_and_boost_residual():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    pc = core.poincare_certificate(mu, nu, N=8)
    res = pc["commutator_residual"]["series_coefficients"]
    assert res["1"]["rational_part"] == "-1"
    assert res["1"]["y0_coefficient"] == "3/8"
    assert res["3"]["rational_part"] == "9/128"
    assert res["3"]["y0_coefficient"] == "-43/1024"
    boost = pc["boost_invariance_residual"]
    assert boost["leading_x_coefficient_nonzero"] is True
    assert boost["leading_x_coefficient"] == "(24/25) + (-9/25)*y0"
    assert boost["series_rational_part"]["1"] == "24/25"
    assert boost["series_y0_coefficient"]["1"] == "-9/25"
    assert pc["exact_commutators"]["[K,P]"] == "i*H/c^2 exactly"
    assert pc["exact_commutators"]["[P,H]"] == "0 (multiplication operators commute)"


def test_obstruction_laurent_and_no_exact_lorentz():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    obs = core.obstruction_laurent_and_lorentz(mu, nu)
    assert obs["symbol_radius"] == 1
    assert obs["trace_is_laurent_polynomial"] is True
    assert obs["exact_lorentz_dispersion_statement"].startswith("omega(k)^2 = c_*^2 k^2")
    assert "periodic" in obs["massive_obstruction"]
    assert "not real-analytic" in obs["massless_obstruction"]
    assert "integer" in obs["exceptional_trivial_case"] or "lambda in Z" in obs["exceptional_trivial_case"]
    c4 = obs["c4_nonzero_exact_witness"]
    assert c4["c4_rational_part"] == "9/256"
    assert c4["c4_y0_coefficient"] == "-43/2048"
    assert "transcendental" in c4["nonzero_reason"]


def test_discrete_symmetry_and_naive_counterexamples():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    obs = core.obstruction_discrete_symmetry(mu, nu)
    assert obs["slope_at_x0"] == "0"
    assert obs["slope_squared_at_x_pi_over_2"] == "9/41"
    assert obs["slope_values_differ"] is True
    assert "no nonzero continuous" in obs["no_continuous_linear_symmetry_proof"].lower()
    elim = obs["linear_field_elimination"]
    assert elim["y1_positive"] is True
    assert elim["sin_y0_value"] == "24/25"
    assert elim["d_from_x0"].startswith("d=0")

    naive = core.naive_finite_difference_counterexamples(mu, nu)
    kg = naive["central_difference_kg"]
    assert kg["x4_coefficient"] == "-1/12"
    assert kg["exact_lorentz_match"] is False
    assert kg["taylor_coefficients"]["2"] == "1"
    assert kg["taylor_coefficients"]["6"] == "1/360"
    fw = naive["forward_difference_weyl"]
    assert fw["x4_coefficient"] == "-1/3"
    assert fw["exact_lorentz_match"] is False
    assert fw["taylor_coefficients"]["6"] == "2/45"
    assert naive["quarter_laplacian_weyl"]["x4_coefficient"] == "-1/12"
    assert "doubler" in fw["reason"]


def test_finite_size_and_regulator_obstructions():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    obs = core.obstruction_finite_size_and_regulator(mu, nu)
    assert obs["finite_ring_checks"] == 28
    assert obs["finite_ring_failures"] == []
    assert "N -> infinity" in obs["order_of_limits"]
    special = {(p["x_over_pi"], p["cos_y"]) for p in obs["special_exact_points"]}
    assert ("1/3", "-23/50") in special
    assert ("2/3", "-41/50") in special
    assert ("1/2", "-16/25") in special
    assert ("1", "-1") in special
    triv = obs["finite_dimensional_poincare_triviality"]
    assert "P = H = 0" in triv["statement"]
    assert len(triv["proof"]) == 4
    assert any("unbounded" in x for x in obs["regulator_obstructions"])

    req = core.obstruction_exact_continuum_requirements()
    assert "infinite-dimensional" in req["statement"]
    assert "trivial" in req["finite_dimensional"]
    assert "singular" in req["singular_limit"]


def test_numerical_support_grids_and_declared_tolerance():
    mu, nu = Fraction(4, 5), Fraction(3, 5)
    num = core.numerical_support(mu, nu)
    assert num["available"] is True
    assert "numerically supported" in num["label"]
    assert float(num["max_unitarity_residual"]) < 1e-12
    assert float(num["max_det_residual"]) < 1e-12
    assert float(num["max_dispersion_angle_residual"]) < 1e-12
    assert abs(float(num["max_group_velocity_over_c_on_full_bz"]) - 0.6) < 1e-6
    assert float(num["max_abs_h_minus_x2_taylor_over_x4_on_band"]) <= float(num["exact_Cauchy_bound_C4"])
    assert float(num["max_abs_h_minus_x4_taylor_over_x6_on_band"]) <= float(num["exact_Cauchy_bound_C6"])
    assert float(num["ring_N6_trace_residual_vs_exact_minus_23_over_25"]) < 1e-12
    sup = num["supporting_values"]
    assert abs(float(sup["y0_times_tau_equals_2_asin_mu"]) - 1.854590436) < 1e-6
    assert abs(float(sup["c_eff_over_c_sqrt_c2"]) - 0.833949287) < 1e-6


def test_results_and_manifest_are_consistent():
    assert RESULTS_PATH.exists(), "run python3 -m experiments.round10_sr_continuum_limit.run_all first"
    assert MANIFEST_PATH.exists()
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round10-sr-continuum-limit"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_sr_continuum_limit.run_all"
    assert manifest["results_sha256"] == sha256(RESULTS_PATH)
    # source hash map must include all owned files and match committed files
    for rel in (
        "experiments/round10_sr_continuum_limit/core.py",
        "experiments/round10_sr_continuum_limit/run_all.py",
        "experiments/round10_sr_continuum_limit/notes.md",
        "experiments/round10_sr_continuum_limit/claims.tsv",
        "tests/test_round10_sr_continuum_limit.py",
    ):
        assert rel in manifest["source_sha256"]
        assert manifest["source_sha256"][rel] == sha256(ROOT / rel)
    assert manifest["source_sha256"]["experiments/round10_sr_continuum_limit/core.py"] == sha256(
        BASE / "core.py"
    )

    totals = results["totals"]
    assert totals["symbol_certificate_failures"] == 0
    assert totals["cyclotomic_checks"] == 28
    assert totals["cyclotomic_failures"] == 0
    assert totals["fixed_series_r2_formula_agrees"] is True
    assert totals["bivariate_pure_x_is_x_squared"] is True
    assert totals["remainder_bound_checks_ok"] is True
    assert totals["scaling_box_conditions_ok"] is True
    assert totals["scaling_exact_cancellation_through_a4"] is True
    assert totals["group_velocity_identity_ok"] is True
    assert totals["poincare_boost_residual_nonzero"] is True
    assert totals["naive_counterexamples_exact_lorentz_fail"] is True
    assert totals["finite_ring_failures"] == 0
    assert totals["massless_emergent_symbol_is_diagonal"] is True
    assert totals["numerical_support_available"] is True
    # deterministic rerun matches stored results exactly
    rerun = core.run_all()
    assert json.dumps(rerun, sort_keys=True) == json.dumps(results, sort_keys=True)


def test_claims_tsv_schema_and_manifest_links():
    assert CLAIMS_PATH.exists()
    lines = CLAIMS_PATH.read_text(encoding="utf-8").strip().splitlines()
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
    assert len(lines) >= 10
    seen = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        cid, claim, status, evidence, source, assumptions, objection, owner, rnd = cols
        assert cid and cid not in seen and not cid.startswith("C-")
        seen.add(cid)
        assert status in ACCEPTED_STATUSES
        assert owner == "round10-sr-continuum-limit"
        assert rnd == "10"
        assert claim and evidence and source and assumptions and objection
    assert "C01" in seen and "C14" in seen
