"""Independent reimplementation for auditing Round-21 joint encoding.

This lane reads the target JSON/TSV as data only; it never imports the
round21_joint_encoding package.  Arithmetic is exact int/Fraction.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations, product

CAPS = {
    "atlas_n_max": 5,
    "base_exact_n_max": 4,
    "gf_t_max": 4,
    "weighted_n_max": 4,
}


def partition_n(n: int):
    """Independent RGS generator (recursive set-partition enumeration)."""
    out = []

    def go(pos, labels, mx):
        if pos == n:
            out.append(tuple(labels))
            return
        for c in range(mx + 2):
            labels.append(c)
            go(pos + 1, labels, c if c > mx else mx)
            labels.pop()

    if n == 0:
        return [()]
    go(1, [0], 0)
    return tuple(out)


P4 = partition_n(4)


def nclasses(p):
    return len(set(p))


def meets_discrete(a, b, states):
    seen = set()
    for x, y in zip(a, b):
        pair = (x, y)
        if pair in seen:
            return False
        seen.add(pair)
    return len(seen) == states


def ceil_log2(n):
    return 0 if n <= 1 else (n - 1).bit_length()


def graph_atlas_n(n: int):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    seen = {}
    for mask in range(1 << len(pairs)):
        es = tuple(pairs[k] for k in range(len(pairs)) if (mask >> k) & 1)
        canon = None
        for pm in permutations(range(n)):
            cand = tuple(sorted((min(pm[u], pm[v]), max(pm[u], pm[v])) for u, v in es))
            if canon is None or cand < canon:
                canon = cand
        if canon not in seen:
            seen[canon] = (n, es)
    return tuple(sorted(seen.values(), key=lambda g: (len(g[1]), g[1])))


def atlas_n5():
    return tuple(g for n in range(1, 6) for g in graph_atlas_n(n))


def chromatic(n, edges, limit=200000):
    if n == 0:
        return 0
    adj = [[False] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = True
    count = [0]

    def can(k):
        cols = [-1] * n

        def dfs(v):
            count[0] += 1
            if count[0] > limit:
                raise RuntimeError("search cap")
            if v == n:
                return True
            for c in range(k):
                ok = True
                for u in range(v):
                    if adj[v][u] and cols[u] == c:
                        ok = False
                        break
                if ok:
                    cols[v] = c
                    if dfs(v + 1):
                        return True
                    cols[v] = -1
            return False

        return dfs(0)

    for k in range(1, n + 1):
        if can(k):
            return k
    return n


def chi_half(n, edges, cover):
    half = [v for v in range(n) if cover[v] == 1]
    mp = {v: i for i, v in enumerate(half)}
    es = [(mp[u], mp[v]) for u, v in edges if u in mp and v in mp]
    return 0 if not half else chromatic(len(half), es)


def t_req(chi):
    return 1 if chi <= 3 else ceil_log2(chi - 1)


def half_covers(n, edges, weights=None):
    if weights is None:
        weights = [1] * n
    best = None
    opts = []
    for x2 in product((0, 1, 2), repeat=n):
        if any(x2[u] + x2[v] < 2 for u, v in edges):
            continue
        val = sum(Fraction(weights[v] * x2[v], 2) for v in range(n))
        if best is None or val < best:
            best, opts = val, [tuple(x2)]
        elif val == best:
            opts.append(tuple(x2))
    return best, opts


def cover_choice(n, edges, weights=None):
    tau, opts = half_covers(n, edges, weights)
    best = None
    for x2 in opts:
        chi = chi_half(n, edges, x2)
        cand = (t_req(chi), chi, x2)
        if best is None or cand < best:
            best = cand
    tr, chi, x2 = best
    return tau, tr, chi, x2, len(opts)


# independent GF(2^t) arithmetic via polynomial modulus
MODS = {1: 0x3, 2: 0x7, 3: 0xB, 4: 0x13, 5: 0x25, 6: 0x43,
        7: 0x83, 8: 0x11D}


def gmul(a, b, t):
    m = MODS[t]
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & (1 << t):
            a ^= m
    return r


def gpow(a, e, t):
    r = 1
    while e:
        if e & 1:
            r = gmul(r, a, t)
        a = gmul(a, a, t)
        e >>= 1
    return r


def field_ok(t):
    q = 1 << t
    return all(gpow(a, q - 1, t) == 1 for a in range(1, q))


def directions(t):
    q = 1 << t
    N = q * q
    out = []
    for c in range(q):
        labs = []
        for s in range(N):
            x, y = divmod(s, q)
            labs.append(x ^ gmul(c, y, t))
        # canonicalize independently
        mp = {}
        can = []
        for z in labs:
            if z not in mp:
                mp[z] = len(mp)
            can.append(mp[z])
        out.append(tuple(can))
    labs = [s % q for s in range(N)]
    mp = {}
    can = []
    for z in labs:
        if z not in mp:
            mp[z] = len(mp)
        can.append(mp[z])
    out.append(tuple(can))
    return tuple(out)


def construct_parts(n, edges, x2, t):
    N = 4 ** t
    q = 1 << t
    dirs = directions(t)
    half = [v for v in range(n) if x2[v] == 1]
    colors = {}
    if half:
        chi = chi_half(n, edges, x2)
        # greedy backtracking coloring
        idx = {v: i for i, v in enumerate(half)}
        hes = [(idx[u], idx[v]) for u, v in edges if u in idx and v in idx]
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
        for v, i in idx.items():
            colors[v] = cols[i]
        if max(colors.values(), default=-1) >= len(dirs):
            return None
    parts = []
    for v in range(n):
        if x2[v] == 0:
            parts.append((0,) * N)
        elif x2[v] == 1:
            if colors[v] >= len(dirs):
                return None
            parts.append(dirs[colors[v]])
        else:
            parts.append(tuple(range(N)))
    ok = all(meets_discrete(parts[u], parts[v], N) for u, v in edges)
    return parts if ok else None


def exact_base(g, constants_allowed=True):
    n, edges = g
    allowed = [p for p in P4 if constants_allowed or nclasses(p) >= 2]
    bp = None
    bc = None
    checked = 0
    for ass in product(allowed, repeat=n):
        checked += 1
        if not all(meets_discrete(ass[u], ass[v], 4) for u, v in edges):
            continue
        prod = 1
        cs = 0
        for p in ass:
            q = nclasses(p)
            prod *= q
            cs += ceil_log2(q)
        if bp is None or prod < bp:
            bp = prod
        if bc is None or cs < bc:
            bc = cs
    return checked, bp, bc


def clique_base(m):
    compat = [[meets_discrete(P4[i], P4[j], 4) for j in range(15)] for i in range(15)]
    disc = next(i for i, p in enumerate(P4) if nclasses(p) == 4)
    nond = [i for i in range(15) if i != disc]
    best_prod = None
    best_ceil = None

    def rec(chosen, start):
        nonlocal best_prod, best_ceil
        if len(chosen) == m:
            prod = 1
            cs = 0
            for i in chosen:
                q = nclasses(P4[i])
                prod *= q
                cs += ceil_log2(q)
            if best_prod is None or prod < best_prod:
                best_prod = prod
            if best_ceil is None or cs < best_ceil:
                best_ceil = cs
            return
        chosen.append(disc)
        rec(chosen, start)
        chosen.pop()
        for k in range(start, len(nond)):
            i = nond[k]
            if all(compat[i][j] for j in chosen):
                chosen.append(i)
                rec(chosen, k + 1)
                chosen.pop()

    rec([], 0)
    return best_prod, best_ceil


def star_forbidden_construct(k, t):
    q = 1 << t
    N = q * q
    center = tuple(s >> 1 for s in range(N))
    leaf = tuple(s & 1 for s in range(N))
    # canonicalize both
    def canon(xs):
        mp = {}
        out = []
        for z in xs:
            if z not in mp:
                mp[z] = len(mp)
            out.append(mp[z])
        return tuple(out)
    c = canon(center)
    l = canon(leaf)
    return meets_discrete(c, l, N), nclasses(c), nclasses(l)


def solve_system(mat, rhs, n):
    M = [[Fraction(mat[r][c]) for c in range(n)] + [Fraction(rhs[r])] for r in range(n)]
    for c in range(n):
        p = None
        for r in range(c, n):
            if M[r][c] != 0:
                p = r
                break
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


def check_half_integral_vertices(n, edges):
    rows = []
    for v in range(n):
        e = [0] * n
        e[v] = 1
        rows.append((e, 0))
    for u, v in edges:
        e = [0] * n
        e[u] = e[v] = 1
        rows.append((e, 1))
    verts = set()
    for combo in combinations(range(len(rows)), n):
        x = solve_system([rows[i][0] for i in combo], [rows[i][1] for i in combo], n)
        if x is None:
            continue
        if any(z < 0 for z in x):
            continue
        if any(x[u] + x[v] < 1 for u, v in edges):
            continue
        verts.add(x)
    bad = [x for x in verts if any(2 * z not in (0, 1, 2) for z in x)]
    return len(verts), len(bad)
