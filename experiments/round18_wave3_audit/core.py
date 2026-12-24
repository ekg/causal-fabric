"""Exact core for the Round-18 Wave-3 independent adversarial audit lane.

Owned lane paths only.  All arithmetic is exact: Python ``int`` and
:class:`fractions.Fraction` (plus finite-field tables / GF(2) bit masks).
No floating point, randomness, wall clock, third-party library or sibling
lane import occurs anywhere in this lane.  Committed target lanes are read
only as text/JSON/TSV by the runner/sections; they are never imported.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]

CAPS = {
    "operator_maxrank_grid": "coeffs in {-1,0,1}^dimW, at most 3^4 = 81 tuples",
    "operator_gf3_enumeration": "dim W <= 4, at most 3^4 = 81 elements",
    "operator_blowup_d_max": 2,
    "coherent_tensor_power_n_max": 2,
    "coherent_matrix_dim_max": 16,
    "coherent_target_n_max": 8,
    "moment_support_max": 512,
    "moment_gram_side_max": 64,
    "moment_charpoly_side_max": 9,
    "moment_cocycle_enumeration": "all 2^9 = 512 free-bit assignments",
    "moment_gauge_enumeration": "all 4^4 = 256 exponent tuples",
    "ca_n_max": 64,
    "ca_declared_n_range": [4, 60],
    "note": "bounded exact computations certify finite facts only",
}


# ---------------------------------------------------------------------------
# small integer helpers
# ---------------------------------------------------------------------------

def gcd_int(a: int, b: int) -> int:
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def lcm_int(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd_int(a, b)


# ---------------------------------------------------------------------------
# exact rational matrix algebra
# ---------------------------------------------------------------------------

def zeros(m: int, n: int) -> Matrix:
    return [[F(0)] * n for _ in range(m)]


def eye(n: int) -> Matrix:
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


def mat_copy(A: Sequence[Sequence[F]]) -> Matrix:
    return [[F(x) for x in row] for row in A]


def transpose(A: Sequence[Sequence[F]]) -> Matrix:
    if not A:
        return []
    return [[F(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def mat_mul(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    if not A or not B:
        return []
    m, k, n = len(A), len(B), len(B[0])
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


def mat_add(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[F(A[i][j]) + F(B[i][j]) for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[F]], c: F) -> Matrix:
    return [[F(c) * F(x) for x in row] for row in A]


def kron(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    m, n = len(A), len(A[0])
    p, q = len(B), len(B[0])
    return [[F(A[i // p][j // q]) * F(B[i % p][j % q])
             for j in range(n * q)] for i in range(m * p)]


def rref(rows: Sequence[Sequence[F]], ncols: int):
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


def rank(rows: Sequence[Sequence[F]], ncols: Optional[int] = None) -> int:
    if not rows:
        return 0
    if ncols is None:
        ncols = len(rows[0])
    return len(rref(rows, ncols)[0])


def rank_mod_p(M: Sequence[Sequence[F]], p: int) -> int:
    A = [[int(x) % p for x in row] for row in M]
    m, n = len(A), len(A[0]) if A else 0
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        A[r] = [(x * inv) % p for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] % p:
                f = A[i][c]
                A[i] = [(A[i][j] - f * A[r][j]) % p for j in range(n)]
        r += 1
    return r


def nullspace_basis(rows: Sequence[Sequence[F]], ncols: int) -> List[List[F]]:
    red, piv = rref(rows, ncols)
    pivset = set(piv)
    free = [c for c in range(ncols) if c not in pivset]
    basis: List[List[F]] = []
    for fc in free:
        v = [F(0)] * ncols
        v[fc] = F(1)
        for row, p in zip(red, piv):
            v[p] = -row[fc]
        basis.append(v)
    return basis


def det(M: Sequence[Sequence[F]]) -> F:
    n = len(M)
    A = [[F(x) for x in r] for r in M]
    sign = F(1)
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
            sign = -sign
        pv = A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / pv
                for j in range(c, n):
                    A[i][j] -= f * A[c][j]
    out = sign
    for i in range(n):
        out *= A[i][i]
    return out


def charpoly(M: Sequence[Sequence[F]]) -> List[F]:
    """Faddeev-LeVerrier characteristic polynomial, descending coefficients."""
    n = len(M)
    if n == 0:
        return [F(1)]
    A = mat_copy(M)
    c = [F(1)]
    B = zeros(n, n)
    for k in range(1, n + 1):
        AB = mat_mul(A, B)
        B = [[AB[i][j] + (c[-1] if i == j else F(0)) for j in range(n)]
             for i in range(n)]
        ABk = mat_mul(A, B)
        tr = sum(ABk[i][i] for i in range(n))
        c.append(-tr / k)
    return c


def mat_in_span(cols: Sequence[Sequence[F]], target: Sequence[F]) -> bool:
    if not cols:
        return all(F(x) == 0 for x in target)
    n = len(target)
    base = [[F(cols[j][i]) for j in range(len(cols))] for i in range(n)]
    aug = [base[i] + [F(target[i])] for i in range(n)]
    return rank(base, len(cols)) == rank(aug, len(cols) + 1)


# ---------------------------------------------------------------------------
# tensors
# ---------------------------------------------------------------------------

def from_terms(terms: Iterable[Tuple[Tuple[int, ...], F]]) -> Dict[Tuple[int, ...], F]:
    out: Dict[Tuple[int, ...], F] = {}
    for k, v in terms:
        out[tuple(k)] = out.get(tuple(k), F(0)) + F(v)
    return {k: v for k, v in out.items() if v != 0}


def apply_local_matrices(
    T: Dict[Tuple[int, ...], F], dims: Sequence[int],
    maps: Sequence[Sequence[Sequence[F]]]
) -> Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]:
    cur = dict(T)
    cdims = list(dims)
    k = len(dims)
    for p in range(k):
        M = maps[p]
        dout = len(M)
        nxt: Dict[Tuple[int, ...], F] = {}
        for key, val in cur.items():
            lab = key[p]
            for r in range(dout):
                a = F(M[r][lab])
                if a:
                    nk = list(key)
                    nk[p] = r
                    nk = tuple(nk)
                    nxt[nk] = nxt.get(nk, F(0)) + val * a
        cur = {kk: vv for kk, vv in nxt.items() if vv != 0}
        cdims[p] = dout
    return tuple(cdims), cur


def scalar_mul_tensor(T: Dict[Tuple[int, ...], F], c: F) -> Dict[Tuple[int, ...], F]:
    return {k: v * F(c) for k, v in T.items() if v * F(c) != 0}


def flatten(T: Dict[Tuple[int, ...], F], dims: Sequence[int], mask: int) -> Matrix:
    k = len(dims)
    rows = [i for i in range(k) if (mask >> i) & 1]
    cols = [i for i in range(k) if not ((mask >> i) & 1)]
    ridx = {tuple(v): i for i, v in enumerate(product(*[range(dims[p]) for p in rows]))}
    cidx = {tuple(v): j for j, v in enumerate(product(*[range(dims[p]) for p in cols]))}
    M = [[F(0)] * len(cidx) for _ in range(len(ridx))]
    for key, val in T.items():
        i = ridx[tuple(key[p] for p in rows)]
        j = cidx[tuple(key[p] for p in cols)]
        M[i][j] += val
    return M


def gram_for_cut(T: Dict[Tuple[int, ...], F], dims: Sequence[int], mask: int) -> Matrix:
    M = flatten(T, dims, mask)
    return mat_mul(M, transpose(M))


def gram_is_flat(G: Sequence[Sequence[F]], r: int) -> bool:
    if r == 0:
        return False
    tr = sum(G[i][i] for i in range(len(G)))
    c = tr / r
    G2 = mat_mul(G, G)
    return all(G2[i][j] == c * G[i][j]
               for i in range(len(G)) for j in range(len(G)))


def reduced_cut_profile(T: Dict[Tuple[int, ...], F], dims: Sequence[int], mask: int) -> dict:
    """Use the smaller side of the cut for Gram spectrum; also record full side."""
    k = len(dims)
    comp = ((1 << k) - 1) ^ mask
    used = comp if bin(mask).count("1") > bin(comp).count("1") else mask
    G = gram_for_cut(T, dims, used)
    r = rank(G)
    tr = sum(G[i][i] for i in range(len(G)))
    cp = charpoly(G)
    return {
        "mask": mask,
        "gram_mask_used": used,
        "gram_side": len(G),
        "rank": r,
        "trace": str(tr),
        "flat": gram_is_flat(G, r),
        "reduced_charpoly": [str(x) for x in cp],
    }


def full_gram_profile(T: Dict[Tuple[int, ...], F], dims: Sequence[int], mask: int) -> dict:
    G = gram_for_cut(T, dims, mask)
    r = rank(G)
    tr = sum(G[i][i] for i in range(len(G)))
    return {
        "mask": mask,
        "gram": [[str(x) for x in row] for row in G],
        "gram_side": len(G),
        "rank": r,
        "trace": str(tr),
        "flat": gram_is_flat(G, r),
    }


def profile_ranks(T: Dict[Tuple[int, ...], F], dims: Sequence[int], masks: Sequence[int]) -> List[int]:
    out = []
    for m in masks:
        k = len(dims)
        comp = ((1 << k) - 1) ^ m
        used = comp if bin(m).count("1") > bin(comp).count("1") else m
        out.append(rank(gram_for_cut(T, dims, used)))
    return out


def pt_rank4(T: Dict[Tuple[int, ...], F]) -> int:
    """Partial-transpose rank of rho_01 in leg 0 for a 4-party dims-(4,4,4,4) tensor."""
    M = flatten(T, (4, 4, 4, 4), 0b0011)
    R = mat_mul(M, transpose(M))
    P = [[F(0)] * 16 for _ in range(16)]
    for i0 in range(4):
        for i1 in range(4):
            for j0 in range(4):
                for j1 in range(4):
                    P[j0 * 4 + i1][i0 * 4 + j1] = R[i0 * 4 + i1][j0 * 4 + j1]
    return rank(P)


def tensor_equal(A: Dict[Tuple[int, ...], F], B: Dict[Tuple[int, ...], F]) -> bool:
    keys = set(A) | set(B)
    return all(A.get(k, F(0)) == B.get(k, F(0)) for k in keys)


# ---------------------------------------------------------------------------
# GF(4) multiplication tables and OA tensors
# ---------------------------------------------------------------------------

def gf4_correct(a: int, b: int) -> int:
    """GF(4)=F_2[w]/(w^2+w+1); encoding lowbit + highbit*w."""
    a0, a1 = a & 1, a >> 1
    b0, b1 = b & 1, b >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def gf4_buggy(x: int, y: int) -> int:
    """Historical geometry_monotones/operator_matroids multiplication (not a field)."""
    a, b = x >> 1, x & 1
    c, d = y >> 1, y & 1
    return (((a * c) ^ (b * d)) << 1) | ((a * d) ^ (b * c) ^ (b * d))


def gf4_table(mul) -> List[List[int]]:
    return [[mul(a, b) for b in range(4)] for a in range(4)]


def gf4_field_axioms(mul) -> dict:
    els = range(4)
    comm = all(mul(a, b) == mul(b, a) for a in els for b in els)
    assoc = all(mul(mul(a, b), c) == mul(a, mul(b, c))
                for a in els for b in els for c in els)
    distrib = all(mul(a, b ^ c) == (mul(a, b) ^ mul(a, c))
                  for a in els for b in els for c in els)
    ident1 = all(mul(1, a) == a for a in els)
    inverses = all(any(mul(a, b) == 1 for b in els) for a in range(1, 4))
    return {"commutative": comm, "associative": assoc,
            "distributive": distrib, "identity_1": ident1,
            "nonzero_inverses": inverses,
            "is_field": comm and assoc and distrib and ident1 and inverses}


def tensor_T_trivial() -> Dict[Tuple[int, ...], F]:
    return {(a, b, a ^ b, a ^ b): F(1) for a in range(4) for b in range(4)}


def tensor_T_pauli() -> Dict[Tuple[int, ...], F]:
    return {(a, b, a ^ b, a ^ b): F(-1 if (((a >> 1) & 1) & (b & 1)) else 1)
            for a in range(4) for b in range(4)}


def tensor_T_alt() -> Dict[Tuple[int, ...], F]:
    s = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = (a >> 1) & 1, a & 1
            b1, b2 = (b >> 1) & 1, b & 1
            s[(a, b, a ^ b, a ^ b)] = F(-1 if (a1 * b2 + a2 * b1) % 2 else 1)
    return s


def tensor_K4() -> Dict[Tuple[int, ...], F]:
    s = {}
    for i, j, k, l in product((0, 1), repeat=4):
        s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = F(1)
    return s


def tensor_OA(mul, minus: bool = False, convention: str = "i_plus_omega_j") -> Dict[Tuple[int, ...], F]:
    s = {}
    for i in range(4):
        for j in range(4):
            if convention == "i_plus_omega_j":
                w = mul(i, 2) ^ j
            else:
                w = i ^ mul(2, j)
            key = (i, j, i ^ j, w)
            v = -1 if (minus and i == 0 and j == 0) else 1
            s[key] = s.get(key, F(0)) + F(v)
    return {k: v for k, v in s.items() if v != 0}


def tensor_MM2() -> Dict[Tuple[int, ...], F]:
    # cyclic M_2 = sum e_(2i+j) tensor e_(2j+l) tensor e_(2l+i) (moment/heterodox convention)
    s = {}
    for i, j, l in product((0, 1), repeat=3):
        s[(2 * i + j, 2 * j + l, 2 * l + i)] = F(1)
    return s


def tensor_unit(r: int, k: int, d: int) -> Dict[Tuple[int, ...], F]:
    return {tuple([j] * k): F(1) for j in range(r)}


def tensor_Tx() -> Dict[Tuple[int, ...], F]:
    return {(0, 0, 0): F(1), (0, 1, 1): F(1)}


def tensor_Td() -> Dict[Tuple[int, ...], F]:
    return {(0, 0, 0): F(1), (1, 1, 1): F(1)}


def tensor_W3() -> Dict[Tuple[int, ...], F]:
    return {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)}


def tensor_from_slices(S: Sequence[Sequence[Sequence[int]]]) -> Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F]]:
    dA, dB, dC = len(S), len(S[0]), len(S[0][0])
    T = {}
    for a, M in enumerate(S):
        for b in range(dB):
            for c in range(dC):
                if M[b][c]:
                    T[(a, b, c)] = F(M[b][c])
    return (dA, dB, dC), T


def tensor_skew_space() -> Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F], List[Matrix]]:
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    slices = [[[F(x) for x in row] for row in A] for A in (A1, A2, A3)]
    dims, T = tensor_from_slices([A1, A2, A3])
    return dims, T, slices


def tensor_s_prime() -> Tuple[Tuple[int, ...], Dict[Tuple[int, ...], F], List[Matrix]]:
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    slices = [[[F(x) for x in row] for row in A] for A in (N1, N2, N3)]
    dims, T = tensor_from_slices([N1, N2, N3])
    return dims, T, slices


def rank_of_combination(W: Sequence[Sequence[Sequence[F]]], coeffs: Sequence[F]) -> int:
    d = len(W[0])
    M = zeros(d, d)
    for c, Mi in zip(coeffs, W):
        for i in range(d):
            for j in range(d):
                M[i][j] += F(c) * F(Mi[i][j])
    return rank(M, d)


def shrink_defect(W: Sequence[Sequence[Sequence[F]]], U_basis: Sequence[Sequence[F]]) -> dict:
    n = len(W[0])
    rows: List[List[F]] = []
    for M in W:
        for u in U_basis:
            rows.append([sum(F(M[i][j]) * F(u[j]) for j in range(n)) for i in range(n)])
    dimWU = rank(rows, n) if rows else 0
    return {"n": n, "U_dim": len(U_basis), "dim_W_U": dimWU,
            "defect": len(U_basis) - dimWU}


def slice_space_basis(T: Dict[Tuple[int, ...], F], dims: Sequence[int],
                      row: int, col: int, fixed: Sequence[int]) -> List[Matrix]:
    mats: List[Matrix] = []
    for fval in product(*[range(dims[p]) for p in fixed]):
        M = zeros(dims[row], dims[col])
        for key, val in T.items():
            if tuple(key[p] for p in fixed) == fval:
                M[key[row]][key[col]] += val
        mats.append(M)
    d = dims[row] * dims[col]
    vecs = [[x for r in M for x in r] for M in mats]
    red, _ = rref(vecs, d)
    return [[[r[i * dims[col] + j] for j in range(dims[col])] for i in range(dims[row])]
            for r in red]


def slice_space_dim(T: Dict[Tuple[int, ...], F], dims: Sequence[int],
                    row: int, col: int, fixed: Sequence[int]) -> int:
    return len(slice_space_basis(T, dims, row, col, fixed))


def span_basis(mats: Sequence[Matrix], d: int) -> List[Matrix]:
    vecs = [[x for r in M for x in r] for M in mats]
    if not vecs:
        return []
    red, _ = rref(vecs, d * d)
    return [[[r[i * d + j] for j in range(d)] for i in range(d)] for r in red]


def mul_all(basis: Sequence[Matrix]) -> List[Matrix]:
    return [mat_mul(A, B) for A in basis for B in basis]


def centre_dim(basis: Sequence[Matrix], d: int) -> int:
    eq = []
    for B in basis:
        for i in range(d):
            for j in range(d):
                row = [F(0)] * (d * d)
                for k in range(d):
                    row[i * d + k] += B[k][j]
                    row[k * d + j] -= B[i][k]
                eq.append(row)
    return len(nullspace_basis(eq, d * d))


def trace_form_rank(basis: Sequence[Matrix], d: int) -> int:
    n = len(basis)
    M = zeros(n, n)
    for i in range(n):
        for j in range(n):
            P = mat_mul(basis[i], basis[j])
            M[i][j] = sum(P[k][k] for k in range(d))
    return rank(M, n)


def slice_algebra_report(T: Dict[Tuple[int, ...], F], dims: Sequence[int] = (4, 4, 4, 4)) -> dict:
    W = slice_space_basis(T, dims, 0, 1, (2, 3))
    dimL = len(W)
    wordspans = []
    mats = W
    for _ in range(3):
        B = span_basis(mats, 4)
        wordspans.append(len(B))
        mats = mul_all(B)
    A = span_basis(W + mul_all(W), 4)
    if len(A) < 16:
        A = span_basis(A + mul_all(A), 4)
    gen = 1 if dimL == len(A) else 2
    return {
        "dim_L": dimL,
        "dim_A": len(A),
        "wordspans": wordspans,
        "centre_dim": centre_dim(A, 4),
        "trace_form_rank": trace_form_rank(A, 4),
        "semisimple": trace_form_rank(A, 4) == len(A),
        "generation_degree": gen,
    }


# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials for the CA audit
# ---------------------------------------------------------------------------

def gf2_cyclic_shift(a: int, j: int, n: int) -> int:
    full = (1 << n) - 1
    a &= full
    if j == 0:
        return a
    j %= n
    return ((a << j) | (a >> (n - j))) & full


def gf2_cyclic_mul(a: int, b: int, n: int) -> int:
    full = (1 << n) - 1
    res = 0
    x = b & full
    for i in range(n):
        if (a >> i) & 1:
            res ^= x
        x = ((x << 1) & full) | (x >> (n - 1))
    return res & full


def gf2_cyclic_inv(a: int, n: int) -> Optional[int]:
    full = (1 << n) - 1
    a &= full
    rows = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (gf2_cyclic_shift(a, j, n) >> i) & 1:
                row |= 1 << j
        if i == 0:
            row |= 1 << n
        rows.append(row)
    r = 0
    piv = []
    for c in range(n):
        p = None
        for i in range(r, n):
            if (rows[i] >> c) & 1:
                p = i
                break
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        for i in range(n):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= rows[r]
        piv.append((r, c))
        r += 1
    for i in range(r, n):
        if (rows[i] >> n) & 1:
            return None
    q = 0
    for rr, c in piv:
        if (rows[rr] >> n) & 1:
            q |= 1 << c
    return q


def mask_support(mask: int, n: int) -> List[int]:
    return [i for i in range(n) if (mask >> i) & 1]


def circular_radius(mask: int, n: int) -> int:
    s = mask_support(mask, n)
    if not s:
        return 0
    return max(min(e, n - e) for e in s)


def decimate_mask(mask: int, n: int, m: int) -> int:
    out = 0
    for e in mask_support(mask, n):
        out |= 1 << ((m * e) % n)
    return out


def ball_mask(n: int, R: int) -> int:
    out = 0
    for e in range(n):
        if min(e, n - e) <= R:
            out |= 1 << e
    return out


def units_mod(n: int) -> List[int]:
    return [m for m in range(1, n) if gcd_int(m, n) == 1]


def layout_min_radius(mask: int, n: int) -> Tuple[int, int]:
    best = None
    arg = None
    for m in units_mod(n):
        r = circular_radius(decimate_mask(mask, n, m), n)
        if best is None or r < best:
            best, arg = r, m
    assert best is not None and arg is not None
    return best, arg


def p150_mask(n: int) -> int:
    return 1 | 2 | (1 << (n - 1))


# ---------------------------------------------------------------------------
# coherent n=2 twists, boxes, Fourier, Pauli algebra
# ---------------------------------------------------------------------------

def phase_coherent(kind: str, a: int, b: int) -> int:
    if kind == "trivial":
        return 1
    if kind == "pauli":
        return -1 if (((a >> 1) & 1) & (b & 1)) else 1
    raise ValueError(kind)


def power_phase(kind: str, A: int, B: int, n: int) -> int:
    if kind == "trivial":
        return 1
    out = 1
    for j in range(n):
        shift = 2 * (n - 1 - j)
        a = (A >> shift) & 3
        b = (B >> shift) & 3
        out *= phase_coherent("pauli", a, b)
    return out


def twisted_power(kind: str, n: int) -> Tuple[int, Dict[Tuple[int, ...], F]]:
    N = 4 ** n
    T = {}
    for A in range(N):
        for B in range(N):
            C = A ^ B
            T[(A, B, C, C)] = F(power_phase(kind, A, B, n))
    return N, T


def box_terms(kind: str, n: int, box: Sequence[Sequence[int]]) -> List[Tuple[Tuple[int, int, int, int], F]]:
    N, T = twisted_power(kind, n)
    sets = [set(x) for x in box]
    out = []
    for k, v in T.items():
        if all(k[i] in sets[i] for i in range(4)):
            out.append((k, v))
    out.sort()
    return out


def maps_from_box_terms(terms: Sequence[Tuple[Tuple[int, int, int, int], F]], n: int) -> List[Matrix]:
    N = 4 ** n
    r = len(terms)
    maps = [zeros(r, N) for _ in range(4)]
    for j, (k, v) in enumerate(terms):
        for leg in range(4):
            maps[leg][j][k[leg]] = F(1) if leg < 3 else F(1) / F(v)
    return maps


def contract_with_maps(T: Dict[Tuple[int, ...], F], maps: Sequence[Matrix]) -> Dict[Tuple[int, ...], F]:
    out: Dict[Tuple[int, ...], F] = {}
    k = len(maps)
    for key, val in T.items():
        choices = []
        for leg in range(k):
            choices.append([(r, F(maps[leg][r][key[leg]])) for r in range(len(maps[leg]))
                            if maps[leg][r][key[leg]]])
        for combo in product(*choices):
            idx = tuple(c[0] for c in combo)
            coef = val
            for _, a in combo:
                coef *= a
            out[idx] = out.get(idx, F(0)) + coef
    return {k2: v for k2, v in out.items() if v != 0}


def is_unit_tensor(T: Dict[Tuple[int, ...], F], r: int) -> bool:
    want = {tuple([j] * 4): F(1) for j in range(r)}
    return tensor_equal(T, want)


def hadamard_matrix(N: int) -> Matrix:
    return [[F(-1 if (bin(p & a).count("1") % 2) else 1) for a in range(N)]
            for p in range(N)]


def character_value(p: int, c: int) -> int:
    return -1 if (bin(p & c).count("1") % 2) else 1


def slice_matrix_coherent(kind: str, n: int, c: int) -> Matrix:
    N = 4 ** n
    S = zeros(N, N)
    for A in range(N):
        B = A ^ c
        S[A][B] = F(power_phase(kind, A, B, n))
    return S


def pauli_matrices_coherent() -> Dict[int, Matrix]:
    # P_1=X, P_2=Z, P_3=XZ satisfy P_a P_b = (-1)^{a_hi b_lo} P_{a xor b}
    return {
        0: [[F(1), F(0)], [F(0), F(1)]],
        1: [[F(0), F(1)], [F(1), F(0)]],
        2: [[F(1), F(0)], [F(0), F(-1)]],
        3: [[F(0), F(-1)], [F(1), F(0)]],
    }


def renyi_exact_spectrum(spectrum: Sequence[F]) -> dict:
    """Exact rational values/inequalities for H, R2, Rinf, R0 and power sums."""
    nz = [F(x) for x in spectrum if x != 0]
    r = len(nz)
    tr = sum(nz)
    assert tr == 1
    # exact log2 representation as {prime: Fraction exponent}
    def log2_frac(x: F) -> Dict[int, F]:
        if x <= 0:
            raise ValueError("log of nonpositive")
        num, den = x.numerator, x.denominator
        exps: Dict[int, F] = {}
        for val, sign in ((num, 1), (den, -1)):
            d = 2
            v = val
            while d * d <= v:
                while v % d == 0:
                    exps[d] = exps.get(d, F(0)) + sign
                    v //= d
                d += 1
            if v > 1:
                exps[v] = exps.get(v, F(0)) + sign
        return exps

    def lin_add(a: Dict[int, F], b: Dict[int, F], scale: F = F(1)) -> Dict[int, F]:
        out = dict(a)
        for p, e in b.items():
            out[p] = out.get(p, F(0)) + scale * e
        return {p: e for p, e in out.items() if e != 0}

    def logcmp(a: Dict[int, F], b: Dict[int, F]) -> int:
        diff = lin_add(a, b, F(-1))
        if not diff:
            return 0
        den = 1
        for e in diff.values():
            den = lcm_int(den, e.denominator)
        left = 1
        right = 1
        for p, e in diff.items():
            k = int(e * den)
            if k > 0:
                right *= p ** k
            elif k < 0:
                left *= p ** (-k)
        return -1 if right < left else (0 if right == left else 1)

    # H = -sum p log2 p
    H: Dict[int, F] = {}
    for p in nz:
        H = lin_add(H, log2_frac(p), -p)
    # R2 = -log2(sum p^2)
    sum2 = sum(p * p for p in nz)
    R2 = lin_add({}, log2_frac(sum2), -1)
    # Rinf = -log2(max p)
    mx = max(nz)
    Rinf = lin_add({}, log2_frac(mx), -1)
    # R0 = log2 r
    R0 = log2_frac(F(r))
    log2r = log2_frac(F(r))
    power = {}
    for k in (2, 3, 4):
        pk = sum(p ** k for p in nz)
        power[k] = {"p_k": str(pk), "lower_bound": str(F(1, r ** (k - 1))),
                    "attains_lower": pk == F(1, r ** (k - 1))}
    flat = all(p == F(1, r) for p in nz)
    return {
        "rank": r,
        "flat": flat,
        "H_bits": H,
        "R2_bits": R2,
        "Rinf_bits": Rinf,
        "R0_bits": R0,
        "log2_rank": log2r,
        "H_le_log2r": logcmp(H, log2r) <= 0,
        "H_eq_log2r_iff_flat": (logcmp(H, log2r) == 0) == flat,
        "R2_le_log2r": logcmp(R2, log2r) <= 0,
        "Rinf_le_log2r": logcmp(Rinf, log2r) <= 0,
        "R0_eq_log2r": logcmp(R0, log2r) == 0,
        "power_sums": power,
    }


def log2_dict_str(e: Dict[int, F]) -> str:
    """Human-readable exact log2 expression, e.g. '-2/3 + log2(3)'."""
    if not e:
        return "0"
    terms = []
    for p in sorted(e):
        c = e[p]
        if c == 0:
            continue
        if p == 2:
            terms.append(("%s" % c))
        else:
            if c == 1:
                terms.append("log2(%d)" % p)
            elif c == -1:
                terms.append("-log2(%d)" % p)
            else:
                terms.append("(%s)*log2(%d)" % (c, p))
    return " + ".join(terms).replace("+ -", "- ") if terms else "0"


def entropy_bits(spectrum: Sequence[F]) -> Dict[int, F]:
    r = renyi_exact_spectrum(spectrum)
    return r["H_bits"]


# ---------------------------------------------------------------------------
# moment-lane tensors and checks
# ---------------------------------------------------------------------------

def tensor_ghz(n: int) -> Dict[Tuple[int, ...], F]:
    return {tuple([i] * n): F(1) for i in range(2)}


def tensor_product_of_bells() -> Dict[Tuple[int, ...], F]:
    return {(a, a, b, b): F(1) for a in (0, 1) for b in (0, 1)}


def tensor_Y3() -> Dict[Tuple[int, ...], F]:
    return {(i, i, i): F(1) for i in range(3)}


def tensor_U3() -> Dict[Tuple[int, ...], F]:
    out = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            out[key] = F(1)
    return out


def cocycle_enumeration() -> dict:
    pairs = [(a, b) for a in range(4) for b in range(4) if a != 0 and b != 0]

    def qval(q: Dict[Tuple[int, int], int], a: int, b: int) -> int:
        return 0 if (a == 0 or b == 0) else q[(a, b)]

    def is_cocycle(q: Dict[Tuple[int, int], int]) -> bool:
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    if (qval(q, a, b) ^ qval(q, a ^ b, c) ^ qval(q, b, c)
                            ^ qval(q, a, b ^ c)):
                        return False
        return True

    cocs = []
    for bits in range(1 << 9):
        q = {pairs[i]: (bits >> i) & 1 for i in range(9)}
        if is_cocycle(q):
            cocs.append(q)
    coc_masks = {tuple(q[p] for p in pairs) for q in cocs}
    # coboundary image from f:G->F_2, f(0)=0
    cob = set()
    for fb in range(1 << 3):
        f = {0: 0}
        for idx, a in enumerate([1, 2, 3]):
            f[a] = (fb >> idx) & 1
        cob.add(tuple(f[a] ^ f[b] ^ f[a ^ b] for a, b in pairs))
    # achievable local diagonal gauges beta: G -> C^* with delta beta in {+-1}
    gauges = set()
    valid_gauges = 0
    for exps in product(range(4), repeat=4):
        e = {i: exps[i] for i in range(4)}
        ok = True
        sh = {}
        for a, b in pairs:
            de = (e[a] + e[b] - e[a ^ b]) % 4
            if de % 2:
                ok = False
                break
            sh[(a, b)] = 1 if de == 2 else 0
        if ok:
            valid_gauges += 1
            gauges.add(tuple(sh[p] for p in pairs))
    # orbits on normalized cocycles
    unseen = set(coc_masks)
    orbits = []
    gauge_list = sorted(gauges)
    while unseen:
        start = min(unseen)
        orb = {start}
        changed = True
        while changed:
            changed = False
            for cur in sorted(orb):
                for sh in gauge_list:
                    nm = tuple(cur[i] ^ sh[i] for i in range(9))
                    if nm in coc_masks and nm not in orb:
                        orb.add(nm)
                        changed = True
        unseen -= orb
        orbits.append(len(orb))

    def centre_dim_for(mask: Tuple[int, ...]) -> int:
        q = dict(zip(pairs, mask))
        return sum(1 for a in range(4)
                   if all(qval(q, a, b) == qval(q, b, a) for b in range(4)))

    centre_counts: Dict[int, int] = {}
    for m in coc_masks:
        c = centre_dim_for(m)
        centre_counts[c] = centre_counts.get(c, 0) + 1
    return {
        "cocycle_count": len(cocs),
        "cocycle_space_dim": 4,
        "coboundary_image_size": len(cob),
        "coboundary_space_dim": 1,
        "H2_dim": 3,
        "valid_gauge_assignments_4p4": valid_gauges,
        "achievable_gauge_masks": len(gauges),
        "gauge_orbit_sizes": sorted(orbits),
        "centre_dim_counts": {str(k): v for k, v in sorted(centre_counts.items())},
        "alternating_class_sizes": sorted(orbits),
    }


def gl_equivalence_report() -> dict:
    Fmat = [[F(-1 if bin(x & a).count("1") % 2 else 1) for a in range(4)] for x in range(4)]
    Phi_cols = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Phi = [[F(Phi_cols[c][r]) for c in range(4)] for r in range(4)]
    P = [[F(1) if r == ((c % 2) * 2 + (c // 2)) else F(0) for c in range(4)] for r in range(4)]

    def A3(kind: str) -> Dict[Tuple[int, ...], F]:
        d = {}
        for a in range(4):
            for b in range(4):
                if kind == "trivial":
                    s = 1
                elif kind == "pauli":
                    s = -1 if (((a >> 1) & 1) & (b & 1)) else 1
                else:
                    s = -1 if ((((a >> 1) & 1) & (b & 1)) ^ ((a & 1) & ((b >> 1) & 1))) else 1
                d[(a, b, a ^ b)] = F(s)
        return d

    Atr, Apa, Aalt = A3("trivial"), A3("pauli"), A3("alternating")
    M2 = tensor_MM2()
    dims = (4, 4, 4)
    _, FT = apply_local_matrices(Atr, dims, [Fmat, Fmat, Fmat])
    delta4 = tensor_unit(4, 3, 4)
    fourier_ok = tensor_equal(FT, scalar_mul_tensor(delta4, F(16)))
    _, Phip = apply_local_matrices(Apa, dims, [Phi, Phi, Phi])
    _, PhipP = apply_local_matrices(Phip, dims, [eye(4), eye(4), P])
    wedderburn_ok = tensor_equal(PhipP, scalar_mul_tensor(M2, F(4)))
    gauge = [[F(1), F(0), F(0), F(0)],
             [F(0), F(1), F(0), F(0)],
             [F(0), F(0), F(1), F(0)],
             [F(0), F(0), F(0), F(-1)]]
    _, GA = apply_local_matrices(Aalt, dims, [gauge, gauge, gauge])
    gauge_ok = tensor_equal(GA, Atr)
    F2 = mat_mul(Fmat, Fmat)
    return {
        "F": [[int(x) for x in row] for row in Fmat],
        "F_squared_is_4I": F2 == mat_scale(eye(4), F(4)),
        "F_det": str(det(Fmat)),
        "Phi": [[int(x) for x in row] for row in Phi],
        "Phi_det": str(det(Phi)),
        "P": [[int(x) for x in row] for row in P],
        "P_det": str(det(P)),
        "Fourier_maps_A_trivial_to_16_Delta4": fourier_ok,
        "Wedderburn_maps_A_pauli_to_4_M2": wedderburn_ok,
        "Gauge_maps_A_alternating_to_A_trivial": gauge_ok,
    }


def p4_certificate() -> dict:
    raw = [((0, 0, 0), F(1, 4)), ((0, 1, 1), F(1, 6)),
           ((1, 0, 1), F(1, 12)), ((0, 2, 2), F(1, 12)),
           ((1, 1, 2), F(1, 6)), ((1, 2, 3), F(1, 4))]
    total = sum(w for _, w in raw)
    diags = []
    for party in range(3):
        d = [F(0)] * 4
        rest_seen = [set() for _ in range(4)]
        unique = True
        for key, w in raw:
            d[key[party]] += w
            rest = tuple(key[p] for p in range(3) if p != party)
            if rest in rest_seen[key[party]]:
                unique = False
            rest_seen[key[party]].add(rest)
        diags.append({"party": party, "diagonal": [str(x) for x in d], "rest_fibres_unique": unique})
    return {
        "terms": [{"key": list(k), "squared_weight": str(w)} for k, w in raw],
        "weights_sum": str(total),
        "normalization_ok": total == 1,
        "party_diagonals": {str(d["party"]): d["diagonal"] for d in diags},
        "all_cuts_diagonal": all(d["rest_fibres_unique"] for d in diags),
    }


def u3_slice_report() -> dict:
    U3 = tensor_U3()
    W = slice_space_basis(U3, (3, 3, 3), 1, 2, (0,))
    # explicit basis M0=diag(0,1,1), M1=E01+E10, M2=E02+E20
    M0 = [[0, 0, 0], [0, 1, 0], [0, 0, 1]]
    M1 = [[0, 1, 0], [1, 0, 0], [0, 0, 0]]
    M2 = [[0, 0, 1], [0, 0, 0], [1, 0, 0]]
    same_span = slice_space_basis(tensor_from_slices([M0, M1, M2])[1], (3, 3, 3), 1, 2, (0,))
    span_ok = len(W) == 3 and rank([[x for r in M for x in r] for M in W], 9) == 3
    det_box_ok = True
    rank_one_found = False
    for al, be, ga in product(range(-2, 3), repeat=3):
        M = [[F(al) * M0[i][j] + F(be) * M1[i][j] + F(ga) * M2[i][j]
              for j in range(3)] for i in range(3)]
        if det(M) != -F(al) * (F(be) ** 2 + F(ga) ** 2):
            det_box_ok = False
        if any(M[i][j] for i in range(3) for j in range(3)) and rank(M, 3) == 1:
            rank_one_found = True
    return {
        "party0_slice_dim": len(W),
        "slice_span_dim_ok": span_ok,
        "det_identity_verified_on_integer_box": det_box_ok,
        "box_range": [-2, 2],
        "rank_one_member_found_in_box": rank_one_found,
        "symbolic_rank_one_argument": (
            "rank<=1 forces the 2x2 minor -beta^2=0 and the (0,2) minor -gamma^2=0, "
            "so beta=gamma=0 and M=diag(0,alpha,alpha), which has rank 2 for alpha!=0"
        ),
    }
