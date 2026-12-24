"""Independent finite checks for the regularization taxonomy audit."""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product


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


def ceil2(n):
    return 0 if n <= 1 else (n - 1).bit_length()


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


def half_opts(n, edges):
    best = None; opts = []
    for x in product((0, 1, 2), repeat=n):
        if any(x[u] + x[v] < 2 for u, v in edges):
            continue
        val = Fraction(sum(x), 2)
        if best is None or val < best:
            best, opts = val, [tuple(x)]
        elif val == best:
            opts.append(tuple(x))
    return best, opts


def exact_base(g, allowed_const=True):
    allowed = [p for p in P4 if allowed_const or ncls(p) >= 2]
    best = None
    for ass in product(allowed, repeat=g[0]):
        if all(md(ass[u], ass[v], 4) for u, v in g[1]):
            prod = 1
            for p in ass:
                prod *= ncls(p)
            if best is None or prod < best:
                best = prod
    return best


def clique_min(m):
    comp = [[md(P4[i], P4[j], 4) for j in range(15)] for i in range(15)]
    disc = next(i for i, p in enumerate(P4) if ncls(p) == 4)
    nond = [i for i in range(15) if i != disc]
    best = None

    def rec(ch, st):
        nonlocal best
        if len(ch) == m:
            p = 1
            for i in ch:
                p *= ncls(P4[i])
            if best is None or p < best:
                best = p
            return
        ch.append(disc); rec(ch, st); ch.pop()
        for k in range(st, len(nond)):
            i = nond[k]
            if all(comp[i][j] for j in ch):
                ch.append(i); rec(ch, k + 1); ch.pop()

    rec([], 0)
    return best


def prod_part(p, t):
    labs = []
    for s in range(4 ** t):
        x = s; key = []
        for _ in range(t):
            key.append(p[x % 4]); x //= 4
        labs.append(tuple(key))
    mp = {}; out = []
    for k in labs:
        if k not in mp:
            mp[k] = len(mp)
        out.append(mp[k])
    return tuple(out)


def star(k, t):
    q = 1 << t; N = q * q
    c = [s >> 1 for s in range(N)]
    l = [s & 1 for s in range(N)]
    def canon(x):
        mp = {}; out = []
        for z in x:
            if z not in mp:
                mp[z] = len(mp)
            out.append(mp[z])
        return tuple(out)
    c, l = canon(c), canon(l)
    return md(c, l, N), ncls(c), ncls(l)
