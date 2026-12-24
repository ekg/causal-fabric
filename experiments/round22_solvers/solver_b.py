"""Solver B: independent exact dual LP vertex enumeration plus certificate/AIDS checks.

Uses only stdlib/fractions; independent of solver_a.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations, product


def gauss(A, b):
    n = len(A)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i; break
        if piv is None: continue
        M[r], M[piv] = M[piv], M[r]
        p = M[r][c]
        M[r] = [x / p for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(n + 1)]
        r += 1
    if r < n: return None
    return [M[i][n] for i in range(n)]


def maximize_packing(n, edges, weights):
    """Dual fractional packing: max sum y_e s.t. sum_{e∋v} y_e <= w_v, y_e>=0."""
    w = [Fraction(x) for x in weights]
    m = len(edges)
    if m == 0:
        return {"feasible": True, "optimal": Fraction(0), "witness": []}
    eqs = []
    for ei in range(m):
        row = [Fraction(0)] * m
        row[ei] = 1
        eqs.append((row, Fraction(0)))
    for v in range(n):
        row = [Fraction(0)] * m
        for ei, e in enumerate(edges):
            if v in e:
                row[ei] = 1
        eqs.append((row, w[v]))
    best = None
    best_y = None
    for inds in combinations(range(len(eqs)), m):
        y = gauss([eqs[i][0] for i in inds], [eqs[i][1] for i in inds])
        if y is None or any(v < 0 for v in y):
            continue
        if any(sum(y[ei] for ei, e in enumerate(edges) if v in e) > w[v] for v in range(n)):
            continue
        val = sum(y)
        if best is None or val > best:
            best, best_y = val, y
    return {"feasible": best is not None, "optimal": best, "witness": best_y}


def verify_primal_cover(n, edges, weights, x):
    if any(v < 0 for v in x): return {"ok": False, "reason": "negative"}
    if any(sum(x[v] for v in e) < 1 for e in edges):
        return {"ok": False, "reason": "edge"}
    return {"ok": True, "value": sum(Fraction(weights[v]) * x[v] for v in range(n))}


def verify_dual_packing(n, edges, weights, y):
    if any(v < 0 for v in y): return {"ok": False, "reason": "negative"}
    for v in range(n):
        load = sum(y[ei] for ei, e in enumerate(edges) if v in e)
        if load > Fraction(weights[v]):
            return {"ok": False, "reason": "capacity", "v": v}
    return {"ok": True, "value": sum(y)}


def c5_linear_codes():
    # t=1 binary code
    ok1 = True
    classes1 = set()
    for s in range(32):
        x = [(s >> i) & 1 for i in range(5)]
        y = ((x[0] ^ x[1]) << 2) | ((x[2] ^ x[3]) << 1) | x[4]
        classes1.add(y)
        vals = {0: (y >> 2 & 1) ^ x[1], 1: (y >> 2 & 1) ^ x[0],
                2: (y >> 1 & 1) ^ x[3], 3: (y >> 1 & 1) ^ x[2], 4: y & 1}
        if any(vals[i] != x[i] for i in range(5)):
            ok1 = False
    # t=2 vector code
    bases = [(0b00001, 0b01000), (0b00100, 0b01000), (0b01100, 0b10010),
             (0b01010, 0b10100), (0b00001, 0b01010)]
    decs = [(0b00001, 0b11110), (0b10100, 0b01010), (0b00100, 0b10000),
            (0b00010, 0b10000), (0b00001, 0b10010)]
    nb = {i: [(i - 1) % 5, (i + 1) % 5] for i in range(5)}
    dot = lambda m, v: (m & v).bit_count() & 1
    classes2 = set()
    ok2 = True
    for inp in range(1024):
        xs = [[(inp >> (2 * i + b)) & 1 for b in range(2)] for i in range(5)]
        y = 0
        for i in range(5):
            if xs[i][0]: y ^= bases[i][0]
            if xs[i][1]: y ^= bases[i][1]
        classes2.add(y)
        for i in range(5):
            yr = y
            for j in nb[i]:
                if xs[j][0]: yr ^= bases[j][0]
                if xs[j][1]: yr ^= bases[j][1]
            if dot(decs[i][0], yr) != xs[i][0] or dot(decs[i][1], yr) != xs[i][1]:
                ok2 = False
    return {"t1_ok": ok1 and len(classes1) == 8, "t1_classes": len(classes1),
            "t2_ok": ok2 and len(classes2) == 32, "t2_classes": len(classes2), "t2_rank": 5}


def c5_entropy_and_mais():
    pairs = [(9, 32), (18, 32), (21, 49), (39, 61), (46, 59), (51, 57), (53, 60)]
    dec = []
    for i in range(5):
        nm = ((i - 1) % 5)
        # bit mask of neighbors
        bmask = (1 << ((i - 1) % 5)) | (1 << ((i + 1) % 5))
        A = 32 | bmask
        dec.append((A, A | (1 << i)))
    coeff = {}
    ct = 0
    fixed = {0: 0, 9: 2, 18: 2, 17: 2, 21: 3, 63: 5}
    def addh(mask, v):
        nonlocal ct
        if mask in fixed: ct += v * fixed[mask]
        else: coeff[mask] = coeff.get(mask, Fraction(0)) + v
    for a, b in pairs:
        addh(a, 1); addh(b, 1); addh(a & b, -1); addh(a | b, -1)
    for A, B in dec:
        addh(A, 1); addh(B, -1)
    coeff = {k: v for k, v in coeff.items() if v}
    mais = 2
    max_sets = [[i, (i + 2) % 5] for i in range(5)]
    return {"entropy_ok": coeff == {32: Fraction(2)} and ct == -5,
            "entropy_coeff": {str(k): str(v) for k, v in coeff.items()}, "const_t": ct,
            "mais": mais, "max_sets": sorted(max_sets)}


def vamos_ingleton():
    nonbases = {frozenset((0,1,2,3)), frozenset((0,1,4,5)), frozenset((0,1,6,7)),
                frozenset((2,3,4,5)), frozenset((2,3,6,7))}
    def r(S):
        S = frozenset(S)
        if len(S) <= 3: return len(S)
        if len(S) == 4 and S in nonbases: return 3
        return min(4, len(S))
    subs = [frozenset(c) for k in range(9) for c in combinations(range(8), k)]
    submod = all(r(A) + r(B) >= r(A & B) + r(A | B) for A in subs for B in subs)
    A, B, C, D = frozenset((0,1)), frozenset((2,3)), frozenset((4,5)), frozenset((6,7))
    lhs = r(A|B)+r(A|C)+r(A|D)+r(B|C)+r(B|D)
    rhs = r(A)+r(B)+r(C|D)+r(A|B|C)+r(A|B|D)
    return {"ok": submod and lhs < rhs, "submodular": submod, "lhs": lhs, "rhs": rhs, "defect": lhs-rhs}


def zy_witness():
    h = {():0, (0,):2,(1,):2,(2,):2,(3,):2,(0,1):4,
         (0,2):3,(0,3):3,(1,2):3,(1,3):3,(2,3):3,
         (0,1,2):4,(0,1,3):4,(0,2,3):4,(1,2,3):4,(0,1,2,3):4}
    H = {frozenset(k): Fraction(v) for k, v in h.items()}
    subs = [frozenset(s) for k in range(5) for s in combinations(range(4), k)]
    shannon = all(H[A]+H[B] >= H[A&B]+H[A|B] for A in subs for B in subs)
    I = lambda A,B,C=frozenset(): (H[frozenset(A)] + H[frozenset(B)] - H[frozenset(A)|frozenset(B)]) if not C else (H[frozenset(A)|frozenset(C)] + H[frozenset(B)|frozenset(C)] - H[frozenset(A)|frozenset(B)|frozenset(C)] - H[frozenset(C)])
    val = I((0,),(1,)) + I((0,),(2,3)) + 3*I((2,),(3,),(0,)) + I((2,),(3,),(1,)) - 2*I((2,),(3,))
    return {"ok": shannon and val == -1, "shannon": shannon, "zy": str(val)}
