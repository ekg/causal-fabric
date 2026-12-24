"""Two independent exact solvers for weighted fractional vertex cover,
joint-encoding LP bounds, witnesses and checkable dual certificates.

Solver A: exact vertex enumeration of primal/dual polytopes (Fraction Gaussian).
Solver B: half-integral primal cover enumeration plus exact rational simplex
for the dual fractional-matching LP.  Self-contained; exact Fraction only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations, product

CAPS = {"n_max": 4, "simplex_edges_max": 6, "direction_t_max": 3}


def unlabeled_graphs(n):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    seen = {}
    for mask in range(1 << len(pairs)):
        es = tuple(pairs[k] for k in range(len(pairs)) if (mask >> k) & 1)
        best = None
        for pm in permutations(range(n)):
            c = tuple(sorted((min(pm[u], pm[v]), max(pm[u], pm[v])) for u, v in es))
            if best is None or c < best:
                best = c
        if best not in seen:
            seen[best] = (n, es)
    return tuple(sorted(seen.values(), key=lambda g: (len(g[1]), g[1])))


def solve_linear(A, b):
    n = len(A)
    if n == 0:
        return ()
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    for c in range(n):
        p = None
        for r in range(c, n):
            if M[r][c] != 0:
                p = r; break
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        v = M[c][c]
        for j in range(c, n + 1):
            M[c][j] /= v
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                for j in range(c, n + 1):
                    M[r][j] -= f * M[c][j]
    return tuple(M[i][n] for i in range(n))


def primal_vertices(n, edges):
    cons = []
    for v in range(n):
        row = [0] * n; row[v] = 1; cons.append((row, 1))  # x_v >=0 tight =0 (rhs0)
        cons[-1] = (row, 0)
    for u, v in edges:
        row = [0] * n; row[u] = row[v] = 1; cons.append((row, 1))
    verts = set()
    for idx in combinations(range(len(cons)), n):
        x = solve_linear([cons[i][0] for i in idx], [cons[i][1] for i in idx])
        if x is None: continue
        if any(z < 0 for z in x): continue
        if any(x[u] + x[v] < 1 for u, v in edges): continue
        verts.add(x)
    return tuple(sorted(verts))


def dual_vertices(n, edges, weights):
    m = len(edges)
    if m == 0:
        return ((),)
    # constraints: y_e >=0 (rhs0) and vertex sums <= w_v (tight equality rhs w_v)
    cons = []
    for e in range(m):
        row = [0] * m; row[e] = 1; cons.append((row, 0))
    for v in range(n):
        row = [0] * m
        for ei, (u, w) in enumerate(edges):
            if u == v or w == v:
                row[ei] = 1
        cons.append((row, weights[v]))
    verts = set()
    for idx in combinations(range(len(cons)), m):
        y = solve_linear([cons[i][0] for i in idx], [cons[i][1] for i in idx])
        if y is None: continue
        if any(z < 0 for z in y): continue
        if any(sum(y[ei] for ei, (u, w) in enumerate(edges)
                   if u == v or w == v) > weights[v] for v in range(n)):
            continue
        verts.add(y)
    return tuple(sorted(verts))


def solve_vertex_solver(n, edges, weights):
    pv = primal_vertices(n, edges)
    if not pv:
        return None
    pbest = None; px = None
    for x in pv:
        val = sum(Fraction(weights[v]) * x[v] for v in range(n))
        if pbest is None or val < pbest:
            pbest, px = val, x
    dv = dual_vertices(n, edges, weights)
    if not dv:
        return None
    dbest = None; dy = None
    for y in dv:
        val = sum(y)
        if dbest is None or val > dbest:
            dbest, dy = val, y
    return {"primal": pbest, "dual": dbest, "x": px, "y": dy,
            "primal_vertex_count": len(pv), "dual_vertex_count": len(dv)}


# ---------- exact rational simplex for dual ----------

def simplex_max(n, edges, weights):
    """Max sum y_e s.t. sum_{e ni v} y_e <= w_v, y>=0. Exact Fraction."""
    m = len(edges)
    if m == 0:
        return Fraction(0), ()
    # rows: n constraints, cols: m y + n slacks + rhs
    rows = []
    for v in range(n):
        row = [Fraction(0)] * (m + n + 1)
        for ei, (u, w) in enumerate(edges):
            if u == v or w == v:
                row[ei] = Fraction(1)
        row[m + v] = Fraction(1)
        row[-1] = Fraction(weights[v])
        rows.append(row)
    obj = [Fraction(0)] * (m + n + 1)
    for e in range(m):
        obj[e] = Fraction(-1)
    basis = [m + v for v in range(n)]
    nvars = m + n
    it = 0
    while True:
        it += 1
        if it > 10000:
            raise RuntimeError("simplex iteration cap")
        enter = None
        for j in range(nvars):
            if obj[j] < 0:
                enter = j; break
        if enter is None:
            break
        leave = None
        best_ratio = None
        for i, row in enumerate(rows):
            a = row[enter]
            if a > 0:
                ratio = row[-1] / a
                if (best_ratio is None or ratio < best_ratio or
                        (ratio == best_ratio and basis[i] < basis[leave])):
                    best_ratio, leave = ratio, i
        if leave is None:
            raise RuntimeError("unbounded dual LP")
        piv = rows[leave][enter]
        rows[leave] = [x / piv for x in rows[leave]]
        for i in range(n):
            if i != leave and rows[i][enter] != 0:
                f = rows[i][enter]
                rows[i] = [rows[i][j] - f * rows[leave][j] for j in range(len(rows[i]))]
        if obj[enter] != 0:
            f = obj[enter]
            obj = [obj[j] - f * rows[leave][j] for j in range(len(obj))]
        basis[leave] = enter
    sol = [Fraction(0)] * nvars
    for i, b in enumerate(basis):
        sol[b] = rows[i][-1]
    y = tuple(sol[:m])
    val = sum(y)
    return val, y


def half_integral_primal(n, edges, weights):
    best = None; bx = None
    for x2 in product((0, 1, 2), repeat=n):
        if any(x2[u] + x2[v] < 2 for u, v in edges):
            continue
        val = sum(Fraction(weights[v] * x2[v], 2) for v in range(n))
        if best is None or val < best:
            best, bx = val, x2
    return best, bx


def solve_simplex_solver(n, edges, weights):
    pval, x2 = half_integral_primal(n, edges, weights)
    dval, y = simplex_max(n, edges, weights)
    return {"primal": pval, "dual": dval,
            "x": tuple(Fraction(v, 2) for v in x2), "x2": x2,
            "y": y, "primal_is_half_integral": True}


def verify_solution_certificate(n, edges, weights, sol):
    x = sol["x"]; y = sol["y"]
    if any(v < 0 for v in x):
        return False
    if any(x[u] + x[v] < 1 for u, v in edges):
        return False
    pval = sum(Fraction(weights[v]) * x[v] for v in range(n))
    if any(v < 0 for v in y):
        return False
    for v in range(n):
        load = sum(y[ei] for ei, (u, w) in enumerate(edges) if u == v or w == v)
        if load > weights[v]:
            return False
    dval = sum(y)
    return pval == sol["primal"] and dval == sol["dual"] and pval == dval


# ---------- direction construction witness ----------

def gf_mul(a, b, t):
    # GF(2^t) using declared irreducible polynomial mod
    mods = {1: 0b11, 2: 0b111, 3: 0b1011}
    mod = mods[t]
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & (1 << t):
            a ^= mod
    return res


def directions(t):
    q = 1 << t
    N = q * q
    out = []
    for c in range(q):
        labs = []
        for s in range(N):
            x, y = divmod(s, q)
            z = x ^ gf_mul(c, y, t)
            labs.append(z)
        mp = {}; can = []
        for z in labs:
            if z not in mp:
                mp[z] = len(mp)
            can.append(mp[z])
        out.append(tuple(can))
    labs = [s % q for s in range(N)]
    mp = {}; can = []
    for z in labs:
        if z not in mp:
            mp[z] = len(mp)
        can.append(mp[z])
    out.append(tuple(can))
    return tuple(out)


def chromatic(n, edges):
    if n == 0:
        return 0
    adj = [[False] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = True
    def can(k):
        cols = [-1] * n
        def rec(v):
            if v == n:
                return True
            for c in range(k):
                if all(not adj[v][u] or cols[u] != c for u in range(v)):
                    cols[v] = c
                    if rec(v + 1):
                        return True
                    cols[v] = -1
            return False
        return rec(0)
    for k in range(1, n + 1):
        if can(k):
            return k
    return n


def construct_witness(n, edges, x, t):
    """Build projective-direction partition witness for fractional cover x."""
    N = 4 ** t
    q = 2 ** t
    D = directions(t)
    half = [v for v in range(n) if 2 * x[v] == 1]
    if any(2 * x[v] not in (0, 1, 2) for v in range(n)):
        return None
    colors = {}
    if half:
        mp = {v: i for i, v in enumerate(half)}
        hes = [(mp[u], mp[v]) for u, v in edges if u in mp and v in mp]
        chi = chromatic(len(half), hes)
        if chi > len(D):
            return None
        adj = [[False] * len(half) for _ in range(len(half))]
        for u, v in hes:
            adj[u][v] = adj[v][u] = True
        cols = [-1] * len(half)
        def rec(v):
            if v == len(half):
                return True
            for c in range(chi):
                if all(not adj[v][u] or cols[u] != c for u in range(v)):
                    cols[v] = c
                    if rec(v + 1):
                        return True
                    cols[v] = -1
            return False
        if not rec(0):
            return None
        for v, i in mp.items():
            colors[v] = cols[i]
    parts = []
    for v in range(n):
        if 2 * x[v] == 0:
            parts.append((0,) * N)
        elif 2 * x[v] == 1:
            parts.append(D[colors[v]])
        else:
            parts.append(tuple(range(N)))
    def md(a, b):
        return len(set(zip(a, b))) == N
    if not all(md(parts[u], parts[v]) for u, v in edges):
        return None
    qs = [len(set(p)) for p in parts]
    return {"parts": parts, "class_counts": qs, "t": t,
            "edge_meets_discrete": True,
            "log2_cost_integer_bits": sum((0 if qv == 1 else (t if qv == q else 2 * t)) for qv in qs)}
