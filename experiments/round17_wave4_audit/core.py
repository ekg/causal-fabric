"""Round-17 Wave-4 independent audit lane `round17_wave4_audit` (prefix R17W4AUD-).

Fresh independent recomputation, analytic-proof audit, primary-source check and
bounded novelty audit of the Round-17 Wave-4 committed lanes
``round17_fourparty_nonflat`` (18 claims) and ``round17_spectral_exotic``
(12 claims), plus the post-remediation ``round17_isospectral`` twisted
alternating-cocycle correction.

All arithmetic in this module is exact:
  * Python integers;
  * ``fractions.Fraction``;
  * Gaussian rationals Q(i) as pairs of Fractions;
  * the biquadratic field Q(sqrt(2), i) as 4-tuples of Fractions;
  * GF(2) rows as integer bit vectors.

No floating point, no randomness, no wall clock, and no sibling-lane import.
Sibling lanes are read as committed JSON/TSV data only (never imported).
Bounded finite computations certify finite statements only.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Gaussian rational arithmetic Q(i): pairs (re, im) of Fractions
# ---------------------------------------------------------------------------

GZERO = (F(0), F(0))
GONE = (F(1), F(0))


def g(a, b=0):
    return (F(a), F(b))


def gadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def gsub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def gmul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def gconj(x):
    return (x[0], -x[1])


def gis0(x):
    return x[0] == 0 and x[1] == 0


def gabs2(x):
    return x[0] * x[0] + x[1] * x[1]


def gdiv(x, y):
    d = y[0] * y[0] + y[1] * y[1]
    if d == 0:
        raise ZeroDivisionError("gaussian division by zero")
    return ((x[0] * y[0] + x[1] * y[1]) / d, (x[1] * y[0] - x[0] * y[1]) / d)


# ---------------------------------------------------------------------------
# Exact linear algebra over Q(i), Q and F_2
# ---------------------------------------------------------------------------


def rank_gauss(rows: Sequence[Sequence[Tuple[F, F]]]) -> int:
    """Exact rank over Q(i) by Gauss-Jordan elimination."""
    if not rows:
        return 0
    M = [list(r) for r in rows]
    m, n = len(M), len(M[0])
    rk = 0
    for c in range(n):
        piv = None
        for i in range(rk, m):
            if not gis0(M[i][c]):
                piv = i
                break
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        pv = M[rk][c]
        M[rk] = [gdiv(x, pv) for x in M[rk]]
        for i in range(m):
            if i != rk and not gis0(M[i][c]):
                fac = M[i][c]
                M[i] = [gsub(M[i][j], gmul(fac, M[rk][j])) for j in range(n)]
        rk += 1
        if rk == m:
            break
    return rk


def rank_frac(rows: Sequence[Sequence[F]]) -> int:
    """Exact rank over Q of a Fraction/int matrix."""
    if not rows:
        return 0
    M = [[F(x) for x in r] for r in rows]
    m, n = len(M), len(M[0])
    rk = 0
    for c in range(n):
        piv = None
        for i in range(rk, m):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        pv = M[rk][c]
        M[rk] = [x / pv for x in M[rk]]
        for i in range(m):
            if i != rk and M[i][c] != 0:
                fac = M[i][c]
                M[i] = [M[i][j] - fac * M[rk][j] for j in range(n)]
        rk += 1
        if rk == m:
            break
    return rk


def rank_f2(vecs: Sequence[Sequence[int]]) -> int:
    """Exact rank over F_2 of 0/1 rows."""
    if not vecs:
        return 0
    M = [[v & 1 for v in row] for row in vecs]
    m, n = len(M), len(M[0])
    rk = 0
    for c in range(n):
        piv = None
        for i in range(rk, m):
            if M[i][c]:
                piv = i
                break
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        for i in range(m):
            if i != rk and M[i][c]:
                M[i] = [M[i][j] ^ M[rk][j] for j in range(n)]
        rk += 1
        if rk == m:
            break
    return rk


def rank_integer(rows: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q of an integer matrix (fraction-free elimination)."""
    if not rows or not rows[0]:
        return 0
    from math import gcd
    A = [[int(x) for x in row] for row in rows]
    m, n = len(A), len(A[0])
    rk = 0
    for c in range(n):
        piv = None
        for i in range(rk, m):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            continue
        A[rk], A[piv] = A[piv], A[rk]
        pv = A[rk][c]
        for i in range(rk + 1, m):
            fac = A[i][c]
            if fac:
                A[i] = [pv * A[i][j] - fac * A[rk][j] for j in range(n)]
                g = 0
                for x in A[i]:
                    g = gcd(g, abs(x))
                if g > 1:
                    A[i] = [x // g for x in A[i]]
        rk += 1
        if rk == m:
            break
    return rk


def charpoly_gauss(M: Sequence[Sequence[Tuple[F, F]]]) -> List[Tuple[F, F]]:
    """Monic det(x I - M) over Q(i) by Faddeev-LeVerrier; descending coeffs."""
    n = len(M)
    if n == 0:
        return [GONE]
    coeffs = [GONE]
    B = [[GONE if i == j else GZERO for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        AB = [[GZERO] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = M[i][t]
                if gis0(a):
                    continue
                for j in range(n):
                    b = B[t][j]
                    if not gis0(b):
                        AB[i][j] = gadd(AB[i][j], gmul(a, b))
        tr = GZERO
        for i in range(n):
            tr = gadd(tr, AB[i][i])
        ck = gdiv((-tr[0], -tr[1]), (F(k), F(0)))
        coeffs.append(ck)
        for i in range(n):
            for j in range(n):
                B[i][j] = gadd(AB[i][j], ck if i == j else GZERO)
    return coeffs


def charpoly_frac(M: Sequence[Sequence[F]]) -> List[F]:
    """Monic det(x I - M) over Q by Faddeev-LeVerrier; descending coeffs."""
    n = len(M)
    if n == 0:
        return [F(1)]
    coeffs = [F(1)]
    B = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        AB = [[F(0)] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = M[i][t]
                if a:
                    for j in range(n):
                        b = B[t][j]
                        if b:
                            AB[i][j] += a * b
        tr = sum(AB[i][i] for i in range(n))
        ck = -tr / k
        coeffs.append(ck)
        for i in range(n):
            for j in range(n):
                B[i][j] = AB[i][j] + (ck if i == j else F(0))
    return coeffs


def fstr(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def gstr(x) -> str:
    """Canonical string of a Gaussian rational: 're' or 're+im*i'."""
    re, im = x
    if im == 0:
        return fstr(re)
    sign = "+" if im > 0 else "-"
    return "%s%s%si" % (fstr(re), sign, fstr(abs(im)))


# ---------------------------------------------------------------------------
# Independent exact bipartition profile engine
#
# For a k-party tensor given as `{(i_0,...,i_{k-1}): Gaussian rational}` and a
# labelled cut A | A^c, the reduced operator rho_A = Tr_{A^c} |T><T| / <T,T>
# has the nonzero spectrum of the Gram operator obtained from the flattening
# M (rows indexed by A, columns by A^c).  Identical rows (or columns) are
# grouped with their multiplicity: if m_j is the multiplicity of the j-th
# distinct pattern then K = Gram * diag(m) has exactly the nonzero spectrum of
# M M^dagger.  Everything is exact in Q(i).
# ---------------------------------------------------------------------------


def _canon_rows(pairs: Dict[Tuple[int, ...], Tuple[F, F]]) -> Dict[Tuple, Dict[Tuple, Tuple[F, F]]]:
    out: Dict[Tuple[int, ...], Dict[Tuple[int, ...], Tuple[F, F]]] = {}
    for key, val in pairs.items():
        if gis0(val):
            continue
        out.setdefault(key[0], {})[key[1]] = gadd(out.setdefault(key[0], {}).get(key[1], GZERO), val)
    return out


def _group(pats: Dict[Tuple, Dict[Tuple, Tuple[F, F]]]):
    sigs: Dict[tuple, int] = {}
    for _, row in pats.items():
        sig = tuple((k, row[k]) for k in sorted(row) if not gis0(row[k]))
        if sig:
            sigs[sig] = sigs.get(sig, 0) + 1
    out = []
    for sig, m in sigs.items():
        out.append((dict(sig), m))
    return out


def cut_spectrum_gauss(T: Dict[Tuple[int, ...], Tuple[F, F]], dims: Sequence[int],
                       A: Sequence[int]) -> Dict[str, object]:
    """Exact spectrum certificate of rho_A for the labelled cut A | A^c."""
    A = tuple(sorted(A))
    k = len(dims)
    Bc = tuple(i for i in range(k) if i not in A)
    dimA = 1
    for i in A:
        dimA *= dims[i]
    norm2 = F(0)
    for v in T.values():
        norm2 += gabs2(v)
    rows: Dict[Tuple[int, ...], Dict[Tuple[int, ...], Tuple[F, F]]] = {}
    for key, val in T.items():
        if gis0(val):
            continue
        r = tuple(key[i] for i in A)
        c = tuple(key[i] for i in Bc)
        rows.setdefault(r, {})[c] = gadd(rows.setdefault(r, {}).get(c, GZERO), val)
    if not rows:
        cp = [GZERO] * dimA
        cp[0] = GONE
        return {"rank": 0, "flat": True, "nonzero_eigenvalue": "0", "zeros": dimA,
                "dim_A": dimA, "charpoly_unnormalised": [gstr(x) for x in cp],
                "norm2": fstr(norm2)}
    rpats = _group(rows)
    cols: Dict[Tuple[int, ...], Dict[Tuple[int, ...], Tuple[F, F]]] = {}
    for r, row in rows.items():
        for c, v in row.items():
            if not gis0(v):
                cols.setdefault(c, {})[r] = v
    cpats = _group(cols)
    if len(cpats) < len(rpats):
        src = cpats
        side = "columns"
    else:
        src = rpats
        side = "rows"
    s = len(src)
    pats = [p for p, _ in src]
    mult = [m for _, m in src]

    G = [[GZERO] * s for _ in range(s)]
    for i in range(s):
        for j in range(i, s):
            acc = GZERO
            for x, vi in pats[i].items():
                vj = pats[j].get(x, GZERO)
                if not gis0(vj):
                    acc = gadd(acc, gmul(vi, gconj(vj)))
            G[i][j] = acc
            G[j][i] = gconj(acc)
    K = [[gmul(G[i][j], (F(mult[j]), F(0))) for j in range(s)] for i in range(s)]
    rk = rank_gauss(K)
    tr = GZERO
    for i in range(s):
        tr = gadd(tr, K[i][i])
    flat = tr[1] == 0
    if flat and rk > 0:
        c = (tr[0] / rk, F(0))
        for i in range(s):
            for j in range(s):
                acc = GZERO
                for t in range(s):
                    acc = gadd(acc, gmul(K[i][t], K[t][j]))
                if acc != gmul(K[i][j], c):
                    flat = False
                    break
            if not flat:
                break
        if flat:
            # confirm with the characteristic polynomial: x^(s-rk) (x - c)^rk
            cp = charpoly_gauss(K)
            want = [GONE]
            # (x - c)^rk
            for _ in range(rk):
                nxt = [GZERO] * (len(want) + 1)
                for idx, coeff in enumerate(want):
                    nxt[idx] = gadd(nxt[idx], coeff)
                    nxt[idx + 1] = gsub(nxt[idx + 1], gmul(coeff, c))
                want = nxt
            # times x^(s - rk): append trailing zeros for the constant terms
            want = want + [GZERO] * (s - rk) if rk > 0 else [GONE] + [GZERO] * s
            flat = cp == want
    cp_true = charpoly_gauss(K)
    # unnormalised charpoly of the (s x s) compression; pad to degree dim_A
    cp_padded = cp_true + [GZERO] * (dimA - s)
    eig = fstr(tr[0] / (rk * norm2)) if (flat and rk > 0) else None
    return {
        "rank": rk,
        "flat": bool(flat),
        "nonzero_eigenvalue": eig,
        "zeros": dimA - rk,
        "dim_A": dimA,
        "pattern_side": side,
        "pattern_count": s,
        "charpoly_unnormalised": [gstr(x) for x in cp_padded],
        "norm2": fstr(norm2),
    }


def labelled_profile_gauss(T, dims) -> Dict[str, Dict[str, object]]:
    k = len(dims)
    out = {}
    for mask in range(1, (1 << k) - 1):
        A = tuple(i for i in range(k) if (mask >> i) & 1)
        out[",".join(str(i) for i in A)] = cut_spectrum_gauss(T, dims, A)
    return out


def canonical_cuts(k: int) -> List[Tuple[int, ...]]:
    """Canonical bipartition representatives (side containing party 0)."""
    return [tuple(i for i in range(k) if (m >> i) & 1) for m in canonical_masks(k)]


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if (m & 1)]


def canonical_profile_gauss(T, dims) -> Dict[str, Dict[str, object]]:
    out = {}
    for A in canonical_cuts(len(dims)):
        out[",".join(str(i) for i in A)] = cut_spectrum_gauss(T, dims, A)
    return out


def profile_sig(profile: Dict[str, Dict[str, object]]) -> Dict[str, tuple]:
    return {
        lab: (d["rank"], d["flat"], d["nonzero_eigenvalue"], d["zeros"], d["dim_A"],
              tuple(d["charpoly_unnormalised"]))
        for lab, d in profile.items()
    }


def canonical_sig(profile: Dict[str, Dict[str, object]]) -> tuple:
    return tuple(
        (lab, d["rank"], d["flat"], d["nonzero_eigenvalue"], d["zeros"], d["dim_A"],
         tuple(d["charpoly_unnormalised"]))
        for lab, d in sorted(profile.items())
    )


# ---------------------------------------------------------------------------
# Integer-tensor profile engine (for the integer-valued exotic-lane families)
# ---------------------------------------------------------------------------


def clean_int(T: Dict[Tuple[int, ...], int]) -> Dict[Tuple[int, ...], int]:
    return {k: v for k, v in T.items() if v}


def cut_info_int(T: Dict[Tuple[int, ...], int], dims: Sequence[int], mask: int) -> Dict[str, object]:
    """Rank / flatness / eigenvalues of the mask flattening, exact integers."""
    k = len(dims)
    S = [i for i in range(k) if (mask >> i) & 1]
    C = [i for i in range(k) if not ((mask >> i) & 1)]
    dim_S = 1
    for i in S:
        dim_S *= dims[i]
    dim_C = 1
    for i in C:
        dim_C *= dims[i]
    rows: Dict[Tuple[int, ...], Dict[Tuple[int, ...], int]] = {}
    for key, val in T.items():
        if not val:
            continue
        r = tuple(key[i] for i in S)
        c = tuple(key[i] for i in C)
        rows.setdefault(r, {})[c] = rows.setdefault(r, {}).get(c, 0) + val
    if not rows:
        return {"mask": mask, "dim_S": dim_S, "dim_C": dim_C, "rank": 0, "flat": True,
                "zeros": dim_S, "max_rank": False, "nonzero_eig": None, "trace_G": 0}
    rp = _group_int(rows)
    cols: Dict[Tuple[int, ...], Dict[Tuple[int, ...], int]] = {}
    for r, row in rows.items():
        for c, v in row.items():
            if v:
                cols.setdefault(c, {})[r] = v
    cp = _group_int(cols)
    if len(cp) < len(rp):
        src = cp
    else:
        src = rp
    s = len(src)
    pats = [p for p, _ in src]
    mult = [m for _, m in src]
    G = [[0] * s for _ in range(s)]
    for i in range(s):
        for j in range(i, s):
            acc = 0
            pi = pats[i]
            pj = pats[j]
            for x, vi in pi.items():
                vj = pj.get(x, 0)
                if vj:
                    acc += vi * vj
            G[i][j] = acc
            G[j][i] = acc
    K = [[G[i][j] * mult[j] for j in range(s)] for i in range(s)]
    rk = rank_integer(K)
    tr = sum(K[i][i] for i in range(s))
    flat = True
    if rk == 0:
        flat = True
    else:
        for i in range(s):
            for j in range(s):
                acc = 0
                for t in range(s):
                    if K[i][t] and K[t][j]:
                        acc += K[i][t] * K[t][j]
                if rk * acc != tr * K[i][j]:
                    flat = False
                    break
            if not flat:
                break
        if flat and s <= 20:
            cp_frac = charpoly_frac([[F(x) for x in row] for row in K])
            c = F(tr, rk)
            want = [F(1)]
            for _ in range(rk):
                nxt = [F(0)] * (len(want) + 1)
                for idx, coeff in enumerate(want):
                    nxt[idx] += coeff
                    nxt[idx + 1] -= coeff * c
                want = nxt
            want = want + [F(0)] * (s - rk) if rk > 0 else [F(1)] + [F(0)] * s
            flat = cp_frac == want
    return {
        "mask": mask, "dim_S": dim_S, "dim_C": dim_C, "rank": rk, "flat": bool(flat),
        "zeros": dim_S - rk, "max_rank": bool(rk == min(dim_S, dim_C)),
        "nonzero_eig": ("1/%d" % rk) if (flat and rk) else None, "trace_G": tr,
    }


def _group_int(pats: Dict[Tuple, Dict[Tuple, int]]):
    sigs: Dict[tuple, int] = {}
    for _, row in pats.items():
        sig = tuple((k, row[k]) for k in sorted(row) if row[k])
        if sig:
            sigs[sig] = sigs.get(sig, 0) + 1
    return [(dict(sig), m) for sig, m in sigs.items()]


def profile_int(T: Dict[Tuple[int, ...], int], dims: Sequence[int]) -> List[Dict[str, object]]:
    return [cut_info_int(T, dims, m) for m in canonical_masks(len(dims))]


def profile_ranks_int(T, dims) -> Tuple[int, ...]:
    return tuple(c["rank"] for c in profile_int(T, dims))


def profiles_equal_int(p, q) -> bool:
    def sig(c):
        return (c["mask"], c["rank"], c["flat"], c["nonzero_eig"], c["zeros"],
                c["dim_S"], c["dim_C"])
    return [sig(c) for c in p] == [sig(c) for c in q]


def balanced_int(T, dims) -> bool:
    k = len(dims)
    full = (1 << k) - 1
    ok = True
    for i in range(k):
        mask = 1 if i == 0 else (full ^ (1 << i))
        info = cut_info_int(T, dims, mask)
        ok = ok and bool(info["flat"] and info["rank"] == dims[i])
    return ok


# ---------------------------------------------------------------------------
# I. Recomputation of round17_fourparty_nonflat
# ---------------------------------------------------------------------------


def bits2(x: int):
    return ((x >> 1) & 1, x & 1)


def cocycle_trivial(a: int, b: int) -> int:
    return 0


def cocycle_alternating(a: int, b: int) -> int:
    a1, a2 = bits2(a)
    b1, b2 = bits2(b)
    return (a1 * b2 + a2 * b1) & 1


def cocycle_pauli(a: int, b: int) -> int:
    a1, _ = bits2(a)
    _, b2 = bits2(b)
    return (a1 * b2) & 1


def twisted_tensor(q) -> Dict[Tuple[int, int, int, int], Tuple[F, F]]:
    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            T[(a, b, c, c)] = g(-1 if q(a, b) else 1)
    return T


def apply_diag(T, diags):
    out = {}
    for key, val in T.items():
        acc = val
        for p, dd in enumerate(diags):
            acc = gmul(acc, dd[key[p]])
        out[key] = acc
    return out


def twisted_algebra(q) -> Dict[str, object]:
    om = {(a, b): F(-1) if q(a, b) else F(1) for a in range(4) for b in range(4)}
    commutative = all(om[(a, b)] == om[(b, a)] for a in range(4) for b in range(4))
    eqs = []
    for b in range(4):
        for gg in range(4):
            row = [F(0)] * 4
            for a in range(4):
                if (a ^ b) == gg:
                    row[a] += om[(a, b)] - om[(b, a)]
            if any(x != 0 for x in row):
                eqs.append(row)
    centre = 4 - rank_frac(eqs) if eqs else 4
    out = {
        "commutative": bool(commutative),
        "centre_dimension": int(centre),
        "basis_squares_identity": all(om[(a, a)] == 1 for a in range(4)),
        "structure_constants_symmetric": all(om[(a, b)] == om[(b, a)]
                                             for a in range(4) for b in range(4)),
    }
    if commutative:
        chars_ok = True
        chars = []
        w12 = int(om[(1, 2)])   # generic character: chi(3) = omega(1,2) s1 s2
        for s1 in (1, -1):
            for s2 in (1, -1):
                chi = {0: 1, 1: s1, 2: s2, 3: w12 * s1 * s2}
                for a in range(4):
                    for b in range(4):
                        if chi[a] * chi[b] != int(om[(a, b)]) * chi[a ^ b]:
                            chars_ok = False
                chars.append([chi[0], chi[1], chi[2], chi[3]])
        out["characters_C4_verified"] = bool(chars_ok)
        out["character_table"] = chars
        out["algebra_type"] = "C^4" if chars_ok else "unknown"
    else:
        I2 = [[1, 0], [0, 1]]
        X = [[0, 1], [1, 0]]
        Z = [[1, 0], [0, -1]]
        XZ = [[0, -1], [1, 0]]
        mats = {0: I2, 1: X, 2: Z, 3: XZ}

        def mm(A, B):
            return [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
                    [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]]

        ok = True
        for a in range(4):
            for b in range(4):
                pr = mm(mats[a], mats[b])
                want = [[int(om[(a, b)]) * mats[a ^ b][i][j] for j in range(2)] for i in range(2)]
                if pr != want:
                    ok = False
        flat = [[F(mats[a][i][j]) for i in range(2) for j in range(2)] for a in range(4)]
        out["pauli_representation_verified"] = bool(ok)
        out["pauli_basis_rank"] = int(rank_frac(flat))
        out["algebra_type"] = "M_2(C)" if (ok and rank_frac(flat) == 4) else "unknown"
    return out


def rho_cut(T, dims, A):
    """Unnormalised reduced operator rho_A as a dense Gaussian matrix."""
    A = tuple(sorted(A))
    k = len(dims)
    Bc = tuple(i for i in range(k) if i not in A)
    dA = [dims[i] for i in A]
    dB = [dims[i] for i in Bc]
    nA = 1
    for x in dA:
        nA *= x
    nB = 1
    for x in dB:
        nB *= x

    def enc(coords, dd):
        v = 0
        for c, d in zip(coords, dd):
            v = v * d + c
        return v

    M = [[GZERO] * nB for _ in range(nA)]
    for key, val in T.items():
        if gis0(val):
            continue
        M[enc([key[i] for i in A], dA)][enc([key[i] for i in Bc], dB)] = gadd(
            M[enc([key[i] for i in A], dA)][enc([key[i] for i in Bc], dB)], val)
    rho = [[GZERO] * nA for _ in range(nA)]
    for i in range(nA):
        for j in range(i, nA):
            acc = GZERO
            for c in range(nB):
                if not gis0(M[i][c]) and not gis0(M[j][c]):
                    acc = gadd(acc, gmul(M[i][c], gconj(M[j][c])))
            rho[i][j] = acc
            rho[j][i] = gconj(acc)
    return rho, nA


def partial_transpose_second(rho, d0, d1):
    n = d0 * d1
    P = [[GZERO] * n for _ in range(n)]
    for a0 in range(d0):
        for a1 in range(d1):
            for b0 in range(d0):
                for b1 in range(d1):
                    P[a0 * d1 + a1][b0 * d1 + b1] = rho[a0 * d1 + b1][b0 * d1 + a1]
    return P


def pt01_invariant(T, dims, want_charpoly=True):
    rho, nA = rho_cut(T, dims, (0, 1))
    P = partial_transpose_second(rho, dims[0], dims[1])
    rk = rank_gauss(P)
    out = {"rank": rk, "dim": len(P)}
    if want_charpoly:
        out["charpoly"] = [gstr(x) for x in charpoly_gauss(P)]
    return out


def cocycle_space_f2():
    """All normalised +-1 2-cocycles on Z_2 x Z_2 as 16-entry 0/1 vectors."""
    pts = [(a, b) for a in range(4) for b in range(4)]
    unknown = [(a, b) for a in range(4) for b in range(4) if a != 0 and b != 0]
    idx = {t: i for i, t in enumerate(unknown)}
    n = len(unknown)
    rows = []
    for a in range(4):
        for b in range(4):
            for c in range(4):
                row = [0] * n
                for t in ((a, b), (a ^ b, c), (b, c), (a, b ^ c)):
                    if t[0] != 0 and t[1] != 0:
                        row[idx[t]] ^= 1
                if any(row):
                    rows.append(row)
    # RREF over F_2
    pivots = []
    r = 0
    for col in range(n):
        piv = None
        for i in range(r, len(rows)):
            if rows[i][col]:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][col]:
                rows[i] = [rows[i][j] ^ rows[r][j] for j in range(n)]
        pivots.append(col)
        r += 1
    free = [c for c in range(n) if c not in pivots]
    sols = []
    for vals in product((0, 1), repeat=len(free)):
        x = [0] * n
        for f, v in zip(free, vals):
            x[f] = v
        for ri, pc in enumerate(pivots):
            s = 0
            for j in free:
                s ^= rows[ri][j] * x[j]
            x[pc] = s
        vec = []
        for a in range(4):
            for b in range(4):
                vec.append(0 if (a == 0 or b == 0) else x[idx[(a, b)]])
        sols.append(tuple(vec))
    return pts, sols


def gauge_space_f2():
    pts = [(a, b) for a in range(4) for b in range(4)]
    rows = []
    for k in range(4):
        rows.append([1 if a == k else 0 for (a, b) in pts])
    for k in range(4):
        rows.append([1 if b == k else 0 for (a, b) in pts])
    for k in range(4):
        rows.append([1 if (a ^ b) == k else 0 for (a, b) in pts])
    return rows


def in_span_f2(basis, v) -> bool:
    return rank_f2(basis) == rank_f2([list(b) for b in basis] + [list(v)])


def cocycle_enumeration_audit() -> Dict[str, object]:
    pts, sols = cocycle_space_f2()
    gauge = gauge_space_f2()
    g_rank = rank_f2(gauge)
    classes = []
    seen = set()
    for i, qv in enumerate(sols):
        if i in seen:
            continue
        members = []
        for j, qw in enumerate(sols):
            diff = [qv[k] ^ qw[k] for k in range(len(qv))]
            if in_span_f2(gauge, diff):
                members.append(j)
                seen.add(j)
        classes.append(members)
    q_triv = tuple(cocycle_trivial(a, b) for (a, b) in pts)
    q_alt = tuple(cocycle_alternating(a, b) for (a, b) in pts)
    q_pauli = tuple(cocycle_pauli(a, b) for (a, b) in pts)
    table = []
    for members in classes:
        rep = sols[members[0]]
        qmap = {pts[i]: rep[i] for i in range(len(pts))}
        T = twisted_tensor(lambda a, b, q=qmap: q[(a, b)])
        pt = pt01_invariant(T, (4, 4, 4, 4), want_charpoly=False)
        table.append({
            "size": len(members),
            "pt_rank": pt["rank"],
            "has_trivial": any(sols[m] == q_triv for m in members),
            "has_alternating": any(sols[m] == q_alt for m in members),
            "has_pauli": any(sols[m] == q_pauli for m in members),
        })
    # F_2 coboundaries f(a)+f(b)+f(a+b) for f: G -> F_2, f(0)=0
    zeros = [0] * 16
    cob = set()
    for fv in product((0, 1), repeat=3):
        fmap = {0: 0, 1: fv[0], 2: fv[1], 3: fv[2]}
        vec = tuple((fmap[a] ^ fmap[b] ^ fmap[a ^ b]) if (a and b) else 0 for (a, b) in pts)
        cob.add(vec)
    dist = {}
    for row in table:
        k = str(row["pt_rank"])
        dist[k] = dist.get(k, 0) + row["size"]
    return {
        "cocycle_count": len(sols),
        "non_zero_cocycles": len(sols) - 1,
        "f2_gauge_rank": int(g_rank),
        "class_count": len(classes),
        "class_sizes": [len(m) for m in classes],
        "pt_rank_distribution": dist,
        "coboundary_count": len(cob),
        "alternating_is_coboundary": q_alt in cob,
        "trivial_and_alternating_same_class": any(r["has_trivial"] and r["has_alternating"] for r in table),
        "trivial_and_pauli_same_class": any(r["has_trivial"] and r["has_pauli"] for r in table),
    }


def rect_support():
    return ((0, 0, 0, 0), (0, 0, 1, 1), (1, 1, 0, 0), (1, 1, 1, 1))


def rect_tensor(c) -> Dict[Tuple[int, int, int, int], Tuple[F, F]]:
    sup = rect_support()
    return {sup[i]: c[i] for i in range(4)}


def rect_balanced(c) -> bool:
    return gabs2(c[0]) == gabs2(c[3]) and gabs2(c[1]) == gabs2(c[2])


def invariant_33(T, pi) -> Tuple[F, F]:
    invs = []
    for p in range(4):
        inv = [0, 0, 0]
        for t in range(3):
            inv[pi[p][t]] = t
        invs.append(inv)
    idx = [k for k, v in T.items() if not gis0(v)]
    acc = GZERO
    for k1 in idx:
        for k2 in idx:
            for k3 in idx:
                ks = (k1, k2, k3)
                bar = []
                ok = True
                for t2 in range(3):
                    key = tuple(ks[invs[p][t2]][p] for p in range(4))
                    if key not in T or gis0(T[key]):
                        ok = False
                        break
                    bar.append(key)
                if not ok:
                    continue
                lhs = gmul(gmul(T[k1], T[k2]), T[k3])
                rhs = gmul(gmul(gconj(T[bar[0]]), gconj(T[bar[1]])), gconj(T[bar[2]]))
                acc = gadd(acc, gmul(lhs, rhs))
    return acc


INV33_PI = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0))


def norm_charpoly(d: Dict[str, object]) -> List[str]:
    """Normalised charpoly (divide coefficient of x^{dim-k} by norm2^k)."""
    cp = d["charpoly_unnormalised"]
    n2 = F(d["norm2"])
    out = []
    p = F(1)
    for k, c in enumerate(cp):
        # parse 're' or 're+im*i'
        re, im = _parse_g(c)
        out.append(gstr((re / p, im / p)))
        p *= n2
    return out


def _parse_g(s: str):
    s = s.strip()
    if s.endswith("i"):
        body = s[:-1]
        # find last '+' or '-' after position 0
        pos = max(body.rfind("+"), body.rfind("-"))
        re = F(body[:pos]) if pos > 0 else F(0)
        im = F(body[pos:]) if pos > 0 else F(body)
        if pos > 0 and body[pos] == "+":
            im = F(body[pos + 1:])
        return re, im
    return F(s), F(0)


def scan_signature(prof: Dict[str, Dict[str, object]]) -> tuple:
    return tuple(
        (lab, d["rank"], d["flat"], d["nonzero_eigenvalue"], d["zeros"], tuple(norm_charpoly(d)))
        for lab, d in sorted(prof.items())
    )


def rectangle_scan_audit() -> Dict[str, object]:
    vals = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
    balanced = 0
    classes: Dict[tuple, List[tuple]] = {}
    for co in product(vals, repeat=4):
        cg = [g(a, b) for a, b in co]
        if not rect_balanced(cg):
            continue
        balanced += 1
        T = rect_tensor(cg)
        prof = canonical_profile_gauss(T, (2, 2, 2, 2))
        classes.setdefault(scan_signature(prof), []).append(co)
    rows = []
    nonflat = 0
    separated = 0
    sep_nonflat = 0
    sep_allflat = 0
    details = []
    for sig, members in sorted(classes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        sigd = {s[0]: s for s in sig}
        nf = any(sigd[lab][2] is False for lab in ("0,1", "0,2", "0,3"))
        if nf:
            nonflat += 1
        profs: Dict[tuple, int] = {}
        for co in members:
            T = rect_tensor([g(a, b) for a, b in co])
            pt = pt01_invariant(T, (2, 2, 2, 2), want_charpoly=False)
            inv = invariant_33(T, INV33_PI)
            key = (pt["rank"], gstr(inv))
            profs[key] = profs.get(key, 0) + 1
        is_sep = len(profs) > 1
        if is_sep:
            separated += 1
            if nf:
                sep_nonflat += 1
            else:
                sep_allflat += 1
            details.append({
                "size": len(members),
                "nonflat_two_two": bool(nf),
                "distinct_invariant_profiles": len(profs),
                "profile_sizes": sorted(profs.values()),
                "invariant_keys": sorted([str(k) for k in profs]),
                "sample_members": [[list(x) for x in co] for co in members[:2]],
            })
        rows.append({"size": len(members), "nonflat_two_two": bool(nf),
                     "distinct_invariant_profiles": len(profs)})
    return {
        "entry_count_per_slot": len(vals),
        "combinations_scanned": len(vals) ** 4,
        "balanced_states": balanced,
        "matched_B_classes": len(classes),
        "classes_with_multiple_members": sum(1 for v in classes.values() if len(v) > 1),
        "classes_with_nonflat_two_two_cuts": nonflat,
        "classes_separated": separated,
        "separated_nonflat": sep_nonflat,
        "separated_allflat": sep_allflat,
        "class_summaries": rows,
        "separated_details": details,
    }


def symmetric_state_audit(c) -> Dict[Tuple[int, int, int, int], Tuple[F, F]]:
    T = {}
    for x in range(16):
        t = tuple((x >> (3 - p)) & 1 for p in range(4))
        T[t] = g(c[sum(t)])
    return T


def symmetric_scan_audit() -> Dict[str, object]:
    vals = (-1, 0, 1)
    balanced = 0
    classes: Dict[tuple, List[tuple]] = {}
    for c in product(vals, repeat=5):
        if all(v == 0 for v in c):
            continue
        T = symmetric_state_audit(c)
        s1 = cut_spectrum_gauss(T, (2, 2, 2, 2), (0,))
        if not (s1["rank"] == 2 and s1["flat"] and s1["nonzero_eigenvalue"] == "1/2"):
            continue
        balanced += 1
        prof = canonical_profile_gauss(T, (2, 2, 2, 2))
        classes.setdefault(scan_signature(prof), []).append(c)
    rows = []
    nonflat = 0
    separated = 0
    sep_nonflat = 0
    sep_allflat = 0
    for sig, members in sorted(classes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        sigd = {s[0]: s for s in sig}
        nf = any(sigd[lab][2] is False for lab in ("0,1", "0,2", "0,3"))
        if nf:
            nonflat += 1
        profs: Dict[tuple, int] = {}
        for c in members:
            T = symmetric_state_audit(c)
            pt = pt01_invariant(T, (2, 2, 2, 2), want_charpoly=True)
            inv = invariant_33(T, INV33_PI)
            key = (pt["rank"], tuple(pt["charpoly"]), gstr(inv))
            profs[key] = profs.get(key, 0) + 1
        is_sep = len(profs) > 1
        if is_sep:
            separated += 1
            if nf:
                sep_nonflat += 1
            else:
                sep_allflat += 1
        rows.append({"size": len(members), "nonflat_two_two": bool(nf),
                     "distinct_invariant_profiles": len(profs),
                     "separated": bool(is_sep), "members": [list(c) for c in members]})
    return {
        "combinations_scanned": 3 ** 5 - 1,
        "balanced_states": balanced,
        "matched_B_classes": len(classes),
        "classes_with_multiple_members": sum(1 for v in classes.values() if len(v) > 1),
        "classes_with_nonflat_two_two_cuts": nonflat,
        "classes_separated": separated,
        "separated_nonflat": sep_nonflat,
        "separated_allflat": sep_allflat,
        "class_summaries": rows,
    }


def fourparty_recompute() -> Dict[str, object]:
    dims4 = (4, 4, 4, 4)
    Ttriv = twisted_tensor(cocycle_trivial)
    Talt = twisted_tensor(cocycle_alternating)
    Tpaul = twisted_tensor(cocycle_pauli)
    p_triv = labelled_profile_gauss(Ttriv, dims4)
    p_alt = labelled_profile_gauss(Talt, dims4)
    p_paul = labelled_profile_gauss(Tpaul, dims4)
    sig_triv, sig_alt, sig_paul = (profile_sig(p_triv), profile_sig(p_alt), profile_sig(p_paul))

    # --- coboundary + explicit diagonal unitary map ---
    fmap = {a: F(-1) if (bits2(a)[0] * bits2(a)[1]) & 1 else F(1) for a in range(4)}
    cob_ok = all(
        (F(-1) if cocycle_alternating(a, b) else F(1))
        == fmap[a] * fmap[b] * fmap[a ^ b]
        for a in range(4) for b in range(4)
    )
    diag = [(fmap[a], F(0)) for a in range(4)]
    mapped = apply_diag(Ttriv, [diag, diag, diag, [(F(1), F(0))] * 4])
    diag_unitary = all(gabs2(x) == 1 for x in diag)
    alg_alt = twisted_algebra(cocycle_alternating)
    alg_triv = twisted_algebra(cocycle_trivial)
    alg_paul = twisted_algebra(cocycle_pauli)

    pt_triv = pt01_invariant(Ttriv, dims4, want_charpoly=True)
    pt_alt = pt01_invariant(Talt, dims4, want_charpoly=False)
    pt_paul = pt01_invariant(Tpaul, dims4, want_charpoly=True)

    # --- profiles: ranks / flatness on the canonical cuts ---
    canon = {}
    for lab in sorted(p_triv):
        canon[lab] = {"triv": [p_triv[lab]["rank"], p_triv[lab]["flat"], p_triv[lab]["nonzero_eigenvalue"]],
                      "pauli": [p_paul[lab]["rank"], p_paul[lab]["flat"], p_paul[lab]["nonzero_eigenvalue"]]}

    def all_flat(p):
        return all(d["flat"] for d in p.values())

    def balanced(p):
        return all(p[str(i)]["rank"] == 4 and p[str(i)]["flat"] and p[str(i)]["nonzero_eigenvalue"] == "1/4"
                   for i in range(4))

    def concise(p):
        return all(p[str(i)]["rank"] == 4 for i in range(4))

    def connected(p):
        return all(d["rank"] > 1 for d in p.values())

    max_rank_all = True
    for lab, d in p_paul.items():
        A = [int(x) for x in lab.split(",")]
        dA = 4 ** len(A)
        dB = 4 ** (4 - len(A))
        if d["rank"] != min(dA, dB):
            max_rank_all = False

    # --- all 16 cocycles: identical labelled B and max cut rank 16 ---
    pts, sols = cocycle_space_f2()
    all_sigs = set()
    max_rank_all_cocycles = 16
    for vec in sols:
        qmap = {pts[i]: vec[i] for i in range(16)}
        T = twisted_tensor(lambda a, b, q=qmap: q[(a, b)])
        pr = labelled_profile_gauss(T, dims4)
        all_sigs.add(tuple(sorted(profile_sig(pr).items())))
        max_rank_all_cocycles = min(max_rank_all_cocycles, max(d["rank"] for d in pr.values()))

    # --- rank-sum exponents ---
    cp_paul = canonical_profile_gauss(Tpaul, dims4)
    singletons = [cp_paul[s]["rank"] for s in ("0", "0,2,3", "0,1,3", "0,1,2")]
    two_two = {lab: cp_paul[lab]["rank"] for lab in ("0,1", "0,2", "0,3")}
    all_ranks = [d["rank"] for d in cp_paul.values()]

    def log2i(r):
        assert r & (r - 1) == 0
        return r.bit_length() - 1

    uni7 = F(sum(log2i(r) for r in all_ranks), 7)
    uni3 = F(sum(log2i(r) for r in two_two.values()), 3)
    uni_sing = F(sum(log2i(r) for r in singletons), 4)

    return {
        "support_size": len(Ttriv),
        "entries_pm1": all(v in ((F(1), F(0)), (F(-1), F(0))) for T in (Ttriv, Talt, Tpaul) for v in T.values()),
        "coboundary_identity_all_16_pairs": bool(cob_ok),
        "diagonal_is_unitary": bool(diag_unitary),
        "diagonal_map_equals_T_alternating": mapped == Talt,
        "algebra_alternating": alg_alt,
        "algebra_trivial": alg_triv,
        "algebra_pauli": alg_paul,
        "labelled_profiles_equal_triv_alt": sig_triv == sig_alt,
        "labelled_profiles_equal_triv_pauli": sig_triv == sig_paul,
        "charpolys_equal_triv_alt": all(p_triv[k]["charpoly_unnormalised"] == p_alt[k]["charpoly_unnormalised"]
                                        for k in p_triv),
        "charpolys_equal_triv_pauli": all(p_triv[k]["charpoly_unnormalised"] == p_paul[k]["charpoly_unnormalised"]
                                          for k in p_triv),
        "canonical_cut_table": canon,
        "all_cuts_flat_pauli": bool(all_flat(p_paul)),
        "balanced_pauli": bool(balanced(p_paul)),
        "concise_pauli": bool(concise(p_paul)),
        "connected_pauli": bool(connected(p_paul)),
        "maximal_rank_flat_all_cuts": bool(max_rank_all),
        "aligned_2_2_rank": two_two["0,1"],
        "crossing_2_2_ranks": [two_two["0,2"], two_two["0,3"]],
        "partial_transpose": {
            "triv_rank": pt_triv["rank"],
            "alt_rank": pt_alt["rank"],
            "pauli_rank": pt_paul["rank"],
            "triv_charpoly": pt_triv["charpoly"],
            "pauli_charpoly": pt_paul["charpoly"],
            "charpolys_differ": pt_triv["charpoly"] != pt_paul["charpoly"],
        },
        "all_16_cocycles_same_labelled_B": len(all_sigs) == 1,
        "all_16_cocycles_max_cut_rank": int(max_rank_all_cocycles),
        "cocycle_enumeration": cocycle_enumeration_audit(),
        "rank_sums": {
            "uniform_all_7": fstr(uni7),
            "uniform_three_2_2": fstr(uni3),
            "uniform_singletons": fstr(uni_sing),
        },
    }


def nonflat_pair_recompute() -> Dict[str, object]:
    dims2 = (2, 2, 2, 2)
    cT = [g(1, 1), g(1, 0), g(1, 0), g(1, 1)]
    cTb = [gconj(x) for x in cT]
    T = rect_tensor(cT)
    Tb = rect_tensor(cTb)
    pT = labelled_profile_gauss(T, dims2)
    pTb = labelled_profile_gauss(Tb, dims2)
    # balance lemma certificate
    sup = rect_support()
    disjoint = {}
    for p in range(4):
        by_bit = {0: set(), 1: set()}
        for s in sup:
            by_bit[s[p]].add(tuple(s[q] for q in range(4) if q != p))
        disjoint[str(p)] = len(by_bit[0] & by_bit[1]) == 0
    # balance-equivalence check on the Gaussian cap {0,+-1,+-i}: balanced iff |c0|=|c3| and |c1|=|c2|
    vals = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
    lemma_equiv = True
    for co in product(vals, repeat=4):
        cg = [g(a, b) for a, b in co]
        Tx = rect_tensor(cg)
        bal_cuts = True
        for i in range(4):
            mask = 1 if i == 0 else (15 ^ (1 << i))
            A = tuple(j for j in range(4) if (mask >> j) & 1)
            d = cut_spectrum_gauss(Tx, dims2, A)
            if not (d["rank"] == 2 and d["flat"] and d["nonzero_eigenvalue"] == "1/2"):
                bal_cuts = False
                break
        if bal_cuts != rect_balanced(cg):
            lemma_equiv = False
    vT = invariant_33(T, INV33_PI)
    vTb = invariant_33(Tb, INV33_PI)
    lam = g(1, 1)
    scaled = {k: gmul(v, lam) for k, v in T.items()}
    scaled_v = invariant_33(scaled, INV33_PI)
    Q = [[F(3, 5), F(-4, 5)], [F(4, 5), F(3, 5)]]

    def apply_q(Tx, Qx):
        out = {}
        for outk in product((0, 1), repeat=4):
            acc = GZERO
            for ink, val in Tx.items():
                if gis0(val):
                    continue
                fac = F(1)
                for p in range(4):
                    fac *= Qx[outk[p]][ink[p]]
                if fac != 0:
                    acc = gadd(acc, gmul(val, (fac, F(0))))
            if not gis0(acc):
                out[outk] = acc
        return out

    Qv = invariant_33(apply_q(T, Q), INV33_PI)
    # unitary invariance sanity: diagonal phase unitary diag(i,1) on party 0
    D = {0: g(0, 1), 1: g(1, 0)}
    Td = {}
    for k, v in T.items():
        Td[k] = gmul(v, D[k[0]])
    Dv = invariant_33(Td, INV33_PI)
    nf = {}
    for lab in ("0,1", "0,2", "0,3"):
        d = pT[lab]
        nf[lab] = {"rank": d["rank"], "flat": d["flat"], "zeros": d["zeros"],
                   "charpoly_unnormalised": d["charpoly_unnormalised"],
                   "normalised_charpoly": norm_charpoly(d),
                   "eigenvalue_sum": d["norm2"]}
    return {
        "disjoint_other_supports": disjoint,
        "balance_lemma_equivalent_on_cap": bool(lemma_equiv),
        "matched_complete_labelled_profile": profile_sig(pT) == profile_sig(pTb),
        "balanced": rect_balanced(cT),
        "concise": all(pT[str(i)]["rank"] == 2 for i in range(4)),
        "connected": all(d["rank"] > 1 for d in pT.values()),
        "all_cuts_flat": all(d["flat"] for d in pT.values()),
        "nonflat_two_two_cuts": nf,
        "exact_rank_upper_from_support": 4,
        "flattening_rank_02": pT["0,2"]["rank"],
        "invariant_33": {
            "T": gstr(vT), "conjT": gstr(vTb),
            "conj_relation": vTb == gconj(vT),
            "imag_nonzero": vT[1] != 0,
            "scaling_by_1_plus_i": gstr(scaled_v),
            "scaling_equals_8x": scaled_v == gmul((F(8), F(0)), vT),
            "orthogonal_covariance": Qv == vT,
            "orthogonal_is_unitary": (Q[0][0] ** 2 + Q[1][0] ** 2 == 1 and
                                      Q[0][0] * Q[0][1] + Q[1][0] * Q[1][1] == 0 and
                                      Q[0][1] ** 2 + Q[1][1] ** 2 == 1),
            "diag_i_covariance": Dv == vT,
        },
    }


# ---------------------------------------------------------------------------
# II. Recomputation of round17_spectral_exotic: tensor constructors
# ---------------------------------------------------------------------------


def unit_tensor(r: int, k: int):
    return {(i,) * k: 1 for i in range(r)}, (r,) * k


def matmul_tensor(n1: int, n2: int, n3: int):
    T = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                T[(i * n2 + j, j * n3 + k, i * n3 + k)] = 1
    return clean_int(T), (n1 * n2, n2 * n3, n1 * n3)


def w_tensor():
    return {(0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1}, (2, 2, 2)


def mixed_index(tup, dims):
    v = 0
    for a, d in zip(tup, dims):
        v = v * d + a
    return v


def T1_m(m: int):
    dims = (4 * (2 ** m), 4, 4) + (2,) * m
    T = {}
    for i, j, k in product((0, 1), repeat=3):
        for qs in product((0, 1), repeat=m):
            a = mixed_index((i, j) + qs, (2,) * (m + 2))
            b = mixed_index((j, k), (2, 2))
            c = mixed_index((k, i), (2, 2))
            T[(a, b, c) + qs] = T.get((a, b, c) + qs, 0) + 1
    return clean_int(T), dims


def T2_m(m: int):
    dims = (4 * (2 ** m), 4, 4) + (2,) * m
    T = {}
    for i in range(4):
        for qs in product((0, 1), repeat=m):
            a = mixed_index((i,) + qs, (4,) + (2,) * m)
            key = (a, i, i) + qs
            T[key] = T.get(key, 0) + 1
    return clean_int(T), dims


def twisted_z2z2(cocycle: bool):
    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            alpha = 1
            if cocycle:
                a1, a2 = a & 1, (a >> 1) & 1
                b1, b2 = b & 1, (b >> 1) & 1
                alpha = -1 if (a1 * b2 + a2 * b1) % 2 else 1
            T[(a, b, c, c)] = T.get((a, b, c, c), 0) + alpha
    return clean_int(T), (4, 4, 4, 4)


def gf4_mul(x: int, y: int) -> int:
    res = 0
    for i in range(2):
        if (y >> i) & 1:
            res ^= x << i
    if res & 4:
        res ^= 0b111
    return res & 3


def oa44(phases) -> Tuple[Dict[Tuple[int, ...], int], Tuple[int, int, int, int]]:
    T = {}
    for i in range(4):
        for j in range(4):
            k = i ^ j
            l = i ^ gf4_mul(2, j)
            T[(i, j, k, l)] = phases.get((i, j), 1)
    return clean_int(T), (4, 4, 4, 4)


def group_d4():
    def mul1(x, y):
        r1, s1 = x % 4, x // 4
        r2, s2 = y % 4, y // 4
        r = (r1 + (r2 if s1 == 0 else -r2)) % 4
        return (s1 ^ s2) * 4 + r

    n = 8
    mul = [[mul1(i, j) for j in range(n)] for i in range(n)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv, n


def group_q8():
    table = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        table[(u, 0)] = (0, u)
    table.update({(1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
                  (1, 2): (0, 3), (2, 1): (1, 3), (2, 3): (0, 1),
                  (3, 2): (1, 1), (3, 1): (0, 2), (1, 3): (1, 2)})

    def mul1(x, y):
        sx = 1 if x // 4 == 0 else -1
        ux = x % 4
        sy = 1 if y // 4 == 0 else -1
        uy = y % 4
        sgn, u = table[(ux, uy)]
        s = sx * sy * (1 if sgn == 0 else -1)
        return (0 if s == 1 else 1) * 4 + u

    n = 8
    mul = [[mul1(i, j) for j in range(n)] for i in range(n)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv, n


def group_axioms(mul, inv) -> Dict[str, object]:
    n = len(mul)
    ident = None
    for i in range(n):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(n)):
            ident = i
            break
    assoc = all(mul[mul[a][b]][c] == mul[a][mul[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    inv_ok = all(mul[i][inv[i]] == ident and mul[inv[i]][i] == ident for i in range(n))
    return {"order": n, "identity": ident, "associative": bool(assoc),
            "inverse_ok": bool(inv_ok), "ok": bool(assoc and inv_ok and ident is not None)}


def group_tensor(mul, inv):
    n = len(mul)
    T = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = 1
    return clean_int(T), (n, n, n, n)


def permute_parties(T, dims, perm):
    T2 = {}
    for key, val in T.items():
        T2[tuple(key[perm[i]] for i in range(len(dims)))] = val
    return clean_int(T2), tuple(dims[perm[i]] for i in range(len(dims)))


def direct_sum(T, dims, S, dims2):
    k = len(dims)
    D = tuple(dims[i] + dims2[i] for i in range(k))
    out = {}
    for key, val in T.items():
        out[key] = out.get(key, 0) + val
    for key, val in S.items():
        nk = tuple(key[i] + dims[i] for i in range(k))
        out[nk] = out.get(nk, 0) + val
    return clean_int(out), D


def tensor_product(T, dims, S, dims2):
    k = len(dims)
    D = tuple(dims[i] * dims2[i] for i in range(k))
    out = {}
    for k1, v1 in T.items():
        for k2, v2 in S.items():
            nk = tuple(k1[i] * dims2[i] + k2[i] for i in range(k))
            out[nk] = out.get(nk, 0) + v1 * v2
    return clean_int(out), D


def apply_maps(T, dims, maps):
    k = len(dims)
    out_dims = tuple(len(maps[i]) for i in range(k))
    cur = dict(T)
    for leg in range(k):
        A = maps[leg]
        nxt = {}
        for key, val in cur.items():
            old = key[leg]
            for a in range(out_dims[leg]):
                w = A[a][old]
                if w:
                    nk = key[:leg] + (a,) + key[leg + 1:]
                    nxt[nk] = nxt.get(nk, 0) + val * w
        cur = {kk: vv for kk, vv in nxt.items() if vv}
    return clean_int(cur), out_dims


def identity_map(d: int):
    return [[1 if i == j else 0 for j in range(d)] for i in range(d)]


def T_pq(p: int, q: int):
    summands = [((0, 2), p), ((0, 3), q), ((1, 3), p), ((1, 2), q)]
    dims = [0, 0, 0, 0]
    starts = []
    for modes_, n in summands:
        st = list(dims)
        for m in range(4):
            dims[m] += (n if m in modes_ else 1)
        starts.append(st)
    T = {}
    for si, (modes_, n) in enumerate(summands):
        for k in range(n):
            key = tuple(starts[si][m] + (k if m in modes_ else 0) for m in range(4))
            T[key] = T.get(key, 0) + 1
    return clean_int(T), tuple(dims)


# ---------------------------------------------------------------------------
# Exact field Q(sqrt(2), i): a + b*sqrt2 + (c + d*sqrt2) i
# ---------------------------------------------------------------------------


class Q2I:
    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = F(a)
        self.b = F(b)
        self.c = F(c)
        self.d = F(d)

    def __add__(self, o):
        o = o if isinstance(o, Q2I) else Q2I(o)
        return Q2I(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        o = o if isinstance(o, Q2I) else Q2I(o)
        return Q2I(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __neg__(self):
        return Q2I(-self.a, -self.b, -self.c, -self.d)

    def __mul__(self, o):
        o = o if isinstance(o, Q2I) else Q2I(o)
        # (x + i y)(z + i w) with x,y,z,w in Q(sqrt2)
        x, y = (self.a, self.b), (self.c, self.d)
        z, w = (o.a, o.b), (o.c, o.d)

        def m2(p, q):
            return (p[0] * q[0] + 2 * p[1] * q[1], p[0] * q[1] + p[1] * q[0])

        xz = m2(x, z)
        yw = m2(y, w)
        xw = m2(x, w)
        yz = m2(y, z)
        return Q2I(xz[0] - yw[0], xz[1] - yw[1], xw[0] + yz[0], xw[1] + yz[1])

    def conj(self):
        return Q2I(self.a, self.b, -self.c, -self.d)

    def __eq__(self, o):
        o = o if isinstance(o, Q2I) else Q2I(o)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def __hash__(self):
        return hash((self.a, self.b, self.c, self.d))


QZ = Q2I(0)
QONE = Q2I(1)
QINV_SQRT2_4 = Q2I(0, F(1, 4))   # 1/sqrt(8) = sqrt(2)/4
QI = Q2I(0, 0, 1, 0)


def q2i_matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[QZ for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == QZ:
                continue
            for j in range(m):
                b = B[t][j]
                if b != QZ:
                    out[i][j] = out[i][j] + a * b
    return out


def q2i_dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def q2i_is_unitary(U) -> bool:
    n = len(U)
    P = q2i_matmul(q2i_dag(U), U)
    return all(P[i][j] == Q2I(1 if i == j else 0) for i in range(n) for j in range(n))


def q2i_apply_legs(T, Gs):
    cur = dict(T)
    for leg in range(len(Gs)):
        G = Gs[leg]
        out = {}
        for key, val in cur.items():
            old = key[leg]
            for a in range(len(G)):
                w = G[a][old]
                if w != QZ:
                    nk = key[:leg] + (a,) + key[leg + 1:]
                    out[nk] = out.get(nk, QZ) + val * w
        cur = {k: v for k, v in out.items() if v != QZ}
    return cur


def _d4_two_dim(r: int, s: int):
    R = [[QZ, Q2I(-1)], [Q2I(1), QZ]]
    S = [[Q2I(1), QZ], [QZ, Q2I(-1)]]
    M = [[Q2I(1), QZ], [QZ, Q2I(1)]]
    for _ in range(r):
        M = q2i_matmul(M, R)
    if s:
        M = q2i_matmul(M, S)
    return M


def _q8_two_dim(sign: int, u: int):
    I2 = [[QI, QZ], [QZ, -QI]]
    J2 = [[QZ, Q2I(1)], [Q2I(-1), QZ]]
    K2 = q2i_matmul(I2, J2)
    base = {0: [[Q2I(1), QZ], [QZ, Q2I(1)]], 1: I2, 2: J2, 3: K2}
    M = base[u]
    if sign == -1:
        M = [[-x for x in row] for row in M]
    return M


def fourier_unitary_D4():
    # element index s*4 + r matches group_d4 encoding
    U = [[QZ for _ in range(8)] for _ in range(8)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    for ci, (eps, eta) in enumerate(chars):
        for gi in range(8):
            r, s = gi % 4, gi // 4
            U[ci][gi] = QINV_SQRT2_4 * Q2I((eps ** r) * (eta ** s))
    for gi in range(8):
        r, s = gi % 4, gi // 4
        M = _d4_two_dim(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = Q2I(F(1, 2)) * M[a][b]
    return U


def fourier_unitary_Q8():
    # element index = (0 if sg=1 else 1)*4 + u matches group_q8 encoding
    U = [[QZ for _ in range(8)] for _ in range(8)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

    def chi(a, b, u):
        if u == 0:
            return 1
        if u == 1:
            return a
        if u == 2:
            return b
        return a * b

    for ci, (a, b) in enumerate(chars):
        for gi in range(8):
            u = gi % 4
            U[ci][gi] = QINV_SQRT2_4 * Q2I(chi(a, b, u))
    for gi in range(8):
        sg = 1 if gi // 4 == 0 else -1
        u = gi % 4
        M = _q8_two_dim(sg, u)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = Q2I(F(1, 2)) * M[a][b]
    return U


def group_tensor_q2i(mul, inv):
    n = len(mul)
    T = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = QONE
    return T


def d4_q8_audit() -> Dict[str, object]:
    mulD, invD, _ = group_d4()
    mulQ, invQ, _ = group_q8()
    axD = group_axioms(mulD, invD)
    axQ = group_axioms(mulQ, invQ)
    TD, dTD = group_tensor(mulD, invD)
    TQ, dTQ = group_tensor(mulQ, invQ)
    pD = profile_int(TD, dTD)
    pQ = profile_int(TQ, dTQ)
    UD = fourier_unitary_D4()
    UQ = fourier_unitary_Q8()
    U = q2i_matmul(q2i_dag(UQ), UD)
    tDq = group_tensor_q2i(mulD, invD)
    tQq = group_tensor_q2i(mulQ, invQ)
    mapped = q2i_apply_legs(tDq, [U, U, U, U])
    return {
        "group_axioms_D4": axD,
        "group_axioms_Q8": axQ,
        "D4_support": len(TD),
        "Q8_support": len(TQ),
        "D4_ranks": [c["rank"] for c in pD],
        "Q8_ranks": [c["rank"] for c in pQ],
        "D4_flat": [c["flat"] for c in pD],
        "Q8_flat": [c["flat"] for c in pQ],
        "profiles_equal": profiles_equal_int(pD, pQ),
        "U_D4_unitary": q2i_is_unitary(UD),
        "U_Q8_unitary": q2i_is_unitary(UQ),
        "U_unitary": q2i_is_unitary(U),
        "mapped_equals_T_Q8": mapped == tQq,
        "mapped_entry_count": len(mapped),
        "mapped_mismatch_count": sum(1 for k in set(mapped) | set(tQq) if mapped.get(k, QZ) != tQq.get(k, QZ)),
    }


# ---------------------------------------------------------------------------
# III. Recomputation of round17_spectral_exotic: axiom / classification checks
# ---------------------------------------------------------------------------


def _poly3_mul(a, b):
    out = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = (ka[0] + kb[0], ka[1] + kb[1], ka[2] + kb[2])
            out[k] = out.get(k, F(0)) + va * vb
    return {k: v for k, v in out.items() if v}


def _poly3_add(a, b, scale=F(1)):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, F(0)) + scale * v
    return {k: v for k, v in out.items() if v}


def _poly3_linear(p):
    out = {}
    for i in range(3):
        if p[i]:
            e = [0, 0, 0]
            e[i] = 1
            out[tuple(e)] = out.get(tuple(e), F(0)) + F(p[i])
    return out


def _poly3_subst_c3(poly):
    """Substitute c3 = 1 - c1 - c2; returns poly in (c1, c2)."""
    out = {}
    for mon, v in poly.items():
        e1, e2, e3 = mon
        if e3 == 0:
            out[(e1, e2)] = out.get((e1, e2), F(0)) + v
            continue
        if e3 == 1:
            terms = {(0, 0): 1, (1, 0): -1, (0, 1): -1}
        elif e3 == 2:
            terms = {(0, 0): 1, (1, 0): -2, (0, 1): -2, (2, 0): 1, (0, 2): 1, (1, 1): 2}
        else:
            raise ValueError("degree > 2")
        for kt, vt in terms.items():
            key = (e1 + kt[0], e2 + kt[1])
            out[key] = out.get(key, F(0)) + v * vt
    return {k: v for k, v in out.items() if v}


def constraint_identity_check(p, q) -> bool:
    """Verify (c.p)(c.q) - c.(p o q) = -sum_{i<j} c_i c_j (p_i-p_j)(q_i-q_j) under sum c = 1."""
    P = _poly3_add(_poly3_mul(_poly3_linear(p), _poly3_linear(q)),
                   _poly3_linear([p[i] * q[i] for i in range(3)]), scale=F(-1))
    E = {}
    for i in range(3):
        for j in range(i + 1, 3):
            coef = F((p[i] - p[j]) * (q[i] - q[j]))
            if coef:
                e = [0, 0, 0]
                e[i] += 1
                e[j] += 1
                E[tuple(e)] = E.get(tuple(e), F(0)) + coef
    return _poly3_add(_poly3_subst_c3(P), _poly3_subst_c3(E)) == {}


def constraint_vector(p, q, m):
    return [F((p[i] - p[j]) * (q[i] - q[j])) for i in range(m) for j in range(i + 1, m)]


def map_patterns(d: int):
    out = [("id", identity_map(d))]
    if d == 2:
        out += [("swap", [[0, 1], [1, 0]]), ("shear", [[1, 1], [0, 1]]),
                ("diag21", [[2, 0], [0, 1]]), ("proj0", [[1, 0]]), ("proj1", [[0, 1]])]
    elif d == 3:
        out += [("proj0", [[1, 0, 0]]), ("proj2", [[0, 0, 1]]),
                ("shear", [[1, 1, 0], [0, 1, 0], [0, 0, 1]])]
    elif d == 4:
        out += [("proj0", [[1, 0, 0, 0]]), ("proj3", [[0, 0, 0, 1]]),
                ("shear", [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])]
    return out


def restriction_pairs(tensors):
    pairs = []
    for name, (T, dims) in sorted(tensors.items()):
        k = len(dims)
        idm = [identity_map(dims[i]) for i in range(k)]
        for leg in range(k):
            for pname, P in map_patterns(dims[leg]):
                if pname == "id":
                    continue
                maps = [list(m) for m in idm]
                maps[leg] = P
                S, Sd = apply_maps(T, dims, maps)
                pairs.append((name, leg, pname, S, Sd, T, dims))
        if all(d >= 2 for d in dims):
            maps = [[[1] + [0] * (dims[i] - 1)] for i in range(k)]
            S, Sd = apply_maps(T, dims, maps)
            pairs.append((name, "all", "proj0", S, Sd, T, dims))
    return pairs


def gauge_tensors_k3():
    U1, d1 = unit_tensor(1, 3)
    U2, d2 = unit_tensor(2, 3)
    U3, d3 = unit_tensor(3, 3)
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    Tz = {(0, 0, 0): 1, (1, 1, 0): 1}
    Tmax = {(0, 0, 0): 1, (1, 1, 0): 1, (2, 0, 1): 1}
    Tmin = {(0, 0, 0): 1, (0, 1, 1): 1, (1, 2, 2): 1}
    W, dW = w_tensor()
    M2, dm = matmul_tensor(2, 2, 2)
    return {"U1": (U1, d1), "U2": (U2, d2), "U3": (U3, d3),
            "Tx": (Tx, (2, 2, 2)), "Ty": (Ty, (2, 2, 2)), "Tz": (Tz, (2, 2, 2)),
            "Tmax": (Tmax, (3, 2, 2)), "Tmin": (Tmin, (2, 3, 3)),
            "W": (W, dW), "M2": (M2, dm)}


def gauge_points_audit() -> Dict[str, object]:
    tensors = gauge_tensors_k3()
    masks = canonical_masks(3)
    norm_n = norm_ok = 0
    for mk in masks:
        for nm, exp in (("U1", 1), ("U2", 2), ("U3", 3)):
            T, d = tensors[nm]
            norm_ok += int(cut_info_int(T, d, mk)["rank"] == exp)
            norm_n += 1
    names = sorted(tensors)
    mul_n = mul_ok = add_n = add_ok = 0
    for mk in masks:
        for a in names:
            Ta, da = tensors[a]
            fa = cut_info_int(Ta, da, mk)["rank"]
            for b in names:
                Tb, db = tensors[b]
                fb = cut_info_int(Tb, db, mk)["rank"]
                TP, dTP = tensor_product(Ta, da, Tb, db)
                mul_ok += int(cut_info_int(TP, dTP, mk)["rank"] == fa * fb)
                mul_n += 1
                DS, dDS = direct_sum(Ta, da, Tb, db)
                add_ok += int(cut_info_int(DS, dDS, mk)["rank"] == fa + fb)
                add_n += 1
    rpairs = restriction_pairs(tensors)
    mono_n = mono_ok = 0
    for nm, leg, pname, S, Sd, T, Td in rpairs:
        for mk in canonical_masks(len(Td)):
            mono_ok += int(cut_info_int(S, Sd, mk)["rank"] <= cut_info_int(T, Td, mk)["rank"])
            mono_n += 1
    # k=4 smaller certificate
    U2_4, dU2_4 = unit_tensor(2, 4)
    Ttw, dtw = twisted_z2z2(False)
    bell4 = {(0, 0, 0, 0): 1, (0, 0, 1, 1): 1, (1, 1, 0, 0): 1, (1, 1, 1, 1): 1}
    t4 = {"U2_4": (U2_4, dU2_4), "bell4": (bell4, (2, 2, 2, 2)), "tw0": (Ttw, dtw)}
    masks4 = canonical_masks(4)
    k4 = {"norm": 0, "mul": 0, "add": 0, "mono": 0, "ok": True}
    for mk in masks4:
        for nm in sorted(t4):
            T, d = t4[nm]
            if nm == "U2_4":
                k4["norm"] += 1
                k4["ok"] = k4["ok"] and cut_info_int(T, d, mk)["rank"] == 2
        for a in sorted(t4):
            Ta, da = t4[a]
            fa = cut_info_int(Ta, da, mk)["rank"]
            for b in sorted(t4):
                Tb, db = t4[b]
                fb = cut_info_int(Tb, db, mk)["rank"]
                TP, dTP = tensor_product(Ta, da, Tb, db)
                k4["mul"] += 1
                k4["ok"] = k4["ok"] and cut_info_int(TP, dTP, mk)["rank"] == fa * fb
                DS, dDS = direct_sum(Ta, da, Tb, db)
                k4["add"] += 1
                k4["ok"] = k4["ok"] and cut_info_int(DS, dDS, mk)["rank"] == fa + fb
    for nm, leg, pname, S, Sd, T, Td in restriction_pairs(t4):
        for mk in masks4:
            k4["mono"] += 1
            k4["ok"] = k4["ok"] and cut_info_int(S, Sd, mk)["rank"] <= cut_info_int(T, Td, mk)["rank"]
    return {
        "k3": {"normalization_checks": norm_n, "normalization_ok": norm_n == norm_ok,
               "multiplicativity_checks": mul_n, "multiplicativity_ok": mul_n == mul_ok,
               "additivity_checks": add_n, "additivity_ok": add_n == add_ok,
               "restriction_pairs": len(rpairs), "restriction_checks": mono_n,
               "monotonicity_ok": mono_n == mono_ok},
        "k4": k4,
        "all_ok": bool(norm_n == norm_ok and mul_n == mul_ok and add_n == add_ok
                       and mono_n == mono_ok and k4["ok"]),
    }


def k4_rank_only_tensors():
    specs = []

    def add(name, T, dims):
        specs.append((name, T, dims))

    add("diag2", *unit_tensor(2, 4))
    add("diag4", *unit_tensor(4, 4))
    add("tw0", *twisted_z2z2(False))

    def bell4(pair1, pair2):
        T = {}
        for a in range(2):
            for b in range(2):
                key = [0, 0, 0, 0]
                key[pair1[0]] = a
                key[pair1[1]] = a
                key[pair2[0]] = b
                key[pair2[1]] = b
                T[tuple(key)] = T.get(tuple(key), 0) + 1
        return clean_int(T), (2, 2, 2, 2)

    add("bell01_23", *bell4((0, 1), (2, 3)))
    add("bell02_13", *bell4((0, 2), (1, 3)))
    add("bell03_12", *bell4((0, 3), (1, 2)))
    add("T1m1", *T1_m(1))
    add("OAplus", *oa44({}))
    Ttw, dtw = twisted_z2z2(False)
    T1, d1 = T1_m(1)
    for perm in ((0, 2, 1, 3), (0, 3, 2, 1)):
        Tp, dp = permute_parties(Ttw, dtw, perm)
        add("tw0_perm_%s" % (perm,), Tp, dp)
    for perm in ((1, 0, 2, 3), (0, 3, 2, 1), (2, 1, 0, 3), (3, 1, 2, 0)):
        Tp, dp = permute_parties(T1, d1, perm)
        add("T1m1_perm_%s" % (perm,), Tp, dp)
    return specs


def rank_only_audit() -> Dict[str, object]:
    # k = 3
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    Tz = {(0, 0, 0): 1, (1, 1, 0): 1}
    prof3 = [profile_ranks_int(T, (2, 2, 2)) for T in (Tx, Ty, Tz)]
    vecs = []
    for i in range(3):
        for j in range(i + 1, 3):
            vecs.append(constraint_vector(prof3[i], prof3[j], 3))
    r3 = rank_frac(vecs)
    id_ok = all(constraint_identity_check(prof3[i], prof3[j])
                for i in range(3) for j in range(i + 1, 3))
    # k = 4
    specs = k4_rank_only_tensors()
    profs = []
    rows = []
    for name, T, dm in specs:
        pv = profile_ranks_int(T, dm)
        profs.append(pv)
        rows.append({"name": name, "dims": list(dm), "profile": list(pv)})
    distinct = sorted(set(profs))
    v4 = []
    for a in range(len(distinct)):
        for b in range(a + 1, len(distinct)):
            v = constraint_vector(distinct[a], distinct[b], 7)
            if any(x != 0 for x in v):
                v4.append(v)
    r4 = rank_frac(v4)
    return {
        "k3": {"profiles": [list(p) for p in prof3], "constraint_rank": int(r3),
               "constraint_matrix_shape": [len(vecs), 3], "full_rank": r3 == 3,
               "polynomial_identity_verified": bool(id_ok)},
        "k4": {"tensor_count": len(specs), "distinct_profiles": len(distinct),
               "constraint_matrix_shape": [len(v4), 21], "constraint_rank": int(r4),
               "full_rank": r4 == 21, "profile_rows": rows},
        "all_ok": bool(r3 == 3 and id_ok and r4 == 21 and len(distinct) >= 14),
    }


def _log2_int(r: int):
    if r <= 0 or (r & (r - 1)) != 0:
        return None
    return r.bit_length() - 1


def operation_audit() -> Dict[str, object]:
    res = {}
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    dx = (2, 2, 2)
    U2, du = unit_tensor(2, 3)
    px = profile_ranks_int(Tx, dx)
    pu = profile_ranks_int(U2, du)
    DS, dds = direct_sum(Tx, dx, U2, du)
    pds = profile_ranks_int(DS, dds)
    prod = px[0] * px[1] * px[2]
    prodb = pu[0] * pu[1] * pu[2]
    prodd = pds[0] * pds[1] * pds[2]
    # (4^(1/3)+2)^3 = 12 + 6*4^(2/3) + 12*4^(1/3); 4^(1/3) < 159/100 since 4*100^3 < 159^3
    b159 = (159 ** 3) > 4 * (100 ** 3)
    # 12 + 6*(159/100)^2 + 12*(159/100) = 462486/10000
    lhs = 12 * 10000 + 6 * 159 * 159 + 12 * 159 * 100
    res["geometric_mean"] = {
        "profiles": {"Tx": list(px), "U2": list(pu), "Tx_plus_U2": list(pds)},
        "phi_cubed": [prod, prodb, prodd],
        "159_cubed_gt_4": bool(b159),
        "bound_numerator": lhs, "bound_denominator": 10000,
        "upper_bound_lt_48": lhs < 48 * 10000,
        "additivity_fails": bool(b159 and lhs < 48 * 10000),
    }
    # pointwise max / min
    Tmax = {(0, 0, 0): 1, (1, 1, 0): 1, (2, 0, 1): 1}
    dmax = (3, 2, 2)
    pmax = profile_ranks_int(Tmax, dmax)
    Smax, dsmax = permute_parties(Tmax, dmax, (1, 0, 2))
    psmax = profile_ranks_int(Smax, dsmax)
    TP, dtp = tensor_product(Tmax, dmax, Smax, dsmax)
    ptp = profile_ranks_int(TP, dtp)
    DS2, dds2 = direct_sum(Tmax, dmax, Smax, dsmax)
    pds2 = profile_ranks_int(DS2, dds2)
    res["pointwise_max"] = {
        "profiles": {"T": list(pmax), "S": list(psmax), "product": list(ptp), "sum": list(pds2)},
        "values": [max(pmax), max(psmax), max(ptp), max(pds2)],
        "multiplicativity_fails": max(ptp) != max(pmax) * max(psmax),
        "additivity_fails": max(pds2) != max(pmax) + max(psmax),
    }
    Tmin = {(0, 0, 0): 1, (0, 1, 1): 1, (1, 2, 2): 1}
    dmin = (2, 3, 3)
    pmin = profile_ranks_int(Tmin, dmin)
    Smin, dsmin = permute_parties(Tmin, dmin, (1, 0, 2))
    psmin = profile_ranks_int(Smin, dsmin)
    TP2, dtp2 = tensor_product(Tmin, dmin, Smin, dsmin)
    ptp2 = profile_ranks_int(TP2, dtp2)
    res["pointwise_min"] = {
        "profiles": {"T": list(pmin), "S": list(psmin), "product": list(ptp2)},
        "values": [min(pmin), min(psmin), min(ptp2)],
        "multiplicativity_fails": min(ptp2) != min(pmin) * min(psmin),
    }
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    py = profile_ranks_int(Ty, (2, 2, 2))
    Txy, dxy = tensor_product(Tx, dx, Ty, (2, 2, 2))
    pxy = profile_ranks_int(Txy, dxy)
    DSxy, ddsxy = direct_sum(Tx, dx, Ty, (2, 2, 2))
    pdsxy = profile_ranks_int(DSxy, ddsxy)
    f = lambda p: p[0]
    g2 = lambda p: p[2]
    res["sum_product_convex"] = {
        "profiles": {"Tx": list(px), "Ty": list(py), "product": list(pxy), "direct_sum": list(pdsxy)},
        "convex": {
            "h_Tx": fstr(F(f(px) + g2(px), 2)), "h_Ty": fstr(F(f(py) + g2(py), 2)),
            "h_product": fstr(F(f(pxy) + g2(pxy), 2)),
            "product_of_values": fstr(F((f(px) + g2(px)) * (f(py) + g2(py)), 4)),
            "multiplicativity_fails": F(f(pxy) + g2(pxy), 2) != F((f(px) + g2(px)) * (f(py) + g2(py)), 4),
        },
        "sum": {
            "on_U2": f(pu) + g2(pu), "Tx": f(px) + g2(px), "Ty": f(py) + g2(py),
            "product": f(pxy) + g2(pxy),
            "multiplicativity_fails": f(pxy) + g2(pxy) != (f(px) + g2(px)) * (f(py) + g2(py)),
            "normalization_fails": f(pu) + g2(pu) != 2,
        },
        "product_functional": {
            "Tx": f(px) * g2(px), "Ty": f(py) * g2(py),
            "direct_sum": f(pdsxy) * g2(pdsxy),
            "additivity_fails": f(pdsxy) * g2(pdsxy) != f(px) * g2(px) + f(py) * g2(py),
            "normalization_fails": f(pu) * g2(pu) != 2,
        },
    }
    # inverse: (pi x pi x pi) M_2 = <2>_3
    M2, dm2 = matmul_tensor(2, 2, 2)
    pi_map = [[1, 0, 0, 0], [0, 0, 0, 1]]
    Sres, dres = apply_maps(M2, dm2, [pi_map, pi_map, pi_map])
    U2t, dU2t = unit_tensor(2, 3)
    rS = cut_info_int(Sres, dres, 1)["rank"]
    rT = cut_info_int(M2, dm2, 1)["rank"]
    res["inverse"] = {
        "restriction_verified": Sres == U2t,
        "rank_S": rS, "rank_T": rT,
        "inverse_S": fstr(F(1, rS)), "inverse_T": fstr(F(1, rT)),
        "monotonicity_fails": (Sres == U2t) and F(1, rS) > F(1, rT),
    }
    return res


# ---------------------------------------------------------------------------
# IV. Recomputation: algebra functionals, finite-value witnesses, pairs
# ---------------------------------------------------------------------------


def algebra_functionals_audit() -> Dict[str, object]:
    C2, dC2 = unit_tensor(2, 3)
    C3, dC3 = unit_tensor(3, 3)
    C6, dC6 = unit_tensor(6, 3)
    M2, dM2 = matmul_tensor(2, 2, 2)
    M4, dM4 = matmul_tensor(4, 4, 4)
    tpC, _ = tensor_product(C2, dC2, C3, dC3)
    tpM, dM = tensor_product(M2, dM2, M2, dM2)

    def bit_perm(idx: int) -> int:
        i1 = (idx >> 3) & 1
        j1 = (idx >> 2) & 1
        i2 = (idx >> 1) & 1
        j2 = idx & 1
        return (i1 << 3) | (i2 << 2) | (j1 << 1) | j2

    P = [[0] * 16 for _ in range(16)]
    for old in range(16):
        P[bit_perm(old)][old] = 1
    permuted, _ = apply_maps(tpM, dM, [P, P, P])
    m2m2_is_m4 = permuted == M4
    c2c3_is_c6 = tpC == C6
    pi_map = [[1, 0, 0, 0], [0, 0, 0, 1]]
    Sres, dres = apply_maps(M2, dM2, [pi_map, pi_map, pi_map])
    U2, dU2 = unit_tensor(2, 3)
    mono_witness = Sres == U2

    def AS(dim, t):
        return 2 * dim - t

    as_vals = {"C^2": AS(2, 2), "C^3": AS(3, 3), "M_2": AS(4, 1), "M_4": AS(16, 1)}
    return {
        "t_blocks": {
            "values": {"C^2": 2, "C^3": 3, "M_2": 1, "M_4": 1},
            "tensor_identity_C2xC3_is_C6": bool(c2c3_is_c6),
            "tensor_identity_M2xM2_is_M4": bool(m2m2_is_m4),
            "additivity_samples": {"C^2_plus_C^3": [2 + 3, 5], "M_2_plus_M_2": [1 + 1, 2]},
            "multiplicativity_samples": {"C^2xC^3": [2 * 3, 6], "M_2xM_2": [1 * 1, 1]},
            "monotonicity_witness_S_le_T": bool(mono_witness),
            "t_S": 2, "t_T": 1,
            "monotonicity_fails": bool(mono_witness and 2 > 1),
        },
        "alder_strassen": {
            "values": as_vals,
            "AS_M4_vs_7_squared": [as_vals["M_4"], as_vals["M_2"] * as_vals["M_2"]],
            "multiplicativity_fails": as_vals["M_4"] != as_vals["M_2"] * as_vals["M_2"],
            "additivity_samples": {"C^2_plus_C^3": [AS(5, 5), as_vals["C^2"] + as_vals["C^3"]],
                                   "M_2_plus_M_2": [AS(8, 2), as_vals["M_2"] + as_vals["M_2"]]},
            "normalization_Cr": [AS(r, r) for r in (1, 2, 3)],
        },
        "sum_of_block_degrees": {
            "values": {"C^2": 2, "C^3": 3, "M_2": 2, "M_4": 4},
            "multiplicativity_M2xM2": [2 * 2, 4],
            "multiplicativity_C2xC3": [2 * 3, 6],
            "S_M2": 2,
            "obstruction_against_Q_tilde_M2": 4,
            "obstruction_note": "if S were restriction-monotone, an extension yields a spectral point with phi(M_2)=2 < Q~(M_2)=4",
        },
        "all_ok": bool(c2c3_is_c6 and m2m2_is_m4 and mono_witness),
    }


def finite_value_audit() -> Dict[str, object]:
    res = {}
    U24, dU24 = unit_tensor(2, 4)
    pU = profile_int(U24, dU24)
    res["unit_U2_4"] = {"ranks": [c["rank"] for c in pU], "flat": [c["flat"] for c in pU],
                        "all_rank2_flat": all(c["rank"] == 2 and c["flat"] for c in pU)}
    W, dW = w_tensor()
    pW = profile_int(W, dW)
    sup = sorted(W.keys())
    antichain = True
    for i in range(len(sup)):
        for j in range(i + 1, len(sup)):
            a, b = sup[i], sup[j]
            if all(a[t] <= b[t] for t in range(3)) or all(b[t] <= a[t] for t in range(3)):
                antichain = False
    # eps-expansion certificate
    coeffs = {}
    for key in product((0, 1), repeat=3):
        deg = sum(key)
        arr = [0, 0, 0, 0]
        arr[deg] = 1
        coeffs[key] = arr
    coeffs[(0, 0, 0)][0] -= 1
    c1 = {k: v[1] for k, v in coeffs.items() if v[1]}
    res["W"] = {
        "profile_ranks": [c["rank"] for c in pW],
        "profile_flat": [c["flat"] for c in pW],
        "support": [list(x) for x in sup],
        "antichain": bool(antichain),
        "eps0_zero": all(v[0] == 0 for v in coeffs.values()),
        "eps1_equals_W": c1 == W,
        "eps2_support": sorted([list(k) for k, v in coeffs.items() if v[2]]),
        "eps3_support": sorted([list(k) for k, v in coeffs.items() if v[3]]),
        "cube_lower": (1889 ** 3) * 4 < 27 * (1000 ** 3),
        "cube_upper": (1890 ** 3) * 4 > 27 * (1000 ** 3),
        "nineteen_tenths_gt_27_4": (19 ** 3) * 4 > 27 * (10 ** 3),
        "nineteen_tenths_lt_8": (19 ** 3) < 8 * (10 ** 3),
    }
    M2, dM2 = matmul_tensor(2, 2, 2)
    pM = profile_int(M2, dM2)
    res["M_2"] = {"profile_ranks": [c["rank"] for c in pM],
                  "profile_flat": [c["flat"] for c in pM],
                  "all_rank4_flat": all(c["rank"] == 4 and c["flat"] for c in pM)}
    # ALP T_{p,q} witness
    p, q = 36, 25
    Tpq, dTpq = T_pq(p, q)
    pp = profile_int(Tpq, dTpq)
    rhs_lo, rhs_hi = 519, 520
    r1_lo = (rhs_lo ** 25) < (6 ** 23) * (100 ** 25)
    r1_hi = (6 ** 23) * (100 ** 25) < (rhs_hi ** 25)
    r2_lo = (568 ** 25) < (5 ** 27) * (100 ** 25)
    r2_hi = (5 ** 27) * (100 ** 25) < (569 ** 25)
    prior_p, prior_q = 3 ** 12, 2 ** 12
    res["ALP_Tpq"] = {
        "p": p, "q": q,
        "dims": list(dTpq),
        "support_size": len(Tpq),
        "profile_ranks": [c["rank"] for c in pp],
        "profile_flat_masks": [c["mask"] for c in pp if c["flat"]],
        "balanced": balanced_int(Tpq, dTpq),
        "condition_min_gt_2_sqrt_sum": min(p, q) > 2 * (6 + 5),
        "min_p_q": min(p, q), "two_sqrt_sum": 2 * (6 + 5),
        "root1_interval": [bool(r1_lo), bool(r1_hi)],
        "root2_interval": [bool(r2_lo), bool(r2_hi)],
        "upper_bound_sum_lt_11": F(1089, 100) < 11,
        "acr_upper_lt_22": bool(r1_hi and r2_hi and F(1089, 100) < 11),
        "quantum_class_min": 2 * (6 + 5),
        "prior_witness": {
            "p": prior_p, "q": prior_q,
            "sqrt_p": 729, "sqrt_q": 64,
            "quantum_min": 2 * (729 + 64),
            "value_at_rho_one_third": 2 * (81 + 256),
            "condition": min(prior_p, prior_q) > 2 * (729 + 64),
        },
    }
    res["all_ok"] = bool(res["unit_U2_4"]["all_rank2_flat"] and res["M_2"]["all_rank4_flat"]
                         and res["W"]["eps1_equals_W"] and res["W"]["cube_lower"]
                         and res["W"]["cube_upper"] and res["ALP_Tpq"]["acr_upper_lt_22"])
    return res


def pair_evaluations_audit() -> Dict[str, object]:
    pairs = []
    d4, dim3 = unit_tensor(4, 3)
    m2, dimm2 = matmul_tensor(2, 2, 2)
    pairs.append(("Delta_4_vs_M_2", ("Delta_4", d4, dim3), ("M_2", m2, dimm2)))
    oap, dimoa = oa44({})
    oam, _ = oa44({(0, 0): -1})
    pairs.append(("OA_plus_vs_OA_minus", ("OA_plus", oap, dimoa), ("OA_minus", oam, dimoa)))
    mulD, invD, _ = group_d4()
    mulQ, invQ, _ = group_q8()
    TD, dTD = group_tensor(mulD, invD)
    TQ, dTQ = group_tensor(mulQ, invQ)
    pairs.append(("D4_vs_Q8", ("D4", TD, dTD), ("Q8", TQ, dTQ)))
    for m in (1, 2):
        T1, d1 = T1_m(m)
        T2, d2 = T2_m(m)
        pairs.append(("T1_m%d_vs_T2_m%d" % (m, m), ("T1", T1, d1), ("T2", T2, d2)))
    Ttw0, dtw = twisted_z2z2(False)
    Ttw1, _ = twisted_z2z2(True)
    pairs.append(("Twisted_Z2xZ2", ("T_trivial_cocycle", Ttw0, dtw),
                  ("T_nondegenerate_cocycle", Ttw1, dtw)))
    out = []
    for nm, (na, TA, da), (nb, TB, db) in pairs:
        pA = profile_int(TA, da)
        pB = profile_int(TB, db)
        k = len(da)
        ranks = [c["rank"] for c in pA]
        all_flat = all(c["flat"] for c in pA)
        exps = {}
        if all(_log2_int(r) is not None for r in ranks):
            m = len(ranks)
            exps["uniform_all"] = fstr(F(sum(_log2_int(r) for r in ranks), m))
            full = (1 << k) - 1
            sing_masks = [1 if i == 0 else (full ^ (1 << i)) for i in range(k)]
            sing_ranks = [c["rank"] for c in pA if c["mask"] in sing_masks]
            if all(_log2_int(r) is not None for r in sing_ranks):
                exps["singleton_uniform"] = fstr(F(sum(_log2_int(r) for r in sing_ranks), len(sing_ranks)))
            if k == 4:
                pair_masks = [3, 5, 9]
                pr = [c["rank"] for c in pA if c["mask"] in pair_masks]
                if len(pr) == 3 and all(_log2_int(r) is not None for r in pr):
                    exps["crossing_pairs_uniform"] = fstr(F(sum(_log2_int(r) for r in pr), 3))
        out.append({
            "pair": nm,
            "k": k,
            "dims_A": list(da),
            "dims_B": list(db),
            "profile_equal": profiles_equal_int(pA, pB),
            "balanced_A": balanced_int(TA, da),
            "balanced_B": balanced_int(TB, db),
            "all_flat": all_flat,
            "all_maximal_rank": all(c["max_rank"] for c in pA),
            "ranks": ranks,
            "max_cut_rank": max(ranks),
            "support_A": len(TA),
            "exponents": exps,
        })
    return {"pairs": out, "all_profiles_equal": all(p["profile_equal"] for p in out),
            "all_balanced": all(p["balanced_A"] and p["balanced_B"] for p in out)}


def collapse_audit() -> Dict[str, object]:
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    Ty = {(0, 0, 0): 1, (1, 0, 1): 1}
    W, dW = w_tensor()
    M2, dM2 = matmul_tensor(2, 2, 2)
    tests = [("Tx", Tx, (2, 2, 2)), ("Ty", Ty, (2, 2, 2)), ("W", W, dW), ("M2", M2, dM2)]
    n = ok = 0
    for na, Ta, da in tests:
        for nb, Tb, db in tests:
            TP, dTP = tensor_product(Ta, da, Tb, db)
            for mk in canonical_masks(3):
                lhs = cut_info_int(TP, dTP, mk)["rank"]
                rhs = cut_info_int(Ta, da, mk)["rank"] * cut_info_int(Tb, db, mk)["rank"]
                ok += int(lhs == rhs)
                n += 1
    T0, d0 = twisted_z2z2(False)
    T1, d1 = twisted_z2z2(True)
    sq0, dsq0 = tensor_product(T0, d0, T0, d0)
    sq1, dsq1 = tensor_product(T1, d1, T1, d1)
    r0 = max(c["rank"] for c in profile_int(sq0, dsq0))
    r1 = max(c["rank"] for c in profile_int(sq1, dsq1))
    return {
        "cut_rank_multiplicativity_checks": n,
        "cut_rank_multiplicativity_ok": n == ok,
        "twisted_square_support": [len(sq0), len(sq1)],
        "twisted_square_max_cut_rank": [r0, r1],
        "twisted_square_crossing_16_squared": 16 * 16,
        "twisted_square_ranks_equal_256": r0 == 256 and r1 == 256,
    }


# ---------------------------------------------------------------------------
# V. Isospectral post-remediation correction + target artifact / static audit
# ---------------------------------------------------------------------------

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANE = "round17_wave4_audit"
OWNER = "round17-wave4-audit"
ROUND = 17
PREFIX = "R17W4AUD-"
AUDITED_HEAD = "0a5948dab1d4ff5e84e04e8d6cf0345caed048ff"
COMMAND = "python3 -m experiments.round17_wave4_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_wave4_audit.py"
TARGET_LANES = ("round17_fourparty_nonflat", "round17_spectral_exotic")
EXTRA_LANES = ("round17_isospectral",)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_path(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def isospectral_correction_audit() -> Dict[str, object]:
    base = ROOT / "experiments" / "round17_isospectral"
    claims_text = (base / "claims.tsv").read_text(encoding="utf-8")
    row12 = None
    for ln in claims_text.splitlines():
        parts = ln.split("\t")
        if parts and parts[0].strip() == "12":
            row12 = parts
            break
    res = json.loads((base / "data" / "results.json").read_text(encoding="utf-8"))
    tw = res.get("twisted_family", {})
    notes_text = (base / "notes.md").read_text(encoding="utf-8")
    # recomputation
    Ttriv = twisted_tensor(cocycle_trivial)
    Talt = twisted_tensor(cocycle_alternating)
    Tpaul = twisted_tensor(cocycle_pauli)
    fmap = {a: F(-1) if (bits2(a)[0] * bits2(a)[1]) & 1 else F(1) for a in range(4)}
    cob = all((F(-1) if cocycle_alternating(a, b) else F(1)) == fmap[a] * fmap[b] * fmap[a ^ b]
              for a in range(4) for b in range(4))
    diag = [(fmap[a], F(0)) for a in range(4)]
    mapped = apply_diag(Ttriv, [diag, diag, diag, [(F(1), F(0))] * 4])
    alg_alt = twisted_algebra(cocycle_alternating)
    alg_paul = twisted_algebra(cocycle_pauli)
    pt_triv = pt01_invariant(Ttriv, (4, 4, 4, 4), want_charpoly=False)
    pt_paul = pt01_invariant(Tpaul, (4, 4, 4, 4), want_charpoly=False)
    p_triv = labelled_profile_gauss(Ttriv, (4, 4, 4, 4))
    ranks_committed = {k: v[0] for k, v in tw.get("trivial_canonical_profile", {}).items()}
    ranks_mine = {k: p_triv[k]["rank"] for k in ranks_committed}
    return {
        "claim_row_12_present": row12 is not None,
        "claim_states_coboundary_and_C4": bool(row12 and "coboundary" in row12[1] and "C^4" in row12[1]),
        "claim_states_corrects_prior_M2_label": bool(row12 and "corrects the prior M_2(C) label" in row12[1]),
        "claim_states_pauli_separate_class": bool(row12 and "Pauli cocycle is a different non-LU class" in row12[1]),
        "results_cocycle_algebra_string": tw.get("cocycle_algebra"),
        "results_states_C4_and_coboundary": bool(
            "C^4" in str(tw.get("cocycle_algebra", "")) and "coboundary" in str(tw.get("cocycle_algebra", ""))),
        "results_honest_note_correction": "corrects the alternating-cocycle algebra label from M_2(C) to C^4" in str(tw.get("honest_note", "")),
        "notes_mention_correction": bool("coboundary" in notes_text and "corrected by Wave-4" in notes_text
                                        and "NOT `M_2(C)`" in notes_text),
        "committed_profiles_equal": bool(tw.get("complete_labelled_profiles_equal")),
        "committed_eq21": [tw.get("eq21_invariant_trivial"), tw.get("eq21_invariant_cocycle")],
        "committed_eq21_separates": bool(tw.get("eq21_separates")),
        "committed_ranks_match_recomputed": ranks_committed == ranks_mine,
        "committed_ranks": ranks_committed,
        "recomputed_coboundary": bool(cob),
        "recomputed_diagonal_LU_map": mapped == Talt,
        "recomputed_alternating_algebra": alg_alt["algebra_type"],
        "recomputed_pauli_algebra": alg_paul["algebra_type"],
        "recomputed_pt_ranks_trivial_pauli": [pt_triv["rank"], pt_paul["rank"]],
        "all_ok": bool(row12 is not None and cob and mapped == Talt
                       and alg_alt["algebra_type"] == "C^4"
                       and alg_paul["algebra_type"] == "M_2(C)"
                       and pt_triv["rank"] == 4 and pt_paul["rank"] == 16
                       and ranks_committed == ranks_mine
                       and tw.get("complete_labelled_profiles_equal") is True
                       and tw.get("eq21_separates") is False),
    }


ALLOWED_STATUSES = {"proved", "refuted", "conjectural", "independently reproduced",
                    "numerically supported"}


def claim_schema_audit(lane: str) -> Dict[str, object]:
    base = ROOT / "experiments" / lane
    text = (base / "claims.tsv").read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    header = lines[0].split("\t")
    rows = [ln.split("\t") for ln in lines[1:]]
    ids = [r[0] for r in rows]
    bad_cols = sum(1 for r in rows if len(r) != len(header))
    statuses = {}
    owners = set()
    rounds = set()
    for r in rows:
        if len(r) > 3:
            statuses[r[2]] = statuses.get(r[2], 0) + 1
        if len(r) > 7:
            owners.add(r[7])
        if len(r) > 8:
            rounds.add(r[8])
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    return {
        "row_count": len(rows),
        "header": header,
        "header_columns": len(header),
        "unique_ids": len(set(ids)) == len(ids),
        "id_sample": ids[:2] + ids[-1:],
        "id_prefix_pattern": "prefixed" if ids and ids[0].startswith("R17") else "bare",
        "malformed_rows": bad_cols,
        "statuses": statuses,
        "statuses_allowed": all(s in ALLOWED_STATUSES for s in statuses),
        "owners": sorted(owners),
        "rounds": sorted(rounds),
        "manifest_claim_count": manifest.get("claim_count"),
        "manifest_claim_count_matches": manifest.get("claim_count") == len(rows),
        "manifest_prefix": manifest.get("prefix"),
    }


FORBIDDEN_MODULES = {"random", "time", "datetime", "secrets", "uuid", "numpy", "scipy", "pandas"}


def static_audit_files(paths: Sequence[Path]) -> Dict[str, object]:
    float_lits = []
    complex_lits = []
    forbidden_imports = []
    sibling_imports = []
    imports = set()
    for p in paths:
        src = p.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                if isinstance(node.value, float):
                    float_lits.append("%s:%d" % (p.name, node.lineno))
                if isinstance(node.value, complex):
                    complex_lits.append("%s:%d" % (p.name, node.lineno))
            if isinstance(node, ast.Import):
                for al in node.names:
                    imports.add(al.name.split(".")[0])
                    if al.name.split(".")[0] in FORBIDDEN_MODULES:
                        forbidden_imports.append("%s:%s" % (p.name, al.name))
            if isinstance(node, ast.ImportFrom):
                mod = (node.module or "")
                imports.add(mod.split(".")[0])
                if mod.split(".")[0] in FORBIDDEN_MODULES:
                    forbidden_imports.append("%s:%s" % (p.name, mod))
                if mod.startswith("experiments.round17_") and not mod.startswith("experiments.round17_wave4_audit"):
                    sibling_imports.append("%s:%s" % (p.name, mod))
    return {
        "files_scanned": [p.name for p in paths],
        "float_literals": float_lits,
        "complex_literals": complex_lits,
        "forbidden_imports": forbidden_imports,
        "sibling_imports": sibling_imports,
        "imports": sorted(imports),
        "ok": not float_lits and not complex_lits and not forbidden_imports,
    }


def target_lanes_audit() -> Dict[str, object]:
    out = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        rpath = base / manifest.get("results_file", "results.json")
        results_sha = sha256_path(rpath)
        src_hashes = {}
        mismatches = []
        for key in ("source_sha256", "source_files"):
            grp = manifest.get(key)
            if isinstance(grp, dict):
                for name, want in grp.items():
                    want_s = want["sha256"] if isinstance(want, dict) else want
                    p = ROOT / name
                    if not p.exists():
                        p = base / name
                    if not p.exists():
                        mismatches.append(name + ":missing")
                        continue
                    got = sha256_path(p)
                    src_hashes[name] = got
                    if got != want_s:
                        mismatches.append(name + ":hash")
        py_files = sorted(base.glob("*.py"))
        out[lane] = {
            "results_sha256": results_sha,
            "manifest_results_sha256": manifest.get("results_sha256"),
            "results_match_manifest": results_sha == manifest.get("results_sha256"),
            "results_bytes": rpath.stat().st_size,
            "manifest_results_bytes": manifest.get("results_bytes"),
            "source_hash_count": len(src_hashes),
            "source_hash_mismatches": mismatches,
            "all_source_hashes_match": not mismatches,
            "static": static_audit_files(py_files),
            "claim_schema": claim_schema_audit(lane),
        }
    return out
