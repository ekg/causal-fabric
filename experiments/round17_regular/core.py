"""Round-17 lane `regular`: regularised asymptotic spectral regions M^∞,
spectral-point determination, and matched-spectrum obstructions for connected
four-party and additive CA-spacetime families.

Owner: `round17-regular`.  Claim prefix: `R17REG-`.  Owned paths:
`experiments/round17_regular/`, `tests/test_round17_regular.py`.

All computations are exact: integers, ``fractions.Fraction``, GF(2) bit-masks,
exact prime-factor symbolic logarithms, and the Gaussian rationals Q(i) for the
explicit local-unitary equivalence certificate.  There is no floating point,
no randomness, no wall clock and no sibling-lane import.  Bounded exact checks
support proofs and never replace them.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Startup web-search provenance (required by the Round-17 brief)
# ---------------------------------------------------------------------------

WEB_SEARCH_STARTUP = {
    "tool": "web_search",
    "query": ("quantum resource theories asymptotic restriction multinomial "
              "tensor power closure monotone"),
    "response_id": "my08xuk2ualsf6",
    "provider": "openai",
    "primary_source_used": "arXiv:1709.07851v3 (Christandl-Vrana-Zuiddam)",
    "fetch_response_id": "my08ykxpaedz24",
    "fetch_url": "https://ar5iv.labs.arxiv.org/html/1709.07851",
}

CAPS = {
    "bipartite_tensors_matrix_size_max": 3,
    "root_scale_t_max": 2,
    "tripartite_local_dim_max": 3,
    "four_party_group_order_max": 8,
    "oa_order_max": 4,
    "rule150_ring_N": 5,
    "minimal_depth_rule150_N": 5,
    "minimal_depth_exhaustive_T_max": 2,
    "all_rule_count": 256,
    "anticahain_scan_n_max": 4,
}

# ---------------------------------------------------------------------------
# Exact linear algebra over Q
# ---------------------------------------------------------------------------


def mat_mul(A: Sequence[Sequence[Fraction]],
            B: Sequence[Sequence[Fraction]]) -> List[List[Fraction]]:
    n, k, m = len(A), len(A[0]), len(B[0])
    C = [[Fraction(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(m):
                if Bt[j]:
                    Ci[j] += a * Bt[j]
    return C


def mat_add(A, B, scale_B: Fraction = Fraction(1)):
    return [[A[i][j] + scale_B * B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_identity(n: int) -> List[List[Fraction]]:
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def mat_trace(A) -> Fraction:
    return sum((A[i][i] for i in range(len(A))), Fraction(0))


def rank_Q(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix or not matrix[0]:
        return 0
    A = [[Fraction(v) for v in row] for row in matrix]
    rows, cols = len(A), len(A[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [v / pv for v in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == rows:
            break
    return r


def charpoly_fraction(M: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Characteristic polynomial det(x I - M) via Faddeev-LeVerrier over Q.

    Returns coefficients [1, c1, ..., cn] of x^n + c1 x^{n-1} + ... + cn.
    """
    n = len(M)
    A = [[Fraction(v) for v in row] for row in M]
    coeffs = [Fraction(1)]
    B = mat_identity(n)
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        tr = mat_trace(AB)
        c = -tr / k
        coeffs.append(c)
        B = mat_add(AB, mat_identity(n), c)
    return coeffs


# ---------------------------------------------------------------------------
# Tensors, partial traces, bipartition spectral profiles
# ---------------------------------------------------------------------------


Tensor = Dict[Tuple[int, ...], Fraction]


def clean_tensor(T: Tensor) -> Tensor:
    return {k: Fraction(v) for k, v in T.items() if v != 0}


def tensor_norm_sq(T: Tensor) -> Fraction:
    return sum((v * v for v in T.values()), Fraction(0))


def partial_trace(T: Tensor, dims: Sequence[int],
                  A: Sequence[int]) -> List[List[Fraction]]:
    """Unnormalised partial trace Tr_{A^c} |T><T| with row/col basis A."""
    n = len(dims)
    A = tuple(sorted(A))
    B = tuple(i for i in range(n) if i not in A)
    # map basis tuple on A / B to index
    dA = 1
    for i in A:
        dA *= dims[i]
    dB = 1
    for i in B:
        dB *= dims[i]
    rho = [[Fraction(0) for _ in range(dA)] for _ in range(dA)]
    # enumerate nonzero entries; accumulate over B via dict per row
    accum: Dict[Tuple[int, int, Tuple[int, ...]], Fraction] = {}
    # For each pair of nonzero indices sharing same B coordinate
    # Build index maps
    def idx_A(vec, idxs):
        v = 0
        for i, d in zip(idxs, [dims[j] for j in idxs]):
            v = v * d + vec[i]
        return v

    byB: Dict[Tuple[int, ...], List[Tuple[int, Fraction]]] = {}
    for k, val in T.items():
        b = tuple(k[i] for i in B)
        a_idx = idx_A(k, A)
        byB.setdefault(b, []).append((a_idx, val))
    for entries in byB.values():
        for a1, v1 in entries:
            for a2, v2 in entries:
                rho[a1][a2] += v1 * v2
    return rho


def spectrum_summary(T: Tensor, dims: Sequence[int], A: Sequence[int],
                     want_charpoly: bool = False) -> dict:
    rho = partial_trace(T, dims, A)
    tr = mat_trace(rho)
    if tr == 0:
        raise ValueError("zero tensor")
    dA = len(rho)
    r = rank_Q(rho)
    # flatness check on unnormalised rho: r * rho^2 = tr * rho
    rho2 = mat_mul(rho, rho)
    flat = all(r * rho2[i][j] == tr * rho[i][j]
               for i in range(dA) for j in range(dA))
    out = {
        "cut": list(A),
        "dim_A": dA,
        "rank": r,
        "flat": bool(flat),
        "nonzero_count": r,
        "zero_multiplicity": dA - r,
        "trace": str(tr),
    }
    if flat and r > 0:
        # eigenvalues of normalized rho are all 1/r
        out["eigenvalue"] = str(Fraction(1, r))
        out["spectrum"] = [(str(Fraction(1, r)), r)]
    if want_charpoly:
        cp = charpoly_fraction([[rho[i][j] / tr for j in range(dA)]
                                for i in range(dA)])
        out["charpoly"] = [str(c) for c in cp]
        if not flat:
            out["spectrum"] = None
    return out


def complete_profile(T: Tensor, dims: Sequence[int],
                     want_charpoly: bool = False) -> Dict[Tuple[int, ...], dict]:
    n = len(dims)
    prof = {}
    for mask in range(1, (1 << n) - 1):
        A = tuple(i for i in range(n) if (mask >> i) & 1)
        prof[A] = spectrum_summary(T, dims, A, want_charpoly=want_charpoly)
    return prof


def profile_signature(prof: Dict[Tuple[int, ...], dict]) -> dict:
    return {str(k): {key: v for key, v in val.items()
                     if key not in ("cut", "trace")}
            for k, val in prof.items()}


def profiles_equal(T: Tensor, dT: Sequence[int], S: Tensor,
                   dS: Sequence[int], want_charpoly: bool = True) -> bool:
    pT = complete_profile(T, dT, want_charpoly=want_charpoly)
    pS = complete_profile(S, dS, want_charpoly=want_charpoly)
    return profile_signature(pT) == profile_signature(pS)


def strict_diag_tensor(d: int, parties: int) -> Tuple[Tensor, Tuple[int, ...]]:
    T = {}
    for i in range(d):
        T[tuple([i] * parties)] = Fraction(1)
    return T, tuple([d] * parties)


def bipartite_from_matrix(M: Sequence[Sequence[Fraction]]):
    d1 = len(M)
    d2 = len(M[0])
    T = {}
    for i in range(d1):
        for j in range(d2):
            if M[i][j]:
                T[(i, j)] = Fraction(M[i][j])
    return T, (d1, d2)


