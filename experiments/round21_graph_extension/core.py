"""Exact finite checks for Round-21 graph/model extensions.

Self-contained exact int/Fraction; no floats, RNG, clock, third-party or
sibling-lane imports.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product

CAPS = {
    "gf_prime_power_max_t": 2,
    "graph_n_max": 5,
    "check_t_max": 3,
}
PREFIX = "R21GX-"


def parts4():
    out = []

    def rec(p, mx):
        if len(p) == 4:
            out.append(tuple(p)); return
        for c in range(mx + 2):
            p.append(c); rec(p, max(mx, c)); p.pop()

    rec([0], 0)
    return tuple(out)


P4 = parts4()


def ncls(p):
    return len(set(p))


def md(a, b, n):
    return len(set(zip(a, b))) == n


def ceil_log2(n):
    return 0 if n <= 1 else (n - 1).bit_length()


# ---------- prime-power field arithmetic ----------

def int_to_digits(a, p, t):
    ds = []
    for _ in range(t):
        ds.append(a % p)
        a //= p
    return ds


def digits_to_int(ds, p):
    out = 0
    mul = 1
    for d in ds:
        out += (d % p) * mul
        mul *= p
    return out


def poly_mod(ds, mod_poly, p):
    # mod_poly monic, low-to-high, length t+1
    t = len(mod_poly) - 1
    ds = ds[:]
    while len(ds) - 1 >= t:
        if len(ds) == 1 and ds[0] == 0:
            break
        deg = len(ds) - 1
        if deg < t:
            break
        coef = ds[deg] % p
        if coef:
            shift = deg - t
            for i in range(t + 1):
                ds[shift + i] = (ds[shift + i] - coef * mod_poly[i]) % p
        ds.pop()
    while len(ds) < t:
        ds.append(0)
    return [d % p for d in ds[:t]]


MOD_POLYS = {
    (2, 2): [1, 1, 1],      # x^2+x+1 irreducible over F2
    (2, 3): [1, 1, 0, 1],   # x^3+x+1 irreducible over F2
    (3, 2): [1, 0, 1],      # x^2+1 irreducible over F3
}


def gf_add(a, b, p, t):
    da, db = int_to_digits(a, p, t), int_to_digits(b, p, t)
    return digits_to_int([(x + y) % p for x, y in zip(da, db)], p)


def gf_mul(a, b, p, t):
    if t == 1:
        return (a * b) % p
    da, db = int_to_digits(a, p, t), int_to_digits(b, p, t)
    conv = [0] * (2 * t - 1)
    for i, x in enumerate(da):
        for j, y in enumerate(db):
            conv[i + j] = (conv[i + j] + x * y) % p
    mod_poly = MOD_POLYS.get((p, t))
    if mod_poly is None:
        raise ValueError("no modulus declared")
    red = poly_mod(conv, mod_poly, p)
    return digits_to_int(red, p)


def gf_pow(a, e, p, t):
    r = 1
    while e:
        if e & 1:
            r = gf_mul(r, a, p, t)
        a = gf_mul(a, a, p, t)
        e >>= 1
    return r


def gf_is_field(p, t):
    q = p ** t
    return all(gf_pow(a, q - 1, p, t) == 1 for a in range(1, q))


def projective_directions(p, t):
    q = p ** t
    N = q * q
    out = []
    for c in range(q):
        labs = []
        for s in range(N):
            x, y = divmod(s, q)
            labs.append(gf_add(x, gf_mul(c, y, p, t), p, t))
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


def verify_directions(p, t):
    parts = projective_directions(p, t)
    q = p ** t
    N = q * q
    bad = []
    for i in range(len(parts)):
        if ncls(parts[i]) != q:
            bad.append(("class", i))
        for j in range(i + 1, len(parts)):
            if not md(parts[i], parts[j], N):
                bad.append((i, j))
    return {"p": p, "t": t, "q": q, "states": N,
            "direction_count": len(parts), "bad": bad,
            "field_ok": gf_is_field(p, t),
            "ok": not bad and len(parts) == q + 1}


# ---------- small graph helpers ----------

def atlas(n):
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
    return tuple(seen.values())


def all_atlas():
    return tuple(g for n in range(1, 6) for g in atlas(n))


def bipartite(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    col = [-1] * n
    for s in range(n):
        if col[s] != -1:
            continue
        col[s] = 0; st = [s]
        while st:
            v = st.pop()
            for u in adj[v]:
                if col[u] == -1:
                    col[u] = 1 - col[v]; st.append(u)
                elif col[u] == col[v]:
                    return False
    return True


def half_cover(n, edges):
    best = None; opts = []
    for x in product((0, 1, 2), repeat=n):
        if any(x[u] + x[v] < 2 for u, v in edges):
            continue
        v = Fraction(sum(x), 2)
        if best is None or v < best:
            best, opts = v, [tuple(x)]
        elif v == best:
            opts.append(tuple(x))
    return best, opts


def chromatic(n, edges):
    if n == 0:
        return 0
    adj = [[False] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = True
    def can(k):
        col = [-1] * n
        def rec(v):
            if v == n:
                return True
            for c in range(k):
                if all(not adj[v][u] or col[u] != c for u in range(v)):
                    col[v] = c
                    if rec(v + 1):
                        return True
                    col[v] = -1
            return False
        return rec(0)
    for k in range(1, n + 1):
        if can(k):
            return k
    return n


def threshold_for_half(n, edges, x):
    half = [v for v in range(n) if x[v] == 1]
    if not half:
        return 1, 0
    mp = {v: i for i, v in enumerate(half)}
    chi = chromatic(len(half), [(mp[u], mp[v]) for u, v in edges if u in mp and v in mp])
    return (1 if chi <= 3 else ceil_log2(chi - 1)), chi


def best_cover(n, edges):
    tau, opts = half_cover(n, edges)
    best = None
    for x in opts:
        tr, chi = threshold_for_half(n, edges, x)
        cand = (tr, chi, x)
        if best is None or cand < best:
            best = cand
    tr, chi, x = best
    return tau, tr, chi, x


def construct_direction_parts(n, edges, x, p, t):
    q = p ** t
    N = q * q
    dirs = projective_directions(p, t)
    half = [v for v in range(n) if x[v] == 1]
    colors = {}
    if half:
        chi = threshold_for_half(n, edges, x)[1]
        mp = {v: i for i, v in enumerate(half)}
        idx_edges = [(mp[u], mp[v]) for u, v in edges if u in mp and v in mp]
        adj = [[False] * len(half) for _ in range(len(half))]
        for u, v in idx_edges:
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
        if not rec(0) or chi > len(dirs):
            return None
        for v, i in mp.items():
            colors[v] = cols[i]
    parts = []
    for v in range(n):
        if x[v] == 0:
            parts.append((0,) * N)
        elif x[v] == 1:
            parts.append(dirs[colors[v]])
        else:
            parts.append(tuple(range(N)))
    if not all(md(parts[u], parts[v], N) for u, v in edges):
        return None
    # exact class counts and exact log cost in symbolic units log2(p)
    qs = [ncls(part) for part in parts]
    # every q is 1, p^t, or p^(2t)
    return {"parts_ok": True, "class_counts": qs,
            "log2_cost_coeff_of_log2_p": sum(
                (0 if q == 1 else (t if q == p ** t else 2 * t))
                for q in qs)}
