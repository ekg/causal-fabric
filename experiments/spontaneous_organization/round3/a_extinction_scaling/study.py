#!/usr/bin/env python3
"""Generate exact Round 3 A6 results into ``data/results.json``.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 study.py

All exact values use ``Fraction``; floats are explicitly labelled
``decimal_approx`` (decimal renderings) or ``numeric_diagnostic``.
"""
from __future__ import annotations

import json
import math
import sys
from decimal import Decimal, getcontext
from fractions import Fraction as F
from pathlib import Path
from typing import Any, Dict, List

import sympy as sp

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import models as M  # noqa: E402

getcontext().prec = 40
DATA_DIR = HERE / "data"


def exact(x: F) -> Dict[str, int]:
    return M.fraction_to_json(x)


def dec(x, digits: int = 12) -> str:
    """Deterministic decimal approximation (not load-bearing)."""
    if isinstance(x, Decimal):
        d = x
    elif isinstance(x, F):
        d = Decimal(x.numerator) / Decimal(x.denominator)
    else:
        d = Decimal(str(x))
    if d == 0:
        return "0"
    return f"{d:.{digits}g}"


def frac_dec(x: F, digits: int = 12) -> str:
    return dec(Decimal(x.numerator) / Decimal(x.denominator), digits)


def monomial_study() -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    lambdas = [F(1, 2), F(1), F(2)]
    n_list = [4, 8, 16]
    for alpha in (0, 1, 2):
        for beta in (0, 1, 2):
            gamma = alpha - beta
            for lam in lambdas:
                cls = M.monomial_class(alpha, beta, lam)
                for n in n_list:
                    e1 = M.monomial_expected(n, alpha, beta, lam, 1)
                    e1_ps = M.monomial_product_sum(n, alpha, beta, lam, 1)
                    e1_cl = M.monomial_e1_closed(n, alpha, beta, lam, 1)
                    rows.append(
                        {
                            "alpha": alpha,
                            "beta": beta,
                            "gamma": gamma,
                            "lambda": str(lam),
                            "n": n,
                            "class": cls,
                            "E1_exact": exact(e1),
                            "E1_decimal_approx": frac_dec(e1),
                            "formula_identities_agree": bool(e1 == e1_ps == e1_cl),
                        }
                    )
    # Critical lambda=1 closed identities
    identities = []
    for n in (4, 8, 16):
        identities.append(
            {
                "n": n,
                "alpha=beta=1_E1_exact": exact(M.harmonic(n)),
                "alpha=beta=1_E1_decimal_approx": frac_dec(M.harmonic(n)),
                "alpha=beta=0_E1_exact": exact(F(n)),
                "alpha=beta=0_E1_decimal_approx": frac_dec(F(n)),
                "alpha=beta=2_E1_exact": exact(
                    M.monomial_expected(n, 2, 2, 1, 1)
                ),
                "alpha=beta=2_E1_decimal_approx": frac_dec(
                    M.monomial_expected(n, 2, 2, 1, 1)
                ),
            }
        )
    return {"definition": "b_k=rho*k^alpha (k<n), b_n=0; d_k=delta*k^beta", "rows": rows, "critical_identities": identities}


def subcritical_limit_study() -> Dict[str, Any]:
    """Exact finite values and corrected n->infinity limits for gamma=0, lambda<1.

    For gamma=0 (alpha=beta) and 0<lambda<1:

        E_1(n) = (1/delta) * sum_{j=1}^n lambda**(j-1) / j**alpha
               -> (1/(delta*lambda)) * Li_alpha(lambda).

    The factor 1/lambda is required (Li_alpha(lambda) = sum_{j>=1}
    lambda**j / j**alpha).  At alpha=beta=0, delta=1, lambda=1/2 the exact
    finite values are E_1(n) = 2*(1-2^{-n}) -> 2, not 1.
    """
    lam = F(1, 2)
    delta = F(1)
    rows: List[Dict[str, Any]] = []
    for alpha in (0, 1, 2):
        limit_expr = M.monomial_subcritical_limit(alpha, lam, delta)
        limit_simplified = sp.simplify(sp.expand_func(limit_expr))
        limit_dec = sp.N(limit_simplified, 30)
        limit_exact = (
            exact(M.monomial_zero_exponent_limit(lam, delta))
            if alpha == 0
            else None
        )
        for n in (4, 8, 16, 32, 64):
            e1 = M.monomial_expected(n, alpha, alpha, lam, delta)
            rows.append(
                {
                    "alpha": alpha,
                    "beta": alpha,
                    "gamma": 0,
                    "lambda": str(lam),
                    "delta": str(delta),
                    "n": n,
                    "E1_exact": exact(e1),
                    "E1_decimal_approx": frac_dec(e1),
                    "limit_formula": "(1/(delta*lambda))*Li_alpha(lambda)",
                    "limit_symbolic": str(limit_simplified),
                    "limit_exact": limit_exact,
                    "limit_decimal_approx": str(limit_dec),
                }
            )
    return {
        "definition": (
            "gamma=0 (alpha=beta), 0<lambda<1: "
            "E_1(n)=(1/delta)*sum_{j=1}^n lambda^{j-1}/j^alpha"
        ),
        "correct_limit": "(1/(delta*lambda))*Li_alpha(lambda)",
        "note": (
            "The 1/lambda factor is required: Li_alpha(lambda)="
            "sum_{j>=1} lambda^j/j^alpha. At alpha=beta=0, delta=1, "
            "lambda=1/2 the limit is 2 (E_1(n)=2(1-2^{-n})), not 1."
        ),
        "rows": rows,
    }


