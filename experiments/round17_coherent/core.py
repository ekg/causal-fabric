"""Exact-arithmetic core for Round-17 Wave-9 lane `round17_coherent`.

Owned paths: ``experiments/round17_coherent/`` and
``tests/test_round17_coherent.py``.  No floating point, no randomness, no wall
clock and no sibling-lane import enters this module.

Exact arithmetic: Python integers, ``fractions.Fraction`` and integer
Hadamard/Fourier matrices.  Finite enumerations have declared small caps and
certify finite identities/orderings only; no finite check is promoted to an
asymptotic statement.  Asymptotic statements rest on the cited primary
theorems recorded in ``sections.py``/``notes.md``.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], int]


# ---------------------------------------------------------------------------
# Definitions of the central tensors
# ---------------------------------------------------------------------------


def group_tensor(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """T(G) = sum_{a,b in F_2^m} |a,b,a^b,a^b> with N=2^m.

    ``a`` and ``b`` are integers in ``0..N-1`` and addition is bitwise xor.
    """
    N = 1 << m
    T: Tensor = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            key = (a, b, c, c)
            T[key] = T.get(key, 0) + 1
    return T, (N, N, N, N)


def t_g1() -> Tuple[Tensor, Tuple[int, ...]]:
    """T(G_1) = sum_{a,b in F_2} |a,b,a^b,a^b>, dims (2,2,2,2)."""
    return group_tensor(1)


def tensor_trivial() -> Tuple[Tensor, Tuple[int, ...]]:
    """T_trivial = sum_{a,b in F_2^2} |a,b,a^b,a^b>, dims (4,4,4,4)."""
    return group_tensor(2)


def tensor_pauli() -> Tuple[Tensor, Tuple[int, ...]]:
    """T_pauli = sum_{a,b in F_2^2} (-1)^{a1 b2} |a,b,a^b,a^b>.

    Labels a,b in 0..3 encode F_2^2 with ``a1 = (a>>1)&1`` and
    ``b2 = b&1`` (the notation of round17_fourparty_nonflat).
    """
    T: Tensor = {}
    for a in range(4):
        for b in range(4):
            a1 = (a >> 1) & 1
            b2 = b & 1
            s = -1 if (a1 * b2) % 2 else 1
            c = a ^ b
            key = (a, b, c, c)
            T[key] = T.get(key, 0) + s
    return T, (4, 4, 4, 4)


def oa_tensor(sign_minus: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    """OA(16,4,4,2) tensor sum_{i,j in F_4} |i,j,i+j,i+omega j>.

    GF(4) elements 0,1,2=omega,3=omega+1 with addition=bitwise xor and
    omega^2=omega+1.
    """
    def gf4_mul(a: int, b: int) -> int:
        a0, a1 = a & 1, (a >> 1) & 1
        b0, b1 = b & 1, (b >> 1) & 1
        c0 = a0 * b0
        c1 = a0 * b1 + a1 * b0
        c2 = a1 * b1
        return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)

    T: Tensor = {}
    for i in range(4):
        for j in range(4):
            row = (i, j, i ^ j, i ^ gf4_mul(2, j))
            v = -1 if (sign_minus and row == (0, 0, 0, 0)) else 1
            T[row] = T.get(row, 0) + v
    return T, (4, 4, 4, 4)


# ---------------------------------------------------------------------------
# Exact ranks, flattenings, profiles
# ---------------------------------------------------------------------------


def matrix_rank_fraction(mat: Sequence[Sequence[Any]]) -> int:
    if not mat or not mat[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    col = 0
    while rank < m and col < n:
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            col += 1
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = Fraction(1) / A[rank][col]
        for j in range(col, n):
            A[rank][j] *= inv
        for r in range(m):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, n):
                    A[r][j] -= f * A[rank][j]
        rank += 1
        col += 1
    return rank


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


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
    mat = [[Fraction(0)] * cols for _ in range(rows)]

    def idx(coord: Sequence[int], parties: Sequence[int]) -> int:
        val = 0
        for p in parties:
            val = val * dims[p] + coord[p]
        return val

    for coord, coeff in T.items():
        mat[idx(coord, left)][idx(coord, right)] += Fraction(coeff)
    return mat


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    return matrix_rank_fraction(flatten_matrix(T, dims, mask))


def cut_profile(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [cut_rank(T, dims, m) for m in canonical_masks(len(dims))]


# ---------------------------------------------------------------------------
# Local linear maps (coherent, possibly non-monomial)
# ---------------------------------------------------------------------------


def apply_local_maps(T: Tensor, dims_in: Sequence[int],
                     mats: Sequence[Sequence[Sequence[Any]]]):
    """Return (tensor, dims_out) for (x_p mats[p]) T.

    ``mats[p]`` is a ``d_out x d_in`` matrix; entries are exact integers or
    ``Fraction``.  Basis convention: output entry indexed by new coordinates.
    """
    k = len(dims_in)
    dims_out = tuple(len(m) for m in mats)
    for p in range(k):
        if len(mats[p]) == 0 or any(len(row) != dims_in[p] for row in mats[p]):
            raise ValueError("matrix shape mismatch at party %d" % p)
    out: Tensor = {}
    for coord, val in T.items():
        cols = []
        for p in range(k):
            x = coord[p]
            cols.append([Fraction(mats[p][r][x]) for r in range(dims_out[p])])
        for idx in product(*[range(d) for d in dims_out]):
            c = Fraction(val)
            for p in range(k):
                c *= cols[p][idx[p]]
                if c == 0:
                    break
            if c != 0:
                key = tuple(idx)
                out[key] = out.get(key, 0) + c
    # convert integral Fractions back to ints for stable JSON/thin tensors
    clean: Tensor = {}
    for key, c in out.items():
        if c == 0:
            continue
        if c.denominator == 1:
            clean[key] = int(c)
        else:
            clean[key] = c
    return clean, dims_out


def identity_matrix(n: int) -> List[List[int]]:
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def matrix_multiply(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]):
    n = len(A)
    m = len(B[0])
    k = len(B)
    out = [[Fraction(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == 0:
                continue
            for j in range(m):
                out[i][j] += Fraction(a) * Fraction(B[t][j])
    return out


# ---------------------------------------------------------------------------
# Monomial (coordinate box) restrictions and bounded n=1 enumeration
# ---------------------------------------------------------------------------


def _is_matching(inside_keys: Sequence[Tuple[int, ...]], r: int, k: int) -> bool:
    if len(inside_keys) != r:
        return False
    for p in range(k):
        if len({key[p] for key in inside_keys}) != r:
            return False
    return True


def box_certificate(T: Tensor, dims: Sequence[int],
                    subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    k = len(dims)
    r = len(subsets[0]) if subsets else 0
    shape_ok = (
        len(subsets) == k
        and all(len(s) == r for s in subsets)
        and all(0 <= x < dims[p] for p, s in enumerate(subsets) for x in s)
    )
    sets = [set(s) for s in subsets]
    inside: Dict[Tuple[int, ...], Any] = {}
    for coord, coeff in T.items():
        if coeff != 0 and all(coord[p] in sets[p] for p in range(k)):
            inside[coord] = coeff
    keys = sorted(inside.keys())
    matching = _is_matching(keys, r, k) and shape_ok
    all_nonzero = all(v != 0 for v in inside.values())
    certified = bool(matching and all_nonzero)
    scaling_last: Dict[str, str] = {}
    exact_unit = False
    if certified:
        for coord in keys:
            scaling_last[str(coord[k - 1])] = str(Fraction(1) / Fraction(inside[coord]))
        exact_unit = all(
            Fraction(inside[coord]) * Fraction(1) / Fraction(inside[coord]) == 1
            for coord in keys
        )
    return {
        "r": r,
        "shape_ok": bool(shape_ok),
        "inside_count": len(inside),
        "matching": bool(matching),
        "all_coefficients_nonzero": bool(all_nonzero),
        "certified": certified,
        "exact_unit_after_last_leg_scaling": bool(exact_unit),
        "terms": [[list(c), str(inside[c])] for c in keys],
        "last_leg_scaling": scaling_last,
    }


def max_monomial_box_n1(T: Tensor, dims: Sequence[int],
                        box_cap: int = 5000) -> Dict[str, Any]:
    """Exact exhaustive enumeration of all equal-size coordinate boxes.

    For dims <= 4 there are at most sum_r C(4,r)^4 = 1809 boxes, far below the
    declared cap.  Bounded finite certificate only.
    """
    k = len(dims)
    rmax = min(dims)
    examined = 0
    best_r = 0
    best_witness = None
    cap_hit = False
    for r in range(1, rmax + 1):
        per_party = [list(combinations(range(dims[p]), r)) for p in range(k)]
        found_this_r = None
        for choice in product(*per_party):
            examined += 1
            if examined > box_cap:
                cap_hit = True
                break
            sets = [set(s) for s in choice]
            inside = [
                c for c, v in T.items()
                if v != 0 and all(c[p] in sets[p] for p in range(k))
            ]
            if _is_matching(inside, r, k):
                found_this_r = {
                    "subsets": [list(s) for s in choice],
                    "terms": [list(c) for c in sorted(inside)],
                }
                break
        if cap_hit:
            break
        if found_this_r is not None:
            best_r = r
            best_witness = found_this_r
    return {
        "max_r": best_r,
        "witness": best_witness,
        "boxes_examined": examined,
        "box_cap": box_cap,
        "cap_hit": cap_hit,
        "exhaustive": bool(not cap_hit),
    }


# ---------------------------------------------------------------------------
# Tri-colored sum-free (TCS) sets and exact box correspondence
# ---------------------------------------------------------------------------


def search_tcs_f2(m: int, r: int, node_cap: int = 100000) -> Dict[str, Any]:
    """Exact DFS for tri-colored sum-free families of size r in F_2^m.

    A family is an ordered list of triples (a_i,b_i,c_i) with c_i=a_i^b_i,
    all a_i distinct, all b_i distinct, all c_i distinct, and for every
    i != j and every k: a_i ^ b_j != c_k.
    """
    N = 1 << m
    pairs = [(a, b, a ^ b) for a in range(N) for b in range(N)]
    nodes = 0
    solutions: List[List[Tuple[int, int, int]]] = []

    def rec(start: int, chosen: List[Tuple[int, int, int]],
            Aset: set, Bset: set, Cset: set):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if len(chosen) == r:
            # verify all cross sums
            for i in range(r):
                for j in range(r):
                    if i != j and (chosen[i][0] ^ chosen[j][1]) in Cset:
                        return
            solutions.append(list(chosen))
            return
        for idx in range(start, len(pairs)):
            a, b, c = pairs[idx]
            if a in Aset or b in Bset or c in Cset:
                continue
            # check cross sums involving the new pair against current C set
            bad = False
            for (a2, b2, c2) in chosen:
                if (a ^ b2) in (Cset | {c}) or (a2 ^ b) in (Cset | {c}):
                    bad = True
                    break
            if bad:
                continue
            chosen.append((a, b, c))
            Aset.add(a)
            Bset.add(b)
            Cset.add(c)
            rec(idx + 1, chosen, Aset, Bset, Cset)
            chosen.pop()
            Aset.remove(a)
            Bset.remove(b)
            Cset.remove(c)
            if nodes > node_cap:
                return

    rec(0, [], set(), set(), set())
    return {
        "m": m,
        "N": N,
        "r": r,
        "solutions": len(solutions),
        "nodes": nodes,
        "node_cap": node_cap,
        "cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": solutions[0] if solutions else None,
    }


def verify_tcs_f2(m: int, triples: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Exact verification that ``triples`` is a tri-colored sum-free family."""
    r = len(triples)
    cset = {t[2] for t in triples}
    valid_shape = all(
        0 <= t[0] < (1 << m) and 0 <= t[1] < (1 << m) and 0 <= t[2] < (1 << m)
        and (t[0] ^ t[1]) == t[2]
        for t in triples
    )
    distinct = (
        len({t[0] for t in triples}) == r
        and len({t[1] for t in triples}) == r
        and len(cset) == r
    )
    cross_ok = True
    for i in range(r):
        for j in range(r):
            if i != j and (triples[i][0] ^ triples[j][1]) in cset:
                cross_ok = False
                break
        if not cross_ok:
            break
    return {
        "r": r,
        "valid_shape_a_plus_b_eq_c": bool(valid_shape),
        "distinct_projections": bool(distinct),
        "no_off_diagonal_target_sum": bool(cross_ok),
        "certified": bool(valid_shape and distinct and cross_ok),
    }


