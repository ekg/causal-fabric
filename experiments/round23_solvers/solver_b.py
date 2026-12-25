"""Solver B: independent dual packing exact rational LP by vertex enumeration."""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations


def _solve(mat, rhs):
    n = len(mat)
    aug = [[Fraction(v) for v in mat[i]] + [Fraction(rhs[i])] for i in range(n)]
    for c in range(n):
        p = next((r for r in range(c, n) if aug[r][c] != 0), None)
        if p is None:
            return None
        aug[c], aug[p] = aug[p], aug[c]
        div = aug[c][c]
        for j in range(c, n + 1):
            aug[c][j] /= div
        for r in range(n):
            if r != c and aug[r][c] != 0:
                f = aug[r][c]
                for j in range(c, n + 1):
                    aug[r][j] -= f * aug[c][j]
    return [aug[i][n] for i in range(n)]


def max_dual_packing(n_vars, edges, weights):
    """max sum_e y_e s.t. for each v, sum_{e∋v} y_e <= w_v, y_e>=0."""
    m = len(edges)
    if m == 0:
        return {"ok": True, "value": Fraction(0), "y": []}
    # constraints: B y <= w (rows for each vertex), -y_e <= 0
    rows = []; rhs = []; labels = []
    for v in range(n_vars):
        rows.append([Fraction(1 if v in e else 0) for e in edges])
        rhs.append(Fraction(weights[v])); labels.append(("vertex", v))
    for e in range(m):
        rows.append([Fraction(-1 if j == e else 0) for j in range(m)])
        rhs.append(Fraction(0)); labels.append(("nonneg", e))
    best = None
    for combo in combinations(range(len(rows)), m):
        sol = _solve([rows[i] for i in combo], [rhs[i] for i in combo])
        if sol is None:
            continue
        feasible = all(sum(rows[j][k] * sol[k] for k in range(m)) <= rhs[j]
                       for j in range(len(rows)))
        if not feasible:
            continue
        val = sum(sol)
        if best is None or val > best[0]:
            best = (val, sol, [labels[i] for i in combo])
    if best is None:
        return {"ok": False, "reason": "no_dual_vertex"}
    val, y, active = best
    return {"ok": True, "value": val, "y": y, "active": active,
            "solver": "dual_packing_vertex_enumeration"}


def verify_primal_dual(n_vars, edges, weights, primal_x, dual_y):
    x = [Fraction(v) for v in primal_x]; y = [Fraction(v) for v in dual_y]
    primal_ok = all(v >= 0 for v in x) and all(sum(x[v] for v in e) >= 1 for e in edges)
    dual_ok = all(v >= 0 for v in y) and all(sum(y[ei] for ei, e in enumerate(edges) if v in e) <= weights[v]
                                          for v in range(n_vars))
    pval = sum(Fraction(weights[v]) * x[v] for v in range(n_vars))
    dval = sum(y)
    return {"ok": primal_ok and dual_ok and pval == dval,
            "primal_ok": primal_ok, "dual_ok": dual_ok,
            "primal_value": pval, "dual_value": dval}