def initial_law_boundary_study() -> Dict[str, Any]:
    """Exact complete-graph critical-threshold contrast: one seed vs full occupancy.

    At matched budget B=1 (b=1, delta=1), beta=1/(n-1) and
    lambda_B=beta*n=n/(n-1)->1.  The infinite-n classes are single-seed
    ~(1/2)log n and macroscopic-occupancy Theta(sqrt(n)) (Doering et al.
    Eq. (21); Ball et al. Lemma 3).  The exact finite-n rows illustrate that
    critical scaling is indexed by the initial distribution.
    """
    rows: List[Dict[str, Any]] = []
    for n in (8, 16, 32, 64):
        beta = F(1, n - 1)
        e1 = M.complete_expected(n, beta, 1, 1)
        eall = M.complete_expected(n, beta, 1, n)
        rows.append(
            {
                "geometry": "complete",
                "n": n,
                "matched_B": "1",
                "beta_exact": exact(beta),
                "beta_decimal_approx": frac_dec(beta),
                "lambda_B_exact": str(beta * n),
                "E_single_seed_exact": exact(e1),
                "E_single_seed_decimal_approx": frac_dec(e1),
                "E_all_infected_exact": exact(eall),
                "E_all_infected_decimal_approx": frac_dec(eall),
                "ratio_all_over_single_decimal_approx": frac_dec(eall / e1),
            }
        )
    return {
        "definition": (
            "complete graph K_n at matched critical-threshold budget B=1, "
            "beta=1/(n-1), delta=1; lambda_B=beta*n=n/(n-1)->1"
        ),
        "interpretation": (
            "Initial-law boundary: critical scaling is not a function of b alone "
            "(single-seed asymptotically (1/2)log n vs macroscopic/full occupancy "
            "Theta(sqrt(n)); Doering et al. Eq. (21), Ball et al. Lemma 3). "
            "Finite-n B=1 has lambda_B>1 and is an exact finite-size illustration."
        ),
        "rows": rows,
    }


def basal_study() -> Dict[str, Any]:
    rows = []
    for lam in (F(1, 2), F(1), F(2)):
        for m_basal in (1, 2, 3):
            for n in (8, 16):
                e1 = M.basal_expected(n, lam, m_basal, 1)
                ep = M.basal_expected_product(n, lam, m_basal)
                row = {
                    "lambda": str(lam),
                    "m_basal": m_basal,
                    "n": n,
                    "E1_exact": exact(e1),
                    "E1_decimal_approx": frac_dec(e1),
                    "product_form_agrees": bool(e1 == ep),
                }
                if lam == 1:
                    closed = M.basal_critical_closed(n, m_basal)
                    row["critical_closed_form_exact"] = exact(closed)
                    row["critical_closed_form_agrees"] = bool(closed == e1)
                    row["class"] = "critical_polynomial_degree_m"
                elif lam < 1:
                    row["class"] = "bounded_subcritical_all_m"
                else:
                    row["class"] = "exponential_supercritical_all_m"
                rows.append(row)
    return {"definition": "b_k=lambda*k+m (k<n), b_n=0; d_k=k", "rows": rows}