def apply_local_filters(T: Tensor, dims: Sequence[int],
                        Gs: Sequence[Sequence[Sequence[Fraction]]]) -> Tuple[Tensor, Tuple[int, ...]]:
    """Apply local maps G_i (new dim x old dim) to every leg."""
    n = len(dims)
    new_dims = []
    # iterate over nonzero entries and distribute
    out: Tensor = {}
    # recursive expansion
    entries = list(T.items())

    def rec(entry_idx: int, new_key: List[int], coeff: Fraction):
        if entry_idx == len(entries):
            key = tuple(new_key)
            out[key] = out.get(key, Fraction(0)) + coeff
            return
        key_old, val = entries[entry_idx]
        # expand leg by leg for this entry is awkward; instead handle all legs at once
    # do direct nested product over legs using dynamic programming over entries
    # For each entry, build list of (new_tuple, coeff_part)
    for key, val in entries:
        choices = [[(a, Gs[leg][a][key[leg]])
                    for a in range(len(Gs[leg])) if Gs[leg][a][key[leg]] != 0]
                   for leg in range(n)]
        cur = {(): val}
        for leg in range(n):
            nxt: Dict[Tuple[int, ...], Fraction] = {}
            for tup, c in cur.items():
                for a, w in choices[leg]:
                    nxt[tup + (a,)] = nxt.get(tup + (a,), Fraction(0)) + c * w
            cur = nxt
        for tup, c in cur.items():
            if c:
                out[tup] = out.get(tup, Fraction(0)) + c
    return clean_tensor(out), tuple(len(Gs[i]) for i in range(n))


# ---------------------------------------------------------------------------
# Exact symbolic logarithms (for entropies)
# ---------------------------------------------------------------------------


def _factor_int(n: int) -> Dict[int, int]:
    fac: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            fac[d] = fac.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        fac[n] = fac.get(n, 0) + 1
    return fac


def log2_rational(q: Fraction) -> Dict[int, Fraction]:
    """Return dict prime -> exponent giving log2(q) = sum exp_p log2(p)."""
    if q <= 0:
        raise ValueError("log of nonpositive")
    fac = _factor_int(q.numerator)
    for p, e in _factor_int(q.denominator).items():
        fac[p] = fac.get(p, 0) - e
    return {p: Fraction(e) for p, e in fac.items() if e != 0}


def ent_measure(measure: Sequence[Tuple[Fraction, Fraction]]) -> Dict[int, Fraction]:
    """H = -sum_i w_i log2(atom_i) as a prime-keyed symbolic dict."""
    out: Dict[int, Fraction] = {}
    for w, atom in measure:
        if w == 0:
            continue
        lr = log2_rational(atom)
        for p, e in lr.items():
            out[p] = out.get(p, Fraction(0)) - w * e
    return {p: e for p, e in out.items() if e != 0}


def ent_scale(e: Dict[int, Fraction], s: Fraction) -> Dict[int, Fraction]:
    return {p: s * v for p, v in e.items() if s * v != 0}


def ent_equal(a: Dict[int, Fraction], b: Dict[int, Fraction]) -> bool:
    return {p: v for p, v in a.items() if v != 0} == {p: v for p, v in b.items() if v != 0}


def ent_str(e: Dict[int, Fraction]) -> str:
    if not e:
        return "0"
    parts = []
    for p in sorted(e):
        v = e[p]
        parts.append(f"({v})*log2({p})")
    return " + ".join(parts)


def rational_nth_root(q: Fraction, t: int):
    """Return exact rational t-th root of q if it exists, else None."""
    if q == 0:
        return Fraction(0)
    if q < 0:
        return None

    def iroot(n: int, k: int):
        r = int(round(n ** (1.0 / k))) if n < 10 ** 12 else int(n ** (1.0 / k))
        # integer binary search to be exact for moderate n
        lo, hi = 0, 1
        while hi ** k < n:
            hi *= 2
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if mid ** k < n:
                lo = mid
            else:
                hi = mid
        if hi ** k == n:
            return hi
        return None

    rn = iroot(q.numerator, t)
    rd = iroot(q.denominator, t)
    if rn is None or rd is None:
        return None
    return Fraction(rn, rd)


def root_measure(measure: Sequence[Tuple[Fraction, Fraction]], t: int):
    """Pushforward lambda -> lambda^{1/t}; returns None if a root is irrational."""
    out = []
    for w, atom in measure:
        r = rational_nth_root(atom, t)
        if r is None:
            return None
        out.append((w, r))
    return out


def spectrum_measure_from_spectrum(spec: Sequence[Fraction]):
    """Given nonzero eigenvalues of rho summing to 1, build measure."""
    return [(Fraction(l), Fraction(l)) for l in spec if l != 0]


# ---------------------------------------------------------------------------
# GF(2) linear algebra and additive CA transfer matrices
# ---------------------------------------------------------------------------


def rank_gf2(rows: Sequence[int]) -> int:
    basis: List[int] = []
    for r in rows:
        r = int(r)
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis)


def mat_gf2_mul(A: Sequence[int], B: Sequence[int], n: int) -> List[int]:
    """Multiply GF(2) n x n matrices stored as bit rows (bit j = entry j)."""
    out = []
    for i in range(n):
        row = 0
        ai = A[i]
        for j in range(n):
            if (ai >> j) & 1:
                row ^= B[j]
        out.append(row)
    return out


def rule150_transfer(N: int) -> List[int]:
    """GF(2) transfer matrix P = I + S + S^{-1} on the N-ring."""
    rows = []
    for i in range(N):
        m = (1 << i) | (1 << ((i - 1) % N)) | (1 << ((i + 1) % N))
        rows.append(m)
    return rows


def apply_gf2_matrix(P: Sequence[int], x: int, N: int) -> int:
    y = 0
    for i in range(N):
        if bin(P[i] & x).count("1") % 2:
            y |= 1 << i
    return y


def rank_submatrix_gf2(P: Sequence[int], row_set: Sequence[int],
                       col_set: Sequence[int]) -> int:
    rows = []
    for i in row_set:
        m = 0
        for k, j in enumerate(col_set):
            if (P[i] >> j) & 1:
                m |= 1 << k
        if m:
            rows.append(m)
    return rank_gf2(rows)


def lambda_profile_ring(P: Sequence[int], N: int) -> Dict[Tuple[int, ...], int]:
    """Matroid connectivity lambda(A) for all nonempty proper leg cuts of 2N legs.

    Leg order: 0..N-1 are x-legs, N..2N-1 are y-legs.  A = I union J.
    lambda = rank P[J, I^c] + rank P[J^c, I].
    """
    E = 2 * N
    prof = {}
    for mask in range(1, (1 << E) - 1):
        I = [j for j in range(N) if (mask >> j) & 1]
        J = [j for j in range(N) if (mask >> (N + j)) & 1]
        Ic = [j for j in range(N) if j not in I]
        Jc = [j for j in range(N) if j not in J]
        lam = rank_submatrix_gf2(P, J, Ic) + rank_submatrix_gf2(P, Jc, I)
        prof[(tuple(I), tuple(J))] = lam
    return prof


# ---------------------------------------------------------------------------
# Four-party group tensors and exact Q(i) arithmetic
# ---------------------------------------------------------------------------


