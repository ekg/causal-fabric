"""Solver A: primal exact rational LP by active-set vertex enumeration."""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations


def solve_square(mat, rhs):
    n = len(mat)
    a = [[Fraction(x) for x in row] + [Fraction(rhs[i])] for i, row in enumerate(mat)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if a[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        a[col], a[piv] = a[piv], a[col]
        pv = a[col][col]
        a[col] = [x / pv for x in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0:
                fac = a[r][col]
                a[r] = [a[r][j] - fac * a[col][j] for j in range(n + 1)]
    return [a[i][n] for i in range(n)]


def min_cover_primal(n_vars, edges, weights):
    """min sum w_v x_v s.t. sum_{v in e} x_v >= 1, x_v>=0."""
    w = [Fraction(x) for x in weights]
    if len(w) != n_vars:
        raise ValueError("weights length")
    if not edges:
        return {"ok": True, "value": Fraction(0), "x": [Fraction(0)] * n_vars,
                "active": []}
    # inequalities: edges rows A x >= 1; nonnegativity x_i >= 0 encoded -x_i >= 0
    rows = []
    rhs = []
    labels = []
    for ei, e in enumerate(edges):
        row = [Fraction(1 if v in e else 0) for v in range(n_vars)]
        rows.append(row); rhs.append(Fraction(1)); labels.append(("edge", ei))
    for i in range(n_vars):
        row = [Fraction(1 if j == i else 0) for j in range(n_vars)]
        rows.append(row); rhs.append(Fraction(0)); labels.append(("nonneg", i))
    best = None
    m = len(rows)
    for combo in combinations(range(m), n_vars):
        mat = [rows[i] for i in combo]
        b = [rhs[i] for i in combo]
        sol = solve_square(mat, b)
        if sol is None:
            continue
        feasible = all(sum(rows[j][k] * sol[k] for k in range(n_vars)) >= rhs[j] for j in range(m))
        if not feasible:
            continue
        val = sum(w[k] * sol[k] for k in range(n_vars))
        if best is None or val < best[0]:
            best = (val, sol, [labels[i] for i in combo])
    if best is None:
        return {"ok": False, "reason": "infeasible_or_no_vertex"}
    val, sol, active = best
    # verify optimality by checking all feasible vertices? vertex enumeration inherently.
    return {"ok": True, "value": val, "x": sol, "active": active,
            "solver": "primal_active_vertex_enumeration"}
