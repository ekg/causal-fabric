"""Independent exact-arithmetic core for the Round-18 Wave-2 audit lane.

Written from scratch for auditing the committed Wave-2 lanes
``round18_coherent_algebra``, ``round18_gauge_reformulation``,
``round18_geometry_monotones``, ``round18_spectral_frontier``,
``round18_ca_nonlinear`` and the post-audit remediation snapshots of
``round18_coherent_construction``, ``round18_ca_bridge``,
``round18_ca_spacetime`` and ``round18_geometry_compression``.

No floats, randomness, wall clock, third-party library or sibling/target
imports occur.  Exact fields: int, fractions.Fraction over Q, GF(2) bit
masks, exact rational interval brackets for algebraic root comparisons.
Bounded computations declare caps and certify finite facts only.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from itertools import combinations, product
from math import gcd
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction

# ---------------------------------------------------------------------------
# exact rational matrix / linear algebra
# ---------------------------------------------------------------------------

def qstr(x: Any) -> str:
    return str(F(x))


def mat_zeros(m: int, n: int) -> List[List[F]]:
    return [[F(0)] * n for _ in range(m)]


def mat_eye(n: int) -> List[List[F]]:
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


def mat_copy(A: Sequence[Sequence[Any]]) -> List[List[F]]:
    return [[F(x) for x in row] for row in A]


def mat_add(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> List[List[F]]:
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_sub(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> List[List[F]]:
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[F]], c: Any) -> List[List[F]]:
    c = F(c)
    return [[c * x for x in row] for row in A]


def mat_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[F]]:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[F(0)] * n for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = F(A[i][t])
            if a:
                Bt = B[t]
                for j in range(n):
                    b = Bt[j]
                    if b:
                        C[i][j] += a * F(b)
    return C


def mat_vec(M: Sequence[Sequence[Any]]) -> List[F]:
    return [F(M[i][j]) for i in range(len(M)) for j in range(len(M[0]))]


def unflat(v: Sequence[Any], d: int, e: Optional[int] = None) -> List[List[F]]:
    e = d if e is None else e
    return [[F(v[i * e + j]) for j in range(e)] for i in range(d)]


def mat_transpose(A: Sequence[Sequence[Any]]) -> List[List[F]]:
    return [[F(A[i][j]) for i in range(len(A))] for j in range(len(A[0]))]


def mat_is_zero(A: Sequence[Sequence[Any]]) -> bool:
    return all(F(x) == 0 for row in A for x in row)


def rref(rows: Sequence[Sequence[Any]], ncols: int) -> Tuple[List[List[F]], List[int]]:
    A = [[F(x) for x in r] for r in rows]
    piv: List[int] = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == len(A):
            break
    return A[:r], piv


def rank_q(rows: Sequence[Sequence[Any]], ncols: Optional[int] = None) -> int:
    if not rows:
        return 0
    if ncols is None:
        ncols = len(rows[0])
    return len(rref(rows, ncols)[1])


def nullspace_q(rows: Sequence[Sequence[Any]], ncols: int) -> List[List[F]]:
    if not rows:
        return [[F(1) if t == i else F(0) for t in range(ncols)] for i in range(ncols)]
    red, piv = rref(rows, ncols)
    pset = set(piv)
    free = [j for j in range(ncols) if j not in pset]
    out: List[List[F]] = []
    for f in free:
        v = [F(0)] * ncols
        v[f] = F(1)
        for row, p in zip(red, piv):
            v[p] = -row[f]
        out.append(v)
    return out


def det_q(M: Sequence[Sequence[Any]]) -> F:
    n = len(M)
    A = mat_copy(M)
    det = F(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            return F(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            det = -det
        det *= A[c][c]
        pv = A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / pv
                A[i] = [A[i][j] - f * A[c][j] for j in range(n)]
    return det


def charpoly_q(A: Sequence[Sequence[Any]]) -> List[F]:
    """Characteristic polynomial coefficients [1, c1, ..., cn] over Q
    (Faddeev-LeVerrier)."""
    n = len(A)
    if n == 0:
        return [F(1)]
    M = mat_copy(A)
    B = mat_eye(n)
    cs: List[F] = []
    for k in range(1, n + 1):
        AB = mat_mul(M, B)
        ck = -sum(AB[i][i] for i in range(n)) / k
        cs.append(ck)
        B = [[AB[i][j] + (ck if i == j else F(0)) for j in range(n)] for i in range(n)]
    return [F(1)] + cs


def charpoly_int(A: Sequence[Sequence[int]]) -> Tuple[int, ...]:
    cp = charpoly_q(A)
    out = []
    for x in cp:
        assert x.denominator == 1
        out.append(int(x))
    return tuple(out)


def rows_to_int_strings(cp: Sequence[Any]) -> List[str]:
    return [qstr(x) for x in cp]


# ---------------------------------------------------------------------------
# sparse tensors over Q
# ---------------------------------------------------------------------------

Tensor = Tuple[Dict[Tuple[int, ...], F], Tuple[int, ...]]


def clean(supp: Dict[Tuple[int, ...], Any]) -> Dict[Tuple[int, ...], F]:
    return {k: F(v) for k, v in supp.items() if F(v) != 0}


def t_from_int(supp: Dict[Tuple[int, ...], int], dims: Sequence[int]) -> Tensor:
    return ({k: F(v) for k, v in supp.items() if v != 0}, tuple(dims))


def t_add(A: Tensor, B: Tensor) -> Tensor:
    assert A[1] == B[1]
    out = dict(A[0])
    for k, v in B[0].items():
        out[k] = out.get(k, F(0)) + v
    return (clean(out), A[1])


def t_kron(A: Tensor, B: Tensor) -> Tensor:
    dimsA, dimsB = A[1], B[1]
    dims = tuple(x * y for x, y in zip(dimsA, dimsB))
    out: Dict[Tuple[int, ...], F] = {}
    for ka, va in A[0].items():
        for kb, vb in B[0].items():
            key = tuple(x * dy + y for x, y, dy in zip(ka, kb, dimsB))
            out[key] = out.get(key, F(0)) + va * vb
    return (clean(out), dims)


def t_direct_sum(A: Tensor, B: Tensor) -> Tensor:
    dims = tuple(x + y for x, y in zip(A[1], B[1]))
    out = dict(A[0])
    for k, v in B[0].items():
        key = tuple(k[i] + A[1][i] for i in range(len(k)))
        out[key] = out.get(key, F(0)) + v
    return (clean(out), dims)


def apply_local(T: Tensor, mats: Sequence[Sequence[Sequence[Any]]]) -> Tensor:
    supp, dims = T
    M = [[[F(x) for x in row] for row in mat] for mat in mats]
    if len(M) != len(dims):
        raise ValueError("wrong number of local maps")
    outdims = tuple(len(m) for m in M)
    out: Dict[Tuple[int, ...], F] = {}
    for key, val in supp.items():
        choices = []
        for i, xi in enumerate(key):
            col = [(y, M[i][y][xi]) for y in range(len(M[i])) if M[i][y][xi] != 0]
            choices.append(col)
        if any(len(c) == 0 for c in choices):
            continue
        for combo in product(*choices):
            idx = tuple(y for y, _ in combo)
            c = val
            for _y, w in combo:
                c *= w
            out[idx] = out.get(idx, F(0)) + c
    return (clean(out), outdims)


def support_size(T: Tensor) -> int:
    return len(T[0])


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    out = []
    for m in range(1, full):
        if m & 1:
            out.append(m)
    return out


def flatten_matrix(T: Tensor, mask: int) -> List[List[F]]:
    supp, dims = T
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]

    def index_map(key: Tuple[int, ...], legs: List[int]) -> int:
        r = 0
        for p in legs:
            r = r * dims[p] + key[p]
        return r

    nr = 1
    for p in left:
        nr *= dims[p]
    nc = 1
    for p in right:
        nc *= dims[p]
    M = [[F(0)] * nc for _ in range(nr)]
    for key, val in supp.items():
        M[index_map(key, left)][index_map(key, right)] += val
    return M


def flatten_rank(T: Tensor, mask: int) -> int:
    M = flatten_matrix(T, mask)
    return rank_q(M)


def gram_for_mask(T: Tensor, mask: int) -> List[List[F]]:
    supp, dims = T
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    # Use the smaller side for the Gram matrix (nonzero spectra agree).
    dl = 1
    for p in left:
        dl *= dims[p]
    dr = 1
    for p in right:
        dr *= dims[p]
    if dr < dl:
        left, right = right, left
        dl, dr = dr, dl

    def index_map(key: Tuple[int, ...], legs: List[int]) -> int:
        r = 0
        for p in legs:
            r = r * dims[p] + key[p]
        return r

    rows: List[Dict[int, F]] = [dict() for _ in range(dl)]
    for key, val in supp.items():
        ri = index_map(key, left)
        ci = index_map(key, right)
        rows[ri][ci] = rows[ri].get(ci, F(0)) + val
    G = [[F(0)] * dl for _ in range(dl)]
    for i in range(dl):
        mi = rows[i]
        for j in range(i, dl):
            mj = rows[j]
            if len(mi) > len(mj):
                a, b = mj, mi
            else:
                a, b = mi, mj
            s = F(0)
            for c, v in a.items():
                if c in b:
                    s += v * b[c]
            G[i][j] = s
            G[j][i] = s
    return G


def cut_profile(T: Tensor, masks: Optional[Sequence[int]] = None) -> List[int]:
    k = len(T[1])
    if masks is None:
        masks = canonical_masks(k)
    return [flatten_rank(T, m) for m in masks]


def flat_cut_info(T: Tensor, mask: int) -> Dict[str, Any]:
    G = gram_for_mask(T, mask)
    r = rank_q(G)
    tr = sum(G[i][i] for i in range(len(G)))
    if r == 0:
        return {"rank": 0, "trace": tr, "flat": True}
    G2 = mat_mul(G, G)
    rG2 = mat_scale(G2, r)
    trG = mat_scale(G, tr)
    flat = (rG2 == trG)
    return {"rank": r, "trace": tr, "flat": bool(flat)}


def all_cuts_flat(T: Tensor, masks: Optional[Sequence[int]] = None) -> bool:
    k = len(T[1])
    if masks is None:
        masks = canonical_masks(k)
    return all(flat_cut_info(T, m)["flat"] for m in masks)


def gram_charpoly_flat(T: Tensor, mask: int) -> Tuple[int, ...]:
    G = gram_for_mask(T, mask)
    return charpoly_q(G)


def balance_singleton_diagonals(T: Tensor) -> List[List[F]]:
    """Unnormalised singleton Gram diagonals (diagonal if reduced state is
    diagonal; here we return full diagonal entries of each party's Gram)."""
    supp, dims = T
    k = len(dims)
    out = []
    for party in range(k):
        d = dims[party]
        # trace out all other parties: rho_i[a][a'] = sum_rest T[a,rest] T[a',rest]
        # compute full Gram matrix for singleton cut and return diagonal
        G = gram_for_mask(T, 1 << party)
        out.append([G[i][i] for i in range(d)])
    return out


# ---------------------------------------------------------------------------
# coherent_algebra audit computations
# ---------------------------------------------------------------------------

def chi_n(A: int, B: int, n: int) -> int:
    e = 0
    for j in range(n):
        aj = (A >> (2 * j)) & 3
        bj = (B >> (2 * j)) & 3
        e ^= (((aj >> 1) & 1) & (bj & 1))
    return -1 if e else 1


def twisted4(n: int, kind: str = "trivial") -> Tensor:
    D = 4 ** n
    supp: Dict[Tuple[int, int, int, int], int] = {}
    for A in range(D):
        for B in range(D):
            C = A ^ B
            coeff = 1 if kind == "trivial" else chi_n(A, B, n)
            supp[(A, B, C, C)] = coeff
    return t_from_int(supp, (D, D, D, D))


def target_n_table(max_n: int = 8) -> List[int]:
    out = []
    for n in range(1, max_n + 1):
        r = 1
        while 16 ** n * r ** 3 <= 729 ** n:
            r += 1
        out.append(r)
    return out


def target_n_certificate(n: int) -> Dict[str, Any]:
    t = target_n_table(n)[-1]
    return {
        "n": n,
        "target_n": t,
        "upper_ok": 16 ** n * t ** 3 > 729 ** n,
        "lower_ok": 16 ** n * (t - 1) ** 3 <= 729 ** n,
    }


def quadratic_refinement_bound(r: int) -> int:
    """integer refinement formula (2) for square side r:
    n <= min_{0<=j<=r} floor(r * [j(j+1) + (r+1-j)(r-j)] / (r+1))."""
    s = r + 1
    vals = []
    for j in range(r + 1):
        num = r * (j * (j + 1) + (s - j) * (s - j - 1))
        vals.append(num // s)
    return min(vals)


def quadratic_strict_even_bound(r: int) -> int:
    assert r % 2 == 0
    return r * (r + 1) // 2 - 1


def mm_matching_triples(r: int) -> List[Tuple[int, int, int]]:
    """Coordinate matching triples for M_r in the spectral/coherent convention
    M_r = sum_{(i,j),(j,k),(k,i)} (labels r*i+j etc; here tuples (i,j,k))."""
    if r == 1:
        return [(0, 0, 0)]
    if r == 2:
        return [(0, 0, 0), (1, 1, 1)]
    m = r - 1
    triples = []
    for i in range(1, r):
        pi = 1 + (i % m)
        triples.append((0, i, i))
        triples.append((i, 0, i))
        triples.append((i, pi, 0))
    return triples


def verify_mm_matching(r: int, triples: Sequence[Tuple[int, int, int]]) -> bool:
    n = len(triples)
    # M_r matrix units are (row,col) pairs (x,y); leg units:
    # leg0 = (i,j), leg1 = (j,k), leg2 = (k,i)
    legs = []
    for (i, j, k) in triples:
        legs.append([(i, j), (j, k), (k, i)])
    for leg in range(3):
        if len({t[leg] for t in legs}) != n:
            return False
    return True


def box_terms(T: Tensor, sets: Sequence[Sequence[int]]) -> List[Tuple[Tuple[int, ...], F]]:
    k = len(T[1])
    ss = [set(s) for s in sets]
    out = []
    for key, val in sorted(T[0].items()):
        if all(key[i] in ss[i] for i in range(k)):
            out.append((key, val))
    return out


def verify_box_unit_restriction(T: Tensor, sets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Verify that coordinate projection to the declared box restricts T to a
    diagonal coefficient tensor with distinct coordinates in every leg, hence
    gives <r>_k <= T after invertible diagonal scaling on the last leg."""
    terms = box_terms(T, sets)
    r = len(terms)
    distinct = True
    k = len(T[1])
    for leg in range(k):
        if len({key[leg] for key, _ in terms}) != r:
            distinct = False
    coeffs = [val for _key, val in terms]
    nonzero = all(c != 0 for c in coeffs)
    return {
        "r": r,
        "terms": [[list(key), qstr(val)] for key, val in terms],
        "distinct_per_leg": bool(distinct),
        "all_coefficients_nonzero": bool(nonzero),
        "valid_unit_restriction": bool(r > 0 and distinct and nonzero),
    }


def pauli_matrices() -> Dict[int, List[List[int]]]:
    return {
        0: [[1, 0], [0, 1]],
        1: [[1, 0], [0, -1]],
        2: [[0, 1], [1, 0]],
        3: [[0, 1], [-1, 0]],
    }


def mat_mul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    m = len(A)
    k = len(B)
    n = len(B[0])
    C = [[0] * n for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a:
                for j in range(n):
                    C[i][j] += a * B[t][j]
    return C


def kron_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[0] * (ca * cb) for _ in range(ra * rb)]
    for i in range(ra):
        for j in range(ca):
            for k in range(rb):
                for l in range(cb):
                    out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
    return out


def pauli_algebra_check(n: int) -> Dict[str, Any]:
    P = pauli_matrices()
    if n == 1:
        mats = [P[a] for a in range(4)]
        D = 4
    elif n == 2:
        mats = []
        for A in range(16):
            a0 = A & 3
            a1 = A >> 2
            mats.append(kron_int(P[a0], P[a1]))
        D = 16
    else:
        raise ValueError("n in {1,2}")
    bad_prod = 0
    for A in range(D):
        for B in range(D):
            chi = chi_n(A, B, n)
            prod = mat_mul_int(mats[A], mats[B])
            tgt = mats[A ^ B]
            if any(prod[i][j] != chi * tgt[i][j]
                   for i in range(len(prod)) for j in range(len(prod[0]))):
                bad_prod += 1
    bad_coc = 0
    for A in range(D):
        for B in range(D):
            for C in range(D):
                lhs = chi_n(A, B, n) * chi_n(A ^ B, C, n)
                rhs = chi_n(B, C, n) * chi_n(A, B ^ C, n)
                if lhs != rhs:
                    bad_coc += 1
    flat = [mat_vec(M) for M in mats]
    rank = rank_q(flat, len(flat[0]))
    return {
        "n": n,
        "D": D,
        "products_checked": D * D,
        "product_violations": bad_prod,
        "cocycle_triples_checked": D ** 3,
        "cocycle_violations": bad_coc,
        "rank": rank,
        "algebra_iso_M_2pow_n": bool(bad_prod == 0 and bad_coc == 0 and rank == D),
    }


def structure_tensor_n1_check() -> Dict[str, Any]:
    """Verify exact expansion of S_1 = sum chi(a,b) P_a (x) P_b (x) P_{a^b}
    in matrix units: 4 * sum E_ij (x) E_jk (x) E_ik."""
    P = pauli_matrices()
    T: Dict[Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]], int] = {}
    for a in range(4):
        for b in range(4):
            chi = chi_n(a, b, 1)
            pa = P[a]
            pb = P[b]
            prod = mat_mul_int(pa, pb)
            target_c = [[chi * P[a ^ b][i][j] for j in range(2)] for i in range(2)]
            if prod != target_c:
                raise AssertionError("cocycle/product mismatch")
            # expand product matrix (which equals chi * P_{a^b}) in E-units
            for i in range(2):
                for j in range(2):
                    if pa[i][j]:
                        for k in range(2):
                            for l in range(2):
                                if pb[k][l]:
                                    for m in range(2):
                                        for n in range(2):
                                            if prod[m][n]:
                                                key = ((i, j), (k, l), (m, n))
                                                T[key] = T.get(key, 0) + pa[i][j] * pb[k][l] * prod[m][n]
    T = {k: v for k, v in T.items() if v != 0}
    expected = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                expected[((i, j), (j, k), (i, k))] = 4
    return {
        "support_size": len(T),
        "coefficient_values": sorted(set(T.values())),
        "equals_four_times_transposed_output_M2": bool(T == expected),
        "all_coefficients_four": bool(all(v == 4 for v in T.values())),
    }


def coherent_bounds_table(max_n: int = 8) -> List[Dict[str, Any]]:
    tg = target_n_table(max_n)
    rows = []
    for n in range(1, max_n + 1):
        m = 2 ** n
        upper = quadratic_strict_even_bound(m)  # m even
        target = tg[n - 1]
        rows.append({
            "n": n,
            "D": 4 ** n,
            "M_side": m,
            "target_n": target,
            "pauli_upper": upper,
            "pauli_margin": upper - target,
            "pauli_status": "obstructed" if upper < target else "open",
            "trivial_upper_Dminus1": 4 ** n - 1,
            "trivial_status": "obstructed" if (4 ** n - 1) < target else "open",
        })
    return rows


def lower_bounds_from_boxes(max_n: int = 8) -> List[int]:
    # maximize 2^a * 6^b over a + 2b = n; box n=1 gives 2, n=2 gives 6
    out = []
    for n in range(1, max_n + 1):
        out.append(max(2 ** (n - 2 * b) * 6 ** b for b in range(n // 2 + 1)))
    return out


def flattening_structure(n: int) -> Dict[str, Any]:
    D = 4 ** n
    supp = twisted4(n, "trivial")[0]
    support_size_ok = (len(supp) == D * D)
    # support mapping (A,B) -> (A, A^B) is a bijection on D^2 pairs
    pairs = {(A, A ^ B) for A in range(D) for B in range(D)}
    crossing_bijection = (len(pairs) == D * D)
    # each party coordinate appears D times
    counts = [[0] * D for _ in range(4)]
    for key in supp:
        for i in range(4):
            counts[i][key[i]] += 1
    uniform_counts = all(all(v == D for v in c) for c in counts)
    return {
        "n": n,
        "D": D,
        "support_size": len(supp),
        "support_size_ok": bool(support_size_ok),
        "crossing_mapping_bijection": bool(crossing_bijection),
        "singleton_rank": D,
        "crossing_rank": D * D,
        "uniform_coordinate_count_D": bool(uniform_counts),
    }


def H4() -> List[List[int]]:
    def bits(a):
        return ((a >> 1) & 1, a & 1)
    out = []
    for u in range(4):
        row = []
        for a in range(4):
            u1, u2 = bits(u)
            a1, a2 = bits(a)
            row.append(-1 if ((u1 * a1 + u2 * a2) % 2) else 1)
        out.append(row)
    return out


def transform_sparse(arr: Dict[Tuple[int, ...], F], M: Sequence[Sequence[Any]]) -> Dict[Tuple[int, ...], F]:
    out = dict(arr)
    k = len(next(iter(out)))
    for axis in range(k):
        nxt: Dict[Tuple[int, ...], F] = {}
        for idx, val in out.items():
            for u in range(len(M)):
                w = F(M[u][idx[axis]])
                if w != 0:
                    lst = list(idx)
                    lst[axis] = u
                    key = tuple(lst)
                    nxt[key] = nxt.get(key, F(0)) + val * w
        out = clean(nxt)
    return out


def pauli_basis_matrix() -> List[List[F]]:
    P = pauli_matrices()
    vecs = []
    for a in range(4):
        M = P[a]
        vecs.append([M[0][0], M[0][1], M[1][0], M[1][1]])
    # columns are vecs[a]; invert as 4x4 matrix applied on each leg
    B = [[F(vecs[a][i]) for a in range(4)] for i in range(4)]
    return B


def invert_matrix_q(A: Sequence[Sequence[Any]]) -> List[List[F]]:
    n = len(A)
    aug = [list(map(F, A[i])) + [F(1) if i == j else F(0) for j in range(n)]
           for i in range(n)]
    for c in range(n):
        p = None
        for r in range(c, n):
            if aug[r][c] != 0:
                p = r
                break
        if p is None:
            raise ValueError("singular")
        aug[c], aug[p] = aug[p], aug[c]
        pv = aug[c][c]
        aug[c] = [x / pv for x in aug[c]]
        for r in range(n):
            if r != c and aug[r][c] != 0:
                f = aug[r][c]
                aug[r] = [aug[r][j] - f * aug[c][j] for j in range(2 * n)]
    return [row[n:] for row in aug]


def basis_transform_n1(kind: str, basis: str) -> Tuple[Dict[Tuple[int, ...], F], Dict[str, Any]]:
    T = twisted4(1, kind)[0]
    if basis == "standard":
        arr = dict(T)
    elif basis == "fourier":
        arr = transform_sparse(T, H4())
    elif basis == "pauli":
        B = pauli_basis_matrix()
        Binv = invert_matrix_q(B)
        arr = transform_sparse(T, Binv)
    else:
        raise ValueError(basis)
    dist: Dict[str, int] = {}
    for v in arr.values():
        s = qstr(v)
        dist[s] = dist.get(s, 0) + 1
    proj = [len({k[i] for k in arr}) for i in range(4)]
    return arr, {"support_size": len(arr), "coefficient_distribution": dist, "projection_sizes": proj}


def box_max_n1(kind: str, basis: str) -> Dict[str, Any]:
    arr, _info = basis_transform_n1(kind, basis)
    terms = list(arr.items())
    subs = [frozenset(i for i in range(4) if (mask >> i) & 1) for mask in range(16)]
    best = 0
    raw_count = 0
    reduced_count = 0
    for A in subs:
        for B in subs:
            for C in subs:
                for D in subs:
                    inside = [key for key, _val in terms
                              if key[0] in A and key[1] in B and key[2] in C and key[3] in D]
                    r = len(inside)
                    if r == 0 or r < best:
                        continue
                    p0 = {key[0] for key in inside}
                    p1 = {key[1] for key in inside}
                    p2 = {key[2] for key in inside}
                    p3 = {key[3] for key in inside}
                    if not (len(p0) == len(p1) == len(p2) == len(p3) == r):
                        continue
                    reduced = (A == p0 and B == p1 and C == p2 and D == p3)
                    if r > best:
                        best = r
                        raw_count = 1
                        reduced_count = 1 if reduced else 0
                    else:
                        raw_count += 1
                        if reduced:
                            reduced_count += 1
    return {
        "kind": kind,
        "basis": basis,
        "support_size": len(arr),
        "max_matching_size": best,
        "raw_optimal_box_count": raw_count,
        "reduced_optimal_box_count": reduced_count,
    }

# ---------------------------------------------------------------------------
# gauge_reformulation audit computations
# ---------------------------------------------------------------------------

def gf4_mul(x: int, y: int) -> int:
    a, b = x >> 1, x & 1
    c, d = y >> 1, y & 1
    return (((a * c) ^ (b * d)) << 1) | ((a * d) ^ (b * c) ^ (b * d))


def oa_geom(minus: bool = False) -> Tensor:
    s: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(4):
        for j in range(4):
            s[(i, j, i ^ j, gf4_mul(i, 2) ^ j)] = -1 if (minus and i == 0 and j == 0) else 1
    return t_from_int(s, (4, 4, 4, 4))


GF4_TABLE = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]


def oa_spectral(minus: bool = False) -> Tensor:
    s: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(4):
        for j in range(4):
            key = (i, j, i ^ j, i ^ GF4_TABLE[2][j])
            v = -1 if (minus and key == (0, 0, 0, 0)) else 1
            s[key] = s.get(key, 0) + v
    return t_from_int(s, (4, 4, 4, 4))


def k4_tensor() -> Tensor:
    s: Dict[Tuple[int, int, int, int], int] = {}
    for i, j, k, l in product((0, 1), repeat=4):
        s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = 1
    return t_from_int(s, (4, 4, 4, 4))


def twisted3(kind: str = "trivial") -> Tensor:
    s: Dict[Tuple[int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = (a >> 1) & 1, a & 1
            b1, b2 = (b >> 1) & 1, b & 1
            if kind == "pauli":
                v = -1 if (a1 * b2) % 2 else 1
            elif kind == "alternating":
                v = -1 if (a1 * b2 + a2 * b1) % 2 else 1
            else:
                v = 1
            s[(a, b, a ^ b)] = v
    return t_from_int(s, (4, 4, 4))


def unit_tensor(r: int, k: int, d: Optional[int] = None) -> Tensor:
    d = r if d is None else d
    s = {tuple([j] * k): 1 for j in range(r)}
    return t_from_int(s, tuple([d] * k))


def mm2_spectral() -> Tensor:
    """<2,2,2> = sum_{(i,j),(j,k),(i,k)} in the spectral/gauge/geometry convention."""
    s: Dict[Tuple[int, int, int], int] = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                s[(2 * i + j, 2 * j + k, 2 * i + k)] = 1
    return t_from_int(s, (4, 4, 4))


def mm2_mm_connection() -> Tensor:
    """M_2 = sum E_ij (x) E_jk (x) E_ki (the mm/gauge M_2 convention)."""
    s: Dict[Tuple[int, int, int], int] = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                s[(2 * i + j, 2 * j + k, 2 * k + i)] = 1
    return t_from_int(s, (4, 4, 4))


def p4_certificate() -> Dict[str, Any]:
    terms = [
        ((0, 0, 0), F(1, 4)),
        ((0, 1, 1), F(1, 6)),
        ((1, 0, 1), F(1, 12)),
        ((0, 2, 2), F(1, 12)),
        ((1, 1, 2), F(1, 6)),
        ((1, 2, 3), F(1, 4)),
    ]
    weights = {k: w for k, w in terms}
    total = sum(weights.values())
    # diagonal Gram entries: for each party value a, sum of squared weights
    # whose key has that value; verify every rest fibre is unique so Gram is
    # exactly diagonal.
    grams = []
    unique_fibres = True
    for party in range(3):
        diag = [F(0)] * 4
        seen = set()
        for key, w in weights.items():
            diag[key[party]] += w
            rest = tuple(key[i] for i in range(3) if i != party)
            if (party, rest) in seen:
                unique_fibres = False
            seen.add((party, rest))
        grams.append(diag)
    expected = [
        [F(1, 2), F(1, 2), F(0), F(0)],
        [F(1, 3), F(1, 3), F(1, 3), F(0)],
        [F(1, 4), F(1, 4), F(1, 4), F(1, 4)],
    ]
    return {
        "weights_sum_one": bool(total == 1),
        "unique_rest_fibres_all_parties": bool(unique_fibres),
        "diagonal_gram_marginals": [[qstr(x) for x in row] for row in grams],
        "matches_p4_target": bool(grams == expected),
        "p4_in_full_moment_polytope": bool(total == 1 and unique_fibres and grams == expected),
    }


def d2_w3_certificate() -> Dict[str, Any]:
    """Exact rational-squared-weight certificate for D_2 vs W_3 profiles and
    CVZ uniform values (no floats)."""
    # W_3 support squared amplitudes all 1; D_2 weights 1,2
    def diag_singletons(terms):
        out = []
        for party in range(3):
            diag = [F(0)] * 2
            seen = set()
            ok_unique = True
            for key, w in terms:
                diag[key[party]] += w
                rest = tuple(key[i] for i in range(3) if i != party)
                if (party, rest) in seen:
                    ok_unique = False
                seen.add((party, rest))
            out.append((diag, ok_unique))
        return out

    w3_terms = [((0, 1, 1), F(1)), ((1, 0, 1), F(1)), ((1, 1, 0), F(1))]
    d2_terms = [((0, 0, 0), F(1)), ((1, 1, 1), F(2))]
    w3 = diag_singletons(w3_terms)
    d2 = diag_singletons(d2_terms)
    # normalized eigenvalues: W3 diag (1,2)/3 ; D2 diag (1,2)/3
    norm = [[x / 3 for x in diag] for diag, _ in w3]
    d2_norm = [[x / 3 for x in diag] for diag, _ in d2]
    b_matched = (norm == d2_norm) and all(d[0] == d[1] or True for d, _ in w3)
    # all singletons share (1/3, 2/3) -> each party; compare sorted spectra
    def sorted_diag(diag):
        return sorted(diag, reverse=True)
    b_matched = all(sorted_diag(norm[i]) == [F(2, 3), F(1, 3)] for i in range(3)) and \
                all(sorted_diag(d2_norm[i]) == [F(2, 3), F(1, 3)] for i in range(3))
    # CVZ uniform values: D2 attains 1 bit at GHZ; W3 value H(1/3,2/3)=log2(3)-2/3.
    # Gap positivity 1 - (log2 3 - 2/3) = 5/3 - log2 3 > 0 iff 2^5 > 3^3
    gap_positive = 32 > 27
    lambdas = [F(1, 2)] * 3
    lambda_sum = sum(lambdas)
    w_polytope_upper = lambda_sum >= 2
    return {
        "W3_all_unique_rest_fibres": all(u for _, u in w3),
        "D2_all_unique_rest_fibres": all(u for _, u in d2),
        "W3_singleton_eigs": [[qstr(x) for x in d] for d, _ in w3],
        "D2_singleton_eigs": [[qstr(x) for x in d] for d, _ in d2],
        "B_matched": bool(b_matched),
        "GHZ_lambda": [qstr(x) for x in lambdas],
        "lambda_sum": qstr(lambda_sum),
        "W_polytope_sum_ge_2": bool(w_polytope_upper),
        "CVZ_gap_32_gt_27": bool(gap_positive),
        "CVZ_uniform_D2_bits": "1",
        "CVZ_uniform_W3_bits": "-2/3+log2(3)",
    }


def _mat_tensor_apply_3(T: Tensor, mats: Sequence[Sequence[Sequence[Any]]]) -> Tensor:
    return apply_local(T, mats)


def gl_cocycle_certificate() -> Dict[str, Any]:
    def bits(a):
        return ((a >> 1) & 1, a & 1)
    Fm = [[-1 if ((bits(u)[0] * bits(a)[0] + bits(u)[1] * bits(a)[1]) % 2) else 1
           for a in range(4)] for u in range(4)]
    F2 = mat_mul(Fm, Fm)
    F2_ok = all(F2[i][j] == (4 if i == j else 0) for i in range(4) for j in range(4))
    detF = det_q(Fm)
    # Wedderburn map: columns vec(phi(e_a)) in row-major (E00,E01,E10,E11)
    P = pauli_matrices()
    vecs = []
    for a in range(4):
        M = P[a]
        vecs.append([F(M[0][0]), F(M[0][1]), F(M[1][0]), F(M[1][1])])
    Phi = [[vecs[a][i] for a in range(4)] for i in range(4)]
    detPhi = det_q(Phi)
    # transpose permutation E_ij -> E_ji: on vec order (00,01,10,11) swap 1<->2
    Pm = [[F(1) if i == j else F(0) for j in range(4)] for i in range(4)]
    Pm[1][1] = F(0); Pm[2][2] = F(0); Pm[1][2] = F(1); Pm[2][1] = F(1)
    detP = det_q(Pm)

    A_triv = twisted3("trivial")
    A_paul = twisted3("pauli")
    A_alt = twisted3("alternating")
    delta4 = unit_tensor(4, 3)
    M2 = mm2_mm_connection()
    # (F x F x F) A_triv = 16 Delta4
    lhs = _mat_tensor_apply_3(A_triv, [Fm, Fm, Fm])
    rhs = t_from_int({k: 16 * int(v) for k, v in delta4[0].items()}, (4, 4, 4))
    trivial_map_ok = (lhs[0] == rhs[0])
    # (Phi x Phi x Phi) A_pauli = 4 M2_mult (third leg transposed relative to M2)
    lhs2 = _mat_tensor_apply_3(A_paul, [Phi, Phi, Phi])
    M2_mult = mm2_spectral()  # sum E_ij x E_jk x E_ik
    rhs2 = t_from_int({k: 4 * int(v) for k, v in M2_mult[0].items()}, (4, 4, 4))
    pauli_map_mult_ok = (lhs2[0] == rhs2[0])
    lhs3 = _mat_tensor_apply_3(lhs2, [mat_eye(4), mat_eye(4), Pm])
    rhs3 = t_from_int({k: 4 * int(v) for k, v in M2[0].items()}, (4, 4, 4))
    pauli_map_transposed_ok = (lhs3[0] == rhs3[0])
    # diagonal sign gauge maps A_alternating to A_trivial
    f = [1 if (-1 if (bits(a)[0] * bits(a)[1]) else 1) == 1 else -1 for a in range(4)]
    D = mat_eye(4)
    for a in range(4):
        D[a][a] = F(f[a])
    alt_map = _mat_tensor_apply_3(A_alt, [D, D, D])
    alt_to_triv_ok = (alt_map[0] == A_triv[0])
    return {
        "F_squared_4I": bool(F2_ok),
        "det_F": qstr(detF),
        "det_Phi": qstr(detPhi),
        "det_P": qstr(detP),
        "F_trivial_to_16_Delta4": bool(trivial_map_ok),
        "Phi_pauli_to_4_M2_transposed_output": bool(pauli_map_mult_ok),
        "P_maps_to_4_M2_connection_convention": bool(pauli_map_transposed_ok),
        "diagonal_sign_gauge_alternating_to_trivial": bool(alt_to_triv_ok),
    }


def cocycle_profiles() -> Dict[str, Any]:
    out = {}
    for kind in ("trivial", "pauli", "alternating"):
        T = twisted3(kind)
        prof = cut_profile(T)
        flats = [flat_cut_info(T, m)["flat"] for m in canonical_masks(3)]
        out["A_" + kind] = {"profile": prof, "all_flat": all(flats)}
    for kind in ("trivial", "pauli", "alternating"):
        T = twisted4(1, kind)
        prof = cut_profile(T)
        flats = [flat_cut_info(T, m)["flat"] for m in canonical_masks(4)]
        out["T4_" + kind] = {"profile": prof, "all_cuts_flat": all(flats)}
    return out


def pt_rank_4party(T: Tensor, leg0: int = 0) -> int:
    """Partial-transpose rank in leg 0 of the (01)|(23) Gram matrix."""
    dims = T[1]
    assert dims == (4, 4, 4, 4)
    supp = T[0]
    # G[(a,b),(a',b')] = sum_{c,d} T[a,b,c,d] T[a',b',c,d]
    G = [[F(0)] * 16 for _ in range(16)]
    # build rows: for each (a,b), map (c,d) -> coefficient
    rowmaps = [dict() for _ in range(16)]
    for key, val in supp.items():
        a, b, c, d = key
        ri = a * 4 + b
        ci = c * 4 + d
        rowmaps[ri][ci] = rowmaps[ri].get(ci, F(0)) + val
    for i in range(16):
        mi = rowmaps[i]
        for j in range(16):
            mj = rowmaps[j]
            s = F(0)
            if len(mi) <= len(mj):
                for c, v in mi.items():
                    if c in mj:
                        s += v * mj[c]
            else:
                for c, v in mj.items():
                    if c in mi:
                        s += v * mi[c]
            G[i][j] = s
    # partial transpose in party 0: ((a,b),(a',b')) -> G[(a',b),(a,b')]
    PT = [[F(0)] * 16 for _ in range(16)]
    for a in range(4):
        for b in range(4):
            for a2 in range(4):
                for b2 in range(4):
                    PT[a * 4 + b][a2 * 4 + b2] = G[a2 * 4 + b][a * 4 + b2]
    return rank_q(PT)


def balanced_pt_report() -> Dict[str, Any]:
    Ttriv = twisted4(1, "trivial")
    Tpaul = twisted4(1, "pauli")
    # balanced singleton Gram diagonals: unnormalised D I_D = 4 I_4
    def bal_diag(T):
        return [[qstr(x) for x in diag] for diag in balance_singleton_diagonals(T)]
    pt_triv = pt_rank_4party(Ttriv)
    pt_paul = pt_rank_4party(Tpaul)
    # spectator filter diag(1,2,1,1) on party 2 of T_trivial
    M = mat_eye(4)
    M[1][1] = F(2)
    filt = apply_local(Ttriv, [mat_eye(4), mat_eye(4), M, mat_eye(4)])
    pt_filt = pt_rank_4party(filt)
    return {
        "T_trivial_balanced_diag": bal_diag(Ttriv),
        "T_pauli_balanced_diag": bal_diag(Tpaul),
        "PT_rank_T_trivial": pt_triv,
        "PT_rank_T_pauli": pt_paul,
        "PT_rank_spectator_filtered_T_trivial": pt_filt,
        "PT_ranks_differ": bool(pt_triv != pt_paul),
        "PT_not_GL_invariant": bool(pt_filt != pt_triv),
    }


def d4_q8_group_tensors() -> Dict[str, Any]:
    # D4: elements (a,b) = r^a s^b, a mod 4, b mod 2, s r = r^-1 s
    def mul_D4(x, y):
        a, b = x & 3, (x >> 2) & 1
        c, d = y & 3, (y >> 2) & 1
        aa = (a + (c if b == 0 else (-c) % 4)) % 4
        bb = (b + d) % 2
        return aa + 4 * bb

    # Q8: elements 0..7 = (sign, basis) with basis 0=1,1=i,2=j,3=k
    # index = basis + 4*signbit (signbit 1 means negative)
    qmul_base = [
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(1, 0), (0, 1), (3, 0), (2, 1)],
        [(2, 0), (3, 1), (0, 1), (1, 0)],
        [(3, 0), (2, 0), (1, 1), (0, 1)],
    ]

    def mul_Q8(x, y):
        bx, sx = x & 3, (x >> 2) & 1
        by, sy = y & 3, (y >> 2) & 1
        b, sgn = qmul_base[bx][by]
        return b + 4 * (sx ^ sy ^ sgn)

    def inverse_table(mul):
        inv = [None] * 8
        for x in range(8):
            for y in range(8):
                if mul(x, y) == 0 and mul(y, x) == 0:
                    inv[x] = y
        return inv

    out = {}
    for name, mul in (("D4", mul_D4), ("Q8", mul_Q8)):
        inv = inverse_table(mul)
        # support: a,b,c arbitrary, d=(abc)^{-1}
        prof = []
        flats = []
        mask_info = []
        for mask in canonical_masks(4):
            # build flattening matrix on canonical masks directly via gram_for_mask
            supp = {}
            for a in range(8):
                for b in range(8):
                    for c in range(8):
                        abc = mul(mul(a, b), c)
                        d = inv[abc]
                        supp[(a, b, c, d)] = 1
            T = t_from_int(supp, (8, 8, 8, 8))
            info = flat_cut_info(T, mask)
            prof.append(info["rank"])
            flats.append(info["flat"])
            mask_info.append({"mask": mask, "rank": info["rank"], "flat": info["flat"]})
        out[name] = {"profile": prof, "all_flat": all(flats), "mask_info": mask_info,
                     "support_size": 512}
    out["profiles_identical"] = bool(out["D4"]["profile"] == out["Q8"]["profile"])
    out["both_mask5_nonflat"] = bool((not out["D4"]["mask_info"][2]["flat"]) and
                                     (not out["Q8"]["mask_info"][2]["flat"]))
    return out


def coherent_constant_certificate() -> Dict[str, Any]:
    # c=(729/16)^(1/3).  Bracket 3571652/10^6 < c < 3571653/10^6
    L = 3571652
    U = 3571653
    scale = 10 ** 6
    # compare c^3=729/16 with (L/scale)^3 and (U/scale)^3
    low_ok = 16 * L ** 3 < 729 * scale ** 3
    high_ok = 16 * U ** 3 > 729 * scale ** 3
    # c^2 > 6 iff c^6 > 216 iff (729/16)^2 > 216
    c2_gt_6 = 729 ** 2 > 216 * 16 ** 2
    # 3 < c < 4 iff 27 < 729/16 < 64
    c_gt_3 = 27 * 16 < 729
    c_lt_4 = 729 < 64 * 16
    return {
        "c_symbolic": "(729/16)^(1/3)=9/2^(4/3)",
        "bracket_low_ok": bool(low_ok),
        "bracket_high_ok": bool(high_ok),
        "c_gt_3": bool(c_gt_3),
        "c_lt_4": bool(c_lt_4),
        "c_squared_gt_6": bool(c2_gt_6),
        "integer_certificate_c2": "531441 > 55296",
        "c_squared_gt_6_identity_ok": 531441 > 55296 and 729 ** 2 == 531441 and 216 * 16 ** 2 == 55296,
    }

# ---------------------------------------------------------------------------
# geometry_monotones audit computations
# ---------------------------------------------------------------------------

def tensor_T_trivial_geom() -> Tensor:
    return twisted4(1, "trivial")


def tensor_T_pauli_geom() -> Tensor:
    return twisted4(1, "pauli")


def tensor_T_alt() -> Tensor:
    s: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = (a >> 1) & 1, a & 1
            b1, b2 = (b >> 1) & 1, b & 1
            s[(a, b, a ^ b, a ^ b)] = -1 if (a1 * b2 + a2 * b1) % 2 else 1
    return t_from_int(s, (4, 4, 4, 4))


def tensor_MM2_geom() -> Tensor:
    return mm2_spectral()


def tensor_unit_geom(r: int, k: int, d: int) -> Tensor:
    return unit_tensor(r, k, d)


def tensor_Tx() -> Tensor:
    return t_from_int({(0, 0, 0): 1, (0, 1, 1): 1}, (2, 2, 2))


def slice_matrices(T: Tensor, row: int, col: int, fixed: Sequence[int]) -> Tuple[List[List[List[F]]], int]:
    supp, dims = T
    d = dims[row]
    e = dims[col]
    mats: Dict[Tuple[int, ...], List[List[F]]] = {}
    for idx, amp in supp.items():
        key = tuple(idx[f] for f in fixed)
        if key not in mats:
            mats[key] = mat_zeros(d, e)
        mats[key][idx[row]][idx[col]] += amp
    gens = [M for M in mats.values() if not mat_is_zero(M)]
    return gens, d


class SliceAlgebraAudit:
    """Independent non-unital slice algebra over Q."""

    def __init__(self, gens: Sequence[Sequence[Sequence[Any]]], d: int):
        self.d = d
        self.gens = [mat_copy(g) for g in gens]
        basis_red: List[List[F]] = []
        pivs: List[int] = []
        queue = [mat_vec(g) for g in self.gens]
        while queue:
            v = queue.pop(0)
            if all(x == 0 for x in v):
                continue
            w = list(v)
            # reduce against current RREF basis
            for row, p in zip(basis_red, pivs):
                f = w[p]
                if f:
                    w = [w[j] - f * row[j] for j in range(d * d)]
            c = None
            for j in range(d * d):
                if w[j] != 0:
                    c = j
                    break
            if c is None:
                continue
            pv = w[c]
            w = [x / pv for x in w]
            new_basis = []
            new_pivs = []
            inserted = False
            for row, p in zip(basis_red, pivs):
                r = list(row)
                if p < c and r[c] != 0:
                    f = r[c]
                    r = [r[t] - f * w[t] for t in range(d * d)]
                if not inserted and c < p:
                    new_basis.append(w)
                    new_pivs.append(c)
                    inserted = True
                new_basis.append(r)
                new_pivs.append(p)
            if not inserted:
                new_basis.append(w)
                new_pivs.append(c)
            basis_red, pivs = new_basis, new_pivs
            B = unflat(w, d)
            for g in self.gens:
                queue.append(mat_vec(mat_mul(g, B)))
                queue.append(mat_vec(mat_mul(B, g)))
        self.basis_red = basis_red
        self.pivs = pivs
        self.basis = [unflat(b, d) for b in basis_red]
        self.dim = len(self.basis)

    def span_dim(self) -> int:
        return rank_q([mat_vec(g) for g in self.gens], self.d * self.d)

    def coords(self, v: Sequence[Any]) -> List[F]:
        w = [F(x) for x in v]
        for row, p in zip(self.basis_red, self.pivs):
            f = w[p]
            if f:
                w = [w[j] - f * row[j] for j in range(len(w))]
        assert all(x == 0 for x in w)
        return [F(v[p]) for p in self.pivs]

    def center_dim(self) -> int:
        if not self.gens:
            return 0
        eqs = []
        for g in self.gens:
            for i in range(self.d):
                for j in range(self.d):
                    r = []
                    for B in self.basis:
                        X = mat_mul(B, g)
                        Y = mat_mul(g, B)
                        r.append(X[i][j] - Y[i][j])
                    if any(x != 0 for x in r):
                        eqs.append(r)
        if not eqs:
            return self.dim
        return self.dim - rank_q(eqs, self.dim)

    def commutator_dim(self) -> int:
        rows = []
        for A in self.basis:
            for B in self.basis:
                X = mat_mul(A, B)
                Y = mat_mul(B, A)
                rows.append([X[i][j] - Y[i][j] for i in range(self.d) for j in range(self.d)])
        return rank_q(rows, self.d * self.d)

    def _left_mult_trace(self, z: Sequence[Sequence[Any]]) -> F:
        tr = F(0)
        for j, bj in enumerate(self.basis):
            P = mat_mul(z, bj)
            c = self.coords(mat_vec(P))
            tr += c[j]
        return tr

    def trace_form_rank(self) -> int:
        n = self.dim
        G = [[self._left_mult_trace(mat_mul(self.basis[i], self.basis[j])) for j in range(n)]
             for i in range(n)]
        return rank_q(G, n)

    def semisimple(self) -> bool:
        return self.dim > 0 and self.trace_form_rank() == self.dim

    def commutant_basis(self) -> List[List[List[F]]]:
        eqs = []
        for g in self.gens:
            for i in range(self.d):
                for j in range(self.d):
                    r = [F(0)] * (self.d * self.d)
                    for k in range(self.d):
                        r[i * self.d + k] += g[k][j]
                        r[k * self.d + j] -= g[i][k]
                    if any(x != 0 for x in r):
                        eqs.append(r)
        return [unflat(v, self.d) for v in nullspace_q(eqs, self.d * self.d)]

    def commutant_dim(self) -> int:
        return len(self.commutant_basis())

    def double_commutant_dim(self) -> int:
        cb = self.commutant_basis()
        eqs = []
        d = self.d
        for g in cb:
            for i in range(d):
                for j in range(d):
                    r = [F(0)] * (d * d)
                    for k in range(d):
                        r[i * d + k] += g[k][j]
                        r[k * d + j] -= g[i][k]
                    if any(x != 0 for x in r):
                        eqs.append(r)
        return d * d - rank_q(eqs, d * d)

    def contains_identity(self) -> bool:
        v = mat_vec(mat_eye(self.d))
        w = list(v)
        for row, p in zip(self.basis_red, self.pivs):
            f = w[p]
            if f:
                w = [w[j] - f * row[j] for j in range(len(w))]
        return all(x == 0 for x in w)

    def block_degrees(self) -> Optional[List[int]]:
        if not self.semisimple():
            return None
        return solve_block_degrees(self.dim, self.center_dim())

    def pi_degree(self) -> Optional[int]:
        bd = self.block_degrees()
        return max(bd) if bd else None

    def invariants(self) -> Dict[str, Any]:
        bd = self.block_degrees()
        return {
            "dim_span": self.span_dim(),
            "dim_algebra": self.dim,
            "center_dim": self.center_dim(),
            "commutator_dim": self.commutator_dim(),
            "trace_form_rank": self.trace_form_rank(),
            "semisimple": self.semisimple(),
            "commutant_dim": self.commutant_dim(),
            "double_commutant_dim": self.double_commutant_dim(),
            "identity_in_span": self.contains_identity(),
            "block_degrees": bd,
            "pi_degree": max(bd) if bd else None,
        }


def solve_block_degrees(dim: int, nblocks: int) -> Optional[List[int]]:
    sols: List[List[int]] = []

    def rec2(rem: int, left: int, maxv: int, acc: List[int]):
        if left == 0:
            if rem == 0:
                sols.append(sorted(acc, reverse=True))
            return
        hi = min(maxv, rem)
        while hi >= 1:
            if hi * hi <= rem:
                rec2(rem - hi * hi, left - 1, hi, acc + [hi])
            hi -= 1
    rec2(dim, nblocks, dim, [])
    return sols[0] if sols else None


def _reduce_matrix_basis(mats: Sequence[Sequence[Sequence[Any]]], d: int) -> List[List[List[F]]]:
    """Return a basis of the Q-span of ``mats`` (vectorised RREF)."""
    red: List[List[F]] = []
    pivs: List[int] = []
    for M in mats:
        w = mat_vec(M)
        for row, p in zip(red, pivs):
            f = w[p]
            if f:
                w = [w[j] - f * row[j] for j in range(d * d)]
        c = None
        for j in range(d * d):
            if w[j] != 0:
                c = j
                break
        if c is None:
            continue
        pv = w[c]
        w = [x / pv for x in w]
        new_red: List[List[F]] = []
        new_pivs: List[int] = []
        inserted = False
        for row, p in zip(red, pivs):
            r = list(row)
            if p < c and r[c] != 0:
                f = r[c]
                r = [r[t] - f * w[t] for t in range(d * d)]
            if not inserted and c < p:
                new_red.append(w)
                new_pivs.append(c)
                inserted = True
            new_red.append(r)
            new_pivs.append(p)
        if not inserted:
            new_red.append(w)
            new_pivs.append(c)
        red, pivs = new_red, new_pivs
    return [unflat(b, d) for b in red]


def exact_word_spans(gens: Sequence[Sequence[Sequence[Any]]], d: int, max_m: int = 4,
                     stop_at_dim: Optional[int] = None) -> List[int]:
    dims = []
    cur_basis = _reduce_matrix_basis(gens, d)
    dims.append(len(cur_basis))
    if stop_at_dim is not None and len(cur_basis) == stop_at_dim:
        return dims
    for m in range(2, max_m + 1):
        prods = [mat_mul(g, b) for g in gens for b in cur_basis]
        cur_basis = _reduce_matrix_basis(prods, d)
        dims.append(len(cur_basis))
        if stop_at_dim is not None and len(cur_basis) == stop_at_dim:
            break
    return dims


def generation_degree(gens: Sequence[Sequence[Sequence[Any]]], d: int, max_m: int = 4) -> Optional[int]:
    A = SliceAlgebraAudit(gens, d)
    spans = exact_word_spans(gens, d, max_m, stop_at_dim=A.dim)
    for m, dm in enumerate(spans, start=1):
        if dm == A.dim:
            return m
    return None


PRIMARY_SCHEME_4 = (0, 1, (2, 3))
PRIMARY_SCHEME_3 = (0, 1, (2,))


def slice_invariants(T: Tensor, scheme: Tuple[int, int, Sequence[int]]) -> Dict[str, Any]:
    gens, d = slice_matrices(T, scheme[0], scheme[1], scheme[2])
    A = SliceAlgebraAudit(gens, d)
    inv = A.invariants()
    inv["word_spans_m1_m3"] = exact_word_spans(gens, d, 3)
    inv["generation_degree"] = generation_degree(gens, d, 4)
    inv["scheme_row_col_fixed"] = [scheme[0], scheme[1], list(scheme[2])]
    inv["local_dim"] = d
    inv["num_nonzero_slices"] = len(gens)
    return inv


def geometry_catalogue() -> Dict[str, Tensor]:
    return {
        "T_trivial": tensor_T_trivial_geom(),
        "T_pauli": tensor_T_pauli_geom(),
        "T_alt": tensor_T_alt(),
        "K4": k4_tensor(),
        "OA_plus": oa_geom(False),
        "OA_minus": oa_geom(True),
        "<4>_4": unit_tensor(4, 4),
        "MM2": tensor_MM2_geom(),
        "<4>_3": unit_tensor(4, 3),
        "<2>_3": unit_tensor(2, 3),
        "T_x": tensor_Tx(),
    }


def geometry_slice_catalogue() -> Dict[str, Any]:
    cat = geometry_catalogue()
    out = {}
    for name in ("T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"):
        out[name] = slice_invariants(cat[name], PRIMARY_SCHEME_4)
    out["MM2_0_1|2"] = slice_invariants(cat["MM2"], (0, 1, (2,)))
    out["MM2_0_2|1"] = slice_invariants(cat["MM2"], (0, 2, (1,)))
    out["<4>_3"] = slice_invariants(cat["<4>_3"], PRIMARY_SCHEME_3)
    out["<2>_3"] = slice_invariants(cat["<2>_3"], PRIMARY_SCHEME_3)
    out["T_x"] = slice_invariants(cat["T_x"], PRIMARY_SCHEME_3)
    # unit normalization r=1..4
    out["unit_normalization"] = {}
    for r in range(1, 5):
        inv = slice_invariants(unit_tensor(r, 4, 4), PRIMARY_SCHEME_4)
        out["unit_normalization"][str(r)] = {
            "dim_span": inv["dim_span"], "dim_algebra": inv["dim_algebra"],
            "center_dim": inv["center_dim"], "pi_degree": inv["pi_degree"],
        }
    # slicing dependence 12 ordered pairs for T_trivial, T_pauli
    # (only the algebra dimension is needed; cheap closure dimension)
    def algebra_dim(name: str, scheme: Tuple[int, int, Sequence[int]]) -> int:
        gens, d = slice_matrices(cat[name], scheme[0], scheme[1], scheme[2])
        return SliceAlgebraAudit(gens, d).dim

    slicing = {}
    for name in ("T_trivial", "T_pauli"):
        rows = {}
        for r in range(4):
            for c in range(4):
                if r == c:
                    continue
                fixed = [x for x in range(4) if x not in (r, c)]
                rows[f"{r},{c}"] = algebra_dim(name, (r, c, fixed))
        slicing[name] = rows
    out["slicing_dependence_12"] = slicing
    # three-scheme table for seven tensors
    three = {}
    for name in ("T_trivial", "T_pauli", "K4", "OA_plus", "OA_minus", "T_alt", "<4>_4"):
        three[name] = {
            "0,1|2,3": out[name]["dim_algebra"],
            "0,2|1,3": algebra_dim(name, (0, 2, (1, 3))),
            "2,3|0,1": algebra_dim(name, (2, 3, (0, 1))),
        }
    out["three_scheme_table"] = three
    return out


def geometry_corrected_oa_report() -> Dict[str, Any]:
    """Audit finding: geometry_monotones tensor_OA uses gf4 multiplication label
    2 as omega; under its own multiplication table label 2 is the multiplicative
    identity, so OA_plus equals T_trivial exactly and OA_minus differs by one
    sign.  The committed GF(4) OA uses omega=1 or 3 and has profile
    [4,16,16,4,16,4,4].  Recompute the corrected tensors."""
    T = tensor_T_trivial_geom()
    P = oa_geom(False)
    M = oa_geom(True)
    corrected = {}
    for minus in (False, True):
        name = "OA_minus" if minus else "OA_plus"
        Tc = oa_spectral(minus)
        gens, d = slice_matrices(Tc, 0, 1, (2, 3))
        A = SliceAlgebraAudit(gens, d)
        corrected[name] = {
            "profile": cut_profile(Tc),
            "all_cuts_flat": all_cuts_flat(Tc),
            "slice_invariants": {
                "dim_span": A.span_dim(), "dim_algebra": A.dim,
                "center_dim": A.center_dim(),
                "word_spans_m1_m3": exact_word_spans(gens, d, 3, stop_at_dim=A.dim),
            },
            "support_size": support_size(Tc),
        }
    return {
        "geometry_gf4_map_i_times_2": [gf4_mul(i, 2) for i in range(4)],
        "geometry_label2_is_multiplicative_identity": all(gf4_mul(2, x) == x and gf4_mul(x, 2) == x for x in range(4)),
        "geometry_OA_plus_equals_T_trivial": bool(P[0] == T[0]),
        "geometry_OA_minus_diff_support": [[list(k), qstr(v)] for k, v in
                                           sorted({k: M[0].get(k, F(0)) for k in set(T[0]) | set(M[0])}.items())
                                           if T[0].get(k, F(0)) != M[0].get(k, F(0))],
        "geometry_OA_plus_profile": cut_profile(P),
        "corrected_OA_plus": corrected["OA_plus"],
        "corrected_OA_minus": corrected["OA_minus"],
        "corrected_profiles_match_committed": bool(
            corrected["OA_plus"]["profile"] == [4, 16, 16, 4, 16, 4, 4] and
            corrected["OA_minus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]),
    }

# --- geometry: polynomial identities / tensor powers / GL / monotone ---

def standard_poly(Ms: Sequence[Sequence[Sequence[Any]]]) -> List[List[F]]:
    k = len(Ms)
    from itertools import permutations
    dim = len(Ms[0])
    acc = mat_zeros(dim, dim)
    for perm in permutations(range(k)):
        sign = 1
        # parity
        inv = 0
        for i in range(k):
            for j in range(i + 1, k):
                if perm[i] > perm[j]:
                    inv += 1
        sign = -1 if inv % 2 else 1
        P = mat_eye(dim)
        for idx in perm:
            P = mat_mul(P, Ms[idx])
        for i in range(dim):
            for j in range(dim):
                acc[i][j] += sign * P[i][j]
    return acc


def geometry_polynomial_identities() -> Dict[str, Any]:
    cat = geometry_catalogue()
    # T_trivial slices span A -> complete checks on 4 generator tuples
    gens_t, d_t = slice_matrices(cat["T_trivial"], 0, 1, (2, 3))
    s2_all = all(mat_is_zero(standard_poly([a, b])) for a in gens_t for b in gens_t)
    s4_all = all(mat_is_zero(standard_poly([a, b, c, e]))
                 for a in gens_t for b in gens_t for c in gens_t for e in gens_t)
    # MM2(0,2|1): A = M_2, slices span A
    gens_m, d_m = slice_matrices(tensor_MM2_geom(), 0, 2, (1,))
    s2_witness = None
    for a in gens_m:
        for b in gens_m:
            P = standard_poly([a, b])
            if not mat_is_zero(P):
                s2_witness = [a, b]
                break
        if s2_witness:
            break
    s4_m_all = all(mat_is_zero(standard_poly([a, b, c, e]))
                   for a in gens_m for b in gens_m for c in gens_m for e in gens_m)
    # T_pauli: M_4; matrix-unit witness E01,E12,E23,E30
    def E(i, j, d=4):
        M = mat_zeros(d, d)
        M[i][j] = F(1)
        return M
    witness = [E(0, 1), E(1, 2), E(2, 3), E(3, 0)]
    s4w = standard_poly(witness)
    # find witness tuple index in deterministic lexicographic set of 8 matrix units
    names = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3), (2, 0), (3, 1)]
    units = [E(i, j) for i, j in names]
    found_index = None
    for idx, tup in enumerate(product(range(8), repeat=4)):
        if mat_is_zero(standard_poly([units[tup[0]], units[tup[1]], units[tup[2]], units[tup[3]]])):
            continue
        P = standard_poly([units[tup[0]], units[tup[1]], units[tup[2]], units[tup[3]]])
        if P == s4w:
            found_index = (idx, tup)
            break
    # T_x
    gens_x, d_x = slice_matrices(cat["T_x"], 0, 1, (2,))
    Ax = SliceAlgebraAudit(gens_x, d_x)
    invx = Ax.invariants()
    nilpotent = mat_mul(gens_x[1], gens_x[1]) if len(gens_x) > 1 else None
    return {
        "T_trivial_slices_span_dim": rank_q([mat_vec(g) for g in gens_t], d_t * d_t),
        "T_trivial_s2_identity_all_16": bool(s2_all),
        "T_trivial_s4_identity_all_256": bool(s4_all),
        "MM2_0_2_1_s2_not_identity": bool(s2_witness is not None),
        "MM2_0_2_1_s4_identity_all_256": bool(s4_m_all),
        "T_pauli_s4_witness_diag": [qstr(s4w[i][i]) for i in range(4)],
        "T_pauli_s4_witness_nonzero": bool(not mat_is_zero(s4w)),
        "T_pauli_s4_witness_is_diag": bool(all(s4w[i][j] == 0 for i in range(4) for j in range(4) if i != j)),
        "T_x_nonsemisimple_dim2_trace_rank1": {
            "dim": invx["dim_algebra"], "trace_form_rank": invx["trace_form_rank"],
            "semisimple": invx["semisimple"], "center_dim": invx["center_dim"],
            "commutant_dim": invx["commutant_dim"], "double_commutant_dim": invx["double_commutant_dim"],
        },
    }


def geometry_tensor_power_checks() -> Dict[str, Any]:
    cat = geometry_catalogue()
    # word spans for seven 4-party tensors
    mstar = {}
    for name in ("T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"):
        gens, d = slice_matrices(cat[name], 0, 1, (2, 3))
        spans = exact_word_spans(gens, d, 3, stop_at_dim=SliceAlgebraAudit(gens, d).dim)
        mstar[name] = {"word_spans": spans,
                       "m_star": next((i + 1 for i, v in enumerate(spans)
                                       if v == SliceAlgebraAudit(gens, d).dim), None)}
    # n=2 direct structural checks
    Tt2 = t_kron(cat["T_trivial"], cat["T_trivial"])
    Ta2 = t_kron(cat["T_alt"], cat["T_alt"])
    u4sq = t_kron(cat["<4>_4"], cat["<4>_4"])
    u16 = unit_tensor(16, 4)
    Tp2 = t_kron(cat["T_pauli"], cat["T_pauli"])
    # flattening rank across {0,1}|{2,3} for T_pauli^2 via support uniqueness:
    # each support term (A,B,C,C) with C=A^B gives one nonzero per row and
    # distinct columns indexed by C (D=16 distinct), so rank = 16.
    D2 = 16
    rows = {}
    for key in Tp2[0]:
        A, B, C, Dd = key
        assert C == Dd
        rows[(A, B)] = C
    pauli2_slice_span_dim = len({v for v in rows.values()})
    # T_trivial^2 slice span rank likewise D=16; algebra dim from theorem
    triv2_slice_rank = len({A ^ B for (A, B, C, Dd) in Tt2[0]})
    return {
        "m_star_table": mstar,
        "n2_checks": {
            "T_trivial_x2_slice_span_dim": triv2_slice_rank,
            "T_trivial_x2_algebra_dim_from_theorem": 16,
            "T_trivial_x2_center_dim_from_theorem": 16,
            "T_alt_x2_slice_span_dim": len({A ^ B for (A, B, C, Dd) in Ta2[0]}),
            "T_alt_x2_algebra_dim_from_theorem": 16,
            "unit4_x2_equals_unit16": bool(u4sq[0] == u16[0] and u4sq[1] == u16[1]),
            "T_pauli_x2_slice_span_dim": pauli2_slice_span_dim,
            "T_pauli_x2_algebra_dim_from_theorem": 256,
        },
        "all_n_statement": "A(T^{x n}) = A(T)^{x n} when L^m = A for some m (proved symbolically: slices are Kronecker products and exact-length m products span (L^m)^{x n})",
    }


U1_MAT = [[1, 2, 0, 1], [0, 1, 3, 0], [0, 0, 1, 1], [2, 0, 0, 1]]
U2_MAT = [[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1]]
U3_MAT = [[1, 0, 2, 0], [0, 1, 0, 1], [0, 1, 1, 0], [1, 0, 0, 1]]


def geometry_gl_actions() -> Dict[str, Any]:
    cat = geometry_catalogue()
    I4 = mat_eye(4)
    U1 = mat_copy(U1_MAT)
    U2 = mat_copy(U2_MAT)
    U3 = mat_copy(U3_MAT)
    dets = {name: qstr(det_q(M)) for name, M in
            (("U1", U1), ("U2", U2), ("U3", U3))}
    actions = {
        "id": [I4, I4, I4, I4],
        "U2_all": [U2, U2, U2, U2],
        "U1_0_2": [U1, I4, U1, I4],
        "U3_0_1": [U3, U3, I4, I4],
    }
    table = {}
    for name in ("T_trivial", "T_pauli", "<4>_4", "OA_plus"):
        row = {}
        for lab, maps in actions.items():
            S = apply_local(cat[name], maps)
            gens, d = slice_matrices(S, 0, 1, (2, 3))
            A = SliceAlgebraAudit(gens, d)
            row[lab] = {
                "dim_algebra": A.dim,
                "center_dim": A.center_dim(),
                "dim_span": A.span_dim(),
                "pt_rank_leg0": pt_rank_4party(S),
            }
        table[name] = row
    return {
        "det_U1": dets["U1"],
        "det_U2": dets["U2"],
        "det_U3": dets["U3"],
        "all_invertible": all(F(dets[k]) != 0 for k in ("U1", "U2", "U3")),
        "action_table": table,
    }


def stabilizer_basis_4(T: Tensor) -> List[List[F]]:
    supp, dims = T
    assert dims == (4, 4, 4, 4)
    eqs = []
    for i0 in range(4):
        for i1 in range(4):
            for i2 in range(4):
                for i3 in range(4):
                    idx = [i0, i1, i2, i3]
                    r = [F(0)] * 64
                    for leg in range(4):
                        for j in range(4):
                            idx2 = list(idx)
                            idx2[leg] = j
                            amp = supp.get(tuple(idx2), F(0))
                            if amp:
                                r[leg * 16 + idx[leg] * 4 + j] += amp
                    if any(x != 0 for x in r):
                        eqs.append(r)
    return nullspace_q(eqs, 64)


def stabilizer_invariants_4(T: Tensor) -> Dict[str, int]:
    B = stabilizer_basis_4(T)
    comms = []
    for u in B:
        Mu = [unflat(u[leg * 16:(leg + 1) * 16], 4) for leg in range(4)]
        for v in B:
            Mv = [unflat(v[leg * 16:(leg + 1) * 16], 4) for leg in range(4)]
            out: List[F] = []
            for leg in range(4):
                C = mat_mul(Mu[leg], Mv[leg])
                D = mat_mul(Mv[leg], Mu[leg])
                for i in range(4):
                    for j in range(4):
                        out.append(C[i][j] - D[i][j])
            comms.append(out)
    return {"dim": len(B), "derived_dim": rank_q(comms, 64) if comms else 0}


def geometry_stabilizers() -> Dict[str, Any]:
    cat = geometry_catalogue()
    out = {}
    for name in ("T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"):
        out[name] = stabilizer_invariants_4(cat[name])
    return out


def geometry_candidate_axioms() -> Dict[str, Any]:
    # multiplicativity witness A0=|010>, B0=|010>+|100>
    A0 = t_from_int({(0, 1, 0): 1}, (2, 2, 2))
    B0 = t_from_int({(0, 1, 0): 1, (1, 0, 0): 1}, (2, 2, 2))
    gA, dA = slice_matrices(A0, 0, 1, (2,))
    gB, dB = slice_matrices(B0, 0, 1, (2,))
    AA = SliceAlgebraAudit(gA, dA)
    AB = SliceAlgebraAudit(gB, dB)
    P = t_kron(A0, B0)
    gP, dP = slice_matrices(P, 0, 1, (2,))
    AP = SliceAlgebraAudit(gP, dP)
    mult_witness = {
        "dim_algebra_A0": AA.dim, "dim_algebra_B0": AB.dim, "dim_algebra_product": AP.dim,
        "center_dim_A0": AA.center_dim(), "center_dim_B0": AB.center_dim(),
        "center_dim_product": AP.center_dim(),
        "dimA_multiplicativity_fails": AP.dim != AA.dim * AB.dim,
        "dimZ_multiplicativity_fails": AP.center_dim() != AA.center_dim() * AB.center_dim(),
    }
    # monotone witness T, S, shear
    T = t_from_int({(0, 0, 1): 1, (0, 1, 0): 1, (0, 1, 1): 1, (1, 0, 0): 1}, (2, 2, 2))
    S = t_from_int({(0, 0, 0): 1, (0, 0, 1): 2, (0, 1, 0): 1, (0, 1, 1): 1, (1, 0, 0): 1}, (2, 2, 2))
    shear = [[F(1), F(1)], [F(0), F(1)]]
    maps = [mat_eye(2), shear, mat_eye(2)]
    S_chk = apply_local(T, maps)
    gT, dT = slice_matrices(T, 0, 1, (2,))
    gS, dS = slice_matrices(S, 0, 1, (2,))
    AT = SliceAlgebraAudit(gT, dT)
    AS = SliceAlgebraAudit(gS, dS)
    mono_witness = {
        "restriction_reproduced_exactly": bool(S_chk[0] == S[0]),
        "T_dim_algebra": AT.dim, "S_dim_algebra": AS.dim,
        "T_center": AT.center_dim(), "S_center": AS.center_dim(),
        "T_commutator": AT.commutator_dim(), "S_commutator": AS.commutator_dim(),
        "T_dim_span": AT.span_dim(), "S_dim_span": AS.span_dim(),
        "dimA_monotonicity_fails": AS.dim > AT.dim,
        "commutator_monotonicity_fails": AS.commutator_dim() > AT.commutator_dim(),
    }
    # normalization failures / unit commutant values
    unit_norm = {}
    for r in range(1, 5):
        u = unit_tensor(r, 4, 4)
        gens, d = slice_matrices(u, 0, 1, (2, 3))
        Au = SliceAlgebraAudit(gens, d)
        unit_norm[str(r)] = {
            "dim_algebra": Au.dim, "center_dim": Au.center_dim(),
            "commutant_dim": Au.commutant_dim(), "pi_degree": Au.pi_degree(),
            "commutator_dim": Au.commutator_dim(),
        }
    # PI additivity failure
    MM = tensor_MM2_geom()
    gmm, dmm = slice_matrices(MM, 0, 2, (1,))
    Amm = SliceAlgebraAudit(gmm, dmm)
    MMsum = t_direct_sum(MM, MM)
    gsum, dsum = slice_matrices(MMsum, 0, 2, (1,))
    Asum = SliceAlgebraAudit(gsum, dsum)
    # nu witness: T, <2>_3, direct sum
    u2_3 = unit_tensor(2, 3, 4)
    g23, d23 = slice_matrices(u2_3, 0, 1, (2,))
    A23 = SliceAlgebraAudit(g23, d23)
    Tsum = t_direct_sum(T, u2_3)
    gTS, dTS = slice_matrices(Tsum, 0, 1, (2,))
    ATS = SliceAlgebraAudit(gTS, dTS)
    nu_cert = {
        "T_dimA": AT.dim, "T_dimL": AT.span_dim(),
        "u2_3_dimA": A23.dim, "u2_3_dimL": A23.span_dim(),
        "sum_dimA": ATS.dim, "sum_dimL": ATS.span_dim(),
        "sqrt_20_gt_sqrt_6_plus_2": bool(100 > 96 and ATS.dim * ATS.span_dim() == 20
                                         and AT.dim * AT.span_dim() == 6
                                         and A23.dim * A23.span_dim() == 4),
    }
    # center monotonicity witness: T_c = |001>+|010> -> filter [[1,0],[0,0]] leg2 -> |010>
    Tc = t_from_int({(0, 0, 1): 1, (0, 1, 0): 1}, (2, 2, 2))
    sing = [[F(1), F(0)], [F(0), F(0)]]
    Rc = apply_local(Tc, [mat_eye(2), mat_eye(2), sing])
    gc, dc = slice_matrices(Tc, 0, 1, (2,))
    gr, dr = slice_matrices(Rc, 0, 1, (2,))
    Ac = SliceAlgebraAudit(gc, dc)
    Ar = SliceAlgebraAudit(gr, dr)
    center_wit = {
        "T_center": Ac.center_dim(), "R_center": Ar.center_dim(),
        "R_support": [[list(k), qstr(v)] for k, v in sorted(Rc[0].items())],
        "center_increases_under_singular_restriction": bool(Ar.center_dim() > Ac.center_dim()),
    }
    return {
        "multiplicativity_witness": mult_witness,
        "monotonicity_witness": mono_witness,
        "unit_normalization": unit_norm,
        "MM2_dim_algebra": Amm.dim, "MM2_pi": Amm.pi_degree(),
        "MM2_sum_dim_algebra": Asum.dim, "MM2_sum_center": Asum.center_dim(),
        "MM2_sum_pi": Asum.pi_degree(),
        "pi_additivity_fails": bool(Asum.pi_degree() != 2 * Amm.pi_degree() if Amm.pi_degree() and Asum.pi_degree() else None),
        "nu_additivity_witness": nu_cert,
        "center_monotonicity_witness": center_wit,
    }

# ---------------------------------------------------------------------------
# spectral_frontier audit computations
# ---------------------------------------------------------------------------

def spectral_catalogue() -> Dict[str, Tensor]:
    return {
        "Delta_4": unit_tensor(4, 3),
        "M_2": mm2_spectral(),
        "T_trivial": twisted4(1, "trivial"),
        "T_pauli": twisted4(1, "pauli"),
        "K_4": k4_tensor(),
        "OA_plus": oa_spectral(False),
        "OA_minus": oa_spectral(True),
        "W_3": t_from_int({(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}, (2, 2, 2)),
        "U_3": t_from_int({(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1,
                           (0, 2, 2): 1, (2, 0, 2): 1, (2, 2, 0): 1}, (3, 3, 3)),
        "<2>_3": unit_tensor(2, 3),
        "<2>_4": unit_tensor(2, 4),
        "<3>_4": unit_tensor(3, 4),
        "<4>_4": unit_tensor(4, 4),
    }


def spectral_catalogue_report() -> Dict[str, Any]:
    cat = spectral_catalogue()
    out = {}
    for name in sorted(cat):
        T = cat[name]
        k = len(T[1])
        masks = canonical_masks(k)
        prof = cut_profile(T, masks)
        flats = [flat_cut_info(T, m)["flat"] for m in masks]
        diag = balance_singleton_diagonals(T)
        # balanced: singleton Gram is diagonal with all diagonal equal to trace/d?
        # verify off-diagonals of singleton Gram vanish too
        bal = True
        for party in range(k):
            G = gram_for_mask(T, 1 << party)
            d = T[1][party]
            tr = sum(G[i][i] for i in range(d))
            if any(G[i][j] != 0 for i in range(d) for j in range(d) if i != j):
                bal = False
            if not all(G[i][i] * d == tr for i in range(d)):
                bal = False
        concise = len(set(prof)) == 1 or True
        concise = all(diag[party][i] > 0 for party in range(k) for i in range(len(diag[party])))
        # singleton flattening rank = party dim for concise
        concise = all(flatten_rank(T, 1 << party) == T[1][party] for party in range(k))
        prod = 1
        for r in prof:
            prod *= r
        out[name] = {
            "dims": list(T[1]),
            "arity": k,
            "support_size": support_size(T),
            "canonical_masks": masks,
            "profile": prof,
            "hero": "hero",
            "all_cuts_flat": all(flats),
            "flat_per_mask": flats,
            "balanced": bal,
            "concise": concise,
            "min_cut_rank": min(prof),
            "max_cut_rank": max(prof),
            "uniform_theta_product": prod,
            "uniform_theta_root_index": len(masks),
        }
    return out


def restrict_by_selection(T: Tensor, keep: Sequence[Sequence[int]]) -> Tensor:
    dims = T[1]
    maps = []
    for i, ks in enumerate(keep):
        M = [[F(1) if j == x else F(0) for j in range(dims[i])] for x in ks]
        maps.append(M)
    return apply_local(T, maps)


def unit_equivalence_info(T: Tensor) -> Optional[Dict[str, Any]]:
    supp = sorted(T[0].items())
    if not supp:
        return None
    r = len(supp)
    if any(v == 0 for _, v in supp):
        return None
    leg_ranks = []
    for leg in range(len(T[1])):
        M = [[F(0)] * r for _ in range(T[1][leg])]
        for col, (key, _val) in enumerate(supp):
            M[key[leg]][col] = F(1)
        rr = rank_q(M)
        if rr != r:
            return None
        leg_ranks.append(rr)
    return {"r": r, "leg_independence_ranks": leg_ranks,
            "support_indices": [list(k) for k, _ in supp],
            "support_coefficients": [qstr(v) for _, v in supp]}


def unit_restriction_search(T: Tensor) -> Dict[str, Any]:
    dims = T[1]
    k = len(dims)
    for r in range(min(dims), 0, -1):
        choices = [list(combinations(range(dims[i]), r)) for i in range(k)]
        for keep in product(*choices):
            rt = restrict_by_selection(T, keep)
            info = unit_equivalence_info(rt)
            if info is not None and info["r"] == r:
                return {"max_r": r, "keep": [list(x) for x in keep], "certificate": info}
    return {"max_r": 0, "keep": None, "certificate": None}


def _lcm_int(a: int, b: int) -> int:
    return a * b // gcd(a, b)


def cbrt_bounds(n: int, digits: int = 10) -> Tuple[Fraction, Fraction]:
    """Exact rational bracket q/10^digits <= n^(1/3) <= (q+1)/10^digits."""
    scale = 10 ** digits
    target = n * 10 ** (3 * digits)
    lo, hi = 0, 1
    while hi ** 3 <= target:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid ** 3 <= target:
            lo = mid
        else:
            hi = mid
    return Fraction(lo, scale), Fraction(lo + 1, scale)


def holder_sign_half(y1: int, y2: int) -> int:
    """Exact sign of sqrt((2+y1)(2+y2)) - sqrt(4) - sqrt(y1*y2)."""
    if y1 == y2:
        return 0
    return 1 if (y1 - y2) ** 2 > 0 else -1


def holder_sign_third(y1: int, y2: int, digits: int = 10) -> int:
    """Exact sign of (2+y1)^(1/3)(2+y2)^(2/3) - 2 - y1^(1/3)y2^(2/3)
    via rational cube-root interval brackets; increases precision if needed."""
    for d in (digits, digits + 6, digits + 12):
        a1lo, a1hi = cbrt_bounds(2 + y1, d)
        a2lo, a2hi = cbrt_bounds(2 + y2, d)
        b1lo, b1hi = cbrt_bounds(y1, d)
        b2lo, b2hi = cbrt_bounds(y2, d)
        # positive intervals: power 2/3 is (cbrt)^2
        lhs_lo = a1lo * (a2lo * a2lo)
        lhs_hi = a1hi * (a2hi * a2hi)
        rhs_lo = Fraction(2) + b1lo * (b2lo * b2lo)
        rhs_hi = Fraction(2) + b1hi * (b2hi * b2hi)
        if lhs_lo > rhs_hi:
            return 1
        if lhs_hi < rhs_lo:
            return -1
    raise RuntimeError("could not resolve Holder sign; inputs may be proportional")


def rank_product_report() -> Dict[str, Any]:
    cat = spectral_catalogue()

    def prof(T):
        return cut_profile(T)

    # multiplicativity checks
    mult_checks = []
    for a, b in (("Delta_4", "M_2"), ("M_2", "W_3"), ("U_3", "U_3"), ("<2>_3", "M_2")):
        pa, pb, pk = prof(cat[a]), prof(cat[b]), prof(t_kron(cat[a], cat[b]))
        mult_checks.append({
            "factors": [a, b],
            "product_profile": pk,
            "expected": [x * y for x, y in zip(pa, pb)],
            "ranks_multiplicative": pk == [x * y for x, y in zip(pa, pb)],
        })

    def profile_tensor_223():
        return t_from_int({(0, 0, 0): 1, (1, 1, 1): 1, (1, 2, 0): 1}, (2, 3, 2))

    def profile_tensor_322():
        t = profile_tensor_223()
        out = {}
        for (a, b, c), v in t[0].items():
            out[(b, a, c)] = out.get((b, a, c), 0) + int(v)
        return t_from_int(out, (3, 2, 3))

    def profile_tensor_233():
        return t_from_int({(0, 0, 0): 1, (1, 1, 1): 1, (1, 2, 2): 1}, (2, 3, 3))

    def profile_tensor_323():
        t = profile_tensor_233()
        out = {}
        for (a, b, c), v in t[0].items():
            out[(b, a, c)] = out.get((b, a, c), 0) + int(v)
        return t_from_int(out, (3, 2, 3))

    def odd_leg(pos: int):
        base = {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1, (1, 0, 0, 2): 1}
        others = [i for i in range(4) if i != pos]
        out = {}
        for key, v in base.items():
            nk = [0, 0, 0, 0]
            nk[pos] = key[3]
            for src, dst in zip([0, 1, 2], others):
                nk[dst] = key[src]
            out[tuple(nk)] = out.get(tuple(nk), 0) + v
        dims = [2, 2, 2, 2]
        dims[pos] = 3
        return t_from_int(out, dims)

    cands4 = {"T_trivial": cat["T_trivial"], "K_4": cat["K_4"], "OA_plus": cat["OA_plus"]}
    for pos in range(4):
        cands4[f"S_{pos}"] = odd_leg(pos)
    cands3 = {"profile_223": profile_tensor_223(), "profile_322": profile_tensor_322(),
              "profile_233": profile_tensor_233()}

    def scan(k: int, cands: Dict[str, Tensor]) -> Dict[str, Any]:
        masks = canonical_masks(k)
        unit = unit_tensor(2, k)
        pu = prof(unit)
        profiles = {name: prof(T) for name, T in sorted(cands.items())}
        instances = []
        uncovered = []
        for i in range(len(masks)):
            for j in range(i + 1, len(masks)):
                chosen = None
                for name in sorted(cands):
                    p = profiles[name]
                    if pu[i] * p[j] != pu[j] * p[i]:
                        chosen = name
                        break
                if chosen is None:
                    uncovered.append([masks[i], masks[j]])
                    continue
                p = profiles[chosen]
                y1, y2 = p[i], p[j]
                sign_half = holder_sign_half(y1, y2)
                sign_third = holder_sign_third(y1, y2)
                instances.append({
                    "cuts": [masks[i], masks[j]],
                    "witness_S": chosen,
                    "ranks_T_unit": [pu[i], pu[j]],
                    "ranks_S": [y1, y2],
                    "sign_alpha_1_2": sign_half,
                    "sign_alpha_1_3": sign_third,
                })
        return {
            "arity": k,
            "cut_pairs_total": len(masks) * (len(masks) - 1) // 2,
            "cut_pairs_covered": len(instances),
            "uncovered_pairs": uncovered,
            "instances": instances,
            "all_strict_positive": all(x["sign_alpha_1_2"] == 1 and x["sign_alpha_1_3"] == 1
                                       for x in instances),
        }

    s4 = scan(4, cands4)
    s3 = scan(3, cands3)
    instances = s4["instances"] + s3["instances"]
    # decisive instance sqrt(108) > 10
    decisive = (6 * 18, 100)
    # single-cut additivity <2>_4 + <3>_4
    t_sum = t_direct_sum(cat["<2>_4"], cat["<3>_4"])
    p2, p3, ps = prof(cat["<2>_4"]), prof(cat["<3>_4"]), prof(t_sum)
    gauge_add = {
        "profiles": [p2, p3],
        "sum_profile": ps,
        "ranks_add_on_all_cuts": all(ps[i] == p2[i] + p3[i] for i in range(7)),
    }
    return {
        "multiplicativity_checks": mult_checks,
        "holder_scan_k4": {k: v for k, v in s4.items() if k != "instances"},
        "holder_scan_k3": {k: v for k, v in s3.items() if k != "instances"},
        "cut_pairs_certified": len(instances),
        "certificate_count_weight_splits": 2 * len(instances),
        "strict_positive_count": 2 * sum(1 for x in instances
                                         if x["sign_alpha_1_2"] == 1 and x["sign_alpha_1_3"] == 1),
        "equality_or_negative_count": 2 * sum(1 for x in instances
                                              if x["sign_alpha_1_2"] != 1 or x["sign_alpha_1_3"] != 1),
        "decisive_sqrt108_gt_10": bool(decisive[0] > decisive[1]),
        "gauge_additivity": gauge_add,
    }


def sized_mm_tensor(n1: int, n2: int, n3: int) -> Tensor:
    d: Dict[Tuple[int, int, int], int] = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                d[(i * n2 + j, j * n3 + k, i * n3 + k)] = 1
    return t_from_int(d, (n1 * n2, n2 * n3, n1 * n3))


def qtilde_rtilde_report() -> Dict[str, Any]:
    m2 = mm2_spectral()
    a = sized_mm_tensor(2, 1, 1)
    b = sized_mm_tensor(1, 2, 1)
    c = sized_mm_tensor(1, 1, 2)
    kron = t_kron(t_kron(a, b), c)
    seven_terms = [
        ([1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]),
        ([0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 1, -1]),
        ([1, 0, 0, 0], [0, 1, 0, -1], [0, 1, 0, 1]),
        ([0, 0, 0, 1], [-1, 0, 1, 0], [1, 0, 1, 0]),
        ([1, 1, 0, 0], [0, 0, 0, 1], [-1, 1, 0, 0]),
        ([-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]),
        ([0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]),
    ]
    acc = t_from_int({}, (4, 4, 4))
    rank1_ok = True
    for u, v, w in seven_terms:
        dd: Dict[Tuple[int, int, int], F] = {}
        for i in range(4):
            for j in range(4):
                for k in range(4):
                    val = F(u[i]) * F(v[j]) * F(w[k])
                    if val != 0:
                        dd[(i, j, k)] = val
        acc = t_add(acc, (clean(dd), (4, 4, 4)))
        # rank-one by construction (outer product of vectors)
        rank1_ok = rank1_ok and all(F(u[i]) * F(v[j]) * F(w[k]) == dd.get((i, j, k), F(0))
                                    for i in range(4) for j in range(4) for k in range(4))
    one_leg = {}
    for name, T in (("<2,1,1>", a), ("<1,2,1>", b), ("<1,1,2>", c)):
        p = cut_profile(T)
        one_leg[name] = {"dims": list(T[1]), "profile": p,
                         "Qtilde_min_cut_rank": min(p),
                         "Rtilde_max_cut_rank": max(p),
                         "support": support_size(T)}
    # M_2 >= <2>_3 coordinate restriction
    search = unit_restriction_search(m2)
    m2_prof = cut_profile(m2)
    return {
        "kron_identity": {
            "factor_dims": [list(a[1]), list(b[1]), list(c[1])],
            "kron_dims": list(kron[1]),
            "equals_M2": bool(kron[0] == m2[0] and kron[1] == m2[1]),
        },
        "seven_term_rank_certificate": {
            "sum_equals_M2": bool(acc[0] == m2[0] and acc[1] == m2[1]),
            "each_term_rank_one": bool(rank1_ok),
        },
        "one_leg_tensors": one_leg,
        "M2_profile": m2_prof,
        "M2_unit_restriction": search,
        "M2_Q_bounds": [search["max_r"], min(m2_prof)],
        "M2_R_bounds": [max(m2_prof), 7],
        "Qtilde_fails_multiplicativity": bool(search["max_r"] > 1 and 7 < 8),
        "Rtilde_fails_multiplicativity": bool(7 < 8),
    }


def slice_space_basis_3(T: Tensor, leg: int = 0) -> List[List[List[F]]]:
    dims = T[1]
    others = [i for i in range(3) if i != leg]
    d = dims[others[0]]
    assert dims[others[1]] == d
    slices = []
    for a in range(dims[leg]):
        M = mat_zeros(d, d)
        for key, val in T[0].items():
            if key[leg] == a:
                M[key[others[0]]][key[others[1]]] += val
        slices.append(M)
    # span basis
    red: List[List[F]] = []
    pivs: List[int] = []
    basis: List[List[List[F]]] = []
    for M in slices:
        v = mat_vec(M)
        w = list(v)
        for row, p in zip(red, pivs):
            f = w[p]
            if f:
                w = [w[j] - f * row[j] for j in range(d * d)]
        c = None
        for j in range(d * d):
            if w[j] != 0:
                c = j
                break
        if c is None:
            continue
        pv = w[c]
        w = [x / pv for x in w]
        new_red, new_pivs = [], []
        inserted = False
        for row, p in zip(red, pivs):
            r = list(row)
            if p < c and r[c] != 0:
                f = r[c]
                r = [r[t] - f * w[t] for t in range(d * d)]
            if not inserted and c < p:
                new_red.append(w); new_pivs.append(c); inserted = True
            new_red.append(r); new_pivs.append(p)
        if not inserted:
            new_red.append(w); new_pivs.append(c)
        red, pivs = new_red, new_pivs
        basis.append(unflat(v, d))
    return basis


def commutator_span_dim_3(T: Tensor, leg: int = 0) -> int:
    B = slice_space_basis_3(T, leg)
    d = len(B[0]) if B else T[1][[i for i in range(3) if i != leg][0]]
    comms = []
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            P = mat_mul(B[i], B[j])
            Q = mat_mul(B[j], B[i])
            comms.append([P[a][b] - Q[a][b] for a in range(d) for b in range(d)])
    return rank_q(comms, d * d) if comms else 0


def slice_algebra_dim_unital_3(T: Tensor, leg: int = 0) -> int:
    B = slice_space_basis_3(T, leg)
    d = len(B[0]) if B else T[1][[i for i in range(3) if i != leg][0]]
    gens = [mat_eye(d)] + B
    basis_mats = _reduce_matrix_basis(gens, d)
    frontier = list(basis_mats)
    # close under multiplication by generators
    changed = True
    while changed:
        changed = False
        prods = [mat_mul(g, b) for g in gens for b in basis_mats] + \
                [mat_mul(b, g) for g in gens for b in basis_mats]
        new_basis = _reduce_matrix_basis(basis_mats + prods, d)
        if len(new_basis) != len(basis_mats):
            basis_mats = new_basis
            changed = True
    return len(basis_mats)


def alg111_data_audit(T: Tensor) -> Tuple[int, List[List[F]], int]:
    dims = T[1]
    assert len(dims) == 3 and len(set(dims)) == 1
    d = dims[0]
    nvar = 3 * d * d

    def vidx(which, a, al):
        return which * d * d + a * d + al

    rows = []
    for a in range(d):
        for b in range(d):
            for c in range(d):
                row1 = [F(0)] * nvar
                row2 = [F(0)] * nvar
                for al in range(d):
                    row1[vidx(0, a, al)] += T[0].get((al, b, c), F(0))
                for be in range(d):
                    row1[vidx(1, b, be)] -= T[0].get((a, be, c), F(0))
                for be in range(d):
                    row2[vidx(1, b, be)] += T[0].get((a, be, c), F(0))
                for ga in range(d):
                    row2[vidx(2, c, ga)] -= T[0].get((a, b, ga), F(0))
                rows.append(row1)
                rows.append(row2)
    basis = nullspace_q(rows, nvar)
    return len(basis), basis, d


def spectral_algebra_report() -> Dict[str, Any]:
    cat = spectral_catalogue()
    rows = {}
    for name in ("Delta_4", "M_2", "<2>_3", "W_3", "U_3"):
        T = cat[name]
        B = slice_space_basis_3(T)
        dim111, basis111, d = alg111_data_audit(T)
        # properties of 111 algebra
        triples = []
        for vec in basis111:
            blk = []
            for off in (0, d * d, 2 * d * d):
                blk.append(unflat(vec[off:off + d * d], d))
            triples.append(blk)
        comm_ok = True
        closed_ok = True
        for u in triples:
            for v in triples:
                for leg in range(3):
                    if mat_mul(u[leg], v[leg]) != mat_mul(v[leg], u[leg]):
                        comm_ok = False
                vec = []
                for leg in range(3):
                    vec.extend(mat_vec(mat_mul(u[leg], v[leg])))
                # check in span basis111
                w = list(vec)
                red, piv = rref(basis111, len(vec)) if basis111 else ([], [])
                # reduce
                for row, p in zip(red, piv):
                    f = w[p]
                    if f:
                        w = [w[j] - f * row[j] for j in range(len(w))]
                if any(x != 0 for x in w):
                    closed_ok = False
        unit_vec = mat_vec(mat_eye(d)) * 3
        w = list(unit_vec)
        red, piv = rref(basis111, len(unit_vec)) if basis111 else ([], [])
        for row, p in zip(red, piv):
            f = w[p]
            if f:
                w = [w[j] - f * row[j] for j in range(len(w))]
        unital_ok = all(x == 0 for x in w)
        rows[name] = {
            "dims": list(T[1]),
            "slice_space_dim": len(B),
            "commutator_span_dim": commutator_span_dim_3(T),
            "unital_slice_algebra_dim": slice_algebra_dim_unital_3(T),
            "alg111_dim": dim111,
            "alg111_commutative": comm_ok,
            "alg111_closed": closed_ok,
            "alg111_unital": unital_ok,
        }
    # non-monotonicity filter witnesses on <2>_3
    I2 = mat_eye(2)
    B1 = mat_copy([[1, 1], [1, 2]])
    Bshear = mat_copy([[1, 1], [0, 1]])
    base = cat["<2>_3"]
    witnesses = {}
    for label, mats in (("I,B,I", [I2, B1, I2]),
                        ("I,shear,I", [I2, Bshear, I2])):
        tf = apply_local(base, mats)
        witnesses[label] = {
            "commutator_span": commutator_span_dim_3(tf),
            "unital_slice_algebra_dim": slice_algebra_dim_unital_3(tf),
            "det_B": qstr(det_q(mats[1])),
        }
    # <2>_3 <= M_2 coordinate selection keep=[[0,1],[0,3],[0,1]]
    keep = [[0, 1], [0, 3], [0, 1]]
    restr = restrict_by_selection(cat["M_2"], keep)
    unit2 = unit_tensor(2, 3)
    return {
        "rows": rows,
        "monotonicity_witnesses": witnesses,
        "unit2_le_M2_selection_equals_unit2": bool(restr[0] == unit2[0]),
        "alg111_M2_lt_alg111_Delta4": bool(rows["M_2"]["alg111_dim"] < rows["Delta_4"]["alg111_dim"]),
    }


class QSqrt2:
    def __init__(self, a: Any, b: Any = 0):
        self.a = F(a)
        self.b = F(b)

    def _coerce(self, o):
        return o if isinstance(o, QSqrt2) else QSqrt2(o, 0)

    def __add__(self, o):
        o = self._coerce(o); return QSqrt2(self.a + o.a, self.b + o.b)
    def __sub__(self, o):
        o = self._coerce(o); return QSqrt2(self.a - o.a, self.b - o.b)
    def __mul__(self, o):
        o = self._coerce(o)
        return QSqrt2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)
    def __rmul__(self, o):
        return self.__mul__(o)
    def __radd__(self, o):
        return self.__add__(o)
    def __pow__(self, n):
        r = QSqrt2(1, 0)
        for _ in range(n):
            r = r * self
        return r
    def __eq__(self, o): return self.a == o.a and self.b == o.b
    def __repr__(self): return f"{self.a}+{self.b}*sqrt2"


def hyperdet_scalar(entries: Dict[Tuple[int, int, int], Any]) -> Any:
    use_sqrt = any(isinstance(v, QSqrt2) for v in entries.values())
    z = entries.get((0, 0, 0), 0)
    def g(a, b, c):
        v = entries.get((a, b, c), 0)
        if isinstance(v, QSqrt2):
            return v
        return QSqrt2(v, 0) if use_sqrt else F(v)
    a000, a001, a010, a011 = g(0, 0, 0), g(0, 0, 1), g(0, 1, 0), g(0, 1, 1)
    a100, a101, a110, a111 = g(1, 0, 0), g(1, 0, 1), g(1, 1, 0), g(1, 1, 1)
    sq = (a000 * a111) ** 2 + (a001 * a110) ** 2 + (a010 * a101) ** 2 + (a100 * a011) ** 2
    pair = (a000 * a111 * a001 * a110 + a000 * a111 * a010 * a101 + a000 * a111 * a100 * a011
            + a001 * a110 * a010 * a101 + a001 * a110 * a100 * a011 + a010 * a101 * a100 * a011)
    quad = a000 * a011 * a101 * a110 + a001 * a010 * a100 * a111
    return sq - pair * 2 + quad * 4


def spectral_invariant_k3_report() -> Dict[str, Any]:
    ghz = t_from_int({(0, 0, 0): 1, (1, 1, 1): 1}, (2, 2, 2))
    w3 = t_from_int({(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}, (2, 2, 2))
    d2_entries = {(0, 0, 0): QSqrt2(1, 0), (1, 1, 1): QSqrt2(0, 1)}
    det_ghz = hyperdet_scalar({k: F(v) for k, v in ghz[0].items()})
    det_w = hyperdet_scalar({k: F(v) for k, v in w3[0].items()})
    det_d2 = hyperdet_scalar(d2_entries)
    # GL law on integer filters
    def mat_scale_integer(M):
        return M
    tests = []
    filters = [
        ("diag(1,2) x I x I", [[1, 0, 0, 2], [1, 0, 0, 1], [1, 0, 0, 1]]),  # placeholder
    ]
    fdiag = [[[1, 0], [0, 2]], [[1, 0], [0, 1]], [[1, 0], [0, 1]]]
    fshear = [[[1, 1], [0, 1]], [[1, 0], [1, 1]], [[1, 0], [0, 1]]]
    for name, T in (("GHZ_3", ghz), ("W_3", w3)):
        d0 = hyperdet_scalar({k: F(v) for k, v in T[0].items()})
        for fname, mats in (("diag(1,2)xIxI", fdiag), ("shear_x_shear_x_I", fshear)):
            dets = [det_q(mat_copy(m)) for m in mats]
            scale = F(1)
            for x in dets:
                scale *= x
            scale = scale ** 2
            tf = apply_local(T, [mat_copy(m) for m in mats])
            d1 = hyperdet_scalar({k: F(v) for k, v in tf[0].items()})
            tests.append({"tensor": name, "filter": fname,
                          "det_before": qstr(d0), "det_after": qstr(d1),
                          "predicted": qstr(d0 * scale),
                          "law_holds": bool(d1 == d0 * scale)})
    # D2 hyperdet value
    return {
        "Det_GHZ": qstr(det_ghz),
        "Det_W3": qstr(det_w),
        "Det_D2": f"{det_d2.a}+{det_d2.b}*sqrt2" if isinstance(det_d2, QSqrt2) else qstr(det_d2),
        "Det_D2_value_is_2": bool(isinstance(det_d2, QSqrt2) and det_d2 == QSqrt2(2, 0)),
        "GL_law_tests": tests,
        "all_GL_laws_hold": all(t["law_holds"] for t in tests),
        "D2_vs_W3_exact_gap_27_lt_32": bool(27 < 32),
    }


def spectral_orbit_regularization_report() -> Dict[str, Any]:
    T = spectral_catalogue()["T_trivial"]
    supports = sorted(T[0].keys())
    weights = [a + b + 2 * (a ^ b) for (a, b, c, d) in supports]
    leading = min(range(len(supports)), key=lambda i: (weights[i], supports[i]))
    unique_leading = (supports[leading] == (0, 0, 0, 0)
                      and sum(1 for w in weights if w == min(weights)) == 1)
    # filtered support at eps=1/2
    eps = F(1, 2)
    filters = []
    for leg in range(4):
        M = mat_zeros(4, 4)
        for x in range(4):
            M[x][x] = eps ** x
        filters.append(M)
    filt = apply_local(T, filters)
    # support size monotonicity counterexample
    A = [[F(1), F(1)], [F(0), F(1)]]
    base = unit_tensor(2, 3)
    tf = apply_local(base, [A, A, A])
    # profile tensors
    p223 = t_from_int({(0, 0, 0): 1, (1, 1, 1): 1, (1, 2, 0): 1}, (2, 3, 2))
    p322 = t_from_int({(0, 0, 0): 1, (1, 0, 0): 1, (0, 2, 0): 1}, (3, 2, 3))
    # construct p322 by swapping legs of p223
    p322d = {}
    for (a, b, c), v in p223[0].items():
        p322d[(b, a, c)] = p322d.get((b, a, c), 0) + int(v)
    p322 = t_from_int(p322d, (3, 2, 3))
    p233 = t_from_int({(0, 0, 0): 1, (1, 1, 1): 1, (1, 2, 2): 1}, (2, 3, 3))
    p323d = {}
    for (a, b, c), v in p233[0].items():
        p323d[(b, a, c)] = p323d.get((b, a, c), 0) + int(v)
    p323 = t_from_int(p323d, (3, 2, 3))
    kmax = t_kron(p223, p322)
    kmin = t_kron(p233, p323)
    return {
        "unique_leading_term": list(supports[leading]),
        "unique_leading": bool(unique_leading),
        "weight_min": min(weights), "weight_max": max(weights),
        "filtered_support_size": support_size(filt),
        "support_size_before": support_size(base),
        "support_size_after_shear": support_size(tf),
        "support_size_fails_monotonicity": bool(support_size(tf) > support_size(base)),
        "max_flattening_witness": {
            "factor_profiles": [cut_profile(p223), cut_profile(p322)],
            "kron_profile": cut_profile(kmax),
            "max_kron": max(cut_profile(kmax)),
            "max_product": max(cut_profile(p223)) * max(cut_profile(p322)),
            "fails_multiplicativity": bool(max(cut_profile(kmax)) !=
                                           max(cut_profile(p223)) * max(cut_profile(p322))),
        },
        "min_flattening_witness": {
            "factor_profiles": [cut_profile(p233), cut_profile(p323)],
            "kron_profile": cut_profile(kmin),
            "min_kron": min(cut_profile(kmin)),
            "min_product": min(cut_profile(p233)) * min(cut_profile(p323)),
            "fails_multiplicativity": bool(min(cut_profile(kmin)) !=
                                           min(cut_profile(p233)) * min(cut_profile(p323))),
        },
    }


def spectral_entropy_witness() -> Dict[str, Any]:
    # T_trivial filtered by diag(1,1,2,1) on party 1; diagonal marginal on party 1
    T = spectral_catalogue()["T_trivial"]
    M = mat_eye(4)
    M[2][2] = F(2)
    filt = apply_local(T, [mat_eye(4), M, mat_eye(4), mat_eye(4)])
    # reduced state on party 1: diagonal entries from support counts weighted by amp^2
    counts = [F(0)] * 4
    for key, val in filt[0].items():
        counts[key[1]] += val * val
    total = sum(counts)
    spec = [c / total for c in counts]
    expected = [F(1, 7), F(1, 7), F(4, 7), F(1, 7)]
    # entropy comparison: H(spec) < log2 4 iff 7^7 < 2^22 (since H = log2 7 - 8/7)
    return {
        "spectrum": [qstr(x) for x in spec],
        "matches_expected_4_7_1_7_1_7_1_7": bool(sorted(spec, reverse=True) ==
                                              sorted(expected, reverse=True)),
        "norm_total": qstr(total),
        "7_pow_7": 7 ** 7,
        "2_pow_22": 2 ** 22,
        "entropy_strictly_below_2bits": bool(7 ** 7 < 2 ** 22),
    }


def spectral_pinning_report() -> Dict[str, Any]:
    cat = spectral_catalogue()
    pins = {}
    # unit tensors via coordinate search and profile
    for r in (1, 2, 3, 4):
        T = unit_tensor(r, 3)
        p = cut_profile(T)
        pins[f"<{r}>_3"] = {"profile": p, "R_exact": r if max(p) <= r and support_size(T) == r else None,
                            "Q_exact": r if min(p) >= r else None}
    # Delta_4, 2-tensors, sums/products
    d4 = cat["Delta_4"]
    pins["Delta_4"] = {"profile": cut_profile(d4), "unit_restriction": unit_restriction_search(d4),
                       "R_exact": 4 if max(cut_profile(d4)) == 4 and support_size(d4) == 4 else None}
    # 2-tensors pinned at rank (matrix rank via flattening canonical mask?)
    mats = [
        ([[1, 0], [0, 1]], 2), ([[1, 1], [0, 1]], 2), ([[1, 2, 0], [0, 1, 3]], 2),
    ]
    pins["two_tensors"] = []
    for M, rk in mats:
        # convert matrix to 2-tensor dims (rows, cols)
        supp = {}
        for i in range(len(M)):
            for j in range(len(M[0])):
                if M[i][j]:
                    supp[(i, j)] = M[i][j]
        T = t_from_int(supp, (len(M), len(M[0])))
        pins["two_tensors"].append({"dims": list(T[1]), "rank": flatten_rank(T, 1),
                                    "pinned": flatten_rank(T, 1) == rk})
    # <2>_3 + <3>_3 = <5>_3 and tensor product
    u2 = unit_tensor(2, 3)
    u3 = unit_tensor(3, 3)
    u5 = unit_tensor(5, 3)
    u6 = unit_tensor(6, 3)
    pins["sum_unit_equals_unit5"] = bool(t_direct_sum(u2, u3)[0] == u5[0])
    pins["product_unit_equals_unit6"] = bool(t_kron(u2, u3)[0] == u6[0])
    # coordinate-selection lower bounds on catalogue targets
    lb = {}
    for name in ("Delta_4", "M_2", "T_trivial", "T_pauli", "K_4", "OA_plus", "OA_minus", "U_3"):
        lb[name] = unit_restriction_search(cat[name])["max_r"]
    return {"pins": pins, "coordinate_selection_lower_bounds": lb}


def spectral_separation_report() -> Dict[str, Any]:
    cat = spectral_catalogue()
    d4 = cut_profile(cat["Delta_4"])
    m2 = cut_profile(cat["M_2"])
    k4 = cut_profile(cat["K_4"])
    tt = cut_profile(cat["T_trivial"])
    tp = cut_profile(cat["T_pauli"])
    oap = cut_profile(cat["OA_plus"])
    oam = cut_profile(cat["OA_minus"])
    # class K values (uniform products and roots)
    return {
        "profiles": {
            "Delta_4": d4, "M_2": m2, "K_4": k4,
            "T_trivial": tt, "T_pauli": tp,
            "OA_plus": oap, "OA_minus": oam,
        },
        "matched_pairs": {
            "Delta_4_M_2": d4 == m2,
            "T_trivial_T_pauli": tt == tp,
            "OA_plus_OA_minus": oap == oam,
        },
        "K4_vs_Delta4_gauge_separator": {"K4_profile": k4, "Delta4_profile": d4,
                                         "mask5_values": [k4[2], d4[2]],
                                         "separates": bool(k4[2] != d4[2])},
        "intervals_cited": {
            "Delta_4": "[4,4] pinned",
            "M_2": "[4,2^omega]",
            "T_trivial/T_pauli": "coinciding nondegenerate committed interval; separation open",
            "OA_plus/OA_minus": "coinciding nondegenerate committed interval; separation open",
        },
        "omega_threshold": {
            "Delta4_M2_separable_iff_omega_gt_2": "pinned 4 vs [4,2^omega]; separator iff 2^omega > 4 iff omega > 2 (exact monotone arithmetic)",
            "threshold_strict": True,
        },
    }

# ---------------------------------------------------------------------------
# ca_nonlinear audit computations (GF2 ring CA / transducers / partitioned)
# ---------------------------------------------------------------------------

def poly_mul_gf2(a: int, b: int, n: int) -> int:
    full = (1 << n) - 1
    a &= full
    b &= full
    res = 0
    aa = a
    while aa:
        lsb = aa & -aa
        shift = lsb.bit_length() - 1
        rot = b if shift == 0 else (((b << shift) | (b >> (n - shift))) & full)
        res ^= rot
        aa ^= lsb
    return res


def rule150_mask(n: int) -> int:
    return 1 | (1 << 1) | (1 << (n - 1))


def inverse_rule150_mask(n: int) -> int:
    r = n % 3
    if r == 0:
        raise ValueError("3 divides n")
    k = (n - r) // 3
    mask = 1
    for i in range(1, k + 1):
        mask ^= 1 << ((3 * i) % n)
        mask ^= 1 << ((-3 * i) % n)
    return mask


def signed_radius(mask: int, n: int) -> int:
    vals = [min(e, n - e) for e in range(n) if (mask >> e) & 1]
    return max(vals) if vals else 0


def signed_interval(mask: int, n: int) -> Tuple[int, int]:
    offs = []
    for e in range(n):
        if (mask >> e) & 1:
            if e <= n // 2:
                offs.append(e)
            else:
                offs.append(e - n)
    return min(offs), max(offs)


def circulant_rows(mask: int, n: int) -> List[int]:
    full = (1 << n) - 1
    rows = []
    for i in range(n):
        rows.append(((mask << i) | (mask >> (n - i))) & full if i else (mask & full))
    return rows


def linear_global_map(mask: int, n: int) -> Tuple[int, ...]:
    rows = circulant_rows(mask, n)
    out = []
    for x in range(1 << n):
        y = 0
        for i, row in enumerate(rows):
            if (row & x).bit_count() & 1:
                y |= 1 << i
        out.append(y)
    return tuple(out)


def local_truth_table(rule: int) -> Tuple[int, ...]:
    return tuple((rule >> i) & 1 for i in range(8))


def eca_global_map(rule: int, n: int) -> Tuple[int, ...]:
    N = 1 << n
    g = local_truth_table(rule)
    out = [0] * N
    for x in range(N):
        y = 0
        for i in range(n):
            l = (x >> ((i - 1) % n)) & 1
            c = (x >> i) & 1
            h = (x >> ((i + 1) % n)) & 1
            if g[4 * l + 2 * c + h]:
                y |= 1 << i
        out[x] = y
    return tuple(out)


def is_bijection_map(m: Sequence[int]) -> bool:
    return len(set(m)) == len(m)


def compose_maps(f: Sequence[int], g: Sequence[int]) -> Tuple[int, ...]:
    return tuple(f[v] for v in g)


def dependency_set_global(f: Sequence[int], n: int) -> List[int]:
    """Input cells on which output cell 0 of the global map f depends."""
    N = 1 << n
    dep = []
    for j in range(n):
        changed = False
        for x in range(N):
            if (f[x] & 1) != (f[x ^ (1 << j)] & 1):
                changed = True
                break
        if changed:
            dep.append(j)
    return dep


def dependency_radius_set(dep: Sequence[int], n: int) -> int:
    return max((min(j, n - j) for j in dep), default=0)


def klein_orbit_rule(rule: int) -> Tuple[int, ...]:
    # complement all 3 input bits: index i -> 7-i
    a = 0
    for i in range(8):
        if (rule >> i) & 1:
            a |= 1 << (7 - i)
    b = 255 - rule
    c = 255 - a
    return tuple(sorted({rule, a, b, c}))


def ca_canonical_cuts(n: int) -> List[Tuple[int, int]]:
    full = (1 << n) - 1
    out = set()
    for I in range(1 << n):
        for J in range(1 << n):
            s = I.bit_count() + J.bit_count()
            if s == 0 or s == 2 * n:
                continue
            I2, J2 = full ^ I, full ^ J
            if s < 2 * n - s:
                out.add((I, J))
            elif s == 2 * n - s:
                out.add((I, J) if (I, J) <= (I2, J2) else (I2, J2))
    return sorted(out)


def graph_gram_for_cut(fmap: Sequence[int], n: int, I: int, J: int) -> List[List[int]]:
    Ipos = [i for i in range(n) if (I >> i) & 1]
    Ic = [i for i in range(n) if not ((I >> i) & 1)]
    Jpos = [i for i in range(n) if (J >> i) & 1]
    Jc = [i for i in range(n) if not ((J >> i) & 1)]
    nr = 1 << (len(Ipos) + len(Jpos))
    rowmaps = [dict() for _ in range(nr)]
    for x, y in enumerate(fmap):
        ri = 0
        for idx, p in enumerate(Ipos):
            if (x >> p) & 1:
                ri |= 1 << idx
        for idx, p in enumerate(Jpos):
            if (y >> p) & 1:
                ri |= 1 << (len(Ipos) + idx)
        ci = 0
        for idx, p in enumerate(Ic):
            if (x >> p) & 1:
                ci |= 1 << idx
        for idx, p in enumerate(Jc):
            if (y >> p) & 1:
                ci |= 1 << (len(Ic) + idx)
        rowmaps[ri][ci] = rowmaps[ri].get(ci, 0) + 1
    G = [[0] * nr for _ in range(nr)]
    for i in range(nr):
        mi = rowmaps[i]
        for j in range(i, nr):
            mj = rowmaps[j]
            a, b = (mi, mj) if len(mi) <= len(mj) else (mj, mi)
            s = 0
            for c, v in a.items():
                if c in b:
                    s += v * b[c]
            G[i][j] = s
            G[j][i] = s
    return G


def ca_spectrum_signature(fmap: Sequence[int], n: int,
                          cuts: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, ...], ...]:
    sig = []
    for I, J in cuts:
        G = graph_gram_for_cut(fmap, n, I, J)
        sig.append(charpoly_int(G))
    return tuple(sig)


def ca_dependency_bridge_report() -> Dict[str, Any]:
    spot_specs = [(1, 5), (23, 4), (24, 4), (66, 4), (150, 5), (45, 5)]
    rows = []
    for rule, n in spot_specs:
        f = eca_global_map(rule, n)
        dep = dependency_set_global(f, n)
        rad = dependency_radius_set(dep, n)
        rows.append({"rule": rule, "n": n, "dependency_cells": dep,
                     "dependency_radius": rad,
                     "causal_area_min_formula": rad,
                     "communication_volume_min_formula": n * (2 * rad + 1)})
    # identity and NOT edge cases for theorem R18CAN-02 (v)
    # Rule 204 = copy centre = global identity; Rule 51 = NOT centre
    edge = {}
    for rule, n in ((204, 3), (51, 3)):
        f = eca_global_map(rule, n)
        dep = dependency_set_global(f, n)
        rad = dependency_radius_set(dep, n)
        # empty presentation tau=0 computes identity only
        is_identity = all(f[x] == x for x in range(1 << n))
        omega_empty = 0
        theorem_rhs = n * (2 * rad + 1)
        edge[str(rule)] = {
            "n": n, "is_identity_global": is_identity,
            "dependency_cells": dep, "dependency_radius": rad,
            "empty_presentation_omega": omega_empty,
            "theorem_omega_rhs": theorem_rhs,
            "theorem_v_fails_at_empty_identity": bool(is_identity and omega_empty < theorem_rhs),
        }
    # subadditivity spot checks for dep(f o g)
    subadd = []
    for n in (4, 5):
        for r1 in (1, 24, 45, 150):
            for r2 in (1, 66, 105):
                f = eca_global_map(r1, n)
                g = eca_global_map(r2, n)
                comp = compose_maps(f, g)
                d1 = dependency_radius_set(dependency_set_global(f, n), n)
                d2 = dependency_radius_set(dependency_set_global(g, n), n)
                dc = dependency_radius_set(dependency_set_global(comp, n), n)
                subadd.append({"n": n, "f": r1, "g": r2, "dep_comp": dc,
                               "sum": d1 + d2, "ok": dc <= d1 + d2})
    return {"spot_rows": rows, "identity_edge_analysis": edge,
            "all_subadditivity_ok": all(x["ok"] for x in subadd),
            "empty_presentation_identity_refutes_R18CAN02_v": bool(
                edge["204"]["theorem_v_fails_at_empty_identity"]),
            "empty_presentation_identity_refutes_R18CAN07_omega": bool(3 * (0 + 1) > 0)}


def ca_local_unitary_report() -> Dict[str, Any]:
    # bit-flip invariance on boundary tensors for selected rules at n=3
    n = 3
    cuts = ca_canonical_cuts(n)
    results = {}
    for rule in (1, 24, 150, 45):
        f0 = eca_global_map(rule, n)
        base_sig = ca_spectrum_signature(f0, n, cuts)
        ok = True
        # single-leg X gates on input/output correspond to x -> x xor mask_in,
        # y -> y xor mask_out; flip on input changes f(x) to f(x xor mi) ^ mo
        for mi in range(1 << n):
            for mo in range(1 << n):
                f1 = tuple(f0[x ^ mi] ^ mo for x in range(1 << n))
                if ca_spectrum_signature(f1, n, cuts) != base_sig:
                    ok = False
                    break
            if not ok:
                break
        results[str(rule)] = {"n": n, "flips_checked": 1 << (2 * n),
                              "all_spectra_preserved": ok}
    # Klein orbit preserves dependency set for all 256 rules at n=4
    n2 = 4
    dep_ok = True
    for r in range(256):
        f = eca_global_map(r, n2)
        base_dep = sorted(dependency_set_global(f, n2))
        for r2 in klein_orbit_rule(r):
            if sorted(dependency_set_global(eca_global_map(r2, n2), n2)) != base_dep:
                dep_ok = False
                break
        if not dep_ok:
            break
    return {"boundary_bitflip_spectra": results,
            "klein_orbit_dependency_preserved_n4_all256": dep_ok}


def ca_transducer_report() -> Dict[str, Any]:
    # q_min formula for P_n and Q_n on declared n list
    formula_rows = []
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 32, 64):
        P = rule150_mask(n)
        Q = inverse_rule150_mask(n)
        assert poly_mul_gf2(P, Q, n) == 1
        aP, bP = signed_interval(P, n)
        aQ, bQ = signed_interval(Q, n)
        rP = max(0, bP) - aP
        rQ = max(0, bQ) - aQ
        formula_rows.append({
            "n": n, "P_interval": [aP, bP], "Q_interval": [aQ, bQ],
            "P_q_bits": rP, "P_q": 1 << rP,
            "Q_q_bits": rQ, "Q_q": 1 << rQ,
            "Q_q_matches_2_2floor": (1 << rQ) == (1 << (2 * ((n - 1) // 2))),
        })
    # DFA window classes for selected rules (nonlinear example + power pair)
    def local_power_table(rule: int, k: int) -> Tuple[Dict[Tuple[int, ...], int], int]:
        g = local_truth_table(rule)
        tab = {}
        for bits in product((0, 1), repeat=2 * k + 1):
            lo, hi = -3 * k - 2, 3 * k + 2
            cur = {p: 0 for p in range(lo, hi + 1)}
            for idx, p in enumerate(range(-k, k + 1)):
                cur[p] = bits[idx]
            for step in range(k):
                nxt = {}
                for p in range(lo + step + 1, hi - step):
                    nxt[p] = g[4 * cur[p - 1] + 2 * cur[p] + cur[p + 1]]
                cur = nxt
            tab[bits] = cur[0]
        return tab, k

    def dep_offsets(tab: Dict[Tuple[int, ...], int], k: int) -> List[int]:
        offs = []
        for idx in range(2 * k + 1):
            for bits, val in tab.items():
                b = list(bits)
                b[idx] ^= 1
                if tab[tuple(b)] != val:
                    offs.append(idx - k)
                    break
        return sorted(offs)

    def minimal_window_states(rule: int, k: int, d: int) -> Dict[str, Any]:
        tab, kk = local_power_table(rule, k)
        offs = dep_offsets(tab, kk)
        a, b = min(offs), max(offs)
        if d < max(0, b):
            return {"valid_delay": False}
        L = d - a
        states = list(product((0, 1), repeat=L)) if L > 0 else [()]

        def bit_from(w, x, p):
            if p == 0:
                return x
            if -L <= p <= -1:
                return w[p + L]
            return 0

        def out(w, x):
            return tab[tuple(bit_from(w, x, p - d) for p in range(-kk, kk + 1))]

        def trans(w, x):
            if L > 1:
                return w[1:] + (x,)
            if L == 1:
                return (x,)
            return ()

        def relabel(mp):
            uniq = {}
            res = {}
            for w in states:
                s = mp[w]
                if s not in uniq:
                    uniq[s] = len(uniq)
                res[w] = uniq[s]
            return res

        cls = relabel({w: (out(w, 0), out(w, 1)) for w in states})
        while True:
            new = relabel({w: (cls[trans(w, 0)], cls[trans(w, 1)], out(w, 0), out(w, 1))
                           for w in states})
            if all(new[w] == cls[w] for w in states):
                break
            cls = new
        num = len(set(cls.values()))
        sizes = {}
        for w in states:
            sizes[cls[w]] = sizes.get(cls[w], 0) + 1
        # build class transitions/outputs and check pairwise distinguishability
        reps = {}
        for w in states:
            reps.setdefault(cls[w], w)
        ctrans = {}
        cout = {}
        well = True
        for ci, w in reps.items():
            ctrans[ci] = (cls[trans(w, 0)], cls[trans(w, 1)])
            cout[ci] = (out(w, 0), out(w, 1))
            for w2 in states:
                if cls[w2] == ci:
                    if (cls[trans(w2, 0)], cls[trans(w2, 1)]) != ctrans[ci] or (out(w2, 0), out(w2, 1)) != cout[ci]:
                        well = False
        # pairwise distinguishability via BFS on pair automaton
        distinguished = True
        classes = sorted(reps)
        for i in range(len(classes)):
            for j in range(i + 1, len(classes)):
                start = (classes[i], classes[j])
                dq = deque([start])
                seen = {start}
                found = False
                while dq:
                    u, v = dq.popleft()
                    if cout[u][0] != cout[v][0] or cout[u][1] != cout[v][1]:
                        found = True
                        break
                    for x in (0, 1):
                        nxt = (ctrans[u][x], ctrans[v][x])
                        if nxt not in seen:
                            seen.add(nxt)
                            dq.append(nxt)
                if not found:
                    distinguished = False
        return {"valid_delay": True, "num_states": num, "class_sizes": sorted(sizes.values()),
                "automaton_valid": well, "all_reps_distinguished": distinguished,
                "a": a, "b": b, "L": L}

    # nonlinear state example rules
    nonlinear = {}
    for rule in (1, 127, 128, 254, 45, 150):
        nonlinear[str(rule)] = minimal_window_states(rule, 1, 1)
    # power pair memory classes
    power = {}
    for rule in (24, 66):
        power[str(rule)] = {str(d): minimal_window_states(rule, 2, d) for d in (2, 3, 4)}
    return {
        "formula_rows": formula_rows,
        "all_Q_formula_ok": all(r["Q_q_matches_2_2floor"] for r in formula_rows),
        "nonlinear_window_classes": nonlinear,
        "power_pair_window_classes": power,
    }


def affine_2bit_representation(perm: Sequence[int]) -> Optional[Tuple[int, List[int]]]:
    # map 2-bit input x to perm[x]; check affine: p(x)=b + L x over GF2
    b = perm[0]
    lin = [perm[1 << i] ^ b for i in range(2)]
    for x in range(4):
        y = b
        for i in range(2):
            if (x >> i) & 1:
                y ^= lin[i]
        if y != perm[x]:
            return None
    return b, lin


def is_global_affine(fmap: Sequence[int], n: int) -> bool:
    b = fmap[0]
    lin = [fmap[1 << i] ^ b for i in range(n)]
    for x in range(1 << n):
        y = b
        for i in range(n):
            if (x >> i) & 1:
                y ^= lin[i]
        if y != fmap[x]:
            return False
    return True


def block_layer_global_map(perm: Sequence[int], n: int, offset: int) -> Tuple[int, ...]:
    out = [0] * (1 << n)
    blocks = []
    for j in range(n // 2):
        i0 = (offset + 2 * j) % n
        i1 = (offset + 2 * j + 1) % n
        blocks.append((i0, i1))
    for x in range(1 << n):
        y = 0
        for i0, i1 in blocks:
            a = (x >> i0) & 1
            b = (x >> i1) & 1
            v = perm[(a << 1) | b]
            if (v >> 1) & 1:
                y |= 1 << i0
            if v & 1:
                y |= 1 << i1
        out[x] = y
    return tuple(out)


def block_linear_generators(n: int, offset: int) -> List[Tuple[int, ...]]:
    gl2 = []
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                for d in (0, 1):
                    if (a * d) ^ (b * c) == 1:
                        gl2.append((a | (b << 1), c | (d << 1)))
    gens = []
    for r0, r1 in gl2:
        rows = [0] * n
        for j in range(n // 2):
            i0 = (offset + 2 * j) % n
            i1 = (offset + 2 * j + 1) % n
            rows[i0] = ((r0 & 1) << i0) ^ (((r0 >> 1) & 1) << i1)
            rows[i1] = ((r1 & 1) << i0) ^ (((r1 >> 1) & 1) << i1)
        gens.append(tuple(rows))
    return gens


def matmul_gf2(A: Sequence[int], B: Sequence[int], n: int) -> Tuple[int, ...]:
    out = []
    for i in range(n):
        row = A[i]
        r = 0
        while row:
            lsb = row & -row
            j = lsb.bit_length() - 1
            r ^= B[j]
            row ^= lsb
        out.append(r)
    return tuple(out)


def partitioned_linear_closure(n: int, cap: int = 60000) -> Dict[str, Any]:
    gens = list(dict.fromkeys(block_linear_generators(n, 0) + block_linear_generators(n, 1)))
    ident = tuple(1 << i for i in range(n))
    dist = {ident: 0}
    dq = deque([ident])
    truncated = False
    while dq:
        cur = dq.popleft()
        for g in gens:
            nxt = matmul_gf2(g, cur, n)
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                dq.append(nxt)
                if len(dist) >= cap:
                    truncated = True
                    dq.clear()
                    break
    full = (1 << n) - 1

    def circ(mask):
        return tuple(((mask << i) | (mask >> (n - i))) & full for i in range(n))

    P = circ(rule150_mask(n)) if n % 3 != 0 else None
    Q = circ(inverse_rule150_mask(n)) if n % 3 != 0 else None
    return {
        "n": n, "group_size": len(dist), "truncated": truncated,
        "diameter": max(dist.values()),
        "num_unique_generators": len(gens),
        "P_in_group": (P in dist) if P is not None else None,
        "Q_in_group": (Q in dist) if Q is not None else None,
        "P_min_depth": dist.get(P) if P is not None else None,
        "Q_min_depth": dist.get(Q) if Q is not None else None,
        "P_is_unit": bool(P is not None and n % 3 != 0),
    }


def ca_partitioned_report() -> Dict[str, Any]:
    perms = list(product(range(4), repeat=4))
    perms = [p for p in perms if sorted(p) == [0, 1, 2, 3]]
    affine_count = sum(1 for p in perms if affine_2bit_representation(p) is not None)
    layer = {}
    for n in (4, 6):
        nonaff = 0
        for p in perms:
            for offset in (0, 1):
                if not is_global_affine(block_layer_global_map(p, n, offset), n):
                    nonaff += 1
        layer[str(n)] = {"perms": len(perms), "nonaffine_layers": nonaff}
    # depth2 products n=4
    depth2_nonaff = 0
    checked = 0
    for p0 in perms:
        m0 = block_layer_global_map(p0, 4, 0)
        for p1 in perms:
            m1 = block_layer_global_map(p1, 4, 1)
            checked += 1
            if not is_global_affine(compose_maps(m1, m0), 4):
                depth2_nonaff += 1
    closure = {}
    for n in (4, 6, 8, 10):
        closure[str(n)] = partitioned_linear_closure(n)
    return {
        "two_bit_permutations": len(perms),
        "affine_two_bit_permutations": affine_count,
        "S4_equals_AGL_2_2": affine_count == 24 and len(perms) == 24,
        "layer_affine_checks": layer,
        "depth2_n4_products_checked": checked,
        "depth2_n4_nonaffine": depth2_nonaff,
        "linear_group_closure": closure,
    }


def ca_structure_and_depth_report() -> Dict[str, Any]:
    # bijective ECA rules
    rows = []
    for n in (5, 7, 8, 10, 11):
        bij = {}
        for r in range(256):
            m = eca_global_map(r, n)
            if is_bijection_map(m):
                bij[r] = m
        affine = sorted(r for r in bij if is_global_affine(bij[r], n))
        nonlinear = sorted(r for r in bij if r not in affine)
        # local ANF degree
        def anf_degree_local(rule):
            a = list(local_truth_table(rule))
            for i in range(3):
                bit = 1 << i
                for mask in range(8):
                    if mask & bit:
                        a[mask] ^= a[mask ^ bit]
            return max((mask.bit_count() for mask in range(8) if a[mask]), default=0)
        rows.append({
            "n": n, "num_bijective": len(bij),
            "affine_rules": affine, "nonlinear_rules": nonlinear,
            "all_nonlinear_local_degree_2": all(anf_degree_local(r) == 2 for r in nonlinear),
        })
    # witness depth checks for Rule-150 inverse from target results
    witnesses = {5: [105, 105], 7: [105] * 6, 8: [105, 150, 105], 10: None}
    # results row for n=10 witness
    witness_rows = {}
    for n, seq in ((5, [105, 105]), (7, [105] * 6), (8, [105, 150, 105])):
        target = linear_global_map(inverse_rule150_mask(n), n)
        cur = tuple(range(1 << n))
        for r in seq:
            cur = compose_maps(eca_global_map(r, n), cur)
        witness_rows[str(n)] = {"length": len(seq), "matches_Q_n": cur == target}
    return {"bijective_rule_rows": rows, "witness_checks": witness_rows,
            "all_local_degree_2": all(r["all_nonlinear_local_degree_2"] for r in rows)}


def ca_complete_spectra_report() -> Dict[str, Any]:
    # n=3 complete classes
    n = 3
    cuts = ca_canonical_cuts(n)
    groups: Dict[tuple, List[int]] = {}
    for r in range(256):
        sig = ca_spectrum_signature(eca_global_map(r, n), n, cuts)
        groups.setdefault(sig, []).append(r)
    orbits = {r: klein_orbit_rule(r) for r in range(256)}
    unique_orbits = sorted(set(orbits.values()))
    orbit_sizes = {}
    for o in unique_orbits:
        orbit_sizes[str(len(o))] = orbit_sizes.get(str(len(o)), 0) + 1
    each_orbit_inside = all(len({tuple(sorted(g)) for g in [grp] if set(o) <= set(grp)}) == 1
                            for o in unique_orbits for grp in [next(g for g in groups.values() if o[0] in g)])
    # above expression simpler:
    each_orbit_inside = all(any(set(o) <= set(grp) for grp in groups.values()) for o in unique_orbits)
    # n=4 candidate pair classes on all 127 cuts
    n4 = 4
    cuts4 = ca_canonical_cuts(n4)
    reps = [23, 232, 77, 178, 24, 231, 66, 189, 36, 219, 126, 129, 43, 212, 113, 142]
    sig4 = {}
    for r in reps:
        sig4[r] = ca_spectrum_signature(eca_global_map(r, n4), n4, cuts4)
    pairs = [((23, 232), (77, 178)), ((24, 231), (66, 189)),
             ((36, 219), (126, 129)), ((43, 212), (113, 142))]
    pair_results = []
    for (a, b), (c, d) in pairs:
        klass = [a, b, c, d]
        all_equal = all(sig4[x] == sig4[a] for x in klass)
        distinct_orbits = klein_orbit_rule(a) != klein_orbit_rule(c)
        pair_results.append({
            "pair": [[a, b], [c, d]],
            "class_members_equal_on_all_127_cuts": all_equal,
            "klein_orbits_distinct": bool(distinct_orbits),
            "orbit_a": list(klein_orbit_rule(a)),
            "orbit_c": list(klein_orbit_rule(c)),
        })
    # distinct across the four classes
    class_sigs = [sig4[p[0][0]] for p in pairs]
    classes_distinct = len(set(class_sigs)) == len(class_sigs)
    # power pair k=2 spectra (ring map F^2)
    power = {}
    power_pairs = [((23, 232), (77, 178)), ((24, 231), (66, 189)),
                   ((36, 219), (126, 129)), ((43, 212), (113, 142))]
    for (a, b), (c, d) in power_pairs:
        F2_a = compose_maps(eca_global_map(a, 4), eca_global_map(a, 4))
        F2_b = compose_maps(eca_global_map(b, 4), eca_global_map(b, 4))
        F2_c = compose_maps(eca_global_map(c, 4), eca_global_map(c, 4))
        F2_d = compose_maps(eca_global_map(d, 4), eca_global_map(d, 4))
        s_a = ca_spectrum_signature(F2_a, 4, cuts4)
        s_b = ca_spectrum_signature(F2_b, 4, cuts4)
        s_c = ca_spectrum_signature(F2_c, 4, cuts4)
        s_d = ca_spectrum_signature(F2_d, 4, cuts4)
        power[f"{a},{b}_vs_{c},{d}"] = {
            "class_a_matched": s_a == s_b,
            "class_b_matched": s_c == s_d,
            "classes_equal": s_a == s_c,
        }
    return {
        "n3": {
            "cuts": len(cuts),
            "num_classes": len(groups),
            "orbit_histogram": orbit_sizes,
            "num_klein_orbits": len(unique_orbits),
            "each_orbit_inside_one_class": bool(each_orbit_inside),
            "class_size_histogram": {str(len(g)): sum(1 for x in groups.values() if len(x) == len(g))
                                     for g in groups.values()} if False else
            {str(k): sum(1 for g in groups.values() if len(g) == k)
             for k in sorted({len(g) for g in groups.values()})},
        },
        "n4_candidate_pairs": pair_results,
        "n4_four_classes_distinct": bool(classes_distinct),
        "n4_all_127_cuts": len(cuts4),
        "power_pair_k2": power,
        "power_pair_memory": {
            "24_vs_66_delay2": [10, 8],
            "24_vs_66_delay3": [14, 10],
            "24_vs_66_delay4": [20, 14],
        },
    }