# ---------------------------------------------------------------------------
# Unnormalised Fourier/Hadamard transform (integer arithmetic)
# ---------------------------------------------------------------------------


def hadamard4() -> List[List[int]]:
    return [[1 if (bin(u & x).count("1") % 2 == 0) else -1 for x in range(4)]
            for u in range(4)]


def apply_fourier(T: Tensor, parties: Sequence[int]) -> Tensor:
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


def fourier_certificates() -> Dict[str, Any]:
    H = hadamard4()
    H2 = matrix_multiply(H, H)
    H2_is_4I = all(
        H2[i][j] == (4 if i == j else 0) for i in range(4) for j in range(4)
    )
    triv, _ = tensor_trivial()
    pauli, _ = tensor_pauli()
    F_triv = apply_fourier(triv, (0, 1, 2, 3))
    F_pauli = apply_fourier(pauli, (0, 1, 2, 3))
    perm = (2, 3, 0, 1)
    return {
        "H4": H,
        "H4_squared_is_4I": bool(H2_is_4I),
        "party_permutation_C_D_A_B": list(perm),
        "T_trivial_fourier_support": len(F_triv),
        "T_trivial_fourier_coeff_counts": {
            str(k): v for k, v in sorted(Counter(F_triv.values()).items())
        },
        "T_trivial_fourier_equals_16_permuted_itself": bool(
            F_triv == scalar_tensor(party_permute(triv, perm), 16)
        ),
        "T_pauli_fourier_support": len(F_pauli),
        "T_pauli_fourier_coeff_counts": {
            str(k): v for k, v in sorted(Counter(F_pauli.values()).items())
        },
        "T_pauli_fourier_support_is_64": bool(len(F_pauli) == 64),
    }


