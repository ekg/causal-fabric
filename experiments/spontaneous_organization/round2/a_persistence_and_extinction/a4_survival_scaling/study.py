#!/usr/bin/env python3
"""Compute exact finite tables and explicitly-labelled numeric diagnostics for
Round 2 Program A4 (survival scaling laws).

Run:
    PYTHONDONTWRITEBYTECODE=1 python3 study.py
Writes:
    data/results.json   (deterministic exact/declared-numeric results)
No prior-lane file is modified and no staged/committed state is created.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import models as M  # noqa: E402
import register_model as RM  # noqa: E402


def ex(x: Fraction) -> Dict[str, Any]:
    x = Fraction(x)
    return {
        "numerator": str(x.numerator),
        "denominator": str(x.denominator),
        "decimal": float(x),
    }


def frac_str(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


# ---------------------------------------------------------------------------
# Pure decay
# ---------------------------------------------------------------------------

def pure_decay_study() -> Dict[str, Any]:
    harmonic_rows = []
    for n in range(1, 21):
        h = M.harmonic(n)
        harmonic_rows.append(
            {
                "n": n,
                "H_n": ex(h),
                "log_n": math.log(n) if n > 0 else None,
                "H_n_minus_log_n": float(h) - math.log(n),
                "ue_event_lifetime_from_all_active": n,
                "ue_event_lifetime_from_k_active": "k (deterministic; one active node decays per step)",
            }
        )
    survival_rows = []
    for n in (1, 2, 4, 8):
        row = {"n": n, "t": {}}
        for t in (1.0, 2.0, 3.0, 5.0):
            row["t"][str(t)] = {
                "P_T_le_t_numeric": M.pure_decay_cdf(n, t),
                "P_T_gt_t_numeric": 1.0 - M.pure_decay_cdf(n, t),
            }
        survival_rows.append(row)
    return {
        "model": "D_n: b_k=0, d_k=k; n initially active; independent rate-1 decay clocks (CTMC) or uniform-enabled-event selection (UES).",
        "exact_formulas": {
            "ctmc_cdf": "P(T <= t) = (1 - exp(-t))^n",
            "ctmc_expected": "E[T] = H_n = sum_{k=1}^n 1/k = ln n + gamma + O(1/n)",
            "ctmc_survival_tail": "P(T > t) = 1 - (1 - exp(-t))^n = n exp(-t) + O(exp(-2t)) as t->infinity",
            "ues_event_count": "T_events = n exactly from all n active; T_events = k from k active",
            "elementary_bracket": "ln(n+1) < H_n <= 1 + ln n for n>=1",
        },
        "harmonic_table_n1_20": harmonic_rows,
        "survival_numeric_renderings": survival_rows,
        "bound_checks": [
            {
                "n": n,
                "H_n_decimal": float(M.harmonic(n)),
                "log_n_decimal": math.log(n),
                "H_n_gt_log_n_numeric_check": float(M.harmonic(n)) > math.log(n),
                "H_n_le_1_plus_log_n_numeric_check": float(M.harmonic(n)) <= 1.0 + math.log(n),
            }
            for n in (1, 2, 3, 4, 8, 16, 20)
        ],
    }


# ---------------------------------------------------------------------------
# Per-capita renewal R_n(rho)
# ---------------------------------------------------------------------------

def renewal_study() -> Dict[str, Any]:
    rhos = [Fraction(1, 2), Fraction(1, 1), Fraction(3, 2), Fraction(2, 1)]
    labels = {"1/2": "1/2", "1": "1", "3/2": "3/2", "2": "2"}
    E1 = {}
    En = {}
    for r in rhos:
        key = frac_str(r)
        E1[key] = []
        En[key] = []
        for n in range(1, 13):
            E1[key].append({"n": n, "value": ex(M.renewal_expected_from_one(r, n))})
            En[key].append({"n": n, "value": ex(M.renewal_expected_from_all(r, n))})
    event_rows = []
    for rho_int in (1, 2, 3):
        for n in range(1, 9):
            event_rows.append(
                {
                    "rho_int": rho_int,
                    "n": n,
                    "expected_ue_jumps_from_one": M.renewal_event_steps_from_one(rho_int, n),
                    "expected_ue_jumps_from_all": M.renewal_event_steps_from_all(rho_int, n),
                }
            )
    critical_rows = []
    for n in range(1, 21):
        critical_rows.append(
            {
                "n": n,
                "E1_rho1_equals_H_n": M.renewal_expected_from_one(Fraction(1), n) == M.harmonic(n),
                "En_rho1_equals_n": M.renewal_expected_from_all(Fraction(1), n) == Fraction(n),
                "event_steps_from_one_equals_2n_minus_1": M.renewal_event_steps_from_one(1, n) == 2 * n - 1,
                "E1": ex(M.renewal_expected_from_one(Fraction(1), n)),
                "En": ex(M.renewal_expected_from_all(Fraction(1), n)),
            }
        )
    bracket_rows = []
    for n in (4, 8, 16, 32, 64, 128):
        h = M.harmonic(n)
        e_half = M.renewal_expected_from_all(Fraction(1, 2), n)
        bracket_rows.append(
            {
                "n": n,
                "H_n_decimal": float(h),
                "En_rho_half_decimal": float(e_half),
                "H_n_le_En_le_2H_n_exact_check": bool(h <= e_half <= 2 * h),
            }
        )
    super_rows = []
    for n in (4, 8, 12, 16, 24, 32):
        r = Fraction(2)
        e1 = M.renewal_expected_from_one(r, n)
        lower = Fraction(2 ** (n - 1), n)
        upper = Fraction(2 ** n, 1)
        super_rows.append(
            {
                "n": n,
                "E1_decimal": float(e1),
                "bracket_lower_decimal": float(lower),
                "bracket_upper_decimal": float(upper),
                "bracket_holds": bool(lower <= e1 <= upper),
                "E1_over_n_log": (float(e1) / n),
            }
        )
    return {
        "model": "R_n(rho): d_k=k; b_k=rho*k for k<n, b_n=0. Each active node decays at rate 1 and recruits/repairs at per-capita rate rho; symmetric under S_n.",
        "exact_formulas": {
            "ctmc_E1": "E_1(rho,n) = sum_{j=1}^n rho^{j-1}/j",
            "ctmc_Em": "u_n=1/n; u_k=1/k+rho*u_{k+1}; E_m=sum_{k=1}^m u_k",
            "event_steps_from_one_integer_rho": "N_1(1,n)=2n-1; for integer rho>=2, N_1=(rho+1)(rho^{n-1}-1)/(rho-1)+rho^{n-1}",
            "rho_lt_1": "E_1 -> -ln(1-rho)/rho bounded; H_n <= E_n <= H_n/(1-rho)",
            "rho_eq_1": "E_1 = H_n; E_n = n; N_1 = 2n-1",
            "rho_gt_1": "rho^{n-1}/n <= E_1 <= rho^n/(rho-1); asymptotically E_1 ~ rho^n/((rho-1)n)",
        },
        "E1_exact_n1_12": E1,
        "En_exact_n1_12": En,
        "event_step_table": event_rows,
        "critical_identities_n1_20": critical_rows,
        "subcritical_all_active_bracket": bracket_rows,
        "supercritical_bracket": super_rows,
    }


# ---------------------------------------------------------------------------
# Complete-graph contact / pathway-conduct family C_n(c)
# ---------------------------------------------------------------------------

def contact_study() -> Dict[str, Any]:
    cs = [Fraction(1, 2), Fraction(1, 1), Fraction(3, 2), Fraction(2, 1)]
    E1 = {}
    En = {}
    for c in cs:
        key = frac_str(c)
        E1[key] = []
        En[key] = []
        for n in range(1, 13):
            E1[key].append({"n": n, "value": ex(M.contact_expected_from_one(c, n))})
            En[key].append({"n": n, "value": ex(M.contact_expected_from_state(c, n, n))})
    # exact small-n critical table
    critical_exact = []
    for n in range(1, 9):
        e1 = M.contact_expected_from_one(Fraction(1), n)
        en = M.contact_expected_from_state(Fraction(1), n, n)
        critical_exact.append(
            {
                "n": n,
                "E1": ex(e1),
                "En": ex(en),
                "En_over_sqrt_n_decimal": float(en) / math.sqrt(n),
            }
        )
    # numeric asymptotic check at c=1 using stable float recurrence
    def contact_float(c: float, n: int, m: int) -> float:
        u = [0.0] * (n + 1)
        u[n] = 1.0 / n
        for k in range(n - 1, 0, -1):
            u[k] = 1.0 / k + c * (1.0 - k / n) * u[k + 1]
        return sum(u[1 : m + 1])

    critical_numeric = []
    for n in (16, 32, 64, 128, 256, 512):
        e1 = contact_float(1.0, n, 1)
        en = contact_float(1.0, n, n)
        critical_numeric.append(
            {
                "n": n,
                "E1_numeric": e1,
                "E1_minus_half_log_n": e1 - 0.5 * math.log(n),
                "En_numeric": en,
                "En_over_sqrt_n_numeric": en / math.sqrt(n),
                "method": "float recurrence (diagnostic; exact Fractions used at n<=12)",
            }
        )
    g2 = M.contact_supercritical_rate(2.0)
    super_numeric = []
    for n in (8, 16, 24, 32, 64, 128):
        e1 = contact_float(2.0, n, 1)
        super_numeric.append(
            {
                "n": n,
                "log_E1_over_n_numeric": math.log(e1) / n if e1 > 0 else None,
                "theoretical_g_2": g2,
                "method": "float recurrence (diagnostic)",
            }
        )
    sub_bracket = []
    for n in (4, 8, 16, 32, 64, 128):
        h = M.harmonic(n)
        # exact for small n only; numeric recurrence otherwise
        en = (
            M.contact_expected_from_state(Fraction(1, 2), n, n)
            if n <= 12
            else Fraction(0)
        )
        if n <= 12:
            sub_bracket.append(
                {
                    "n": n,
                    "Hn_le_En_le_2Hn_exact": bool(h <= en <= 2 * h),
                    "En_decimal": float(en),
                }
            )
    return {
        "model": "C_n(c): d_k=k; b_k=c*k*(n-k)/n for k<n, b_n=0. Complete-graph pathway conduct at per-active-inactive-pair rate c/n; symmetric under S_n. For integer c>=1 the UES jump chain uses c conduction channels per opened pair.",
        "exact_formulas": {
            "ctmc_E1": "E_1(c,n)=sum_{j=1}^n (1/j) prod_{i=1}^{j-1} c(1-i/n)",
            "ctmc_Em": "u_n=1/n; u_k=1/k+c(1-k/n)u_{k+1}; E_m=sum_{k=1}^m u_k",
            "c_lt_1_from_one": "E_1(c,n) -> -ln(1-c)/c as n->infinity (bounded)",
            "c_eq_1_from_one": "E_1(1,n) = (1/2) ln n + O(1) (Ball-Britton-Neal Lemma 3 eq 3.13); elementary bracket (1/4)ln n <= E_1 <= 1+ln n",
            "c_gt_1_from_one": "E_1(c,n) = exp((g(c)+o(1))n), g(c)=ln c - 1 + 1/c; elementary bracket e^{(g(c)-eps)n} <= E_1 <= n e^{g(c)n} for large n",
            "c_eq_1_from_macroscopic": "E_{floor(xn)}(1,n) = C sqrt(pi/2) sqrt(n) + log(nx) + O(1), C=1.5687... (Doering-Sargsyan-Sander Eq 21)",
        },
        "E1_exact_n1_12": E1,
        "En_exact_n1_12": En,
        "critical_exact_n1_8": critical_exact,
        "critical_numeric": critical_numeric,
        "supercritical_c2_numeric": super_numeric,
        "subcritical_all_active_bracket_exact_small_n": sub_bracket,
    }


# ---------------------------------------------------------------------------
# Critical renewal plus m basal channels B_n(m)
# ---------------------------------------------------------------------------

def basal_study() -> Dict[str, Any]:
    table = {}
    for m in (1, 2, 3):
        table[str(m)] = []
        for n in range(1, 13):
            e1 = M.basal_expected_from_one(m, n)
            table[str(m)].append(
                {
                    "n": n,
                    "E1": ex(e1),
                    "closed_form_match": e1 == M.basal_closed_form_small(m, n),
                }
            )
    growth = []
    for m in (1, 2, 3):
        for n in (4, 8, 12):
            e1 = M.basal_expected_from_one(m, n)
            growth.append(
                {
                    "m": m,
                    "n": n,
                    "E1_over_n_pow_m_decimal": float(e1) / (n ** m),
                }
            )
    return {
        "model": "B_n(m): d_k=k; b_k=k+m for k<n, b_n=0. Critical per-capita renewal (b_k=k) plus m supplied basal repair channels; permutation-symmetric in nodes but the m basal channels are external maintenance resources (control, not self-maintained).",
        "exact_formulas": {
            "E1": "E_1(m,n)=sum_{j=1}^n (1/j) prod_{i=1}^{j-1}(i+m)/i",
            "integer_m_product": "For integer m>=1: prod_{i=1}^{j-1}(i+m)/i = j(j+1)...(j+m-1)/m!",
            "closed_forms": "m=1: n; m=2: n(n+3)/4; m=3: n(n^2+6n+11)/18",
            "asymptotic": "For integer m>=1, E_1(m,n) ~ n^m/(m*m!) (Theta(n^m)); hence E_1(m=0)=H_n -> n^m for every fixed m>=1.",
        },
        "E1_exact_n1_12": table,
        "growth_ratios": growth,
    }


# ---------------------------------------------------------------------------
# Exact Lane-C symmetric register worlds
# ---------------------------------------------------------------------------

def solve_quotient_exact(world: RM.RegisterWorld):
    from sympy import QQ
    from sympy.polys.matrices import DomainMatrix

    q = world.quotient_system()
    Mq = len(q["transient"])
    rows = [[QQ(0)] * Mq for _ in range(Mq)]
    for i, row in enumerate(q["equations"]):
        for j, v in row.items():
            rows[i][j] = QQ(v.numerator, v.denominator)
    dm = DomainMatrix(rows, (Mq, Mq), QQ)
    b = DomainMatrix([[QQ(1)] for _ in range(Mq)], (Mq, 1), QQ)
    sol = dm.lu_solve(b)
    i0 = q["initial_index"]
    sc = sol[i0, 0].element
    val = Fraction(sc.numerator, sc.denominator)
    # exact residual check on all quotient rows
    residual_rows = []
    for i, row in enumerate(q["equations"]):
        lhs = Fraction(0)
        for j, coef in row.items():
            jj = j
            el = sol[jj, 0].element
            lhs += coef * Fraction(el.numerator, el.denominator)
        residual_rows.append(lhs == q["rhs"][i])
    return q, val, all(residual_rows)


def register_survival_probs(world: RM.RegisterWorld, horizons: Sequence[int]) -> List[Dict[str, Any]]:
    """Exact UES finite-horizon survival probabilities (full state graph)."""
    dist: Dict[Tuple[int, ...], Fraction] = {world.initial: Fraction(1)}
    az = world.all_zero
    out = []
    hmax = max(horizons)
    for h in range(0, hmax + 1):
        if h in horizons:
            surv = sum((p for s, p in dist.items() if s != az), Fraction(0))
            out.append({"h": h, "P_T_gt_h": ex(surv), "support_size": len(dist)})
        if h == hmax:
            break
        nxt: Dict[Tuple[int, ...], Fraction] = {}
        for s, p in dist.items():
            trans = world.enabled_transitions(s)
            if not trans:
                nxt[s] = nxt.get(s, Fraction(0)) + p
                continue
            share = p / len(trans)
            for _, ns in trans:
                nxt[ns] = nxt.get(ns, Fraction(0)) + share
        dist = nxt
    return out


def register_study() -> Dict[str, Any]:
    worlds = [
        (3, "complete", 1),
        (3, "complete", 2),
        (4, "complete", 1),
        (4, "ring", 1),
        (4, "ring", 2),
        (5, "ring", 1),
    ]
    rows = []
    for n, kind, L in worlds:
        w = RM.RegisterWorld(n=n, kind=kind, L=L, seed=0)
        q, val, residual_ok = solve_quotient_exact(w)
        az = w.all_zero
        allzero_ok, failing = w.reachable_from_every_state_to_zero()
        row = {
            "n": n,
            "kind": kind,
            "L": L,
            "initial": "single active seed at node 0, all edge registers 0",
            "reachable_states": q["reachable_count"],
            "orbit_count": q["orbit_count"],
            "transient_orbits": len(q["transient"]),
            "permutations_checked": q["permutations_checked"],
            "equivariant_profiles": q["equivariant_profiles"],
            "all_zero_reachable_from_every_reachable_state": allzero_ok,
            "failing_states_to_zero": failing,
            "expected_ue_events_to_extinction": ex(val),
            "quotient_residual_all_one": residual_ok,
            "renew_available": L >= 2,
        }
        rows.append(row)
    # exact finite-horizon survival for the smallest renewal world
    surv = {}
    for n, kind, L in ((3, "complete", 1), (3, "complete", 2)):
        w = RM.RegisterWorld(n=n, kind=kind, L=L, seed=0)
        surv[f"K{n}_L{L}"] = register_survival_probs(w, list(range(0, 16)))
    return {
        "model": "L_n(P,L): symmetric Lane-C boundary-pathway / decay-maintenance register world (see register_model.py; exact transition-set equivalence with c_world.py verified in tests).",
        "worlds": rows,
        "finite_horizon_survival_exact": surv,
        "note": "All finite register worlds have extinction probability 1 and finite exact mean under uniform enabled-event selection; values are exact rational solutions of the orbit-quotient first-step system and are exact residual-checked.",
    }


# ---------------------------------------------------------------------------
# Explicitly labelled numeric QSD / spectral diagnostic
# ---------------------------------------------------------------------------

def qsd_diagnostic() -> Dict[str, Any]:
    try:
        import numpy as np
    except Exception as exc:  # pragma: no cover
        return {"available": False, "reason": str(exc), "label": "numerical diagnostic omitted"}

    def gen_matrix(n: int, b_fn, d_fn):
        M = np.zeros((n, n))
        for k in range(1, n + 1):
            i = k - 1
            b = b_fn(k)
            d = d_fn(k)
            M[i, i] = -(b + d)
            if k < n:
                M[i, i + 1] = b
            if k > 1:
                M[i, i - 1] = d
        return M

    specs = {
        "pure_decay": (lambda n: (lambda k: 0.0), lambda k: float(k)),
        "critical_branching": (lambda n: (lambda k: float(k) if k < n else 0.0), lambda k: float(k)),
        "contact_c1": (lambda n: (lambda k: float(k * (n - k) / n) if k < n else 0.0), lambda k: float(k)),
        "contact_c2": (lambda n: (lambda k: float(2 * k * (n - k) / n) if k < n else 0.0), lambda k: float(k)),
        "contact_c_half": (lambda n: (lambda k: float(0.5 * k * (n - k) / n) if k < n else 0.0), lambda k: float(k)),
    }
    out = {}
    for label, (bfac, dfn) in specs.items():
        rows = []
        for n in (4, 8, 16, 32, 64, 128):
            G = gen_matrix(n, bfac(n), dfn)
            vals, vecs = np.linalg.eig(G.T)
            idx = int(np.argmax(vals.real))
            lam = float(-vals[idx].real)
            w = vecs[:, idx].real
            if w.sum() < 0:
                w = -w
            w = w / w.sum()
            resid = float(np.linalg.norm(G.T @ w - vals[idx].real * w))
            ks = np.arange(1, n + 1)
            rows.append(
                {
                    "n": n,
                    "lambda1": lam,
                    "inv_lambda1": 1.0 / lam if lam > 0 else None,
                    "qsd_mean_active_k": float((w * ks).sum()),
                    "qsd_mass_k_le_5": float(w[: min(5, n)].sum()),
                    "eigen_residual": resid,
                }
            )
        out[label] = rows
    return {
        "available": True,
        "label": "numerical diagnostic: numpy.linalg.eig on the transient generator; not an exact certificate",
        "definition": "lambda1 = -max real part eigenvalue of transient generator Q; QSD is the corresponding normalized left eigenvector (Darroch-Seneta 1965, pp. 91-92 eqs. 9-10); QSD mean lifetime = 1/lambda1.",
        "generators": {
            "pure_decay": "b_k=0, d_k=k",
            "critical_branching": "b_k=k (k<n), d_k=k",
            "contact_c1": "b_k=k(n-k)/n, d_k=k",
            "contact_c2": "b_k=2k(n-k)/n, d_k=k",
            "contact_c_half": "b_k=(1/2)k(n-k)/n, d_k=k",
        },
        "tables": out,
    }


def main() -> Dict[str, Any]:
    results = {
        "meta": {
            "program": "Spontaneous Organization Round 2 Program A4 (survival scaling laws)",
            "schema": "round2_a4_survival_scaling_v1",
            "exactness": "All model expectations, harmonic tables, register-world expectations and residual checks are exact Fractions/integers. Floats appear only as decimal renderings or inside the explicitly labelled qsd_diagnostic section and analytic numeric convergence checks.",
            "no_global_clock": "No primitive global clock is assumed. 'Event count' is uniform-enabled-event selection count. 'Rate-weighted duration' is the sum of independent exponential holding times of the declared rates (a declared process measure, not a physical clock).",
        },
        "finite_extinction_obstruction": {
            "statement": "For a finite state Markov chain with an absorbing all-inactive class E that is reachable from every reachable state by a positive-probability path, extinction occurs a.s. and the expected absorption time is finite; more generally, positive-probability eternal survival exists iff some reachable bottom SCC is disjoint from E.",
            "applied_to": "All D_n, R_n(rho), C_n(c), B_n(m) chains here have 0 absorbing and reachable from every k>=1 (finite n). All listed register worlds have all-zero reachable from every reachable state (exact BFS check).",
            "scope": "No physical interpretation; finite-state result only.",
        },
        "pure_decay": pure_decay_study(),
        "renewal": renewal_study(),
        "contact": contact_study(),
        "basal": basal_study(),
        "register_worlds": register_study(),
        "qsd_numeric_diagnostic": qsd_diagnostic(),
        "counterexamples": [
            {
                "id": "CE1_measure_dependence",
                "statement": "The same uniform-active-decay chain has logarithmic mean rate-weighted lifetime H_n and linear deterministic event-count lifetime n.",
                "exact_evidence": "D_n: CTMC E[T]=H_n (e.g. n=16: H_16=2436559/720720); UES T_events=n exactly.",
            },
            {
                "id": "CE2_tail_vs_lifetime",
                "statement": "A survival tail that is exponential in t does not imply exponential lifetime in n: D_n has P(T>t)<=n exp(-t) for all t, yet E[T]=H_n=Theta(log n).",
                "exact_evidence": "P(T>t)=1-(1-exp(-t))^n; union bound and harmonic table.",
            },
            {
                "id": "CE3_initial_condition_scaling",
                "statement": "At the critical contact scaling c=1, the mean rate-weighted lifetime is Theta(log n) from one seed but Theta(sqrt(n)) from a macroscopic initial state; the chain is unchanged.",
                "exact_evidence": "C_n(1): E_1(1,n) ~ (1/2)ln n (Ball et al. Lemma 3 eq 3.13); E_n(1,n) ~ 1.5687*sqrt(pi/2)*sqrt(n) (Doering et al. Eq 21); exact/numeric table in contact.",
            },
            {
                "id": "CE4_qsd_vs_single_seed",
                "statement": "The inverse principal QSD eigenvalue and the mean lifetime from a single seed need not have the same n-scaling.",
                "exact_evidence": "Critical branching b_k=d_k=k: E_1=H_n=Theta(log n), E_n=n; numerical QSD diagnostic gives 1/lambda1 ~ 0.69 n (n=128: 88.88), and critical contact c=1 gives 1/lambda1 ~ 0.9*sqrt(n) while E_1~(1/2)ln n.",
            },
            {
                "id": "CE5_basal_repair_changes_class",
                "statement": "Adding any fixed positive basal repair rate m>0 to the critical renewal chain changes single-seed lifetime from logarithmic to polynomial degree m.",
                "exact_evidence": "B_n(m): E_1(m,n)~n^m/(m*m!); m=1 exact E_1=n; m=2 n(n+3)/4; m=3 n(n^2+6n+11)/18 (verified n=1..12).",
            },
            {
                "id": "CE6_finite_metastability_not_infinite_persistence",
                "statement": "Exponentially growing finite-n mean lifetime is not positive probability of eternal survival; every finite n model here absorbs a.s.",
                "exact_evidence": "Finite extinction obstruction; C_n(2) log(E_1)/n -> g(2)=ln2-1+1/2=0.193147... while extinction probability = 1 for each n.",
            },
        ],
    }
    outpath = HERE / "data" / "results.json"
    outpath.parent.mkdir(parents=True, exist_ok=True)
    outpath.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {outpath} ({outpath.stat().st_size} bytes)")
    return results


if __name__ == "__main__":
    main()
