"""Independent audit implementation for Round-22 hypergraph collapse.

Imports no sibling lane code; independent rational LP, GF(2^s) rank, and
partition search.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product


def rref_solve(A, b):
    n = len(A)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, n) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        p = M[r][c]
        M[r] = [v / p for v in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(n + 1)]
        r += 1
    if r < n:
        return None
    return [M[i][n] for i in range(n)]


def lp_cover(n, edges, w):
    w = [Fraction(x) for x in w]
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
    verts = []
    for inds in combinations(range(len(eqs)), n):
        x = rref_solve([eqs[i][0] for i in inds], [eqs[i][1] for i in inds])
        if x is None or any(v < 0 for v in x):
            continue
        if any(sum(x[v] for v in e) < 1 for e in edges):
            continue
        val = sum(w[i] * x[i] for i in range(n))
        if best is None or val < best:
            best, verts = val, [x]
        elif val == best and x not in verts:
            verts.append(x)
    return best, verts


MOD = {1: 0b10, 2: 0b111, 3: 0b1011, 4: 0b10011, 5: 0b100101}


def gmul(a, b, s):
    p = MOD[s]
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & (1 << s):
            a ^= p
        a &= (1 << s) - 1
    return res


def gpow(a, e, s):
    r = 1
    while e:
        if e & 1:
            r = gmul(r, a, s)
        a = gmul(a, a, s)
        e >>= 1
    return r


def ginv(a, s):
    return gpow(a, (1 << s) - 2, s)


def rank(rows, s):
    M = [list(r) for r in rows]
    nr = len(M)
    nc = len(M[0]) if nr else 0
    rk = 0
    for c in range(nc):
        piv = next((i for i in range(rk, nr) if M[i][c]), None)
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        inv = ginv(M[rk][c], s)
        M[rk] = [gmul(x, inv, s) for x in M[rk]]
        for i in range(nr):
            if i != rk and M[i][c]:
                f = M[i][c]
                M[i] = [M[i][j] ^ gmul(f, M[rk][j], s) for j in range(nc)]
        rk += 1
    return rk


def mds_recheck(n, edges, weights, k):
    tau, verts = lp_cover(n, edges, weights)
    x = verts[0]
    D = 1
    for v in x:
        D = D * v.denominator // _gcd(D, v.denominator)
    a = [int(v * D) for v in x]
    R = k * D
    r = [k * v for v in a]
    M = sum(r)
    s = max(1, (M - 1).bit_length()) if M > 1 else 1
    q = 1 << s
    t = R * s
    gen = [[gpow(alpha, e, s) for e in range(R)] for alpha in range(M)]
    bad = 0
    checked = 0
    for inds in combinations(range(M), R):
        checked += 1
        if rank([gen[i] for i in inds], s) != R:
            bad += 1
    class_counts = [1 << (s * rv) for rv in r]
    cost = sum(Fraction(weights[i]) * Fraction(s * r[i]) for i in range(n))
    return {
        "tau": str(tau),
        "x": [str(v) for v in x],
        "D": D,
        "a": a,
        "R": R,
        "r": r,
        "M": M,
        "s": s,
        "q": q,
        "t": t,
        "class_counts": class_counts,
        "bad_subsets": bad,
        "subsets": checked,
        "cost": str(cost),
        "expected": str(Fraction(t) * tau),
        "edge_ok": all(sum(r[v] for v in e) >= R for e in edges),
    }


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def partitions(n):
    out = []

    def go(i, cur, mx):
        if i == n:
            out.append(tuple(cur))
            return
        for lab in range(mx + 1):
            cur.append(lab)
            go(i + 1, cur, max(mx, lab + 1))
            cur.pop()

    go(0, [], 0)
    return out


def exact_partitions(n, edges, t):
    N = 1 << t
    ps = partitions(N)
    qv = [len(set(p)) for p in ps]
    best_prod = None
    best_ceil = None
    for ass in product(range(len(ps)), repeat=n):
        good = True
        for e in edges:
            seen = set()
            for st in range(N):
                k = tuple(ps[ass[v]][st] for v in e)
                if k in seen:
                    good = False
                    break
                seen.add(k)
            if not good:
                break
        if not good:
            continue
        p = 1
        c = 0
        for v in range(n):
            p *= qv[ass[v]]
            c += (qv[ass[v]] - 1).bit_length()
        if best_prod is None or p < best_prod:
            best_prod = p
        if best_ceil is None or c < best_ceil:
            best_ceil = c
    return {"product": best_prod, "ceil": best_ceil, "partitions": len(ps)}