class QI:
    """Exact Gaussian rational a + b i."""

    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o):
        return QI(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        return QI(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        return QI(self.a * o.a - self.b * o.b, self.a * o.b + self.b * o.a)

    def __neg__(self):
        return QI(-self.a, -self.b)

    def conj(self):
        return QI(self.a, -self.b)

    def __truediv__(self, o):
        den = o.a * o.a + o.b * o.b
        return QI((self.a * o.a + self.b * o.b) / den,
                  (self.b * o.a - self.a * o.b) / den)

    def __eq__(self, o):
        return isinstance(o, QI) and self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        return f"QI({self.a},{self.b})"


def group_abelian_z4():
    n = 4
    mul = [[(i + j) % n for j in range(n)] for i in range(n)]
    inv = [(-i) % n for i in range(n)]
    return list(range(n)), mul, inv, "Z4"


def group_abelian_z2z2():
    elems = [(0, 0), (0, 1), (1, 0), (1, 1)]
    idx = {e: i for i, e in enumerate(elems)}
    n = 4
    mul = [[idx[(elems[i][0] ^ elems[j][0], elems[i][1] ^ elems[j][1])]
            for j in range(n)] for i in range(n)]
    inv = [i for i in range(n)]  # exponent 2
    return elems, mul, inv, "Z2xZ2"


def group_z8():
    n = 8
    mul = [[(i + j) % n for j in range(n)] for i in range(n)]
    inv = [(-i) % n for i in range(n)]
    return list(range(n)), mul, inv, "Z8"


def group_d4():
    # elements (r,s), r in Z4, s in Z2; (r,s)(r',s') = (r + (-1)^s r', s+s')
    elems = [(r, s) for s in (0, 1) for r in range(4)]
    idx = {e: i for i, e in enumerate(elems)}
    n = 8
    mul = [[0] * n for _ in range(n)]
    for i, (r, s) in enumerate(elems):
        for j, (r2, s2) in enumerate(elems):
            sign = 1 if s == 0 else -1
            mul[i][j] = idx[((r + sign * r2) % 4, s ^ s2)]
    inv = [0] * n
    for i, e in enumerate(elems):
        for j in range(n):
            if mul[i][j] == idx[(0, 0)] and mul[j][i] == idx[(0, 0)]:
                inv[i] = j
                break
    return elems, mul, inv, "D4"


def group_q8():
    # {1,-1,i,-i,j,-j,k,-k}; encode (sign, unit) with unit in 0,1,2,3 = 1,i,j,k
    elems = [(s, u) for s in (1, -1) for u in range(4)]
    idx = {e: i for i, e in enumerate(elems)}
    # quaternion multiplication table units: i^2=j^2=k^2=-1, ij=k, jk=i, ki=j
    unit_mul = {
        (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
        (1, 0): (1, 1), (1, 1): (-1, 0), (1, 2): (1, 3), (1, 3): (-1, 2),
        (2, 0): (1, 2), (2, 1): (-1, 3), (2, 2): (-1, 0), (2, 3): (1, 1),
        (3, 0): (1, 3), (3, 1): (1, 2), (3, 2): (-1, 1), (3, 3): (-1, 0),
    }
    n = 8
    mul = [[0] * n for _ in range(n)]
    for i, (si, ui) in enumerate(elems):
        for j, (sj, uj) in enumerate(elems):
            sg, u = unit_mul[(ui, uj)]
            mul[i][j] = idx[(si * sj * sg, u)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == idx[(1, 0)] and mul[j][i] == idx[(1, 0)]:
                inv[i] = j
                break
    return elems, mul, inv, "Q8"


def verify_group_axioms(elems, mul, inv) -> dict:
    n = len(elems)
    e_idx = None
    for i in range(n):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(n)):
            e_idx = i
            break
    assoc = all(mul[mul[i][j]][k] == mul[i][mul[j][k]]
                for i in range(n) for j in range(n) for k in range(n))
    ident = e_idx is not None
    inv_ok = all(mul[i][inv[i]] == e_idx and mul[inv[i]][i] == e_idx for i in range(n)) if ident else False
    return {"order": n, "identity": e_idx, "associative": assoc,
            "identity_ok": ident, "inverse_ok": inv_ok,
            "all_ok": bool(assoc and ident and inv_ok)}


def conjugacy_class_count(mul, inv) -> int:
    n = len(mul)
    # inverse map
    inv_idx = {}
    for i in range(n):
        for j in range(n):
            if mul[i][j] == mul[j][i] and all(mul[mul[i][j]][k] == k and mul[k][mul[i][j]] == k for k in range(n)):
                inv_idx[i] = j
                break
    seen = set()
    classes = 0
    for g in range(n):
        if g in seen:
            continue
        cls = {mul[mul[k][g]][inv_idx[k]] for k in range(n)}
        classes += 1
        seen |= cls
    return classes


def abelian_character_table(n: int, add_mul: Sequence[Sequence[int]]) -> List[List[QI]]:
    """Characters of a cyclic group Z_n with values in Q(i) for n<=4."""
    table = []
    for k in range(n):
        row = []
        for x in range(n):
            ang = 2 * math.pi * ((k * x) % n) / n
            # exact values for n=4: 1,i,-1,-i; n=2: ±1; n=1:1
            if n == 4:
                vals = [QI(1, 0), QI(0, 1), QI(-1, 0), QI(0, -1)]
                row.append(vals[(k * x) % 4])
            elif n == 2:
                row.append(QI(1 if (k * x) % 2 == 0 else -1, 0))
            else:
                row.append(QI(1, 0))
        table.append(row)
    return table


def group_tensor_from_table(mul, inv) -> Tuple[Dict[Tuple[int, int, int, int], int], Tuple[int, int, int, int]]:
    n = len(mul)
    e_idx = None
    for i in range(n):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(n)):
            e_idx = i
            break
    T: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                abc = mul[mul[a][b]][c]
                d = inv[abc]
                T[(a, b, c, d)] = 1
    return T, (n, n, n, n)


def apply_local_filters_QI(T: Dict[Tuple[int, ...], QI],
                           Gs: Sequence[Sequence[Sequence[QI]]],
                           old_dims: Sequence[int]):
    """Apply local Q(i) maps to a tensor with coefficient dict T."""
    n = len(old_dims)
    out: Dict[Tuple[int, ...], QI] = {}
    for key, val in T.items():
        if val == QI(0, 0):
            continue
        choices = [[(a, Gs[leg][a][key[leg]])
                    for a in range(len(Gs[leg])) if Gs[leg][a][key[leg]] != QI(0, 0)]
                   for leg in range(n)]
        cur = {(): val}
        for leg in range(n):
            nxt: Dict[Tuple[int, ...], QI] = {}
            for tup, c in cur.items():
                for a, w in choices[leg]:
                    nxt[tup + (a,)] = nxt.get(tup + (a,), QI(0, 0)) + c * w
            cur = nxt
        for tup, c in cur.items():
            if c != QI(0, 0):
                out[tup] = out.get(tup, QI(0, 0)) + c
    return {k: v for k, v in out.items() if v != QI(0, 0)}


# ---------------------------------------------------------------------------
# OA / AME(4,4) tensors
# ---------------------------------------------------------------------------


def gf4_elements():
    # elements 0,1,a,a+1 represented as ints 0..3 with bits; a^2 = a+1
    # addition xor; multiplication table
    def mul(x, y):
        # carryless multiply mod x^2+x+1
        res = 0
        for i in range(2):
            if (y >> i) & 1:
                res ^= x << i
        if res & 4:
            res ^= 0b111  # x^2 = x+1
        return res & 3
    return list(range(4)), mul


def oa44_tensor(phases: Dict[Tuple[int, int], int]):
    """T = sum alpha_{i,j} |i,j,i+j,i+a j> over GF(4)."""
    elems, mul = gf4_elements()

    def add(x, y):
        return x ^ y
    # omega is element 2 (a); omega multiplication via mul
    T = {}
    for i in range(4):
        for j in range(4):
            k = add(i, j)
            l = add(i, mul(2, j))
            coeff = phases.get((i, j), 1)
            T[(i, j, k, l)] = T.get((i, j, k, l), 0) + coeff
    return {k: Fraction(v) for k, v in T.items() if v}, (4, 4, 4, 4)


# ---------------------------------------------------------------------------
# Exact Q(sqrt2, i) arithmetic for the D4 / Q8 unitary Fourier transform
# ---------------------------------------------------------------------------


class QSI:
    """Exact a + b*sqrt(2) + (c + d*sqrt(2)) i with rational entries."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = Fraction(a)
        self.b = Fraction(b)
        self.c = Fraction(c)
        self.d = Fraction(d)

    def __add__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return QSI(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return QSI(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __neg__(self):
        return QSI(-self.a, -self.b, -self.c, -self.d)

    def __mul__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        def mul2(p, q):
            return (p[0] * q[0] + 2 * p[1] * q[1], p[0] * q[1] + p[1] * q[0])
        def add2(p, q):
            return (p[0] + q[0], p[1] + q[1])
        def sub2(p, q):
            return (p[0] - q[0], p[1] - q[1])
        x, y = (self.a, self.b), (self.c, self.d)
        z, w = (o.a, o.b), (o.c, o.d)
        re = sub2(mul2(x, z), mul2(y, w))
        im = add2(mul2(x, w), mul2(y, z))
        return QSI(re[0], re[1], im[0], im[1])

    def conj(self):
        return QSI(self.a, self.b, -self.c, -self.d)

    def __eq__(self, o):
        if not isinstance(o, QSI):
            o = QSI(o)
        return (self.a, self.b, self.c, self.d) == (o.a, o.b, o.c, o.d)

    def __hash__(self):
        return hash((self.a, self.b, self.c, self.d))

    def __repr__(self):
        return f"QSI({self.a},{self.b},{self.c},{self.d})"


QSI_ZERO = QSI(0)
QSI_ONE = QSI(1)
QSI_MONE = QSI(-1)
QSI_I = QSI(0, 0, 1, 0)
QSI_HALF2 = QSI(0, Fraction(1, 4))  # 1/(2 sqrt2) = sqrt2/4


def qsi_matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[QSI_ZERO for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == QSI_ZERO:
                continue
            for j in range(m):
                if B[t][j] != QSI_ZERO:
                    out[i][j] = out[i][j] + a * B[t][j]
    return out


def qsi_dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def qsi_is_unitary(U) -> bool:
    n = len(U)
    P = qsi_matmul(qsi_dag(U), U)
    return all(P[i][j] == QSI(1 if i == j else 0) for i in range(n) for j in range(n))


def qsi_apply_tensor(T: Dict[Tuple[int, ...], QSI], Gs) -> Dict[Tuple[int, ...], QSI]:
    """Apply local QSI matrices one leg at a time (dense rectangular array)."""
    n = len(Gs)
    dims_new = [len(Gs[i]) for i in range(n)]
    dims_old = [len(Gs[i][0]) for i in range(n)]
    # generic recursive application for small n<=4
    def apply_leg(entries: Dict[Tuple[int, ...], QSI], leg: int, G):
        out: Dict[Tuple[int, ...], QSI] = {}
        for key, val in entries.items():
            old = key[leg]
            for a in range(len(G)):
                w = G[a][old]
                if w == QSI_ZERO:
                    continue
                nk = key[:leg] + (a,) + key[leg + 1:]
                out[nk] = out.get(nk, QSI_ZERO) + val * w
        return {k: v for k, v in out.items() if v != QSI_ZERO}
    cur = dict(T)
    for leg in range(n):
        cur = apply_leg(cur, leg, Gs[leg])
    return cur


def _d4_two_dim_rep(r: int, s: int):
    R = [[QSI_ZERO, QSI_MONE], [QSI_ONE, QSI_ZERO]]
    S = [[QSI_ONE, QSI_ZERO], [QSI_ZERO, QSI_MONE]]
    M = [[QSI_ONE, QSI_ZERO], [QSI_ZERO, QSI_ONE]]
    for _ in range(r):
        M = qsi_matmul(M, R)
    if s:
        M = qsi_matmul(M, S)
    return M


def _q8_two_dim_rep(sign: int, u: int):
    I2 = [[QSI_I, QSI_ZERO], [QSI_ZERO, -QSI_I]]
    J2 = [[QSI_ZERO, QSI_ONE], [QSI_MONE, QSI_ZERO]]
    K2 = qsi_matmul(I2, J2)
    base = {0: [[QSI_ONE, QSI_ZERO], [QSI_ZERO, QSI_ONE]],
            1: I2, 2: J2, 3: K2}
    M = base[u]
    if sign == -1:
        M = [[-x for x in row] for row in M]
    return M


def fourier_unitary_d4() -> List[List[QSI]]:
    elems = [(r, s) for s in (0, 1) for r in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    U = [[QSI_ZERO for _ in range(8)] for _ in range(8)]
    for ci, (eps, eta) in enumerate(chars):
        for gi, (r, s) in enumerate(elems):
            U[ci][gi] = QSI_HALF2 * QSI((eps ** r) * (eta ** s))
    for gi, (r, s) in enumerate(elems):
        M = _d4_two_dim_rep(r, s)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(Fraction(1, 2)) * M[a][b]
    return U


def fourier_unitary_q8() -> List[List[QSI]]:
    elems = [(s, u) for s in (1, -1) for u in range(4)]
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    def chi(a, b, u):
        if u == 0:
            return 1
        if u == 1:
            return a
        if u == 2:
            return b
        return a * b
    U = [[QSI_ZERO for _ in range(8)] for _ in range(8)]
    for ci, (a, b) in enumerate(chars):
        for gi, (sg, u) in enumerate(elems):
            U[ci][gi] = QSI_HALF2 * QSI(chi(a, b, u))
    for gi, (sg, u) in enumerate(elems):
        M = _q8_two_dim_rep(sg, u)
        for a in range(2):
            for b in range(2):
                U[4 + 2 * a + b][gi] = QSI(Fraction(1, 2)) * M[a][b]
    return U


def group_tensor_qsi(mul, inv) -> Dict[Tuple[int, int, int, int], QSI]:
    n = len(mul)
    T: Dict[Tuple[int, int, int, int], QSI] = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = QSI_ONE
    return T


# ---------------------------------------------------------------------------
# Section 0: conventions
# ---------------------------------------------------------------------------


def conventions_section() -> dict:
    return {
        "lane": "round17_regular",
        "owner": "round17-regular",
        "claim_prefix": "R17REG-",
        "round": 17,
        "web_search_startup": WEB_SEARCH_STARTUP,
        "fields": {
            "central_certificates": "integers, fractions.Fraction, GF(2) bit-masks, exact symbolic logarithms over Q[log2(p)] by prime factorisation, Gaussian rationals Q(i), and Q(sqrt(2),i) for the D4/Q8 Fourier transform",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
        },
        "definitions": {
            "profile": "B(T) = (Spec rho_A(T)) over all nonempty proper labeled cuts A, encoded as the family of eigenvalue measures mu_A(T) = sum_i lambda_i delta_{lambda_i} including multiplicities and labelled cut identity",
            "M(T)": "M(T) = closure{ B((A_1 (x) ... (x) A_n) T) : A_i in GL(V_i) } in the compact space of tuples of probability measures on [0,1]",
            "M^(t)(T)": "M^{(t)}(T) = M(T^{tensor t})",
            "root_map": "r_t pushes every atom lambda of an eigenvalue measure to lambda^{1/t} while keeping its probability weight lambda; total mass is preserved; r_t is continuous for the weak topology",
            "M^infty(T)": "M^infty(T) = closure_{weak} union_{t>=1} r_t(M^{(t)}(T))",
            "restriction": "S <= T iff S = (A_1 (x) ... (x) A_n) T with A_i linear maps; asymptotic restriction S <=_as T iff S^{tensor n} <= T^{tensor(n+o(n))}",
            "spectral_point": "F: tensors -> R_{>=0}, normalized F(<d>)=d, monotone under restriction, multiplicative under tensor product, additive under direct sum (CVZ arXiv:1709.07851 sec.1.2)",
            "quantum_functional": "E_theta(T) = sup_{A_i in GL} H_theta((A_1 (x)...(x)A_n)T), F_theta = 2^{E_theta}, theta in P(B) distributions on bipartitions (CVZ Def 3.15-3.16); H_theta(psi) = sum_b theta(b) H(rho_b(psi)) in bits",
        },
        "caps": CAPS,
        "observation_limit": (
            "Bounded exact computations support proofs and certify finite instances only. "
            "They never prove asymptotic or unbounded statements. All theorems are stated "
            "with explicit fields, hypotheses and quantifiers in notes.md. Sibling-lane "
            "results (balanced, ca, isospectral) are cited, not imported; no unverified "
            "external lower bound (such as omega >= 9/4) is used anywhere."
        ),
    }


# ---------------------------------------------------------------------------
# Section 1: M^infty properties and determination theorems
# ---------------------------------------------------------------------------


def m_infty_properties_section() -> dict:
    return {
        "theorems": [
            {
                "id": "R17REG-01",
                "status": "proved",
                "title": "Basic properties of M^infty",
                "statement": (
                    "For every nonzero complex tensor T the set M^infty(T) is nonempty, compact, "
                    "GL-invariant, contains M(T), and is monotone under single-copy restriction "
                    "and degeneration: S <= T or S in closure(GL.T) implies M^infty(S) subseteq M^infty(T)."
                ),
                "hypotheses": "finite-dimensional complex vector spaces; complete labeled bipartition profiles",
            },
            {
                "id": "R17REG-02",
                "status": "proved",
                "title": "Entropy scaling and quantum-functional determination",
                "statement": (
                    "For every profile B, every distribution theta on bipartitions, and every t>=1, "
                    "H_theta(r_t B) = (1/t) H_theta(B). Consequently sup_{B in M^infty(T)} H_theta(B) "
                    "= sup_{t>=1} (1/t) E_theta(T^{tensor t}) = limsup_t (1/t) E_theta(T^{tensor t}). "
                    "Hence equality M^infty(T)=M^infty(S) implies equality of this regularised quantum "
                    "functional for every theta; whenever E_theta is multiplicative on T (in particular "
                    "all singleton-supported theta in P_s(B), and all theta when n=3) the value equals "
                    "E_theta(T) itself and all CVZ quantum functionals F_theta agree on T and S."
                ),
                "hypotheses": "CVZ Def 3.15-3.16, Thm 3.30, Cor 3.31 for singleton universal spectral points; entropy in bits",
            },
            {
                "id": "R17REG-03",
                "status": "proved",
                "title": "Bipartite M^infty classification and spectral-point determination",
                "statement": (
                    "Let T be a nonzero bipartite tensor of rank r>=1. Then (i) all rank-r bipartite "
                    "tensors have the same M(T), M^infty(T) and the same value r at every spectral point; "
                    "(ii) M(T) is exactly the set of probability measures sum_{i=1}^s lambda_i delta_{lambda_i} "
                    "with s<=r and sum lambda_i=1; (iii) M^infty(T)=M^infty(S) iff rank(T)=rank(S), and "
                    "then F(T)=F(S) for every universal spectral point F. Thus for n=2 equality of "
                    "M^infty is equivalent to equality of all spectral points."
                ),
                "hypotheses": "finite-dimensional complex bipartite tensors; proof via GL x GL equivalence to <r>",
            },
            {
                "id": "R17REG-04",
                "status": "proved",
                "title": "M^infty determines diagonal unit-tensor normalization",
                "statement": (
                    "For diagonal unit tensors Delta_d = sum_{i=1}^d |i>^{tensor n} (any n>=2, d>=1), "
                    "delta_{1/d} lies in M(Delta_d) subseteq M^infty(Delta_d), while for every d'<d, "
                    "delta_{1/d} is not in M^infty(Delta_{d'}). Hence M^infty(Delta_d) determines d, "
                    "and equality M^infty(T)=M^infty(S) forces F(T)=F(S) whenever T,S are diagonal unit "
                    "tensors. In particular M^infty(Delta_2) != M^infty(Delta_3)."
                ),
                "hypotheses": "proof uses the uniform mass bound mu(I_eps) <= s(1/r+eps) < 1 for s<r",
            },
            {
                "id": "R17REG-05",
                "status": "proved",
                "title": "Conditional determination of all spectral points",
                "statement": (
                    "If every universal spectral point of complex tensors lies in the CVZ quantum simplex "
                    "(generated by the singleton quantum functionals F_theta, theta in P_s(B)), then "
                    "M^infty(T)=M^infty(S) implies F(T)=F(S) for every universal spectral point F. "
                    "Conversely, any pair with M^infty(T)=M^infty(S) and a separating universal spectral "
                    "point would exhibit a spectral point outside the quantum simplex."
                ),
                "hypotheses": "CVZ Definition 3.32 (quantum simplex) and Corollary 3.31; the quantum-simplex equality is an open conjecture, not assumed as fact",
            },
            {
                "id": "R17REG-06",
                "status": "proved",
                "title": "Strict enlargement by regularisation and non-monotonicity of M",
                "statement": (
                    "For T=Delta_2 the rooted t=2 profile from the spectrum (1/9,4/9,4/9) of "
                    "Delta_2^{tensor 2}=Delta_4 is the measure (1/9)delta_{1/3}+(8/9)delta_{2/3}, which "
                    "lies in M^infty(Delta_2) but not in M(Delta_2). Hence M(Delta_2) is a strict subset "
                    "of M^infty(Delta_2). (Conditional on cited arXiv:2503.22633v1 Thm 1.4 and "
                    "Q_tilde(MM_2)=4, M is not monotone under asymptotic restriction via Delta_4 and M_2; "
                    "whether M^infty is asymptotically monotone is left open.)"
                ),
                "hypotheses": "exact rational certificate at t=2; asymptotic monotonicity of M is conditional on the cited external theorems and is recorded as open for M^infty",
            },
        ],
        "open_questions": [
            "Q1: Does equality M^infty(T)=M^infty(S) imply equality F(T)=F(S) for all universal spectral points for n>=3? Proved for n=2 (R17REG-03); conditional on the CVZ quantum-simplex conjecture in general (R17REG-05).",
            "Q2: Is M^infty monotone under asymptotic restriction? M itself is not (conditional on arXiv:2503.22633v1 Thm 1.4/1.9); the root operation mixes levels and we do not prove or refute asymptotic monotonicity of M^infty.",
            "Q3: Does M^infty(Delta_4)=M^infty(M_2) for the balanced matched-profile pair (Delta_4,M_2)? If so, a spectral-point separator (equivalent to omega>2) would refute the quantum simplex and give an explicit counterexample to M^infty equality implying spectral-point equality.",
        ],
    }


# ---------------------------------------------------------------------------
# Section 2: bipartite exact certificates
# ---------------------------------------------------------------------------


def bipartite_regularization_section() -> dict:
    I2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    D12 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(2)]]
    N2 = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(-1)]]
    R1 = [[Fraction(1), Fraction(2)], [Fraction(2), Fraction(4)]]
    I3 = [[Fraction(1 if i == j else 0) for j in range(3)] for i in range(3)]
    tensors = {
        "Delta_2": I2,
        "diag_1_2_rank2": D12,
        "nondiag_rank2": N2,
        "rank1_outer": R1,
        "Delta_3": I3,
    }
    profile_data = {}
    for name, M in tensors.items():
        T, dims = bipartite_from_matrix(M)
        prof = complete_profile(T, dims, want_charpoly=True)
        key = (0,)
        profile_data[name] = {
            "rank_flattening": prof[key]["rank"],
            "flat": prof[key]["flat"],
            "single_cut_charpoly": prof[key].get("charpoly"),
            "eigenvalue": prof[key].get("eigenvalue"),
        }
    same_M_profiles_equal = {
        "Delta2_vs_diag_rank2_B_equal": (
            profile_data["Delta_2"]["single_cut_charpoly"]
            == profile_data["diag_1_2_rank2"]["single_cut_charpoly"]),
        "Delta2_vs_nondiag_rank2_B_equal": (
            profile_data["Delta_2"]["single_cut_charpoly"]
            == profile_data["nondiag_rank2"]["single_cut_charpoly"]),
    }
    # t=2 rooted profile witness for Delta_2
    spec = [Fraction(1, 9), Fraction(4, 9), Fraction(4, 9)]
    measure = spectrum_measure_from_spectrum(spec)
    rooted = root_measure(measure, 2)
    mu = {}
    for w, a in rooted:
        mu[a] = mu.get(a, Fraction(0)) + w
    mu_list = sorted((str(a), str(w)) for a, w in mu.items())
    # membership in M(Delta_2): a profile measure has atoms equal to weights
    # and at most 2 distinct nonzero eigenvalues; support {1/3,2/3} would need
    # weights 1/3 and 2/3, not 1/9 and 8/9.
    mu_in_M_Delta2 = False
    if len(mu) == 2:
        # candidate spectrum would have to equal the atoms, with same multiplicities
        # weights are sums of atoms; exact check impossible since atoms not equal weights
        mu_in_M_Delta2 = all(mu[a] == a for a in mu)
    # entropy scaling witness: spectrum (1/25,4/25,4/25,16/25), sqrt roots rational
    spec2 = [Fraction(1, 25), Fraction(4, 25), Fraction(4, 25), Fraction(16, 25)]
    m2 = spectrum_measure_from_spectrum(spec2)
    r2 = root_measure(m2, 2)
    ent_m2 = ent_measure(m2)
    ent_r2 = ent_measure(r2)
    scaling_ok = ent_equal(ent_r2, ent_scale(ent_m2, Fraction(1, 2)))
    # unit tensor separation Delta_2 vs Delta_3
    delta3_prof = complete_profile(*strict_diag_tensor(3, 2), want_charpoly=True)
    # delta_{1/3} is the profile measure of Delta_3
    # mass bound for M^infty(Delta_2): s=2, r=3, eps=1/12
    r_target = Fraction(1, 3)
    eps = Fraction(1, 12)
    c_bound = 2 * (r_target + eps)  # = 5/6 < 1
    separation = {
        "delta_1_3_in_M_Delta3": delta3_prof[(0,)]["flat"] and delta3_prof[(0,)]["rank"] == 3,
        "s": 2,
        "target_atom": str(r_target),
        "epsilon": str(eps),
        "interval": [str(r_target - eps), str(r_target + eps)],
        "mass_bound_factor": str(c_bound),
        "mass_bound_strictly_less_than_1": c_bound < 1,
        "bound_derivation": "any rooted profile from M(Delta_2^{tensor t}) has at most 2^t nonzero eigenvalues; mass in [1/4,5/12] <= 2^t*(5/12)^t = (5/6)^t <= 5/6 < 1. For a continuous test function f with 0<=f<=1, f=1 on [1/4+eps/2,5/12-eps/2] and f=0 outside [1/4,5/12], every rooted measure mu_t satisfies integral f dmu_t <= (5/6)^t <= 5/6, so every weak limit mu satisfies mu([7/24,3/8]) <= integral f dmu <= 5/6 < 1; delta_{1/3} gives mass 1 on the inner interval and is not in M^infty(Delta_2)",
        "finite_t_impossibility": "exact delta_{1/3} at level t would require 3^t nonzero eigenvalues of weight (1/3)^t, impossible with rank 2^t",
    }
    return {
        "profiles": profile_data,
        "same_M_profiles_equal_negative_finding": same_M_profiles_equal,
        "rooted_t2_witness": {
            "t": 2,
            "original_spectrum": [str(x) for x in spec],
            "rooted_measure": mu_list,
            "rooted_measure_in_M_Delta2": mu_in_M_Delta2,
            "reason": "a profile measure in M(Delta_2) is sum_{i<=2} p_i delta_{p_i}; the rooted measure has weights (1/9,8/9) at atoms (1/3,2/3), so weights are not equal to atoms and no p_i can reproduce it",
        },
        "entropy_scaling_t2": {
            "original_measure": [(str(w), str(a)) for w, a in m2],
            "rooted_measure": [(str(w), str(a)) for w, a in r2],
            "entropy_original": ent_str(ent_m2),
            "entropy_rooted": ent_str(ent_r2),
            "scaling_identity_holds": scaling_ok,
        },
        "unit_tensor_separation": separation,
    }


# ---------------------------------------------------------------------------
# Section 3: quantum-functional certificates (tripartite A_3 / Delta_3)
# ---------------------------------------------------------------------------


def antisym3_tensor():
    T = {}
    import itertools
    def sign(perm):
        inv = 0
        for i in range(len(perm)):
            for j in range(i + 1, len(perm)):
                if perm[i] > perm[j]:
                    inv += 1
        return -1 if inv % 2 else 1
    for perm in itertools.permutations(range(3)):
        T[perm] = Fraction(sign(perm))
    return T, (3, 3, 3)


def quantum_functional_section() -> dict:
    A3, d3 = antisym3_tensor()
    D3, dd3 = strict_diag_tensor(3, 3)
    profA = complete_profile(A3, d3, want_charpoly=True)
    profD = complete_profile(D3, dd3, want_charpoly=True)
    equal = profile_signature(profA) == profile_signature(profD)
    # singletons are cuts (0,), (1,), (2,); all bipartitions for n=3 are of form {j}|j^c
    single_ranks = {str(k): profA[k]["rank"] for k in profA if len(k) == 1}
    all_flat_rank3 = all(v["flat"] and v["rank"] == 3 for v in profA.values())
    # entropy of each cut = log2 3; ent dict {3:1}
    ent_single = ent_measure(spectrum_measure_from_spectrum(
        [Fraction(1, 3)] * 3))
    # H_theta for theta uniform on the 3 bipartitions = log2 3
    # exact symbolic check: 3 * (1/3)*log2 3
    theta = {0: Fraction(1, 3), 1: Fraction(1, 3), 2: Fraction(1, 3)}
    H_theta = {3: sum(theta.values())}  # each cut entropy {3:1}
    return {
        "A3_equals_Delta3_complete_profile": equal,
        "A3_all_cuts_flat_rank3": all_flat_rank3,
        "single_cut_ranks": single_ranks,
        "entropy_single_cut_symbolic": ent_str(ent_single),
        "H_theta_uniform_symbolic": ent_str(H_theta),
        "quantum_functional_value": "F_theta = 2^{E_theta} = 2^{log2 3} = 3 for every theta in P(B), since n=3 implies P_s(B)=P(B) and the rank bound is attained at the identity filter",
        "rank_bound_argument": "flattening rank 3 and dim 3 at single cuts, dim 9 at pair cuts; local GL filters preserve flattening ranks, so H(rho_b(gT)) <= log2 3 for every filter g and every cut b; the identity filter attains log2 3 because the profile is flat of rank 3; hence E_theta = sum_b theta(b) log2 3 = log2 3",
    }


# ---------------------------------------------------------------------------
# Section 4: additive CA Rule-150 regularised / price no-go
# ---------------------------------------------------------------------------


def _eval_rule(R: int, l: int, c: int, h: int) -> int:
    return (R >> (4 * l + 2 * c + h)) & 1


def _ca_step_ring(R: int, x: int, N: int) -> int:
    y = 0
    for i in range(N):
        l = (x >> ((i - 1) % N)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % N)) & 1
        if _eval_rule(R, l, c, h):
            y |= 1 << i
    return y


def _ca_depth_map(R: int, N: int, T: int) -> List[int]:
    f = list(range(1 << N))
    for _ in range(T):
        f = [_ca_step_ring(R, x, N) for x in f]
    return f


def ca_regular_section() -> dict:
    N = 5
    P = rule150_transfer(N)
    P2 = mat_gf2_mul(P, P, N)
    P3 = mat_gf2_mul(P2, P, N)
    order_identity = [1 << i for i in range(N)]
    prof1 = lambda_profile_ring(P, N)
    prof2 = lambda_profile_ring(P2, N)
    mismatches = sum(1 for k in prof1 if prof1[k] != prof2.get(k))
    # values distribution
    dist = {}
    for v in prof1.values():
        dist[v] = dist.get(v, 0) + 1
    # minimal depth for P^2 at N=5: enumerate all 256 rules at depth 1
    target_map = [apply_gf2_matrix(P2, x, N) for x in range(1 << N)]
    depth1_matches = []
    for R in range(256):
        if _ca_depth_map(R, N, 1) == target_map:
            depth1_matches.append(R)
    # depth 2 realization by rule 150 itself
    rule150_map2 = _ca_depth_map(150, N, 2)
    rule150_realizes_P2 = rule150_map2 == target_map
    # depth 0 identity not equal P or P2
    identity_map = list(range(1 << N))
    depth0_P = [apply_gf2_matrix(P, x, N) for x in range(1 << N)]
    depth0_P2 = target_map
    return {
        "N": N,
        "d_N_order_of_P": 3,
        "P_power_3_is_identity": P3 == order_identity,
        "P_not_identity": P != order_identity,
        "P2_not_equal_P": P2 != P,
        "lambda_profile_cuts": len(prof1),
        "lambda_profile_mismatches_P_vs_P2": mismatches,
        "lambda_value_distribution": dist,
        "isospectral_pair": "T_{150,5,1} and T_{150,5,2} (d(5)=3, depths T=1 and d-T=2)",
        "depth1_rules_realizing_P2": depth1_matches,
        "rule150_depth2_realizes_P2": rule150_realizes_P2,
        "target_depth_T": 1,
        "partner_depth_d_minus_T": 2,
        "unwrapped_spread_regime": "N=5 > 2(d-T)=4, so the spread proof of R17CA-06 applies: minimal radius-one depths are exactly 1 and 2",
        "quantum_functional_no_go": (
            "For every GF(2)-linear (or affine) ring-CA tensor T_C the complete profile is flat "
            "with rank 2^{lambda(A)} at every cut A and flattening rank is invariant under local GL "
            "filters; hence H(rho_A(gT)) <= lambda(A) bits with equality at the identity filter, so "
            "E_theta(T) = sum_b theta(b) lambda(b) is determined by B(T). Therefore all CVZ quantum "
            "functionals agree on the isospectral pair, while minimal depth differs (1 versus 2)."
        ),
        "causal_bridge_limit": (
            "The separation is in minimal synchronous radius-one depth (a causal realization resource), "
            "not in static restriction, tensor rank, or any spectral-point price; static restriction "
            "is never identified with causal complexity."
        ),
    }


# ---------------------------------------------------------------------------
# Section 5: four-party obstructions (group LU collapse, OA/AME phase pair)
# ---------------------------------------------------------------------------


def group_lu_section() -> dict:
    z4 = group_abelian_z4()
    z22 = group_abelian_z2z2()
    z8 = group_z8()
    d4 = group_d4()
    q8 = group_q8()
    axioms = {}
    for name, (el, mul, inv, _) in [("Z4", z4), ("Z2xZ2", z22), ("Z8", z8),
                                     ("D4", d4), ("Q8", q8)]:
        axioms[name] = verify_group_axioms(el, mul, inv)
        axioms[name]["conjugacy_classes"] = conjugacy_class_count(mul, inv)
    # irrep degree multisets from abelianity/class counts
    irreps = {
        "Z4": {"degree_multiset": [1, 1, 1, 1], "reason": "abelian order 4: four 1-dimensional characters"},
        "Z2xZ2": {"degree_multiset": [1, 1, 1, 1], "reason": "abelian order 4: four 1-dimensional characters"},
        "Z8": {"degree_multiset": [1] * 8, "reason": "abelian order 8: eight 1-dimensional characters"},
        "D4": {"degree_multiset": [1, 1, 1, 1, 2], "reason": "5 conjugacy classes, four explicit 1-d characters, sum of squares 8 forces one 2-d irrep"},
        "Q8": {"degree_multiset": [1, 1, 1, 1, 2], "reason": "5 conjugacy classes, abelianisation Z2xZ2 gives four 1-d characters, sum of squares 8 forces one 2-d irrep"},
    }
    # explicit unitary LU witness Z4 -> Z2xZ2 over Q(i)
    inv2 = QI(Fraction(1, 2), 0)
    vals = [QI(1, 0), QI(0, 1), QI(-1, 0), QI(0, -1)]
    U4 = [[inv2 * vals[(k * g) % 4] for g in range(4)] for k in range(4)]
    elems = [(0, 0), (0, 1), (1, 0), (1, 1)]
    U22 = []
    for (u, v) in elems:
        row = []
        for (a, b) in elems:
            row.append(QI(Fraction(1, 2) * (1 if (u * a + v * b) % 2 == 0 else -1), 0))
        U22.append(row)
    U22dag = [[U22[j][i].conj() for j in range(4)] for i in range(4)]

    def qimatmul(A, B):
        n, k, m = len(A), len(B), len(B[0])
        return [[sum((A[i][t] * B[t][j] for t in range(k)), QI(0, 0))
                 for j in range(m)] for i in range(n)]
    Uz = qimatmul(U22dag, U4)
    I4 = qimatmul([[Uz[j][i].conj() for j in range(4)] for i in range(4)], Uz)
    z_unitary = all(I4[i][j] == QI(1 if i == j else 0, 0)
                    for i in range(4) for j in range(4))
    _, mul4, inv4, _ = z4
    _, mul22, inv22, _ = z22
    T4, d4t = group_tensor_from_table(mul4, inv4)
    T22, d22t = group_tensor_from_table(mul22, inv22)
    T4q = {k: QI(v, 0) for k, v in T4.items()}
    T22q = {k: QI(v, 0) for k, v in T22.items()}

    def apply_qi(T, Gs):
        out: Dict[Tuple[int, ...], QI] = {}
        for key, val in T.items():
            cur = {(): val}
            for leg in range(4):
                nxt = {}
                for tup, c in cur.items():
                    for a in range(4):
                        w = Gs[leg][a][key[leg]]
                        if w != QI(0, 0):
                            nt = tup + (a,)
                            nxt[nt] = nxt.get(nt, QI(0, 0)) + c * w
                cur = nxt
            for kk, vv in cur.items():
                if vv != QI(0, 0):
                    out[kk] = out.get(kk, QI(0, 0)) + vv
        return {k: v for k, v in out.items() if v != QI(0, 0)}

    z_lu = apply_qi(T4q, [Uz, Uz, Uz, Uz]) == T22q
    # explicit unitary LU witness D4 -> Q8 over Q(sqrt2,i)
    UD = fourier_unitary_d4()
    UQ = fourier_unitary_q8()
    UD_unitary = qsi_is_unitary(UD)
    UQ_unitary = qsi_is_unitary(UQ)
    U = qsi_matmul(qsi_dag(UQ), UD)
    U_unitary = qsi_is_unitary(U)
    _, mulD, invD, _ = d4
    _, mulQ, invQ, _ = q8
    TD = group_tensor_qsi(mulD, invD)
    TQ = group_tensor_qsi(mulQ, invQ)
    applied = qsi_apply_tensor(TD, [U, U, U, U])
    d4q8_lu = applied == TQ
    return {
        "group_axioms": axioms,
        "irrep_degree_multisets": irreps,
        "Z4_Z2xZ2": {
            "Uz_unitary": z_unitary,
            "local_unitary_maps_T_Z4_to_T_Z2xZ2": z_lu,
            "tensor_support_sizes": [len(T4), len(T22)],
        },
        "D4_Q8": {
            "UD_unitary": UD_unitary,
            "UQ_unitary": UQ_unitary,
            "U_UNITARY": U_unitary,
            "local_unitary_U_maps_T_D4_to_T_Q8": d4q8_lu,
            "tensor_support_sizes": [len(TD), len(TQ)],
        },
        "theorem": (
            "Let G,H be finite groups of equal order. If C[G] and C[H] have the same multiset "
            "of irreducible representation dimensions, then the unitary Fourier transforms U_G, U_H "
            "land in the same block matrix algebra with the same weighted Hilbert-Schmidt inner "
            "product; composing with a blockwise unitary matrix-algebra isomorphism yields a unitary "
            "algebra isomorphism U: C[G] -> C[H]. A unital algebra isomorphism preserves the regular "
            "trace and hence the coefficient of the identity functional; therefore B_H(Ux1,...,Ux4) = "
            "B_G(x1,...,x4) for the four-linear forms B_G(x1,...,x4) = coeff_e(x1 x2 x3 x4), i.e. "
            "T_H = (U (x) U (x) U (x) U) T_G. Hence T_G and T_H are locally unitary equivalent."
        ),
        "consequence": (
            "D4 and Q8 both have irrep degree multiset {1,1,1,1,2}; their four-party group "
            "tensors are locally unitary equivalent and in particular have identical restriction "
            "relations, ranks, complete bipartition spectra, spectral point values and geometric "
            "prices. The D4/Q8 isospectral pair is therefore not a non-LU separation; the open LU "
            "status recorded in the isospectral lane is resolved affirmatively."
        ),
        "negative_finding_on_group_families": (
            "For any finite group pair with matching irrep degree multiset the group-tensor "
            "construction cannot produce matched-spectrum non-LU rank or price separations; "
            "Z8 has irrep multiset [1]^8 and is not covered (and is not isospectral with D4/Q8)."
        ),
    }


def oa_section() -> dict:
    Tplus, dplus = oa44_tensor({})
    Tminus, dminus = oa44_tensor({(0, 0): -1})
    profP = complete_profile(Tplus, dplus, want_charpoly=False)
    profM = complete_profile(Tminus, dminus, want_charpoly=False)
    flatP = all(v["flat"] for v in profP.values())
    flatM = all(v["flat"] for v in profM.values())
    equal_profiles = profile_signature(profP) == profile_signature(profM)
    rank_by_cut_size = {}
    for A, v in profP.items():
        rank_by_cut_size.setdefault(len(A), set()).add(v["rank"])
    rank_by_cut_size = {str(k): sorted(v) for k, v in rank_by_cut_size.items()}
    all_maximal = all(v["rank"] == 4 ** min(len(A), 4 - len(A))
                      for A, v in profP.items())
    # entropies of cuts: log2(rank)
    # 1|3 cuts: rank 4 -> 2 bits; 2|2 cuts: rank 16 -> 4 bits
    theta_uniform = Fraction(1, 7)
    # 4 cuts of type 1|3, 3 unordered 2|2 cuts; labeled pair array has 6 two-party cuts,
    # but bipartitions count each complementary pair once. We compute on the 7 unordered
    # bipartitions represented by masks with party 0 on one side.
    unord = [mask for mask in range(1, (1 << 4) - 1) if mask & 1]
    H_bits = Fraction(0)
    for mask in unord:
        A = tuple(i for i in range(4) if (mask >> i) & 1)
        # complement equi-entropic; rank depends on min(|A|,4-|A|)
        r = profP[A]["rank"]
        # log2 r is integer here
        l2 = {4: 2, 16: 4}[r]
        H_bits += theta_uniform * l2
    return {
        "tensors": {"T_plus_support": len(Tplus), "T_minus_support": len(Tminus)},
        "profiles_equal": equal_profiles,
        "T_plus_all_cuts_flat": flatP,
        "T_minus_all_cuts_flat": flatM,
        "rank_by_cut_size": rank_by_cut_size,
        "all_cuts_maximally_mixed_rank": all_maximal,
        "support_size": 16,
        "exact_rank_and_border_rank": 16,
        "rank_argument": "support size 16 gives tensor rank <= 16; every 2|2 flattening has rank 16, so tensor rank >= border rank >= 16; hence rank = border rank = 16 for every phase assignment",
        "quantum_functional_value_uniform_theta_bits": str(H_bits),
        "quantum_functional_no_go": (
            "Every cut has maximal flattening rank d^{min(|A|,4-|A|)} = 4^min(...) and the identity "
            "profile is flat at maximal rank; local GL filters preserve flattening ranks, so every "
            "cut entropy is bounded by log2(rank) and attained at identity; hence every CVZ lower "
            "quantum functional E_theta is determined by B(T) (in fact by d alone) and agrees on all "
            "phase assignments. Non-LU status (exact degree-4 LU invariant 256 versus 208, R17ISO) "
            "does not produce a known spectral-point or price separation."
        ),
        "source_non_lu": "exact non-LU invariant 256 vs 208 and rank 16 reproduced in the isospectral lane (R17ISO-*); cited here, not re-imported",
    }


# ---------------------------------------------------------------------------
# Obstruction / open-problem registers
# ---------------------------------------------------------------------------


def obstruction_register_section() -> dict:
    return {
        "O1": "M^infty equality implies equality of all CVZ singleton quantum functionals and all regularised entropy values R_theta; proving that it implies equality of every universal spectral point for n>=3 is conditional on the CVZ quantum-simplex conjecture (R17REG-05).",
        "O2": "Bipartite case is completely settled: M^infty(T)=M^infty(S) iff rank(T)=rank(S), and every universal spectral point equals the rank value; no counterexample to spectral-point determination exists at n=2.",
        "O3": "M(Delta_2) is strictly contained in M^infty(Delta_2); regularisation materially enlarges the region, so single-copy M theorems cannot be transferred to M^infty without proof.",
        "O4": "D4/Q8 four-party group tensors are locally unitary equivalent; the group-tensor family yields no non-LU matched-spectrum rank/price separation (applies to every finite group pair with equal irrep-degree multiset).",
        "O5": "OA-based AME(4,4) phase tensors have flat maximal cuts and constant rank/border rank 16; all CVZ quantum functionals and all profile-determined prices agree; the 256/208 non-LU invariant gives no price separation.",
        "O6": "For additive GF(2)-linear/affine ring-CA tensors every CVZ quantum functional is determined by the complete labeled profile (E_theta = sum theta lambda); the Rule-150 isospectral pair separates only causal minimal depth (1 vs 2 at N=5), not any static spectral-point price.",
        "O7": "Conditional negative result inherited: M is not monotone under asymptotic restriction (Delta_4, M_2; arXiv:2503.22633v1 Thm 1.4/1.9, Q_tilde(MM_2)=4). Whether M^infty is asymptotically monotone is open.",
        "O8": "Exact caps (t<=2, N=5, d<=4, group order <=8, depth-1 exhaustive over 256 rules) are certificates only; they never prove asymptotic or all-n claims.",
    }


def open_questions_section() -> dict:
    return {
        "questions": [
            "Does M^infty(T)=M^infty(S) imply F(T)=F(S) for every universal spectral point when n>=3? (n=2 proved; conditional on quantum simplex in general.)",
            "Is the map T -> M^infty(T) monotone under asymptotic restriction? M itself is not (conditional).",
            "Compute or compare M^infty(Delta_4) and M^infty(M_2), and determine whether a spectral-point separator exists (equivalent to omega>2).",
            "Construct a genuinely connected four-party balanced matched-profile pair with a certified distinct geometric price or prove an unconditional obstruction beyond the group/AME/linear-code families.",
            "Extend the CA minimal-depth separation (Rule-150) to a non-additive or non-cut-determined spectral price; all known spectral points appear cut-determined on additive ring-CA tensors.",
        ]
    }


def provenance_hashes(paths: Sequence[str]) -> dict:
    import hashlib
    from pathlib import Path
    ROOT = Path(__file__).resolve().parents[2]
    out = {}
    for p in paths:
        q = ROOT / p
        if q.exists():
            out[p] = hashlib.sha256(q.read_bytes()).hexdigest()
    return out
