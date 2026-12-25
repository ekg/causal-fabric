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

# ---------------------------------------------------------------------------
# Extended bounded operational solver B: all labeled maps for bounded q
# ---------------------------------------------------------------------------
def _obs_sig_b(n, t, obs):
    nst = 1 << (n * t)
    out = []
    for s in range(nst):
        v = 0; pos = 0
        for r in range(t):
            for i in obs:
                if (s >> (n*i*0 + n*r + i)) & 1:
                    v |= 1 << pos
                pos += 1
        out.append(v)
    return out

def _ceil_log2_b(q):
    return 0 if q <= 1 else (q - 1).bit_length()

def min_operational_labeled(n, observers, demands, t, max_q=4, max_sig=4):
    """Independent solver B: enumerate all labeled maps (not set partitions)."""
    from itertools import product
    nst = 1 << (n * t)
    if nst > 64: raise ValueError("cap")
    sigs = {}; uniqs = {}
    for name, obs, w in observers:
        sig = _obs_sig_b(n, t, obs)
        sigs[name] = sig; uniqs[name] = sorted(set(sig))
        if len(uniqs[name]) > max_sig: raise ValueError("sig cap")
    # all maps for each observer and q=1..max_q; key by function tuple on unique inputs
    options = {}
    for name, obs, w in observers:
        u = uniqs[name]; opts = []
        seen = set()
        for q in range(1, max_q + 1):
            for vals in product(range(q), repeat=len(u)):
                # canonical quotient cost determined by number of values used
                used = len(set(vals))
                if used == 0: continue
                key = tuple(vals)
                if key in seen: continue
                seen.add(key)
                opts.append((vals, used))
        options[name] = (u, opts)
    # To reduce, for each observer group options by values tuple (already); product may be large but capped.
    best = None; tested = 0
    for combo in product(*[options[name][1] for name, _, _ in observers]):
        if len(observers) > 2: raise ValueError("bounded solver B supports <=2 observers")
        tested += 1
        maps = {}; alph = {}
        for (name, obs, w), (vals, used) in zip(observers, combo):
            u = uniqs[name]; mp = {u[i]: vals[i] for i in range(len(u))}
            maps[name] = tuple(mp[s] for s in sigs[name])
            alph[name] = max(vals) + 1  # not used; cost uses used classes below
        # cost uses used distinct values
        cost = 0
        for (name, obs, w), (vals, used) in zip(observers, combo):
            cost += w * _ceil_log2_b(used)
        # feasibility using direct target state bits
        ok = True
        for did, tmasks, side, dec in demands:
            side_sig = _obs_sig_b(n, t, side)
            target_vals = []
            for s in range(nst):
                vals = []
                for r in range(t):
                    block = (s >> (n*r)) & ((1 << n) - 1)
                    for m in tmasks:
                        vals.append((block & m).bit_count() & 1)
                target_vals.append(tuple(vals))
            seen = {}
            for s in range(nst):
                key = (side_sig[s], tuple(maps[v][s] for v in dec))
                if key in seen and seen[key] != target_vals[s]:
                    ok = False; break
                seen[key] = target_vals[s]
            if not ok: break
        if ok and (best is None or cost < best[0]):
            best = (cost, tested, maps, alph, combo)
    if best is None:
        return {"ok": True, "feasible": False, "value": None, "tested_labeled_combinations": tested}
    cost, tested, maps, alph, combo = best
    return {"ok": True, "feasible": True, "value": cost,
            "message_tables": {k: list(v) for k, v in maps.items()},
            "tested_labeled_combinations": tested, "solver": "labeled_maps_B"}
