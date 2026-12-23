"""Independent exact core for the Round-17 Wave-8 audit lane
``round17_wave8_audit`` (prefix ``R17W8AUD-``).

This module is written from scratch as an adversarial audit of the two
Wave-8 lanes ``round17_ftilde_status`` and ``round17_oa_subrank``.  It never
imports any sibling lane: committed target artefacts are read elsewhere as
data/text only.  All arithmetic is exact: Python ``int``,
:class:`fractions.Fraction``, exact GF(2)/GF(4) arithmetic, exact quadratic
numbers in Q(sqrt(2)) recorded as pairs of ``Fraction`` values (representing
``a + b*sqrt(2)``), and exact integer powers for entropy comparisons.  No
floating point, randomness, wall clock or third-party numerical library is
used anywhere in this lane.

Conventions
-----------
* A ``k``-tensor is a pair ``(dims, supp)`` with integer amplitudes; scaling
  by a nonzero integer leaves normalized cut spectra unchanged.
* Canonical bipartition masks have bit 0 set and are not the full mask.
* ``2^{D H(p)} = D^D / prod_i a_i^{a_i}`` for integer weights ``a_i`` with
  ``D = sum a_i > 0``; every entropy comparison is decided by exact integer
  powers.
"""

from __future__ import annotations

from fractions import Fraction
from math import comb, gcd
from typing import Any, Dict, Iterable, List, Sequence, Tuple

F = Fraction
Tensor = Dict[Tuple[int, ...], int]


# ---------------------------------------------------------------------------
# basic exact linear algebra over Q / Z
# ---------------------------------------------------------------------------


def rank_frac(rows: Sequence[Sequence[Any]]) -> int:
    if not rows or not rows[0]:
        return 0
    A = [[F(x) for x in row] for row in rows]
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        r += 1
    return r


def transpose(M: Sequence[Sequence[Any]]) -> List[List[Any]]:
    if not M:
        return []
    return [[M[i][j] for i in range(len(M))] for j in range(len(M[0]))]


def matmul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Any]]:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[F(0)] * n for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a:
                for j in range(n):
                    b = B[t][j]
                    if b:
                        C[i][j] += a * b
    return C


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a:
                for j in range(n):
                    b = B[t][j]
                    if b:
                        C[i][j] += a * b
    return C


def det_fraction(M: Sequence[Sequence[Any]]) -> Fraction:
    n = len(M)
    if n == 0:
        return F(1)
    A = [[F(x) for x in row] for row in M]
    det = F(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        pv = A[c][c]
        det *= pv
        for i in range(c + 1, n):
            fac = A[i][c] / pv
            if fac:
                for j in range(c, n):
                    A[i][j] -= fac * A[c][j]
    return det


def det_int(M: Sequence[Sequence[int]]) -> int:
    d = det_fraction(M)
    if d.denominator != 1:
        raise ValueError("non-integer determinant")
    return d.numerator


def charpoly_fraction(M: Sequence[Sequence[Any]]) -> List[Fraction]:
    """det(xI - M) low degree first via Faddeev-LeVerrier (small matrices)."""
    n = len(M)
    if n == 0:
        return [F(1)]
    A = [[F(x) for x in row] for row in M]
    powers = [A]
    for _ in range(1, n):
        powers.append([[sum(powers[-1][i][k] * A[k][j] for k in range(n))
                        for j in range(n)] for i in range(n)])
    traces = [sum(powers[k][i][i] for i in range(n)) for k in range(n)]
    cs = [F(1)]
    for k in range(1, n + 1):
        s = F(0)
        for j in range(1, k + 1):
            s += cs[k - j] * traces[j - 1]
        cs.append(-s / k)
    return [cs[n - k] for k in range(n + 1)]


def poly_from_spec(spec: Sequence[Fraction]) -> List[Fraction]:
    coeffs = [F(1)]
    for lam in spec:
        new = [F(0)] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            new[i] -= c * lam
            new[i + 1] += c
        coeffs = new
    return coeffs


def gf2_rank(rows: Sequence[int], ncols: int) -> int:
    A = list(rows)
    rank = 0
    for col in range(ncols):
        piv = None
        for r in range(rank, len(A)):
            if (A[r] >> col) & 1:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        for r in range(len(A)):
            if r != rank and ((A[r] >> col) & 1):
                A[r] ^= A[rank]
        rank += 1
    return rank


def gf2_nullspace(rows: Sequence[int], ncols: int) -> List[int]:
    """Basis of {x in F2^ncols : row . x = 0 for all rows} as bitmasks."""
    A = list(rows)
    pivots: List[int] = []
    rank = 0
    for col in range(ncols):
        piv = None
        for r in range(rank, len(A)):
            if (A[r] >> col) & 1:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        for r in range(len(A)):
            if r != rank and ((A[r] >> col) & 1):
                A[r] ^= A[rank]
        pivots.append(col)
        rank += 1
    free = [c for c in range(ncols) if c not in pivots]
    basis = []
    for f in free:
        x = 1 << f
        for i, p in enumerate(pivots):
            if (A[i] >> f) & 1:
                x |= 1 << p
        basis.append(x)
    return basis


# ---------------------------------------------------------------------------
# entropy via exact integer powers
# ---------------------------------------------------------------------------


def two_power_entropy(weights: Sequence[int]) -> Tuple[Fraction, int]:
    """Return (2^{D H(p)}, D) for integer weights p_i = w_i / D, skipping zeros."""
    ws = [int(w) for w in weights if int(w) > 0]
    D = sum(ws)
    if D <= 0:
        raise ValueError("zero total weight")
    num = D ** D
    den = 1
    for w in ws:
        den *= w ** w
    return F(num, den), D


def entropy_cmp_rational(weights_a: Sequence[int],
                         weights_b: Sequence[int]) -> int:
    """Compare H(weights_a) and H(weights_b) exactly (-1/0/1)."""
    Ra, Da = two_power_entropy(weights_a)
    Rb, Db = two_power_entropy(weights_b)
    left = Ra ** Db
    right = Rb ** Da
    return -1 if left < right else (0 if left == right else 1)


def entropy_vs_rational(weights: Sequence[int], r: Fraction) -> int:
    """Compare H(weights/sum) with rational r exactly (-1/0/1)."""
    R, D = two_power_entropy(weights)
    p, q = r.numerator, r.denominator
    left = R ** q
    right = F(2) ** (D * p) if p >= 0 else F(1, 2) ** (D * (-p))
    left_f = left if isinstance(left, Fraction) else F(left)
    return -1 if left_f < right else (1 if left_f > right else 0)


# ---------------------------------------------------------------------------
# tensors: S_{1/5}, Q_{12/13}, OA, twisted, unit, powers, graph family
# ---------------------------------------------------------------------------


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def unit_tensor(k: int, r: int) -> Tuple[Tuple[int, ...], Tensor]:
    dims = tuple([r] * k)
    return dims, {tuple([j] * k): 1 for j in range(r)}


def s_1_5() -> Tuple[Tuple[int, ...], Tensor]:
    return ((2, 2, 2, 2),
            {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1,
             (0, 1, 0, 1): 2, (1, 0, 1, 0): 2})


def _bell(sign: int, swap: bool) -> Dict[Tuple[int, int], int]:
    if swap:
        return {(0, 1): 1, (1, 0): sign}
    return {(0, 0): 1, (1, 1): sign}


def q_12_13_from_bell() -> Tuple[Tuple[int, ...], Tensor]:
    """Expand the unnormalised Bell-product definition of Q_{12/13}."""
    terms = [
        (1, _bell(-1, True), _bell(-1, True)),
        (2, _bell(1, False), _bell(1, False)),
        (2, _bell(-1, False), _bell(-1, False)),
        (2, _bell(1, True), _bell(1, True)),
    ]
    supp: Tensor = {}
    for coef, left, right in terms:
        for (i, j), a in left.items():
            for (k, l), b in right.items():
                idx = (i, j, k, l)
                supp[idx] = supp.get(idx, 0) + coef * a * b
    supp = {k: v for k, v in supp.items() if v != 0}
    return (2, 2, 2, 2), supp


def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0, c1, c2 = a0 * b0, a0 * b1 + a1 * b0, a1 * b1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


def oa_rows() -> List[Tuple[int, int, int, int]]:
    return [(i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j)))
            for i in range(4) for j in range(4)]


