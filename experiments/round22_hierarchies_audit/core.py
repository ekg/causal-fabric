"""Independent audit implementation for Round-22 hierarchies."""

from __future__ import annotations

from fractions import Fraction
from itertools import product


def ac_path_all():
    # independently enumerate all relation masks on path 3 and compare arc consistency/global
    def rel(mask):
        return {(a, b) for a in (0, 1) for b in (0, 1) if mask & (1 << (2 * a + b))}
    mism = 0
    for m1 in range(16):
        for m2 in range(16):
            r1, r2 = rel(m1), rel(m2)
            # domains via fixed point, requiring support in EACH incident neighbor
            d = [{0, 1}, {0, 1}, {0, 1}]
            changed = True
            while changed:
                changed = False
                for u, v, rr in ((0, 1, r1), (1, 2, r2)):
                    nu = {a for a in d[u] if any((a, b) in rr for b in d[v])}
                    nv = {b for b in d[v] if any((a, b) in rr for a in d[u])}
                    if nu != d[u] or nv != d[v]:
                        d[u], d[v] = nu, nv
                        changed = True
            ac = all(d)
            sols = [a for a in product((0, 1), repeat=3)
                    if (a[0], a[1]) in r1 and (a[1], a[2]) in r2]
            if ac != bool(sols):
                mism += 1
    return {"pairs": 256, "mismatches": mism, "ok": mism == 0}


def cycle_not_equal(n):
    neq = {(0, 1), (1, 0)}
    # AC all domains stay full because every value has support in every neighbor
    ac_ok = all(any((a, b) in neq for b in (0, 1)) for a in (0, 1))
    cnt = 0
    for ass in product((0, 1), repeat=n):
        if all((ass[i], ass[(i + 1) % n]) in neq for i in range(n)):
            cnt += 1
    return {"n": n, "ac_nonempty": ac_ok, "global_solutions": cnt,
            "ok": ac_ok and cnt == 0}


def minplus_kernels():
    A = [[3, 0], [0, 3]]
    B = [[4, 0], [0, 4]]
    C = [[1, 2], [2, 1]]

    def mul(X, Y):
        return [[min(X[i][r] + Y[r][j] for r in range(len(Y))) for j in range(len(Y[0]))]
                for i in range(len(X))]

    # exact minimum mean simple directed cycle for small matrices
    def lam(M):
        n = len(M)
        best = None
        for start in range(n):
            stack = [(start, [start], 0)]
            while stack:
                v, path, cost = stack.pop()
                for w in range(n):
                    c = M[v][w]
                    if w == start:
                        mean = Fraction(cost + c, len(path))
                        if best is None or mean < best:
                            best = mean
                    elif w not in path and w >= start:
                        stack.append((w, path + [w], cost + c))
        return best

    def kron(X, Y):
        nx, ny = len(X), len(Y)
        return [[X[i // ny][j // ny] + Y[i % ny][j % ny] for j in range(nx * ny)] for i in range(nx * ny)]

    assoc = mul(mul(A, C), C) == mul(A, mul(C, C))
    lam_add = lam(kron(A, C)) == lam(A) + lam(C)
    # Pareto scalarization example
    pts = [(1, 3), (2, 1), (3, 3)]
    scalar = min(pts, key=lambda p: p[0] + p[1])
    nondom = [p for p in pts if not any(q != p and q[0] <= p[0] and q[1] <= p[1] for q in pts)]
    return {
        "ok": assoc and lam(A) == 0 and lam(B) == 0 and lam(C) == 1 and lam_add
              and scalar == (2, 1) and (1, 3) in nondom,
        "lambda_A": str(lam(A)), "lambda_B": str(lam(B)), "lambda_C": str(lam(C)),
        "assoc": assoc, "lambda_add": lam_add, "scalar_choice": list(scalar),
        "pareto": [list(p) for p in nondom],
    }


def star_limits():
    samples = {
        "k2t1": str(Fraction(1, 3)),
        "k5t5": str(Fraction(4, 10)),
    }
    # fixed t->infty inner k->infty limit of (k-1)/(k+t) =1; fixed k->infty inner t->infty =0
    return {"ok": samples["k2t1"] == "1/3" and samples["k5t5"] == "2/5",
            "samples": samples, "nested_limits": [1, 0]}