def _seed_orbit_values(chain: M.GraphChain, table: Dict[int, F]) -> List[Dict[str, Any]]:
    out = []
    for v in range(chain.n):
        o = chain.oid[1 << v]
        out.append({"vertex": v, "orbit": o, "E_exact": exact(table[o]), "E_decimal_approx": frac_dec(table[o])})
    return out


def geometry_study() -> Dict[str, Any]:
    budgets = [F(1, 2), F(1), F(2), F(4)]
    # exact graph quotient geometries
    graph_specs = {
        "ring": {
            "n_list": [6, 8, 10],
            "edges": M.graph_edges_ring,
            "gens": M.graph_gens_ring,
        },
        "path": {
            "n_list": [6, 8],
            "edges": M.graph_edges_path,
            "gens": M.graph_gens_path,
        },
        "grid2x3": {
            "n_list": [6],
            "edges": lambda n: M.graph_edges_grid_2x3(),
            "gens": lambda n: M.graph_gens_grid_2x3(),
        },
    }
    rows: List[Dict[str, Any]] = []
    orbits_info: Dict[str, Any] = {}

    for gname, spec in graph_specs.items():
        for n in spec["n_list"]:
            edges = spec["edges"](n) if gname == "grid2x3" else spec["edges"](n)
            gens = spec["gens"](n) if gname == "grid2x3" else spec["gens"](n)
            chain = M.GraphChain(n, edges, gens)
            m_edges = chain.m_edges
            orbits_info[f"{gname}_n{n}"] = {
                "n": n,
                "m_edges": m_edges,
                "orbit_count_including_empty": len(chain.repmask),
                "transient_orbits": len(chain.transient),
                "avg_degree_exact": str(F(2 * m_edges, n)),
            }
            for B in budgets:
                beta = M.matched_beta(B, m_edges, n)
                B_check = M.matcher_budget(beta, m_edges, n)
                res = chain.solve(beta, 1)
                time = res["time"]
                uniform = chain.uniform_single_seed(time)
                allv = chain.all_infected(time)
                rows.append(
                    {
                        "geometry": gname,
                        "n": n,
                        "m_edges": m_edges,
                        "matched_B": str(B),
                        "beta_exact": exact(beta),
                        "beta_decimal_approx": frac_dec(beta),
                        "matched_B_check_exact": exact(B_check),
                        "matched_B_check_ok": bool(B_check == B),
                        "E_uniform_single_seed_exact": exact(uniform),
                        "E_uniform_single_seed_decimal_approx": frac_dec(uniform),
                        "E_all_infected_exact": exact(allv),
                        "E_all_infected_decimal_approx": frac_dec(allv),
                        "single_seed_values": _seed_orbit_values(chain, time),
                    }
                )

    # complete graph (count-lumped exact BD)
    for n in (6, 8, 10, 12, 16):
        m_edges = n * (n - 1) // 2
        orbits_info[f"complete_n{n}"] = {
            "n": n,
            "m_edges": m_edges,
            "orbit_count_including_empty": n + 1,
            "transient_orbits": n,
            "avg_degree_exact": str(F(2 * m_edges, n)),
        }
        for B in budgets:
            beta = M.matched_beta(B, m_edges, n)
            B_check = M.matcher_budget(beta, m_edges, n)
            e1 = M.complete_expected(n, beta, 1, 1)
            eall = M.complete_expected(n, beta, 1, n)
            rows.append(
                {
                    "geometry": "complete",
                    "n": n,
                    "m_edges": m_edges,
                    "matched_B": str(B),
                    "beta_exact": exact(beta),
                    "beta_decimal_approx": frac_dec(beta),
                    "matched_B_check_exact": exact(B_check),
                    "matched_B_check_ok": bool(B_check == B),
                    "E_uniform_single_seed_exact": exact(e1),
                    "E_uniform_single_seed_decimal_approx": frac_dec(e1),
                    "E_all_infected_exact": exact(eall),
                    "E_all_infected_decimal_approx": frac_dec(eall),
                }
            )

    # star graph exact lumped chain (N leaves, total n=N+1)
    for n in (6, 8, 10, 12, 16):
        N = n - 1
        m_edges = N
        orbits_info[f"star_n{n}"] = {
            "n": n,
            "N_leaves": N,
            "m_edges": m_edges,
            "orbit_count_including_empty": 2 * N + 2,
            "transient_orbits": 2 * N + 1,
            "avg_degree_exact": str(F(2 * m_edges, n)),
        }
        for B in budgets:
            beta = M.matched_beta(B, m_edges, n)
            B_check = M.matcher_budget(beta, m_edges, n)
            st = M.StarChain(N)
            res = st.solve(beta, 1)
            time = res["time"]
            uniform = st.uniform_single_seed(time)
            allv = st.all_infected(time)
            rows.append(
                {
                    "geometry": "star",
                    "n": n,
                    "N_leaves": N,
                    "m_edges": m_edges,
                    "matched_B": str(B),
                    "beta_exact": exact(beta),
                    "beta_decimal_approx": frac_dec(beta),
                    "matched_B_check_exact": exact(B_check),
                    "matched_B_check_ok": bool(B_check == B),
                    "E_uniform_single_seed_exact": exact(uniform),
                    "E_uniform_single_seed_decimal_approx": frac_dec(uniform),
                    "E_all_infected_exact": exact(allv),
                    "E_all_infected_decimal_approx": frac_dec(allv),
                    "E_hub_seed_exact": exact(time[(1, 0)]),
                    "E_hub_seed_decimal_approx": frac_dec(time[(1, 0)]),
                    "E_leaf_seed_exact": exact(time[(0, 1)]),
                    "E_leaf_seed_decimal_approx": frac_dec(time[(0, 1)]),
                }
            )

    ues_rows = []
    for n in (6, 8):
        # ring
        ch = M.GraphChain(n, M.graph_edges_ring(n), M.graph_gens_ring(n))
        res = ch.solve(1, 1, want_events=True)
        ues_rows.append(
            {
                "geometry": "ring",
                "n": n,
                "E_uniform_single_seed_events_exact": exact(ch.uniform_single_seed(res["events"])),
                "E_uniform_single_seed_events_decimal_approx": frac_dec(ch.uniform_single_seed(res["events"])),
                "E_all_infected_events_exact": exact(ch.all_infected(res["events"])),
                "E_all_infected_events_decimal_approx": frac_dec(ch.all_infected(res["events"])),
            }
        )
        # path
        ch = M.GraphChain(n, M.graph_edges_path(n), M.graph_gens_path(n))
        res = ch.solve(1, 1, want_events=True)
        ues_rows.append(
            {
                "geometry": "path",
                "n": n,
                "E_uniform_single_seed_events_exact": exact(ch.uniform_single_seed(res["events"])),
                "E_uniform_single_seed_events_decimal_approx": frac_dec(ch.uniform_single_seed(res["events"])),
                "E_all_infected_events_exact": exact(ch.all_infected(res["events"])),
                "E_all_infected_events_decimal_approx": frac_dec(ch.all_infected(res["events"])),
            }
        )
        # star
        st = M.StarChain(n - 1)
        res = st.solve(1, 1, want_events=True)
        ues_rows.append(
            {
                "geometry": "star",
                "n": n,
                "E_uniform_single_seed_events_exact": exact(st.uniform_single_seed(res["events"])),
                "E_uniform_single_seed_events_decimal_approx": frac_dec(st.uniform_single_seed(res["events"])),
                "E_all_infected_events_exact": exact(st.all_infected(res["events"])),
                "E_all_infected_events_decimal_approx": frac_dec(st.all_infected(res["events"])),
            }
        )
        # complete
        e1ev = M.complete_expected_events(n, 1)
        eallev = M.complete_expected_events(n, n)
        ues_rows.append(
            {
                "geometry": "complete",
                "n": n,
                "E_uniform_single_seed_events_exact": exact(e1ev),
                "E_uniform_single_seed_events_decimal_approx": frac_dec(e1ev),
                "E_all_infected_events_exact": exact(eallev),
                "E_all_infected_events_decimal_approx": frac_dec(eallev),
            }
        )
        # grid only n=6
        if n == 6:
            ch = M.GraphChain(6, M.graph_edges_grid_2x3(), M.graph_gens_grid_2x3())
            res = ch.solve(1, 1, want_events=True)
            ues_rows.append(
                {
                    "geometry": "grid2x3",
                    "n": 6,
                    "E_uniform_single_seed_events_exact": exact(ch.uniform_single_seed(res["events"])),
                    "E_uniform_single_seed_events_decimal_approx": frac_dec(ch.uniform_single_seed(res["events"])),
                    "E_all_infected_events_exact": exact(ch.all_infected(res["events"])),
                    "E_all_infected_events_decimal_approx": frac_dec(ch.all_infected(res["events"])),
                }
            )
    return {
        "budget_definition": (
            "B = 2*beta*m_edges/n = average potential renewal rate per node "
            "(equals expected initial total activation rate from a uniformly "
            "random single active seed); matched beta = B*n/(2*m_edges)"
        ),
        "matched_budget_rows": rows,
        "orbits_info": orbits_info,
        "ues_unit_rate_rows": ues_rows,
    }