def oa_tensor(sign_minus: bool = False) -> Tuple[Tuple[int, ...], Tensor]:
    T: Tensor = {}
    for row in oa_rows():
        v = -1 if (sign_minus and row == (0, 0, 0, 0)) else 1
        T[row] = T.get(row, 0) + v
    return (4, 4, 4, 4), T


def twisted_tensor(kind: str = "trivial") -> Tuple[Tuple[int, ...], Tensor]:
    T: Tensor = {}
    for a in range(4):
        for b in range(4):
            a1 = (a >> 1) & 1
            b0 = b & 1
            s = -1 if (kind == "pauli" and (a1 * b0) % 2) else 1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return (4, 4, 4, 4), T


def tensor_square(T: Tensor) -> Tuple[Tuple[int, ...], Tensor]:
    out: Tensor = {}
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            key = tuple(k1[i] * 4 + k2[i] for i in range(4))
            out[key] = out.get(key, 0) + v1 * v2
    out = {k: v for k, v in out.items() if v != 0}
    return (16, 16, 16, 16), out


def m2_tensor() -> Tuple[Tuple[int, ...], Tensor]:
    T: Tensor = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                T[(2 * i + j, 2 * j + k, 2 * k + i)] = 1
    return (4, 4, 4), T


def delta4_tensor() -> Tuple[Tuple[int, ...], Tensor]:
    return unit_tensor(3, 4)


def t1_family(m: int) -> Tuple[Tuple[int, ...], Tensor]:
    """T1_m as defined by the target Wave-8 lane (support key encoding)."""
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Tensor = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for q in range(1 << m):
                    key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
                    key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
                    T[tuple(key)] = T.get(tuple(key), 0) + 1
    return dims, T


def t2_family(m: int) -> Tuple[Tuple[int, ...], Tensor]:
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Tensor = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return dims, T


def graph_tensor_gm_independent(m: int) -> Tuple[Tuple[int, ...], Tensor]:
    """Independent construction of T_2(G_m) for triangle + m pendants at A."""
    edge_names = ["i", "j", "k"] + ["q%d" % r for r in range(m)]
    incident = [
        ["i", "j"] + ["q%d" % r for r in range(m)],
        ["j", "k"],
        ["k", "i"],
    ] + [["q%d" % r] for r in range(m)]
    dims = tuple(1 << len(incident[v]) for v in range(m + 3))
    pos = {name: idx for idx, name in enumerate(edge_names)}
    T: Tensor = {}
    for bits in _bit_tuples(len(edge_names)):
        coord = []
        for v in range(m + 3):
            lab = 0
            for name in incident[v]:
                lab = 2 * lab + bits[pos[name]]
            coord.append(lab)
        key = tuple(coord)
        T[key] = T.get(key, 0) + 1
    return dims, T


def _bit_tuples(n: int) -> Iterable[Tuple[int, ...]]:
    if n == 0:
        yield ()
        return
    for tail in _bit_tuples(n - 1):
        yield (0,) + tail
        yield (1,) + tail


# ---------------------------------------------------------------------------
# flattenings, Gram matrices, spectra, flatness, balancedness
# ---------------------------------------------------------------------------


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    rows = 1
    for i in left:
        rows *= dims[i]
    cols = 1
    for i in right:
        cols *= dims[i]

    def idx(coord: Sequence[int], parties: Sequence[int]) -> int:
        val = 0
        for p in parties:
            val = val * dims[p] + coord[p]
        return val

    M = [[0] * cols for _ in range(rows)]
    for coord, amp in T.items():
        M[idx(coord, left)][idx(coord, right)] += amp
    return M, rows, cols


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    M, _, _ = flatten_matrix(T, dims, mask)
    return rank_frac(M)


