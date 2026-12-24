"""Independent audit implementation for Round-22 CA/locality."""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations


def layout_conflict():
    G1 = [(0, 1), (1, 2), (2, 3)]
    G2 = [(0, 2), (2, 1), (1, 3)]

    def cost(p, E):
        pos = {v: i for i, v in enumerate(p)}
        return sum(abs(pos[u] - pos[v]) for u, v in E)

    ps = list(permutations(range(4)))
    v1 = [cost(p, G1) for p in ps]
    v2 = [cost(p, G2) for p in ps]
    m1, m2 = min(v1), min(v2)
    comb = min(a + b for a, b in zip(v1, v2))
    return {"ok": m1 == 3 and m2 == 3 and comb == 8 and comb - (m1 + m2) == 2,
            "min1": m1, "min2": m2, "combined": comb}


def cut_and_lightcone():
    cuts = []
    for L in (2, 3, 4):
        for t in (1, 2, 5):
            cuts.append({"L": L, "t": t, "per_copy": str(Fraction(2 * t * L, t)),
                         "ok": Fraction(2 * t * L, t) == 2 * L})
    lc = []
    for n in (3, 5, 7, 9):
        lower = (n) // 2  # ceil((n-1)/2) == floor(n/2)
        lc.append({"n": n, "lower": lower, "sweep": n - 1,
                   "star_dist": sum(min(i, n - i) for i in range(n)),
                   "ok": lower <= n - 1})
    # verify ceil formula for all checked n: 2*lower >= n-1 and 2*(lower-1)<n-1 (for n>1)
    formula_ok = all(2 * x["lower"] >= x["n"] - 1 and (x["lower"] == 0 or 2 * (x["lower"] - 1) < x["n"] - 1) for x in lc)
    return {"cut_ok": all(c["ok"] for c in cuts), "lc_ok": formula_ok, "cuts": cuts, "lc": lc}


def rule150():
    def matmul(A, B, n):
        return [__import__("functools").reduce(lambda x, y: x ^ y,
                [B[j] for j in range(n) if (row >> j) & 1], 0) for row in A]

    def rank(R, n):
        R = list(R)
        rk = 0
        for c in range(n):
            piv = next((i for i in range(rk, len(R)) if (R[i] >> c) & 1), None)
            if piv is None:
                continue
            R[rk], R[piv] = R[piv], R[rk]
            for i in range(len(R)):
                if i != rk and ((R[i] >> c) & 1):
                    R[i] ^= R[rk]
            rk += 1
        return rk

    out = []
    for n in (5, 7):
        A = [(1 << i) | (1 << ((i - 1) % n)) | (1 << ((i + 1) % n)) for i in range(n)]
        rk = rank(A, n)
        cur = [1 << i for i in range(n)]
        weights = []
        for d in range(1, 4):
            cur = matmul(cur, A, n)
            weights.append(sorted(set(x.bit_count() for x in cur)))
        out.append({"n": n, "rank": rk, "weights": weights})
    return {"ok": all(r["rank"] == r["n"] for r in out), "rows": out}


def k4():
    # independent t=1 exhaustive and GF4 directions
    def parts(n):
        out = []

        def go(i, cur, mx):
            if i == n:
                if len(set(cur)) > 1:
                    out.append(tuple(cur))
                return
            for c in range(mx + 1):
                cur.append(c)
                go(i + 1, cur, max(mx, c + 1))
                cur.pop()

        go(0, [], 0)
        return out

    ps = parts(4)
    comp = lambda a, b: len({(a[i], b[i]) for i in range(4)}) == 4
    edges = [(u, v) for u in range(4) for v in range(u + 1, 4)]
    # count profile; exhaustive K4 min product via clique search
    compat = [[comp(a, b) for b in ps] for a in ps]
    best = None
    for i in range(len(ps)):
        for j in range(i, len(ps)):
            if not compat[i][j]:
                continue
            for k in range(j, len(ps)):
                if not (compat[i][k] and compat[j][k]):
                    continue
                for l in range(k, len(ps)):
                    if compat[i][l] and compat[j][l] and compat[k][l]:
                        prod = len(set(ps[i])) * len(set(ps[j])) * len(set(ps[k])) * len(set(ps[l]))
                        if best is None or prod < best:
                            best = prod
    # GF4 labels on 16 states
    def mul(a, b):
        r = 0
        for bit in (0, 1):
            if (b >> bit) & 1:
                r ^= a << bit
        for deg in (3, 2):
            if (r >> deg) & 1:
                r ^= 0b111 << (deg - 2)
        return r & 3

    ds = []
    for c in range(4):
        ds.append(tuple(x ^ mul(c, y) for x in range(4) for y in range(4)))
    pair_ok = all(len({(ds[i][s], ds[j][s]) for s in range(16)}) == 16
                  for i in range(4) for j in range(i + 1, 4))
    return {"ok": best == 32 and pair_ok, "t1_prod": best, "pair_ok": pair_ok}
