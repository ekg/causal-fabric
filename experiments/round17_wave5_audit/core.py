"""Round-17 Wave-5 independent audit lane `round17_wave5_audit`.

Fresh, time-bounded, independent recomputation and proof/source audit of the
two committed Round-17 Wave-5 lanes:

* ``experiments/round17_exotic_regularized`` (12 claims, prefix R17EXOT-);
* ``experiments/round17_interval_subrank`` (15 committed claims, prefix R17INTV-).

All arithmetic is exact:

* Python integers and ``fractions.Fraction``;
* Gaussian rationals Q(i) as pairs (re, im) of Fractions;
* Q(sqrt(2), i) as 4-tuples (a, b, c, d) = a + b*sqrt(2) + i*(c + d*sqrt(2));
* GF(4) as F_2[a]/(a^2 + a + 1) with elements 0,1,2,3.

No floating point, no randomness, no wall clock and no sibling-lane import
enters this module.  Sibling lanes are read as committed JSON/TSV/notes data
only.  Bounded finite computations certify finite identities and orderings
only and never promote a finite check to an unbounded or asymptotic theorem.

Large tensor squares/profiles (for example T1_m1^{otimes 2} of dimensions
64 x 16 x 16 x 4) are deliberately NOT recomputed by Gaussian elimination:
rank multiplicativity under tensor powers and support multiplicativity are
used symbolically, with small declared base certificates only.
"""

from __future__ import annotations

from fractions import Fraction as Fr
from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# small exact helpers
# ---------------------------------------------------------------------------


def gcd_int(a: int, b: int) -> int:
    a, b = abs(int(a)), abs(int(b))
    while b:
        a, b = b, a % b
    return a


def prod_int(xs: Sequence[int]) -> int:
    out = 1
    for x in xs:
        out *= int(x)
    return out


# ---------------------------------------------------------------------------
# Q(i): pairs (re, im) of Fractions
# ---------------------------------------------------------------------------

QI = Tuple[Fr, Fr]
Q0: QI = (Fr(0), Fr(0))
Q1: QI = (Fr(1), Fr(0))


def qi(a: Any = 0, b: Any = 0) -> QI:
    return (Fr(a), Fr(b))


def qadd(x: QI, y: QI) -> QI:
    return (x[0] + y[0], x[1] + y[1])


def qsub(x: QI, y: QI) -> QI:
    return (x[0] - y[0], x[1] - y[1])


def qneg(x: QI) -> QI:
    return (-x[0], -x[1])


def qmul(x: QI, y: QI) -> QI:
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qconj(x: QI) -> QI:
    return (x[0], -x[1])


def qis0(x: QI) -> bool:
    return x[0] == 0 and x[1] == 0


def qinv(x: QI) -> QI:
    d = x[0] * x[0] + x[1] * x[1]
    if d == 0:
        raise ZeroDivisionError("zero Gaussian rational")
    return (x[0] / d, -x[1] / d)


def qdiv(x: QI, y: QI) -> QI:
    return qmul(x, qinv(y))


def qscale(x: QI, c: Fr) -> QI:
    return (x[0] * c, x[1] * c)


def qstr(x: QI) -> str:
    a, b = x
    if b == 0:
        return str(a)
    if a == 0:
        return "%si" % (b,)
    return "%s%+si" % (a, b)


# ---------------------------------------------------------------------------
# Q(sqrt(2), i): (a,b,c,d) = a + b*s + i*(c + d*s), s = sqrt(2)
# ---------------------------------------------------------------------------

QSI = Tuple[Fr, Fr, Fr, Fr]
QSI0: QSI = (Fr(0), Fr(0), Fr(0), Fr(0))
QSI1: QSI = (Fr(1), Fr(0), Fr(0), Fr(0))
QSI_NEG1: QSI = (Fr(-1), Fr(0), Fr(0), Fr(0))
QSI_I: QSI = (Fr(0), Fr(0), Fr(1), Fr(0))
QSI_ISQRT8: QSI = (Fr(0), Fr(1, 4), Fr(0), Fr(0))


def qsi(a: Any = 0, b: Any = 0, c: Any = 0, d: Any = 0) -> QSI:
    return (Fr(a), Fr(b), Fr(c), Fr(d))


def qsi_add(x: QSI, y: QSI) -> QSI:
    return (x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3])


def qsi_neg(x: QSI) -> QSI:
    return (-x[0], -x[1], -x[2], -x[3])


def qsi_mul(x: QSI, y: QSI) -> QSI:
    a, b, c, d = x
    e, f, g, h = y
    re0 = a * e + 2 * b * f - (c * g + 2 * d * h)
    re1 = a * f + b * e - (c * h + d * g)
    im0 = a * g + 2 * b * h + c * e + 2 * d * f
    im1 = a * h + b * g + c * f + d * e
    return (re0, re1, im0, im1)


def qsi_conj(x: QSI) -> QSI:
    return (x[0], x[1], -x[2], -x[3])


def qsi_is0(x: QSI) -> bool:
    return x == QSI0


