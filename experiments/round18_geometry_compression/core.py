"""Exact core for the Round-18 lane `round18_geometry_compression`.

All central arithmetic is exact: Python integers, ``fractions.Fraction`` in Q,
and modular arithmetic over declared finite prime fields GF(p) (p = 3, 5, 7).
There is no floating point, no randomness, no wall clock and no sibling-lane
import anywhere in this file.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any, Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# basic exact linear algebra over Q
# ---------------------------------------------------------------------------


def identity(n: int) -> List[List[Fraction]]:
    return [[Fraction(1) if i == j else Fraction(0) for j in range(n)]
            for i in range(n)]


def zero_matrix(n: int, m: int) -> List[List[Fraction]]:
    return [[Fraction(0) for _ in range(m)] for _ in range(n)]


def mat_transpose(A: Sequence[Sequence[Any]]) -> List[List[Any]]:
    if not A:
        return []
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def mat_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Any]]:
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def mat_add(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Any]]:
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_sub(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Any]]:
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[Any]], c: Any) -> List[List[Any]]:
    return [[c * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def rref_q(rows: Sequence[Sequence[Any]]) -> Tuple[int, List[List[Fraction]], List[int]]:
    """Reduced row echelon form over Q; returns (rank, rows, pivot columns)."""
    M = [[Fraction(x) for x in row] for row in rows]
    if not M:
        return 0, [], []
    ncols = len(M[0])
    r = 0
    pivots: List[int] = []
    for c in range(ncols):
        piv = None
        for i in range(r, len(M)):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
    return r, M[:r], pivots


def rank_q(rows: Sequence[Sequence[Any]]) -> int:
    return rref_q(rows)[0]


def nullspace_q(rows: Sequence[Sequence[Any]], ncols: int) -> List[List[Fraction]]:
    r, R, pivots = rref_q(rows)
    free = [c for c in range(ncols) if c not in pivots]
    basis: List[List[Fraction]] = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for row, c in zip(R, pivots):
            v[c] = -row[f]
        basis.append(v)
    return basis


def det_q(A: Sequence[Sequence[Any]]) -> Fraction:
    n = len(A)
    if n == 0:
        return Fraction(1)
    M = [[Fraction(x) for x in row] for row in A]
    d = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        d *= M[c][c]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / M[c][c]
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return d


def inv_q(A: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    n = len(A)
    M = [[Fraction(x) for x in row] + [Fraction(1) if i == j else Fraction(0)
                                       for j in range(n)]
         for i, row in enumerate(A)]
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            raise ValueError("singular matrix")
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[c][j] for j in range(2 * n)]
    return [row[n:] for row in M]


def mat_vec(A: Sequence[Sequence[Any]], v: Sequence[Any]) -> List[Any]:
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(len(A))]


# ---------------------------------------------------------------------------
# exact modular arithmetic over GF(p) for declared small primes
# ---------------------------------------------------------------------------


def gf_rref(rows: Sequence[Sequence[int]], p: int) -> Tuple[int, List[List[int]], List[int]]:
    M = [[x % p for x in row] for row in rows]
    if not M:
        return 0, [], []
    ncols = len(M[0])
    r = 0
    pivots: List[int] = []
    for c in range(ncols):
        piv = None
        for i in range(r, len(M)):
            if M[i][c] % p != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c] % p, p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % p != 0:
                f = M[i][c] % p
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(ncols)]
        pivots.append(c)
        r += 1
    return r, M[:r], pivots


def gf_rank(rows: Sequence[Sequence[int]], p: int) -> int:
    return gf_rref(rows, p)[0]


def gf_nullspace(rows: Sequence[Sequence[int]], ncols: int, p: int) -> List[List[int]]:
    r, R, pivots = gf_rref(rows, p)
    free = [c for c in range(ncols) if c not in pivots]
    out: List[List[int]] = []
    for f in free:
        v = [0] * ncols
        v[f] = 1
        for row, c in zip(R, pivots):
            v[c] = (-row[f]) % p
        out.append(v)
    return out


def gf_mat_mul(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]], p: int,
               ) -> List[List[int]]:
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) % p for j in range(m)]
            for i in range(n)]


def gf_mat_transpose(A: Sequence[Sequence[int]]) -> List[List[int]]:
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def gf_normalize_line(v: Sequence[int], p: int):
    for x in v:
        if x % p != 0:
            inv = pow(x % p, p - 2, p)
            return tuple((y * inv) % p for y in v)
    return None


# ---------------------------------------------------------------------------
# tensors (deterministic small dict representations) and legal transformations
# ---------------------------------------------------------------------------


def omega(a: int, b: int) -> int:
    """Pauli cocycle (-1)^(a_1 b_2) on G = F_2^2, labels a = 2*a1 + a2."""
    return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1


def omega_alt(a: int, b: int) -> int:
    """Alternating cocycle (-1)^(a1 b2 + a2 b1)."""
    a1, a2 = (a >> 1) & 1, a & 1
    b1, b2 = (b >> 1) & 1, b & 1
    return -1 if (a1 * b2 + a2 * b1) % 2 else 1


def twisted_tensor_4(kind: str = "pauli") -> Dict[Tuple[int, ...], int]:
    """Four-party ``T_kind = sum_{a,b} omega(a,b) |a,b,a^b,a^b>``."""
    T: Dict[Tuple[int, ...], int] = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = omega(a, b)
            elif kind == "alternating":
                s = omega_alt(a, b)
            else:
                raise ValueError(kind)
            T[(a, b, c, c)] = T.get((a, b, c, c), 0) + s
    return {k: v for k, v in T.items() if v != 0}


def algebra_tensor(kind: str = "pauli") -> Dict[Tuple[int, int, int], int]:
    """Three-party algebra tensor ``A_kind = sum_{a,b} omega(a,b)|a,b,a^b>``."""
    T: Dict[Tuple[int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = omega(a, b)
            elif kind == "alternating":
                s = omega_alt(a, b)
            else:
                raise ValueError(kind)
            T[(a, b, c)] = T.get((a, b, c), 0) + s
    return {k: v for k, v in T.items() if v != 0}


def strassen_m2_tensor() -> Dict[Tuple[int, int, int], int]:
    """Strassen's 2x2 matrix multiplication tensor in matrix-unit labels 2i+j."""
    T: Dict[Tuple[int, int, int], int] = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                T[(2 * i + j, 2 * j + k, 2 * i + k)] = 1
    return T


def unit_tensor(r: int, k: int) -> Dict[Tuple[int, ...], int]:
    return {(p,) * k: 1 for p in range(r)}


def t_support(T: Dict[Tuple[int, ...], Any]) -> int:
    return sum(1 for v in T.values() if v != 0)


def apply_local_maps(T: Dict[Tuple[int, ...], Any],
                     maps: Sequence[Sequence[Sequence[Any]]],
                     out_dims: Sequence[int] | None = None) -> Dict[Tuple[int, ...], Any]:
    """Apply one local linear map per party to a small tensor.

    ``maps[i]`` has shape (out_dim_i, in_dim_i) and the result coefficient at
    output tuple ``n`` is ``sum_old T[old] prod_i maps[i][n_i][old_i]``.
    """
    k = len(maps)
    if out_dims is None:
        out_dims = [len(M) for M in maps]
    out: Dict[Tuple[int, ...], Any] = {}
    for idx, val in T.items():
        if val == 0:
            continue
        for n in _product_ranges(out_dims):
            prod = val
            for t in range(k):
                c = maps[t][n[t]][idx[t]]
                if c == 0:
                    prod = 0
                    break
                prod = prod * c
            if prod != 0:
                out[n] = out.get(n, 0) + prod
    return {k2: v for k2, v in out.items() if v != 0}


def _product_ranges(dims: Sequence[int]):
    if not dims:
        yield ()
        return
    if len(dims) == 1:
        for i in range(dims[0]):
            yield (i,)
        return
    tail = list(_product_ranges(dims[1:]))
    for i in range(dims[0]):
        for t in tail:
            yield (i,) + t


def flattening_profile(T: Dict[Tuple[int, ...], Any], k: int,
                       ) -> Dict[str, Any]:
    """All canonical bipartition flattening ranks (bit 0 set convention)."""
    full = (1 << k) - 1
    masks = [m for m in range(1, full) if (m & 1) == 1 and m != full]
    ranks = []
    for mask in masks:
        left = [i for i in range(k) if (mask >> i) & 1]
        right = [i for i in range(k) if not ((mask >> i) & 1)]
        lset: Dict[Tuple[int, ...], int] = {}
        rset: Dict[Tuple[int, ...], int] = {}
        entries = []
        for key, val in T.items():
            l = tuple(key[i] for i in left)
            r = tuple(key[i] for i in right)
            if l not in lset:
                lset[l] = len(lset)
            if r not in rset:
                rset[r] = len(rset)
            entries.append((lset[l], rset[r], val))
        M = [[0 for _ in range(len(rset))] for _ in range(len(lset))]
        for i, j, val in entries:
            M[i][j] += val
        ranks.append(rank_q(M))
    return {"masks": masks, "ranks": ranks, "support": t_support(T)}


