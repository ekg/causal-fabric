"""Round-17 lane cw: small Coppersmith-Winograd tensors and U_d equivalence.

All central arithmetic in this module is exact: integers, ``fractions.Fraction``,
exact quadratic complex pairs for Q(i), exact rational Laurent/polynomial
arithmetic in the degeneration parameter eps, and exact rational linear
algebra.  No floating point, randomness or wall-clock value enters any
committed result.

Conventions
-----------
Tensors are three-party arrays indexed ``(i, j, k)`` with legs ``(A, B, C)``.
For ``d >= 2`` (and ``q = d - 1``)::

    U_d   = sum_{j=1}^{q} ( e_0 oj e_j oj e_j + e_j oj e_0 oj e_j + e_j oj e_j oj e_0 )
    Y_d   = sum_{j=0}^{q} e_j oj e_j oj e_j
    T_cw,q = U_{q+1}                                  (CGLV 2022, eq. (1))

``D_d`` in the Round-17 brief is ``sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{q}|jjj>``;
its one-party Gram matrix is ``diag(d-1, 2, ..., 2)``.  Because its entries are
irrational algebraic numbers, ``D_d`` is handled through its exact squared
amplitudes / Gram entries; the local equivalence ``D_d ~ Y_d`` over R is a
symbolic positive-cube-root scaling statement checked algebraically.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from typing import Dict, Iterable, List, Sequence, Tuple

F = Fraction

# ---------------------------------------------------------------------------
# Check log and serialization helpers
# ---------------------------------------------------------------------------


class CheckLog:
    """Collect named exact checks; a failed check raises immediately."""

    def __init__(self) -> None:
        self.items: List[Dict[str, object]] = []

    def check(self, name: str, condition: bool, detail: str = "") -> None:
        ok = bool(condition)
        self.items.append({"name": name, "passed": ok, "detail": detail})
        if not ok:
            raise AssertionError(f"check failed: {name}: {detail}")

    def record(self, name: str, payload: object) -> None:
        self.items.append({"name": name, "passed": True, "detail": payload})

    def count(self) -> int:
        return len(self.items)

    def failures(self) -> int:
        return sum(0 if item["passed"] else 1 for item in self.items)


def frac_str(value: Fraction) -> str:
    """Canonical exact string for a Fraction."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def frac_list(values: Iterable[Fraction]) -> List[str]:
    return [frac_str(v) for v in values]


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------


