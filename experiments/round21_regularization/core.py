"""Exact finite separations for the Round-21 regularization taxonomy.

Self-contained: Python int/Fraction only; no floats, RNG, clock, third-party
or sibling-lane imports.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product

CAPS = {
    "atlas_n_max": 5,
    "base_exact_n_max": 4,
    "clique_m_max": 9,
    "product_form_t_max": 3,
}


def partition_n(n):
    out = []

    def rec(prefix, mx):
        if len(prefix) == n:
            out.append(tuple(prefix))
            return
        for c in range(mx + 2):
            prefix.append(c)
            rec(prefix, max(mx, c))
            prefix.pop()

    if n == 0:
        return [()]
    rec([0], 0)
    return tuple(out)


P4 = partition_n(4)


def qcount(p):
    return len(set(p))


def ceil_log2(n):
    return 0 if n <= 1 else (n - 1).bit_length()


def meet_discrete(p, q, n):
    return len(set(zip(p, q))) == n


def graph_atlas(n):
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


def atlas_full():
    return tuple(g for n in range(1, 6) for g in graph_atlas(n))


def is_bipartite(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    col = [-1] * n
    for s in range(n):
        if col[s] >= 0:
            continue
        col[s] = 0
        stack = [s]
        while stack:
            v = stack.pop()
            for u in adj[v]:
                if col[u] < 0:
                    col[u] = 1 - col[v]
                    stack.append(u)
                elif col[u] == col[v]:
                    return False
    return True


def chromatic(n, edges):
    if n == 0:
        return 0
    adj = [[False] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = True

    def can(k):
        cols = [-1] * n

        def dfs(v):
            if v == n:
                return True
            for c in range(k):
                if all(not adj[v][u] or cols[u] != c for u in range(v)):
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


def half_covers(n, edges):
    best = None
    opts = []
    for x2 in product((0, 1, 2), repeat=n):
        if any(x2[u] + x2[v] < 2 for u, v in edges):
            continue
        val = Fraction(sum(x2), 2)
        if best is None or val < best:
            best, opts = val, [tuple(x2)]
        elif val == best:
            opts.append(tuple(x2))
    return best, opts


def threshold_for_cover(n, edges, x2):
    half = [v for v in range(n) if x2[v] == 1]
    if not half:
        chi = 0
    else:
        mp = {v: i for i, v in enumerate(half)}
        es = [(mp[u], mp[v]) for u, v in edges if u in mp and v in mp]
        chi = chromatic(len(half), es)
    return (1 if chi <= 3 else ceil_log2(chi - 1)), chi


def cover_tau_and_threshold(n, edges):
    tau, opts = half_covers(n, edges)
    best = None
    for x2 in opts:
        tr, chi = threshold_for_cover(n, edges, x2)
        cand = (tr, chi, x2)
        if best is None or cand < best:
            best = cand
    tr, chi, x2 = best
    return tau, tr, chi, x2, len(opts)


def exact_base(g, constants_allowed=True):
    n, edges = g
    allowed = [p for p in P4 if constants_allowed or qcount(p) >= 2]
    bp = None
    for ass in product(allowed, repeat=n):
        if not all(meet_discrete(ass[u], ass[v], 4) for u, v in edges):
            continue
        prod = 1
        for p in ass:
            prod *= qcount(p)
        if bp is None or prod < bp:
            bp = prod
    return bp


def bits_of_power2(prod):
    if prod is None:
        return None
    k = prod.bit_length() - 1
    assert (1 << k) == prod
    return k


def clique_base_product(m):
    """Exact t=1 product for K_m via compatibility-graph clique search."""
    compat = [[meet_discrete(P4[i], P4[j], 4) for j in range(15)] for i in range(15)]
    disc = next(i for i, p in enumerate(P4) if qcount(p) == 4)
    nond = [i for i in range(15) if i != disc]
    best = None

    def rec(chosen, start):
        nonlocal best
        if len(chosen) == m:
            p = 1
            for i in chosen:
                p *= qcount(P4[i])
            if best is None or p < best:
                best = p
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
    return best


def product_partition(base_part, t):
    """Coordinatewise product partition of X^t from a base partition of X^4."""
    # state index encodes t base digits in base 4 (least significant first)
    N = 4 ** t
    labels = []
    for s in range(N):
        x = s
        key = []
        for _ in range(t):
            key.append(base_part[x % 4])
            x //= 4
        labels.append(tuple(key))
    # canonicalize tuple labels
    mp = {}
    out = []
    for z in labels:
        if z not in mp:
            mp[z] = len(mp)
        out.append(mp[z])
    return tuple(out)


def base_product_equivalence():
    """Check meet(prod p, prod q) discrete iff base meet discrete for t<=3."""
    rows = []
    for t in range(1, CAPS["product_form_t_max"] + 1):
        N = 4 ** t
        mismatches = []
        for i, p in enumerate(P4):
            pp = product_partition(p, t)
            for j, q in enumerate(P4):
                qq = product_partition(q, t)
                lhs = meet_discrete(pp, qq, N)
                rhs = meet_discrete(p, q, 4)
                if lhs != rhs:
                    mismatches.append((t, i, j, lhs, rhs))
        rows.append({"t": t, "mismatches": mismatches,
                     "ok": not mismatches})
    return rows


def clique_base_realization_check(t, m):
    """Check product-form realization of K_m at t copies using base witness."""
    # Find a base realization for K_m (smallest product) via recursive clique search.
    compat = [[meet_discrete(P4[i], P4[j], 4) for j in range(15)] for i in range(15)]
    disc = next(i for i, p in enumerate(P4) if qcount(p) == 4)
    nond = [i for i in range(15) if i != disc]
    best = None
    best_choice = None

    def rec(chosen, start):
        nonlocal best, best_choice
        if len(chosen) == m:
            p = 1
            for i in chosen:
                p *= qcount(P4[i])
            if best is None or p < best:
                best = p
                best_choice = list(chosen)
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
    parts = [product_partition(P4[i], t) for i in best_choice]
    N = 4 ** t
    ok = all(meet_discrete(parts[u], parts[v], N)
             for u in range(m) for v in range(u + 1, m))
    prod = 1
    for p in parts:
        prod *= qcount(p)
    return {
        "m": m, "t": t, "base_product": best,
        "product_form_product": prod,
        "ok": ok, "part_count": len(parts),
    }


def star_forbidden_check(k, t):
    q = 1 << t
    N = q * q
    center = tuple(s >> 1 for s in range(N))
    leaf = tuple(s & 1 for s in range(N))
    def canon(xs):
        mp = {}; out = []
        for z in xs:
            if z not in mp:
                mp[z] = len(mp)
            out.append(mp[z])
        return tuple(out)
    c, l = canon(center), canon(leaf)
    return {
        "k": k, "t": t, "ok": meet_discrete(c, l, N),
        "center_classes": qcount(c), "leaf_classes": qcount(l),
        "expected_center_classes": 1 << (2 * t - 1),
        "cost": (2 * t - 1) + k,
        "formula": 2 * t + k - 1,
    }