def numeric_diagnostics() -> Dict[str, Any]:
    """Explicitly numeric (floating point) cross-checks; not load-bearing."""
    out: Dict[str, Any] = {"label": "numeric_diagnostic_float_not_exact"}

    # (a) Reproduce Ball-Britton-Neal / Doering SIS large-n classes in the
    # homogeneous SIS convention alpha(k)=lam*k*(n-k)/n, d_k=k.
    ball = []
    for lam in (0.5, 1.0, 2.0):
        for n in (16, 64, 256):
            u = [0.0] * (n + 1)
            u[n] = 1.0 / n
            for k in range(n - 1, 0, -1):
                u[k] = 1.0 / k + (lam * (n - k) / n) * u[k + 1]
            e1 = u[1]
            if lam < 1:
                ref = -math.log(1 - lam) / lam
                ref_label = "subcritical limit -log(1-lam)/lam"
            elif lam == 1:
                ref = 0.5 * math.log(n)
                ref_label = "critical asymptotic 0.5*log(n)"
            else:
                g = math.log(lam) - 1.0 + 1.0 / lam
                ref = math.sqrt(2 * math.pi) / (lam - 1) * math.exp(g * n) / math.sqrt(n)
                ref_label = "supercritical asymptotic sqrt(2pi)/(lam-1)*exp(g n)/sqrt(n)"
            ball.append(
                {
                    "lambda": lam,
                    "n": n,
                    "E1_float": e1,
                    "prior_art_reference_float": ref,
                    "prior_art_reference_label": ref_label,
                    "ratio_E1_over_ref": (e1 / ref) if ref != 0 else None,
                }
            )
    out["ball_doering_sis_reproduction"] = ball

    # (b) Star exponential log-rate diagnostic from exact small-n values
    # (values read from geometry table, recalculated here as floats only for log).
    st_rows = []
    for n in (6, 8, 10, 12, 16):
        N = n - 1
        st = M.StarChain(N)
        for B in (F(2), F(4)):
            beta = M.matched_beta(B, n - 1, n)
            lam = float(beta)
            res = st.solve(beta, 1)
            eall = float(st.all_infected(res["time"]))
            c_lam = 2.0 * math.log(1.0 + lam) - math.log(1.0 + 2.0 * lam)
            st_rows.append(
                {
                    "n": n,
                    "N_leaves": N,
                    "matched_B": str(B),
                    "beta_float": lam,
                    "E_all_float": eall,
                    "log_E_all_over_N_float": math.log(eall) / N,
                    "jo_c_lambda_float": c_lam,
                    "note": "small-n finite-size diagnostic; Jo theorem is large-N",
                }
            )
    out["star_log_rate_diagnostic"] = st_rows

    # (c) Exact complete-graph matched-budget values n<=16 are in the tables;
    # provide a float trend of E_uniform for star vs ring at B=4 for orientation.
    return out


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Any] = {
        "meta": {
            "task": "Round 3 A6 damage/renewal geometry lifetime scaling",
            "exact_arithmetic": "fractions.Fraction and sympy QQ DomainMatrix",
            "numeric_fields_labelled": "decimal_approx fields are decimal renderings; numeric_diagnostics are float-only",
            "no_randomness": True,
        },
        "monomial": monomial_study(),
        "subcritical_limit_checks": subcritical_limit_study(),
        "initial_law_boundary": initial_law_boundary_study(),
        "basal": basal_study(),
        "geometry": geometry_study(),
        "numeric_diagnostics": numeric_diagnostics(),
    }
    path = DATA_DIR / "results.json"
    path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {path}")
    # concise summary
    bad = 0
    for r in results["monomial"]["rows"]:
        if not r["formula_identities_agree"]:
            bad += 1
    for r in results["basal"]["rows"]:
        if not r["product_form_agrees"] or (r["lambda"] == "1" and not r["critical_closed_form_agrees"]):
            bad += 1
    for r in results["geometry"]["matched_budget_rows"]:
        if not r["matched_B_check_ok"]:
            bad += 1
    print("self-consistency failures:", bad)


if __name__ == "__main__":
    main()