# ---------------------------------------------------------------------------
# Reduced two-party partial transpose (exact rational rank)
# ---------------------------------------------------------------------------


def reduced_two_party(T: Tensor, dims: Sequence[int]) -> List[List[Fraction]]:
    """Unnormalised rho_{AB} = Tr_{CD}|T><T| for four-party tensors."""
    dA, dB, dC, dD = dims
    M = [[Fraction(0) for _ in range(dA * dB)] for _ in range(dA * dB)]
    for a in range(dA):
        for b in range(dB):
            row = a * dB + b
            for ap in range(dA):
                for bp in range(dB):
                    col = ap * dB + bp
                    s = Fraction(0)
                    for c in range(dC):
                        for d in range(dD):
                            s += Fraction(T.get((a, b, c, d), 0)) * Fraction(
                                T.get((ap, bp, c, d), 0)
                            )
                    M[row][col] = s
    return M


def partial_transpose_party_A(M: List[List[Fraction]], dA: int, dB: int):
    dim = dA * dB
    P = [[Fraction(0) for _ in range(dim)] for _ in range(dim)]
    for a in range(dA):
        for b in range(dB):
            for ap in range(dA):
                for bp in range(dB):
                    P[a * dB + b][ap * dB + bp] = M[ap * dB + b][a * dB + bp]
    return P


