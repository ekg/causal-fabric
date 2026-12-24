"""Exact-arithmetic core for Round-18 lane `round18_coherent_construction`.

Owned paths: ``experiments/round18_coherent_construction/`` and
``tests/test_round18_coherent_construction.py``.  No floating point, no
randomness, no wall clock and no sibling-lane import enters this module.

Central arithmetic: Python integers and ``fractions.Fraction``.  Bounded exact
computations certify finite facts only and are never promoted to unbounded or
asymptotic statements.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], Fraction]


def frac_str(x: Fraction) -> str:
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


# ---------------------------------------------------------------------------
# Tensors T_omega on G = F_2^m
# ---------------------------------------------------------------------------


def group_tensor(m: int, kind: str = "trivial") -> Tuple[Tensor, int]:
    """T_omega = sum_{a,b in F_2^m} omega(a,b) |a,b,a+b,a+b>.

    Labels are integers 0..2^m-1 with bitwise xor addition.  For ``kind ==
    "pauli"`` m must be even (m = 2n) and omega(A,B) = (-1)^{sum_j a_{j,1}
    b_{j,2}} over the n two-bit blocks, matching T_pauli^{x n}.
    """
    N = 1 << m
    T: Tensor = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            s = Fraction(1)
            if kind == "pauli":
                if m % 2 != 0:
                    raise ValueError("pauli cocycle requires even m")
                sign = 1
                for j in range(m // 2):
                    aj = (a >> (2 * j)) & 3
                    bj = (b >> (2 * j)) & 3
                    if ((aj >> 1) & 1) and (bj & 1):
                        sign = -sign
                s = Fraction(sign)
            elif kind != "trivial":
                raise ValueError("unknown kind")
            key = (a, b, c, c)
            T[key] = T.get(key, Fraction(0)) + s
    return T, N


def tensor_power(kind: str, n: int) -> Tuple[Tensor, int]:
    """T_kind^{x n} = T_omega on G = F_2^{2n} (local dimension N = 4^n)."""
    return group_tensor(2 * n, kind)


def pauli_block_sign(a: int, b: int, n: int) -> int:
    sign = 1
    for j in range(n):
        aj = (a >> (2 * j)) & 3
        bj = (b >> (2 * j)) & 3
        if ((aj >> 1) & 1) and (bj & 1):
            sign = -sign
    return sign


# ---------------------------------------------------------------------------
# Exact ranks and small linear algebra
# ---------------------------------------------------------------------------


def rref(mat: Sequence[Sequence[Fraction]]):
    A = [[Fraction(x) for x in row] for row in mat]
    if not A:
        return A, []
    m, n = len(A), len(A[0])
    pivots = []
    row = 0
    for col in range(n):
        piv = None
        for r in range(row, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[row], A[piv] = A[piv], A[row]
        inv = Fraction(1) / A[row][col]
        for j in range(col, n):
            A[row][j] *= inv
        for r in range(m):
            if r != row and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, n):
                    A[r][j] -= f * A[row][j]
        pivots.append(col)
        row += 1
        if row == m:
            break
    return A, pivots


def matrix_rank_fraction(mat: Sequence[Sequence[Fraction]]) -> int:
    _, pivots = rref(mat)
    return len(pivots)


def in_row_space(mat: Sequence[Sequence[Fraction]],
                 vec: Sequence[Fraction]) -> bool:
    A = [[Fraction(x) for x in row] for row in mat]
    r0 = matrix_rank_fraction(A) if A else 0
    if not A:
        return all(Fraction(x) == 0 for x in vec)
    A2 = [row[:] for row in A]
    A2.append([Fraction(x) for x in vec])
    return matrix_rank_fraction(A2) == r0


# ---------------------------------------------------------------------------
# Monomial box (coordinate diagonal) restrictions
# ---------------------------------------------------------------------------


def box_entries(T: Tensor, subsets: Sequence[Sequence[int]]):
    A, B, C, D = subsets
    entries = []
    for a in A:
        for b in B:
            for c in C:
                for d in D:
                    val = T.get((a, b, c, d), Fraction(0))
                    if val != 0:
                        entries.append(((a, b, c, d), val))
    return entries


def verify_box_restriction(T: Tensor, subsets: Sequence[Sequence[int]]) -> dict:
    """Certify that the coordinate box selects exactly a matching of size r.

    If it does, last-leg diagonal rescaling by the inverse coefficient gives
    an exact restriction <r>_4 <= T over Q.
    """
    r = len(subsets[0])
    if any(len(s) != r for s in subsets):
        return {"certified": False, "reason": "unequal subset sizes"}
    entries = box_entries(T, subsets)
    terms = [e[0] for e in entries]
    coeffs = [e[1] for e in entries]
    proj_sizes = [len({t[i] for t in terms}) for i in range(4)]
    matching = (
        len(terms) == r
        and all(sz == r for sz in proj_sizes)
        and all(co != 0 for co in coeffs)
    )
    if not matching:
        return {
            "certified": False,
            "reason": "box terms are not a matching of size r",
            "r": r,
            "term_count": len(terms),
            "projection_sizes": proj_sizes,
            "terms": [list(t) for t in terms],
        }
    # Order terms by last-party label (distinct) to define the diagonal.
    order = sorted(range(r), key=lambda i: terms[i][3])
    terms = [terms[i] for i in order]
    coeffs = [coeffs[i] for i in order]
    weights = [Fraction(1) / c for c in coeffs]
    # The restriction with last-leg weights w_j = 1/c_j is exactly <r>_4.
    # Because the box has exactly these r support terms and distinct
    # projections, projecting onto the selected coordinates gives diagonal
    # entries w_j * c_j = 1 and zero elsewhere.
    return {
        "certified": True,
        "r": r,
        "terms": [list(t) for t in terms],
        "coefficients": [frac_str(c) for c in coeffs],
        "last_leg_weights": [frac_str(w) for w in weights],
        "diagonal_products": [frac_str(c * w) for c, w in zip(coeffs, weights)],
        "projection_sizes": proj_sizes,
    }


def max_box_exhaustive(T: Tensor, N: int) -> dict:
    """Exhaustive coordinate-box maximum for tiny N (N <= 4)."""
    if N > 4:
        raise ValueError("exhaustive box maximum only for N <= 4")
    boxes_by_size = {}
    max_r = 0
    witness = None
    subsets = [list(s) for k in range(1, N + 1)
               for s in combinations(range(N), k)]
    for r in range(N, 0, -1):
        rs = [s for s in subsets if len(s) == r]
        count = 0
        w = None
        for A in rs:
            for B in rs:
                for C in rs:
                    for D in rs:
                        res = verify_box_restriction(T, [A, B, C, D])
                        if res["certified"]:
                            count += 1
                            if w is None:
                                w = res
        boxes_by_size[str(r)] = count
        if count > 0 and max_r == 0:
            max_r = r
            witness = w
    # counts of valid matching boxes (not all boxes) for each size
    return {"max_r": max_r, "matching_boxes_by_size": boxes_by_size,
            "witness": witness}


# ---------------------------------------------------------------------------
# Full coherent restriction certification (exact rational local maps)
# ---------------------------------------------------------------------------


def verify_restriction_full(T: Tensor, dims: Sequence[int],
                            mats: Sequence[Sequence[Sequence[Any]]],
                            r: int) -> dict:
    """Compute (x_p mats[p]) T exactly and compare with <r>_4.

    Each ``mats[p]`` is an r x dims[p] matrix (rows = output coordinates,
    columns = input coordinates) of exact integers/Fractions.  Intended for
    tiny dimensions only.
    """
    k = len(dims)
    for p in range(k):
        if len(mats[p]) != r or any(len(row) != dims[p] for row in mats[p]):
            return {"equal_unit": False, "reason": "matrix shape mismatch"}
    out: Dict[Tuple[int, ...], Fraction] = {}
    for coord, val in T.items():
        if val == 0:
            continue
        cols = [[Fraction(mats[p][row][coord[p]]) for row in range(r)]
                for p in range(k)]
        for idx in product(range(r), repeat=k):
            v = Fraction(val)
            for p in range(k):
                v *= cols[p][idx[p]]
                if v == 0:
                    break
            if v != 0:
                out[idx] = out.get(idx, Fraction(0)) + v
    nonzero = {k: v for k, v in out.items() if v != 0}
    expected = {tuple([j] * k): Fraction(1) for j in range(r)}
    ok = nonzero == expected
    return {
        "equal_unit": ok,
        "r": r,
        "nonzero_entry_count": len(nonzero),
        "matches_unit_tensor": ok,
    }


# ---------------------------------------------------------------------------
# Exact N=8 coherent certificate for T(G_3) = T(G_1)^{x 3}
# ---------------------------------------------------------------------------


def chi(p: int, a: int) -> int:
    """Character chi_p(a) = (-1)^{popcount(p & a)} on F_2^3."""
    return -1 if bin(p & a).count("1") % 2 else 1


def n8_character_certificate() -> dict:
    """Exact rational restriction <4>_4 <= T(G_3), dims 8 (N = 8).

    Characters p = (3,5,6,7); classes (pairs) with prescribed differences
    delta = (4,2,1,7): {0,4}, {1,3}, {6,7}, {2,5}.  P = Q are the character
    matrices, A_3 row j has lambda_c on C_j, A_4 row j has 1 on C_j.
    """
    N = 8
    p = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    lam = {
        0: Fraction(1, 16), 4: Fraction(1, 16),
        1: Fraction(-1, 16), 3: Fraction(-1, 16),
        6: Fraction(1, 16), 7: Fraction(1, 16),
        2: Fraction(-1, 16), 5: Fraction(1, 16),
    }
    P = [[Fraction(chi(pj, a)) for a in range(N)] for pj in p]
    Q = [row[:] for row in P]
    A3 = [[Fraction(0)] * N for _ in range(4)]
    A4 = [[Fraction(0)] * N for _ in range(4)]
    for j, (c, c2) in enumerate(pairs):
        A3[j][c] = lam[c]
        A3[j][c2] = lam[c2]
        A4[j][c] = Fraction(1)
        A4[j][c2] = Fraction(1)
    T, _ = group_tensor(3, "trivial")
    ver = verify_restriction_full(T, (N, N, N, N), [P, Q, A3, A4], 4)
    return {
        "dim": N,
        "r": 4,
        "characters": p,
        "classes": [list(x) for x in pairs],
        "lambda": {str(k): frac_str(v) for k, v in lam.items()},
        "verification": ver,
    }


# ---------------------------------------------------------------------------
# Reduction certificate (Theorem 1) on the n=2 box
# ---------------------------------------------------------------------------


def reduction_certificate_from_box(T: Tensor,
                                   subsets: Sequence[Sequence[int]]) -> dict:
    """Build and verify the Theorem-1 matrices (P,Q,C_j,mu_j) for a box.

    The box must be a matching of size r with terms (a_j,b_j,c_j,c_j).  Set
    C_j = {c_j}, mu_j(c_j) = 1/coeff_j; P[j,a] = delta_{a, a_j},
    Q[j,b] = delta_{b, b_j}; then P M_j Q^T = E_jj.
    """
    res = verify_box_restriction(T, subsets)
    if not res["certified"]:
        return {"verified": False, "reason": "box not certified"}
    r = res["r"]
    terms = res["terms"]
    N = len(subsets[0])  # placeholder; actual dim passed via subsets not N
    return _reduction_check(T, terms, r)


def _reduction_check(T: Tensor, terms, r: int) -> dict:
    N = 1
    # infer N from term labels: N = 1 << bits needed; caller boxes live in 0..N-1
    maxlab = max(max(t) for t in terms)
    # dimension is passed by subsets; here infer as next power of two or max+1
    dims = [0, 0, 0, 0]
    # We instead require explicit max_dim from tensor support keys
    max_support = max(max(key) for key in T.keys()) + 1
    N = max_support
    classes = [[t[2]] for t in terms]
    lam = {t[2]: Fraction(1) / T[(t[0], t[1], t[2], t[3])] for t in terms}
    P = [[Fraction(0)] * N for _ in range(r)]
    Q = [[Fraction(0)] * N for _ in range(r)]
    for j, t in enumerate(terms):
        P[j][t[0]] = Fraction(1)
        Q[j][t[1]] = Fraction(1)
    ok = True
    for j in range(r):
        # E_jj = P M_j Q^T, where M_j[a,b] = mu_j(a+b) omega(a,b)
        E = [[Fraction(0)] * r for _ in range(r)]
        for jp in range(r):
            for jpp in range(r):
                s = Fraction(0)
                a = terms[jp][0]
                b = terms[jpp][1]
                c = a ^ b
                if c in classes[j]:
                    s += lam[c] * T.get((a, b, c, c), Fraction(0))
                E[jp][jpp] = s
        target = [[Fraction(1) if (jp == j and jpp == j) else Fraction(0)
                   for jpp in range(r)] for jp in range(r)]
        if E != target:
            ok = False
    return {
        "verified": ok,
        "r": r,
        "N": N,
        "classes": classes,
        "mu": {str(k): frac_str(v) for k, v in lam.items()},
    }


# ---------------------------------------------------------------------------
# Tightness linear system (CVZ Definition 4.1) exact nullspace check
# ---------------------------------------------------------------------------


def tightness_linear_check(m: int) -> dict:
    """Exact rank/nullspace of sum_i u_i(alpha_i) = 0 for support of T(G_m).

    Returns the dimension of the solution space and exact forced equalities
    demonstrating that no injective solution exists for m = 1, 2.
    """
    N = 1 << m
    # unknowns u_i(a), i=0..3, a in 0..N-1 -> index i*N + a
    nvar = 4 * N
    rows = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            row = [Fraction(0)] * nvar
            row[0 * N + a] += 1
            row[1 * N + b] += 1
            row[2 * N + c] += 1
            row[3 * N + c] += 1
            rows.append(row)
    R, pivots = rref(rows)
    rank = len(pivots)
    dim = nvar - rank
    # Forced equalities: check whether e_{(i,a)} - e_{(i,a')} lies in the
    # row space of the system (then every solution has u_i(a) = u_i(a')).
    forced = []
    for i in range(4):
        for a in range(N):
            for a2 in range(a + 1, N):
                vec = [Fraction(0)] * nvar
                vec[i * N + a] = Fraction(1)
                vec[i * N + a2] = Fraction(-1)
                if in_row_space(rows, vec):
                    forced.append([i, a, a2])
    return {
        "m": m,
        "N": N,
        "unknowns": nvar,
        "equations": len(rows),
        "rank": rank,
        "nullity": dim,
        "forced_equalities": forced,
        "no_injective_solution": len(forced) > 0,
    }


# ---------------------------------------------------------------------------
# Exact integer threshold comparisons
# ---------------------------------------------------------------------------


def exact_threshold_table(max_n: int = 8) -> List[dict]:
    """r_n = least integer r with r^3 * 16^n > 729^n (i.e. r > (9/2^{4/3})^n).

    Compares arithmetically with 2^{2n-1}; Theorem 2 is OPEN after audit, so
    this conditional sequence is NOT a promoted bound.  No floats.
    """
    out = []
    for n in range(1, max_n + 1):
        r = 1
        while 16 ** n * r ** 3 <= 729 ** n:
            r += 1
        bound = 2 ** (2 * n - 1)
        out.append({
            "n": n,
            "N": 4 ** n,
            "threshold_witness_r": r,
            "conditional_not_promoted_2pow2n_1": bound,
            "bound_below_threshold": bound < r,
            "cube_comparison_lhs": 2 ** (10 * n - 3),
            "cube_comparison_rhs": 729 ** n,
            "bound_cube_below_monomial_cube": 2 ** (10 * n - 3) < 729 ** n,
        })
    return out


def exact_endpoint_identities() -> dict:
    """Exact identities for 9/2^{4/3} = (729/16)^{1/3}."""
    return {
        "x_cubed_num": 729,
        "x_cubed_den": 16,
        "x6_num": 729 ** 2,
        "x6_den": 16 ** 2,
        "x_gt_sqrt6": 729 > 16 * 16,  # x^3=729/16 > (sqrt6)^3=6^{3/2}; use x^6>6^3
        "x6_gt_6_cubed": 729 ** 2 > 6 ** 3 * 16 ** 2,
        "x_lt_4": 729 < 16 * 64,
        "x_gt_3": 729 > 16 * 27,
    }
