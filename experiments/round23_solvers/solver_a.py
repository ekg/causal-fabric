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
    # inequalities: edges rows A x >= 1; nonnegativity x_i >= 0 encoded +x_i >= 0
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

# ---------------------------------------------------------------------------
# Extended bounded operational solver A: canonical partitions of observed bits
# ---------------------------------------------------------------------------
from itertools import product

def _ceil_log2(q):
    if q <= 1: return 0
    return (q - 1).bit_length()

def _obs_signatures(n, t, obs):
    """For each state index s in range(2^(n*t)), observed projection integer."""
    out = []
    nst = 1 << (n * t)
    for s in range(nst):
        val = 0; pos = 0
        for r in range(t):
            for i in obs:
                if (s >> (n * r + i)) & 1:
                    val |= 1 << pos
                pos += 1
        out.append(val)
    return out

def _partitions_of(objs):
    """All set partitions as canonical restricted-growth tuples."""
    if not objs:
        return [()]
    first, rest = objs[0], objs[1:]
    out = []
    def rec(parts, idx):
        if idx == len(objs):
            out.append(tuple(parts)); return
        x = objs[idx]
        for b in range(max(parts) + 1 if parts else 0):
            parts.append(b); rec(parts, idx + 1); parts.pop()
        parts.append(max(parts) + 1 if parts else 0); rec(parts, idx + 1); parts.pop()
    rec([0], 1)
    return out

def _partition_for_tuples(tuples):
    """Return canonical partition tuple for a tuple of repeated values."""
    mapping = {}; nxt = 0; out = []
    for v in tuples:
        if v not in mapping:
            mapping[v] = nxt; nxt += 1
        out.append(mapping[v])
    return tuple(out)

def min_operational_finite(n, observers, demands, t, max_sig=4):
    """Exact bounded nonlinear operational solver by canonical partitions.

    observers: [(name, sorted obs indices, weight)]
    demands: [(id, target_masks list, side_info indices, decoder names)]
    Searches all set partitions of each observer's observed signature set.
    Returns exact min ceiling-bit cost and table witnesses, or infeasible.
    """
    nst = 1 << (n * t)
    if nst > 64:
        raise ValueError("bounded solver state cap 64")
    obs_sigs = {}
    parts = {}
    for name, obs, w in observers:
        sig = _obs_signatures(n, t, obs)
        uniq = sorted(set(sig))
        if len(uniq) > max_sig:
            raise ValueError(f"observed signature cap exceeded for {name}: {len(uniq)}")
        obs_sigs[name] = (sig, uniq)
        parts[name] = _partitions_of(uniq)
    best = None; tested = 0
    for choice in product(*[parts[name] for name, _, _ in observers]):
        tested += 1
        maps = {}
        alph = {}
        for (name, obs, w), p in zip(observers, choice):
            sig, uniq = obs_sigs[name]
            sig_to_class = {u: p[idx] for idx, u in enumerate(uniq)}
            maps[name] = tuple(sig_to_class[s] for s in sig)
            alph[name] = max(p) + 1 if p else 0
        # feasibility
        ok = True
        for did, tmasks, side, dec in demands:
            side_sig = _obs_signatures(n, t, side)
            tgt = _obs_signatures(n, t, [])
            # compute target signatures for masks
            target_vals = []
            for s in range(nst):
                vals = []
                for r in range(t):
                    block = (s >> (n * r)) & ((1 << n) - 1)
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
        if not ok: continue
        cost = sum(w * _ceil_log2(alph[name]) for name, obs, w in observers)
        if best is None or cost < best[0]:
            best = (cost, alph, maps, choice)
    if best is None:
        return {"ok": True, "feasible": False, "value": None, "tested_partition_combinations": tested}
    cost, alph, maps, choice = best
    return {"ok": True, "feasible": True, "value": cost, "alphabet_sizes": alph,
            "message_tables": {k: list(v) for k, v in maps.items()},
            "partition_choice": {name: list(p) for (name, _, _), p in zip(observers, choice)},
            "tested_partition_combinations": tested,
            "solver": "partitions_A"}
