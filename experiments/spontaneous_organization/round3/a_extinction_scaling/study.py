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


def star_bridge_study() -> Dict[str, Any]:
    """Exact single-seed bridge probabilities for the star (auditor correction).

    q(N,K,lambda) is the exact probability, from hub seed (1,0), of reaching K
    active leaves before the first hub recovery.  The suppressed-leaf-death
    product U(N,K,lambda) is an exact upper bound q <= U by monotone coupling,
    not a lower bound.  K=floor(lambda*N/(1+lambda)) is the macroscopic
    equilibrium leaf count used in the asymptotic bridge to Jo (2025).
    """
    specs = [
        (8, F(1), 4),
        (16, F(1), 8),
        (32, F(1), 16),
        (32, F(1, 2), 10),
        (32, F(2), 21),
    ]
    rows: List[Dict[str, Any]] = []
    for N, lam, K in specs:
        assert K == int(F(lam * N, lam + 1))  # floor(lambda*N/(1+lambda))
        p = M.star_hit_probability(N, K, lam, 1)
        u = M.star_suppressed_death_product(N, K, lam, 1)
        rows.append(
            {
                "N_leaves": N,
                "lambda": str(lam),
                "lambda_decimal_approx": frac_dec(lam),
                "K": K,
                "K_definition": "floor(lambda*N/(1+lambda))",
                "P_exact": exact(p),
                "P_decimal_approx": frac_dec(p),
                "suppressed_death_product_exact": exact(u),
                "suppressed_death_product_decimal_approx": frac_dec(u),
                "P_le_suppressed": bool(p <= u),
                "P_lt_suppressed": bool(p < u),
            }
        )
    example = None
    for r in rows:
        if r["N_leaves"] == 32 and r["lambda"] == "1" and r["K"] == 16:
            p = M.fraction_from_json(r["P_exact"])
            u = M.fraction_from_json(r["suppressed_death_product_exact"])
            example = {
                "N_leaves": 32,
                "lambda": "1",
                "K": 16,
                "P_exact": r["P_exact"],
                "P_decimal_approx": r["P_decimal_approx"],
                "suppressed_death_product_exact": r["suppressed_death_product_exact"],
                "suppressed_death_product_decimal_approx": r[
                    "suppressed_death_product_decimal_approx"
                ],
                "P_le_suppressed": bool(p <= u),
                "P_lt_suppressed": bool(p < u),
                "P_lt_25_over_68": bool(p < F(25, 68)),
                "e_inv_rational_lower_bound": "25/68",
                "e_inv_rational_lower_bound_decimal_approx": frac_dec(F(25, 68)),
                "e_inv_reference_decimal_approx": "0.367879441171",
                "P_lt_e_inv": bool(p < F(25, 68)),
                "ratio_P_over_suppressed_decimal_approx": frac_dec(p / u),
            }
    return {
        "definition": (
            "Star S_N with N leaves, hub seed (1,0), delta=1 normalization; "
            "q(N,K,lambda)=P(reach K infected leaves before first hub recovery) "
            "with lambda=beta/delta."
        ),
        "recurrence": (
            "(lambda*N+1)q_0=lambda*N*q_1; "
            "(lambda*(N-k)+k+1)q_k=lambda*(N-k)q_{k+1}+k*q_{k-1} for "
            "1<=k<K; q_K=1; q_0=1/a_K with a_0=1, "
            "a_1=(lambda*N+1)/(lambda*N) and the same ratio recurrence."
        ),
        "inequality_note": (
            "U_N(K)=prod_{k=0}^{K-1} lambda*(N-k)/(lambda*(N-k)+1) is the "
            "exact pure-birth hitting probability after suppressing leaf "
            "deaths.  Suppressing deaths only makes reaching K easier, so "
            "q_N(K) <= U_N(K) is an exact UPPER bound, not a lower bound "
            "(equality at K=1; strict in the K>=2 rows here)."
        ),
        "rows": rows,
        "exact_N32_lambda1_K16_example": example,
        "lower_bound_note": (
            "A valid lower bound is subexponential: with p*=lambda/(1+lambda), "
            "T_K the pure leaf-process hitting time of K=floor(p*N) leaves, and "
            "L_t~Bin(N,p(t)), p(t)=p*(1-exp(-(1+lambda)*delta*t)), "
            "q_N(K)=E[exp(-delta*T_K)] >= exp(-delta*t)P(L_t>=K). Choosing "
            "exp(-(1+lambda)*delta*t_N)=1/(2*p*sqrt(N)) gives Np(t_N)=Np*-sqrt(N)/2 "
            "and q_N(K) >= c_lambda (2*p*sqrt(N))^(-1/(1+lambda)) = "
            "c_lambda' N^(-1/(2(1+lambda))) = exp(-o(N)), which suffices for the "
            "exponential log-rate transfer from Jo's macroscopic theorem."
        ),
    }


