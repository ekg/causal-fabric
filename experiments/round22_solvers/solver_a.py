"""Solver A: exact primal LP vertex enumeration and exhaustive finite partition solver.

Only stdlib/fractions; independent of solver_b.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations, product


def solve_linear(A, b):
    n = len(A)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    row = 0
    for col in range(n):
        piv = next((r for r in range(row, n) if M[r][col] != 0), None)
        if piv is None:
            continue
        M[row], M[piv] = M[piv], M[row]
        pv = M[row][col]
        M[row] = [x / pv for x in M[row]]
        for r in range(n):
            if r != row and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][j] - f * M[row][j] for j in range(n + 1)]
        row += 1
    if row < n:
        return None
    return [M[i][n] for i in range(n)]


def cover_check(n, edges, w, x):
    if any(v < 0 for v in x):
        return False
    if any(sum(x[v] for v in e) < 1 for e in edges):
        return False
    val = sum(Fraction(w[v]) * x[v] for v in range(n))
    return val


def minimize_cover(n, edges, weights):
    """Primal fractional cover LP: min sum w_v x_v, x>=0, sum_{v in e} x_v>=1."""
    if any(len(e) == 0 for e in edges):
        return {"feasible": False, "reason": "empty hyperedge"}
    w = [Fraction(x) for x in weights]
    eqs = []
    for v in range(n):
        row = [Fraction(0)] * n
        row[v] = 1
        eqs.append((row, Fraction(0)))
    for e in edges:
        row = [Fraction(0)] * n
        for v in e:
            row[v] = 1
        eqs.append((row, Fraction(1)))
    best = None
    best_x = None
    opt_vertices = []
    for inds in combinations(range(len(eqs)), n):
        x = solve_linear([eqs[i][0] for i in inds], [eqs[i][1] for i in inds])
        if x is None:
            continue
        if any(x[v] < 0 for v in range(n)):
            continue
        if any(sum(x[v] for v in e) < 1 for e in edges):
            continue
        val = sum(w[v] * x[v] for v in range(n))
        if best is None or val < best:
            best, best_x, opt_vertices = val, x, [x]
        elif val == best and x not in opt_vertices:
            opt_vertices.append(x)
    if best is None:
        return {"feasible": True, "optimal": Fraction(0) if not edges else None,
                "witness": [Fraction(0)] * n if not edges else None,
                "all_opt_vertices": []}
    return {"feasible": True, "optimal": best, "witness": best_x,
            "all_opt_vertices": opt_vertices}


# Finite partition enumeration (RGS) for small joint blocks / constants-forbidden base
def set_partitions(n):
    out = []
    def rec(i, cur, mx):
        if i == n:
            out.append(tuple(cur)); return
        for lab in range(mx + 1):
            cur.append(lab); rec(i + 1, cur, max(mx, lab + 1)); cur.pop()
    rec(0, [], 0)
    return out


def meet_discrete(p, q):
    return len({(p[i], q[i]) for i in range(len(p))}) == len(p)


def exhaustive_pair_graph(n, edges, states=4, constants_allowed=True, weights=None):
    ps = set_partitions(states)
    if not constants_allowed:
        ps = [p for p in ps if len(set(p)) >= 2]
    qs = [len(set(p)) for p in ps]
    compat = [[meet_discrete(ps[i], ps[j]) for j in range(len(ps))] for i in range(len(ps))]
    if weights is None:
        weights = [1] * n
    best_prod = None
    best_ceil = None
    best_profile = None
    # recursive assignment with edge pruning
    chosen = []
    def rec(v):
        nonlocal best_prod, best_ceil, best_profile
        if v == n:
            prof = [qs[i] for i in chosen]
            prod = 1
            cbits = 0
            for q in prof:
                prod *= q
                cbits += 0 if q <= 1 else (q - 1).bit_length()
            if best_prod is None or prod < best_prod:
                best_prod, best_profile = prod, prof
            if best_ceil is None or cbits < best_ceil:
                best_ceil = cbits
            return
        for pid in range(len(ps)):
            ok = True
            for u, w2 in edges:
                if w2 == v and u < v and not compat[chosen[u]][pid]:
                    ok = False; break
            if not ok:
                continue
            chosen.append(pid); rec(v + 1); chosen.pop()
    rec(0)
    return {"min_product": best_prod, "min_ceil_bits": best_ceil,
            "profile": best_profile, "partition_count": len(ps)}


def distributed_addmod_exact(t):
    """Exact local partition enumeration for target (x+y) mod 2^t."""
    n = 1 << t
    ps = set_partitions(n)
    best_prod = None
    best_profile = None
    feasible = 0
    for p in ps:
        for q in ps:
            seen = {}
            ok = True
            for x in range(n):
                for y in range(n):
                    key = (p[x], q[y])
                    val = (x + y) % n
                    if key in seen and seen[key] != val:
                        ok = False; break
                    seen[key] = val
                if not ok: break
            if not ok: continue
            feasible += 1
            prof = (len(set(p)), len(set(q)))
            prod = prof[0] * prof[1]
            if best_prod is None or prod < best_prod:
                best_prod, best_profile = prod, list(prof)
    return {"t": t, "local_alphabet": n, "feasible_pairs": feasible,
            "distributed_min_product": best_prod, "distributed_profile": best_profile,
            "common_source_min_product": n}


def mais_undirected(n, edges):
    """Brute maximum independent set of an undirected graph."""
    best = 0
    best_sets = []
    for r in range(n + 1):
        found = []
        for comb in combinations(range(n), r):
            S = set(comb)
            if all(not (u in S and v in S) for u, v in edges):
                found.append(list(comb))
        if found:
            best = r
            best_sets = found
    return {"mais": best, "sets": best_sets}


def exact_k4_t2_directions():
    """Exact GF(4) projective directions on 16 states; independent of solver_b."""
    def mul(a, b):
        r = 0
        for bit in (0, 1):
            if (b >> bit) & 1:
                r ^= a << bit
        for deg in (3, 2):
            if (r >> deg) & 1:
                r ^= 0b111 << (deg - 2)
        return r & 3
    dirs = [tuple(x ^ mul(c, y) for x in range(4) for y in range(4)) for c in range(4)]
    pair_ok = all(len({(dirs[i][s], dirs[j][s]) for s in range(16)}) == 16
                  for i in range(4) for j in range(i + 1, 4))
    return {"ok": pair_ok, "directions": 4, "classes": 4, "product": 4 ** 4}
