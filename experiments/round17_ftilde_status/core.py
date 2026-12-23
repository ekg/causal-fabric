"""Exact core for Round-17 Wave-8 lane ``round17_ftilde_status``.

Owned lane paths only.  All arithmetic is exact: Python ``int``,
:class:`fractions.Fraction`, exact quadratic-symbol data (entries of the
filter diag(1, sqrt(2)) are recorded through exact squared norms in ``Q`` and
the symbolic element sqrt(2) in ``Q(sqrt(2)) subset Q(sqrt(2), i)``), and
symbolic formulas.  No floating point, randomness, wall clock, third-party
library or sibling-lane import occurs in this module, ``sections.py``,
``run_all.py``, ``data/results.json`` or ``manifest.json``.

Conventions
-----------
* A ``k``-tensor is a pair ``(dims, supp)`` where ``dims`` is a tuple of
  positive ints and ``supp`` maps index tuples of length ``k`` to nonzero
  integer amplitudes.  Scaling a tensor by a nonzero integer does not change
  its normalized bipartition spectra.
* A bipartition of ``[k]`` is a canonical mask ``m`` with bit 0 set and
  ``m != (1 << k) - 1``.  For ``k = 4`` the canonical masks in increasing
  order are ``(1, 3, 5, 7, 9, 11, 13)``.
* For a pure tensor with integer flattening matrix ``M`` (rows = side ``m``,
  columns = complement), ``rho_m = M M^T / <T,T>``; the nonzero spectrum is
  the rational spectrum of the integer Gram matrix ``G = M M^T`` divided by
  ``tr G``.  A candidate rational spectrum is certified by exact equality of
  the characteristic polynomial over ``Q``.
* ``H(p) = -sum_i p_i log_2 p_i`` is never evaluated in floating point.  For
  rational ``p_i = a_i / D`` (``sum a_i = D``) we use
  ``2^{D H(p)} = D^D / prod_i a_i^{a_i}`` and decide every comparison by
  exact integer/Fraction powers.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd
from typing import Dict, List, Sequence, Tuple

F = Fraction
Support = Dict[Tuple[int, ...], int]
Tensor = Tuple[Tuple[int, ...], Support]
Matrix = List[List[int]]

CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


# ---------------------------------------------------------------------------
# exact integer / rational linear algebra
# ---------------------------------------------------------------------------


def rank_int(M: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q of an integer matrix."""
    if not M or not M[0]:
        return 0
    A = [[int(x) for x in row] for row in M]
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
                    g = gcd(g, abs(x))
                if g > 1:
                    A[i] = [x // g for x in A[i]]
        r += 1
        if r == m:
            break
    return r


def transpose(M: Sequence[Sequence[int]]) -> Matrix:
    if not M:
        return []
    return [[M[i][j] for i in range(len(M))] for j in range(len(M[0]))]


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> Matrix:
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


def det_fraction(M: Sequence[Sequence[Fraction]]) -> Fraction:
    """Exact determinant over Q by Gaussian elimination."""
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


def charpoly_fraction(M: Sequence[Sequence[Fraction]]) -> List[Fraction]:
    """Coefficients of det(x I - M) over Q, low degree first.

    Faddeev-LeVerrier for the small matrices (<= 4 x 4) used here.
    """
    n = len(M)
    if n == 0:
        return [F(1)]
    A = [[F(x) for x in row] for row in M]
    # power traces
    powers = [A]
    for _ in range(1, n):
        powers.append([[sum(powers[-1][i][k] * A[k][j]
                              for k in range(n)) for j in range(n)]
                       for i in range(n)])
    traces = [sum(powers[k][i][i] for i in range(n)) for k in range(n)]
    # c_0 = 1, c_k = -(1/k) sum_{j=1}^k c_{k-j} tr(A^j)
    cs = [F(1)]
    for k in range(1, n + 1):
        s = F(0)
        for j in range(1, k + 1):
            s += cs[k - j] * traces[j - 1]
        cs.append(-s / k)
    # det(x I - A) = sum_{k=0}^n c_k x^{n-k}; low-to-high
    return [cs[n - k] for k in range(n + 1)]


def poly_from_spectrum(spec: Sequence[Fraction]) -> List[Fraction]:
    """Monic polynomial prod_i (x - lambda_i), low degree first."""
    coeffs = [F(1)]
    for lam in spec:
        new = [F(0)] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            new[i] -= c * lam
            new[i + 1] += c
        coeffs = new
    return coeffs


# ---------------------------------------------------------------------------
# tensors, flattenings, exact rational spectra
# ---------------------------------------------------------------------------


def mask_side(mask: int, k: int) -> List[int]:
    return [i for i in range(k) if (mask >> i) & 1]


def flatten_matrix(T: Tensor, mask: int) -> Tuple[Matrix, int, int]:
    dims, supp = T
    k = len(dims)
    side = mask_side(mask, k)
    other = [i for i in range(k) if i not in side]
    d_side = 1
    for i in side:
        d_side *= dims[i]
    d_other = 1
    for i in other:
        d_other *= dims[i]

    def flatten_index(idx: Tuple[int, ...], part: List[int]) -> int:
        out = 0
        for i in part:
            out = out * dims[i] + idx[i]
        return out

    M = [[0] * d_other for _ in range(d_side)]
    for idx, amp in supp.items():
        M[flatten_index(idx, side)][flatten_index(idx, other)] += amp
    return M, d_side, d_other


def gram_matrix(T: Tensor, mask: int) -> Tuple[Matrix, int]:
    M, d_side, _ = flatten_matrix(T, mask)
    G = matmul_int(M, transpose(M))
    norm2 = sum(amp * amp for amp in T[1].values())
    # tr(G) must equal norm2
    tr = sum(G[i][i] for i in range(d_side))
    if tr != norm2:
        raise ValueError("trace mismatch")
    return G, norm2


def certified_spectrum(T: Tensor, mask: int,
                       expected: Sequence[Fraction]) -> Dict[str, object]:
    G, norm2 = gram_matrix(T, mask)
    n = len(G)
    Gf = [[F(x) for x in row] for row in G]
    cp = charpoly_fraction(Gf)
    padded = [F(lam) for lam in expected] + [F(0)] * (n - len(expected))
    want = poly_from_spectrum([lam * norm2 for lam in padded])
    ok = (cp == want) and (sum(F(lam) for lam in expected) == F(1)) \
        and rank_int(G) == sum(1 for lam in expected if lam != 0)
    return {
        "mask": mask,
        "rank": rank_int(G),
        "norm2": norm2,
        "charpoly_matches_expected": ok,
        "expected_normalized_spectrum": [str(F(x)) for x in expected],
    }


def profile_ranks(T: Tensor) -> List[int]:
    return [rank_int(gram_matrix(T, m)[0]) for m in CANONICAL_MASKS_4]


def tensor_flat(T: Tensor) -> bool:
    """All canonical cuts have uniform nonzero spectrum (flat)."""
    for m in CANONICAL_MASKS_4:
        G, norm2 = gram_matrix(T, m)
        r = rank_int(G)
        if r == 0:
            continue
        # check G = (norm2 / r) * P for a rank-r orthogonal projector:
        # equivalently G^2 = (norm2 / r) G exactly and tr G = norm2.
        G2 = matmul_int(G, G)
        for i in range(len(G)):
            for j in range(len(G)):
                if F(G2[i][j]) != F(norm2, r) * F(G[i][j]):
                    return False
    return True


# ---------------------------------------------------------------------------
# declared exact integer tensors S_{1/5}, Q_{12/13}
# ---------------------------------------------------------------------------


def tensor_S_1_5() -> Tensor:
    """Integer representative of S_{1/5}: amplitudes 1,1,2,2.

    S_p = sqrt(p/2)(e1^4 + e2^4)
          + sqrt((1-p)/2)(e1 e2 e1 e2 + e2 e1 e2 e1).
    At p = 1/5 the amplitude ratio is 1 : 2; multiply by sqrt(10).
    """
    supp = {
        (0, 0, 0, 0): 1,
        (1, 1, 1, 1): 1,
        (0, 1, 0, 1): 2,
        (1, 0, 1, 0): 2,
    }
    return (2, 2, 2, 2), supp


def tensor_Q_12_13() -> Tensor:
    """Integer representative of Q_{12/13} in the Bell-product basis.

    Bell vectors are unnormalized integer vectors:
      Phi+ = e0e0 + e1e1, Phi- = e0e0 - e1e1,
      Psi+ = e0e1 + e1e0, Psi- = e0e1 - e1e0.
    Q_gamma = sqrt(1-gamma) Psi- Psi-
          + sqrt(gamma/3)(Phi+ Phi+ + Phi- Phi- + Psi+ Psi+).
    At gamma = 12/13 the Bell-product coefficients have ratio 1 : 2.
    Multiplying the normalized state by 2*sqrt(13) gives Bell-product
    coefficients 1 and 2 on these unnormalized integer Bell vectors; the
    expanded computational support has amplitudes {1,3,4} and norm^2 = 52.
    """
    def bell(sign: int, swap: bool):
        out: Dict[Tuple[int, int], int] = {}
        if swap:
            out[(0, 1)] = 1
            out[(1, 0)] = sign
        else:
            out[(0, 0)] = 1
            out[(1, 1)] = sign
        return out

    terms = [
        (1, bell(-1, True), bell(-1, True)),
        (2, bell(1, False), bell(1, False)),
        (2, bell(-1, False), bell(-1, False)),
        (2, bell(1, True), bell(1, True)),
    ]
    supp: Dict[Tuple[int, ...], int] = {}
    for coef, left, right in terms:
        for (i, j), a in left.items():
            for (k, l), b in right.items():
                idx = (i, j, k, l)
                supp[idx] = supp.get(idx, 0) + coef * a * b
    supp = {k: v for k, v in supp.items() if v != 0}
    return (2, 2, 2, 2), supp


# ---------------------------------------------------------------------------
# exact rational entropy utilities
# ---------------------------------------------------------------------------


def entropy_power(weights: Sequence[int]) -> Fraction:
    """Return 2^{D H(p)} for p_i = weights[i]/D, D = sum weights.

    Exact identity: 2^{D H(p)} = D^D / prod_i weights_i^{weights_i}.
    Zero weights contribute factor 1 and are skipped.
    """
    ws = [int(w) for w in weights if int(w) > 0]
    D = sum(ws)
    num = D ** D
    den = 1
    for w in ws:
        den *= w ** w
    return F(num, den)


def entropy_cmp_rational(weights_a: Sequence[int],
                         weights_b: Sequence[int]) -> int:
    """Compare H(weights_a/sum) and H(weights_b/sum) exactly.

    Returns -1, 0 or 1.  Uses R_a^{D_b} ? R_b^{D_a} where
    R_a = 2^{D_a H_a}, R_b = 2^{D_b H_b}.
    """
    wa = [int(w) for w in weights_a if int(w) > 0]
    wb = [int(w) for w in weights_b if int(w) > 0]
    Da, Db = sum(wa), sum(wb)
    Ra = entropy_power(wa)
    Rb = entropy_power(wb)
    left = Ra ** Db
    right = Rb ** Da
    return -1 if left < right else (0 if left == right else 1)


def entropy_gt_rational(weights: Sequence[int], r: Fraction) -> bool:
    """Return H(weights/sum) > r for rational r exactly."""
    ws = [int(w) for w in weights if int(w) > 0]
    D = sum(ws)
    R = entropy_power(ws)  # 2^{D H}
    # H > p/q  <=>  R^q > 2^{D p}
    p, q = r.numerator, r.denominator
    return R ** q > 2 ** (D * p)


# ---------------------------------------------------------------------------
# fixed declared flat/unit tensor checks
# ---------------------------------------------------------------------------


def unit_tensor(k: int, r: int) -> Tensor:
    dims = tuple([r] * k)
    supp = {tuple([i] * k): 1 for i in range(r)}
    return dims, supp


def direct_sum_unit(k: int, r: int, s: int) -> Tensor:
    dims = tuple([r + s] * k)
    supp = {tuple([i] * k): 1 for i in range(r + s)}
    return dims, supp


# ---------------------------------------------------------------------------
# exact toy semiring checks (self-contained)
# ---------------------------------------------------------------------------


def toy_weight_2d(a: int, b: int) -> int:
    """w(s^a t^b) = 2^{a + min(a,b)}."""
    return 2 ** (a + min(a, b))


def toy_weight_1d(n: int) -> int:
    """w_1(s^n) = 2^{n + floor(n/2)}."""
    return 2 ** (n + n // 2)


# ---------------------------------------------------------------------------
# exact determinant/Pinsker rational ladder (BCFLN Lemma 3.9 + Prop A.1)
# ---------------------------------------------------------------------------


def determinant_ladder(c1: Fraction, n_max: int) -> List[Dict[str, str]]:
    out = []
    for n in range(1, n_max + 1):
        d = 4 ** n
        exponent = n * 4 ** (n - 1)
        cn = c1 ** exponent
        eps = cn * (d ** d)
        gap = (1 - eps) ** 2 / (8 * 16 ** n)
        out.append({
            "n": str(n),
            "d_n": str(d),
            "c_n_exponent": str(exponent),
            "c_n": str(cn),
            "eps_n": str(eps),
            "eps_lt_1": str(bool(eps < 1)),
            "pinsker_gap_Delta_n_lower": str(gap),
            "pinsker_gap_over_n": str(gap / n),
        })
    return out