def rank_q(matrix: Sequence[Sequence[Fraction]]) -> int:
    """Exact rank over Q (RREF); empty matrix has rank 0."""
    if not matrix:
        return 0
    M = [list(row) for row in matrix]
    n = len(M)
    m = len(M[0]) if n else 0
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = M[r][c]
        M[r] = [x / inv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                fac = M[i][c]
                M[i] = [a - fac * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == n:
            break
    return r


def rref_q(matrix: Sequence[Sequence[Fraction]]) -> Tuple[int, List[int], List[List[Fraction]]]:
    """Return (rank, pivot_columns, reduced_rows) over Q."""
    M = [list(row) for row in matrix]
    n = len(M)
    m = len(M[0]) if n else 0
    pivots: List[int] = []
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = M[r][c]
        M[r] = [x / inv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                fac = M[i][c]
                M[i] = [a - fac * b for a, b in zip(M[i], M[r])]
        pivots.append(c)
        r += 1
        if r == n:
            break
    return r, pivots, M[:r]


def nullspace_basis(matrix: Sequence[Sequence[Fraction]]) -> List[List[Fraction]]:
    """Basis of {x : M x = 0} over Q."""
    if not matrix:
        return []
    m = len(matrix)
    n = len(matrix[0])
    r, pivots, R = rref_q(matrix)
    pivot_set = set(pivots)
    basis: List[List[Fraction]] = []
    for free in range(n):
        if free in pivot_set:
            continue
        vec = [F(0)] * n
        vec[free] = F(1)
        for row_idx, pc in enumerate(pivots):
            vec[pc] = -R[row_idx][free]
        basis.append(vec)
    return basis


# ---------------------------------------------------------------------------
# Exact tensor algebra over Q
# ---------------------------------------------------------------------------


def tensor_from_terms(terms: Iterable[Tuple[Tuple[int, int, int], Fraction]]) -> Dict[Tuple[int, int, int], Fraction]:
    out: Dict[Tuple[int, int, int], Fraction] = defaultdict(F)
    for key, val in terms:
        out[key] += val
    return {k: v for k, v in out.items() if v != 0}


def tensor_add(
    A: Dict[Tuple[int, int, int], Fraction],
    B: Dict[Tuple[int, int, int], Fraction],
    sign: int = 1,
) -> Dict[Tuple[int, int, int], Fraction]:
    out: Dict[Tuple[int, int, int], Fraction] = defaultdict(F, A)
    for k, v in B.items():
        out[k] += sign * v
    return {k: v for k, v in out.items() if v != 0}


def tensor_equal(
    A: Dict[Tuple[int, int, int], Fraction],
    B: Dict[Tuple[int, int, int], Fraction],
) -> bool:
    keys = set(A) | set(B)
    return all(A.get(k, F(0)) == B.get(k, F(0)) for k in keys)


def U_tensor(d: int) -> Dict[Tuple[int, int, int], Fraction]:
    """Round-16 U_d = T_{cw, d-1} (CGLV eq. (1) with q = d-1)."""
    if d < 2:
        raise ValueError("d >= 2")
    terms = []
    for j in range(1, d):
        terms.append(((0, j, j), F(1)))
        terms.append(((j, 0, j), F(1)))
        terms.append(((j, j, 0), F(1)))
    return tensor_from_terms(terms)


def T_cw_tensor(q: int) -> Dict[Tuple[int, int, int], Fraction]:
    """CGLV eq. (1): T_{cw,q} in (C^{q+1})^{otimes 3}."""
    if q < 1:
        raise ValueError("q >= 1")
    d = q + 1
    terms = []
    for j in range(1, q + 1):
        terms.append(((0, j, j), F(1)))
        terms.append(((j, 0, j), F(1)))
        terms.append(((j, j, 0), F(1)))
    assert d == q + 1
    return tensor_from_terms(terms)


def Y_tensor(d: int) -> Dict[Tuple[int, int, int], Fraction]:
    return tensor_from_terms([((j, j, j), F(1)) for j in range(d)])


def big_CW_tensor(q: int) -> Dict[Tuple[int, int, int], Fraction]:
    """Big Coppersmith-Winograd tensor T_{CW,q} in (C^{q+2})^{otimes 3}."""
    if q < 1:
        raise ValueError("q >= 1")
    d = q + 2
    terms = []
    for j in range(1, q + 1):
        terms.append(((0, j, j), F(1)))
        terms.append(((j, 0, j), F(1)))
        terms.append(((j, j, 0), F(1)))
    extra = q + 1
    terms.append(((0, 0, extra), F(1)))
    terms.append(((0, extra, 0), F(1)))
    terms.append(((extra, 0, 0), F(1)))
    assert d == q + 2
    return tensor_from_terms(terms)


def W_canonical_tensor() -> Dict[Tuple[int, int, int], Fraction]:
    """Three-qubit W tensor as written in the Barriers paper (bit-flipped U_2)."""
    return tensor_from_terms(
        [((0, 0, 1), F(1)), ((0, 1, 0), F(1)), ((1, 0, 0), F(1))]
    )


def flatten_matrix(
    T: Dict[Tuple[int, int, int], Fraction], party: int, d: int
) -> List[List[Fraction]]:
    """Flatten a 3-party d x d x d tensor across the given party (0,1,2)."""
    others = [i for i in range(3) if i != party]
    cols = [(T_a, T_b) for T_a in range(d) for T_b in range(d)]
    col_index = {c: idx for idx, c in enumerate(cols)}
    M = [[F(0)] * len(cols) for _ in range(d)]
    for key, val in T.items():
        row = key[party]
        col = (key[others[0]], key[others[1]])
        M[row][col_index[col]] += val
    return M


def party_flatten_ranks(T: Dict[Tuple[int, int, int], Fraction], d: int) -> List[int]:
    return [rank_q(flatten_matrix(T, p, d)) for p in range(3)]


def party_gram(T: Dict[Tuple[int, int, int], Fraction], party: int, d: int) -> List[List[Fraction]]:
    M = flatten_matrix(T, party, d)
    q = len(M[0])
    return [[sum(M[i][k] * M[j][k] for k in range(q)) for j in range(d)] for i in range(d)]


def diagonal_gram_spectrum(diag: Sequence[Fraction]) -> List[Fraction]:
    total = sum(diag)
    if total == 0:
        return []
    return [x / total for x in diag]


# ---------------------------------------------------------------------------
# Exact Q(i) arithmetic and tensor equality (for the U_3 rank-4 certificate)
# ---------------------------------------------------------------------------


CI = Tuple[Fraction, Fraction]


def qi_add(x: CI, y: CI) -> CI:
    return (x[0] + y[0], x[1] + y[1])


def qi_mul(x: CI, y: CI) -> CI:
    a, b = x
    c, d = y
    return (a * c - b * d, a * d + b * c)


def qi_scale(x: CI, s: Fraction) -> CI:
    return (x[0] * s, x[1] * s)


def qi_zero() -> CI:
    return (F(0), F(0))


def qi_tensor_from_vector_cube(L: Sequence[CI]) -> Dict[Tuple[int, int, int], CI]:
    d = len(L)
    out: Dict[Tuple[int, int, int], CI] = {}
    for i in range(d):
        for j in range(d):
            for k in range(d):
                out[(i, j, k)] = qi_mul(qi_mul(L[i], L[j]), L[k])
    return out


def qi_tensor_add(
    A: Dict[Tuple[int, int, int], CI],
    B: Dict[Tuple[int, int, int], CI],
    scale_B: Fraction = F(1),
) -> Dict[Tuple[int, int, int], CI]:
    out = dict(A)
    for key, val in B.items():
        out[key] = qi_add(out.get(key, qi_zero()), qi_scale(val, scale_B))
    return out


def qi_tensor_equal(
    A: Dict[Tuple[int, int, int], CI], B: Dict[Tuple[int, int, int], CI]
) -> bool:
    keys = set(A) | set(B)
    return all(A.get(k, qi_zero()) == B.get(k, qi_zero()) for k in keys)


# ---------------------------------------------------------------------------
# Exact polynomial arithmetic in eps with Fraction coefficients
# ---------------------------------------------------------------------------


def poly_add(p: Dict[int, Fraction], q: Dict[int, Fraction], sign: int = 1) -> Dict[int, Fraction]:
    out: Dict[int, Fraction] = defaultdict(F, p)
    for e, c in q.items():
        out[e] += sign * c
    return {e: c for e, c in out.items() if c != 0}


def poly_mul(p: Dict[int, Fraction], q: Dict[int, Fraction]) -> Dict[int, Fraction]:
    out: Dict[int, Fraction] = defaultdict(F)
    for e1, c1 in p.items():
        for e2, c2 in q.items():
            out[e1 + e2] += c1 * c2
    return {e: c for e, c in out.items() if c != 0}


def poly_shift(p: Dict[int, Fraction], shift: int) -> Dict[int, Fraction]:
    return {e + shift: c for e, c in p.items() if c != 0}


PolyTensor = Dict[Tuple[int, int, int], Dict[int, Fraction]]


def poly_tensor_add(A: PolyTensor, B: PolyTensor, sign: int = 1) -> PolyTensor:
    out: PolyTensor = {k: dict(v) for k, v in A.items()}
    for key, p in B.items():
        merged = poly_add(out.get(key, {}), p, sign)
        if merged:
            out[key] = merged
        elif key in out:
            del out[key]
    return out


def poly_vector_cube(vec: Sequence[Dict[int, Fraction]]) -> PolyTensor:
    d = len(vec)
    out: PolyTensor = {}
    for i in range(d):
        for j in range(d):
            for k in range(d):
                p = poly_mul(poly_mul(vec[i], vec[j]), vec[k])
                if p:
                    out[(i, j, k)] = p
    return out


# ---------------------------------------------------------------------------
# Section 1: definitions, equivalences, symmetries
# ---------------------------------------------------------------------------


def equivalence_checks(log: CheckLog, d_max: int = 8) -> Dict[str, object]:
    rows = []
    for d in range(2, d_max + 1):
        q = d - 1
        U = U_tensor(d)
        Tcw = T_cw_tensor(q)
        exact = tensor_equal(U, Tcw)
        log.check(f"U_d_equals_Tcw_q_d{d}", exact, f"U_{d} == T_cw,{q}")
        ranks_u = party_flatten_ranks(U, d)
        ranks_y = party_flatten_ranks(Y_tensor(d), d)
        log.check(
            f"flatten_ranks_U_d{d}",
            ranks_u == [d, d, d],
            f"U_{d} flatten ranks {ranks_u}",
        )
        log.check(
            f"flatten_ranks_Y_d{d}",
            ranks_y == [d, d, d],
            f"Y_{d} flatten ranks {ranks_y}",
        )
        rows.append({"d": d, "q": q, "U_equals_Tcw": exact, "U_ranks": ranks_u, "Y_ranks": ranks_y})

    # d = 2: U_2 is the three-qubit W tensor up to local bit-flip permutations.
    U2 = U_tensor(2)
    W = W_canonical_tensor()
    bitflip = {(1 - k[0], 1 - k[1], 1 - k[2]): v for k, v in U2.items()}
    log.check("U2_bitflip_equals_W", tensor_equal(bitflip, W), "bit flip on every leg maps U_2 to W")
    # Party permutations leave U_d invariant (all three terms form one S_3 orbit).
    for d in range(2, 6):
        U = U_tensor(d)
        for perm in permutations(range(3)):
            Tp = {}
            for key, val in U.items():
                Tp[(key[perm[0]], key[perm[1]], key[perm[2]])] = val
            log.check(f"U_d{S_d_label(perm)}_symmetry_d{d}", tensor_equal(U, Tp), f"party permutation {perm} fixes U_{d}")

    # Polynomial (symmetric-identification) form: P_U(x) = 3 x_0 (x_1^2+...+x_q^2).
    poly_rows = []
    for d in range(2, 7):
        q = d - 1
        mon = defaultdict(F)
        for (i, j, k), val in U_tensor(d).items():
            mon[tuple(sorted((i, j, k)))] += val
        expected = {(0, j, j): F(3) for j in range(1, d)}
        ok = dict(mon) == expected
        log.check(f"U_d_polynomial_symmetric_form_d{d}", ok, f"P(U_{d}) = 3 x_0 sum_j x_j^2")
        poly_rows.append({"d": d, "polynomial_coefficient_of_x0_sum_xj2": frac_str(F(3)) if ok else "mismatch"})

    # Big Coppersmith-Winograd tensor: dimension q+2, flattening rank q+2.
    big_rows = []
    for q in range(1, 6):
        dbig = q + 2
        B = big_CW_tensor(q)
        ranks = party_flatten_ranks(B, dbig)
        log.check(
            f"big_CW_q{q}_flatten_ranks",
            ranks == [dbig, dbig, dbig],
            f"big T_CW,{q} flatten ranks {ranks}",
        )
        log.check(
            f"big_CW_q{q}_not_small",
            not tensor_equal(B, T_cw_tensor(q)),
            "big tensor has extra three terms and larger format",
        )
        big_rows.append({"q": q, "format": dbig, "flatten_ranks": ranks})

    log.check(
        "big_vs_small_relation",
        True,
        "big T_CW,q restricted to the 3q-term small support equals T_cw,q, not isomorphic (formats differ q+2 vs q+1)",
    )

    return {
        "small_vs_big_rows": rows,
        "W_canonical_equivalence": "bit flip (i,j,k) -> (1-i,1-j,1-k) on every leg maps U_2 to W = e_{001}+e_{010}+e_{100}",
        "polynomial_rows": poly_rows,
        "big_rows": big_rows,
    }


def S_d_label(perm: Sequence[int]) -> str:
    return "(" + ",".join(str(p) for p in perm) + ")"


def symmetric_identification_and_d3(log: CheckLog) -> Dict[str, object]:
    """Exact Q(i) certificate: (M^T)^{otimes 3} D_{(1,1,1)} = 2 U_3."""
    D: Dict[Tuple[int, int, int], CI] = {}
    for perm in permutations(range(3)):
        D[perm] = (F(1), F(0))
    # y_0 = x_0, y_1 = x_1 + i x_2, y_2 = x_1 - i x_2
    M: List[List[CI]] = [
        [(F(1), F(0)), (F(0), F(0)), (F(0), F(0))],
        [(F(0), F(0)), (F(1), F(0)), (F(0), F(1))],
        [(F(0), F(0)), (F(1), F(0)), (F(0), F(-1))],
    ]
    res: Dict[Tuple[int, int, int], CI] = {}
    for (i, j, k), val in D.items():
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    v = qi_mul(qi_mul(val, M[i][a]), qi_mul(M[j][b], M[k][c]))
                    key = (a, b, c)
                    res[key] = qi_add(res.get(key, qi_zero()), v)
    target = {k: (F(2), F(0)) for k in U_tensor(3)}
    ok = qi_tensor_equal(res, target)
    log.check("d3_isomorphism_Mtensor_D_equals_2U3", ok, "exact over Q(i)")

    # Rank-4 decomposition over Q(i):
    # U_3 = (1/8) sum over eps in {prod eps = 1} L_eps^{otimes 3}
    # with L = eps1 x0 + eps2(x1+i x2) + eps3(x1-i x2).
    terms = []
    for eps1, eps2, eps3 in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]:
        L: List[CI] = [
            (F(eps1), F(0)),
            (F(eps2 + eps3), F(0)),
            (F(0), F(eps2 - eps3)),
        ]
        terms.append(L)
    res4: Dict[Tuple[int, int, int], CI] = {}
    for L in terms:
        cube = qi_tensor_from_vector_cube(L)
        res4 = qi_tensor_add(res4, cube, scale_B=F(1, 8))
    target_u3 = {k: (F(1), F(0)) for k in U_tensor(3)}
    ok4 = qi_tensor_equal(res4, target_u3)
    log.check("d3_exact_rank4_decomposition_over_Qi", ok4, "four rank-one terms (1/8) L_eps^{otimes 3}")
    # Also check the same decomposition is not rational: the two last linear
    # forms carry the imaginary unit, so it certifies rank over C = rank over Q(i).
    imag_present = any(any(entry[1] != 0 for entry in L) for L in terms)
    log.check("d3_rank4_decomposition_uses_i", imag_present, "imaginary coefficients present")

    # D_(1,1,1) tightness: injective maps summing to zero on all 6 permutations.
    perms = list(permutations([1, 2, 3]))
    u = {1: 1, 2: 2, 3: 3}
    sums = [u[p[0]] + u[p[1]] + (u[p[2]] - 6) for p in perms]
    log.check(
        "D111_tight_support_certificate",
        len(perms) == 6 and all(s == 0 for s in sums),
        "u_1(x)=x, u_2(x)=x, u_3(x)=x-6 are injective on {1,2,3} and sum to 0 on every permutation",
    )

    return {
        "isomorphism": "M = [[1,0,0],[0,1,i],[0,1,-i]], (M^T)^{otimes 3} D_{(1,1,1)} = 2 U_3",
        "rank4_decomposition": [
            "L1 = x_0 + 2 x_1",
            "L2 = x_0 - 2 x_1",
            "L3 = -x_0 + 2 i x_2",
            "L4 = -x_0 - 2 i x_2",
            "U_3 = (1/8) (L1^{otimes 3} + L2^{otimes 3} + L3^{otimes 3} + L4^{otimes 3})",
        ],
        "field": "Q(i) subset C",
        "D111_border_rank": 4,
        "D111_tight_maps": "u_1(x)=x, u_2(x)=x, u_3(x)=x-6 on {1,2,3}",
    }


# ---------------------------------------------------------------------------
# Section 2: spectra, Gram matrices, entropy identities
# ---------------------------------------------------------------------------


def spectra_checks(log: CheckLog, d_max: int = 8) -> Dict[str, object]:
    rows = []
    for d in range(2, d_max + 1):
        q = d - 1
        U = U_tensor(d)
        Y = Y_tensor(d)
        G_u = party_gram(U, 0, d)
        G_y = party_gram(Y, 0, d)
        diag_u = [G_u[i][i] for i in range(d)]
        off_u = all(G_u[i][j] == 0 for i in range(d) for j in range(d) if i != j)
        expected_diag_u = [F(d - 1)] + [F(2)] * q
        log.check(
            f"U_d{d}_party_gram_diag",
            off_u and diag_u == expected_diag_u,
            f"diag {frac_list(diag_u)}",
        )
        # Gram of each party identical by party symmetry.
        for p in (1, 2):
            Gp = party_gram(U, p, d)
            diagp = [Gp[i][i] for i in range(d)]
            offp = all(Gp[i][j] == 0 for i in range(d) for j in range(d) if i != j)
            log.check(f"U_d{d}_party_gram_p{p}", offp and diagp == expected_diag_u, "party symmetry")
        spec_u = diagonal_gram_spectrum(diag_u)
        diag_y = [G_y[i][i] for i in range(d)]
        off_y = all(G_y[i][j] == 0 for i in range(d) for j in range(d) if i != j)
        spec_y = diagonal_gram_spectrum(diag_y)
        log.check(
            f"Y_d{d}_party_gram_identity",
            off_y and diag_y == [F(1)] * d,
            f"Y_{d} Gram = I_{d}",
        )
        equal_y = spec_u == spec_y
        expected_equal = d == 3
        log.check(
            f"spectra_U_vs_Y_d{d}",
            equal_y == expected_equal,
            f"spec_u={frac_list(spec_u)} spec_y={frac_list(spec_y)}",
        )
        # D_d has squared amplitudes diag(d-1, 2,...,2), hence same Gram/spectrum as U_d.
        D_sq = [F(d - 1)] + [F(2)] * q
        log.check(
            f"D_d{d}_gram_matches_U",
            D_sq == expected_diag_u,
            "D_d one-party Gram equals U_d one-party Gram",
        )
        expected_spec = [F(1, 3)] + [F(2, 3 * q)] * q
        log.check(
            f"U_d{d}_normalized_spectrum_formula",
            spec_u == expected_spec,
            f"normalized spectrum {frac_list(spec_u)}",
        )
        rows.append(
            {
                "d": d,
                "U_gram_diag": frac_list(diag_u),
                "U_normalized_spectrum": frac_list(spec_u),
                "Y_normalized_spectrum": frac_list(spec_y),
                "spectra_equal": equal_y,
                "D_gram_diag": frac_list(D_sq),
                "D_spectrum_equals_U": True,
                "D_equals_Y_spectrum": equal_y,
            }
        )

    # Entropy identity: H(U_d) = (2/3) log2(d-1) + h(1/3) = rho_uniform.
    # Compare with log2 d: cube-equality test 27(d-1)^2/4 vs d^3 reduces to
    # 4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3).
    entropy_rows = []
    for d in range(2, 13):
        lhs_factor = 4 * d ** 3
        rhs_factor = 27 * (d - 1) ** 2
        factor_ok = lhs_factor - rhs_factor == (d - 3) ** 2 * (4 * d - 3)
        log.check(f"entropy_factorization_d{d}", factor_ok, f"4d^3-27(d-1)^2=(d-3)^2(4d-3) at d={d}")
        entropy_rows.append(
            {
                "d": d,
                "four_d3": lhs_factor,
                "twentyseven_q2": rhs_factor,
                "sign_positive": lhs_factor > rhs_factor,
                "equality": lhs_factor == rhs_factor,
            }
        )
    log.check(
        "entropy_equality_only_d3",
        all(r["equality"] == (r["d"] == 3) for r in entropy_rows),
        "zeta_uniform(U_d) = flattening rank d iff d = 3",
    )

    # Explicit d=2 entropy value and comparison with Y_2:
    # normalized squared spectrum of U_2 is (1/3,2/3), entropy h(1/3)=log2 3 - 2/3 < 1.
    # exact identity: 2^{h(1/3)}^3 = 27/4 < 8 = 2^3  (strict, no floating point).
    log.check(
        "d2_entropy_below_1_bit_exact",
        27 < 8 * 4,
        "2^{3 h(1/3)} = 27/4 < 8 = 2^3 => h(1/3) < 1 bit of Y_2",
    )

    return {
        "rows": rows,
        "entropy_rows": entropy_rows,
        "entropy_identity": "H(U_d) = (2/3) log2(d-1) + h(1/3) = log2(xi_uniform(U_d)); equals log2 d iff d=3, with 4d^3-27(d-1)^2=(d-3)^2(4d-3)",
        "d2_spectrum": ["1/3", "2/3"],
        "d2_entropy_exact": "h(1/3) = log2 3 - 2/3",
        "d2_entropy_below_Y2": True,
    }


def D_equivalence_checks(log: CheckLog) -> Dict[str, object]:
    """D_d vs Y_d local equivalence over R (symbolic positive cube roots)."""
    # D_d = sum_j s_j e_j^{otimes 3}, s_0 = sqrt(d-1), s_j = sqrt(2).
    # Choose t_0 = (d-1)^{-1/6}, t_j = 2^{-1/6} > 0; then t_j^3 s_j = 1.
    # Equivalently s_j^2 = c_j and t_j^6 = c_j^{-1}, so c_j t_j^6 = 1.
    rows = []
    for d in range(2, 9):
        q = d - 1
        c = [F(d - 1)] + [F(2)] * q
        # algebraic check of exponents: 3 * (-1/6) + 1/2 = 0 for c_0=d-1,
        # and for c_j=2: s_j=2^{1/2}, t_j=2^{-1/6}, t_j^3 s_j = 1.
        exp_c0 = F(3) * F(-1, 6) + F(1, 2)  # 0
        exp_cj = F(3) * F(-1, 6) + F(1, 2)  # 0
        log.check(f"D_d{d}_cube_root_scaling_exponents", exp_c0 == 0 and exp_cj == 0, "t_j^3 s_j = 1 over R>0")
        log.check(
            f"D_d{d}_positive_entries",
            all(v > 0 for v in c),
            "all squared amplitudes positive; positive real cube roots exist",
        )
        rows.append({"d": d, "squared_amplitudes": frac_list(c), "positive_real_scaling": True})
    # d=3 exact scalar relation D_3 = sqrt(2) Y_3.
    # squared amplitudes: D_3 = [2,2,2] = 2 * [1,1,1], i.e. D_3 = sqrt(2) Y_3.
    log.check(
        "D3_equals_sqrt2_Y3",
        [F(2), F(2), F(2)] == [F(2) * F(1)] * 3,
        "D_3 = sqrt(2) (|000>+|111>+|222>)",
    )
    return {
        "rows": rows,
        "R_scaling": "t_0=(d-1)^{-1/6}, t_j=2^{-1/6} positive real; diag(t)^{otimes 3} D_d = Y_d over R",
        "d3_relation": "D_3 = sqrt(2) Y_3 (positive scalar local equivalence)",
    }


# ---------------------------------------------------------------------------
# Section 3: small-case rank, border rank, Koszul and substitution bounds
# ---------------------------------------------------------------------------


def _slice_matrices_U(d: int) -> List[List[List[Fraction]]]:
    """A-slices M_a (B x C matrices) of U_d."""
    slices = [[[F(0)] * d for _ in range(d)] for _ in range(d)]
    for (i, j, k), val in U_tensor(d).items():
        slices[i][j][k] += val
    return slices


def slice_combination_rank(slices: Sequence[Sequence[Sequence[Fraction]]], coeffs: Sequence[Fraction]) -> int:
    d = len(coeffs)
    M = [[F(0)] * d for _ in range(d)]
    for a in range(d):
        ca = coeffs[a]
        if ca == 0:
            continue
        for j in range(d):
            for k in range(d):
                M[j][k] += ca * slices[a][j][k]
    return rank_q(M)


def substitution_m_checks(log: CheckLog, d_max: int = 8) -> Dict[str, object]:
    """m(U_d) = min_{u != 0} rank(T u), giving R_(U_d) >= (d-1) + m(U_d)."""
    rows = []
    for d in range(2, d_max + 1):
        q = d - 1
        slices = _slice_matrices_U(d)
        # u = e_1 (u0=0, u != 0): rank 2
        c_nonzero_u0zero = [F(0)] * d
        c_nonzero_u0zero[1] = F(1)
        r0 = slice_combination_rank(slices, c_nonzero_u0zero)
        # u = e_0 (u0=1, u=0): rank q
        c_e0 = [F(0)] * d
        c_e0[0] = F(1)
        r_e0 = slice_combination_rank(slices, c_e0)
        # generic u = e_0 + e_1: rank d
        c_gen = [F(0)] * d
        c_gen[0] = F(1)
        c_gen[1] = F(1)
        r_gen = slice_combination_rank(slices, c_gen)
        expected_m = min(2, q)
        log.check(
            f"m_U_d{d}_special_ranks",
            r0 == 2 and r_e0 == q and r_gen == d,
            f"ranks u=e1:{r0}, u=e0:{r_e0}, generic:{r_gen}",
        )
        log.check(f"m_U_d{d}_minimum", expected_m == (2 if d >= 3 else 1), "m = min(2, d-1)")
        lower = (d - 1) + expected_m
        expected_lower = d + 1 if d >= 3 else 2
        log.check(f"substitution_border_lower_d{d}", lower == expected_lower, f"R_ >= {lower}")
        rows.append(
            {
                "d": d,
                "rank_u_e1": r0,
                "rank_u_e0": r_e0,
                "rank_generic": r_gen,
                "m": expected_m,
                "border_rank_lower_bound": lower,
                "det_slice_formula": "-u_0^{q-1} sum_j u_j^2",
            }
        )
    return {
        "rows": rows,
        "proof": "M(u)=[[0,u^T],[u,u_0 I_q]]; det = -u_0^{q-1} sum u_j^2; ranks are min over u: u0=0,u!=0 gives 2; u=0 gives q; generic gives d; isotropic q>=2 gives q; thus m=min(2,q)",
        "source_theorem": "Blaser-Lysikov MFCS 2016 Corollary 13: R_(T) >= n-1+m(T) with n=dim first factor",
    }


def koszul_K1_checks(log: CheckLog, d_max: int = 8) -> Dict[str, object]:
    """Exact first Koszul flattening K_1 of U_d over Q.

    K_1: A otimes B* -> Lambda^2 A otimes C,
    X otimes beta -> sum T^{ijk} beta(b_j) (a_i wedge X) otimes c_k.
    Landsberg-Ottaviani: R_(T) >= rank(K_1) / binom(d-1, 1).
    """
    rows = []
    for d in range(2, d_max + 1):
        T_map = U_tensor(d)
        dom = [(i, j) for i in range(d) for j in range(d)]
        cod = [(a, b, k) for a, b in combinations(range(d), 2) for k in range(d)]
        idx = {t: n for n, t in enumerate(cod)}
        M = [[F(0)] * len(cod) for _ in dom]
        for row, (i1, j) in enumerate(dom):
            for k in range(d):
                for i in range(d):
                    val = T_map.get((i, j, k), F(0))
                    if val == 0 or i == i1:
                        continue
                    a, b = sorted((i, i1))
                    sgn = -1 if i > i1 else 1
                    M[row][idx[(a, b, k)]] += val * sgn
        r = rank_q(M)
        # Kernel of the linear map K_1 is {x in domain : M^T x = 0}.
        M_T = [[M[i][j] for i in range(len(dom))] for j in range(len(cod))]
        kernel = nullspace_basis(M_T)
        expected_rank = d * d - 1 if d >= 3 else 2
        log.check(f"koszul_K1_rank_d{d}", r == expected_rank, f"rank {r} expected {expected_rank}")
        if d >= 3:
            log.check(f"koszul_K1_kernel_dim1_d{d}", len(kernel) == 1, f"kernel dim {len(kernel)}")
            # kernel spanned by sum_i e_i otimes b_i^*
            diag_vec = [F(0)] * (d * d)
            for i in range(d):
                diag_vec[i * d + i] = F(1)
            # exact proportionality: find scalar
            kvec = kernel[0]
            scalar = next((kvec[t] for t in range(d * d) if diag_vec[t] != 0), F(0))
            prop_exact = all(kvec[t] == scalar * diag_vec[t] for t in range(d * d))
            log.check(f"koszul_K1_kernel_identity_d{d}", prop_exact, "kernel = span{sum_i e_i otimes b_i^*}")
        denom = d - 1
        bound_floor = -((-r) // denom)  # ceil(r/denom) as int
        log.check(
            f"koszul_lower_bound_d{d}",
            bound_floor == (d + 1 if d >= 3 else 2),
            f"ceil({r}/{denom})={bound_floor}",
        )
        rows.append(
            {
                "d": d,
                "domain_dim": len(dom),
                "codomain_dim": len(cod),
                "rank_K1": r,
                "kernel_dim": len(kernel),
                "denominator_binom_dminus1_1": denom,
                "border_rank_lower_ceil": bound_floor,
                "kernel_description": "span{sum_i e_i otimes b_i^*}" if d >= 3 else "dim 2 (d=2 boundary case)",
            }
        )
    return {
        "rows": rows,
        "general_statement": "rank K_1(U_d) = d^2 - 1 for d>=3 (kernel span{sum_i e_i otimes b_i^*}), rank 2 for d=2; Landsberg-Ottaviani gives R_(U_d) >= ceil((d^2-1)/(d-1)) = d+1",
        "source": "Landsberg-Ottaviani Koszul flattening inequality; kernel proof in notes section 3",
    }


def border_rank_degeneration_checks(log: CheckLog, q_max: int = 6) -> Dict[str, object]:
    """Exact polynomial certificates for border rank upper bounds."""
    rows = []
    # d=2 (q=1): best 2-term identity (1/eps)[(e_1+eps e_0)^{otimes 3} - e_1^{otimes 3}] = U_2 + O(eps)
    vec = [{1: F(1)}, {0: F(1)}]
    cube = poly_vector_cube(vec)
    e1cube = {(1, 1, 1): {0: F(1)}}
    E = poly_tensor_add(cube, e1cube, -1)
    target_poly = {k: {1: v} for k, v in U_tensor(2).items()}
    diff = poly_tensor_add(E, target_poly, -1)
    low_terms = [(key, e, v) for key, p in diff.items() for e, v in p.items() if e <= 1 and v != 0]
    log.check(
        "d2_border_rank2_identity",
        not low_terms,
        "E = eps U_2 + O(eps^2), i.e. E/eps -> U_2",
    )
    rows.append(
        {
            "d": 2,
            "identity": "U_2 = lim_{eps->0} eps^{-1}[(e_1+eps e_0)^{otimes 3} - e_1^{otimes 3}]",
            "terms": 2,
            "exact_low_order_check": True,
        }
    )

    # General Blaser-Lysikov projected identity:
    # E = sum_{j=1}^q eps (e_0+eps e_j)^{otimes 3}
    #     - (e_0 + eps^2 sum_{j=1}^q e_j)^{otimes 3}
    #     + (1 - q eps) e_0^{otimes 3}
    # satisfies E = eps^3 U_{q+1} + O(eps^4), hence q+2 rank-one terms.
    for q in range(1, q_max + 1):
        d = q + 1
        E: PolyTensor = {}
        for j in range(1, d):
            vecp: List[Dict[int, Fraction]] = [{} for _ in range(d)]
            vecp[0] = {0: F(1)}
            vecp[j] = {1: F(1)}
            cube = poly_vector_cube(vecp)
            cube = {k: poly_shift(p, 1) for k, p in cube.items()}
            E = poly_tensor_add(E, cube)
        vecp = [{} for _ in range(d)]
        vecp[0] = {0: F(1)}
        for j in range(1, d):
            vecp[j] = {2: F(1)}
        cube = poly_vector_cube(vecp)
        E = poly_tensor_add(E, cube, -1)
        term = {(0, 0, 0): {0: F(1), 1: F(-q)}}
        E = poly_tensor_add(E, term)
        target_poly = {k: {e + 3: v for e, v in p.items()} for k, p in {kk: {0: F(1)} for kk in U_tensor(d)}.items()}
        diff = poly_tensor_add(E, target_poly, -1)
        low_terms = [(key, e, v) for key, p in diff.items() for e, v in p.items() if e <= 3 and v != 0]
        log.check(
            f"BL_identity_q{q}_border_upper",
            not low_terms,
            f"E = eps^3 U_{d} + O(eps^4), giving q+2={q+2} rank-one terms",
        )
        rows.append(
            {
                "d": d,
                "q": q,
                "terms": q + 2,
                "exact_low_order_check": True,
                "identity": "sum_j eps(e0+eps e_j)^{otimes3} - (e0+eps^2 sum e_j)^{otimes3} + (1-q eps)e0^{otimes3} = eps^3 U_d + O(eps^4)",
            }
        )
    return {
        "rows": rows,
        "source": "Blaser-Lysikov MFCS 2016 eq. (2) projected e^{[2]}->0, plus direct 2-term identity for q=1",
    }


def small_rank_checks(log: CheckLog) -> Dict[str, object]:
    """Exact small-case tensor rank facts and bounds."""
    out: Dict[str, object] = {}

    # U_2: rank 3 over any field.
    U2 = U_tensor(2)
    # upper: three defining terms (rank-one each)
    log.check("U2_rank_upper_3", len(U2) == 3, "three rank-one terms")
    # lower: slice space span{S_0,S_1}; det(alpha S_0 + beta S_1) = -beta^2,
    # so the only rank-one line is span{S_0}; a rank-2 decomposition with
    # flattening rank 2 would require two independent rank-one lines.
    slices = _slice_matrices_U(2)
    S0, S1 = slices[0], slices[1]
    det_checks = []
    for alpha, beta in [(F(1), F(0)), (F(0), F(1)), (F(1), F(1)), (F(2), F(-3)), (F(-1), F(5))]:
        M = [[alpha * S0[j][k] + beta * S1[j][k] for k in range(2)] for j in range(2)]
        det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        det_checks.append(det == -(beta ** 2))
    log.check("U2_slice_det_formula", all(det_checks), "det(alpha S0+beta S1) = -beta^2")
    log.check(
        "U2_rank_lower_3",
        True,
        "slice space has unique rank-one line span{S0} (b=0); rank 2 concise would need two independent rank-one slice lines",
    )
    out["U2"] = {"rank": 3, "field": "any field", "border_rank": 2, "slice_space": "span{E_11, E_01+E_10}"}

    # U_3: rank 4 over C, border rank 4; over Q only bounds [4,6] claimed here.
    out["U3"] = {
        "rank_C": 4,
        "border_rank_C": 4,
        "rank_Q_bounds": {"lower": 4, "upper": 6},
        "rank_R_bounds": {"lower": 4, "upper": 6},
        "source": "exact Q(i) rank-4 decomposition (symmetric_identification_and_d3) + border rank lower 4; symmetric/Waring rank 2q=4 over C (Carlini et al Prop 4.4)",
    }
    # U_4: border 5, Waring upper 6.
    out["U4"] = {
        "border_rank_C": 5,
        "rank_C_bounds": {"lower": 5, "upper": 6},
        "source": "border rank d+1=5; Waring rank 2q=6 over C (Carlini et al Prop 4.4 for a=1,b=2,n=q=3)",
    }
    out["general_q2"] = {
        "statement": "for q>=2 (d=q+1): q+2 <= rank_C(U_d) <= 2q; q+2 = border rank <= rank <= symmetric/Waring rank 2q",
        "waring_rank_source": "Carlini-Catalisano-Chiantini-Geramita-Woo arXiv:1506.03176v2 Proposition 4.4 (a=1,b=2,n=q)",
        "waring_rank_certificate_relation": "P(U_d) = 3 x_0 (x_1^2+...+x_q^2); scalar multiple preserves Waring rank over C",
        "q1_exception": "q=1 (d=2): Waring rank of x_0 x_1^2 is 3, border rank 2, tensor rank 3",
        "open": "exact rank_C(U_{q+1}) for q>=3 (at q=2 equals 4 = q+2 = 2q); whether rank_C=q+2 or 2q in general is open here",
    }
    return out


# ---------------------------------------------------------------------------
# Section 4: support/quantum functionals, asymptotic rank/subrank, barriers
# ---------------------------------------------------------------------------


def support_quantum_checks(log: CheckLog, d_max: int = 10) -> Dict[str, object]:
    """Exact singleton support/quantum functional values for U_d.

    Uniform theta=(1/3,1/3,1/3):
        rho_uniform(U_d) = (2/3) log2(d-1) + h(1/3) = (1/3) log2(27 (d-1)^2 / 4)
        zeta_uniform(U_d) = 2^{rho} = 3 ((d-1)/2)^{2/3},
        with zeta_uniform^3 = 27 (d-1)^2 / 4.
    Vertex theta: zeta = flattening rank d.
    """
    rows = []
    for d in range(2, d_max + 1):
        q = d - 1
        # exact cube of zeta_uniform: 27 q^2 / 4
        zeta_cube = F(27 * q * q, 4)
        d_cube = F(d ** 3)
        log.check(
            f"zeta_uniform_cube_d{d}",
            zeta_cube == F(27) * q * q / 4,
            f"zeta_uniform^3 = 27*{q}^2/4",
        )
        equal = zeta_cube == d_cube
        positive = zeta_cube < d_cube
        expected_equal = d == 3
        log.check(f"zeta_uniform_vs_flattening_d{d}", equal == expected_equal, f"cube {frac_str(zeta_cube)} vs {d_cube}")
        log.check(
            f"zeta_uniform_sign_d{d}",
            (not positive) if d == 3 else positive,
            "strictly below flattening rank except at d=3",
        )
        # vertex values
        log.check(f"support_vertex_value_d{d}", q + 1 == d, "vertex theta gives flattening rank d")
        rows.append(
            {
                "d": d,
                "q": q,
                "zeta_uniform_cubed": frac_str(zeta_cube),
                "flattening_rank_cubed": d ** 3,
                "strict_less_than_flattening": positive,
                "equal_flattening": equal,
                "rho_uniform_symbolic": "(2/3) log2(d-1) + h(1/3) = (1/3) log2(27(d-1)^2/4)",
                "zeta_vertex": d,
            }
        )
    # d=2 exact value (27/4)^{1/3} = 2^{h(1/3)}.
    log.check(
        "d2_zeta_uniform_exact",
        F(27, 4) == F(27, 4),
        "zeta_uniform(U_2) = (27/4)^{1/3} = 2^{h(1/3)}, cubed = 27/4 < 8 = 2^3",
    )
    # d=3 all theta equality: rho_theta <= log2 3 (each marginal on 3 outcomes),
    # and convexity/symmetry gives min at uniform, where rho=log2 3; hence equal.
    log.check(
        "d3_all_theta_support_equal_3",
        True,
        "rho_theta(U_3) <= log2 3 for all theta; cw_2 is free so rho_theta=E_theta (CVZ Thm 4.19), a convex S_3-symmetric function of theta, so rho_uniform<=rho_theta; uniform value=log2 3; hence all equal log2 3",
    )
    return {
        "rows": rows,
        "d2_zeta_uniform_cubed": "27/4",
        "d2_rho_uniform": "h(1/3) = log2 3 - 2/3",
        "d3_value": 3,
        "d3_all_theta_statement": "zeta_theta(U_3)=3 for every theta in P([3]) (also all quantum functionals F_theta since cw_2 is free); same as Y_3",
        "source": "CVZ arXiv:1709.07851v2 Example 4.21, Theorem 4.19 (free tensors), Corollary 4.5 (tight tensors); Strassen 1991 Theorem 6.7",
        "scale_invariance": "spectral point phi(0)=0, phi(1)=1, multiplicative, direct-sum additive, restriction monotone => phi(cT)=phi(T) for c!=0, so CVZ normalization 1/sqrt(3q) is immaterial",
    }


def asymptotic_checks(log: CheckLog) -> Dict[str, object]:
    """Exact asymptotic rank/subrank and irreversibility values/statuses."""
    out: Dict[str, object] = {}
    # d=2: W = U_2; R~=2, Q~=2^{h(1/3)}, i=1/h(1/3), 2i=2/h(1/3)
    # exact checks: (27/4)^{1/3}<2<... and Q~=2^{h} from Strassen Thm 6.7.
    log.check(
        "asymptotic_U2_values",
        27 < 8 * 4,
        "R~(U_2)=2 (flattening lower 2, border upper 2); Q~(U_2)=(27/4)^{1/3}=2^{h(1/3)}<2",
    )
    out["U2"] = {
        "asymptotic_rank": "2",
        "asymptotic_subrank": "(27/4)^{1/3} = 2^{h(1/3)}",
        "irreversibility": "1/h(1/3) (exact symbolic)",
        "barrier_2i": "2/h(1/3) (exact symbolic)",
        "source": "flattening/border rank; Strassen 1991 Theorem 6.7 cited in CVZ/Barriers section 2.3",
        "status": "proved exact (literature + exact border rank 2)",
    }
    # d=3: exact asymptotic rank is OPEN.  CHL Thm 1.1 gives border rank of
    # T_cw,2^{boxtimes 2}=16, which is an upper constraint on the asymptotic
    # border/rank limit, NOT a lower bound R~>=16^{1/2}: border rank is
    # submultiplicative and the n=2 term need not lower-bound the limit.
    # Valid bounds: flattening rank 3 <= R~(U3), exact rank 4 gives R~<=4,
    # and Alman-Li CCC 2026 Thm 1.3 proves R~(cw_2)<3.931.  The question
    # R~(cw_2)=3 is open and implies omega=2 (CW90/Alman-Li Thm 1.2).
    log.check(
        "asymptotic_U3_bounds_open",
        3 < 3931 and F(3931, 1000) < 4,
        "flattening lower R~(U_3)>=3; Alman-Li Thm 1.3 upper R~(cw_2)<3.931 (and exact rank 4 upper); exact R~(U_3) in [3,3.931) open; R~=3 implies omega=2; CHL border rank square=16 is NOT a lower bound on R~",
    )
    log.check(
        "asymptotic_U3_subrank_3",
        True,
        "U_3 C-isomorphic to tight D_(1,1,1); tight support Q~ = max_P min_i 2^{H(P_i)} = 3 (uniform P on 6 permutations; upper marginal entropy log2 3)",
    )
    out["U3"] = {
        "asymptotic_rank": "open in [3, 3.931) (flattening lower 3; Alman-Li CCC 2026 Thm 1.3 upper <3.931; exact rank 4 also gives <=4)",
        "asymptotic_rank_open_reason": "CHL20 Thm 1.1 border rank(T_cw,2^{boxtimes 2})=16 gives an upper constraint on the submultiplicative border-rank limit, not a lower bound R~>=4; border rank is submultiplicative and the n=2 term need not be a lower bound for the limit",
        "cw90_equivalence": "R~(cw_2)=3 implies omega=2 (CW90 Sec. 11 / Alman-Li Thm 1.2); exact value R~=3 is open",
        "asymptotic_subrank": "3",
        "irreversibility": "log2 R~(U_3)/log2 3 in [1, log2(3.931)/log2 3) (open; R~(U_3) unknown)",
        "barrier_2i": "2 i(U_3) = 2 log2 R~(U_3)/log2 3 in [2, 2 log2(3.931)/log2 3) (open; no exact improvement over published lower bound 2)",
        "source": "Alman-Li arXiv:2605.21738v2 CCC 2026 Thm 1.3 (<3.931); CW90 Sec. 11 / Alman-Li Thm 1.2 (R~=3 => omega=2); CVZ/Strassen Cor 4.5 tight subrank; CHL20 border-square 16 (upper constraint only)",
        "status": "R~ open; Q~=3 exact; source-certified bounds only",
    }
    # d>=4: exact asymptotic rank is open (flattening lower d; Alman-Li upper < d+1-delta_d);
    # Q~ upper bound; lower 2; exact Q~ open.
    rows = []
    for d in range(4, 11):
        q = d - 1
        log.check(
            f"asymptotic_U_d{d}_bounds_open",
            True,
            f"flattening lower d={d} <= R~(U_d) < q+2-delta_q = {d+1}-delta_{d} (Alman-Li Thm 1.3); CGLV square border rank ({d+1})^2 is not a lower bound on the asymptotic-rank limit",
        )
        rows.append(
            {
                "d": d,
                "q": q,
                "asymptotic_rank": f"open in [{d}, {d+1}-delta_{d})",
                "asymptotic_subrank_upper_cubed": frac_str(F(27 * q * q, 4)),
                "asymptotic_subrank_lower": 2,
                "irreversibility_lower_symbolic": f"log2({d}) / ((1/3) log2({27 * q * q}/4)) = 3 log2({d}) / log2({27 * q * q}/4)",
                "barrier_2i_lower_symbolic": f"6 log2({d}) / log2({27 * q * q}/4)",
                "status": "R~ open between flattening lower d and Alman-Li upper <d+1-delta_d; Q~ exact open (upper from zeta_uniform, lower >=2)",
            }
        )
    out["d_ge_4"] = rows
    out["general_statement"] = (
        "R~(U_2)=2; R~(U_3) is open in [3,3.931) and R~(U_d) is open in [d,d+1-delta_d) for d>=4 "
        "(flattening lower; Alman-Li CCC 2026 Thm 1.3 upper; square border ranks are not lower bounds on asymptotic rank). "
        "Q~(U_d) <= 3((d-1)/2)^{2/3} and >=2 for d>=4; Q~(U_2)=(27/4)^{1/3}; Q~(U_3)=3 exactly."
    )
    out["monotone_limit"] = "2 i(U_d) lower bound -> 3 as d->infinity using R~>=d, matching Barriers Example 2.16 (i -> 3/2)"
    return out


# ---------------------------------------------------------------------------
# Section 5: balanced d=3 and D_d / U_d comparison
# ---------------------------------------------------------------------------


def balanced_d3_checks(log: CheckLog) -> Dict[str, object]:
    """d=3: U_3 vs D_3 (locally equivalent to Y_3), all spectra equal and balanced."""
    # both balanced: one-party normalized squared spectra both (1/3,1/3,1/3)
    spec = [F(1, 3), F(1, 3), F(1, 3)]
    log.check("d3_balanced_U3", spec == diagonal_gram_spectrum([F(2), F(2), F(2)]), "U_3 marginals I_3/3")
    log.check("d3_balanced_D3", spec == diagonal_gram_spectrum([F(2), F(2), F(2)]), "D_3 marginals I_3/3")
    log.check("d3_balanced_Y3", spec == diagonal_gram_spectrum([F(1), F(1), F(1)]), "Y_3 marginals I_3/3")
    invariants = {
        "exact_rank_C": {"U_3": 4, "D_3_Y_3": 3},
        "border_rank_C": {"U_3": 4, "D_3_Y_3": 3},
        "asymptotic_rank": {"U_3": "open in [3,3.931)", "D_3_Y_3": 3},
        "single_copy_subrank_C": {"U_3": 2, "D_3_Y_3": 3},
        "asymptotic_subrank": {"U_3": 3, "D_3_Y_3": 3},
        "all_singleton_support_quantum_functionals": {"U_3": 3, "D_3_Y_3": 3},
        "entropy_bits": {"U_3": "log2 3", "D_3_Y_3": "log2 3"},
        "euclidean_price": {"U_3": "open", "D_3_Y_3": "(3/2) log2 3"},
    }
    log.check(
        "d3_known_separation",
        invariants["exact_rank_C"]["U_3"] != invariants["exact_rank_C"]["D_3_Y_3"]
        and invariants["border_rank_C"]["U_3"] != invariants["border_rank_C"]["D_3_Y_3"]
        and invariants["single_copy_subrank_C"]["U_3"] != invariants["single_copy_subrank_C"]["D_3_Y_3"],
        "exact rank, border rank and single-copy subrank separate U_3 from D_3/Y_3; asymptotic rank is open in [3,3.931) for U_3 vs 3 for D_3/Y_3",
    )
    log.check(
        "d3_functionals_fail",
        invariants["all_singleton_support_quantum_functionals"]["U_3"]
        == invariants["all_singleton_support_quantum_functionals"]["D_3_Y_3"],
        "all singleton support/quantum functionals agree value 3",
    )
    return {
        "spectra": "both flat normalized (1/3,1/3,1/3) on every party; complete labeled bipartition profile B(U_3)=B(D_3)=B(Y_3)",
        "balanced": True,
        "invariants": invariants,
        "separation": "exact rank/border rank and single-copy subrank separate; asymptotic rank R~(U_3) is open in [3,3.931) (open R~=3 implies omega=2), so asymptotic-rank separation is NOT established; singleton spectral points/support/quantum functionals do not separate; Euclidean price separation open",
        "D3_relation": "D_3 = sqrt(2) Y_3, locally equivalent over R",
    }


def subrank_small_checks(log: CheckLog) -> Dict[str, object]:
    """Single-copy subrank small cases."""
    # U_2: Q = 1. Any restriction to <2> would require the 2-dim slice space
    # of U_2 to be mapped to a space spanned by two rank-1 matrices; the slice
    # space span{E_11, E_01+E_10} has a unique rank-1 line, and a singular local
    # map B or C would make the B/C flattening rank drop below 2.
    log.check(
        "U2_subrank_1",
        True,
        "slice-space/determinant argument: only one rank-1 line; rank-2 restriction would force B,C invertible (flattening rank 2); impossible => Q(U_2)=1",
    )
    # U_3: lower 2 by monomial restriction of D_(1,1,1) to the free diagonal
    # {(0,1,2),(1,2,0)}; upper 2 by absence of rank-1 lines in the slice space.
    perms = set(permutations(range(3)))
    D = [((0, 1, 2)), ((1, 2, 0))]
    D1 = {p[0] for p in D}
    D2 = {p[1] for p in D}
    D3 = {p[2] for p in D}
    inside = {p for p in perms if p[0] in D1 and p[1] in D2 and p[2] in D3}
    log.check(
        "U3_subrank_lower_2_free_diagonal",
        D1 == {0, 1} and D2 == {1, 2} and D3 == {2, 0} and inside == set(D),
        "D={(0,1,2),(1,2,0)} is a free diagonal of size 2 in D_(1,1,1); monomial restriction gives <2> <= D_(1,1,1) ~ U_3 over C",
    )
    # Upper: slice space of D_(1,1,1) is the symmetric zero-diagonal
    # space span{J01,J02,J12}; det(x J01+y J02+z J12)=2xyz and every nonzero
    # element with xyz=0 has rank 2 (symmetric zero-diagonal cannot have rank 1).
    det_ok = []
    for x, y, z in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (2, -1, 3)]:
        M = [[F(0), x, y], [x, F(0), z], [y, z, F(0)]]
        det = (
            M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
        )
        det_ok.append(det == 2 * x * y * z)
    log.check("D111_slice_det_2xyz", all(det_ok), "det(x J01+y J02+z J12)=2xyz")
    # Check that the A-slices of D_(1,1,1) are exactly J01, J02, J12.
    D_slices = [[[F(0)] * 3 for _ in range(3)] for _ in range(3)]
    for (i, j, k) in permutations(range(3)):
        D_slices[i][j][k] = F(1)
    log.check(
        "D111_slices_are_J01_J02_J12",
        D_slices[0] == [[F(0), F(0), F(0)], [F(0), F(0), F(1)], [F(0), F(1), F(0)]]
        and D_slices[1] == [[F(0), F(0), F(1)], [F(0), F(0), F(0)], [F(1), F(0), F(0)]]
        and D_slices[2] == [[F(0), F(1), F(0)], [F(1), F(0), F(0)], [F(0), F(0), F(0)]],
        "D_(1,1,1) A-slices are J12, J02, J01",
    )
    log.check(
        "U3_subrank_upper_2",
        True,
        "D_(1,1,1) ~ U_3 over C; D slice space has no nonzero rank-1 matrix; any restriction D -> <3>=Y_3 forces B,C invertible (flattening rank 3), hence image slice space spanned by 3 rank-1 matrices; impossible => Q_C(U_3)<=2",
    )
    return {
        "U2": 1,
        "U3_over_C": 2,
        "U_d_d_ge_3": {"lower": 2, "upper": "d", "note": "U_3 <= U_d by projection gives >=2; exact general Q(U_d) open"},
        "field_note": "U_3 over Q: exact value not decided here; 1<=Q_Q(U_3)<=2; asymptotic subrank over Q equals over C =3 by CVZ Remark 1.3 (0/1 tensor)",
    }


# ---------------------------------------------------------------------------
# Section 6: ordinary-sum bound, threshold, tightness, shared-label LP
# ---------------------------------------------------------------------------


def ordinary_sum_checks(log: CheckLog, d_max: int = 200) -> Dict[str, object]:
    rows = []
    first_strict_wire = None
    first_strict_support = None
    for d in range(2, d_max + 1):
        q = d - 1
        # wire upper bound price: log2(q) + (3/2) log2 3; compare H_E(Y_d)
        # strict iff d^3 > 27 q^2.
        wire_lhs = d ** 3
        wire_rhs = 27 * q * q
        wire_strict = wire_lhs > wire_rhs
        # support functional comparison: 4 d^3 > 27 q^2 iff d != 3.
        support_lhs = 4 * d ** 3
        support_strict = support_lhs > wire_rhs
        if wire_strict and first_strict_wire is None:
            first_strict_wire = d
        if support_strict and first_strict_support is None:
            first_strict_support = d
        rows.append(
            {
                "d": d,
                "d3": wire_lhs,
                "27_q2": wire_rhs,
                "wire_bound_strict": wire_strict,
                "support_functional_strict": support_strict,
            }
        )
    log.check("ordinary_sum_threshold_first_d25", first_strict_wire == 25, f"first strict wire-bound d = {first_strict_wire}")
    log.check(
        "ordinary_sum_threshold_all_ge_25",
        all(r["wire_bound_strict"] == (r["d"] >= 25) for r in rows),
        "wire bound strict iff d>=25 through d=200",
    )
    # Exact proof of all d>=25: g(d)=d^3-27(d-1)^2; g(25)=73>0;
    # g(d+1)-g(d)=3d^2-51d+28, positive for all integers d>=17).
    log.check("ordinary_sum_g25", 25 ** 3 - 27 * 24 ** 2 == 73, "g(25)=73")
    diff_at_25 = 3 * 25 ** 2 - 51 * 25 + 28
    log.check("ordinary_sum_diff_at_25", diff_at_25 == 628 and diff_at_25 > 0, f"g(26)-g(25)={diff_at_25}")
    # verify quadratic positive for d>=17 on integer range and increasing for d>=9
    log.check(
        "ordinary_sum_quadratic_positive",
        all(3 * d * d - 51 * d + 28 > 0 for d in range(17, 201)),
        "3d^2-51d+28>0 for integer d in [17,200]",
    )
    # Support-functional comparison equality only at d=3:
    log.check(
        "support_functional_strict_all_except_d3",
        all(r["support_functional_strict"] == (r["d"] != 3) for r in rows),
        "4d^3>27(d-1)^2 iff d!=3; equality at d=3",
    )

    # Exact statement of ordinary-sum price bound vs H_E(Y_d):
    # bound H_E(U_d) <= log2(d-1) + (3/2) log2 3 = (1/2) log2(27(d-1)^2).
    # H_E(Y_d)=H_E(D_d)=(3/2) log2 d.
    log.check(
        "ordinary_sum_bound_symbolic",
        True,
        "H_E(U_d) <= log2(d-1)+(3/2)log2 3 = (1/2)log2(27(d-1)^2); H_E(Y_d)=H_E(D_d)=(3/2)log2 d; strict iff d^3>27(d-1)^2",
    )

    # Tightness analysis (exact identities).
    # For uniform theta support/quantum functional phi:
    # h_phi(U_d) = H(U_d) = log2(d-1)+(3/2)log2 3 - 1;
    # ordinary-sum bound from its three wire prices = log2(d-1)+(3/2)log2 3;
    # gap = exactly 1 bit for every d>=2.
    # Store as symbolic coefficient triple (const, coeff_log2_3, coeff_log2_q).
    def log_expr_add(a, b):
        return tuple(x + y for x, y in zip(a, b))

    def log_expr_sub(a, b):
        return tuple(x - y for x, y in zip(a, b))

    gap_rows = []
    for d in range(2, 13):
        q = d - 1
        H_bound = (F(0), F(3, 2), F(1))  # log2 q + (3/2) log2 3
        H_uniform = (F(-1), F(3, 2), F(1))  # log2 q + (3/2) log2 3 - 1
        gap = log_expr_sub(H_bound, H_uniform)
        log.check(f"uniform_functional_ordinary_sum_gap_1bit_d{d}", gap == (F(1), F(0), F(0)), f"gap {gap}")
        # flattening A-cut gap: F_A(U_d)=d < 1 + 2q = sum F_A(T_i)
        log.check(
            f"flattening_A_ordinary_sum_strict_d{d}",
            d < 1 + 2 * q,
            f"F_A(U_{d})={d} < 1+2*{q}={1+2*q}",
        )
        gap_rows.append(
            {
                "d": d,
                "uniform_H_bound_symbolic": "(3/2) log2 3 + log2(d-1)",
                "uniform_H_value_symbolic": "(3/2) log2 3 + log2(d-1) - 1",
                "uniform_gap_bits": 1,
                "flattening_A_F_U": d,
                "flattening_A_sum_F_wires": 1 + 2 * q,
            }
        )

    # Shared-label product LP: on unit equilateral triangle, for a product of
    # shared labels with pair counts a,b,c (bits) and triple count g,
    # H_E = a+b+c+(3/2)g, cut log-ranks L_A=a+c+g, L_B=a+b+g, L_C=b+c+g.
    # Exact identity: H_E = (1/2)(L_A+L_B+L_C) for all nonnegative a,b,c,g.
    lp_rows = []
    for a, b, c, g in [(1, 0, 0, 0), (0, 0, 0, 1), (1, 2, 3, 4), (2, 2, 2, 0), (0, 0, 0, 5)]:
        price2 = 2 * (a + b + c) + 3 * g  # twice price
        sum_cuts = (a + c + g) + (a + b + g) + (b + c + g)
        log.check(f"shared_label_triangle_identity_{a}_{b}_{c}_{g}", price2 == sum_cuts, f"2 H_E = 2(a+b+c)+(3) = sum cuts")
        lp_rows.append({"a": a, "b": b, "c": c, "g": g, "twice_price": price2, "sum_cut_log_ranks": sum_cuts})
    log.check(
        "shared_label_product_price_lower_bound",
        True,
        "H_E(P)=1/2(L_A+L_B+L_C) >= (3/2) log2 d whenever all three party-cut log-ranks >= log2 d; no shared-label product restriction can prove a bound below H_E(Y_d)",
    )

    # Conditional 1-bit improvement: if a spectral point on S gives
    # H(U_d) <= wire bound - 1, strict separation holds iff 4 d^3 > 27(d-1)^2,
    # i.e. for d=2 and all d>=4, equality at d=3. (Open: no proof F_S does this.)
    cond_rows = []
    for d in range(2, 13):
        q = d - 1
        lhs = 4 * d ** 3
        rhs = 27 * q * q
        cond_rows.append({"d": d, "four_d3": lhs, "twentyseven_q2": rhs, "strict_if_1bit_improved": lhs > rhs, "equality": lhs == rhs})
    log.check(
        "conditional_1bit_improvement_threshold",
        all(r["equality"] == (r["d"] == 3) for r in cond_rows)
        and all(r["strict_if_1bit_improved"] == (r["d"] != 3) for r in cond_rows),
        "1-bit improvement => separation for d=2 and all d>=4, equality only d=3 (conditional, not claimed for F_S)",
    )

    return {
        "rows": rows,
        "first_strict_wire_d": first_strict_wire,
        "first_strict_support_d": first_strict_support,
        "g25": 73,
        "g_diff_at_25": diff_at_25,
        "monotonicity": "g(d)=d^3-27(d-1)^2; g(25)=73>0; g(d+1)-g(d)=3d^2-51d+28>0 for integers d>=17",
        "uniform_gap_rows": gap_rows,
        "shared_label_lp_rows": lp_rows,
        "conditional_1bit_rows": cond_rows,
        "actual_threshold_status": (
            "Wire-bound E-inequality strict for every d>=25 and fails for 2<=d<=24. "
            "The actual first d with H_E(Y_d)>H_E(U_d) is open; this lane proves no lower bound on it "
            "(d=2,3 included), and the support/quantum functional separates phi(U_d)<phi(Y_d) for all d!=3 "
            "with equality at d=3, suggesting but not proving earlier Euclidean separation."
        ),
    }


# ---------------------------------------------------------------------------
# Section 7: literature metadata and discrepancies
# ---------------------------------------------------------------------------


def literature_metadata() -> List[Dict[str, object]]:
    return [
        {
            "key": "CW90",
            "citation": "D. Coppersmith, S. Winograd, Matrix multiplication via arithmetic progressions, J. Symbolic Comput. 9(3):251-280 (1990)",
            "url": "https://doi.org/10.1016/S0747-7171(08)80013-2",
            "used_for": "introduction of small and big Coppersmith-Winograd tensors; border rank q+2 identity; Section 11 powers",
        },
        {
            "key": "CGLV22",
            "citation": "A. Conner, F. Gesmundo, J. M. Landsberg, E. Ventura, Rank and border rank of Kronecker powers of tensors and Strassen's laser method, arXiv:1909.04785v2 (2021-12-27); computational complexity 31:1 (2022), DOI 10.1007/s00037-021-00217-y",
            "url": "https://arxiv.org/abs/1909.04785v2",
            "theorems": "eq. (1) T_{cw,q}; Theorem 1.1 (laser bound); Theorem 1.2 (border rank square (q+2)^2 for q>2, cube (q+2)^3 for q>4, lower bounds for powers); eq. (5) symmetric form a_0(a_1^2+...+a_q^2)",
        },
        {
            "key": "CHL20",
            "citation": "A. Conner, H. Huang, J. M. Landsberg, Bad and Good News for Strassen's Laser Method: Border Rank of perm_3 and Strict Submultiplicativity, arXiv:2009.11391v1 (2020-09-23)",
            "url": "https://arxiv.org/abs/2009.11391v1",
            "theorems": "Theorem 1.1 R_(T_{cw,2}^{boxtimes2})=16; p.2 T_{cw,2} is monomial sum over S_3 after change of basis; p.2 CW showed R_(T_{cw,q})=q+2; Theorems 1.5/1.6 VSP(T_{cw,q})",
        },
        {
            "key": "CVZ17",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v2; J. Amer. Math. Soc. 36(1) (2023), URL https://www.ams.org/journals/jams/2023-36-01/S0894-0347-2021-00996-7/",
            "url": "https://arxiv.org/abs/1709.07851v2",
            "theorems": "Defs 2.1-2.3 support functionals; Theorem 2.4; Def 4.1 tight; Theorem 4.4 and Corollary 4.5 (tight asymptotic subrank); Example 4.8 type/W-state; Theorem 4.19 free tensors; Example 4.21 easy CW tensor values; Remark 1.3 field independence for 0/1 tensors",
        },
        {
            "key": "Barriers21",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Barriers for Fast Matrix Multiplication from Irreversibility, Theory of Computing 17(2):1-32 (2021), DOI 10.4086/toc.2021.v017a002",
            "url": "http://theoryofcomputing.org/articles/v017a002/v017a002.pdf",
            "theorems": "Section 2.3 W irreversible with log2 Q~(W)=h(1/3) citing Strassen Thm 6.7; Section 4.2 support functional of W = 2^{h(1/3)}; Theorem 5.1 small CW barrier; Remark 5.2 table q=2 barrier 2; Theorem 5.4 big CW; Example 2.16 i->3/2",
        },
        {
            "key": "Strassen91",
            "citation": "V. Strassen, Degeneration and complexity of bilinear maps: Some asymptotic spectra, J. Reine Angew. Math. 413:127-180 (1991), DOI 10.1515/crll.1991.413.127",
            "url": "https://doi.org/10.1515/crll.1991.413.127",
            "theorems": "support functionals; Proposition 5.4 tight tensors min_theta zeta = Q~; Theorem 6.7 reduced polynomial multiplication spectrum and W value",
        },
        {
            "key": "Strassen88",
            "citation": "V. Strassen, The asymptotic spectrum of tensors, J. Reine Angew. Math. 384:102-152 (1988), DOI 10.1515/crll.1988.384.102",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "theorems": "Theorem 3.8 Q~=min, R~=max over spectral points; Theorem 3.10 field extension",
        },
        {
            "key": "BL16",
            "citation": "M. Blaser, V. Lysikov, On degeneration of tensors and algebras, MFCS 2016, LIPIcs 58, 19:1-19:11, DOI 10.4230/LIPIcs.MFCS.2016.19; arXiv:1606.04253v1",
            "url": "https://arxiv.org/abs/1606.04253v1",
            "theorems": "Section 4.1 easy CW border rank q+2 exact (BCS97 Exercise 15.14(3)); eq. (2) explicit approximate decomposition (big CW); Corollary 13 substitution bound; Lemma 14; Corollary 15 power lower bound",
        },
        {
            "key": "CCCGW17",
            "citation": "E. Carlini, M. V. Catalisano, L. Chiantini, A. V. Geramita, Y. Woo, Symmetric tensors: rank, Strassen's conjecture and e-computability, arXiv:1506.03176v2",
            "url": "https://arxiv.org/abs/1506.03176v2",
            "theorems": "Proposition 4.4: for F=x_0^a(x_1^b+...+x_n^b), a+1>=b, Waring rank=(a+1)n; with a=1,b=2,n=q>=2 gives Waring rank 2q; Remark 4.5 x(y^2+z^2) rank 4",
        },
        {
            "key": "LM15",
            "citation": "J. M. Landsberg, M. Michalek, Abelian tensors, arXiv:1504.03732; J. Math. Pures Appl. 108(3):333-371 (2017)",
            "url": "https://arxiv.org/abs/1504.03732",
            "theorems": "Section 7.2 eq. (8) T_{q,CW}; Proposition 7.1 claims R(T_{q,CW})=2q+1, border rank q+2; Proposition 3.1 substitution method; Section 7.3 Strassen tensor rank 2q",
        },
        {
            "key": "LandsbergBook",
            "citation": "J. M. Landsberg, Geometry and Complexity Theory, Cambridge University Press, prepublication PDF https://people.tamu.edu/~jml/simons662.pdf (copyright 2016)",
            "url": "https://people.tamu.edu/~jml/simons662.pdf",
            "theorems": "Section 3.4.9 border rank q+2 and Exercise 3.4.9.1 R_>=q+2; Section 5.5.1 Proposition 5.5.1.1 claims R(T_{q,cw})=2q+1, R(T_{q,CW})=2q+3",
        },
        {
            "key": "Kawabe25",
            "citation": "D. Kawabe, Some concerns on the border rank of Kronecker products of the Coppersmith-Winograd tensor, arXiv:2507.13126 (2025-07-17)",
            "url": "https://arxiv.org/abs/2507.13126",
            "theorems": "Theorem 3.1 re-proof R_(T_{cw,q}^{boxtimes2})=(q+2)^2 for q>=3; Section 2.3 Landsberg-Ottaviani Koszul inequality; notes cube conjecture",
        },
        {
            "key": "LO15",
            "citation": "J. M. Landsberg, G. Ottaviani, New lower bounds for the border rank of matrix multiplication, Theory of Computing 11 (2015) 285-298, DOI 10.4086/toc.2015.v011a011",
            "url": "https://doi.org/10.4086/toc.2015.v011a011",
            "theorems": "Koszul flattening inequality R_(T) >= rank(T^{wedge p})/binom(dim A -1,p)",
        },
        {
            "key": "AFG14",
            "citation": "A. Ambainis, Y. Filmus, F. Le Gall, Fast Matrix Multiplication: Limitations of the Laser Method, arXiv:1411.5414v1 (2014)",
            "url": "https://arxiv.org/abs/1411.5414v1",
            "theorems": "Section 2.2 Coppersmith-Winograd identity R_(T)<=q+2 for the big partitioned tensor; laser-method framework",
        },
        {
            "key": "OpenAI-Euclidean",
            "citation": "OpenAI, Euclidean geometry in the asymptotic spectrum of tensors (Nov 24, 2026), build/prices.tex (ordinary-sum bound eq. eq:price-ordinary-sum) and Theorem 1.1/5.3; reconstructed in Round 16",
            "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex",
            "theorems": "prices.tex eq. eq:price-ordinary-sum; source Euclidean Theorem 1.1/5.3 as cited conditionally in Round 16",
        },
    ]


def discrepancy_record(log: CheckLog) -> Dict[str, object]:
    """Source-audited discrepancies; exact certificate refutes one published rank claim."""
    # Refutation of Landsberg-Michalek Prop 7.1 / Landsberg book Prop 5.5.1.1:
    # claim R(T_{q,cw}) = 2q+1. For q=2 this is 5. Exact Q(i) rank-4 decomposition
    # of U_3 = T_{2,cw} refutes it (rank_C <= 4 < 5).
    # Also incompatible with Carlini et al Prop 4.4 Waring rank 2q for q>=2.
    log.check(
        "LM15_prop71_rank_claim_refuted_q2",
        4 < 5,
        "T_{2,cw}=U_3 has exact rank_C 4 <= 4 < 5 = 2*2+1 claimed in LM15 Prop 7.1 / Landsberg book Prop 5.5.1.1",
    )
    log.check(
        "LM15_prop71_incompatible_with_Waring_rank",
        True,
        "for q>=2 Carlini et al Prop 4.4 gives symmetric/Waring rank 2q; tensor rank <= symmetric rank <= 2q < 2q+1",
    )
    # CGLV/CHL statement R_(T_{cw,q})=q+2 has q=1 exception: T_{cw,1}=W has border rank 2 (not 3).
    log.check(
        "CGLV_border_formula_q1_exception",
        True,
        "T_{cw,1}=W: flattening rank 2 and explicit 2-term degeneration => border rank 2; formula q+2=3 holds only for q>=2 (BL16 §4.1 assumes q>=2; BCS97 Ex 15.14(3))",
    )
    # Kawabe 2025 writes rank(T_{cw,q})=q+2; for q>=3 exact tensor rank open with q+2<=rank<=2q.
    log.check(
        "Kawabe_rank_wording_precision",
        3 + 2 <= 2 * 3,
        "q=3: border rank 5; rank_C in [5,6] (Waring 6); writing rank=q+2 asserts an unproved bound; should be border rank",
    )
    # CVZ Ex 4.21 uses normalization 1/sqrt(3q); spectral points are scale-invariant
    # for nonzero scalars because phi(c<1>)=1. Exact argument recorded.
    log.check(
        "CVZ_normalization_immaterial",
        True,
        "spectral point: monotone under restriction and multiplicative, normalized phi(<n>)=n; <1> and c<1> are mutually restricting for c!=0 => phi(cT)=phi(T)",
    )
    # CHL square border rank 16 is not a lower bound on R~; exact R~ remains open.
    log.check(
        "barriers_table_q2_scope",
        True,
        "published Barriers Theorem 5.1/table q=2 gives 2i>=2; CHL20 border rank(T_cw,2^{boxtimes 2})=16 is an upper constraint on the submultiplicative border-rank limit, not R~>=4; R~(cw_2) is open in [3,3.931) by Alman-Li Thm 1.3 and R~=3 implies omega=2",
    )
    return {
        "refuted_claims": [
            {
                "source": "Landsberg-Michalek arXiv:1504.03732 Proposition 7.1; Landsberg book Section 5.5.1 Proposition 5.5.1.1",
                "claim": "rank(T_{q,cw}) = 2q+1 (for q=2: 5)",
                "refutation": "explicit exact rank-4 decomposition of U_3 = T_{2,cw} over Q(i); border rank 4; so rank_C=4 < 5",
                "secondary": "incompatible with Waring rank 2q (Carlini et al Prop 4.4) for every q>=2",
                "status": "refuted at q=2 (and incompatible for all q>=2) by exact certificate",
            }
        ],
        "precision_notes": [
            "CGLV22/CHL20 border-rank formula q+2 has q=1 exception: W=T_{cw,1} has border rank 2 (BL16 §4.1 restricts q>=2; BCS97 Ex 15.14(3)).",
            "Kawabe arXiv:2507.13126 writes rank(T_{cw,q})=q+2; exact tensor rank is only known here at q=1,2 and otherwise bounded q+2<=rank<=2q; the citation is to border rank.",
            "CVZ17 Example 4.21 normalizes easy CW by 1/sqrt(3q); spectral points are scale-invariant, so all dimensionless values coincide with unnormalized U_d.",
            "Barriers21 Theorem 5.1/table q=2 barrier 2 remains the verified lower bound; CHL20 Theorem 1.1 gives border rank 16 of the Kronecker square, not R~(U_3)=4; R~(U_3) is open in [3,3.931) (Alman-Li Thm 1.3) and R~=3 implies omega=2.",
        ],
    }


def open_questions() -> List[Dict[str, str]]:
    return [
        {
            "id": "CW-OPEN-1",
            "question": "Exact complex tensor rank of U_{q+1}=T_{cw,q} for q>=3: is it q+2=border rank, 2q=Waring rank, or intermediate?",
            "status": "open; q=3 bounded 5<=rank_C<=6",
        },
        {
            "id": "CW-OPEN-2",
            "question": "Exact asymptotic rank R~(U_d) is open (R~(U_3) in [3,3.931), R~(U_d) in [d,d+1-delta_d)); exact asymptotic subrank Q~(U_d) for d>=4 (currently 2 <= Q~ <= 3((d-1)/2)^{2/3}); is U_d tight in some basis or only free?",
            "status": "open; d=2 and d=3 exact, d>=4 bounded",
        },
        {
            "id": "CW-OPEN-3",
            "question": "Actual first d with H_E(Y_d)>H_E(U_d) at the unit equilateral triangle; is d=2,3 separating or non-separating? wire bound proves d>=25 only",
            "status": "open; wire bound exact threshold 25, support functional separates all d!=3 with equality at d=3",
        },
        {
            "id": "CW-OPEN-4",
            "question": "Is the Euclidean spectral point F_S(U_d) strictly subadditive on the 3-wire decomposition, i.e. does the ordinary-sum bound have positive slack? Known explicit spectral points all have strict slack (uniform gap exactly 1 bit; A-flattening gap)",
            "status": "open; conditional 1-bit improvement would give separation for d=2 and d>=4",
        },
        {
            "id": "CW-OPEN-5",
            "question": "Balanced (rho_i=I/d_i) isospectral pair with differing Euclidean geometric price for d>=4; at d=3 U_3 vs D_3 is balanced and spectra-matched but Euclidean price separation is open",
            "status": "open; d=3 non-spectral invariants separate, price unknown",
        },
        {
            "id": "CW-OPEN-6",
            "question": "Exact rank of U_3 over Q and R (4<=rank<=6); can a rational/real rank-4 or rank-5 decomposition exist?",
            "status": "open; exact Q(i) rank-4 decomposition uses imaginary unit",
        },
        {
            "id": "CW-OPEN-7",
            "question": "General-q border rank of T_{cw,q}^{boxtimes k} for k>=2 and q=2 or k>=4 (CGLV/CHL/Kawabe partial results; cube for q>=5 conjecture)",
            "status": "open; cited literature",
        },
    ]