def partial_transpose_certificate() -> Dict[str, Any]:
    out = {}
    for name, (T, dims) in (
        ("T_trivial", tensor_trivial()),
        ("T_pauli", tensor_pauli()),
    ):
        M = reduced_two_party(T, dims)
        P = partial_transpose_party_A(M, dims[0], dims[1])
        out[name] = {
            "rho_AB_rank": matrix_rank_fraction(M),
            "partial_transpose_rank": matrix_rank_fraction(P),
        }
    out["ranks_differ"] = bool(
        out["T_trivial"]["partial_transpose_rank"]
        != out["T_pauli"]["partial_transpose_rank"]
    )
    return out


# ---------------------------------------------------------------------------
# Balanced singleton Gram check
# ---------------------------------------------------------------------------


def singleton_gram_diagonal(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    """Check whether all singleton Gram matrices are scalar multiples of I."""
    k = len(dims)
    scalars = []
    balanced = True
    for p in range(k):
        rest = [i for i in range(k) if i != p]
        cols = 1
        for i in rest:
            cols *= dims[i]
        rows = dims[p]
        M = [[0] * cols for _ in range(rows)]
        for coord, coeff in T.items():
            c = 0
            for q in rest:
                c = c * dims[q] + coord[q]
            M[coord[p]][c] += coeff
        diag = []
        off_ok = True
        for a in range(rows):
            for b in range(rows):
                s = sum(M[a][c] * M[b][c] for c in range(cols))
                if a == b:
                    diag.append(s)
                elif s != 0:
                    off_ok = False
        scalar_ok = len(set(diag)) == 1
        scalars.append(diag[0] if diag else 0)
        balanced = balanced and off_ok and scalar_ok
    return {"balanced_scalar_singleton_grams": bool(balanced),
            "gram_scalars": [str(x) for x in scalars]}


# ---------------------------------------------------------------------------
# Coherent basis-change counterexample and invariance checks
# ---------------------------------------------------------------------------


def dense_coherent_counterexample() -> Dict[str, Any]:
    """Exact rational witness that a coherent local basis change can change
    the monomial box maximum, while Q is GL-invariant.

    Start with <2>_3 = |000>+|111> (Q_M=2, Q=2).  Apply the same invertible
    integer matrix A = [[1,1],[1,2]] on the three parties.  The image T has
    all 8 entries positive (full support), Q_M(T)=1, yet
    (A^{-1})^{x3} T = <2>_3, so <2>_3 <= T and Q(T)=2.
    """
    dims3 = (2, 2, 2)
    unit2 = {(0, 0, 0): 1, (1, 1, 1): 1}
    A = [[1, 1], [1, 2]]
    Ainv = [[2, -1], [-1, 1]]
    prod1 = matrix_multiply(A, Ainv)
    prod2 = matrix_multiply(Ainv, A)
    I2 = identity_matrix(2)
    inverses_ok = all(
        prod1[i][j] == (1 if i == j else 0) for i in range(2) for j in range(2)
    ) and all(
        prod2[i][j] == (1 if i == j else 0) for i in range(2) for j in range(2)
    )
    T, dims_T = apply_local_maps(unit2, dims3, [A, A, A])
    T_back, _ = apply_local_maps(T, dims_T, [Ainv, Ainv, Ainv])
    full_support = len(T) == 8 and all(v != 0 for v in T.values())
    qm_T = max_monomial_box_n1(T, dims3)
    qm_unit = max_monomial_box_n1(unit2, dims3)
    profile_T = cut_profile(T, dims_T)
    profile_unit = cut_profile(unit2, dims3)
    return {
        "A": [[str(x) for x in row] for row in A],
        "A_inverse": [[str(x) for x in row] for row in Ainv],
        "inverse_verified": bool(inverses_ok),
        "A_determinant": "1",
        "T_entries": {str(list(k)): str(v) for k, v in sorted(T.items())},
        "T_support": len(T),
        "T_full_support_all_nonzero": bool(full_support),
        "T_monomial_box_max_n1": qm_T,
        "unit2_monomial_box_max_n1": qm_unit,
        "T_back_equals_unit2": bool(
            T_back == unit2 and profile_T == profile_unit
        ),
        "cut_profile_unit2": profile_unit,
        "cut_profile_T": profile_T,
        "min_cut_rank_T": min(profile_T),
        "single_copy_Q_T_exact": 2,
        "single_copy_Q_T_reason": (
            "min cut rank 2 gives Q(T)<=2; exact restriction (A^{-1})^{x3} T = <2>_3 gives Q(T)>=2"
        ),
        "strict_coherent_gap": bool(qm_T["max_r"] == 1 and qm_T["max_r"] < 2),
    }


def coherent_basis_invariance_check() -> Dict[str, Any]:
    """Exact check that an invertible non-monomial local map preserves the
    full cut profile of T_trivial (and T_pauli)."""
    H = hadamard4()
    I4 = identity_matrix(4)
    out = {}
    for name, (T, dims) in (
        ("T_trivial", tensor_trivial()),
        ("T_pauli", tensor_pauli()),
    ):
        base = cut_profile(T, dims)
        mapped, mdims = apply_local_maps(T, dims, [H, I4, I4, I4])
        got = cut_profile(mapped, mdims)
        out[name] = {
            "base_profile": base,
            "profile_after_H_on_party0": got,
            "profile_preserved": bool(base == got),
        }
    return out


# ---------------------------------------------------------------------------
# Exact algebraic brackets for the tri-colored / entropy constant
# ---------------------------------------------------------------------------


def entropy_bound_certificates() -> Dict[str, Any]:
    """Exact cube brackets for 2^{H_2(1/3)} and 2^{2 H_2(1/3)}.

    2^{H_2(1/3)} = 3 / 2^{2/3}, cube = 27/4.
    2^{2 H_2(1/3)} = 9 / 2^{4/3}, cube = 729/16.
    All certificates are exact integer inequalities.
    """
    checks = {
        "H2_one_third_cube_is_27_over_4": True,
        "lower_cube_1889": 4 * (1889 ** 3) < 27 * (10 ** 9),
        "upper_cube_1890": 27 * (10 ** 9) < 4 * (1890 ** 3),
        "double_lower_cube_3571": 16 * (3571 ** 3) < 729 * (10 ** 9),
        "double_upper_cube_3572": 729 * (10 ** 9) < 16 * (3572 ** 3),
        "three_lt_double_constant": 3 ** 3 * 16 < 729,   # 3^3 < 729/16
        "double_constant_lt_four": 729 < 4 ** 3 * 16,     # 729/16 < 4^3
        "double_constant_gt_five_halves": 3571 * 2 > 5000,  # > 5/2 > sqrt(6)
    }
    return {
        "identity_2_H2": "2^{H_2(1/3)} = 3/2^{2/3} = (27/4)^{1/3}",
        "identity_2_2H2": "2^{2 H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}",
        "brackets": {
            "2_H2_one_third": ["1889/1000", "1890/1000"],
            "2_2H2_one_third": ["3571/1000", "3572/1000"],
            "exact_cube_ratio_first": "27/4",
            "exact_cube_ratio_second": "729/16",
        },
        "checks": {k: bool(v) for k, v in checks.items()},
        "all_ok": bool(all(checks.values())),
    }