def profile_ranks(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [cut_rank(T, dims, m) for m in canonical_masks(len(dims))]


def gram_int(M: Sequence[Sequence[int]]) -> List[List[int]]:
    n = len(M)
    m = len(M[0]) if M else 0
    return [[sum(M[i][t] * M[j][t] for t in range(m)) for j in range(n)]
            for i in range(n)]


def tensor_norm_sq(T: Tensor) -> int:
    return sum(v * v for v in T.values())


def certified_spectrum(T: Tensor, dims: Sequence[int], mask: int,
                       expected_normalized: Sequence[Fraction]) -> Dict[str, Any]:
    """Certify the normalized Gram spectrum by exact charpoly over Q."""
    M, _, _ = flatten_matrix(T, dims, mask)
    G = gram_int(M)
    norm2 = tensor_norm_sq(T)
    tr = sum(G[i][i] for i in range(len(G)))
    cp = charpoly_fraction(G)
    padded = [F(lam) for lam in expected_normalized] + \
             [F(0)] * (len(G) - len(expected_normalized))
    want = poly_from_spec([lam * norm2 for lam in padded])
    return {
        "mask": mask,
        "rank": rank_frac(M),
        "norm2": norm2,
        "trace_matches_norm2": bool(tr == norm2),
        "sum_expected_is_1": bool(sum(F(x) for x in expected_normalized) == F(1)),
        "charpoly_matches_expected": bool(cp == want),
        "expected_normalized_spectrum": [str(F(x)) for x in expected_normalized],
    }


def is_flat(T: Tensor, dims: Sequence[int], mask: int) -> bool:
    M, _, _ = flatten_matrix(T, dims, mask)
    G = gram_int(M)
    r = rank_frac(M)
    tr = sum(G[i][i] for i in range(len(G)))
    G2 = matmul_int(G, G)
    return all(r * G2[i][j] == tr * G[i][j]
               for i in range(len(G)) for j in range(len(G)))


def all_cuts_flat(T: Tensor, dims: Sequence[int]) -> bool:
    return all(is_flat(T, dims, m) for m in canonical_masks(len(dims)))


def flat_masks(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [m for m in canonical_masks(len(dims)) if is_flat(T, dims, m)]


def party_mask(k: int, party: int) -> int:
    full = (1 << k) - 1
    m = 1 << party
    return m if (m & 1) else (full ^ m)


def singleton_masks(k: int) -> List[int]:
    return sorted({party_mask(k, i) for i in range(k)})


def singleton_gram(T: Tensor, dims: Sequence[int], party: int):
    k = len(dims)
    rest = [i for i in range(k) if i != party]
    cols = 1
    for i in rest:
        cols *= dims[i]
    rows = dims[party]
    M = [[0] * cols for _ in range(rows)]
    for coord, amp in T.items():
        c = 0
        for p in rest:
            c = c * dims[p] + coord[p]
        M[coord[party]][c] += amp
    return [[F(sum(M[a][t] * M[b][t] for t in range(cols)))
             for b in range(rows)] for a in range(rows)]


def balanced_report(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    scalars = []
    all_scalar = True
    for p in range(len(dims)):
        G = singleton_gram(T, dims, p)
        scalar = G[0][0]
        ok = all(G[a][b] == (scalar if a == b else 0)
                 for a in range(dims[p]) for b in range(dims[p]))
        all_scalar = all_scalar and bool(ok)
        scalars.append(str(scalar))
    norm2 = F(tensor_norm_sq(T))
    return {
        "balanced_scalar_singleton_grams": bool(all_scalar),
        "gram_scalars": scalars,
        "normalized_singleton_eigenvalues": [
            str(F(int(s)) / norm2) for s in scalars
        ],
        "norm_sq": str(norm2),
    }


# ---------------------------------------------------------------------------
# exact Q(sqrt(2)) local diagonal filter for S_{1/5}
# ---------------------------------------------------------------------------


def qsqrt2_mul(x: Tuple[Fraction, Fraction],
               y: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    a, b = x
    c, d = y
    return (a * c + 2 * b * d, a * d + b * c)


def qsqrt2_add(x: Tuple[Fraction, Fraction],
               y: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    return (x[0] + y[0], x[1] + y[1])


def filter_s_weights_after() -> Dict[str, Any]:
    """Apply diag(1, sqrt(2)) on parties A,B (identity on C,D) to S_{1/5}.

    Entries are exact Q(sqrt(2)) pairs (a, b) = a + b*sqrt(2).  The squared
    modulus of a real element a + b*sqrt(2) is the rational a^2 + 2b^2 +
    2ab sqrt(2); the sqrt(2) part is asserted to vanish termwise here.
    """
    dims, T = s_1_5()
    # factor for each party value: value 0 -> (1,0); value 1 -> (0,1)
    f = [(F(1), F(0)), (F(0), F(1))]
    weights = []
    terms = []
    for coord in sorted(T):
        amp = T[coord]
        elem = (F(amp), F(0))
        # multiply by filter on A and B (indices 0 and 1)
        for p in (0, 1):
            elem = qsqrt2_mul(elem, f[coord[p]])
        a, b = elem
        c0, c1 = a * a + 2 * b * b, 2 * a * b
        if c1 != 0:
            raise ValueError("non-rational squared weight")
        weights.append(int(c0))
        terms.append({"coord": list(coord), "squared_weight": str(c0)})
    before = [T[c] ** 2 for c in sorted(T)]
    det1 = (F(1), F(0))
    det2 = (F(0), F(1))  # sqrt(2)
    det_prod = qsqrt2_mul(det1, det2)
    return {
        "field": "Q(sqrt(2), i): entries diag(1, sqrt(2)) on A,B",
        "filter_determinant": [str(det_prod[0]), str(det_prod[1])],
        "filter_invertible": bool(det_prod != (F(0), F(0))),
        "squared_weights_before": before,
        "squared_weights_after": weights,
        "terms_after": terms,
    }


# ---------------------------------------------------------------------------
# determinant constants and deficit/Pinsker ladders
# ---------------------------------------------------------------------------


def determinant_constant(T: Tensor, dims: Sequence[int], mask: int) -> Fraction:
    """c_psi = |det(M)|^2 / ||psi||^{2d} for a square d x d flattening M.

    For balanced (uniform singleton marginals) tensors cap(psi) = ||psi||
    (BCFLN Corollary 3.5), so this is BCFLN's c_psi in Corollary 3.10.
    """
    M, rows, cols = flatten_matrix(T, dims, mask)
    if rows != cols:
        raise ValueError("mask flattening is not square")
    d = rows
    det = det_int(M)
    return F(det * det, tensor_norm_sq(T) ** d)


def deficit_ladder(c1: Fraction, n_max: int) -> List[Dict[str, Any]]:
    out = []
    for n in range(1, n_max + 1):
        d = 4 ** n
        exponent = n * 4 ** (n - 1)
        cn = c1 ** exponent
        eps = cn * (d ** d)
        eps_alt = (256 * c1) ** exponent
        g = (1 - eps) ** 2 / (8 * (16 ** n))
        out.append({
            "n": n,
            "d_n": d,
            "exponent": exponent,
            "c_n": str(cn),
            "eps_n": str(eps),
            "eps_equals_256_c1_power": bool(eps == eps_alt),
            "eps_lt_1": bool(0 < eps < 1),
            "pinsker_g": str(g),
            "pinsker_g_over_n": str(g / n),
            "pinsker_positive": bool(g > 0),
        })
    return out


def _optimizer_c(k: int, gamma: Fraction) -> Fraction:
    return (gamma / (k - 1)) ** (k - 1) * (1 - gamma)


def pinsker_bound_consistency_check(c1: Fraction, n: int) -> Dict[str, Any]:
    """Exactly certify S_k(c_n) < log2 k - g_n at one ladder rung.

    We choose a rational gamma with c(gamma) >= c_n (so the entropy at gamma
    upper-bounds S_k(c_n)) and compare the rational entropy H(p(gamma)) with
    the rational bound 2n - g_n by exact integer powers.  This certifies the
    claimed Pinsker bound at the finite ladder point without floating point.
    """
    k = 4 ** n
    exponent = n * 4 ** (n - 1)
    c_n = c1 ** exponent
    eps = (256 * c1) ** exponent
    g = (1 - eps) ** 2 / (8 * (k ** 2))
    r = F(2 * n) - g
    # explicit rational gamma choices (close enough to 1 for large k)
    gamma = F(9, 10) if k == 4 else F(99, 100)
    c_gamma = _optimizer_c(k, gamma)
    # common denominator weights for p = (gamma/(k-1) repeated k-1, 1-gamma)
    num = gamma.numerator
    den = gamma.denominator * (k - 1)
    last = (1 - gamma)
    last_num = last.numerator * (den // last.denominator)
    weights = [num] * (k - 1) + [last_num]
    if sum(weights) != den:
        raise ValueError("probabilities do not sum to 1")
    entropy_cmp = entropy_vs_rational(weights, r)
    return {
        "n": n,
        "k": k,
        "c_n": str(c_n),
        "gamma": str(gamma),
        "c_gamma": str(c_gamma),
        "c_gamma_ge_c_n": bool(c_gamma >= c_n),
        "bound_r": str(r),
        "H_at_gamma_lt_bound": bool(entropy_cmp < 0),
        "entropy_cmp_result": entropy_cmp,
    }


# ---------------------------------------------------------------------------
# monomial box certificates
# ---------------------------------------------------------------------------


def box_certificate(T: Tensor, dims: Sequence[int],
                    subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    k = len(dims)
    r = len(subsets[0])
    shape_ok = all(len(s) == r for s in subsets) and all(
        0 <= x < dims[i] for i, s in enumerate(subsets) for x in s)
    sets = [set(s) for s in subsets]
    inside = {coord: coeff for coord, coeff in T.items()
              if all(coord[i] in sets[i] for i in range(k))}
    keys = list(inside.keys())
    len_ok = len(keys) == r
    matching = all(len({term[i] for term in keys}) == r for i in range(k)) if keys else False
    nonzero = all(v != 0 for v in inside.values())
    certified = bool(shape_ok and len_ok and matching and nonzero)
    terms = sorted([list(coord), coeff] for coord, coeff in inside.items())
    return {
        "r": r,
        "shape_ok": bool(shape_ok),
        "inside_count": len(inside),
        "len_equals_r": bool(len_ok),
        "matching_distinct_projections": bool(matching),
        "all_coefficients_nonzero": bool(nonzero),
        "certified": certified,
        "terms": terms,
        "coefficients": sorted(set(v for v in inside.values())),
    }


# ---------------------------------------------------------------------------
# bounded exact monomial box searches (independent implementations)
# ---------------------------------------------------------------------------


def search_group_tensor_box(N: int, r: int, node_cap: int = 1000000) -> Dict[str, Any]:
    """Exact DFS for a monomial box <r>_4 in T(G), support (a,b,a^b,a^b).

    Symmetry normalisation: simultaneous translation (a,b)->(a+g,b+g) and
    GL(m,2) acting on both inputs preserves a^b; hence for r>=2 we may take
    the first two matched a-values to be 0 and 1, ordered increasingly.
    """
    sols: List[Dict[str, Any]] = []
    nodes = 0

    def rec(A, B, pairs, Cset, Off, next_a):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if len(pairs) == r:
            sols.append({"A": sorted(A), "B": sorted(B),
                         "C": sorted(a ^ b for a, b in pairs),
                         "pairs": list(pairs)})
            return
        if not A:
            cand = [0]
        elif len(A) == 1:
            cand = [1]
        else:
            cand = list(range(next_a, N))
        for a in cand:
            if a in A:
                continue
            for b in range(N):
                if b in B:
                    continue
                c = a ^ b
                if c in Cset or c in Off:
                    continue
                new_off = set()
                ok = True
                for (aa, bb) in pairs:
                    s1 = a ^ bb
                    s2 = aa ^ b
                    if s1 == c or s2 == c or s1 in Cset or s2 in Cset:
                        ok = False
                        break
                    new_off.add(s1)
                    new_off.add(s2)
                if not ok:
                    continue
                pairs.append((a, b))
                A.add(a)
                B.add(b)
                Cset.add(c)
                rec(A, B, pairs, Cset, Off | new_off, a + 1)
                pairs.pop()
                A.remove(a)
                B.remove(b)
                Cset.remove(c)
                if nodes > node_cap:
                    return

    rec(set(), set(), [], set(), set(), 0)
    return {
        "N": N, "r": r, "solutions": len(sols), "nodes": nodes,
        "node_cap": node_cap, "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": sols[0] if sols else None,
    }


def _mulw_elem(e: int) -> int:
    e0, e1 = e & 1, (e >> 1) & 1
    return e1 | ((e0 ^ e1) << 1)


def _mulw_pair(x: int) -> int:
    return _mulw_elem(x // 4) * 4 + _mulw_elem(x % 4)


MULW_PAIR4 = [_mulw_pair(x) for x in range(16)]


def oa_pair_D(I: int, J: int) -> int:
    return I ^ MULW_PAIR4[J]


def search_oa_square_box(r: int, node_cap: int = 1000000) -> Dict[str, Any]:
    """Exact DFS for a monomial box <r>_4 in OA_plus^{x2}.

    Translation by codewords and GL(2,F4) local maps normalise the first
    matched pair to (I,J)=(0,0) and the second I-value to 1.
    """
    sols: List[Dict[str, Any]] = []
    nodes = 0

    def rec(pairs, Iset, Jset, Cset, Dset, off, nextI, need):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if need == 0:
            sols.append({
                "pairs": list(pairs),
                "A": sorted(I for I, _ in pairs),
                "B": sorted(J for _, J in pairs),
                "C": sorted(I ^ J for I, J in pairs),
                "D": sorted(oa_pair_D(I, J) for I, J in pairs),
            })
            return
        for I in range(nextI, 16):
            if 16 - (I + 1) < need - 1:
                break
            if I in Iset:
                continue
            for J in range(1, 16):
                if J in Jset:
                    continue
                c = I ^ J
                d = oa_pair_D(I, J)
                if c in Cset or d in Dset:
                    continue
                newC = Cset | {c}
                newD = Dset | {d}
                new_off = []
                bad = False
                for (aa, bb) in pairs:
                    c1, d1 = aa ^ J, oa_pair_D(aa, J)
                    if (c1 in newC and d1 in newD):
                        bad = True
                        break
                    c2, d2 = I ^ bb, oa_pair_D(I, bb)
                    if (c2 in newC and d2 in newD):
                        bad = True
                        break
                    new_off.append((c1, d1))
                    new_off.append((c2, d2))
                if bad:
                    continue
                for (cc, dd) in off:
                    if cc in newC and dd in newD:
                        bad = True
                        break
                if bad:
                    continue
                pairs.append((I, J))
                Iset.add(I)
                Jset.add(J)
                Cset.add(c)
                Dset.add(d)
                old_len = len(off)
                off.extend(new_off)
                rec(pairs, Iset, Jset, Cset, Dset, off, I + 1, need - 1)
                del off[old_len:]
                pairs.pop()
                Iset.remove(I)
                Jset.remove(J)
                Cset.remove(c)
                Dset.remove(d)
                if nodes > node_cap:
                    return

    for J2 in range(1, 16):
        c2 = 1 ^ J2
        d2 = oa_pair_D(1, J2)
        if c2 == 0 or d2 == 0:
            continue
        pairs = [(0, 0), (1, J2)]
        Iset = {0, 1}
        Jset = {0, J2}
        Cset = {0, c2}
        Dset = {0, d2}
        off = [(0 ^ J2, oa_pair_D(0, J2)), (1 ^ 0, oa_pair_D(1, 0))]
        if any(cc in Cset and dd in Dset for cc, dd in off):
            continue
        rec(pairs, Iset, Jset, Cset, Dset, off, 2, r - 2)
        if sols or nodes > node_cap:
            break
    return {
        "N": 16, "r": r, "solutions": len(sols), "nodes": nodes,
        "node_cap": node_cap, "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": sols[0] if sols else None,
    }


# ---------------------------------------------------------------------------
# Fourier / party-permutation certificates
# ---------------------------------------------------------------------------


def hadamard4() -> List[List[int]]:
    return [[1 if (bin(u & x).count("1") % 2 == 0) else -1 for x in range(4)]
            for u in range(4)]


def apply_fourier(T: Tensor, parties: Iterable[int]) -> Tensor:
    H = hadamard4()
    cur = dict(T)
    for p in parties:
        out: Tensor = {}
        for coord, val in cur.items():
            x = coord[p]
            for u in range(4):
                key = list(coord)
                key[p] = u
                key = tuple(key)
                out[key] = out.get(key, 0) + val * H[u][x]
        cur = {k: v for k, v in out.items() if v != 0}
    return cur


def party_permute(T: Tensor, perm: Sequence[int]) -> Tensor:
    return {tuple(coord[i] for i in perm): v for coord, v in T.items()}


def scalar_tensor(T: Tensor, c: int) -> Tensor:
    return {k: v * c for k, v in T.items()}


def coefficient_counts(T: Tensor) -> Dict[str, int]:
    counts: Dict[int, int] = {}
    for v in T.values():
        counts[v] = counts.get(v, 0) + 1
    return {str(k): counts[k] for k in sorted(counts)}


def fourier_report() -> Dict[str, Any]:
    H = hadamard4()
    H2 = matmul_int(H, H)
    perm = (2, 3, 0, 1)
    out: Dict[str, Any] = {
        "H4": H,
        "H4_squared_is_4I": bool(H2 == [[4 if i == j else 0 for j in range(4)]
                                       for i in range(4)]),
        "party_permutation_C_D_A_B": list(perm),
        "transforms": {},
    }
    dims = (4, 4, 4, 4)
    for name, T in (
        ("OA_plus", oa_tensor(False)[1]),
        ("OA_minus", oa_tensor(True)[1]),
        ("T_trivial", twisted_tensor("trivial")[1]),
        ("T_pauli", twisted_tensor("pauli")[1]),
    ):
        F = apply_fourier(T, (0, 1, 2, 3))
        row = {
            "support": len(F),
            "coefficient_counts": coefficient_counts(F),
            "equals_16_permuted": bool(F == scalar_tensor(party_permute(T, perm), 16)),
        }
        if name == "OA_minus":
            row["all_entries_nonzero"] = bool(all(v != 0 for v in F.values()))
            row["support_256"] = bool(len(F) == 256)
        if name == "T_pauli":
            row["support_64"] = bool(len(F) == 64)
            row["not_support_16"] = bool(len(F) != 16)
        out["transforms"][name] = row
    # dual code sizes predicted for the linear support codes
    out["predicted_oa_dual_support"] = 16
    out["predicted_twisted_dual_support"] = 16
    return out


# ---------------------------------------------------------------------------
# hypergraph cut-profile enumeration
# ---------------------------------------------------------------------------


def enumerate_hypergraph_profiles(allow_repeats: bool = True,
                                  min_edge_size: int = 1) -> Dict[str, Any]:
    """Enumerate 4-vertex hypergraph tensors with edge alphabet sizes in
    {2,4}, local dimensions (4,4,4,4) and total support 16.

    ``allow_repeats=True`` allows parallel copies of the same hyperedge
    (multi-hypergraph); ``min_edge_size`` restricts hyperedge sizes.
    """
    verts = (0, 1, 2, 3)
    all_edges = []
    for r in range(min_edge_size, 5):
        for subset in _combinations4(verts, r):
            for d in (2, 4):
                all_edges.append((frozenset(subset), d))
    profiles: Dict[Tuple[int, ...], int] = {}

    def profile_of(edges):
        inc = [[] for _ in verts]
        for ei, (e, d) in enumerate(edges):
            for v in e:
                inc[v].append((ei, d))
        dims = []
        for v in verts:
            p = 1
            for ei, d in inc[v]:
                p *= d
            dims.append(p)
        T: Tensor = {}
        ranges = [range(d) for e, d in edges]
        for vals in _product_ranges(ranges):
            coord = []
            for v in verts:
                lab = 0
                for ei, d in inc[v]:
                    lab = lab * d + vals[ei]
                coord.append(lab)
            T[tuple(coord)] = 1
        return tuple(cut_rank(T, dims, m) for m in canonical_masks(4))

    def rec(start, chosen, vp, sp):
        if sp == 16 and tuple(vp) == (4, 4, 4, 4):
            prof = profile_of(chosen)
            profiles[prof] = profiles.get(prof, 0) + 1
            return
        if sp > 16:
            return
        for i in range(start, len(all_edges)):
            e, d = all_edges[i]
            if sp * d > 16:
                continue
            vp2 = vp[:]
            ok = True
            for v in e:
                vp2[v] *= d
                if vp2[v] > 4:
                    ok = False
            if not ok:
                continue
            chosen.append((e, d))
            rec(i if allow_repeats else i + 1, chosen, vp2, sp * d)
            chosen.pop()

    rec(0, [], [1, 1, 1, 1], 1)
    profile_list = sorted(profiles.keys())
    return {
        "num_profiles": len(profile_list),
        "profiles": [list(p) for p in profile_list],
        "profile_multiplicities": {str(list(p)): profiles[p] for p in profile_list},
        "OA_plus_profile_present": [4, 16, 16, 4, 16, 4, 4] in [list(p) for p in profile_list],
        "twisted_profile_present": [4, 4, 16, 4, 16, 4, 4] in [list(p) for p in profile_list],
        "C4_profile": [4, 4, 16, 4, 4, 4, 4],
        "C4_profile_multiplicity": profiles.get((4, 4, 16, 4, 4, 4, 4), 0),
    }


def _combinations4(vals: Sequence[int], r: int):
    n = len(vals)
    if r < 0 or r > n:
        return
    idx = list(range(r))

    def rec(start, cur):
        if len(cur) == r:
            yield tuple(cur)
            return
        for i in range(start, n):
            cur.append(vals[i])
            yield from rec(i + 1, cur)
            cur.pop()

    yield from rec(0, [])


def _product_ranges(ranges):
    if not ranges:
        yield ()
        return
    for tail in _product_ranges(ranges[1:]):
        for x in ranges[0]:
            yield (x,) + tail


# ---------------------------------------------------------------------------
# GF(2) party-variable ranks and dual weight distribution
# ---------------------------------------------------------------------------


def party_variable_ranks(n: int, kind: str) -> Dict[str, Any]:
    m = 2 * n
    Irows = [1 << b for b in range(m)]
    Jrows = [1 << (m + b) for b in range(m)]
    Wrows = []
    for t in range(n):
        b0, b1 = 2 * t, 2 * t + 1
        Wrows.append(1 << b1)
        Wrows.append((1 << b0) | (1 << b1))
    IJrows = [Irows[i] ^ Jrows[i] for i in range(m)]
    WJrows = [row << m for row in Wrows]
    IWJrows = [Irows[i] ^ WJrows[i] for i in range(m)]
    maps = {
        "A": Irows, "B": Jrows, "C": IJrows,
        "D": IWJrows if kind == "oa" else IJrows,
    }
    pairs = {}
    for p in "ABCD":
        for q in "ABCD":
            if p < q:
                pairs[p + q] = gf2_rank(maps[p] + maps[q], 2 * m)
    return {
        "n": n, "kind": kind, "num_variables": 2 * m,
        "pair_stacked_ranks": pairs,
        "rank_of_party_map": {p: gf2_rank(maps[p], 2 * m) for p in "ABCD"},
        "all_pairs_full_rank": bool(all(v == 2 * m for v in pairs.values())),
        "only_CD_dependent": bool(pairs.get("CD") == m and
                                   all(v == 2 * m for k, v in pairs.items() if k != "CD")),
    }


def _bits_of_label(x: int, width: int = 2) -> List[int]:
    return [(x >> b) & 1 for b in range(width)]


def dual_weight_distribution(kind: str, n: int = 1) -> Dict[str, Any]:
    """Exact Hamming weight distribution of the F2-dual of the support code
    of OA_plus^{xn} or twisted^{xn} (for n=1 only, cheap 8-bit code).

    This audits the weight-2 vs weight-3 distinction: absence of weight-2
    dual vectors does not rule out hyperedges of size >= 3.
    """
    if n != 1:
        raise ValueError("dual_weight_distribution implemented for n=1")
    if kind == "oa":
        words = [tuple(x) for x in oa_rows()]
    elif kind == "twisted":
        words = [tuple(x) for x in twisted_tensor("trivial")[1].keys()]
    else:
        raise ValueError(kind)
    # 4 parties * 2 bits = 8 coordinates
    rows = []
    for w in words:
        bits = []
        for lab in w:
            bits.extend(_bits_of_label(lab))
        mask = 0
        for i, b in enumerate(bits):
            if b:
                mask |= 1 << i
        rows.append(mask)
    dual_basis = gf2_nullspace(rows, 8)
    # enumerate all linear combinations
    vectors = [0]
    for bvec in dual_basis:
        vectors += [v ^ bvec for v in vectors]
    weights: Dict[int, int] = {}
    for v in vectors:
        wt = bin(v).count("1")
        weights[wt] = weights.get(wt, 0) + 1
    # block support weights: number of parties with at least one 1-bit
    blocks: Dict[int, int] = {}
    for v in vectors:
        nb = sum(1 for p in range(4) if ((v >> (2 * p)) & 3) != 0)
        blocks[nb] = blocks.get(nb, 0) + 1
    return {
        "code_dim": 8 - len(dual_basis),
        "dual_dim": len(dual_basis),
        "dual_size": len(vectors),
        "hamming_weight_distribution": {str(k): weights[k] for k in sorted(weights)},
        "party_block_support_distribution": {str(k): blocks[k] for k in sorted(blocks)},
        "weight2_vectors": weights.get(2, 0),
        "weight3_vectors": weights.get(3, 0),
    }


def weight3_dual_relation_witness(kind: str) -> Dict[str, Any]:
    """Explicit weight-3 dual relation in the support code (n=1)."""
    if kind == "oa":
        words = [tuple(x) for x in oa_rows()]
        rel = all((_bits_of_label(w[0])[b] ^ _bits_of_label(w[1])[b]
                   ^ _bits_of_label(w[2])[b]) == 0
                  for w in words for b in (0, 1))
        return {"relation": "A ^ B ^ C = 0 (bitwise, both bits)", "holds": bool(rel)}
    words = [tuple(x) for x in twisted_tensor("trivial")[1].keys()]
    rel1 = all((_bits_of_label(w[0])[b] ^ _bits_of_label(w[1])[b]
                ^ _bits_of_label(w[2])[b]) == 0
               for w in words for b in (0, 1))
    rel2 = all((_bits_of_label(w[0])[b] ^ _bits_of_label(w[1])[b]
                ^ _bits_of_label(w[3])[b]) == 0
               for w in words for b in (0, 1))
    rel3 = all(w[2] == w[3] for w in words)
    return {"relation_ABC": "A ^ B ^ C = 0", "holds_ABC": bool(rel1),
            "holds_ABD": bool(rel2), "C_equals_D": bool(rel3)}


# ---------------------------------------------------------------------------
# tightness linear systems (exact rational nullspaces)
# ---------------------------------------------------------------------------


def nullspace_fraction(eqs: Sequence[Tuple[Sequence[int], int]],
                       ncols: int) -> Dict[str, Any]:
    A = [[F(x) for x in coeffs] + [F(rhs)] for coeffs, rhs in eqs]
    m = len(A)
    rank = 0
    pivots: List[int] = []
    for col in range(ncols):
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = F(1) / A[rank][col]
        for j in range(col, ncols + 1):
            A[rank][j] *= inv
        for r in range(m):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, ncols + 1):
                    A[r][j] -= f * A[rank][j]
        pivots.append(col)
        rank += 1
        if rank == m:
            break
    free = [c for c in range(ncols) if c not in pivots]
    basis = []
    for fcol in free:
        vec = [F(0)] * ncols
        vec[fcol] = F(1)
        for r, pcol in enumerate(pivots):
            vec[pcol] = -A[r][fcol]
        basis.append(vec)
    return {"rank": rank, "dim": len(basis), "basis": basis}


def tightness_report(T: Tensor) -> Dict[str, Any]:
    support = sorted(T.keys())
    eqs = []
    for tup in support:
        coeff = [0] * 16
        for p, val in enumerate(tup):
            coeff[p * 4 + val] += 1
        eqs.append((coeff, 0))
    ns = nullspace_fraction(eqs, 16)
    party_constant = []
    for p in range(4):
        const = True
        for vec in ns["basis"]:
            vals = vec[p * 4:(p + 1) * 4]
            if len(set(vals)) > 1:
                const = False
                break
        party_constant.append(bool(const))
    return {
        "rank": ns["rank"],
        "dim": ns["dim"],
        "party_projection_constant_on_solution_space": party_constant,
        "tight_in_standard_basis_possible": bool(ns["dim"] > 0 and not any(party_constant)),
    }


# ---------------------------------------------------------------------------
# graph cuts for G_m
# ---------------------------------------------------------------------------


def _gm_edges(m: int) -> List[Tuple[int, int]]:
    return [(0, 1), (1, 2), (0, 2)] + [(0, 3 + r) for r in range(m)]


def graph_cut_edge_counts(m: int) -> Dict[str, int]:
    out = {}
    for mask in canonical_masks(m + 3):
        cnt = 0
        for u, v in _gm_edges(m):
            if ((mask >> u) & 1) != ((mask >> v) & 1):
                cnt += 1
        out[str(mask)] = cnt
    return out


def graph_cut_ranks_formula(m: int) -> List[int]:
    return [1 << graph_cut_edge_counts(m)[str(mask)]
            for mask in canonical_masks(m + 3)]


def max_cut_gm(m: int) -> int:
    n = m + 3
    best = 0
    for S in range(1 << n):
        cnt = sum(1 for u, v in _gm_edges(m)
                  if ((S >> u) & 1) != ((S >> v) & 1))
        if cnt > best:
            best = cnt
    return best


def min_cut_gm(m: int) -> int:
    n = m + 3
    best = None
    for S in range(1, 1 << n):
        if S == (1 << n) - 1:
            break
        cnt = sum(1 for u, v in _gm_edges(m)
                  if ((S >> u) & 1) != ((S >> v) & 1))
        if best is None or cnt < best:
            best = cnt
    return best if best is not None else 0


def t2_r_upper_and_gauge(m: int) -> Dict[str, Any]:
    """Exact look at T2_m: support upper bound and singleton-A flattening rank."""
    dims, T = t2_family(m)
    prof = profile_ranks(T, dims)
    return {
        "m": m,
        "dims": list(dims),
        "support": len(T),
        "support_is_4_2_pow_m": bool(len(T) == 4 * (1 << m)),
        "profile": prof,
        "max_rank": max(prof),
        "min_rank": min(prof),
    }


# ---------------------------------------------------------------------------
# S_{1/5}, Q_{12/13} declared spectra
# ---------------------------------------------------------------------------

S_SPECTRA = {
    1: [F(1, 2), F(1, 2)],
    3: [F(2, 5), F(2, 5), F(1, 10), F(1, 10)],
    5: [F(9, 10), F(1, 10)],
    7: [F(1, 2), F(1, 2)],
    9: [F(2, 5), F(2, 5), F(1, 10), F(1, 10)],
    11: [F(1, 2), F(1, 2)],
    13: [F(1, 2), F(1, 2)],
}

Q_SPECTRA = {
    1: [F(1, 2), F(1, 2)],
    3: [F(4, 13), F(4, 13), F(4, 13), F(1, 13)],
    5: [F(49, 52), F(1, 52), F(1, 52), F(1, 52)],
    7: [F(1, 2), F(1, 2)],
    9: [F(25, 52), F(9, 52), F(9, 52), F(9, 52)],
    11: [F(1, 2), F(1, 2)],
    13: [F(1, 2), F(1, 2)],
}


# ---------------------------------------------------------------------------
# additional independent helpers for the Wave-8 audit
# ---------------------------------------------------------------------------


def toy_weight_2d(a: int, b: int) -> int:
    """w(s^a t^b) = 2^{a + min(a,b)} for the abstract toy semiring N[s,t]."""
    return 1 << (a + min(a, b))


def toy_weight_1d(n: int) -> int:
    """w_1(s^n) = 2^{n + floor(n/2)} for the one-generator toy N[s]."""
    return 1 << (n + n // 2)


def t_g1() -> Tensor:
    """T(G_1) = sum_{a,b in F_2} |a,b,a+b,a+b>, four qubits (dims 2^4)."""
    T: Tensor = {}
    for a in range(2):
        for b in range(2):
            T[(a, b, a ^ b, a ^ b)] = 1
    return T


def graph_state_path4() -> Tensor:
    """Unnormalised 4-qubit path P4 graph state on vertices 0-1-2-3."""
    edges = [(0, 1), (1, 2), (2, 3)]
    T: Tensor = {}
    for x in _bit_tuples(4):
        sign = 1
        for u, v in edges:
            if x[u] and x[v]:
                sign = -sign
        T[x] = sign
    return T


def apply_h_qubits(T: Tensor, qubits: Sequence[int]) -> Tensor:
    H = [[1, 1], [1, -1]]
    cur = dict(T)
    for q in qubits:
        out: Tensor = {}
        for coord, val in cur.items():
            x = coord[q]
            for u in range(2):
                key = list(coord)
                key[q] = u
                key = tuple(key)
                out[key] = out.get(key, 0) + val * H[u][x]
        cur = {k: v for k, v in out.items() if v != 0}
    return cur


def cluster_equivalence_certificate() -> Dict[str, Any]:
    H2 = [[1, 1], [1, -1]]
    H2_sq = [[sum(H2[i][k] * H2[k][j] for k in range(2)) for j in range(2)]
             for i in range(2)]
    G = graph_state_path4()
    mapped = apply_h_qubits(G, [1, 3])
    target = t_g1()
    return {
        "graph_edges": [[0, 1], [1, 2], [2, 3]],
        "hadamard_qubits": [1, 3],
        "H2_squared_is_2I": bool(H2_sq == [[2, 0], [0, 2]]),
        "H_tensor2_path4_equals_4_TG1": bool(mapped == {k: 4 * v for k, v in target.items()}),
        "TG1_support": sorted([list(k) for k in target]),
        "TG1_profile": profile_ranks(target, (2, 2, 2, 2)),
    }


def g1_square_equals_t_trivial() -> bool:
    """T(G_1)^{x2} with pair labels a*2+b equals T_trivial."""
    sq: Tensor = {}
    for (a, b, c0, d0), v in t_g1().items():
        for (a2, b2, c2, d2), v2 in t_g1().items():
            key = (a * 2 + a2, b * 2 + b2, c0 * 2 + c2, d0 * 2 + d2)
            sq[key] = sq.get(key, 0) + v * v2
    return sq == twisted_tensor("trivial")[1]


def t_trivial_square_equals_t_g2() -> bool:
    """T_trivial^{x2} has support exactly {(A,B,A^B,A^B)} on 16 labels."""
    _, T = twisted_tensor("trivial")
    _, TS = tensor_square(T)
    want = {(A, B, A ^ B, A ^ B) for A in range(16) for B in range(16)}
    return set(TS.keys()) == want and set(TS.values()) == {1}


def direct_sum_unit4(r: int, s: int) -> Tuple[Tuple[int, ...], Tensor]:
    d = r + s
    T: Tensor = {}
    for j in range(d):
        T[(j, j, j, j)] = 1
    return (d, d, d, d), T


def product_unit4(r: int, s: int) -> Tuple[Tuple[int, ...], Tensor]:
    d = r * s
    T: Tensor = {}
    for i in range(r):
        for j in range(s):
            k = s * i + j
            T[(k, k, k, k)] = 1
    return (d, d, d, d), T
