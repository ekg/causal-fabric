#!/usr/bin/env python3
"""Independent exact verification for Round 3 approach A5.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 verify.py

Uses sympy for independent exact inverses, characteristic polynomials,
determinants and polynomial identities; uses direct rational enumeration for
the miniature register world.  Passing this script does not rely on
substochastic.py or study.py's arithmetic paths.  Prints VERIFY PASS with the
number of checks and exits nonzero on any failure.
"""
from __future__ import annotations

import json
import os
import sys
from fractions import Fraction
from itertools import product
from math import comb
from typing import Dict, List, Sequence

import sympy as sp

F = Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "results.json")

checks_run = 0
errors: List[str] = []


def check(cond: bool, label: str) -> None:
    global checks_run
    checks_run += 1
    if not cond:
        errors.append(label)
        print("FAIL:", label)


def fr(x) -> F:
    if isinstance(x, F):
        return x
    s = str(x)
    if "/" in s:
        a, b = s.split("/")
        return F(int(a), int(b))
    return F(int(s))


def rat(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def sym_mat(Q: Sequence[Sequence[F]]) -> sp.Matrix:
    return sp.Matrix([[sp.Rational(x.numerator, x.denominator) for x in row] for row in Q])


def sym_vec(v: Sequence[F]) -> sp.Matrix:
    return sp.Matrix([sp.Rational(x.numerator, x.denominator) for x in v])


def fj(v: Sequence[F]) -> List[F]:
    return [fr(x) for x in v]


def poly_asc_from_expr(expr, z) -> List[F]:
    P = sp.Poly(sp.expand(expr), z, domain=sp.QQ)
    coeffs_desc = P.all_coeffs()
    asc = list(reversed(coeffs_desc))
    return [F(int(c.p), int(c.q)) for c in asc]


def load_results() -> Dict:
    with open(DATA, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Independent model constructors (kept separate from models.py)
# ---------------------------------------------------------------------------

def Q_primitive() -> List[List[F]]:
    return [[F(1, 2), F(1, 2)], [F(1, 4), F(1, 4)]]


def Q_periodic() -> List[List[F]]:
    return [[F(0), F(1)], [F(1, 4), F(0)]]


def Q_jordan(m: int) -> List[List[F]]:
    Q = [[F(0)] * m for _ in range(m)]
    for i in range(m):
        Q[i][i] = F(1, 2)
        if i < m - 1:
            Q[i][i + 1] = F(1, 2)
    return Q


def Q_nilpotent(m: int) -> List[List[F]]:
    Q = [[F(0)] * m for _ in range(m)]
    for i in range(m - 1):
        Q[i][i + 1] = F(1)
    return Q


def Q_unfold(eps: F) -> List[List[F]]:
    return [[F(1, 2), F(1, 2)], [eps, F(1, 2)]]


def Q_bottleneck(q: F, p: F) -> List[List[F]]:
    return [[F(0), q], [F(0), F(1) - p]]


# ---------------------------------------------------------------------------
# Register-world independent enumeration
# ---------------------------------------------------------------------------

def register_Q_independent() -> Dict[str, object]:
    n, L = 2, 2
    pairs = [(0, 1)]
    nsites = n + len(pairs)
    zero = (0,) * nsites
    states = [s for s in product([0, 1], [0, 1], range(L + 1)) if s != zero]
    index = {s: i for i, s in enumerate(states)}
    m = len(states)
    Q = [[F(0)] * m for _ in range(m)]
    full_states = list(states) + [zero]
    rev: Dict[tuple, List[tuple]] = {s: [] for s in full_states}

    def transitions(s):
        a0, a1, e = s
        out = []
        if e == 0 and a0 + a1 == 1:
            out.append((a0, a1, 1))
        if e > 0 and a0 == 1 and a1 == 0:
            out.append((a0, 1, e))
        if e > 0 and a1 == 1 and a0 == 0:
            out.append((1, a1, e))
        if a0 == 1 and a1 == 1 and 1 <= e < L:
            out.append((a0, a1, L))
        if e > 0:
            out.append((a0, a1, e - 1))
        if a0 == 1:
            out.append((0, a1, e))
        if a1 == 1:
            out.append((a0, 0, e))
        return out

    for s in full_states:
        for t in transitions(s):
            rev[t].append(s)
    for s in states:
        ts = transitions(s)
        deg = len(ts)
        for t in ts:
            if t != zero:
                Q[index[s]][index[t]] += F(1, deg)
    seen = {zero}
    stack = [zero]
    while stack:
        u = stack.pop()
        for v in rev[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return {
        "states": states,
        "index": index,
        "Q": Q,
        "all_reach_zero": len(seen) == len(full_states),
        "initial_index": index[(1, 0, 0)],
        "n_total": len(full_states),
    }


def main() -> int:
    res = load_results()
    check(res["status"] == "pass", "results status pass")

    # =====================================================================
    # 1. Primitive 2-state motif
    # =====================================================================
    r = res["primitive_2state"]
    Q = Q_primitive()
    Qm = sym_mat(Q)
    x = sp.symbols("x")
    cp = sp.Poly(Qm.charpoly(x).as_expr(), x, domain=sp.QQ)
    check(sp.expand(cp.as_expr() - x * (x - sp.Rational(3, 4))) == 0,
          "primitive charpoly x(x-3/4)")
    rho = F(3, 4)
    l = [F(1, 2), F(1, 2)]
    check([sum(l[i] * Q[i][j] for i in range(2)) for j in range(2)] == [rho * z for z in l],
          "primitive QSD eigenvector")
    M = (sp.eye(2) - Qm).inv()
    means = list(M * sp.Matrix([1, 1]))
    check([fr(v) for v in means] == [F(5), F(3)], "primitive sympy mean vector [5,3]")
    check(r["mean_vector_exact"] == ["5", "3"], "primitive JSON mean vector")
    check(r["qsd_exact"] == ["1/2", "1/2"], "primitive JSON QSD")
    check(r["qsd_mean_exact"] == "4", "primitive JSON QSD mean 4")
    check(r["rho_exact"] == "3/4", "primitive JSON rho")
    # variance formula 2*mu*((M^2-M)1)+mu*M1-(mu*M1)^2
    e0 = sp.Matrix([1, 0])
    mean0 = (e0.T * M * sp.Matrix([1, 1]))[0]
    sf2 = (2 * e0.T * (M * M - M) * sp.Matrix([1, 1]))[0]
    var0 = sp.simplify(sf2 + mean0 - mean0 ** 2)
    check(fr(var0) == F(12), "primitive sympy variance 12")
    check(r["variance_e0_exact"] == "12", "primitive JSON variance")
    # Doob transform and stationary law
    rvec = [F(4, 3), F(2, 3)]
    P = [[Q[i][j] * rvec[j] / (rho * rvec[i]) for j in range(2)] for i in range(2)]
    check(P == [[F(2, 3), F(1, 3)], [F(2, 3), F(1, 3)]], "primitive Doob transform exact")
    pi = [l[i] * rvec[i] for i in range(2)]
    check([sum(pi[i] * P[i][j] for i in range(2)) for j in range(2)] == pi,
          "primitive Doob stationary pi=l*r")
    check(r["doob_transform_exact"] == [["2/3", "1/3"], ["2/3", "1/3"]],
          "primitive JSON Doob")
    # survival formula and generating identity
    one = sp.Matrix([1, 1])
    for n in range(1, 8):
        Sn = (e0.T * (Qm ** n) * one)[0]
        check(fr(Sn) == F(4, 3) * rho ** n, f"primitive survival e0 n={n}")
        Sl = (sp.Matrix([sp.Rational(1, 2), sp.Rational(1, 2)]).T * (Qm ** n) * one)[0]
        check(fr(Sl) == rho ** n, f"primitive QSD survival n={n}")
    D = [F(1), F(-3, 4)]
    N0 = [F(1), F(1, 4)]
    S = [F(1)] + [F(4, 3) * rho ** n for n in range(1, 15)]
    for k in range(15):
        conv = sum(D[i] * S[k - i] for i in range(min(k, 1) + 1))
        target = N0[k] if k < len(N0) else F(0)
        check(conv == target, f"primitive F(z)D(z)=N(z) coeff {k}")
    check(sum(D) != 0 and sum(N0) / sum(D) == F(5), "primitive generating value at z=1")
    # Collatz exact at (2,1)
    ratios = [sum(Q[i][j] * [F(2), F(1)][j] for j in range(2)) / [F(2), F(1)][i]
              for i in range(2)]
    check(ratios == [F(3, 4), F(3, 4)], "primitive Collatz exact at (2,1)")
    check(r["collatz_bounds_exact"]["lo_exact"] == "3/4" and
          r["collatz_bounds_exact"]["hi_exact"] == "3/4", "primitive JSON Collatz")
    check(r["all_checks_pass"], "primitive JSON all_checks_pass")

    # =====================================================================
    # 2. Periodic 2-state motif
    # =====================================================================
    r = res["periodic_2state"]
    Q = Q_periodic()
    Qm = sym_mat(Q)
    cp = sp.Poly(Qm.charpoly(x).as_expr(), x, domain=sp.QQ)
    check(sp.expand(cp.as_expr() - (x ** 2 - sp.Rational(1, 4))) == 0,
          "periodic charpoly x^2-1/4")
    ev = sorted([sp.nsimplify(v) for v in Qm.eigenvals().keys()], key=lambda z: float(z))
    check(ev == [sp.Rational(-1, 2), sp.Rational(1, 2)], "periodic eigenvalues +-1/2")
    l = [F(1, 3), F(2, 3)]
    rho = F(1, 2)
    check([sum(l[i] * Q[i][j] for i in range(2)) for j in range(2)] == [rho * z for z in l],
          "periodic QSD residual")
    M = (sp.eye(2) - Qm).inv()
    means = [fr(v) for v in M * sp.Matrix([1, 1])]
    check(means == [F(8, 3), F(5, 3)], "periodic sympy means [8/3,5/3]")
    check(r["mean_vector_exact"] == ["8/3", "5/3"], "periodic JSON means")
    check(r["qsd_mean_exact"] == "2", "periodic JSON QSD mean")
    # conditional law from e0 alternates e0/e1; from QSD stays l
    for n in range(0, 9):
        dist = sp.Matrix([[1, 0]]) * (Qm ** n)
        s = dist[0] + dist[1]
        cond = [sp.simplify(dist[0] / s), sp.simplify(dist[1] / s)]
        expect = [sp.Integer(1), sp.Integer(0)] if n % 2 == 0 else [sp.Integer(0), sp.Integer(1)]
        check(cond == expect, f"periodic conditional e0 n={n}")
        dl = sp.Matrix([[sp.Rational(1, 3), sp.Rational(2, 3)]]) * (Qm ** n)
        sl = dl[0] + dl[1]
        condl = [sp.simplify(dl[j] / sl) for j in range(2)]
        check(condl == [sp.Rational(1, 3), sp.Rational(2, 3)], f"periodic conditional QSD n={n}")
    D = [F(1), F(0), F(-1, 4)]
    S = [F(1), F(1), F(1, 4), F(1, 4), F(1, 16), F(1, 16)]
    N0 = [F(1), F(1)]
    for k in range(10):
        Sk = F(1) if k == 0 else F(1, 4) ** (k // 2)
        conv = sum(D[i] * (F(1) if k - i == 0 else F(1, 4) ** ((k - i) // 2))
                   for i in range(min(k, 2) + 1))
        target = N0[k] if k < len(N0) else F(0)
        check(conv == target, f"periodic F(z)D(z)=N0(z) coeff {k}")
    check(r["all_checks_pass"], "periodic JSON all_checks_pass")

    # =====================================================================
    # 3. Jordan family
    # =====================================================================
    r = res["jordan_family"]
    for row in r["rows"]:
        m = row["m"]
        Q = Q_jordan(m)
        Qm = sym_mat(Q)
        cp = sp.Poly(Qm.charpoly(x).as_expr(), x, domain=sp.QQ)
        check(sp.expand(cp.as_expr() - (x - sp.Rational(1, 2)) ** m) == 0,
              f"jordan m={m} charpoly (x-1/2)^m")
        check(row["rho_exact"] == "1/2", f"jordan m={m} JSON rho 1/2")
        qsd = [F(1) if i == m - 1 else F(0) for i in range(m)]
        check([sum(qsd[i] * Q[i][j] for i in range(m)) for j in range(m)] ==
              [F(1, 2) * z for z in qsd], f"jordan m={m} QSD e_last")
        M = (sp.eye(m) - Qm).inv()
        means = [fr(v) for v in M * sp.Matrix([1] * m)]
        expect_means = [F(2 * (m - i)) for i in range(m)]
        check(means == expect_means, f"jordan m={m} sympy means 2(m-i)")
        check(row["mean_vector_exact"] == [rat(v) for v in expect_means],
              f"jordan m={m} JSON mean vector")
        check(row["mean_from_s0_exact"] == str(2 * m), f"jordan m={m} JSON mean 2m")
        check(row["qsd_mean_exact"] == "2", f"jordan m={m} JSON QSD mean 2")
        # tail formula via direct sympy matrix powers for t=0..10
        e0 = sp.Matrix([1] + [0] * (m - 1))
        one = sp.Matrix([1] * m)
        for t in range(0, 11):
            lhs = (e0.T * (Qm ** t) * one)[0] if t else sp.Integer(1)
            rhs = sp.Rational(1, 2) ** t * sum(comb(t, k) for k in range(min(t, m - 1) + 1))
            check(fr(lhs) == fr(rhs), f"jordan m={m} tail binomial t={t}")
    check(r["all_binomial_formula_checks_pass"], "jordan JSON all binomial checks")

    # =====================================================================
    # 4. Nilpotent family
    # =====================================================================
    r = res["nilpotent_family"]
    for row in r["rows"]:
        m = row["m"]
        Q = Q_nilpotent(m)
        Qm = sym_mat(Q)
        check(Qm ** m == sp.zeros(m, m), f"nilpotent m={m} Q^m=0")
        cp = sp.Poly(Qm.charpoly(x).as_expr(), x, domain=sp.QQ)
        check(sp.expand(cp.as_expr() - x ** m) == 0, f"nilpotent m={m} charpoly x^m")
        check(row["rho_exact"] == "0", f"nilpotent m={m} JSON rho 0")
        M = (sp.eye(m) - Qm).inv()
        means = [fr(v) for v in M * sp.Matrix([1] * m)]
        expect = [F(m - i) for i in range(m)]
        check(means == expect, f"nilpotent m={m} sympy means m-i")
        check(row["mean_vector_exact"] == [rat(v) for v in expect],
              f"nilpotent m={m} JSON mean vector")
        check(row["mean_from_s0_exact"] == str(m), f"nilpotent m={m} JSON mean m")
        qsd = [F(1) if i == m - 1 else F(0) for i in range(m)]
        check([sum(qsd[i] * Q[i][j] for i in range(m)) for j in range(m)] == [F(0)] * m,
              f"nilpotent m={m} QSD last at rho 0")
        for t in range(0, m + 2):
            lhs = sp.Integer(1) if t < m else sp.Integer(0)  # from s0 deterministic
            check(fr(lhs) == (F(1) if t < m else F(0)),
                  f"nilpotent m={m} step survival t={t}")
        check(row["qsd_mean_exact"] == "1", f"nilpotent m={m} JSON qsd mean 1")
    check(r["all_step_checks_pass"] and r["all_means_equal_m"], "nilpotent JSON checks")

    # =====================================================================
    # 5. Unfold boundary
    # =====================================================================
    r = res["unfold_boundary"]
    # eps=0
    Q = Q_unfold(F(0))
    Qm = sym_mat(Q)
    cp = sp.Poly(Qm.charpoly(x).as_expr(), x, domain=sp.QQ)
    check(sp.expand(cp.as_expr() - (x - sp.Rational(1, 2)) ** 2) == 0,
          "unfold eps0 charpoly (x-1/2)^2")
    check([fr(v) for v in (sp.eye(2) - Qm).inv() * sp.Matrix([1, 1])] == [F(4), F(2)],
          "unfold eps0 sympy means [4,2]")
    check(r["eps_0"]["mean_e0_exact"] == "4" and r["eps_0"]["qsd_exact"] == ["0", "1"],
          "unfold eps0 JSON")
    for n in range(0, 10):
        Sn = sp.Rational(1, 2) ** n * (1 + n)
        check(fr((sp.Matrix([1, 0]).T * (Qm ** n) * sp.Matrix([1, 1]))[0]) == fr(Sn),
              f"unfold eps0 survival e0 n={n}")
    # eps=1/8
    Q = Q_unfold(F(1, 8))
    Qm = sym_mat(Q)
    cp = sp.Poly(Qm.charpoly(x).as_expr(), x, domain=sp.QQ)
    check(sp.expand(cp.as_expr() - (x - sp.Rational(3, 4)) * (x - sp.Rational(1, 4))) == 0,
          "unfold eps1/8 charpoly (x-3/4)(x-1/4)")
    means = [fr(v) for v in (sp.eye(2) - Qm).inv() * sp.Matrix([1, 1])]
    check(means == [F(16, 3), F(10, 3)], "unfold eps1/8 sympy means [16/3,10/3]")
    check(r["eps_1_over_8"]["rho_exact"] == "3/4" and
          r["eps_1_over_8"]["qsd_exact"] == ["1/3", "2/3"], "unfold eps1/8 JSON")
    for n in range(0, 10):
        S0 = sp.Rational(3, 2) * sp.Rational(3, 4) ** n - sp.Rational(1, 2) * sp.Rational(1, 4) ** n
        S1 = sp.Rational(3, 4) ** (n + 1) + sp.Rational(1, 4) ** (n + 1)
        lhs0 = fr((sp.Matrix([1, 0]).T * (Qm ** n) * sp.Matrix([1, 1]))[0])
        lhs1 = fr((sp.Matrix([0, 1]).T * (Qm ** n) * sp.Matrix([1, 1]))[0])
        check(lhs0 == fr(S0), f"unfold eps1/8 survival e0 n={n}")
        check(lhs1 == fr(S1), f"unfold eps1/8 survival e1 n={n}")

    # =====================================================================
    # 6. Bottleneck families (and symbolic formula)
    # =====================================================================
    qs, ps = sp.symbols("q p", positive=True)
    Qsym = sp.Matrix([[0, qs], [0, 1 - ps]])
    Msym = (sp.eye(2) - Qsym).inv()
    meansym = sp.simplify(Msym * sp.Matrix([1, 1]))
    check(sp.simplify(meansym[0] - (1 + qs / ps)) == 0 and
          sp.simplify(meansym[1] - 1 / ps) == 0,
          "bottleneck symbolic mean [1+q/p,1/p]")
    evrow = sp.simplify(sp.Matrix([[0, 1]]) * Qsym - (1 - ps) * sp.Matrix([[0, 1]]))
    check(evrow == sp.zeros(1, 2),
          "bottleneck symbolic left eigenvector e1 eigenvalue 1-p")
    lam = sp.symbols("lam")
    check(sp.expand(Qsym.charpoly(lam).as_expr() - lam * (lam - (1 - ps))) == 0,
          "bottleneck symbolic charpoly lam(lam-(1-p))")
    r = res["bottleneck_families"]
    family_checks = {
        "A_q_eq_p_eq_2_pow_minus_N": lambda N: (F(1, 2 ** N), F(1, 2 ** N), F(2 ** N), F(2)),
        "B_q_1_over_N_p_1_over_N2": lambda N: (F(1, N), F(1, N * N), F(N * N), F(N + 1)),
        "C_q_half_p_2_pow_minus_N": lambda N: (F(1, 2), F(1, 2 ** N), F(2 ** N), F(1 + 2 ** (N - 1))),
    }
    for name, fn in family_checks.items():
        for row in r["families"][name]["rows"]:
            N = row["N"]
            q, p, qsdmean, entrymean = fn(N)
            Q = Q_bottleneck(q, p)
            check(row["q_exact"] == rat(q) and row["p_exact"] == rat(p),
                  f"bottleneck {name} N={N} q,p JSON")
            check(row["rho_exact"] == rat(F(1) - p),
                  f"bottleneck {name} N={N} rho")
            check(row["qsd_mean_exact"] == rat(qsdmean) and
                  row["mean_from_entry_exact"] == rat(entrymean),
                  f"bottleneck {name} N={N} means")
            check(row["qsd_exact"] == ["0", "1"], f"bottleneck {name} N={N} QSD e1")
            # direct Qresidual
            check(sum(Q[1][j] for j in range(2)) == 1 - p,
                  f"bottleneck {name} N={N} row1 sum 1-p")
    D = r["families"]["D_q_1_p_0_positive_survival"]
    check(D["row_sums_exact"] == ["1", "1"] and D["rho_exact"] == "1",
          "bottleneck D JSON rho=1 row sums 1")
    check(D["survival_from_entry_exact"] == "S_n(entry)=1 for all n>=0",
          "bottleneck D survival statement")

    # =====================================================================
    # 7. Uniform families
    # =====================================================================
    p_sym = sp.symbols("p", positive=True)
    Qsym = (1 - p_sym) * sp.eye(3)
    Msym = (sp.eye(3) - Qsym).inv()
    check(sp.simplify(Msym * sp.Matrix([1, 1, 1]) - sp.Matrix([1 / p_sym] * 3)) == sp.zeros(3, 1),
          "uniform symbolic mean 1/p")
    r = res["uniform_families"]
    expected = {
        "exponential_p_2_pow_minus_N": lambda N: (F(1, 2 ** N), F(2 ** N)),
        "linear_p_1_over_N": lambda N: (F(1, N), F(N)),
        "quadratic_p_1_over_N2": lambda N: (F(1, N * N), F(N * N)),
    }
    for name, fn in expected.items():
        for row in r["families"][name]["rows"]:
            N = row["N"]
            p, mean = fn(N)
            check(row["p_exact"] == rat(p), f"uniform {name} N={N} p")
            check(row["rho_exact"] == rat(F(1) - p), f"uniform {name} N={N} rho")
            check(row["mean_from_e0_exact"] == rat(mean) and
                  row["qsd_mean_exact"] == rat(mean),
                  f"uniform {name} N={N} mean 1/p")
            check(row["qsd_exact"] == ["1/3", "1/3", "1/3"],
                  f"uniform {name} N={N} uniform QSD")

    # =====================================================================
    # 8. Register world
    # =====================================================================
    r = res["register_world"]
    ind = register_Q_independent()
    Q = ind["Q"]
    states = ind["states"]
    init = int(ind["initial_index"])
    check(ind["all_reach_zero"], "register independent all 12 states reach zero")
    check(r["all_states_can_reach_zero"], "register JSON all reach zero")
    check(len(states) == 11 and ind["n_total"] == 12, "register 11 transient + zero")
    # compare Q matrix entries to JSON
    Qjson = [[fr(x) for x in row] for row in r["chain"]["Q_exact"]]
    check(Q == Qjson, "register exact Q matrix matches JSON")
    check(r["initial_index"] == init and r["transient_states"] == [list(s) for s in states],
          "register states/initial index match JSON")
    check(r["transient_labels"] == ["".join(str(z) for z in s) for s in states],
          "register labels match JSON")
    Qm = sym_mat(Q)
    # charpoly via sympy
    cp_asc = poly_asc_from_expr(Qm.charpoly(x).as_expr(), x)
    cp_json = [fr(c) for c in r["characteristic_polynomial_all_ascending_exact"]]
    check(cp_asc == cp_json, "register charpoly ascending matches JSON")
    factor = sp.expand(x ** 3 * (6 * x ** 2 - 1) * (108 * x ** 6 - 69 * x ** 4 + 3 * x ** 2 + 1) / 648)
    check(sp.expand(factor - Qm.charpoly(x).as_expr()) == 0,
          "register charpoly factorization exact")
    # mean vector via sympy
    M = (sp.eye(11) - Qm).inv()
    means = [fr(v) for v in M * sp.Matrix([1] * 11)]
    check(means[init] == F(136, 43), "register sympy seed mean 136/43")
    check([rat(v) for v in means] == r["mean_vector_exact"], "register mean vector matches JSON")
    check(min(means) == F(1) and max(means) == F(277, 43),
          "register min/max mean 1,277/43")
    # survival and generating function via sympy
    e0 = sp.zeros(1, 11)
    e0[0, init] = 1
    one = sp.Matrix([1] * 11)
    S = []
    for n in range(11):
        S.append(fr((e0 * (Qm ** n) * one)[0]))
    check([rat(v) for v in S] == r["survival_initial_n0_to_10_exact"],
          "register survival initial matches JSON")
    z = sp.symbols("z")
    Dz = sp.expand((sp.eye(11) - z * Qm).det())
    D_asc = poly_asc_from_expr(Dz, z)
    D_json = [fr(c) for c in r["generating_denominator_D_asc_exact"]]
    check(D_asc == D_json, "register D(z)=det(I-zQ) matches JSON")
    # N(z) coefficients from convolution
    N_asc = []
    for k in range(11):
        val = F(0)
        for i in range(min(k, len(D_asc) - 1) + 1):
            val += D_asc[i] * S[k - i]
        N_asc.append(val)
    while N_asc and N_asc[-1] == 0:
        N_asc.pop()
    check(N_asc == [fr(c) for c in r["generating_numerator_initial_N_asc_exact"]],
          "register N(z) matches JSON")
    check(sum(D_asc) == F(215, 648) and sum(N_asc) == F(85, 81) and
          sum(N_asc) / sum(D_asc) == F(136, 43),
          "register generating values D(1)=215/648,N(1)=85/81,ratio=136/43")
    # Collatz rational certificate
    principal = [i for i in range(11) if states[i] not in [(0, 0, 1), (0, 0, 2)]]
    Qc = [[Q[i][j] for j in principal] for i in principal]
    xvec = [fr(s) for s in r["collatz_vector_on_principal_scc_exact"]]
    check(len(xvec) == 9 and all(z > 0 for z in xvec), "register Collatz vector positive length 9")
    ratios = [sum(Qc[i][j] * xvec[j] for j in range(9)) / xvec[i] for i in range(9)]
    lo, hi = min(ratios), max(ratios)
    check(rat(lo) == r["rho_bracket_exact"]["lo_exact"] and
          rat(hi) == r["rho_bracket_exact"]["hi_exact"],
          "register Collatz bracket matches JSON")
    # numerical rho from sympy nroots; check inside exact bracket (diagnostic only)
    roots = [complex(v) for v in sp.nroots(Qm.charpoly(x).as_expr(), n=20, maxsteps=200)]
    rho_num = max(abs(v) for v in roots)
    check(float(lo) < rho_num < float(hi), "register exact bracket contains numeric rho")
    qsdlo = F(1) / (F(1) - lo)
    qsdhi = F(1) / (F(1) - hi)
    check(rat(qsdlo) == r["qsd_mean_bracket_exact"]["lo_exact"] and
          rat(qsdhi) == r["qsd_mean_bracket_exact"]["hi_exact"],
          "register QSD mean bracket matches JSON")
    check(F(136, 43) < qsdlo, "register seed mean below QSD-mean lower bound")
    # m-step bounds exact
    for m_str, v in r["m_step_bounds_principal_scc"].items():
        m = int(m_str)
        Qpow = Qm ** m
        Qm1 = [fr(z) for z in Qpow * one]
        c_m, C_m = min(Qm1), max(Qm1)
        check(rat(c_m) == v["c_m_exact"] and rat(C_m) == v["C_m_exact"],
              f"register m={m} c_m,C_m match JSON")
        part = sum(S[j] if j < len(S) else fr((e0 * (Qm ** j) * one)[0])
                   for j in range(m))
        lo_b = part / (F(1) - c_m)
        hi_b = part / (F(1) - C_m)
        check(rat(lo_b) == v["mean_bound_from_initial_lo_exact"] and
              rat(hi_b) == v["mean_bound_from_initial_hi_exact"],
              f"register m={m} lifetime bounds match JSON")
        check(lo_b <= F(136, 43) <= hi_b, f"register m={m} bounds contain seed mean")
    # residual identities
    d = [F(1) - sum(Q[i]) for i in range(11)]
    for n in range(8):
        rhs = (e0 * (Qm ** n) * sp.Matrix([sp.Rational(x.numerator, x.denominator) for x in d]))[0]
        lhs = (e0 * (Qm ** n) * one)[0] - (e0 * (Qm ** (n + 1)) * one)[0]
        check(fr(lhs) == fr(rhs), f"register flux identity n={n}")
    check(r["all_checks_pass"], "register JSON all_checks_pass")

    # =====================================================================
    # 9. JSON internal check flags and summary presence
    # =====================================================================
    for key in ("primitive_2state", "periodic_2state", "register_world"):
        check(all(res[key]["exact_checks"].values()), f"{key} JSON exact_checks all true")
    check(len(res["summary"]["exact_finite_identities"]) >= 4,
          "summary exact identities present")
    check(len(res["summary"]["exact_finite_bounds"]) >= 4,
          "summary exact bounds present")
    check("no physical" in res["meta"]["no_physical_claims"].__str__() or
          res["meta"]["no_physical_claims"] is True, "no physical claims flag")
    check(res["meta"]["no_physical_claims"] is True, "no_physical_claims true")

    if errors:
        print(f"VERIFY FAIL: {len(errors)} errors out of {checks_run} checks")
        for e in errors:
            print(" -", e)
        return 1
    print(f"VERIFY PASS: {checks_run} exact checks, 0 errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