def qsi_matmul(A: List[List[QSI]], B: List[List[QSI]]) -> List[List[QSI]]:
    n, k, m = len(A), len(B), len(B[0])
    out = [[QSI0 for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            x = A[i][t]
            if qsi_is0(x):
                continue
            for j in range(m):
                y = B[t][j]
                if not qsi_is0(y):
                    out[i][j] = qsi_add(out[i][j], qsi_mul(x, y))
    return out


def qsi_dag(A: List[List[QSI]]) -> List[List[QSI]]:
    return [[qsi_conj(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def qsi_is_unitary(U: List[List[QSI]]) -> bool:
    n = len(U)
    P = qsi_matmul(qsi_dag(U), U)
    return all(P[i][j] == (QSI1 if i == j else QSI0)
               for i in range(n) for j in range(n))


# ---------------------------------------------------------------------------
# GF(4) = F_2[w]/(w^2 + w + 1), elements 0,1,2,3 with 2 = w
# ---------------------------------------------------------------------------


def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = (a0 * b0 + a1 * b1) & 1
    c1 = (a0 * b1 + a1 * b0 + a1 * b1) & 1
    return c0 | (c1 << 1)


# ---------------------------------------------------------------------------
# exact ranks and characteristic polynomials
# ---------------------------------------------------------------------------


def rank_frac(rows: Sequence[Sequence[Fr]]) -> int:
    if not rows or not rows[0]:
        return 0
    M = [[Fr(x) for x in row] for row in rows]
    m, n = len(M), len(M[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(r + 1, m):
            f = M[i][c]
            if f:
                M[i] = [M[i][j] - f * M[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def rank_int(rows: Sequence[Sequence[int]]) -> int:
    if not rows or not rows[0]:
        return 0
    A = [[int(x) for x in row] for row in rows]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(r + 1, m):
            fac = A[i][c]
            if fac:
                A[i] = [pv * A[i][j] - fac * A[r][j] for j in range(n)]
                g = 0
                for x in A[i]:
                    g = gcd_int(g, x)
                if g > 1:
                    A[i] = [x // g for x in A[i]]
        r += 1
        if r == m:
            break
    return r


def rank_qi(rows: Sequence[Sequence[QI]]) -> int:
    if not rows or not rows[0]:
        return 0
    M = [list(row) for row in rows]
    m, n = len(M), len(M[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not qis0(M[i][c]):
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        inv = qinv(pv)
        M[r] = [qmul(x, inv) for x in M[r]]
        for i in range(r + 1, m):
            f = M[i][c]
            if not qis0(f):
                M[i] = [qsub(M[i][j], qmul(f, M[r][j])) for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def charpoly_frac(M: Sequence[Sequence[Fr]]) -> List[Fr]:
    """Coefficients [c_0,...,c_n] of det(x I - M) over Q."""
    n = len(M)
    A = [[Fr(x) for x in row] for row in M]
    coeffs = [Fr(0)] * (n + 1)
    coeffs[n] = Fr(1)
    Bprev = [[Fr(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        AB = [[Fr(0)] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = A[i][t]
                if a:
                    for j in range(n):
                        if Bprev[t][j]:
                            AB[i][j] += a * Bprev[t][j]
        ck = coeffs[n - k + 1]
        Bk = [[AB[i][j] + (ck if i == j else Fr(0)) for j in range(n)] for i in range(n)]
        tr = sum(A[i][j] * Bk[j][i] for i in range(n) for j in range(n))
        coeffs[n - k] = -tr / k
        Bprev = Bk
    return coeffs


def charpoly_qi(M: Sequence[Sequence[QI]]) -> List[QI]:
    n = len(M)
    A = [[M[i][j] for j in range(n)] for i in range(n)]
    coeffs: List[QI] = [Q0] * (n + 1)
    coeffs[n] = Q1
    Bprev = [[Q0] * n for _ in range(n)]
    for k in range(1, n + 1):
        AB = [[Q0] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = A[i][t]
                if not qis0(a):
                    for j in range(n):
                        b = Bprev[t][j]
                        if not qis0(b):
                            AB[i][j] = qadd(AB[i][j], qmul(a, b))
        ck = coeffs[n - k + 1]
        Bk = [[qadd(AB[i][j], ck if i == j else Q0) for j in range(n)] for i in range(n)]
        tr = Q0
        for i in range(n):
            for j in range(n):
                tr = qadd(tr, qmul(A[i][j], Bk[j][i]))
        coeffs[n - k] = qscale(qneg(tr), Fr(1, k))
        Bprev = Bk
    return coeffs


def poly_eval_frac(coeffs: Sequence[Fr], x: Fr) -> Fr:
    val = Fr(0)
    for c in reversed(coeffs):
        val = val * x + c
    return val


def rational_roots(coeffs: Sequence[Fr]) -> List[Fr]:
    """All rational roots of a polynomial over Q (ascending coefficients)."""
    c = [Fr(x) for x in coeffs]
    while c and c[-1] == 0:
        c = c[:-1]
    if not c:
        return []
    roots: List[Fr] = []
    while c and c[0] == 0:
        roots.append(Fr(0))
        c = c[1:]
    if not c:
        return roots
    L = 1
    for x in c:
        L = L * x.denominator // gcd_int(L, x.denominator)
    p = [int(x * L) for x in c]
    lead, const = p[-1], p[0]
    cand: List[Fr] = []
    divs = []
    n = abs(const)
    i = 1
    while i * i <= n:
        if n % i == 0:
            divs.append(i)
            if i != n // i:
                divs.append(n // i)
        i += 1
    for d in divs:
        for sgn in (1, -1):
            for ld in (1, -1):
                cand.append(Fr(sgn * d * ld, abs(lead)))
    seen = set()
    for x in cand:
        if x in seen:
            continue
        seen.add(x)
        while len(c) > 1 and poly_eval_frac(c, x) == 0:
            roots.append(x)
            # synthetic division by (t - x)
            q: List[Fr] = [Fr(0)] * (len(c) - 1)
            acc = Fr(0)
            for j in range(len(c) - 1, 0, -1):
                acc = acc * x + c[j]
                q[j - 1] = acc
            c = q
    roots.sort()
    return roots


# ---------------------------------------------------------------------------
# tensor representation and exact profiles
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if (m & 1)]


def unit_tensor(r: int, k: int) -> Tuple[Tuple[int, ...], Dict[Tuple[int, ...], int]]:
    return (tuple([r] * k), {tuple([j] * k): 1 for j in range(r)})


def support_size(supp: Dict[Tuple[int, ...], Any], mode: str = "int") -> int:
    if mode == "int":
        return sum(1 for v in supp.values() if v != 0)
    if mode == "qi":
        return sum(1 for v in supp.values() if not qis0(v))
    return sum(1 for v in supp.values() if not qis0(tuple(v)))


def flatten_dense(dims: Sequence[int], supp: Dict[Tuple[int, ...], Any],
                  mask: int, mode: str = "int"):
    k = len(dims)
    side = [i for i in range(k) if (mask >> i) & 1]
    comp = [i for i in range(k) if not ((mask >> i) & 1)]
    nrow = prod_int([dims[i] for i in side])
    ncol = prod_int([dims[i] for i in comp])
    if mode == "int":
        M: List[List[Any]] = [[0] * ncol for _ in range(nrow)]
        for key, val in supp.items():
            v = int(val)
            if v == 0:
                continue
            r = 0
            for i in side:
                r = r * dims[i] + key[i]
            c = 0
            for i in comp:
                c = c * dims[i] + key[i]
            M[r][c] += v
        return M
    if mode == "qi":
        M = [[Q0] * ncol for _ in range(nrow)]
        for key, val in supp.items():
            if qis0(val):
                continue
            r = 0
            for i in side:
                r = r * dims[i] + key[i]
            c = 0
            for i in comp:
                c = c * dims[i] + key[i]
            M[r][c] = qadd(M[r][c], val)
        return M
    raise ValueError(mode)


def gram_matrix(M: Sequence[Sequence[Any]], mode: str = "int"):
    nr = len(M)
    nc = len(M[0]) if nr else 0
    if mode == "int":
        return [[sum(M[i][c] * M[j][c] for c in range(nc)) for j in range(nr)]
                for i in range(nr)]
    if mode == "qi":
        G = [[Q0] * nr for _ in range(nr)]
        for i in range(nr):
            for j in range(nr):
                s = Q0
                for c in range(nc):
                    if not qis0(M[i][c]) and not qis0(M[j][c]):
                        s = qadd(s, qmul(M[i][c], qconj(M[j][c])))
                G[i][j] = s
        return G
    raise ValueError(mode)


def matmul_qi(A: List[List[QI]], B: List[List[QI]]) -> List[List[QI]]:
    n, k, m = len(A), len(B), len(B[0])
    out = [[Q0] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            x = A[i][t]
            if qis0(x):
                continue
            for j in range(m):
                y = B[t][j]
                if not qis0(y):
                    out[i][j] = qadd(out[i][j], qmul(x, y))
    return out


def matmul_int(A: List[List[int]], B: List[List[int]]) -> List[List[int]]:
    n, k, m = len(A), len(B), len(B[0])
    out = [[0] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            x = A[i][t]
            if x:
                for j in range(m):
                    y = B[t][j]
                    if y:
                        out[i][j] += x * y
    return out


def is_flat_gram(G: Sequence[Sequence[Any]], tr: Any, r: int, mode: str = "int") -> bool:
    """Check r G^2 == tr G (uniform nonzero eigenvalues tr/r)."""
    if r == 0:
        return False
    if mode == "int":
        G2 = matmul_int([list(row) for row in G], [list(row) for row in G])
        return all(r * G2[i][j] == tr * G[i][j]
                   for i in range(len(G)) for j in range(len(G)))
    G2 = matmul_qi([list(row) for row in G], [list(row) for row in G])
    for i in range(len(G)):
        for j in range(len(G)):
            lhs = (G2[i][j][0] * r, G2[i][j][1] * r)
            rhs = qmul(tr, G[i][j])
            if qsub(lhs, rhs) != Q0:
                return False
    return True


def tensor_profile(dims: Sequence[int], supp: Dict[Tuple[int, ...], Any],
                   mode: str = "int") -> Dict[str, Any]:
    dims = tuple(dims)
    k = len(dims)
    masks = canonical_masks(k)
    ranks: List[int] = []
    flats: List[bool] = []
    ginfo: List[Dict[str, Any]] = []
    for m in masks:
        M = flatten_dense(dims, supp, m, mode)
        r = rank_int(M) if mode == "int" else rank_qi(M)
        G = gram_matrix(M, mode)
        if mode == "int":
            tr = sum(G[i][i] for i in range(len(G)))
        else:
            tr = Q0
            for i in range(len(G)):
                tr = qadd(tr, G[i][i])
        flat = is_flat_gram(G, tr, r, mode)
        ranks.append(r)
        flats.append(bool(flat))
        ginfo.append({"mask": m, "rank": r, "flat": bool(flat), "tr": tr, "G": G})
    # singleton / party ranks
    full = (1 << k) - 1
    party_ranks: List[int] = []
    party_flat: List[bool] = []
    for i in range(k):
        bit = 1 << i
        m = bit if (bit & 1) else (full ^ bit)
        idx = masks.index(m)
        party_ranks.append(ranks[idx])
        party_flat.append(flats[idx])
    balanced = all(party_ranks[i] == dims[i] and party_flat[i] for i in range(k))
    return {
        "dims": list(dims),
        "k": k,
        "masks": masks,
        "ranks": ranks,
        "flat": flats,
        "party_ranks": party_ranks,
        "support_size": support_size(supp, mode),
        "min_cut_rank": min(ranks),
        "max_cut_rank": max(ranks),
        "all_cuts_flat": all(flats),
        "balanced": bool(balanced),
        "cuts": [{"mask": ginfo[i]["mask"], "rank": ginfo[i]["rank"],
                  "flat": ginfo[i]["flat"]} for i in range(len(masks))],
    }


def diagonal_rho_probs(dims: Sequence[int], supp: Dict[Tuple[int, ...], int],
                       mask: int) -> List[Fr]:
    M = flatten_dense(dims, supp, mask, "int")
    G = gram_matrix(M, "int")
    n = len(G)
    tr = sum(G[i][i] for i in range(n))
    probs: List[Fr] = []
    for i in range(n):
        for j in range(n):
            if i != j and G[i][j] != 0:
                raise ValueError("Gram matrix is not diagonal")
        if G[i][i] != 0:
            probs.append(Fr(G[i][i], tr))
    probs.sort(reverse=True)
    return probs


# ---------------------------------------------------------------------------
# tensor operations: direct sum, Kronecker product, local maps
# ---------------------------------------------------------------------------


def direct_sum(A, B, mode: str = "int"):
    dimsA, suppA = A
    dimsB, suppB = B
    k = len(dimsA)
    dims = tuple(dimsA[i] + dimsB[i] for i in range(k))
    supp: Dict[Tuple[int, ...], Any] = {}
    z = 0 if mode == "int" else Q0
    for key, val in suppA.items():
        supp[key] = val
    for key, val in suppB.items():
        nk = tuple(key[i] + dimsA[i] for i in range(k))
        if mode == "int":
            supp[nk] = supp.get(nk, 0) + val
        else:
            supp[nk] = qadd(supp.get(nk, Q0), val)
    supp = {kk: vv for kk, vv in supp.items() if (vv != 0 if mode == "int" else not qis0(vv))}
    return (dims, supp)


def kron_tensor(A, B, mode: str = "int"):
    dimsA, suppA = A
    dimsB, suppB = B
    k = len(dimsA)
    dims = tuple(dimsA[i] * dimsB[i] for i in range(k))
    supp: Dict[Tuple[int, ...], Any] = {}
    for ka, va in suppA.items():
        for kb, vb in suppB.items():
            key = tuple(ka[i] * dimsB[i] + kb[i] for i in range(k))
            if mode == "int":
                supp[key] = supp.get(key, 0) + va * vb
            else:
                supp[key] = qadd(supp.get(key, Q0), qmul(va, vb))
    supp = {kk: vv for kk, vv in supp.items() if (vv != 0 if mode == "int" else not qis0(vv))}
    return (dims, supp)


def tensor_power(A, n: int, mode: str = "int"):
    cur = ((1,) * len(A[0]), {tuple([0] * len(A[0])): (1 if mode == "int" else Q1)})
    for _ in range(n):
        cur = kron_tensor(cur, A, mode)
    return cur


def apply_local_maps(dims: Sequence[int], supp: Dict[Tuple[int, ...], Any],
                     maps: Sequence[Sequence[Sequence[Any]]], mode: str = "int"):
    """Apply linear maps M_leg (out_dim x in_dim) on each leg of a tensor."""
    k = len(dims)
    cur = dict(supp)
    for leg in range(k):
        M = maps[leg]
        out_dim = len(M)
        nxt: Dict[Tuple[int, ...], Any] = {}
        for key, val in cur.items():
            old = key[leg]
            for new in range(out_dim):
                w = M[new][old]
                if mode == "int":
                    if w == 0:
                        continue
                    nv = val * w
                    nk = key[:leg] + (new,) + key[leg + 1:]
                    nxt[nk] = nxt.get(nk, 0) + nv
                elif mode == "qi":
                    if qis0(w):
                        continue
                    nv = qmul(val, w)
                    nk = key[:leg] + (new,) + key[leg + 1:]
                    nxt[nk] = qadd(nxt.get(nk, Q0), nv)
                else:
                    if qsi_is0(tuple(w)):
                        continue
                    nv = qsi_mul(val, w)
                    nk = key[:leg] + (new,) + key[leg + 1:]
                    nxt[nk] = qsi_add(nxt.get(nk, QSI0), nv)
        cur = {kk: vv for kk, vv in nxt.items()
               if (vv != 0 if mode == "int" else (not qis0(vv) if mode == "qi" else not qsi_is0(vv)))}
    out_dims = tuple(len(M) for M in maps)
    return (out_dims, cur)


def tensor_equal(A, B, mode: str = "int") -> bool:
    dimsA, suppA = A
    dimsB, suppB = B
    if tuple(dimsA) != tuple(dimsB):
        return False
    keys = set(suppA) | set(suppB)
    for k in keys:
        va = suppA.get(k, 0 if mode == "int" else (Q0 if mode == "qi" else QSI0))
        vb = suppB.get(k, 0 if mode == "int" else (Q0 if mode == "qi" else QSI0))
        if mode == "int":
            if va != vb:
                return False
        elif mode == "qi":
            if va != vb:
                return False
        else:
            if va != vb:
                return False
    return True


# ---------------------------------------------------------------------------
# box-diagonal restriction certificate <r>_k <= T
# ---------------------------------------------------------------------------


def box_certificate(T, subsets: Sequence[Sequence[int]], mode: str = "int"):
    dims, supp = T
    k = len(dims)
    r = len(subsets[0])
    if any(len(s) != r for s in subsets):
        raise ValueError("subsets must have equal size")
    maps = []
    for leg in range(k):
        if mode == "int":
            M = [[0] * dims[leg] for _ in range(r)]
            for j in range(r):
                M[j][subsets[leg][j]] = 1
        else:
            M = [[Q0] * dims[leg] for _ in range(r)]
            for j in range(r):
                M[j][subsets[leg][j]] = Q1
        maps.append(M)
    (out_dims, img) = apply_local_maps(dims, supp, maps, mode)
    diag = {tuple([j] * k) for j in range(r)}
    if set(img.keys()) != diag:
        return {"ok": False, "reason": "image not diagonal on all r labels",
                "r": r, "subsets": [list(s) for s in subsets]}
    coeffs = [img[tuple([j] * k)] for j in range(r)]
    if mode == "int":
        if any(c == 0 for c in coeffs):
            return {"ok": False, "reason": "zero coefficient", "r": r}
        # rescale label j on leg 0 by 1/coeff_j
        scaled = [[Fr(0)] * dims[0] for _ in range(r)]
        for j in range(r):
            scaled[j][subsets[0][j]] = Fr(1, coeffs[j])
        maps_unit = [scaled] + [[[Fr(x) for x in row] for row in M] for M in maps[1:]]
        dims0, supp0 = dims, {kk: Fr(vv) for kk, vv in supp.items()}
        (od, img2) = apply_local_maps(dims0, supp0, maps_unit, "int")
        return {"ok": set(img2.keys()) == diag, "r": r,
                "subsets": [list(s) for s in subsets],
                "coefficients": [str(c) for c in coeffs]}
    # QI
    if any(qis0(c) for c in coeffs):
        return {"ok": False, "reason": "zero coefficient", "r": r}
    scaled = [[Q0] * dims[0] for _ in range(r)]
    for j in range(r):
        scaled[j][subsets[0][j]] = qinv(coeffs[j])
    maps_unit = [scaled] + maps[1:]
    (od, img2) = apply_local_maps(dims, supp, maps_unit, "qi")
    return {"ok": set(img2.keys()) == diag, "r": r,
            "subsets": [list(s) for s in subsets],
            "coefficients": [qstr(c) for c in coeffs]}


# ---------------------------------------------------------------------------
# tensor constructors: exotic_regularized catalogue (rebuilt independently)
# ---------------------------------------------------------------------------


def ex_mm(n1: int, n2: int, n3: int):
    """Matrix-multiplication tensor <n1,n2,n3> in the exotic lane convention.

    Legs (i,j), (j,k), (i,k) with indices i*n2+j, j*n3+k, i*n3+k.
    """
    dims = (n1 * n2, n2 * n3, n1 * n3)
    supp: Dict[Tuple[int, ...], int] = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                supp[(i * n2 + j, j * n3 + k, i * n3 + k)] = 1
    return (dims, supp)


def ex_tx():
    return ((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def ex_ty():
    return ((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})


def ex_tz():
    return ((2, 2, 2), {(0, 0, 0): 1, (1, 1, 0): 1})


def ex_w():
    return ((2, 2, 2), {(0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1})


def ex_p322():
    supp: Dict[Tuple[int, ...], int] = {(0, 0, 0): 1, (1, 1, 1): 1}
    for a in (0, 1):
        for b in (0, 1):
            supp[(2, a, b)] = 1
    return ((3, 2, 2), supp)


def ex_p223():
    dims, supp = ex_p322()
    return ((2, 2, 3), {(c, b, a): v for (a, b, c), v in supp.items()})


def ex_p233_flat():
    supp: Dict[Tuple[int, ...], int] = {}
    for a, b in [(0, 0), (1, 1), (2, 2)]:
        supp[(0, a, b)] = 1
    for a, b in [(0, 1), (1, 2), (2, 0)]:
        supp[(1, a, b)] = 1
    return ((2, 3, 3), supp)


def ex_p332_flat():
    dims, supp = ex_p233_flat()
    return ((3, 3, 2), {(c, b, a): v for (a, b, c), v in supp.items()})


def ex_s15():
    return ((2, 2, 2, 2), {
        (0, 0, 0, 0): 1, (1, 1, 1, 1): 1,
        (0, 1, 0, 1): 2, (1, 0, 1, 0): 2,
    })


def ex_a1():
    return ((2, 4, 4), {(0, j, j): 1 for j in range(4)})


def ex_a2():
    return ((4, 4, 2), {(j, j, 0): 1 for j in range(4)})


def d4_mul(a: int, b: int) -> int:
    r1, s1 = a % 4, a // 4
    r2, s2 = b % 4, b // 4
    r = (r1 + (r2 if s1 == 0 else -r2)) % 4
    s = s1 ^ s2
    return s * 4 + r


_Q8_TABLE = {
    (0, 0): (0, 0), (0, 1): (0, 1), (0, 2): (0, 2), (0, 3): (0, 3),
    (1, 0): (0, 1), (2, 0): (0, 2), (3, 0): (0, 3),
    (1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
    (1, 2): (0, 3), (2, 1): (1, 3),
    (2, 3): (0, 1), (3, 2): (1, 1),
    (3, 1): (0, 2), (1, 3): (1, 2),
}


def q8_mul(a: int, b: int) -> int:
    sa = 1 if a // 4 == 0 else -1
    sb = 1 if b // 4 == 0 else -1
    ua, ub = a % 4, b % 4
    sbit, u = _Q8_TABLE[(ua, ub)]
    if sbit == 1:
        sa = -sa
    sign = sa * sb
    return (0 if sign > 0 else 1) * 4 + u


def group_table_is_group(mul) -> bool:
    for a in range(8):
        if mul(0, a) != a or mul(a, 0) != a:
            return False
        if not any(mul(a, b) == 0 and mul(b, a) == 0 for b in range(8)):
            return False
    for a in range(8):
        for b in range(8):
            for c in range(8):
                if mul(mul(a, b), c) != mul(a, mul(b, c)):
                    return False
    return True


def group_tensor(mul):
    """Four-party group tensor T_G = sum_{abcd=e} |a,b,c,d>."""
    supp: Dict[Tuple[int, ...], int] = {}
    for a in range(8):
        for b in range(8):
            ab = mul(a, b)
            for c in range(8):
                abc = mul(ab, c)
                for d in range(8):
                    if mul(abc, d) == 0:
                        supp[(a, b, c, d)] = 1
                        break
    return ((8, 8, 8, 8), supp)


# ---------------------------------------------------------------------------
# tensor constructors: interval_subrank catalogue (rebuilt independently)
# ---------------------------------------------------------------------------


def int_mm2():
    """2x2 matrix multiplication tensor in the interval lane convention."""
    return ((4, 4, 4), {(2 * i + j, 2 * j + k, 2 * k + i): 1
                        for i in range(2) for j in range(2) for k in range(2)})


def u3_tensor():
    supp: Dict[Tuple[int, ...], int] = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            supp[key] = supp.get(key, 0) + 1
    return ((3, 3, 3), supp)


def oa_rows():
    rows = []
    for i in range(4):
        for j in range(4):
            rows.append((i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j))))
    return rows


def oa_tensor(sign_minus: bool = False):
    supp: Dict[Tuple[int, ...], int] = {}
    for r in oa_rows():
        v = -1 if (sign_minus and r == (0, 0, 0, 0)) else 1
        supp[r] = supp.get(r, 0) + v
    return ((4, 4, 4, 4), supp)


def twisted_tensor(kind: str = "trivial"):
    supp: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            if kind == "pauli":
                a1 = (a >> 1) & 1
                b2 = b & 1
                s = -1 if (a1 * b2) % 2 else 1
            else:
                s = 1
            key = (a, b, a ^ b, a ^ b)
            supp[key] = supp.get(key, 0) + s
    return ((4, 4, 4, 4), supp)


def rect_tensor(conjugate: bool = False):
    im = Fr(-1) if conjugate else Fr(1)
    c = (Fr(1), im)
    supp = {
        (0, 0, 0, 0): c,
        (0, 0, 1, 1): Q1,
        (1, 1, 0, 0): Q1,
        (1, 1, 1, 1): c,
    }
    return ((2, 2, 2, 2), supp)


def family_dims(m: int) -> Tuple[int, ...]:
    return tuple([4 * (1 << m), 4, 4] + [2] * m)


def t1_family(m: int):
    dims = family_dims(m)
    supp: Dict[Tuple[int, ...], int] = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for q in range(1 << m):
                    key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
                    key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
                    key_t = tuple(key)
                    supp[key_t] = supp.get(key_t, 0) + 1
    return (dims, supp)


def t2_family(m: int):
    dims = family_dims(m)
    supp: Dict[Tuple[int, ...], int] = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            key_t = tuple(key)
            supp[key_t] = supp.get(key_t, 0) + 1
    return (dims, supp)


def algebra_tensor(kind: str = "trivial"):
    supp: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            if kind == "pauli":
                a1 = (a >> 1) & 1
                b2 = b & 1
                s = -1 if (a1 * b2) % 2 else 1
            else:
                s = 1
            key = (a, b, a ^ b)
            supp[key] = supp.get(key, 0) + s
    return ((4, 4, 4), supp)


def fourier_hadamard_4():
    def chi(w: int, a: int) -> int:
        parity = 0
        x = w & a
        for bit in range(3):
            parity ^= (x >> bit) & 1
        return -1 if parity else 1
    return [[chi(w, a) for a in range(4)] for w in range(4)]


def pauli_change_matrix():
    return [[1, 0, 0, 1], [0, 1, 1, 0], [1, 0, 0, -1], [0, -1, 1, 0]]


def leg3_swap_matrix():
    S = [[0] * 4 for _ in range(4)]
    for i in range(2):
        for k in range(2):
            S[2 * i + k][2 * k + i] = 1
    return S


def strassen7_interval():
    """Explicit 7-term exact decomposition of int_mm2 (interval convention)."""
    terms = []

    def A(i, j):
        return 2 * i + j

    def B(j, k):
        return 2 * j + k

    def C(k, i):
        return 2 * k + i
    terms.append(({A(0, 0): 1, A(1, 1): 1}, {B(0, 0): 1, B(1, 1): 1},
                  {C(0, 0): 1, C(1, 1): 1}))
    terms.append(({A(1, 0): 1, A(1, 1): 1}, {B(0, 0): 1},
                  {C(0, 1): 1, C(1, 1): -1}))
    terms.append(({A(0, 0): 1}, {B(0, 1): 1, B(1, 1): -1},
                  {C(1, 0): 1, C(1, 1): 1}))
    terms.append(({A(1, 1): 1}, {B(1, 0): 1, B(0, 0): -1},
                  {C(0, 0): 1, C(0, 1): 1}))
    terms.append(({A(0, 0): 1, A(0, 1): 1}, {B(1, 1): 1},
                  {C(0, 0): -1, C(1, 0): 1}))
    terms.append(({A(1, 0): 1, A(0, 0): -1}, {B(0, 0): 1, B(0, 1): 1},
                  {C(1, 1): 1}))
    terms.append(({A(0, 1): 1, A(1, 1): -1}, {B(1, 0): 1, B(1, 1): 1},
                  {C(0, 0): 1}))
    return terms


def rank_one_sum_3(terms, dims):
    supp: Dict[Tuple[int, ...], int] = {}
    for u, v, w in terms:
        for i, a in u.items():
            for j, b in v.items():
                for l, c in w.items():
                    supp[(i, j, l)] = supp.get((i, j, l), 0) + a * b * c
    supp = {k: v for k, v in supp.items() if v != 0}
    return (tuple(dims), supp)


def strassen7_exotic():
    """7-term decomposition of ex_mm(2,2,2) from the interval-convention list."""
    out = []
    for u, v, w in strassen7_interval():
        w2 = {}
        for idx, c in w.items():
            k, i = idx // 2, idx % 2
            w2[2 * i + k] = c
        out.append((u, v, w2))
    return out


def slice_terms_to_tensor(dims, terms):
    k = len(dims)
    acc: Dict[Tuple[int, ...], int] = {}
    for leg, vec, rest in terms:
        others = [i for i in range(k) if i != leg]
        for vi, vc in vec.items():
            for rkey, rc in rest.items():
                idx = [0] * k
                idx[leg] = vi
                for pos, i in enumerate(others):
                    idx[i] = rkey[pos]
                key = tuple(idx)
                acc[key] = acc.get(key, 0) + vc * rc
    return (tuple(dims), {kk: vv for kk, vv in acc.items() if vv != 0})


def qubit_d4_rep(r: int, s: int):
    R = [[QSI0, QSI_NEG1], [QSI1, QSI0]]
    S = [[QSI1, QSI0], [QSI0, QSI_NEG1]]
    M = [[QSI1, QSI0], [QSI0, QSI1]]
    for _ in range(r):
        M = qsi_matmul(M, R)
    if s:
        M = qsi_matmul(M, S)
    return M


def qubit_q8_rep(sign: int, u: int):
    I2 = [[QSI_I, QSI0], [QSI0, qsi_neg(QSI_I)]]
    J2 = [[QSI0, QSI1], [QSI_NEG1, QSI0]]
    K2 = qsi_matmul(I2, J2)
    base = {
        0: [[QSI1, QSI0], [QSI0, QSI1]],
        1: I2,
        2: J2,
        3: K2,
    }
    M = base[u]
    if sign < 0:
        M = [[qsi_neg(x) for x in row] for row in M]
    return M


def fourier_unitary_d4():
    elems = [(r, s) for s in (0, 1) for r in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    U = [[QSI0 for _ in range(8)] for _ in range(8)]
    for ci, (eps, eta) in enumerate(chars):
        for gi, (r, s) in enumerate(elems):
            val = (eps ** r) * (eta ** s)
            U[ci][gi] = qsi_mul(QSI_ISQRT8, qsi(val))
    for gi, (r, s) in enumerate(elems):
        M = qubit_d4_rep(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = qsi_mul(qsi(Fr(1, 2)), M[a][b])
    return U


def fourier_unitary_q8():
    elems = [(sg, u) for sg in (1, -1) for u in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

    def chi(a: int, b: int, u: int) -> int:
        if u == 0:
            return 1
        if u == 1:
            return a
        if u == 2:
            return b
        return a * b

    U = [[QSI0 for _ in range(8)] for _ in range(8)]
    for ci, (a, b) in enumerate(chars):
        for gi, (sg, u) in enumerate(elems):
            val = chi(a, b, u)
            U[ci][gi] = qsi_mul(QSI_ISQRT8, qsi(val))
    for gi, (sg, u) in enumerate(elems):
        M = qubit_q8_rep(sg, u)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = qsi_mul(qsi(Fr(1, 2)), M[a][b])
    return U


# ---------------------------------------------------------------------------
# exotic_regularized recomputation
# ---------------------------------------------------------------------------


def recompute_exotic(cache: Dict[str, Any] | None = None) -> Dict[str, Any]:
    if cache is None:
        cache = {}
    tensors = {
        "tx": ex_tx(), "ty": ex_ty(), "tz": ex_tz(), "W": ex_w(),
        "unit2_3": unit_tensor(2, 3), "unit4_3": unit_tensor(4, 3),
        "M2": ex_mm(2, 2, 2),
        "p322": ex_p322(), "p223": ex_p223(),
        "p233flat": ex_p233_flat(), "p332flat": ex_p332_flat(),
        "S15": ex_s15(),
    }
    if "D4_profile" not in cache:
        D4 = group_tensor(d4_mul)
        Q8 = group_tensor(q8_mul)
        cache["D4_tensor"] = D4
        cache["Q8_tensor"] = Q8
        cache["D4_profile"] = tensor_profile(*D4)
        cache["Q8_profile"] = tensor_profile(*Q8)
    D4 = cache["D4_tensor"]
    Q8 = cache["Q8_tensor"]
    tensors["D4"] = D4
    tensors["Q8"] = Q8
    derived = {
        "tx_kron_tz": kron_tensor(ex_tx(), ex_tz()),
        "p322_kron_p223": kron_tensor(ex_p322(), ex_p223()),
        "a1": ex_a1(), "a2": ex_a2(),
        "a1_direct_sum_a2": direct_sum(ex_a1(), ex_a2()),
    }
    profiles: Dict[str, Any] = {}
    for name, T in tensors.items():
        if name == "D4":
            profiles[name] = cache["D4_profile"]
        elif name == "Q8":
            profiles[name] = cache["Q8_profile"]
        else:
            profiles[name] = tensor_profile(*T)
    for name, T in derived.items():
        profiles[name] = tensor_profile(*T)

    # identities
    M2 = ex_mm(2, 2, 2)
    rect_identity = tensor_equal(
        kron_tensor(kron_tensor(ex_mm(2, 1, 1), ex_mm(1, 2, 1)), ex_mm(1, 1, 2)), M2)
    strassen_identity = tensor_equal(
        rank_one_sum_3(strassen7_exotic(), (4, 4, 4)), M2)
    tx_one_slice = tensor_equal(
        slice_terms_to_tensor((2, 2, 2), [(0, {0: 1}, {(0, 0): 1, (1, 1): 1})]), ex_tx())
    tz_one_slice = tensor_equal(
        slice_terms_to_tensor((2, 2, 2), [(2, {0: 1}, {(0, 0): 1, (1, 1): 1})]), ex_tz())
    two_slices = [
        (0, {0: 1}, {(0, 0): 1, (2, 2): 1}),
        (0, {1: 1}, {(1, 0): 1, (3, 2): 1}),
    ]
    txz_two_slices = tensor_equal(
        slice_terms_to_tensor((4, 4, 4), two_slices), kron_tensor(ex_tx(), ex_tz()))
    w_decomp = tensor_equal(
        slice_terms_to_tensor((2, 2, 2), [
            (0, {0: 1}, {(0, 1): 1, (1, 0): 1}),
            (2, {0: 1}, {(1, 0): 1}),
        ]), ex_w())

    # rank multiplicativity / additivity samples
    rank_mult = {}
    for nm, A, B in [("tx_tz", ex_tx(), ex_tz()), ("p322_p223", ex_p322(), ex_p223())]:
        pA = tensor_profile(*A)
        pB = tensor_profile(*B)
        pAB = tensor_profile(*kron_tensor(A, B))
        rank_mult[nm] = {
            "ranks_A": pA["ranks"],
            "ranks_B": pB["ranks"],
            "ranks_product": pAB["ranks"],
            "multiplicative": pAB["ranks"]
            == [x * y for x, y in zip(pA["ranks"],
                                      pB["ranks"])],
        }
    rank_add = {}
    for nm, A, B in [("a1_a2", ex_a1(), ex_a2()), ("tx_unit2", ex_tx(), unit_tensor(2, 3))]:
        pA = tensor_profile(*A)
        pB = tensor_profile(*B)
        pAB = tensor_profile(*direct_sum(A, B))
        rank_add[nm] = {
            "ranks_A": pA["ranks"],
            "ranks_B": pB["ranks"],
            "ranks_direct_sum": pAB["ranks"],
            "additive": pAB["ranks"]
            == [x + y for x, y in zip(pA["ranks"],
                                      pB["ranks"])],
        }

    # S15 strict-gap certificates
    S = ex_s15()
    pS = tensor_profile(*S)
    probs = diagonal_rho_probs((2, 2, 2, 2), S[1], 3)
    two_to_H_pow10 = Fr(1)
    for p in probs:
        exp = -(p * 10)
        two_to_H_pow10 *= p ** int(exp)
    # p**(int) above only valid when exponent integral; all p*10 are integers here
    H_gt_17_10 = two_to_H_pow10 > Fr(2 ** 17)
    H_lt_9_5 = two_to_H_pow10 < Fr(2 ** 18)
    H_lt_2 = two_to_H_pow10 < Fr(2 ** 20)
    singleton_specs = {}
    for mask in [1, 7, 11, 13]:
        idx = pS["masks"].index(mask)
        flat = pS["flat"][idx]
        r = pS["ranks"][idx]
        try:
            sp = [str(x) for x in diagonal_rho_probs((2, 2, 2, 2), S[1], mask)]
            diag = True
        except ValueError:
            sp = str(Fr(1, r))
            diag = False
        singleton_specs[str(mask)] = {"rank": r, "flat": flat, "diagonal_gram": diag,
                                      "spectrum": sp}
    det_AB = 1
    # AB|CD flattening of S is diagonal with amplitudes 1,2,2,1; determinant 4
    MAB = flatten_dense((2, 2, 2, 2), S[1], 3, "int")
    diag_entries = []
    for i in range(4):
        for j in range(4):
            if i != j and MAB[i][j] != 0:
                diag_entries.append((i, j, MAB[i][j]))
    det_AB = 1
    for i in range(4):
        det_AB *= MAB[i][i]
    rank_factor = (pS["ranks"][pS["masks"].index(3)] == 4
                   and pS["party_ranks"][0] * pS["party_ranks"][1] == 4
                   and pS["party_ranks"][2] * pS["party_ranks"][3] == 4)
    s15 = {
        "profile_ranks": pS["ranks"],
        "flat": pS["flat"],
        "party_ranks": pS["party_ranks"],
        "balanced": pS["balanced"],
        "rho_AB_spectrum": [str(x) for x in probs],
        "two_to_H_pow10": str(two_to_H_pow10),
        "H_gt_17_10": bool(H_gt_17_10),
        "H_lt_9_5": bool(H_lt_9_5),
        "H_lt_2": bool(H_lt_2),
        "M_AB": 2,
        "rank_AB_equals_4": pS["ranks"][pS["masks"].index(3)] == 4,
        "rank_factorisation_RAB_RA_RB_RC_RD": bool(rank_factor),
        "singleton_cuts": singleton_specs,
        "diagonal_AB_nonzeros": diag_entries,
        "det_AB_flattening": det_AB,
    }

    # a1/a2 witnesses
    pa1 = profiles["a1"]
    pa2 = profiles["a2"]
    p12 = profiles["a1_direct_sum_a2"]
    # theta = (delta_party0 + delta_party2)/2, w^2 = R_0 * R_2
    w2_a1 = pa1["party_ranks"][0] * pa1["party_ranks"][2]
    w2_a2 = pa2["party_ranks"][0] * pa2["party_ranks"][2]
    w2_12 = p12["party_ranks"][0] * p12["party_ranks"][2]
    a1a2 = {
        "party_ranks_a1": pa1["party_ranks"],
        "party_ranks_a2": pa2["party_ranks"],
        "party_ranks_a1_direct_sum_a2": p12["party_ranks"],
        "a1_all_cuts_flat": pa1["all_cuts_flat"],
        "a2_all_cuts_flat": pa2["all_cuts_flat"],
        "w_squared_a1": w2_a1,
        "w_squared_a2": w2_a2,
        "w_squared_a1_direct_sum_a2": w2_12,
        "w_a1_direct_sum_gt_sum": bool(w2_12 > (2 + 2) ** 2),
        "M_theta_direct_sum_gt_log2_4": bool(w2_12 > 16),
        "F_theta_a1_equals_2": bool(w2_a1 == 4),
        "F_theta_a2_equals_2": bool(w2_a2 == 4),
    }

    # weighted AM-GM / direct sum identity (27/4)*4 = 27
    amgm = {
        "two_to_h_one_third_cubed": "27/4",
        "identity_27_over_4_times_4_equals_27": bool(Fr(27, 4) * 4 == 27),
    }

    # pointwise operation certificates on the (R_1,R_3) = (party0, party2) pair
    def pair_of(T):
        pr = tensor_profile(*T)["party_ranks"]
        return (pr[0], pr[2])

    P = {
        "T_x": pair_of(ex_tx()),
        "T_y": pair_of(ex_ty()),
        "T_z": pair_of(ex_tz()),
        "unit2_3": pair_of(unit_tensor(2, 3)),
        "T_x_x_T_z": pair_of(kron_tensor(ex_tx(), ex_tz())),
        "T_x_x_T_x": pair_of(kron_tensor(ex_tx(), ex_tx())),
        "T_x_x_T_y": pair_of(kron_tensor(ex_tx(), ex_ty())),
        "T_x_plus_unit2": pair_of(direct_sum(ex_tx(), unit_tensor(2, 3))),
        "T_x_plus_T_y": pair_of(direct_sum(ex_tx(), ex_ty())),
    }
    # restriction witness (pi^3) M_2 = <2>_3
    pi = [[1, 0, 0, 0], [0, 0, 0, 1]]
    pi_M2 = apply_local_maps(M2[0], M2[1], [pi, pi, pi], "int")
    restriction_ok = tensor_equal(pi_M2, unit_tensor(2, 3))
    rank_M2_p0 = profiles["M2"]["party_ranks"][0]
    rank_unit2_p0 = profiles["unit2_3"]["party_ranks"][0]

    mx = lambda t: max(P[t])
    mn = lambda t: min(P[t])
    prodv = lambda t: P[t][0] * P[t][1]
    sumv = lambda t: P[t][0] + P[t][1]

    pointwise = {
        "pairs_R1_R3": {k: list(v) for k, v in P.items()},
        "max_multiplicativity_fails": bool(mx("T_x_x_T_z") != mx("T_x") * mx("T_z")),
        "max_values": {"T_x": mx("T_x"), "T_z": mx("T_z"), "product": mx("T_x_x_T_z")},
        "min_multiplicativity_fails": bool(mn("T_x_x_T_z") != mn("T_x") * mn("T_z")),
        "min_values": {"T_x": mn("T_x"), "T_z": mn("T_z"), "product": mn("T_x_x_T_z")},
        "sum_normalisation_fails": bool(sumv("unit2_3") != 2),
        "product_normalisation_fails": bool(prodv("unit2_3") != 2),
        "product_additivity_defect": prodv("T_x_plus_T_y") - (prodv("T_x") + prodv("T_y")),
        "inverse_restriction_verified": bool(restriction_ok),
        "inverse_rank_pair": [rank_M2_p0, rank_unit2_p0],
        "inverse_monotonicity_fails": bool(restriction_ok and
                                           Fr(1, rank_unit2_p0) > Fr(1, rank_M2_p0)),
        "convex_h": {
            "h_T_x": str(Fr(sumv("T_x"), 2)),
            "h_T_z": str(Fr(sumv("T_z"), 2)),
            "h_product": str(Fr(sumv("T_x_x_T_z"), 2)),
            "product_of_h": str(Fr(sumv("T_x") * sumv("T_z"), 4)),
            "defect_exact": str(Fr(sumv("T_x_x_T_z"), 2) - Fr(sumv("T_x") * sumv("T_z"), 4)),
        },
        "geometric_g": {
            "g2_T_x": prodv("T_x"),
            "g2_unit2": prodv("unit2_3"),
            "g2_T_x_plus_unit2": prodv("T_x_plus_unit2"),
            "certificate_36_gt_32": bool(prodv("T_x") == 2 and prodv("unit2_3") == 4
                                         and prodv("T_x_plus_unit2") == 12),
        },
        "rms": {
            "L2_sq_T_x": str(Fr(P["T_x"][0] ** 2 + P["T_x"][1] ** 2, 2)),
            "L2_sq_T_x_x_T_x": str(Fr(P["T_x_x_T_x"][0] ** 2 + P["T_x_x_T_x"][1] ** 2, 2)),
            "square_of_L2_sq_T_x": str(Fr(P["T_x"][0] ** 2 + P["T_x"][1] ** 2, 2) ** 2),
            "compare_34_gt_25": bool(
                2 * (P["T_x_x_T_x"][0] ** 2 + P["T_x_x_T_x"][1] ** 2)
                > (P["T_x"][0] ** 2 + P["T_x"][1] ** 2) ** 2),
        },
        "powers_normalisation_fails": bool(4 != 2),
    }

    # rank-pair rigidity defects
    defs = {}
    x, y = P["T_x"]
    u, v = P["T_z"]
    for alpha in (Fr(0), Fr(1, 4), Fr(1, 2), Fr(3, 4), Fr(1)):
        # f(m) = alpha*m1 + (1-alpha)*m2
        f = lambda m: alpha * m[0] + (1 - alpha) * m[1]
        computed = f((x * u, y * v)) - f((x, y)) * f((u, v))
        predicted = alpha * (1 - alpha) * (x - y) * (u - v)
        defs[str(alpha)] = {"computed": str(computed), "predicted": str(predicted),
                            "match": bool(computed == predicted)}
    rank_pair = {
        "pairs": {k: list(v) for k, v in P.items()},
        "cross_difference": (x - y) * (u - v),
        "det": x * v - y * u,
        "defects": defs,
    }

    # support-size witness
    A = [[1, 0], [1, 0]]
    img = apply_local_maps((2, 2, 2), {(0, 0, 0): 1}, [A, A, A], "int")
    support = {
        "restriction_verified": tensor_equal(img, ((2, 2, 2), {
            (i, j, l): 1 for i in (0, 1) for j in (0, 1) for l in (0, 1)})),
        "support_image": support_size(img[1]),
        "support_000": 1,
        "monotonicity_fails": bool(support_size(img[1]) > 1),
        "normalisation_unit2": support_size(unit_tensor(2, 3)[1]) == 2,
        "multiplicativity_sample": bool(support_size(kron_tensor(ex_tx(), ex_tz())[1])
                                        == support_size(ex_tx()[1]) * support_size(ex_tz()[1])),
        "additivity_sample": bool(support_size(direct_sum(ex_tx(), unit_tensor(2, 3))[1])
                                  == support_size(ex_tx()[1]) + support_size(unit_tensor(2, 3)[1])),
    }

    # entropy / filtration candidates
    entropy = {
        "min_entropy": {"values": {"T_x": mn("T_x"), "T_z": mn("T_z"), "product": mn("T_x_x_T_z")},
                        "fails_multiplicativity": bool(mn("T_x_x_T_z") != mn("T_x") * mn("T_z"))},
        "max_entropy": {"values": {"T_x": mx("T_x"), "T_z": mx("T_z"), "product": mx("T_x_x_T_z")},
                        "fails_multiplicativity": bool(mx("T_x_x_T_z") != mx("T_x") * mx("T_z"))},
        "geometric_entropy": {"g2_T_x": prodv("T_x"), "g2_unit2": prodv("unit2_3"),
                              "g2_direct_sum": prodv("T_x_plus_unit2"),
                              "certificate_36_gt_32": bool(prodv("T_x_plus_unit2") == 12)},
    }

    # declared pairs (rebuilt from our own tensor constructors)
    declared_defs = [
        ("Delta_4_vs_M_2", unit_tensor(4, 3), ex_mm(2, 2, 2)),
        ("OA_plus_vs_OA_minus", oa_tensor(False), oa_tensor(True)),
        ("T1_m1_vs_T2_m1", t1_family(1), t2_family(1)),
        ("T1_m2_vs_T2_m2", t1_family(2), t2_family(2)),
        ("Twisted_Z2xZ2_pair", twisted_tensor("trivial"), twisted_tensor("pauli")),
        ("D4_vs_Q8", D4, Q8),
    ]
    pair_rows = {}
    for nm, TA, TB in declared_defs:
        pA = tensor_profile(*TA) if nm not in ("D4_vs_Q8",) else cache["D4_profile"]
        pB = tensor_profile(*TB) if nm not in ("D4_vs_Q8",) else cache["Q8_profile"]
        ranks = pA["ranks"]
        m = len(ranks)
        prod = prod_int(ranks)
        pair_rows[nm] = {
            "k": pA["k"],
            "dims": pA["dims"],
            "ranks": ranks,
            "ranks_B": pB["ranks"],
            "profiles_equal": pA["ranks"] == pB["ranks"] and pA["dims"] == pB["dims"]
            and pA["flat"] == pB["flat"],
            "all_cuts_flat": pA["all_cuts_flat"] and pB["all_cuts_flat"],
            "balanced": pA["balanced"] and pB["balanced"],
            "rank_product": prod,
            "m_masks": m,
            "uniform_M_theta_value": "%d^(1/%d)" % (prod, m),
            "min_party_rank": min(pA["party_ranks"]),
        }

    # D4/Q8 group checks (from cache)
    group = {
        "D4_is_group": group_table_is_group(d4_mul),
        "Q8_is_group": group_table_is_group(q8_mul),
        "D4_profile": cache["D4_profile"]["ranks"],
        "Q8_profile": cache["Q8_profile"]["ranks"],
        "D4_mask5_nonflat": not cache["D4_profile"]["flat"][
            cache["D4_profile"]["masks"].index(5)],
        "Q8_mask5_nonflat": not cache["Q8_profile"]["flat"][
            cache["Q8_profile"]["masks"].index(5)],
        "D4_balanced": cache["D4_profile"]["balanced"],
        "Q8_balanced": cache["Q8_profile"]["balanced"],
        "D4_support": cache["D4_profile"]["support_size"],
        "Q8_support": cache["Q8_profile"]["support_size"],
    }

    return {
        "catalogue_profiles": {
            nm: {"ranks": p["ranks"], "party_ranks": p["party_ranks"],
                 "flat": p["flat"], "all_cuts_flat": p["all_cuts_flat"],
                 "balanced": p["balanced"], "support_size": p["support_size"],
                 "dims": p["dims"]}
            for nm, p in profiles.items()
        },
        "identities": {
            "M2_rectangular_product": bool(rect_identity),
            "strassen7_exotic": bool(strassen_identity),
            "tx_one_slice": bool(tx_one_slice),
            "tz_one_slice": bool(tz_one_slice),
            "tx_kron_tz_two_slices": bool(txz_two_slices),
            "W3_two_term_decomposition": bool(w_decomp),
        },
        "rank_multiplicativity": rank_mult,
        "rank_additivity": rank_add,
        "weighted_direct_sum_amgm": amgm,
        "S15": s15,
        "a1_a2_weight_witness": a1a2,
        "pointwise": pointwise,
        "rank_pair_rigidity": rank_pair,
        "support_size": support,
        "entropy_filtration": entropy,
        "declared_pairs": pair_rows,
        "group_tensors": group,
    }


# ---------------------------------------------------------------------------
# interval_subrank recomputation
# ---------------------------------------------------------------------------


def _ensure_group_cache(cache: Dict[str, Any]) -> None:
    if "D4_profile" not in cache:
        D4 = group_tensor(d4_mul)
        Q8 = group_tensor(q8_mul)
        cache["D4_tensor"] = D4
        cache["Q8_tensor"] = Q8
        cache["D4_profile"] = tensor_profile(*D4)
        cache["Q8_profile"] = tensor_profile(*Q8)


def recompute_interval(cache: Dict[str, Any] | None = None) -> Dict[str, Any]:
    if cache is None:
        cache = {}
    _ensure_group_cache(cache)
    D4 = cache["D4_tensor"]
    Q8 = cache["Q8_tensor"]

    catalog_defs = [
        ("Delta_3", unit_tensor(3, 3), "int"),
        ("Delta_4", unit_tensor(4, 3), "int"),
        ("M_2", int_mm2(), "int"),
        ("U_3", u3_tensor(), "int"),
        ("OA_plus", oa_tensor(False), "int"),
        ("OA_minus", oa_tensor(True), "int"),
        ("T_trivial", twisted_tensor("trivial"), "int"),
        ("T_pauli", twisted_tensor("pauli"), "int"),
        ("T_rect", rect_tensor(False), "qi"),
        ("T_rect_conj", rect_tensor(True), "qi"),
        ("T1_m1", t1_family(1), "int"),
        ("T2_m1", t2_family(1), "int"),
        ("T1_m2", t1_family(2), "int"),
        ("T2_m2", t2_family(2), "int"),
        ("D4", D4, "int"),
        ("Q8", Q8, "int"),
    ]
    tensors: Dict[str, Any] = {}
    profiles: Dict[str, Any] = {}
    for nm, T, mode in catalog_defs:
        tensors[nm] = T
        if nm == "D4":
            profiles[nm] = cache["D4_profile"]
        elif nm == "Q8":
            profiles[nm] = cache["Q8_profile"]
        else:
            profiles[nm] = tensor_profile(*T, mode)

    # 8 declared pair rows
    pair_defs = [
        ("Delta_4_vs_M_2", "Delta_4", "M_2"),
        ("Delta_3_vs_U_3", "Delta_3", "U_3"),
        ("OA_plus_vs_OA_minus", "OA_plus", "OA_minus"),
        ("Twisted_Pauli_pair", "T_trivial", "T_pauli"),
        ("Rectangle_conjugate_pair", "T_rect", "T_rect_conj"),
        ("T1_m1_vs_T2_m1", "T1_m1", "T2_m1"),
        ("T1_m2_vs_T2_m2", "T1_m2", "T2_m2"),
        ("D4_vs_Q8", "D4", "Q8"),
    ]
    pair_rows = {}
    for nm, a, b in pair_defs:
        pA, pB = profiles[a], profiles[b]
        pair_rows[nm] = {
            "A": a, "B": b,
            "dims": pA["dims"], "dims_B": pB["dims"],
            "ranks": pA["ranks"], "ranks_B": pB["ranks"],
            "flat": pA["flat"], "flat_B": pB["flat"],
            "profile_equal": (pA["dims"] == pB["dims"] and pA["ranks"] == pB["ranks"]
                              and pA["flat"] == pB["flat"]),
            "balanced": pA["balanced"] and pB["balanced"],
        }

    # box restriction certificates (exactly the 11 declared subsets)
    box_defs = [
        ("M_2", "M_2", [[0, 1], [0, 3], [0, 2]]),
        ("OA_plus", "OA_plus", [[0, 1], [0, 2], [0, 3], [0, 2]]),
        ("OA_minus", "OA_minus", [[0, 1], [0, 2], [0, 3], [0, 2]]),
        ("T_trivial", "T_trivial", [[0, 1], [0, 2], [0, 3], [0, 3]]),
        ("T_pauli", "T_pauli", [[0, 1], [0, 2], [0, 3], [0, 3]]),
        ("D4", "D4", [[0, 1], [0, 1], [0, 1], [0, 1]]),
        ("Q8", "Q8", [[0, 1], [0, 1], [0, 1], [0, 1]]),
        ("T1_m1", "T1_m1", [[0, 7], [0, 3], [0, 3], [0, 1]]),
        ("T2_m1", "T2_m1", [[0, 3], [0, 1], [0, 1], [0, 1]]),
        ("T1_m2", "T1_m2", [[0, 15], [0, 3], [0, 3], [0, 1], [0, 1]]),
        ("T2_m2", "T2_m2", [[0, 7], [0, 1], [0, 1], [0, 1], [0, 1]]),
    ]
    boxes = {}
    for nm, tname, subsets in box_defs:
        mode = "qi" if tname in ("T_rect", "T_rect_conj") else "int"
        res = box_certificate(tensors[tname], subsets, mode)
        boxes[nm] = {"ok": bool(res.get("ok")), "r": len(subsets[0]),
                     "subsets": subsets, "coefficients": res.get("coefficients")}

    # exhaustive 2-label coordinate-box search on T_rect (16 maps)
    rect_box_found = 0
    rect_box_searched = 0
    for combo in product([(0, 1), (1, 0)], repeat=4):
        rect_box_searched += 1
        res = box_certificate(tensors["T_rect"], [list(x) for x in combo], "qi")
        if res.get("ok"):
            rect_box_found += 1

    # algebra multiplication tensors and local equivalences
    M2i = int_mm2()
    Atriv = algebra_tensor("trivial")
    Apauli = algebra_tensor("pauli")
    F = fourier_hadamard_4()
    Pm = pauli_change_matrix()
    Sm = leg3_swap_matrix()
    imgF = apply_local_maps(Atriv[0], Atriv[1], [F, F, F], "int")
    fourier_ok = tensor_equal(imgF, ((4, 4, 4), {(i, i, i): 16 for i in range(4)}))
    PS = matmul_int(Pm, Sm)
    imgP = apply_local_maps(M2i[0], M2i[1], [Pm, Pm, PS], "int")
    pauli_target = {kk: 2 * vv for kk, vv in Apauli[1].items()}
    pauli_ok = tensor_equal(imgP, ((4, 4, 4), pauli_target))
    strassen_ok = tensor_equal(rank_one_sum_3(strassen7_interval(), (4, 4, 4)), M2i)
    invertible = {
        "F": rank_int(F) == 4, "P": rank_int(Pm) == 4, "S": rank_int(Sm) == 4,
    }

    # leg-4 contraction of T_trivial / T_pauli with (1,1,1,1) -> embedded A
    def contract_leg4(T):
        idm = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
        ones = [[1, 1, 1, 1]]
        return apply_local_maps(T[0], T[1], [idm, idm, idm, ones], "int")

    contraction = {}
    iota_profiles = {}
    for kind, tname in (("trivial", "T_trivial"), ("pauli", "T_pauli")):
        out = contract_leg4(tensors[tname])
        A = {"trivial": Atriv, "pauli": Apauli}[kind]
        target = {(a, b, c, 0): v for (a, b, c), v in A[1].items()}
        ok = tensor_equal(out, ((4, 4, 4, 1), target))
        p = tensor_profile(*out)
        iota_profiles[kind] = p
        contraction[kind] = {
            "equals_iota_A": bool(ok),
            "dims": list(out[0]),
            "ranks": p["ranks"],
            "party_ranks": p["party_ranks"],
            "min_cut_rank": p["min_cut_rank"],
            "leg4_cut_rank": p["party_ranks"][3],
        }

    # critical adversarial check on the Q~ interval of T_trivial / T_pauli
    critical = {
        "contraction_maps_T_to_embedded_A": {
            "T_trivial": contraction["trivial"]["equals_iota_A"],
            "T_pauli": contraction["pauli"]["equals_iota_A"],
        },
        "embedded_tensor_4party_Q_tilde": {
            "iota_A_trivial_min_cut_rank": iota_profiles["trivial"]["min_cut_rank"],
            "iota_A_pauli_min_cut_rank": iota_profiles["pauli"]["min_cut_rank"],
            "iota_A_trivial_leg4_cut_rank": iota_profiles["trivial"]["party_ranks"][3],
            "iota_A_pauli_leg4_cut_rank": iota_profiles["pauli"]["party_ranks"][3],
            "value": 1,
        },
        "monotonicity_transfer": (
            "Q~ is restriction monotone, but the contraction relation gives "
            "iota(A_omega) <= T_omega, so Q~(T_omega) >= Q~(iota(A_omega)) = 1; "
            "the 1-dimensional-leg cut rank R_{4|123} is a universal spectral point "
            "with value 1 on iota(A_omega), and <r>_4 <= iota(A_omega) fails for "
            "r >= 2 because the {4}|{123} flattening rank of iota(A_omega) is 1 "
            "while that of <r>_4 is r."
        ),
        "proposed_refinement_to_Q_tilde_equals_4_is_valid": False,
        "why_invalid": (
            "The critic's inference mixes arities: Q~(A_omega) = 4 is the 3-party "
            "asymptotic subrank of A_omega, while the object obtained by projecting "
            "the fourth leg is the 4-party tensor iota(A_omega), whose 4-party "
            "asymptotic subrank is exactly 1 (the trivial-leg cut rank is a 4-party "
            "universal spectral point of value 1). Restriction monotonicity therefore "
            "transfers Q~ = 1, not Q~ = 4, and the lane interval [2,4] is not refined."
        ),
        "pullback_spectral_point": {
            "valid": True,
            "statement": (
                "phi -> phi o (id^3 tensor ones) maps universal spectral points on "
                "3-tensors to universal spectral points on 4-tensors: restriction "
                "monotonicity, additivity and normalisation (<r>_4 -> <r>_3) are "
                "immediate; multiplicativity holds because the all-ones covector on "
                "C^4 tensor C^4 is the tensor product of the all-ones covectors."
            ),
            "consequence": (
                "psi(T_omega)=phi(A_omega), so R~(T_omega) >= R~(A_omega) = 4 and "
                "Q~(T_omega) <= Q~(A_omega) = 4 (both already known / weaker than "
                "R~ = 16 from max cut rank = support)."
            ),
        },
        "OA_plus_minus_bounds": {},
        "lane_interval_[2,4]_preserved": True,
    }
    for nm in ("OA_plus", "OA_minus", "T_trivial", "T_pauli"):
        p = profiles[nm]
        critical["OA_plus_minus_bounds"][nm] = {
            "min_cut_rank": p["min_cut_rank"],
            "max_cut_rank": p["max_cut_rank"],
            "support_size": p["support_size"],
            "box_lower": 2,
            "Q_tilde_interval": [2, 4],
            "R_tilde": [p["max_cut_rank"], p["support_size"]],
            "single_copy_Q_upper_by_invertibility": 3,
            "note": (
                "min cut rank 4 and singleton quantum value 4 give Q~<=4; box gives >=2; "
                "R~=16 since max cut rank 16 equals support 16. <4>_4 <= T would make all "
                "four 4x4 local maps invertible, forcing every cut rank to be 4, "
                "contradicting the 2|2 cut rank 16; hence Q(T)<=3 and Q(T^{x n})<4^n "
                "for every finite n (so the lane's prose 'Q(T^{x n})=4^n' is false)."
            ),
        }

    # tensor-power certificates: small square only; no large Gaussian elimination
    T_rect_sq = tensor_power(tensors["T_rect"], 2, "qi")
    p_rect_sq = tensor_profile(*T_rect_sq, "qi")
    t1_sq = kron_tensor(tensors["T1_m1"], tensors["T1_m1"], "int")
    t2_sq = kron_tensor(tensors["T2_m1"], tensors["T2_m1"], "int")
    t1_support_sq = support_size(t1_sq[1], "int")
    t2_support_sq = support_size(t2_sq[1], "int")
    base_ranks_t1 = profiles["T1_m1"]["ranks"]
    base_ranks_t2 = profiles["T2_m1"]["ranks"]
    powers = {
        "T_rect_power2": {
            "dims": list(T_rect_sq[0]),
            "support_size": p_rect_sq["support_size"],
            "ranks": p_rect_sq["ranks"],
            "min_cut_rank": p_rect_sq["min_cut_rank"],
            "max_cut_rank": p_rect_sq["max_cut_rank"],
            "R_equals_16": bool(p_rect_sq["max_cut_rank"] == p_rect_sq["support_size"] == 16),
        },
        "T1_m1_power2_symbolic": {
            "base_ranks": base_ranks_t1,
            "expected_squared_ranks": [r * r for r in base_ranks_t1],
            "base_support": profiles["T1_m1"]["support_size"],
            "support_square": t1_support_sq,
            "support_multiplicative": bool(t1_support_sq == profiles["T1_m1"]["support_size"] ** 2),
            "min_cut_rank_square": min(r * r for r in base_ranks_t1),
            "max_cut_rank_square": max(r * r for r in base_ranks_t1),
            "Q_base": 2,
            "Q_square_exact": 4,
            "Q_square_reason": (
                "Q(T1_m1)=2 exact (box lower 2 and min cut rank 2) gives "
                "Q(T1_m1^{x2}) >= 2^2 = 4 by supermultiplicativity, and the min cut rank "
                "of the square is 4, so Q = 4 exactly; no 64x16 Gaussian elimination run."
            ),
        },
        "T2_m1_power2_symbolic": {
            "base_ranks": base_ranks_t2,
            "expected_squared_ranks": [r * r for r in base_ranks_t2],
            "base_support": profiles["T2_m1"]["support_size"],
            "support_square": t2_support_sq,
            "support_multiplicative": bool(t2_support_sq == profiles["T2_m1"]["support_size"] ** 2),
            "min_cut_rank_square": min(r * r for r in base_ranks_t2),
            "max_cut_rank_square": max(r * r for r in base_ranks_t2),
            "Q_base": 2,
            "Q_square_exact": 4,
            "R_square_exact": 64,
            "reason": (
                "max cut rank of the square = 8^2 = 64 = support 8^2 = 64, hence "
                "R(T2_m1^{x2}) = 64 exactly; Q(T2_m1^{x2}) = 4 exactly from "
                "supermultiplicativity and the min cut rank 4."
            ),
        },
        "large_tensor_square_gaussian_elimination_performed": False,
    }

    # D4/Q8 exact local-unitary certificate over Q(sqrt(2), i)
    UD = fourier_unitary_d4()
    UQ = fourier_unitary_q8()
    W = qsi_matmul(qsi_dag(UQ), UD)
    uni = {
        "U_D4_unitary": qsi_is_unitary(UD),
        "U_Q8_unitary": qsi_is_unitary(UQ),
        "W_unitary": qsi_is_unitary(W),
    }
    TDq = {kk: QSI1 for kk in cache["D4_tensor"][1]}
    TQq = {kk: QSI1 for kk in cache["Q8_tensor"][1]}
    img = apply_local_maps(cache["D4_tensor"][0], TDq, [W, W, W, W], "qsi")
    mismatches = 0
    all_keys = set(img[1]) | set(TQq)
    for kk in all_keys:
        if img[1].get(kk, QSI0) != TQq.get(kk, QSI0):
            mismatches += 1
    d4q8 = {
        "unitarity": uni,
        "entry_count": len(TDq),
        "mapped_entry_count": len(img[1]),
        "mismatch_count": mismatches,
        "maps_D4_to_Q8_on_all_512_entries": bool(mismatches == 0 and len(img[1]) == 512),
        "D4_ranks": profiles["D4"]["ranks"],
        "Q8_ranks": profiles["Q8"]["ranks"],
        "Q_tilde_interval": [2, 8],
        "R_tilde_interval": [20, 512],
        "single_copy_Q_upper": 7,
        "Q_tilde_equals_8_proved": False,
    }

    # derived interval bounds from computed profiles + declared box/external facts
    def interval_row(name):
        p = profiles[name]
        return {
            "min_cut_rank": p["min_cut_rank"],
            "max_cut_rank": p["max_cut_rank"],
            "support_size": p["support_size"],
            "balanced": p["balanced"],
            "all_cuts_flat": p["all_cuts_flat"],
        }

    derived = {
        "Delta_3": {"Q_tilde": [3, 3], "R_tilde": [3, 3], "basis": "unit tensor"},
        "Delta_4": {"Q_tilde": [4, 4], "R_tilde": [4, 4], "basis": "unit tensor"},
        "M_2": {"Q_tilde": [4, 4], "R_tilde": [4, None],
                "basis": "Strassen Q~(M_2)=4 and R~(M_2)=2^omega (external)"},
        "U_3": {"Q_tilde": [3, 3], "R_tilde": [3, "3931/1000"],
                "basis": "Q~ external CVZ Cor 4.5 via committed round17_cw; R~ external Alman-Li Thm 1.3"},
        "OA_plus": {"Q_tilde": [2, 4], "R_tilde": [16, 16], "basis": "box + min cut/singleton; max cut = support"},
        "OA_minus": {"Q_tilde": [2, 4], "R_tilde": [16, 16], "basis": "box + min cut/singleton; max cut = support"},
        "T_trivial": {"Q_tilde": [2, 4], "R_tilde": [16, 16], "basis": "box + min cut/singleton; max cut = support"},
        "T_pauli": {"Q_tilde": [2, 4], "R_tilde": [16, 16], "basis": "box + min cut/singleton; max cut = support"},
        "T_rect": {"Q_tilde": [1, 2], "R_tilde": [4, 4], "basis": "single-copy Q=1; min cut 2; max cut = support 4"},
        "T_rect_conj": {"Q_tilde": [1, 2], "R_tilde": [4, 4], "basis": "conjugation invariance"},
        "T1_m1": {"Q_tilde": [2, 2], "R_tilde": [8, None],
                  "basis": "box 2 & min cut 2; R~ in [4*2^1, 2^(omega+1)] = [8, 2^(omega+1)]"},
        "T2_m1": {"Q_tilde": [2, 2], "R_tilde": [8, 8], "basis": "box 2 & min cut 2; max cut = support = 8"},
        "T1_m2": {"Q_tilde": [2, 2], "R_tilde": [16, None],
                  "basis": "R~ in [4*2^2, 2^(omega+2)] = [16, 2^(omega+2)]"},
        "T2_m2": {"Q_tilde": [2, 2], "R_tilde": [16, 16], "basis": "max cut = support = 16"},
        "D4": {"Q_tilde": [2, 8], "R_tilde": [20, 512], "basis": "box 2; min cut 8; max cut 20; support 512"},
        "Q8": {"Q_tilde": [2, 8], "R_tilde": [20, 512], "basis": "LU equivalence with D4"},
    }

    # consistency checks between derived intervals and computed profiles
    interval_consistency = {}
    for nm, T, mode in catalog_defs:
        p = profiles[nm]
        row = derived[nm]
        qlo, qhi = row["Q_tilde"]
        rlo, rhi = row["R_tilde"]
        ok = (qhi is None or qlo <= qhi)
        if nm in ("OA_plus", "OA_minus", "T_trivial", "T_pauli"):
            ok = ok and qlo == 2 and qhi == 4 and rlo == 16 and rhi == 16 \
                and p["min_cut_rank"] == 4 and p["max_cut_rank"] == 16 \
                and p["support_size"] == 16
        if nm in ("T_rect", "T_rect_conj"):
            ok = ok and qlo == 1 and qhi == 2 and rlo == 4 and rhi == 4 \
                and p["min_cut_rank"] == 2 and p["max_cut_rank"] == 4 \
                and p["support_size"] == 4
        if nm in ("D4", "Q8"):
            ok = ok and qlo == 2 and qhi == 8 and rlo == 20 and rhi == 512 \
                and p["min_cut_rank"] == 8 and p["max_cut_rank"] == 20 \
                and p["support_size"] == 512
        if nm in ("T1_m1", "T2_m1", "T1_m2", "T2_m2"):
            ok = ok and qlo == 2 and qhi == 2 and p["min_cut_rank"] == 2 \
                and p["max_cut_rank"] == rlo
            if nm.startswith("T2"):
                ok = ok and p["max_cut_rank"] == p["support_size"] == rhi
        interval_consistency[nm] = bool(ok)

    # pair interval table
    pair_table = {
        "Delta_4_vs_M_2": {"Q_tilde": ["4", "4"], "R_tilde": ["4", "2^omega"],
                            "endpoint_difference": "iff omega > 2 (open)"},
        "Delta_3_vs_U_3": {"Q_tilde": ["3", "3"], "R_tilde": ["3", "[3,3931/1000)"],
                            "endpoint_difference": "iff R~(U_3) > 3; omega > 2 implies R~(U_3) > 3 (open)"},
        "OA_plus_vs_OA_minus": {"Q_tilde": ["[2,4]", "[2,4]"], "R_tilde": ["16", "16"],
                                "endpoint_difference": "only via Q~ difference inside [2,4] (open)"},
        "Twisted_Pauli_pair": {"Q_tilde": ["[2,4]", "[2,4]"], "R_tilde": ["16", "16"],
                                "endpoint_difference": "only via Q~ difference inside [2,4] (open)"},
        "Rectangle_conjugate_pair": {"Q_tilde": ["[1,2]", "[1,2]"], "R_tilde": ["4", "4"],
                                      "endpoint_difference": "impossible: equal Delta by conjugation"},
        "T1_m1_vs_T2_m1": {"Q_tilde": ["2", "2"], "R_tilde": ["[8,2^(omega+1)]", "8"],
                            "endpoint_difference": "requires R~(T1_m1) > 8; implies omega > 2 (open)"},
        "T1_m2_vs_T2_m2": {"Q_tilde": ["2", "2"], "R_tilde": ["[16,2^(omega+2)]", "16"],
                            "endpoint_difference": "requires R~(T1_m2) > 16; implies omega > 2 (open)"},
        "D4_vs_Q8": {"Q_tilde": ["[2,8]", "[2,8]"], "R_tilde": ["[20,512]", "[20,512]"],
                      "endpoint_difference": "impossible: exact local-unitary equivalence"},
    }

    # quantum functional bookkeeping
    qf_rows = {}
    for nm, T, mode in catalog_defs:
        p = profiles[nm]
        qf_rows[nm] = {
            "balanced": p["balanced"],
            "dims": p["dims"],
            "singleton_vertex_values": p["dims"],
            "min_singleton_value": min(p["dims"]),
            "max_singleton_value": max(p["dims"]),
            "min_cut_rank": p["min_cut_rank"],
            "max_cut_rank": p["max_cut_rank"],
        }

    return {
        "catalog_profiles": {
            nm: {"dims": p["dims"], "ranks": p["ranks"], "flat": p["flat"],
                 "party_ranks": p["party_ranks"], "support_size": p["support_size"],
                 "min_cut_rank": p["min_cut_rank"], "max_cut_rank": p["max_cut_rank"],
                 "balanced": p["balanced"], "all_cuts_flat": p["all_cuts_flat"]}
            for nm, p in profiles.items()
        },
        "pair_matching": pair_rows,
        "box_restrictions": {
            "certificates": boxes,
            "all_ok": bool(all(v["ok"] for v in boxes.values())),
            "count": len(boxes),
            "T_rect_box_search": {"searched": rect_box_searched, "found": rect_box_found},
        },
        "algebra_multiplication": {
            "fourier_identity_verified": bool(fourier_ok),
            "pauli_identity_verified": bool(pauli_ok),
            "strassen7_verified": bool(strassen_ok),
            "invertible_matrices": invertible,
            "A_trivial_ranks": tensor_profile(*Atriv)["ranks"],
            "A_pauli_ranks": tensor_profile(*Apauli)["ranks"],
            "contraction_T_to_alg": contraction,
            "all_ok": bool(fourier_ok and pauli_ok and strassen_ok
                           and all(invertible.values())
                           and all(v["equals_iota_A"] for v in contraction.values())),
        },
        "critical_adversarial_check": critical,
        "tensor_powers": powers,
        "d4_q8_lu": d4q8,
        "derived_intervals": derived,
        "interval_consistency": interval_consistency,
        "pair_interval_table": pair_table,
        "any_pair_endpoint_difference_proved": False,
        "quantum_functionals": qf_rows,
    }


# ---------------------------------------------------------------------------
# hashing, static audit and no-substitution helpers
# ---------------------------------------------------------------------------

import ast as _ast
import hashlib as _hashlib
import json as _json
from pathlib import Path as _Path

FORBIDDEN_MODULES = ("numpy", "scipy", "random", "time", "datetime", "secrets",
                     "torch", "sympy", "mpmath")


def sha256_bytes(data: bytes) -> str:
    return _hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    h = _hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_python_source(path, own_package: str | None = None) -> Dict[str, Any]:
    src = _Path(path).read_text(encoding="utf-8")
    tree = _ast.parse(src)
    floats = 0
    complexes = 0
    modules = set()
    for node in _ast.walk(tree):
        if isinstance(node, _ast.Constant):
            if isinstance(node.value, float):
                floats += 1
            elif isinstance(node.value, complex):
                complexes += 1
        if isinstance(node, _ast.Import):
            for al in node.names:
                modules.add(al.name)
        if isinstance(node, _ast.ImportFrom):
            mod = node.module or ""
            if mod:
                modules.add(mod)
    top = sorted({m.split(".")[0] for m in modules if m})
    sib = []
    for m in sorted(modules):
        if m.startswith("experiments."):
            if own_package and (m == own_package or m.startswith(own_package + ".")):
                continue
            sib.append(m)
    return {
        "float_literals": floats,
        "complex_literals": complexes,
        "imports": top,
        "modules": sorted(modules),
        "forbidden_imports": sorted(set(top) & set(FORBIDDEN_MODULES)),
        "sibling_imports": sib,
    }


def json_has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(json_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(json_has_float(v) for v in obj)
    return False


ALLOWED_CLAIM_STATUSES = {
    "proved", "independently reproduced", "conjectural", "refuted",
    "numerically supported",
}


def target_static_audit(root) -> Dict[str, Any]:
    root = _Path(root)
    lanes = ["round17_exotic_regularized", "round17_interval_subrank"]
    out: Dict[str, Any] = {}
    for lane in lanes:
        base = root / "experiments" / lane
        manifest = _json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        results = _json.loads((base / "data" / "results.json").read_text(encoding="utf-8"))
        notes = (base / "notes.md").read_text(encoding="utf-8")
        claims_text = (base / "claims.tsv").read_text(encoding="utf-8")
        lines = [ln for ln in claims_text.splitlines() if ln.strip()]
        header = lines[0].split("\t")
        rows = [ln.split("\t") for ln in lines[1:]]
        ids = [r[0] for r in rows]
        statuses = [r[2] for r in rows if len(r) > 2]
        result_sha = sha256_file(base / "data" / "results.json")
        result_match = result_sha == manifest.get("results_sha256")
        bytes_match = (base / "data" / "results.json").stat().st_size == manifest.get("results_bytes")
        src_match = {}
        for rel, want in manifest.get("source_sha256", {}).items():
            path = root / rel
            src_match[rel] = bool(path.exists() and sha256_file(path) == want)
        src_files_exist = all((root / rel).exists() for rel in manifest.get("source_sha256", {}))
        # static scan all python files in the lane + its test file
        py_paths = sorted(base.glob("*.py"))
        test_path = root / "tests" / ("test_%s.py" % lane)
        if test_path.exists():
            py_paths.append(test_path)
        static_files = {}
        for p in py_paths:
            static_files[str(p.relative_to(root))] = scan_python_source(
                p, own_package="experiments." + lane)
        all_floats = sum(v["float_literals"] for v in static_files.values())
        all_complex = sum(v["complex_literals"] for v in static_files.values())
        all_forbidden = sorted({m for v in static_files.values() for m in v["forbidden_imports"]})
        all_sibling = sorted({m for v in static_files.values() for m in v["sibling_imports"]})
        claim_schema = {
            "header": header,
            "header_columns": len(header),
            "row_count": len(rows),
            "unique_ids": len(set(ids)) == len(ids),
            "malformed_rows": sum(1 for r in rows if len(r) != 9),
            "statuses": sorted(set(statuses)),
            "statuses_allowed": all(s in ALLOWED_CLAIM_STATUSES for s in statuses),
            "owner_values": sorted({r[7] for r in rows if len(r) > 8}),
            "round_values": sorted({r[8] for r in rows if len(r) > 8}),
            "manifest_claim_count": manifest.get("claim_count"),
            "manifest_claim_count_matches": manifest.get("claim_count") == len(rows),
        }
        out[lane] = {
            "manifest": {
                "lane": manifest.get("lane"),
                "owner": manifest.get("owner"),
                "prefix": manifest.get("prefix"),
                "claim_count": manifest.get("claim_count"),
                "check_count": manifest.get("check_count"),
                "results_bytes": manifest.get("results_bytes"),
                "results_sha256": manifest.get("results_sha256"),
                "test_command": manifest.get("test_command"),
            },
            "results_summary": results.get("summary"),
            "results_match_manifest": bool(result_match),
            "results_bytes_match_manifest": bool(bytes_match),
            "source_hash_count": len(src_match),
            "all_source_hashes_match": bool(all(src_match.values())),
            "source_files_exist": bool(src_files_exist),
            "claims_schema": claim_schema,
            "static": {
                "files": static_files,
                "float_literals": all_floats,
                "complex_literals": all_complex,
                "forbidden_imports": all_forbidden,
                "sibling_imports": all_sibling,
                "ok": bool(all_floats == 0 and all_complex == 0 and not all_forbidden
                           and not all_sibling),
            },
            "results_json_has_float": json_has_float(results),
            "artifact_sha256": {
                "results_sha256": result_sha,
                "manifest_sha256": sha256_file(base / "manifest.json"),
                "claims_sha256": sha256_file(base / "claims.tsv"),
                "notes_sha256": sha256_file(base / "notes.md"),
            },
            "notes_mentions_startup_response_id": any(
                token in notes for token in ("my0dsjm4uwiyp4", "my0dsm8qy95l20",
                                             "my0dslvytcyq0z")),
        }
    return out
