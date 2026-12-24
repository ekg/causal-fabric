"""Independent reimplementation for Round-22 constants-forbidden audit.

This module imports no sibling lane code.  It deliberately re-derives the
partition lattice, fields, thresholds, exact base search and star counterexample.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product


def partitions(n):
    ans = []

    def go(i, cur, mx):
        if i == n:
            ans.append(tuple(cur))
            return
        for x in range(mx + 1):
            cur.append(x)
            go(i + 1, cur, max(mx, x + 1))
            cur.pop()

    go(0, [], 0)
    return ans


P4 = partitions(4)
Q = [len(set(p)) for p in P4]
COMP = {(i, j): len({(P4[i][k], P4[j][k]) for k in range(4)}) == 4
        for i in range(len(P4)) for j in range(len(P4))}


def graph_atlas(n):
    out = {}
    m = n * (n - 1) // 2
    for mask in range(1 << m):
        raw = []
        bit = 0
        for u in range(n):
            for v in range(u + 1, n):
                if (mask >> bit) & 1:
                    raw.append((u, v))
                bit += 1
        images = []
        for perm in permutations(range(n)):
            im = tuple(sorted(tuple(sorted((perm[u], perm[v]))) for u, v in raw))
            images.append(im)
        out[min(images)] = min(images)
    return sorted(out.values())


def cover_enum(n, edges, weights):
    w = [Fraction(x) for x in weights]
    best = None
    bestxs = []
    for x in product((0, 1, 2), repeat=n):
        if not all(x[u] + x[v] >= 2 for u, v in edges):
            continue
        val = sum(w[i] * Fraction(x[i], 2) for i in range(n))
        if best is None or val < best:
            best, bestxs = val, [x]
        elif val == best:
            bestxs.append(x)
    return best, bestxs


def chi_sub(n, edges, verts):
    verts = list(verts)
    if not verts:
        return 0
    sub = [(u, v) for u, v in edges if u in verts and v in verts]
    if not sub:
        return 1
    for k in range(1, len(verts) + 1):
        for cols in product(range(k), repeat=len(verts)):
            d = dict(zip(verts, cols))
            if all(d[u] != d[v] for u, v in sub):
                return k
    raise AssertionError


def threshold(n, edges, x):
    vh = [i for i in range(n) if x[i] == 1]
    v1 = [i for i in range(n) if x[i] == 2]
    c = chi_sub(n, edges, vh)
    td = 1
    while (1 << td) + 1 < c:
        td += 1
    ta = 1
    if v1:
        while (1 << (2 * ta - 1)) - len(vh) * (1 << (ta - 1)) < len(v1):
            ta += 1
    return max(1, td, ta), td, ta, c


# GF(2^t) independent multiplication using polynomial reduction
MOD = {1: 0b10, 2: 0b111, 3: 0b1011, 4: 0b10011}


def mul(a, b, t):
    p = MOD[t]
    r = 0
    while b:
        if b & 1:
            r ^= a
        b //= 2
        a *= 2
        if a & (1 << t):
            a ^= p
    return r & ((1 << t) - 1)


def make_partitions(t, x, n, edges):
    q = 1 << t
    N = q * q
    v0 = [i for i in range(n) if x[i] == 0]
    vh = [i for i in range(n) if x[i] == 1]
    v1 = [i for i in range(n) if x[i] == 2]
    chi = chi_sub(n, edges, vh)
    colors = None
    if vh:
        for cols in product(range(chi), repeat=len(vh)):
            d = dict(zip(vh, cols))
            if all(d[u] != d[v] for u, v in edges if u in d and v in d):
                colors = d
                break
    # directions: c=0..q-1, inf
    dirs = list(range(q)) + [None]
    lab = {}
    for d in dirs:
        if d is None:
            lab[d] = tuple(y for xx in range(q) for y in range(q))
        else:
            lab[d] = tuple(xx ^ mul(d, y, t) for xx in range(q) for y in range(q))
    p = {}
    for v in v0:
        p[v] = tuple(s & 1 for s in range(N))
    used = set()
    for v in vh:
        d = dirs[colors[v]]
        used.add(d)
        p[v] = lab[d]
    cands = [s for s in range(N) if (s & 1) == 1 and all(lab[d][s] != 0 for d in used)]
    for idx, v in enumerate(v1):
        z = cands[idx]
        raw = [min(s, s ^ z) for s in range(N)]
        m = {u: k for k, u in enumerate(sorted(set(raw)))}
        p[v] = tuple(m[u] for u in raw)
    return p, (len(v0), len(vh), len(v1))


def check_atlas():
    rows = []
    bad = []
    for n in range(1, 6):
        for edges in graph_atlas(n):
            tau, xs = cover_enum(n, edges, [1] * n)
            choices = []
            for x in xs:
                choices.append((threshold(n, edges, x), x))
            choices.sort(key=lambda z: (z[0][0], z[0][1], z[0][2], z[1]))
            th, x = choices[0]
            t = th[0]
            for req_t in (t, t + 1):
                part, _ = make_partitions(req_t, x, n, edges)
                N = 1 << (2 * req_t)
                ok = all(len({(part[u][s], part[v][s]) for s in range(N)}) == N for u, v in edges)
                if not ok:
                    bad.append((n, edges, req_t))
            rows.append({"n": n, "edges": [list(e) for e in edges], "tau": str(tau),
                         "required_t": t, "td": th[1], "ta": th[2]})
    return rows, bad


def exact_base_forbidden():
    res = []
    nontriv = [i for i in range(len(P4)) if Q[i] >= 2]
    for n in range(1, 5):
        for edges in graph_atlas(n):
            bestp = None
            bestc = None
            # brute with pruning
            def rec(v, chosen, prodv, ceilv):
                nonlocal bestp, bestc
                if v == n:
                    if bestp is None or prodv < bestp:
                        bestp = prodv
                    if bestc is None or ceilv < bestc:
                        bestc = ceilv
                    return
                for pi in nontriv:
                    if any(v2 == v and not COMP[(chosen[u], pi)] for u, v2 in edges):
                        continue
                    qv = Q[pi]
                    rec(v + 1, chosen + [pi], prodv * qv, ceilv + (qv - 1).bit_length())
            rec(0, [], 1, 0)
            res.append({"n": n, "edges": [list(e) for e in edges],
                        "prod": bestp, "ceil": bestc})
    return res


def star_odd(p, t):
    N = p ** (2 * t)
    vals = []
    for m in range(2, N + 1):
        vals.append((m * m * ((N + m - 1) // m), m))
    return min(vals), 2 * (N + 1), 2 * N


def k4_lines():
    # 1-dimensional subspaces of F2^2: nonzero vectors modulo {1} in F2
    lines = set()
    for a in range(4):
        if a:
            lines.add(frozenset((a, 0)))  # placeholder replaced below
    # proper: each line is frozenset({0,v})
    lines = {frozenset((0, v)) for v in range(1, 4)}
    # GF(4) projective directions count = 5; build via 1D F4 lines represented by 2D F2 subspaces
    # generators (1,c) and (0,1) in GF4^2; verify pairwise intersection {0}
    subs = []
    for c in range(4):
        vecs = {0}
        for a in range(4):
            # a*(1,c): first coord a, second mul(a,c,2)
            b = mul(a, c, 2)
            vecs.add((a << 2) | b)
        subs.append(frozenset(vecs))
    vecs_inf = {0} | {(0 << 2) | a for a in range(1, 4)}
    subs.append(frozenset(vecs_inf))
    pair_ok = all(len(subs[i] & subs[j]) == 1 for i in range(5) for j in range(i + 1, 5))
    return len(lines), len(subs), pair_ok