def singleton_flattening_ranks(T: Dict[Tuple[int, ...], Any], k: int) -> List[int]:
    ranks = []
    for i in range(k):
        others = [j for j in range(k) if j != i]
        lset: Dict[int, int] = {}
        rset: Dict[Tuple[int, ...], int] = {}
        entries = []
        for key, val in T.items():
            l = key[i]
            r = tuple(key[j] for j in others)
            if l not in lset:
                lset[l] = len(lset)
            if r not in rset:
                rset[r] = len(rset)
            entries.append((lset[l], rset[r], val))
        M = [[Fraction(0) for _ in range(len(rset))] for _ in range(len(lset))]
        for a, b, val in entries:
            M[a][b] += val
        ranks.append(rank_q(M))
    return ranks


def box_restriction_certificate(T: Dict[Tuple[int, ...], Any],
                                dims: Sequence[int],
                                subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Exact coordinate box check: inside support is a matching of size r."""
    k = len(dims)
    r = len(subsets[0])
    if any(len(s) != r for s in subsets):
        return {"ok": False, "reason": "unequal subset sizes"}
    if any(len(set(s)) != r for s in subsets):
        return {"ok": False, "reason": "repeated label in subset"}
    inside = []
    for key, val in sorted(T.items()):
        if val == 0:
            continue
        if all(key[i] in subsets[i] for i in range(k)):
            inside.append((key, val))
    if len(inside) != r:
        return {"ok": False, "reason": "inside support size != r",
                "inside_support_size": len(inside)}
    # matching: every party projection has size r
    projections = []
    for i in range(k):
        proj = sorted({key[i] for key, _ in inside})
        projections.append(proj)
        if len(proj) != r:
            return {"ok": False, "reason": "party projection not injective",
                    "party": i}
    # build coordinate selection maps with possible scaling on party 0
    pos = [{lab: idx for idx, lab in enumerate(subsets[i])} for i in range(k)]
    # coefficients: after selecting labels by subsets, diagonal map on party 0
    # with scales 1/coeff makes every inside coefficient exactly 1.
    coeffs = [val for _, val in inside]
    scales = [Fraction(1) / Fraction(c) for c in coeffs]
    maps = []
    for i in range(k):
        M = [[Fraction(0) for _ in range(dims[i])] for _ in range(r)]
        for idx, lab in enumerate(subsets[i]):
            if i == 0:
                # match row (party-0) of each inside term
                key_c = [kk for kk, _ in inside if kk[0] == lab]
                if len(key_c) != 1:
                    return {"ok": False, "reason": "party0 not matching"}
                cval = [v for kk, v in inside if kk[0] == lab][0]
                M[idx][lab] = Fraction(1) / Fraction(cval)
            else:
                M[idx][lab] = Fraction(1)
        maps.append(M)
    restricted = apply_local_maps(T, maps, out_dims=[r] * k)
    target = unit_tensor(r, k)
    ok = (restricted == {key: Fraction(val) for key, val in target.items()})
    return {
        "ok": bool(ok),
        "r": r,
        "dims": list(dims),
        "subsets": [list(s) for s in subsets],
        "inside_support": [list(key) for key, _ in inside],
        "inside_coefficients": [int(v) for _, v in inside],
        "party_projections": projections,
        "restricted_tensor": {str(list(key)): str(val)
                              for key, val in sorted(restricted.items())},
    }


# ---------------------------------------------------------------------------
# slice matrices, Wedderburn compression, symbolic rank identities
# ---------------------------------------------------------------------------


def slice_matrices(kind: str = "pauli") -> List[List[List[Fraction]]]:
    """A-slice matrices of the three-party algebra tensor A_kind.

    ``(M_a)_{b,c} = omega(a,b)`` if ``c = a xor b`` and 0 otherwise.
    The same matrices are the diagonal-slice matrices of the four-party
    ``T_kind = sum omega(a,b)|a,b,a^b,a^b>``.
    """
    mats = []
    for a in range(4):
        M = [[Fraction(0) for _ in range(4)] for _ in range(4)]
        for b in range(4):
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = omega(a, b)
            elif kind == "alternating":
                s = omega_alt(a, b)
            else:
                raise ValueError(kind)
            M[b][a ^ b] = Fraction(s)
        mats.append(M)
    return mats


def diagonal_algebra_basis(n: int) -> List[List[List[Fraction]]]:
    return [[[Fraction(1) if (i == j == k) else Fraction(0)
              for j in range(n)] for i in range(n)] for k in range(n)]


def mat_conjugation(A: Sequence[Sequence[Any]],
                    P: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    return mat_mul(mat_mul(inv_q(P), A), P)


def wedderburn_data() -> Dict[str, Any]:
    """Explicit rational Wedderburn compression of the Pauli slice space.

    P has columns v=(1,1,0,0), w=(0,0,1,-1), w'=(0,0,1,1), v'=(1,-1,0,0);
    det(P) = -4.  Then ``P^{-1} M_a P = I_2 (x) rho_a`` over Q.
    """
    P = [[Fraction(1), Fraction(0), Fraction(0), Fraction(1)],
         [Fraction(1), Fraction(0), Fraction(0), Fraction(-1)],
         [Fraction(0), Fraction(1), Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(-1), Fraction(1), Fraction(0)]]
    Pinv = inv_q(P)
    rho = RHO_BLOCK_BASIS
    Bmat: List[List[List[Fraction]]] = []
    for R in rho:
        B = [[Fraction(0) for _ in range(4)] for _ in range(4)]
        for copy in range(2):
            for al in range(2):
                for be in range(2):
                    B[2 * copy + al][2 * copy + be] = Fraction(R[al][be])
        Bmat.append(B)
    Ms = slice_matrices("pauli")
    conj = [mat_conjugation(M, P) for M in Ms]
    ok = all(conj[a] == Bmat[a] for a in range(4))
    return {
        "P": P,
        "P_inv": Pinv,
        "det_P": det_q(P),
        "rho_block_basis": rho,
        "I2_tensor_M2_basis": Bmat,
        "M_a": Ms,
        "conjugated_equals_I2_tensor_rho": bool(ok),
        "conjugated": conj,
    }


RHO_BLOCK_BASIS = [
    [[1, 0], [0, 1]],
    [[1, 0], [0, -1]],
    [[0, 1], [1, 0]],
    [[0, -1], [1, 0]],
]

# ---------------------------------------------------------------------------
# symbolic polynomial identities (small exact polynomials over Z in 4 vars)
# ---------------------------------------------------------------------------

Poly = Dict[Tuple[int, int, int, int], int]


def poly_const(c: int) -> Poly:
    return {(0, 0, 0, 0): c} if c != 0 else {}


def poly_var(i: int) -> Poly:
    e = [0, 0, 0, 0]
    e[i] = 1
    return {tuple(e): 1}


def poly_add(a: Poly, b: Poly, sign: int = 1) -> Poly:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0) + sign * v
        if out[k] == 0:
            del out[k]
    return out


def poly_mul(a: Poly, b: Poly) -> Poly:
    out: Poly = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = (ka[0] + kb[0], ka[1] + kb[1], ka[2] + kb[2], ka[3] + kb[3])
            out[k] = out.get(k, 0) + va * vb
    return {k: v for k, v in out.items() if v != 0}


def poly_scale(a: Poly, c: int) -> Poly:
    if c == 0:
        return {}
    return {k: v * c for k, v in a.items()}


def poly_det_symbolic(B: Sequence[Sequence[Poly]]) -> Poly:
    n = len(B)
    # permutation expansion
    total: Poly = {}
    for perm in _permutations(range(n)):
        # sign by inversions
        inv = sum(1 for i in range(n) for j in range(i + 1, n)
                  if perm[i] > perm[j])
        sign = -1 if inv % 2 else 1
        term = poly_const(1)
        for i in range(n):
            term = poly_mul(term, B[i][perm[i]])
            if not term:
                break
        total = poly_add(total, term, sign)
    return {k: v for k, v in total.items() if v != 0}


def _permutations(seq: Sequence[int]):
    seq = list(seq)
    if len(seq) <= 1:
        yield tuple(seq)
        return
    for i in range(len(seq)):
        rest = seq[:i] + seq[i + 1:]
        for p in _permutations(rest):
            yield (seq[i],) + p


def symbolic_pauli_rank_certificate() -> Dict[str, Any]:
    """Exact Z-polynomial identities certifying rank spectrum {0,2,4}."""
    c = [poly_var(i) for i in range(4)]
    # X(c) = [[c0+c1, c2-c3],[c2+c3, c0-c1]]
    X = [[poly_add(c[0], c[1]), poly_add(c[2], c[3], -1)],
         [poly_add(c[2], c[3]), poly_add(c[0], c[1], -1)]]
    # B(c) = I_2 (x) X(c) = diag(X, X) in basis index 2*copy + coord
    B = [[poly_const(0) for _ in range(4)] for _ in range(4)]
    for copy in range(2):
        for al in range(2):
            for be in range(2):
                B[2 * copy + al][2 * copy + be] = X[al][be]
    # determinant identity det(B) == det(X)^2
    detB = poly_det_symbolic(B)
    detX = poly_add(poly_add(poly_mul(c[0], c[0]), poly_mul(c[1], c[1]), -1),
                    poly_add(poly_mul(c[2], c[2]), poly_mul(c[3], c[3]), -1), -1)
    detX_sq = poly_mul(detX, detX)
    det_identity = (detB == detX_sq)
    # all 3x3 minors of B are multiples of det(X); when det(X)=0 they
    # vanish identically, so rank<=2, while det(X)!=0 gives rank 4.
    minors3_divisible = True
    minor_count3 = 0
    minor3_nonzero = 0
    for rows in _combinations([0, 1, 2, 3], 3):
        for cols in _combinations([0, 1, 2, 3], 3):
            sub = [[B[i][j] for j in cols] for i in rows]
            m = poly_det_symbolic(sub)
            minor_count3 += 1
            if m:
                minor3_nonzero += 1
                q = poly_div_exact(m, detX)
                if q is None or poly_mul(detX, q) != m:
                    minors3_divisible = False
    # 2x2 minors using row (copy0,a),(copy1,a) and col (copy0,b),(copy1,b)
    # equal X_{ab}^2 identically
    square_minors_ok = True
    for a in range(2):
        for b in range(2):
            rows = [a, 2 + a]
            cols = [b, 2 + b]
            sub = [[B[i][j] for j in cols] for i in rows]
            md = poly_det_symbolic(sub)
            if md != poly_mul(X[a][b], X[a][b]):
                square_minors_ok = False
    # displayed det(X) string for notes
    return {
        "variables": ["c0", "c1", "c2", "c3"],
        "X_entry_polynomials": [[poly_to_str(X[i][j]) for j in range(2)]
                                 for i in range(2)],
        "det_X_polynomial": poly_to_str(detX),
        "det_B_equals_det_X_squared": bool(det_identity),
        "all_3x3_minors_divisible_by_det_X": bool(minors3_divisible),
        "num_3x3_minors_checked": minor_count3,
        "num_nonzero_3x3_minors": minor3_nonzero,
        "square_2x2_minor_identities": bool(square_minors_ok),
        "conclusion": (
            "if det X = 0 every 3x3 minor of B vanishes so rank(B)<=2; if "
            "X != 0 some 2x2 minor is X_ab^2 != 0 so rank(B)>=2; if det X "
            "!= 0 then det B = det(X)^2 != 0 so rank(B)=4; hence rank B(c) "
            "in {0,2,4} and no rank 1 or rank 3 element exists"
        ),
    }


def poly_div_exact(num: Poly, den: Poly) -> Poly | None:
    """Exact multivariate polynomial division in graded lex order."""
    if not den:
        return None
    rem = dict(num)
    q: Poly = {}

    def key(k):
        return (sum(k), k)

    dk = max(den.keys(), key=key)
    dc = den[dk]
    while rem:
        lk = max(rem.keys(), key=key)
        lc = rem[lk]
        if any(lk[i] < dk[i] for i in range(4)):
            return None
        if lc % dc != 0:
            return None
        qc = lc // dc
        qk = tuple(lk[i] - dk[i] for i in range(4))
        q[qk] = q.get(qk, 0) + qc
        for ek, ck in den.items():
            mk = tuple(qk[i] + ek[i] for i in range(4))
            rem[mk] = rem.get(mk, 0) - qc * ck
            if rem[mk] == 0:
                del rem[mk]
    return {k: v for k, v in q.items() if v != 0}


def _combinations(seq: Sequence[int], r: int):
    seq = list(seq)
    if r == 0:
        yield ()
        return
    if len(seq) < r:
        return
    for i in range(len(seq)):
        for tail in _combinations(seq[i + 1:], r - 1):
            yield (seq[i],) + tail


def poly_to_str(p: Poly) -> str:
    if not p:
        return "0"
    terms = []
    names = ["c0", "c1", "c2", "c3"]
    for k in sorted(p.keys(), key=lambda kk: tuple(-e for e in kk)):
        coeff = p[k]
        parts = []
        for i, e in enumerate(k):
            if e == 1:
                parts.append(names[i])
            elif e > 1:
                parts.append(f"{names[i]}^{e}")
        mon = "*".join(parts) if parts else "1"
        if coeff == 1:
            terms.append(mon)
        elif coeff == -1:
            terms.append("-" + mon)
        else:
            terms.append(f"{coeff}*{mon}")
    return "+".join(terms).replace("+-", "-")


# ---------------------------------------------------------------------------
# Fourier and GL equivalence certificates
# ---------------------------------------------------------------------------


H2_Q = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(-1)]]


def kron_q(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    nA, nB = len(A), len(B)
    mA, mB = len(A[0]), len(B[0])
    out = [[Fraction(0) for _ in range(mA * mB)] for _ in range(nA * nB)]
    for ia in range(nA):
        for ja in range(mA):
            for ib in range(nB):
                for jb in range(mB):
                    out[ia * nB + ib][ja * mB + jb] = Fraction(A[ia][ja]) * Fraction(B[ib][jb])
    return out


def fourier4_q() -> List[List[Fraction]]:
    return kron_q(H2_Q, H2_Q)


def fourier_diagonalisation_certificate() -> Dict[str, Any]:
    """F = H_2 (x) H_2 diagonalises the trivial slice space W_triv."""
    F = fourier4_q()
    Finv = inv_q(F)
    # P_a matrix is the identity slice matrix for M_a(trivial)
    Ms = slice_matrices("trivial")
    diags = [mat_mul(mat_mul(F, M), Finv) for M in Ms]
    all_diag = all(all(D[i][j] == 0 for i in range(4) for j in range(4) if i != j)
                   for D in diags)
    entries = [[D[i][i] for i in range(4)] for D in diags]
    # Rank-one and rank-three witnesses in W_triv
    e00 = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
            for j in range(4)] for i in range(4)]
    rank1_witness = None
    rank3_witness = None
    for a in range(4):
        if rank_q(Ms[a]) == 1 and rank1_witness is None:
            rank1_witness = a
        if rank_q(Ms[a]) == 3 and rank3_witness is None:
            rank3_witness = a
    # In Fourier basis, D_4 has rank-one E_{ii} and rank-three E_{ii}+E_{jj}+E_{kk}
    diag_rank_spectrum = [rank_q(D) for D in diags]
    # explicit rank-one element of W_triv: projection matrix built from Fourier
    R1 = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    R1[0][0] = Fraction(1)
    rank1_in_W = mat_mul(mat_mul(Finv, R1), F)
    rank1_ok = rank_q(rank1_in_W) == 1 and _in_span_Q(rank1_in_W, Ms)
    return {
        "F": F,
        "F_inverse": Finv,
        "F_M_a_F_inverse_diagonal": bool(all_diag),
        "diagonal_entries": [[str(x) for x in row] for row in entries],
        "slice_basis_ranks": [rank_q(M) for M in Ms],
        "rank_one_basis_witness_index": rank1_witness,
        "rank_three_basis_witness_index": rank3_witness,
        "rank_one_element_in_W_triv_exact": bool(rank1_ok),
        "minrank_W_triv": 1,
        "maxrank_W_triv": 4,
    }


def _in_span_Q(M: Sequence[Sequence[Any]],
               basis: Sequence[Sequence[Sequence[Any]]]) -> bool:
    flat = [Fraction(M[i][j]) for i in range(len(M)) for j in range(len(M[0]))]
    rows = [[Fraction(B[i][j]) for i in range(len(B)) for j in range(len(B[0]))]
            for B in basis]
    return rank_q(rows + [flat]) == rank_q(rows)


def alternating_equivalence_certificate() -> Dict[str, Any]:
    """W_alt = D W_triv D with D = diag((-1)^{a1 a2}) exact."""
    s = [1 if (((a >> 1) & 1) * (a & 1)) % 2 == 0 else -1 for a in range(4)]
    D = [[Fraction(s[i]) if i == j else Fraction(0) for j in range(4)]
         for i in range(4)]
    Ms_triv = slice_matrices("trivial")
    Ms_alt = slice_matrices("alternating")
    ok = True
    for a in range(4):
        # M_a^alt = s(a) * D P_a D (s(a) scalar); verify exact
        lhs = mat_mul(mat_mul(D, Ms_triv[a]), D)
        lhs = mat_scale(lhs, s[a])
        if lhs != Ms_alt[a]:
            ok = False
    return {
        "scaling_s": s,
        "D": D,
        "M_a_alt_equals_s_a_D_M_a_triv_D": bool(ok),
        "slice_basis_ranks_alt": [rank_q(M) for M in Ms_alt],
        "minrank_W_alt": 1,
        "maxrank_W_alt": 4,
    }


def gl_equivalence_algebra_tensors() -> Dict[str, Any]:
    """Exact local GL certificates:
      (F x F x F) A_triv = 16 <4>_3,
      (S^{-1} x S^T x S^T) M2_strassen = A_pauli,
    where S has columns vec(R_a) for the algebra isomorphism R_a R_b = omega(a,b) R_{a^b}.
    """
    F = fourier4_q()
    A_triv = algebra_tensor("trivial")
    out_triv = apply_local_maps(A_triv, [F, F, F], out_dims=[4, 4, 4])
    unit4 = unit_tensor(4, 3)
    target16 = {k: Fraction(16) * Fraction(v) for k, v in unit4.items()}
    triv_ok = (out_triv == target16)

    R = [
        [[1, 0], [0, 1]],
        [[1, 0], [0, -1]],
        [[0, 1], [1, 0]],
        [[0, 1], [-1, 0]],
    ]
    # verify R_a R_b = omega(a,b) R_{a^b}
    alg_ok = True
    for a in range(4):
        for b in range(4):
            prod = [[sum(R[a][i][k] * R[b][k][j] for k in range(2))
                     for j in range(2)] for i in range(2)]
            want = [[omega(a, b) * R[a ^ b][i][j] for j in range(2)]
                    for i in range(2)]
            if prod != want:
                alg_ok = False
    # S columns are vec(R_a) with label 2*row+col
    S = [[Fraction(R[a][i // 2][i % 2]) for a in range(4)] for i in range(4)]
    Sinv = inv_q(S)
    maps = [Sinv, mat_transpose(S), mat_transpose(S)]
    M2 = strassen_m2_tensor()
    out_m2 = apply_local_maps(M2, maps, out_dims=[4, 4, 4])
    A_pauli = algebra_tensor("pauli")
    pauli_ok = (out_m2 == {k: Fraction(v) for k, v in A_pauli.items()})
    return {
        "fourier_A_triv_equals_16_unit4": bool(triv_ok),
        "R_representation_satisfies_cocycle": bool(alg_ok),
        "S": S,
        "det_S": det_q(S),
        "S_inv": Sinv,
        "local_maps_M2_to_A_pauli": ["S^{-1}", "S^T", "S^T"],
        "local_maps_apply_M2_equals_A_pauli": bool(pauli_ok),
    }


# ---------------------------------------------------------------------------
# GF(p) exhaustive compression classification and finite-field rank loci
# ---------------------------------------------------------------------------


def gf_lines(n: int, p: int) -> List[Tuple[int, ...]]:
    """All normalized projective lines in F_p^n (first nonzero entry 1)."""
    lines: List[Tuple[int, ...]] = []
    seen = set()
    for v in _product_ranges([p] * n):
        nv = gf_normalize_line(v, p)
        if nv is not None and nv not in seen:
            seen.add(nv)
            lines.append(nv)
    return lines


def gf_kernel_annihilator_rows(k: Sequence[int], p: int) -> List[List[int]]:
    """Rows of a rank-3 matrix P: F_p^4 -> F_p^3 with kernel span{k}."""
    rows = gf_nullspace([list(k)], 4, p)
    for row in rows:
        assert sum(row[j] * k[j] for j in range(4)) % p == 0
    return rows


def gf_w_pauli_equivalence_check(p: int) -> Dict[str, Any]:
    """Verify M_a P = P B_a mod p (equivalently P^{-1} M_a P = B_a) and det P."""
    P = wedderburn_data()["P"]
    Ms = slice_matrices("pauli")
    B = wedderburn_data()["I2_tensor_M2_basis"]
    Pm = [[int(P[i][j]) % p for j in range(4)] for i in range(4)]
    detP = det_q(P)
    ok = True
    for a in range(4):
        Ma = [[int(Ms[a][i][j]) % p for j in range(4)] for i in range(4)]
        Ba = [[int(B[a][i][j]) % p for j in range(4)] for i in range(4)]
        if gf_mat_mul(Ma, Pm, p) != gf_mat_mul(Pm, Ba, p):
            ok = False
    return {
        "p": p,
        "det_P_mod_p": int(detP) % p,
        "det_P_nonzero_mod_p": (int(detP) % p) != 0,
        "M_a_P_equals_P_B_a": bool(ok),
    }


def gf_compression_exhaustive(p: int = 3) -> Dict[str, Any]:
    """Exhaustive classification of all rank-3 compression pairs P,Q over GF(p).

    P is determined up to left GL_3 by its kernel line in F_p^4; Q likewise
    (equivalently by the 3-subspace im Q^T).  Hence we enumerate all pairs of
    projective lines (p+1)(p^2+1) in F_p^4 and check for every class whether
    ``D_3 = span{E11,E22,E33}`` can be contained in ``P W_std Q^T`` up to
    left-right equivalence, i.e. whether the image contains three rank-one
    matrices with linearly independent left factors and linearly independent
    right factors.
    """
    rho = [[[1, 0], [0, 1]], [[1, 0], [0, p - 1]],
           [[0, 1], [1, 0]], [[0, p - 1], [1, 0]]]
    Basis = []
    for R in rho:
        M = [[0] * 4 for _ in range(4)]
        for copy in range(2):
            for a in range(2):
                for b in range(2):
                    M[2 * copy + a][2 * copy + b] = R[a][b] % p
        Basis.append(M)
    lines = gf_lines(4, p)
    Ps = [gf_kernel_annihilator_rows(k, p) for k in lines]
    dim_hist: Dict[int, int] = {}
    batch_hist: Dict[int, int] = {}
    diag_count = 0
    # matroid statistics of image W' = P W_std Q^T in M_3
    loops_hist: Dict[str, int] = {}
    class_count_hist: Dict[str, int] = {}
    pairs = 0
    for i, kP in enumerate(lines):
        P = Ps[i]
        for j, kQ in enumerate(lines):
            Q = Ps[j]
            Qt = gf_mat_transpose(Q)
            Ns = [gf_mat_mul(P, gf_mat_mul(Ba, Qt, p), p) for Ba in Basis]
            # independent chosen subset of Ns
            chosen = []
            chosen_flat = []
            for N in Ns:
                v = [x % p for row in N for x in row]
                if gf_rank(chosen_flat + [v], p) > len(chosen):
                    chosen.append(N)
                    chosen_flat.append(v)
            d = len(chosen)
            dim_hist[d] = dim_hist.get(d, 0) + 1
            pairs += 1
            # image matroid invariants over 9 cells
            funcs = []
            for cell_i in range(3):
                for cell_j in range(3):
                    vec = tuple(chosen[k][cell_i][cell_j] % p for k in range(d))
                    funcs.append(vec)
            loops = sum(1 for f in funcs if all(x == 0 for x in f))
            classes = {}
            for f in funcs:
                nf = gf_normalize_line(f, p)
                if nf is not None:
                    classes[nf] = classes.get(nf, 0) + 1
            key_l = f"d{d}_loops{loops}"
            loops_hist[key_l] = loops_hist.get(key_l, 0) + 1
            key_c = f"d{d}_classes{len(classes)}"
            class_count_hist[key_c] = class_count_hist.get(key_c, 0) + 1
            if d < 3:
                batch_hist[0] = batch_hist.get(0, 0) + 1
                continue
            # rank-one matrices in image: collect projective factor pairs
            pairs_r1 = set()
            for coeff in _product_ranges([p] * d):
                if all(c == 0 for c in coeff):
                    continue
                M = [[sum(coeff[k] * chosen[k][r][c] for k in range(d)) % p
                      for c in range(3)] for r in range(3)]
                # find a nonzero entry
                piv = None
                for r in range(3):
                    for c in range(3):
                        if M[r][c] % p:
                            piv = (r, c)
                            break
                    if piv is not None:
                        break
                if piv is None:
                    continue
                pr, pc = piv
                inv = pow(M[pr][pc] % p, p - 2, p)
                v = tuple((M[pr][k] * inv) % p for k in range(3))
                u = tuple(M[k][pc] % p for k in range(3))
                if all(M[r][c] % p == (u[r] * v[c]) % p
                       for r in range(3) for c in range(3)):
                    nu = gf_normalize_line(u, p)
                    nv = gf_normalize_line(v, p)
                    if nu is not None and nv is not None:
                        pairs_r1.add((nu, nv))
            plist = list(pairs_r1)
            max_batch = 0
            for r in range(min(3, len(plist)), 0, -1):
                found = False
                for comb in _combinations_range(len(plist), r):
                    U = [list(plist[t][0]) for t in comb]
                    V = [list(plist[t][1]) for t in comb]
                    if gf_rank(U, p) == r and gf_rank(V, p) == r:
                        max_batch = r
                        found = True
                        break
                if found:
                    break
            batch_hist[max_batch] = batch_hist.get(max_batch, 0) + 1
            if max_batch >= 3:
                diag_count += 1
    return {
        "field": f"GF({p})",
        "num_kernel_lines": len(lines),
        "classes_checked": pairs,
        "dim_histogram": {str(k): v for k, v in sorted(dim_hist.items())},
        "max_diagonal_rank_one_batch_histogram": {
            str(k): v for k, v in sorted(batch_hist.items())},
        "diagonal_3space_count": diag_count,
        "image_loop_histogram": {k: loops_hist[k] for k in sorted(loops_hist)},
        "image_parallel_class_count_histogram": {
            k: class_count_hist[k] for k in sorted(class_count_hist)},
        "cap_classes_checked": pairs,
        "w_pauli_equiv_mod_p": gf_w_pauli_equivalence_check(p),
    }


def _combinations_range(n: int, r: int):
    return _combinations(range(n), r)


def rational_negative_control_matrix():
    """Explicit rational P,Q over Q: image dim 4 and three independent
    rank-one matrices occur, but with dependent left factors (rank 2).
    This shows that 'three independent rank-one matrices' alone is not the
    obstruction; the diagonal condition also needs independent left and right
    factors.
    """
    P = [[Fraction(x) for x in row]
         for row in [[1, 2, -1, 2], [1, -1, 2, -2], [1, 2, 0, 1]]]
    Q = [[Fraction(x) for x in row]
         for row in [[-2, 0, -1, -1], [-2, 0, -2, -2], [0, 0, -1, 1]]]
    return P, Q


def rational_negative_control() -> Dict[str, Any]:
    P, Q = rational_negative_control_matrix()
    Basis = wedderburn_data()["I2_tensor_M2_basis"]
    Qt = mat_transpose(Q)
    Ns = [mat_mul(mat_mul(P, Ba), Qt) for Ba in Basis]
    flat = [[x for row in N for x in row] for N in Ns]
    dim = rank_q(flat)
    # deterministic exact scan for rank-one elements with independent span 3
    r1 = []  # list of (u, v, matrix)
    for coeff in _product_ranges([9] * 4):
        c = [k - 4 for k in coeff]
        if all(x == 0 for x in c):
            continue
        M = [[sum(c[a] * Ns[a][i][j] for a in range(4)) for j in range(3)]
             for i in range(3)]
        if rank_q(M) != 1:
            continue
        # factor M = u v^T
        piv = None
        for i in range(3):
            for j in range(3):
                if M[i][j] != 0:
                    piv = (i, j)
                    break
            if piv is not None:
                break
        if piv is None:
            continue
        pi, pj = piv
        v = [M[pi][j] for j in range(3)]
        u = [M[i][pj] / M[pi][pj] for i in range(3)]
        # verify
        ok = all(M[i][j] == u[i] * v[j] for i in range(3) for j in range(3))
        if not ok:
            continue
        flatM = [M[i][j] for i in range(3) for j in range(3)]
        if rank_q([z[2] for z in r1] + [flatM]) > len(r1):
            r1.append((u, v, flatM))
            if len(r1) == 3:
                break
    found_three = (len(r1) == 3)
    u_rank = rank_q([z[0] for z in r1]) if r1 else 0
    v_rank = rank_q([z[1] for z in r1]) if r1 else 0
    return {
        "P": [[str(x) for x in row] for row in P],
        "Q": [[str(x) for x in row] for row in Q],
        "image_dim": dim,
        "three_independent_rank_one_matrices_found": bool(found_three),
        "left_factor_rank": u_rank,
        "right_factor_rank": v_rank,
        "diagonal_3space_present": bool(u_rank == 3 and v_rank == 3),
        "note": ("image dim 4 contains three linearly independent rank-one "
                 "matrices but its left factors have rank 2, so it contains "
                 "no D_3-type 3-space"),
    }


# ---------------------------------------------------------------------------
# finite-field rank distributions, rank loci and minor constraint systems
# ---------------------------------------------------------------------------


def basis_mod_p_for(kind: str, p: int) -> List[List[List[int]]]:
    if kind == "pauli_slice":
        Ms = slice_matrices("pauli")
    elif kind == "triv_slice":
        Ms = slice_matrices("trivial")
    elif kind == "alt_slice":
        Ms = slice_matrices("alternating")
    elif kind == "std_slice":
        Ms = wedderburn_data()["I2_tensor_M2_basis"]
    elif kind == "D3":
        Ms = diagonal_algebra_basis(3)
    elif kind == "D4":
        Ms = diagonal_algebra_basis(4)
    else:
        raise ValueError(kind)
    return [[[int(M[i][j]) % p for j in range(len(M))] for i in range(len(M))]
            for M in Ms]


def gf_rank_distribution(kind: str, p: int) -> Dict[str, Any]:
    basis = basis_mod_p_for(kind, p)
    n = len(basis[0])
    d = len(basis)
    counts: Dict[int, int] = {}
    for coeff in _product_ranges([p] * d):
        M = [[sum(coeff[k] * basis[k][i][j] for k in range(d)) % p
              for j in range(n)] for i in range(n)]
        r = gf_rank(M, p)
        counts[r] = counts.get(r, 0) + 1
    return {
        "kind": kind,
        "field": f"GF({p})",
        "dim": d,
        "matrix_size": n,
        "rank_counts": {str(k): v for k, v in sorted(counts.items())},
        "total": p ** d,
    }


def minor_constraint_system(kind: str, p: int) -> Dict[str, Any]:
    """Local-to-global 2x2 minor constraint system for a matrix space W.

    Patches: all 2x2 submatrices (choices of 2 rows and 2 columns).
    Local constraint on a patch: its determinant vanishes.
    Global sections: elements of W satisfying every patch constraint
    (equivalently nonzero rank-<=1 elements, plus zero).
    Also computes the rank over GF(p) of the pulled-back quadratic forms in
    the d coordinates of W.
    """
    basis = basis_mod_p_for(kind, p)
    n = len(basis[0])
    d = len(basis)
    # global solution counts by exact enumeration
    counts: Dict[int, int] = {}
    for coeff in _product_ranges([p] * d):
        M = [[sum(coeff[k] * basis[k][i][j] for k in range(d)) % p
              for j in range(n)] for i in range(n)]
        r = gf_rank(M, p)
        counts[r] = counts.get(r, 0) + 1
    # quadratic forms of the 2x2 minors in coordinates c_0..c_{d-1}
    monomials = [(i, j) for i in range(d) for j in range(i, d)]
    midx = {m: t for t, m in enumerate(monomials)}
    forms = []
    num_minors = 0
    for r0 in range(n):
        for r1 in range(r0 + 1, n):
            for c0 in range(n):
                for c1 in range(c0 + 1, n):
                    num_minors += 1
                    vec = [0] * len(monomials)
                    # det = M[r0][c0]M[r1][c1] - M[r0][c1]M[r1][c0]
                    for (ra, ca, rb, cb, sign) in [
                        (r0, c0, r1, c1, 1), (r0, c1, r1, c0, -1)
                    ]:
                        A = [basis[k][ra][ca] % p for k in range(d)]
                        B = [basis[k][rb][cb] % p for k in range(d)]
                        for i in range(d):
                            for j in range(i, d):
                                if i == j:
                                    coeff = A[i] * B[i] % p
                                else:
                                    coeff = (A[i] * B[j] + A[j] * B[i]) % p
                                vec[midx[(i, j)]] = (vec[midx[(i, j)]]
                                                     + sign * coeff) % p
                    if any(vec):
                        forms.append(vec)
    form_rank = gf_rank(forms, p) if forms else 0
    return {
        "kind": kind,
        "field": f"GF({p})",
        "dim": d,
        "matrix_size": n,
        "num_patches_2x2": num_minors,
        "quadratic_form_rank": form_rank,
        "quadratic_form_ambient": len(monomials),
        "rank_counts": {str(k): v for k, v in sorted(counts.items())},
        "total_global_sections": 1 + counts.get(1, 0),
        "nonzero_global_sections": counts.get(1, 0),
        "nonzero_rank_one_global_sections": counts.get(1, 0),
    }


# ---------------------------------------------------------------------------
# evaluation matroids and contraction identity
# ---------------------------------------------------------------------------


def eval_matroid_info(basis: Sequence[Sequence[Sequence[Any]]]) -> Dict[str, Any]:
    """Evaluation matroid on matrix cells: functionals X -> X_ij on W."""
    d = len(basis)
    n = len(basis[0])
    funcs = []
    for i in range(n):
        for j in range(n):
            funcs.append(tuple(Fraction(basis[k][i][j]) for k in range(d)))
    loops = 0
    classes: Dict[Tuple[Fraction, ...], int] = {}
    for f in funcs:
        if all(x == 0 for x in f):
            loops += 1
            continue
        # normalize by first nonzero
        nz = next(x for x in f if x != 0)
        nf = tuple(x / nz for x in f)
        classes[nf] = classes.get(nf, 0) + 1
    sizes = sorted(classes.values(), reverse=True)
    return {
        "dim": d,
        "matrix_size": n,
        "ground_size": n * n,
        "num_loops": loops,
        "parallel_class_sizes": sizes,
        "num_nonloop_classes": len(sizes),
        "matroid_rank": len(sizes),
    }


def rank_generating_poly(class_sizes: Sequence[int], loops: int) -> Dict[str, Any]:
    """Rank generating polynomial R(x,y) = sum_S x^{r(E)-r(S)} y^{|S|-r(S)}
    for a matroid that is a parallel extension of a free matroid:
    R(x,y) = (1+y)^loops * prod_j (x + sum_{s=1}^{m_j} C(m_j,s) y^{s-1}).
    """
    from math import comb
    poly: Dict[Tuple[int, int], int] = {(0, 0): 1}

    def mul(p, q):
        out: Dict[Tuple[int, int], int] = {}
        for (a, b), va in p.items():
            for (c, e), vb in q.items():
                out[(a + c, b + e)] = out.get((a + c, b + e), 0) + va * vb
        return {k: v for k, v in out.items() if v != 0}

    loop_factor = {(0, j): comb(loops, j) for j in range(loops + 1)}
    poly = mul(poly, loop_factor)
    for m in class_sizes:
        f: Dict[Tuple[int, int], int] = {(1, 0): 1}
        for s in range(1, m + 1):
            key = (0, s - 1)
            f[key] = f.get(key, 0) + comb(m, s)
        poly = mul(poly, f)
    return {"expansions": {f"x^{a}y^{b}": v for (a, b), v in sorted(poly.items())}}


def brute_rank_generating_poly(class_sizes: Sequence[int], loops: int) -> Dict[str, int]:
    """Direct subset enumeration for a small parallel-class matroid."""
    elems = []
    for _ in range(loops):
        elems.append(None)  # loop
    for ci, m in enumerate(class_sizes):
        for _ in range(m):
            elems.append(ci)
    from math import comb
    out: Dict[str, int] = {}
    E = len(elems)
    k = len(class_sizes)
    for mask in range(1 << E):
        size = bin(mask).count("1")
        hit = set()
        for idx in range(E):
            if (mask >> idx) & 1 and elems[idx] is not None:
                hit.add(elems[idx])
        r = len(hit)
        key = f"x^{k - r}y^{size - r}"
        out[key] = out.get(key, 0) + 1
    return out


def contraction_identity_check(basis: Sequence[Sequence[Sequence[Any]]],
                               cells: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
    """Verify M(W)/D = M(W_D) on a declared finite cell set E'.

    W_D = {X in W : X_e = 0 for e in D}.  We verify for all disjoint D, X
    subsets of E' that
      r_M(X union D) - r_M(D) = dim W_D - dim W_{D union X}.
    """
    d = len(basis[0])
    m = len(cells)
    # coefficients needed: functionals for each cell on basis coords
    func = [[int(basis[k][i][j]) for k in range(d)] for (i, j) in cells]
    # dim W_S for every subset S of E'
    eq_cache: Dict[int, int] = {}

    def dimWS(mask: int) -> int:
        if mask in eq_cache:
            return eq_cache[mask]
        rows = [func[t] for t in range(m) if (mask >> t) & 1]
        r = rank_q(rows) if rows else 0
        val = d - r
        eq_cache[mask] = val
        return val

    def rM(mask: int) -> int:
        return d - dimWS(mask)

    verified = 0
    ok = True
    for D in range(1 << m):
        comp = ((1 << m) - 1) ^ D
        X = comp
        while True:
            lhs = rM(X | D) - rM(D)
            rhs = dimWS(D) - dimWS(D | X)
            if lhs != rhs:
                ok = False
            verified += 1
            if X == 0:
                break
            X = (X - 1) & comp
    return {
        "ground_size": m,
        "dim": d,
        "pairs_verified": verified,
        "identity_holds": bool(ok),
        "cap_pairs": verified,
    }


def contraction_example(basis: Sequence[Sequence[Sequence[Any]]],
                        cells: Sequence[Tuple[int, int]], remove: int,
                        all_cells: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
    """Matroid type of the slice hyperplane W_D for D={cell remove}."""
    # compute W_D basis in coordinates of W
    d = len(basis[0])
    i, j = cells[remove]
    eq = [[int(basis[k][i][j]) for k in range(d)]]
    coeff_basis = nullspace_q(eq, d)
    # convert coefficient vectors to matrices
    def to_mat(cvec):
        M = [[sum(cvec[k] * basis[k][a][b] for k in range(d))
              for b in range(len(basis[0]))] for a in range(len(basis[0]))]
        return M
    subspace = [to_mat(c) for c in coeff_basis]
    info = eval_matroid_info(subspace)
    # also symmetric difference with full evaluation matroid
    full = eval_matroid_info(basis)
    return {
        "contracted_cell": list(cells[remove]),
        "dim_after": info["dim"],
        "matrix_size": info["matrix_size"],
        "parallel_class_sizes": info["parallel_class_sizes"],
        "num_loops": info["num_loops"],
        "full_num_loops": full["num_loops"],
        "full_class_sizes": full["parallel_class_sizes"],
    }


# ---------------------------------------------------------------------------
# GF(3) sharp finite classification of subspaces of M_2
# ---------------------------------------------------------------------------


def gf_m2_subspace_classification(p: int = 3) -> Dict[str, Any]:
    """Classify all subspaces of M_2(F_p) (p=3) by invariants and duals."""
    subspaces: List[Tuple[Tuple[int, ...], ...]] = []
    for d in range(1, 5):
        for pivcols in _combinations(range(4), d):
            free = [c for c in range(4) if c not in pivcols]
            slots = []
            for i in range(d):
                for c in free:
                    if c > pivcols[i]:
                        slots.append((i, c))
            for vals in _product_ranges([p] * len(slots)):
                R = [[0] * 4 for _ in range(d)]
                for i in range(d):
                    R[i][pivcols[i]] = 1
                for (i, c), v in zip(slots, vals):
                    R[i][c] = v % p
                subspaces.append(tuple(tuple(row) for row in R))

    def mat_rank(v: Sequence[int]) -> int:
        a, b, c_, d_ = v
        if (a * d_ - b * c_) % p != 0:
            return 2
        return 1 if any(x % p for x in v) else 0

    def elems(base):
        d = len(base)
        out = []
        for coeff in _product_ranges([p] * d):
            if all(c == 0 for c in coeff):
                continue
            v = tuple(sum(coeff[k] * base[k][i] for k in range(d)) % p
                      for i in range(4))
            out.append(v)
        return out

    def trace_pair(u, w):
        A = [[u[0], u[1]], [u[2], u[3]]]
        B = [[w[0], w[1]], [w[2], w[3]]]
        return (A[0][0] * B[0][0] + A[0][1] * B[1][0]
                + A[1][0] * B[0][1] + A[1][1] * B[1][1]) % p

    def orth_complement(base):
        rows = []
        for b in base:
            coeff = []
            for k in range(4):
                e = [0] * 4
                e[k] = 1
                coeff.append(trace_pair(e, b))
            rows.append(coeff)
        return tuple(tuple(v) for v in gf_nullspace(rows, 4, p))

    def canonical_rref(rows):
        r, R, _ = gf_rref(rows, p)
        return tuple(tuple(row) for row in R)

    def eval_type(base):
        d = len(base)
        funcs = [tuple(base[i][k] % p for i in range(d)) for k in range(4)]
        loops = sum(1 for f in funcs if all(x == 0 for x in f))
        classes: Dict[Tuple[int, ...], int] = {}
        for f in funcs:
            nf = gf_normalize_line(f, p)
            if nf is not None:
                classes[nf] = classes.get(nf, 0) + 1
        return loops, tuple(sorted(classes.values(), reverse=True))

    tally: Dict[str, int] = {}
    dim_tally: Dict[int, int] = {}
    dual_involution_ok = True
    for base in subspaces:
        d = len(base)
        dim_tally[d] = dim_tally.get(d, 0) + 1
        es = elems(base)
        ranks = [mat_rank(v) for v in es]
        mr = min(ranks)
        Mr = max(ranks)
        dual = orth_complement(base)
        # canonicalize dual basis by rref
        dual_c = canonical_rref(dual)
        if orth_complement(dual_c) and canonical_rref(orth_complement(dual_c)) != canonical_rref(base):
            dual_involution_ok = False
        des = elems(dual_c)
        drank = [mat_rank(v) for v in des]
        dmr = min(drank) if drank else 0
        dMr = max(drank) if drank else 0
        loops, cls = eval_type(base)
        key = (d, mr, Mr, dmr, dMr, loops, cls,
               ranks.count(1), ranks.count(2))
        kstr = str(key)
        tally[kstr] = tally.get(kstr, 0) + 1
    return {
        "field": f"GF({p})",
        "nonzero_subspace_counts_by_dim": {str(k): v for k, v in sorted(dim_tally.items())},
        "nonzero_subspaces_total": len(subspaces),
        "zero_subspace_count": 1,
        "all_subspaces_total": len(subspaces) + 1,
        "dual_involution_holds": bool(dual_involution_ok),
        "type_tally": {
            "columns": ["dim", "minrank", "maxrank", "dual_minrank",
                        "dual_maxrank", "eval_loops", "eval_parallel_classes",
                        "num_rank1_nonzero", "num_rank2_nonzero"],
            "rows": [{"invariants": k, "count": v}
                     for k, v in sorted(tally.items())],
        },
        "cap_nonzero_subspaces": len(subspaces),
    }


# ---------------------------------------------------------------------------
# orthogonal complements, minrank/maxrank, regularized invariants, duality
# ---------------------------------------------------------------------------


def orthogonal_complement_basis(basis: Sequence[Sequence[Sequence[Any]]],
                                n: int) -> List[List[List[Fraction]]]:
    """Trace-orthogonal complement of a subspace of M_n over Q."""
    rows = []
    for B in basis:
        # tr(A B) = sum_{i,j} A_ij B_ji
        rows.append([Fraction(B[j][i]) for i in range(n) for j in range(n)])
    vecs = nullspace_q(rows, n * n)
    out = []
    for v in vecs:
        out.append([[v[i * n + j] for j in range(n)] for i in range(n)])
    return out


def verify_orth_complement(basis, comp, n) -> Dict[str, Any]:
    dim_sum_ok = (len(basis) + len(comp) == n * n)
    pair_ok = all(
        sum(A[i][j] * B[j][i] for i in range(n) for j in range(n)) == 0
        for A in basis for B in comp)
    return {
        "dim_sum_equals_n2": bool(dim_sum_ok),
        "pairing_vanish": bool(pair_ok),
        "dim_basis": len(basis),
        "dim_comp": len(comp),
        "n": n,
    }


def minrank_data() -> Dict[str, Any]:
    """Exact minrank/maxrank table and dual witnesses over Q."""
    W = wedderburn_data()
    P = W["P"]
    W_std = W["I2_tensor_M2_basis"]
    W_pauli = slice_matrices("pauli")
    W_triv = slice_matrices("trivial")
    W_alt = slice_matrices("alternating")
    D3 = diagonal_algebra_basis(3)
    D4 = diagonal_algebra_basis(4)
    F = fourier4_q()
    Finv = inv_q(F)
    # explicit rank witnesses
    # W_std: I_2 (x) E_11 has rank 2; I_2 (x) I_2 rank 4
    E11 = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
            for j in range(2)] for i in range(2)]
    B_E11 = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    B_I = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for copy in range(2):
        for a in range(2):
            for b in range(2):
                B_E11[2 * copy + a][2 * copy + b] = E11[a][b]
                B_I[2 * copy + a][2 * copy + b] = Fraction(1) if a == b else Fraction(0)
    std_min_witness = B_E11
    std_max_witness = B_I
    # W_pauli minrank witness: conjugate a rank-2 element via P (conjugation
    # preserves rank); we also verify membership exactly.
    pauli_min_witness = mat_mul(mat_mul(P, B_E11), W["P_inv"])
    pauli_max_witness = mat_mul(mat_mul(P, B_I), W["P_inv"])
    # W_triv rank-one witness from Fourier conjugation of E00
    E00_4 = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
              for j in range(4)] for i in range(4)]
    triv_min_witness = mat_mul(mat_mul(Finv, E00_4), F)
    triv_max_witness = W_triv[0]  # permutation matrix rank 4
    # W_alt = D W_triv D with D = diag(s)
    s = [1 if (((a >> 1) & 1) * (a & 1)) % 2 == 0 else -1 for a in range(4)]
    Ddiag = [[Fraction(s[i]) if i == j else Fraction(0) for j in range(4)]
             for i in range(4)]
    alt_min_witness = mat_mul(mat_mul(Ddiag, triv_min_witness), Ddiag)
    alt_max_witness = W_alt[0]
    # D3 / D4 witnesses
    d3_min = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
               for j in range(3)] for i in range(3)]
    d3_max = identity(3)
    d4_min = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
               for j in range(4)] for i in range(4)]
    d4_max = identity(4)

    def add_row(name, basis, min_w, max_w, n, minrank_bound):
        ok_min = rank_q(min_w) == minrank_bound and _in_span_Q(min_w, basis)
        ok_max = rank_q(max_w) == n and _in_span_Q(max_w, basis)
        return {
            "space": name,
            "n": n,
            "dim": len(basis),
            "minrank": rank_q(min_w),
            "maxrank": rank_q(max_w),
            "min_witness_rank": rank_q(min_w),
            "max_witness_rank": rank_q(max_w),
            "min_witness_in_space": bool(_in_span_Q(min_w, basis)),
            "max_witness_in_space": bool(_in_span_Q(max_w, basis)),
            "minrank_lower_bound": minrank_bound,
            "witness_valid": bool(ok_min and ok_max),
        }

    rows = [
        add_row("W_pauli", W_pauli, pauli_min_witness, pauli_max_witness, 4, 2),
        add_row("W_triv", W_triv, triv_min_witness, triv_max_witness, 4, 1),
        add_row("W_alt", W_alt, alt_min_witness, alt_max_witness, 4, 1),
        add_row("W_std", W_std, std_min_witness, std_max_witness, 4, 2),
        add_row("D3", D3, d3_min, d3_max, 3, 1),
        add_row("D4", D4, d4_min, d4_max, 4, 1),
    ]

    # orthogonal complements and dual witnesses
    def comp_witness_row(name, basis, n, min_w, max_w):
        comp = orthogonal_complement_basis(basis, n)
        chk = verify_orth_complement(basis, comp, n)
        min_in = _in_span_Q(min_w, comp)
        max_in = _in_span_Q(max_w, comp)
        return {
            "space": name,
            "n": n,
            "dim": len(basis),
            "comp_dim": len(comp),
            "comp_minrank_witness_rank": rank_q(min_w),
            "comp_maxrank_witness_rank": rank_q(max_w),
            "comp_min_witness_in_comp": bool(min_in),
            "comp_max_witness_in_comp": bool(max_in),
            "comp_minrank": rank_q(min_w) if min_in else None,
            "comp_maxrank": rank_q(max_w) if max_in else None,
            "orth_complement_ok": bool(chk["dim_sum_equals_n2"]
                                       and chk["pairing_vanish"]),
        }

    # W_std^perp: block matrices [[A,B],[C,-A]] with A,B,C in M_2.
    # rank-one witness E_{0,2} (copy0 coord0 -> copy1 coord0);
    # rank-4 witness diag(I_2,-I_2).
    std_c_min = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    std_c_min[0][2] = Fraction(1)
    std_c_max = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for i in range(2):
        std_c_max[i][i] = Fraction(1)
        std_c_max[2 + i][2 + i] = Fraction(-1)
    # W_pauli^perp = P (W_std^perp) P^{-1}
    pauli_c_min = mat_mul(mat_mul(P, std_c_min), W["P_inv"])
    pauli_c_max = mat_mul(mat_mul(P, std_c_max), W["P_inv"])
    # W_triv^perp = F^{-1} (D4^perp) F; D4^perp is zero-diagonal M_4
    zero_diag_rank1 = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    zero_diag_rank1[0][1] = Fraction(1)
    zero_diag_rank4 = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for i in range(4):
        zero_diag_rank4[i][(i + 1) % 4] = Fraction(1)  # 4-cycle permutation
    triv_c_min = mat_mul(mat_mul(Finv, zero_diag_rank1), F)
    triv_c_max = mat_mul(mat_mul(Finv, zero_diag_rank4), F)
    # W_alt = D W_triv D -> complement = D W_triv^perp D
    alt_c_min = mat_mul(mat_mul(Ddiag, triv_c_min), Ddiag)
    alt_c_max = mat_mul(mat_mul(Ddiag, triv_c_max), Ddiag)
    # D3^perp: zero-diagonal M_3; rank-one E01, rank-3 3-cycle
    d3_c_min = [[Fraction(0) for _ in range(3)] for _ in range(3)]
    d3_c_min[0][1] = Fraction(1)
    d3_c_max = [[Fraction(0) for _ in range(3)] for _ in range(3)]
    for i in range(3):
        d3_c_max[i][(i + 1) % 3] = Fraction(1)
    # D4^perp witnesses before conjugation are zero_diag_rank1/rank4
    comp_rows = [
        comp_witness_row("W_pauli^perp", W_pauli, 4, pauli_c_min, pauli_c_max),
        comp_witness_row("W_triv^perp", W_triv, 4, triv_c_min, triv_c_max),
        comp_witness_row("W_alt^perp", W_alt, 4, alt_c_min, alt_c_max),
        comp_witness_row("W_std^perp", W_std, 4, std_c_min, std_c_max),
        comp_witness_row("D3^perp", D3, 3, d3_c_min, d3_c_max),
        comp_witness_row("D4^perp", D4, 4, zero_diag_rank1, zero_diag_rank4),
    ]
    # double complement check for W_std
    comp_std = orthogonal_complement_basis(W_std, 4)
    double_std = orthogonal_complement_basis(comp_std, 4)
    double_ok = _in_span_Q(W_std[0], double_std) and len(double_std) == len(W_std)
    return {
        "rows": rows,
        "complement_rows": comp_rows,
        "double_complement_W_std_ok": bool(double_ok),
    }


def minrank_nonmonotone_certificate() -> Dict[str, Any]:
    """Exact restriction S <= T along which slice-space minrank increases.

    T = |0>_A (x) E_00 + |1>_A (x) diag(0,1,1,1) on A (2) x B (4) x C (4).
    Its A-slice space is W = span{E_00, diag(0,1,1,1)}, minrank = 1.
    Restricting with local map P = diag(0,1,1,1) on party B gives slice space
    P W = span{0, diag(0,1,1,1)}, minrank = 3 > 1.
    """
    E00 = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
            for j in range(4)] for i in range(4)]
    D = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for i in range(1, 4):
        D[i][i] = Fraction(1)
    P = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for i in range(1, 4):
        P[i][i] = Fraction(1)
    W = [E00, D]
    # tensor T dict over (a,b,c): T[(0,b,c)] = E00[b][c]; T[(1,b,c)] = D[b][c]
    T: Dict[Tuple[int, int, int], Fraction] = {}
    for a, M in enumerate(W):
        for b in range(4):
            for c in range(4):
                if M[b][c] != 0:
                    T[(a, b, c)] = M[b][c]
    P_id = identity(2)
    I4 = identity(4)
    S_tensor = apply_local_maps(T, [P_id, P, I4], out_dims=[2, 4, 4])
    # A-slice spaces of T and S
    def slice_space_from_tensor(Td, a_dim, b_dim, c_dim):
        mats = []
        for a in range(a_dim):
            M = [[Fraction(0) for _ in range(c_dim)] for _ in range(b_dim)]
            for b in range(b_dim):
                for c in range(c_dim):
                    M[b][c] = Td.get((a, b, c), Fraction(0))
            mats.append(M)
        # remove zero slices
        return [M for M in mats if any(x != 0 for row in M for x in row)]
    W_T = slice_space_from_tensor(T, 2, 4, 4)
    W_S = slice_space_from_tensor(S_tensor, 2, 4, 4)
    min_T = min(rank_q(M) for M in W_T)
    min_S = min(rank_q(M) for M in W_S)
    # normalization failure: <r>_3 slice space D_r has minrank 1
    norm_fail = []
    for r in (2, 3, 4):
        Dr = diagonal_algebra_basis(r)
        norm_fail.append({"r": r, "minrank_D_r": min(rank_q(M) for M in Dr)})
    return {
        "T_support": len(T),
        "restriction_local_map_P_rank": rank_q(P),
        "slice_minrank_T": min_T,
        "slice_minrank_S": min_S,
        "strict_increase": bool(min_S > min_T),
        "normalization_failures": norm_fail,
        "T": {str(list(k)): str(v) for k, v in sorted(T.items())},
        "S_tensor": {str(list(k)): str(v) for k, v in sorted(S_tensor.items())},
    }


def tensor_power_minrank_certificate() -> Dict[str, Any]:
    """Exact n=2 certificates for minrank multiplicativity of W_pauli/W_triv."""
    Wd = wedderburn_data()
    B = Wd["I2_tensor_M2_basis"]

    def kron(A, Bm):
        nA, mA = len(A), len(A[0])
        nB, mB = len(Bm), len(Bm[0])
        out = [[Fraction(0) for _ in range(mA * mB)] for _ in range(nA * nB)]
        for ia in range(nA):
            for ja in range(mA):
                for ib in range(nB):
                    for jb in range(mB):
                        out[ia * nB + ib][ja * mB + jb] = A[ia][ja] * Bm[ib][jb]
        return out

    def flat(M):
        return [x for row in M for x in row]

    kr = [kron(B[a], B[b]) for a in range(4) for b in range(4)]

    def perm_idx(idx):
        i0 = (idx >> 3) & 1
        i1 = (idx >> 2) & 1
        i2 = (idx >> 1) & 1
        i3 = idx & 1
        return i0 * 8 + i2 * 4 + i1 * 2 + i3

    def reorder(M):
        out = [[Fraction(0) for _ in range(16)] for _ in range(16)]
        for i in range(16):
            for j in range(16):
                out[perm_idx(i)][perm_idx(j)] = M[i][j]
        return out
    krp = [flat(reorder(M)) for M in kr]
    I4 = identity(4)
    target = []
    for a in range(4):
        for b in range(4):
            E = [[Fraction(1) if (i == a and j == b) else Fraction(0)
                  for j in range(4)] for i in range(4)]
            target.append(flat(kron(I4, E)))
    R1 = krp
    R2 = target
    span_rank = rank_q(R1 + R2)
    std_power_equals_I4_tensor_M4 = (rank_q(R1) == 16 and span_rank == 16)
    # rank formula check on basis matrices I4 (x) E_ij
    target_ranks = sorted({rank_q([[target[idx][i * 16 + j]
                                   for j in range(16)] for i in range(16)])
                           for idx in range(16)})
    # W_triv^2: Fourier-conjugated basis D_a diagonal 4x4; products D_a (x) D_b
    F = fourier4_q()
    Finv = inv_q(F)
    Ms_triv = slice_matrices("trivial")
    Dbasis = [mat_mul(mat_mul(F, M), Finv) for M in Ms_triv]
    Dprod = [kron(Da, Db) for Da in Dbasis for Db in Dbasis]
    # Each D_a (x) D_b is diagonal 16x16 (verify), and the 16 diagonal
    # products span the full 16-dim diagonal matrix space.
    all_diag = all(
        all(M[i][j] == 0 for i in range(16) for j in range(16) if i != j)
        for M in Dprod)
    diag_unit = []
    for p in range(16):
        E = [[Fraction(1) if (i == p and j == p) else Fraction(0)
              for j in range(16)] for i in range(16)]
        diag_unit.append(flat(E))
    triv_span_ok = (rank_q([flat(M) for M in Dprod] + diag_unit) == 16
                    and all(rank_q([flat(M) for M in Dprod] + [u]) == 16
                            for u in diag_unit))
    # explicit rank-one element in W_triv^{x2}: conjugate E_00 by F^{-1}
    # on each factor; check E_00 lies in the Fourier-diagonal span and that
    # the conjugated matrix lies in the original Kronecker basis span.
    baseline_kron = [kron(Ma, Mb) for Ma in Ms_triv for Mb in Ms_triv]
    E16 = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
            for j in range(16)] for i in range(16)]
    F2 = kron(F, F)
    F2inv = inv_q(F2)
    rank1_power = mat_mul(mat_mul(F2inv, E16), F2)
    e16_in_diag_span = _in_span_Q(E16, Dprod)
    rank1_power_ok = (rank_q(rank1_power) == 1
                      and e16_in_diag_span
                      and _in_span_Q(rank1_power, baseline_kron))
    return {
        "W_std_power2_equals_I4_tensor_M4_after_factor_reorder": bool(std_power_equals_I4_tensor_M4),
        "span_rank_basis_plus_target": span_rank,
        "ranks_of_I4_tensor_Eij_basis": target_ranks,
        "minrank_W_std_power1": 2,
        "minrank_W_std_power2": 4,
        "minrank_formula_pauli_power_n": "2^n (n>=1)",
        "W_triv_power2_fourier_diagonal": bool(all_diag),
        "W_triv_power2_spans_diagonal16": bool(triv_span_ok),
        "minrank_W_triv_power1": 1,
        "minrank_W_triv_power2": 1,
        "minrank_formula_triv_power_n": "1^n = 1 (n>=1)",
        "rank_one_witness_W_triv_power2_in_span": bool(rank1_power_ok),
    }


def algebra_tensor_balanced_report() -> Dict[str, Any]:
    """Exact singleton Gram check for the 3-party algebra tensors."""
    out: Dict[str, Any] = {}
    for kind in ("trivial", "pauli"):
        T = algebra_tensor(kind)
        norm2 = Fraction(sum((v * v for v in T.values()), Fraction(0)))
        grams = []
        for party in range(3):
            d = 4
            K = [[Fraction(0) for _ in range(d)] for _ in range(d)]
            for a in range(d):
                for b in range(d):
                    for c in range(d):
                        va = T.get(tuple((a if i == party else x) for i, x in enumerate((a, b, c))), Fraction(0))
                        if va == 0:
                            continue
                        for ap in range(d):
                            vp = T.get(tuple((ap if i == party else x) for i, x in enumerate((a, b, c))), Fraction(0))
                            if vp:
                                K[a][ap] += va * vp
            scalar = norm2 / d
            ok = all(K[i][j] == (scalar if i == j else 0) for i in range(d) for j in range(d))
            grams.append({"party": party, "gram_matrix": [[str(x) for x in row] for row in K],
                          "scalar": str(scalar), "balanced": bool(ok)})
        out[kind] = {"norm_sq": str(norm2), "parts": grams,
                     "balanced": all(g["balanced"] for g in grams),
                     "profile": [4, 4, 4]}
    return out
