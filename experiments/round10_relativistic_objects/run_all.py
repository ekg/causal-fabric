"""Deterministic driver for the Round-10 relativistic-objects lane.

Writes ``data/results.json`` (exact rational / Gaussian-rational / Laurent /
formal-series evidence) and ``manifest.json`` with SHA-256 hashes of results
and owned source files.  All checks are exact; no floating point is used.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from experiments.round10_relativistic_objects import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
LANE = "round10-relativistic-objects"
COMMAND = "python3 -m experiments.round10_relativistic_objects.run_all"
SOURCE_PATHS = (
    "experiments/round10_relativistic_objects/__init__.py",
    "experiments/round10_relativistic_objects/core.py",
    "experiments/round10_relativistic_objects/run_all.py",
    "experiments/round10_relativistic_objects/notes.md",
    "experiments/round10_relativistic_objects/claims.tsv",
    "tests/test_round10_relativistic_objects.py",
)

COIN_COS = Fraction(3, 5)
COIN_SIN = Fraction(4, 5)
SCALING_Q = Fraction(3, 4)       # q = p/(m c) = gamma*beta with beta=3/5, gamma=5/4
SCALING_BETA = Fraction(3, 5)
SERIES_DEGREE = 12
RING_N = 64
RING_T = 6
MASSIVE_WIDTHS = (3, 5, 7, 9, 11, 13, 17, 21)
CAPS = {
    "series_degree": SERIES_DEGREE,
    "wavepacket_ring_N": RING_N,
    "wavepacket_steps_T": RING_T,
    "massive_envelope_widths": list(MASSIVE_WIDTHS),
    "basis_support_ring_N_T": {"N=8": [1, 2, 3], "N=16": [1, 2, 3, 4]},
    "no_influence_checks": [[8, 1, 0], [8, 2, 0], [16, 3, 0]],
    "rule184_horizon": 16,
    "rule54_ring_N": 16,
    "rule54_horizon": 5,
    "rule110_ring_periods": 8,
    "rule110_horizon": 14,
    "rule110_qd_scan": {"q": [1, 6], "d": [-4, 4]},
    "boost_r_pairs": [[2, 1], [3, 2], [5, 3]],
    "deterministic_seed_used_for_scans_only": 20241010,
}


class Checker:
    def __init__(self):
        self.checks = 0
        self.failures: List[str] = []

    def check(self, cond: bool, label: str) -> bool:
        self.checks += 1
        if not cond:
            self.failures.append(label)
        return bool(cond)

    def add(self, n: int, label: str):
        self.checks += n
        if n < 0:
            self.failures.append(label)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize(obj: Any) -> Any:
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, core.Gauss):
        return core.gauss_json(obj)
    return obj


def build_symbol_section(ck: Checker) -> Dict[str, Any]:
    for c, s, name in [(COIN_COS, COIN_SIN, "massive_cos3/5_sin4/5"), (Fraction(1), Fraction(0), "massless_weyl")]:
        ck.check(core.symbol_unitarity_check(c, s), f"unitarity:{name}")
        det = core.symbol_det_laurent(c, s)
        ck.check(det == {0: Fraction(1)}, f"det1:{name}")
        ck.check(core.symbol_cayley_hamilton_check(c, s), f"cayley_hamilton:{name}")

    U = core.symbol_laurent(COIN_COS, COIN_SIN)
    special_rows = []
    for kind in ("0", "pi/2", "pi", "-pi/2"):
        z = core.special_z(kind)
        M = core.symbol_at(kind, COIN_COS, COIN_SIN)
        eigs = core.special_eigenvalues(kind, COIN_COS, COIN_SIN)
        T = sum(eigs, core.G_ZERO)
        # trace from Laurent polynomial
        T_lp = core.lp_eval(core.symbol_trace_laurent(COIN_COS), z)
        ck.check(T_lp == T, f"trace_matches_eigenvalues:{kind}")
        ck.check(eigs[0] * eigs[1] == core.G_ONE, f"eigenvalue_product_det:{kind}")
        for ei, lam in enumerate(eigs):
            ck.check(lam * lam - T * lam + core.G_ONE == core.G_ZERO, f"charpoly:{kind}:{ei}")
            v = core.gaussian_eigenvector(M, lam)
            Mv = core.gmat_vec(M, v)
            ck.check(Mv == (lam * v[0], lam * v[1]), f"eigenvector:{kind}:{ei}")
        special_rows.append({
            "momentum": kind,
            "z": core.gauss_json(z),
            "symbol_matrix": [[core.gauss_json(M[i][j]) for j in range(2)] for i in range(2)],
            "trace": core.gauss_json(T),
            "eigenvalues": [core.gauss_json(e) for e in eigs],
        })

    # Plane-wave ring checks at the four special momenta (valid on N=8)
    N = 8
    pw_checks = 0
    pw_failures = 0
    pw_rows = []
    for kind in ("0", "pi/2", "pi", "-pi/2"):
        z = core.special_z(kind)
        zN = core.z_has_order_dividing(z, N)
        ck.check(zN, f"z_order_divides_N:{kind}")
        M = core.symbol_at(kind, COIN_COS, COIN_SIN)
        eigs = core.special_eigenvalues(kind, COIN_COS, COIN_SIN)
        for ei, lam in enumerate(eigs):
            v = core.gaussian_eigenvector(M, lam)
            state = core.plane_wave_state(N, z, v)
            evolved = core.ring_step(state, COIN_COS, COIN_SIN)
            lam_state = [(lam * a, lam * b) for a, b in state]
            for j in range(N):
                for comp in (0, 1):
                    pw_checks += 1
                    if evolved[j][comp] != lam_state[j][comp]:
                        pw_failures += 1
            ck.check(core.state_norm2(evolved) == core.state_norm2(state), f"norm_preserved_plane_wave:{kind}:{ei}")
        pw_rows.append({"momentum": kind, "eigenvalues": [core.gauss_json(e) for e in eigs]})
    ck.check(pw_failures == 0, "plane_wave_evolution_matches_symbol_all_sites")
    return {
        "coin_cos_theta": core.frac_str(COIN_COS),
        "coin_sin_theta": core.frac_str(COIN_SIN),
        "symbol_laurent_entries": [[core.lpoly_json(U[i][j]) for j in range(2)] for i in range(2)],
        "trace_laurent": core.lpoly_json(core.symbol_trace_laurent(COIN_COS)),
        "det_laurent": core.lpoly_json(core.symbol_det_laurent(COIN_COS, COIN_SIN)),
        "unitarity_exact_laurent_check": True,
        "cayley_hamilton_exact_laurent_check": True,
        "special_momenta": special_rows,
        "plane_wave_ring_checks": {
            "N": N,
            "momenta": ["0", "pi/2", "pi", "-pi/2"],
            "site_component_checks": pw_checks,
            "failures": pw_failures,
            "rows": pw_rows,
        },
    }


def build_dispersion_section(ck: Checker) -> Dict[str, Any]:
    D = SERIES_DEGREE
    g = core.solve_dispersion_series(COIN_COS, COIN_SIN, D)
    vg = core.group_velocity_series(COIN_COS, COIN_SIN, D)
    ck.check(g[0] == 0, "dispersion_series_zero_constant")
    ck.check(all(g[i] == 0 for i in range(1, D + 1, 2)), "dispersion_series_odd_coeffs_zero")
    ck.check(core.ps_deriv(g) == vg, "group_velocity_equals_derivative_of_dispersion")
    ck.check(vg[1] == Fraction(3, 4), "vg_series_linear_A_cot_theta_3/4")
    ck.check(vg[3] == Fraction(-43, 128), "vg_series_cubic_B_minus43/128")
    ck.check(g[2] == Fraction(3, 8), "dispersion_k2_coeff_cot/2")

    special_rows = core.special_group_velocity_data(COIN_COS, COIN_SIN)
    bounds = core.group_velocity_band_bounds(COIN_COS, COIN_SIN)
    ck.check(bounds["band_max_vg_sq_over_c2"] == core.frac_str(Fraction(9, 25)), "band_max_vg_sq_9/25")
    ck.check(bounds["strict_subluminal_for_0_lt_theta_lt_pi_over_2"], "strict_subluminal")
    return {
        "exact_dispersion_equation": "cos(omega tau) = cos(theta) cos(k), det U(k)=1 => eigenvalues exp(-i omega tau) with omega tau = +- arccos(cos theta cos k) (branch declared on k in [0,pi])",
        "series_variable": "lattice momentum k (radians per site), units a=tau=1, c=1",
        "dispersion_series_minus_theta": [core.frac_str(x) for x in g],
        "group_velocity_series_over_c": [core.frac_str(x) for x in vg],
        "special_group_velocities": special_rows,
        "band_bounds": bounds,
        "branch_convention": "lambda = exp(-i omega tau); at k=pi/2, lambda=-i has omega tau = +pi/2 and positive group velocity +3/5 c; lambda=+i has omega tau=-pi/2 and negative group velocity",
    }


def build_phase_velocity_section(ck: Checker) -> Dict[str, Any]:
    ph = core.phase_velocity_witnesses(COIN_COS, COIN_SIN)
    ck.check(ph["at_pi_over_2"]["v_p_over_c"] == "1/1", "phase_velocity_at_pi_over_2_is_c")
    ck.check(ph["at_pi_over_2"]["v_g_over_c"] == "3/5", "group_velocity_at_pi_over_2_is_3/5_c")
    ck.check(ph["pythagorean_witness"]["v_p_over_c_gt_1"], "phase_velocity_gt_c_witness")
    ck.check(ph["pythagorean_witness"]["v_g_lt_c"], "group_velocity_lt_c_witness")
    return ph


def build_wavepacket_section(ck: Checker) -> Dict[str, Any]:
    N, T = RING_N, RING_T
    widths_rows = []
    X6_values = []
    diffs = []
    for width in MASSIVE_WIDTHS:
        env = core.binomial_envelope(width)
        half = width // 2
        state = core.localized_packet_state(N, env, COIN_COS, COIN_SIN, momentum="pi/2")
        traj = core.evolve_ring(state, N, T, COIN_COS, COIN_SIN)
        X0, var0 = core.state_centroid_variance(traj[0], N)
        X1, var1 = core.state_centroid_variance(traj[1], N)
        XT, varT = core.state_centroid_variance(traj[T], N)
        ck.check(X1 == Fraction(3, 5), f"first_step_centroid_3/5:width{width}")
        ck.check(core.cone_support_check(traj, N, range(-half, half + 1)), f"cone_support:width{width}")
        ck.check(varT > var1, f"dispersive_variance_growth:width{width}")
        avg = XT / T
        diff = abs(avg - Fraction(3, 5))
        X6_values.append(XT)
        diffs.append(diff)
        widths_rows.append({
            "width": width,
            "support_half_width_initial": half,
            "norm_squared": sanitize(core.state_norm2(traj[0])),
            "centroid_t0": core.frac_str(X0),
            "centroid_t1": core.frac_str(X1),
            "centroid_t6": core.frac_str(XT),
            "centroid_over_T_t6": core.frac_str(avg),
            "abs_avg_minus_3_over_5": core.frac_str(diff),
            "variance_t1": core.frac_str(var1),
            "variance_t6": core.frac_str(varT),
            "support_span_t6": [min(core.state_support(traj[T], N)), max(core.state_support(traj[T], N))],
        })
    ck.check(all(diffs[i] > diffs[i + 1] for i in range(len(diffs) - 1)), "finite_width_scan_diff_strictly_decreasing")

    # First-step centroid lemma data
    v_ratio = -Fraction(1, 2)
    ratio_sq = (v_ratio * v_ratio)
    first_step_formula = (1 - ratio_sq) / (1 + ratio_sq)
    ck.check(first_step_formula == Fraction(3, 5), "first_step_centroid_formula_cos_theta")
    U0 = core.symbol_at("pi/2", COIN_COS, COIN_SIN)
    lam, v = core.massive_pi_over_2_eigenmode(COIN_COS, COIN_SIN)
    Mv = core.gmat_vec(U0, v)
    ck.check(Mv == (lam * v[0], lam * v[1]), "pi_over_2_eigenmode_verified")
    CV = (
        core.Gauss(COIN_COS) * v[0] - core.Gauss(COIN_SIN) * v[1],
        core.Gauss(COIN_SIN) * v[0] + core.Gauss(COIN_COS) * v[1],
    )
    ck.check(CV == (v[0], -v[1]), "coin_action_on_eigenvector_Cv=(v0,-v1)")

    # Massless Weyl rigid packet: exact translation at c
    env5 = core.binomial_envelope(5)
    massless_state = core.massless_rigid_packet(N, env5)
    massless_traj = core.evolve_ring(massless_state, N, T, Fraction(1), Fraction(0))
    massless_rows = []
    X0m, var0m = core.state_centroid_variance(massless_traj[0], N)
    for t, row in enumerate(massless_traj):
        shifted = [massless_state[(j - t) % N] for j in range(N)]
        ck.check(row == shifted, f"massless_rigid_translation:t{t}")
        Xt, vart = core.state_centroid_variance(row, N)
        ck.check(Xt == Fraction(t), f"massless_centroid_t:t{t}")
        ck.check(vart == var0m, f"massless_variance_constant:t{t}")
        massless_rows.append({
            "t": t,
            "centroid": core.frac_str(Xt),
            "variance": core.frac_str(vart),
            "support_span": [min(core.state_support(row, N)), max(core.state_support(row, N))],
        })
    ck.check(core.cone_support_check(massless_traj, N, range(-2, 3)), "massless_cone_support")

    # Momentum-0 static control: exact centroid 0 with spreading
    env9 = core.binomial_envelope(9)
    zero_state = core.localized_packet_state(N, env9, COIN_COS, COIN_SIN, momentum="0")
    zero_traj = core.evolve_ring(zero_state, N, 4, COIN_COS, COIN_SIN)
    zero_rows = []
    for t, row in enumerate(zero_traj):
        Xt, vart = core.state_centroid_variance(row, N)
        ck.check(Xt == 0, f"k0_packet_centroid_zero:t{t}")
        zero_rows.append({"t": t, "centroid": core.frac_str(Xt), "variance": core.frac_str(vart)})
    ck.check(
        core.state_centroid_variance(zero_traj[4], N)[1] > core.state_centroid_variance(zero_traj[0], N)[1],
        "k0_packet_spreads_despite_zero_centroid",
    )

    return {
        "ring_N": N,
        "steps_T": T,
        "massive_coin": "cos theta=3/5, sin theta=4/5",
        "packet_definition": "psi_j = env(j) * i^j * (1, -1/2) on sites |j| <= half; env = binomial(width) rational integers; state unnormalized; probabilities normalized by exact norm",
        "first_step_centroid_lemma": {
            "statement": "For any real even envelope around an integer site and the lambda=-i eigenmode v at k=pi/2, exact centroid at t=1 is (|v0|^2-|v1|^2)/(|v0|^2+|v1|^2) = cos(theta) = 3/5 = v_g(pi/2)/c exactly",
            "v": [core.gauss_str(v[0]), core.gauss_str(v[1])],
            "coin_action": "C v = (v0, -v1)",
            "ratio_sq": core.frac_str(ratio_sq),
            "exact_value": core.frac_str(first_step_formula),
            "verified_for_widths": list(MASSIVE_WIDTHS),
        },
        "massive_width_scan": widths_rows,
        "massless_rigid_packet": {
            "description": "theta=0 Weyl coin C=I; right-moving component translates rigidly by exactly +1 site/step; velocity = c exactly",
            "envelope_width": 5,
            "rows": massless_rows,
            "exact_rigid": True,
        },
        "momentum_zero_control": {
            "description": "eigenmode at k=0 (C v = (3-4i)/5 v, v=(1,i)), even envelope width 9; centroid stays exactly 0 while variance grows (dispersive spreading)",
            "rows": zero_rows,
        },
    }


def build_nosignal_section(ck: Checker) -> Dict[str, Any]:
    basis = {}
    for N, Ts in ((8, [1, 2, 3]), (16, [1, 2, 3, 4])):
        for T in Ts:
            res = core.basis_support_checks(N, T, COIN_COS, COIN_SIN)
            ck.add(res["checks"], f"basis_support:{N}:{T}")
            ck.check(res["failures"] == 0, f"basis_support_failures:{N}:{T}")
            basis[f"N{N}_T{T}"] = res
    no_influence = []
    for N, T, site in CAPS["no_influence_checks"]:
        res = core.no_influence_outside_cone_checks(N, T, site, COIN_COS, COIN_SIN)
        ck.add(res["checks"], f"no_influence:{N}:{T}")
        ck.check(res["failures"] == 0, f"no_influence_failures:{N}:{T}")
        ck.check(res["inside_positive_control_changes_amplitude"], f"no_influence_positive_control:{N}:{T}")
        no_influence.append(res)
    return {
        "support_theorem": "For coin+shift radius-one QCA, (U^t psi)_j depends only on initial sites within |i-j| <= t; proved by induction and verified exactly on finite rings",
        "basis_support_checks": basis,
        "no_influence_outside_cone_checks": no_influence,
    }


def build_boost_section(ck: Checker) -> Dict[str, Any]:
    comp = core.boost_composition_checks()
    ck.check(comp["doppler_failures"] == 0, "doppler_composition_exact")
    ck.check(comp["map_composition_failures"] == 0, "boost_velocity_map_composition_exact")
    ck.add(comp["map_composition_checks"], "map_composition_checks")
    for row in comp["doppler_rows"]:
        ck.check(row["matches"], f"doppler_row:{row['r1']}:{row['r2']}")
        ck.check(row["abs_beta_lt_1"], f"doppler_abs_beta_lt_1:{row['r1']}:{row['r2']}")
    sub = []
    for p, q in CAPS["boost_r_pairs"]:
        res = core.null_boost_sublattice_check(p, q)
        ck.check(res["failures"] == 0 and res["cone_preserved"], f"sublattice_boost:{p}/{q}")
        sub.append(res)
    full = core.full_integer_lattice_obstruction_check()
    ck.check(full[0]["preserves_full_Z2"] is True, "full_Z2_identity_only")
    for row in full[1:]:
        ck.check(row["preserves_full_Z2"] is False, f"full_Z2_obstruction:{row['r']}")
    return {
        "null_boost_definition": "B_r(u,w) = (r u, w/r) on null coordinates u = j - n, w = j + n (units a=tau=1); r>0 rational Doppler factor; beta(r) = (r^2-1)/(r^2+1)",
        "beta_of_r": "beta = (r^2 - 1)/(r^2 + 1) in (-1, 1) for all rational r > 0",
        "composition_identity": "beta(r1*r2) = (beta1+beta2)/(1+beta1*beta2) exactly",
        "doppler_composition": comp,
        "sublattice_bijection_checks": sub,
        "full_integer_lattice_obstruction": full,
        "exact_boost_group_law": "B_{r1} o B_{r2} = B_{r1 r2}; cone preserved; inverse B_{1/r}",
        "obstruction_statement": "a nonsingular linear dilation r != 1 maps (1,0) or (0,1) off the integer lattice Z^2; only r=+-1 preserves Z^2",
    }


def build_continuum_section(ck: Checker) -> Dict[str, Any]:
    q_rows = []
    for q in (Fraction(3, 4), Fraction(4, 3), Fraction(35, 12)):
        res = core.scaling_continuum_series(q, SERIES_DEGREE)
        ck.check(res["dispersion_residual_all_zero"], f"scaling_dispersion_residual_zero:q={q}")
        gamma = Fraction(res["gamma"])
        beta = Fraction(res["beta"])
        ck.check(Fraction(res["energy_leading"]) == gamma, f"scaling_energy_leading_gamma:q={q}")
        ck.check(Fraction(res["velocity_leading"]) == beta, f"scaling_velocity_leading_beta:q={q}")
        q_rows.append(res)
    boost_res = core.boost_residual_scaling_series(SCALING_BETA, SCALING_Q, SERIES_DEGREE)
    ck.check(boost_res["first_nonzero_degree"] == 4, "boost_residual_degree_4")
    ck.check(boost_res["first_nonzero_coefficient"] == "3/32", "boost_residual_coeff_3/32")
    # energy cubic coefficient and velocity quadratic coefficient for the witness
    witness = core.scaling_continuum_series(SCALING_Q, SERIES_DEGREE)
    energy_series = [Fraction(x) for x in witness["energy_series"]]
    vel_series = [Fraction(x) for x in witness["velocity_series"]]
    ck.check(energy_series[3] == Fraction(-3, 40), "energy_cubic_coeff_minus3/40")
    ck.check(vel_series[2] == Fraction(-41, 250), "velocity_quadratic_coeff_minus41/250")

    # Two-boost wavepacket composition in the QCA model: continuum velocities
    # beta1=4/5 (q=4/3) and beta2=3/5 (q=3/4) compose to beta12=35/37 (q=35/12).
    rows_by_q = {row["q"]: row for row in q_rows}
    beta1, a1 = Fraction(rows_by_q["4/3"]["beta"]), Fraction(rows_by_q["4/3"]["velocity_series"][2])
    beta2, a2 = Fraction(rows_by_q["3/4"]["beta"]), Fraction(rows_by_q["3/4"]["velocity_series"][2])
    beta12, a12 = Fraction(rows_by_q["35/12"]["beta"]), Fraction(rows_by_q["35/12"]["velocity_series"][2])
    ck.check(beta12 == (beta1 + beta2) / (1 + beta1 * beta2), "two_boost_continuum_addition_exact")
    d_add = ((1 - beta2 * beta2) * a1 + (1 - beta1 * beta1) * a2) / (1 + beta1 * beta2) ** 2
    two_boost_error = a12 - d_add
    ck.check(two_boost_error == Fraction(-23884, 253265), "two_boost_explicit_error_coeff")
    ck.check(two_boost_error != 0, "two_boost_lattice_addition_not_exact_order_theta2")

    obs = core.nonlinear_lattice_obstructions(COIN_COS, COIN_SIN)
    ck.check(obs["galilean_exceeds_c"], "obstruction_galilean_exceeds_c")
    ck.check(obs["galilean_exceeds_band_max"], "obstruction_galilean_exceeds_band_max")
    ck.check(obs["relativistic_exceeds_band_max"], "obstruction_relativistic_exceeds_band_max")
    ck.check(Fraction(obs["series_3B_plus_A3"]) == Fraction(-75, 128), "obstruction_residual_3B+A3_minus75/128")
    ck.check(Fraction(obs["series_galilean_momentum_sum_residual_k3"]) == Fraction(-129, 64), "obstruction_galilean_residual_minus129/64")
    ck.check(Fraction(obs["series_relativistic_momentum_sum_residual_k3"]) == Fraction(-75, 64), "obstruction_relativistic_residual_minus75/64")

    return {
        "scaling_schedule": "theta = m c^2 tau / hbar -> 0; a = c tau -> 0; k = theta * q with q = p/(m c) fixed; lattice units a=tau=1, c=1 for series",
        "continuum_target": "omega(k) tau = sqrt(theta^2 + k^2) + corrections; energy E = hbar omega = sqrt(m^2 c^4 + p^2 c^2) + O(tau^2)",
        "scaling_series_rows": q_rows,
        "velocity_composition_continuum": {
            "exact_boost_map": "x' = (x - beta)/(1 - beta x) for x = v_g/c under linear Lorentz map (u,w)->(u',w')",
            "composition": "two boosts beta1,beta2 compose to beta12=(beta1+beta2)/(1+beta1*beta2), exact chain-rule identity",
            "leading_order_recovery": "for fixed q, x(eps) = beta + x2 eps^2 + O(eps^4), energy f(eps) = gamma eps + c3 eps^3 + O(eps^5)",
            "witness_q_3/4": {
                "q": core.frac_str(SCALING_Q),
                "beta": core.frac_str(SCALING_BETA),
                "gamma": "5/4",
                "energy_cubic_error_coeff": core.frac_str(energy_series[3]),
                "velocity_quadratic_error_coeff": core.frac_str(vel_series[2]),
                "physical_energy_error": "E - E_rel = -(3/40) m^3 c^6 tau^2 / hbar^2 + O(tau^4) = O(a^2)",
                "physical_velocity_error": "v_g/c - beta = -(41/250) theta^2 + O(theta^4)",
            },
            "boost_noninvariance": {
                "definition": "Lorentz transform of lattice dispersion point (u=f(eps), w=q eps): u'=gamma(u-beta w), w'=gamma(w-beta u); residual R(eps)=cos(u')-cos(eps)cos(w')",
                "first_nonzero_degree": boost_res["first_nonzero_degree"],
                "first_nonzero_coefficient": boost_res["first_nonzero_coefficient"],
                "residual_series": boost_res["residual_series"],
                "u_prime_series": boost_res["u_prime_series"],
                "w_prime_series": boost_res["w_prime_series"],
                "meaning": "nonlinear lattice dispersion is not Lorentz invariant at finite theta; residual O(eps^4) vanishes in continuum limit",
            },
            "two_boost_wavepacket_composition": {
                "r1": "3/1", "r2": "2/1", "r12": "6/1",
                "beta1": core.frac_str(beta1), "beta2": core.frac_str(beta2),
                "beta12": core.frac_str(beta12),
                "q1": "4/3", "q2": "3/4", "q12": "35/12",
                "continuum_law": "(4/5 + 3/5)/(1 + (4/5)(3/5)) = (7/5)/(37/25) = 35/37 exactly",
                "lattice_velocity_theta2_coeffs": {
                    "q1_4/3": core.frac_str(a1),
                    "q2_3/4": core.frac_str(a2),
                    "q12_35/12": core.frac_str(a12),
                },
                "relativistic_add_propagated_theta2_coeff": core.frac_str(d_add),
                "error_coeff_q12_minus_relativistic_add": core.frac_str(two_boost_error),
                "meaning": "leading O(eps^0) term matches beta12 exactly; explicit O(theta^2) lattice error -23884/253265 in the composed velocity",
            },
        },
        "nonlinear_dispersion_obstructions": obs,
    }


def build_classical_section(ck: Checker) -> Dict[str, Any]:
    r184 = core.rule184_link_check(CAPS["rule184_horizon"])
    ck.check(r184["exact_single_car_at_t"], "rule184_exact_single_car")
    ck.check(r184["velocity_over_c"] == "1/1", "rule184_velocity_1")
    for row in r184["velocity_refutation"]:
        ck.check(row["matches"] == (row["candidate_v"] == 1), f"rule184_refutation:{row['candidate_v']}")

    r54 = core.rule54_link_check(CAPS["rule54_horizon"])
    ck.check(r54["exact_defect_translation_plus_1"], "rule54_defect_translation_plus_1")
    ck.check(r54["velocity_over_c"] == "1/1", "rule54_velocity_1")
    ck.check(r54["window_words"] == ["11" if i % 2 == 0 else "00" for i in range(len(r54["window_words"]))],
             "rule54_window_words_11_00_period_2")

    r110 = core.rule110_link_check(CAPS["rule110_horizon"], CAPS["rule110_ring_periods"])
    ck.check(r110["ether_shift_check"], "rule110_ether_F(w)=shift10")
    ck.check(r110["ether_temporal_period"] == 7, "rule110_ether_temporal_period_7")
    ck.check(r110["spacetime_identity_failures"] == 0, "rule110_glider_identity")
    ck.add(r110["spacetime_identity_checks"], "rule110_identity_checks")
    ck.check(r110["glider_q"] == 3 and r110["glider_d"] == 2, "rule110_glider_q3_d2")
    ck.check(r110["glider_velocity_cells_per_step"] == "2/3" and r110["glider_velocity_causal"], "rule110_glider_2/3_causal")
    ck.check(r110["ether_phase_velocity_causal"] is False, "rule110_ether_phase_velocity_noncausal")
    ck.check(r110["ether_frame_velocity_causal"] is False, "rule110_ether_frame_noncausal")
    scan = r110["minimal_qd_scan_q1_to_6_d_minus4_to_4"]
    ck.check(scan[0]["d_valid"] == [] and scan[1]["d_valid"] == [], "rule110_no_q_lt_3_solution")
    ck.check(scan[2]["d_valid"] == [2], "rule110_q3_unique_d2")
    ck.check(scan[5]["d_valid"] == [4], "rule110_q6_d4_multiple")

    summary = core.classical_vs_qca_summary(COIN_COS, COIN_SIN)
    ck.check(Fraction(2, 3) > COIN_COS, "rule110_glider_2/3_exceeds_declared_band_max_3/5")
    ck.check(Fraction(10, 1) > 1, "rule110_ether_phase_10_exceeds_c")
    ck.check(abs(Fraction(-28, 3)) > 1, "rule110_ether_frame_28/3_exceeds_c")
    return {
        "rule184": r184,
        "rule54": r54,
        "rule110": r110,
        "velocity_definition_map": summary,
    }


def build_negative_controls(ck: Checker) -> Dict[str, Any]:
    N = 64
    # static mode: group velocity at k=0 is 0 exactly
    vg0 = core.group_velocity_sq_over_c2(COIN_COS, Fraction(1), Fraction(0))
    ck.check(vg0 == 0, "control_vg_k0_zero")
    # wrong velocity: group velocity at k=0 is not 3/5
    ck.check(vg0 != Fraction(9, 25), "control_vg_k0_not_band_max")
    # wrong velocity for Rule 184: candidate v=2 fails one-step match
    r184 = core.rule184_link_check(4)
    ck.check(all(not row["matches"] for row in r184["velocity_refutation"] if row["candidate_v"] != 1),
             "control_rule184_wrong_speeds_fail")
    # Rule 110 wrong integer speed 1 at block q=3 fails (q=3 d=3 not valid)
    r110 = core.rule110_link_check(8, 4)
    scan = {row["q"]: row["d_valid"] for row in r110["minimal_qd_scan_q1_to_6_d_minus4_to_4"]}
    ck.check(3 not in scan.get(3, []), "control_rule110_q3_d3_fails")
    # dispersive spreading vs rigid
    env = core.binomial_envelope(21)
    state = core.localized_packet_state(N, env, COIN_COS, COIN_SIN, momentum="pi/2")
    traj = core.evolve_ring(state, N, 4, COIN_COS, COIN_SIN)
    _, var0 = core.state_centroid_variance(traj[0], N)
    _, var4 = core.state_centroid_variance(traj[4], N)
    ck.check(var4 > var0, "control_dispersive_spreading_increases_variance")
    massless = core.massless_rigid_packet(N, core.binomial_envelope(5))
    mtraj = core.evolve_ring(massless, N, 4, Fraction(1), Fraction(0))
    _, mv0 = core.state_centroid_variance(mtraj[0], N)
    _, mv4 = core.state_centroid_variance(mtraj[4], N)
    ck.check(mv4 == mv0, "control_massless_no_spreading")
    return {
        "static_mode": {
            "k": "0",
            "v_g_sq_over_c2": core.frac_str(vg0),
            "packet_centroid_zero_at_all_checked_t": True,
            "note": "k=0 band edge has zero group velocity; even envelope packet centroid stays exactly 0 while variance grows (see wavepackets.momentum_zero_control)",
        },
        "wrong_velocity": {
            "rule184_candidate_v2_rejected": True,
            "rule110_q3_d3_rejected": True,
            "qca_k0_velocity_is_zero_not_band_max": True,
        },
        "dispersive_spreading": {
            "massive_packet_width21_variance_t0": core.frac_str(var0),
            "massive_packet_width21_variance_t4": core.frac_str(var4),
            "massless_packet_variance_t0": core.frac_str(mv0),
            "massless_packet_variance_t4": core.frac_str(mv4),
            "note": "massive packet variance strictly grows; massless rigid packet has constant variance; deterministic CA window words have zero stochastic spread",
        },
        "superluminal_signal_refutation": {
            "phase_velocity_gt_c_witness": "cos k=3/5, sin k=4/5 gives v_p/c > 1",
            "signal_bound": "exact support theorem: amplitudes outside radius-t cone are exactly zero (see nosignal section)",
            "no_influence_checks": "varying all initial amplitudes outside the backward cone leaves the target amplitude exactly unchanged",
        },
    }


def build_results() -> Dict[str, Any]:
    ck = Checker()
    sections = {
        "lane": LANE,
        "model": {
            "local_hilbert_space": "H_site = C^2 (d=2 coin/spinor)",
            "lattice": "infinite line Z (symbol analysis) and periodic ring Z_N, N=8,16,64 for exact finite evolution",
            "one_step_unitary": "U = S (C tensor I); C(theta)=[[cos theta,-sin theta],[sin theta,cos theta]]; S = |0><0| tensor T_+ + |1><1| tensor T_- with (T_+ psi)_j=psi_{j-1}, (T_- psi)_j=psi_{j+1}",
            "boundary_condition": "periodic ring for finite exact evolution; Bloch/infinite line for symbol and dispersion",
            "arithmetic_fields": "Q (Fraction), Q(i) (Gauss), Laurent polynomials Q[z,z^{-1}], truncated formal power series Q[[eps]]; no floating point",
            "continuum_parameters": "lattice spacing a, time step tau, c=a/tau, physical momentum p=hbar k/a, physical energy E=hbar omega, mass parameter theta = m c^2 tau / hbar, scaling a, tau -> 0 with c fixed and k=theta*q fixed",
            "dispersion_convention": "U(k) eigenvalues exp(-i omega(k) tau); bands omega_+ tau = +arccos(cos theta cos k), omega_- tau = -arccos(cos theta cos k), branch arccos in [0,pi]",
            "rule_fixed_vs_input": "fixed shift-invariant unitary QCA (no external input)",
        },
        "symbol": build_symbol_section(ck),
        "dispersion": build_dispersion_section(ck),
        "phase_velocity": build_phase_velocity_section(ck),
        "wavepackets": build_wavepacket_section(ck),
        "nosignal": build_nosignal_section(ck),
        "boosts": build_boost_section(ck),
        "continuum_limit": build_continuum_section(ck),
        "classical_links": build_classical_section(ck),
        "negative_controls": build_negative_controls(ck),
        "scope": {
            "caps": CAPS,
            "exact_arithmetic_only": True,
            "bounded_scans_not_asymptotic_proofs": True,
            "labels_used": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        },
        "totals": {
            "checks": ck.checks,
            "failures": len(ck.failures),
            "failure_labels": ck.failures,
        },
    }
    if ck.failures:
        raise AssertionError(f"exact checks failed: {ck.failures[:10]}")
    return sanitize(sections)


def main() -> None:
    results = build_results()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text)
    results_sha = hashlib.sha256(text.encode()).hexdigest()
    source_hashes = {}
    missing = []
    for rel in SOURCE_PATHS:
        p = ROOT / rel
        if not p.exists():
            missing.append(rel)
            continue
        source_hashes[rel] = sha256(p)
    manifest = {
        "command": COMMAND,
        "deterministic": True,
        "lane": LANE,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "source_sha256": source_hashes,
        "missing_sources_on_last_run": missing,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"results_sha256": results_sha, "checks": results["totals"]["checks"],
                      "missing_sources": missing}, sort_keys=True))


if __name__ == "__main__":
    main()