def star_initial_law_boundary_study() -> Dict[str, Any]:
    """Exact hub-seed vs leaf-seed first-event extinction and conditional leaf formation.

    At unit rates beta=delta=1, a hub seed (1,0) has first-event extinction
    probability 1/(N+1) (hub recovery before any of the N leaf infections),
    whereas a leaf seed (0,1) has first-event extinction probability 1/2
    (leaf recovery before hub infection), independent of N.  Conditional on
    the hub surviving a fixed positive interval [0,t], each leaf is an
    independent two-state chain, so L_t ~ Bin(N, p_t) with
    p_t = beta/(beta+delta) * (1-exp(-(beta+delta)*t)) > 0.  At beta=delta=1
    and t=log(3), p_t=4/9; for K=floor(N/4) the exact binomial tail
    P(L_t >= K | hub survives [0,t]) increases to 1 with N.
    """
    first_event_rows: List[Dict[str, Any]] = []
    for N in (8, 16, 32, 64):
        probs = M.star_first_event_extinction(N, F(1), F(1))
        first_event_rows.append(
            {
                "N_leaves": N,
                "n_vertices": N + 1,
                "lambda": "1",
                "hub_seed_first_event_extinction_exact": exact(probs["hub_seed"]),
                "hub_seed_first_event_extinction_decimal_approx": frac_dec(probs["hub_seed"]),
                "leaf_seed_first_event_extinction_exact": exact(probs["leaf_seed"]),
                "leaf_seed_first_event_extinction_decimal_approx": frac_dec(probs["leaf_seed"]),
            }
        )

    # Exact conditional p_t at unit rates and t=log(3): 1/2*(1-1/3)=4/9.
    t_expr = sp.log(3)
    p_expr = sp.simplify(
        M.star_conditional_leaf_infection_probability(F(1), F(1), t_expr)
    )
    assert p_expr == sp.Rational(4, 9)
    p_t = F(4, 9)
    conditional_rows: List[Dict[str, Any]] = []
    for N in (8, 16, 32, 64):
        K = N // 4
        tail = M.binomial_tail_probability(N, K, p_t)
        conditional_rows.append(
            {
                "N_leaves": N,
                "K": K,
                "macroscopic_threshold": "K = floor(N/4)",
                "P_Bin_ge_K_exact": exact(tail),
                "P_Bin_ge_K_decimal_approx": frac_dec(tail),
            }
        )

    return {
        "definition": (
            "Star S_N with N leaves; first-event extinction from a single hub "
            "seed (1,0) versus a single leaf seed (0,1), and conditional "
            "macroscopic leaf formation given the hub survives a fixed positive "
            "interval [0,t]."
        ),
        "first_event_extinction": {
            "general_formulas": {
                "hub_seed": "1/(1+lambda*N)",
                "leaf_seed": "1/(1+lambda)",
                "lambda": "beta/delta",
            },
            "unit_rate_summary": (
                "At beta=delta=1, hub seed first-event extinction is 1/(N+1) "
                "(hub recovery before any of the N leaf infections), while leaf "
                "seed first-event extinction is 1/2 (leaf recovery before hub "
                "infection), independent of N."
            ),
            "rows": first_event_rows,
        },
        "conditional_leaf_formation": {
            "definition": (
                "Given the hub stays infected throughout a fixed positive "
                "interval [0,t], each leaf is an independent two-state chain "
                "(0->1 at rate beta, 1->0 at rate delta), so starting from all "
                "healthy L_t ~ Bin(N,p_t) with p_t = "
                "beta/(beta+delta)*(1-exp(-(beta+delta)*t))."
            ),
            "chosen_rates": {"beta": "1", "delta": "1"},
            "chosen_interval": "t = log(3)",
            "p_t_formula": "beta/(beta+delta)*(1-exp(-(beta+delta)*t))",
            "p_t_exact": str(p_t),
            "p_t_decimal_approx": frac_dec(p_t),
            "hub_interval_survival_probability_exact": exact(F(1, 3)),
            "hub_interval_survival_probability_note": (
                "At beta=delta=1 and t=log(3), P(hub stays active on [0,t]) = "
                "exp(-delta*t) = 1/3 from the hub seed; the conditional law "
                "below conditions on this positive-probability event."
            ),
            "macroscopic_fraction": "1/4",
            "macroscopic_threshold": "K = floor(N/4)",
            "rows": conditional_rows,
            "conclusion": (
                "Conditional on hub survival through any fixed positive interval "
                "(hence p_t>0), P(L_t >= epsilon*N | hub survives [0,t]) -> 1 "
                "for every 0<epsilon<p_t (law of large numbers/Chernoff). Exact "
                "rows illustrate beta=delta=1, t=log(3), p_t=4/9, epsilon=1/4 "
                "(K=floor(N/4)) with the binomial tail increasing to 1. Thus "
                "macroscopic initial law is not necessary for hub-seed "
                "high-probability exponential survival; only the leaf seed has "
                "a fixed positive first-event extinction probability 1/(1+lambda) "
                "(1/2 at unit rates)."
            ),
        },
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
        "star_single_seed_bridge": star_bridge_study(),
        "star_initial_law_boundary": star_initial_law_boundary_study(),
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
    for r in results["star_single_seed_bridge"]["rows"]:
        if not r["P_le_suppressed"]:
            bad += 1
    print("self-consistency failures:", bad)


if __name__ == "__main__":
    main()
