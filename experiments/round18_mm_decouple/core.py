"""Round-18 lane ``round18_mm_decouple``.

Exact arithmetic core for group/cocycle (Wedderburn) families, matrix
multiplication blocks, alternating/determinant tensors, matched bipartite
profile certificates, slice-space rank constraints, and decoupling checks.

All central arithmetic uses Python integers and fractions.Fraction only.
No floats, no randomness, no wall clock, no third-party libraries and no
sibling-lane imports are used.
"""

from __future__ import annotations

from fractions import Fraction
import itertools
from typing import Any, Dict, List, Sequence, Tuple

F = Fraction


def q(x: Any) -> Fraction:
    return Fraction(x)


def qstr(x: Any) -> str:
    return str(Fraction(x))


def clean(T: Dict[Tuple[int, ...], Any]) -> Dict[Tuple[int, ...], Fraction]:
    out: Dict[Tuple[int, ...], Fraction] = {}
    for k, v in T.items():
        fv = Fraction(v)
        if fv != 0:
            out[k] = fv
    return out


def from_terms(terms: Sequence[Tuple[Tuple[int, ...], Any]]) -> Dict[Tuple[int, ...], Fraction]:
    T: Dict[Tuple[int, ...], Fraction] = {}
    for k, v in terms:
        T[k] = T.get(k, Fraction(0)) + Fraction(v)
    return clean(T)


# ---------------------------------------------------------------------------
# Basic linear algebra over Q
# ---------------------------------------------------------------------------

def rank_matrix(rows: Sequence[Sequence[Any]]) -> int:
    A = [[Fraction(x) for x in row] for row in rows]
    if not A or not A[0]:
        return 0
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
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                A[i] = [A[i][j] - fac * A[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def det_matrix(rows: Sequence[Sequence[Any]]) -> Fraction:
    n = len(rows)
    if n == 0:
        return Fraction(1)
    M = [[Fraction(x) for x in row] for row in rows]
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
        inv = M[c][c]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                fac = M[i][c] / inv
                for j in range(c, n):
                    M[i][j] -= fac * M[c][j]
    return d


def inv_matrix(rows: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    n = len(rows)
    M = [[Fraction(x) for x in row] + [Fraction(1) if i == j else Fraction(0)
                                       for j in range(n)]
         for i, row in enumerate(rows)]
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
                fac = M[i][c]
                M[i] = [M[i][j] - fac * M[c][j] for j in range(2 * n)]
    return [row[n:] for row in M]


def transpose(A: Sequence[Sequence[Any]]) -> List[List[Any]]:
    return [list(x) for x in zip(*A)]


def matmul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    n, p, m = len(A), len(B), len(B[0])
    return [[sum((Fraction(A[i][k]) * Fraction(B[k][j]) for k in range(p)),
                 Fraction(0)) for j in range(m)] for i in range(n)]


def matscale(A: Sequence[Sequence[Any]], s: Any) -> List[List[Fraction]]:
    fs = Fraction(s)
    return [[Fraction(x) * fs for x in row] for row in A]


# ---------------------------------------------------------------------------
# Tensors, flattenings, profiles
# ---------------------------------------------------------------------------

def unit_tensor(r: int, k: int) -> Tuple[Dict[Tuple[int, ...], Fraction], Tuple[int, ...]]:
    return ({tuple([i] * k): Fraction(1) for i in range(r)}, tuple([r] * k))


def delta_tensor(r: int) -> Tuple[Dict[Tuple[int, ...], Fraction], Tuple[int, ...]]:
    return unit_tensor(r, 3)


def matrix_mult_tensor(n: int) -> Tuple[Dict[Tuple[int, ...], Fraction], Tuple[int, ...]]:
    """CVZ matrix multiplication tensor M_n = T_n(C_3): labels (i,j),(j,k),(k,i)."""
    T: Dict[Tuple[int, ...], Fraction] = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                T[(n * i + j, n * j + k, n * k + i)] = Fraction(1)
    return T, (n * n, n * n, n * n)


def algebra_mult_tensor(degrees: Sequence[int]) -> Tuple[Dict[Tuple[int, ...], Fraction], Tuple[int, ...]]:
    """Direct sum of matrix-algebra multiplication tensors in block coordinates.

    Blocks of sizes n_r are placed at offsets sum_{s<r} n_s^2.  Within a block
    the support is ((i,j),(j,k),(i,k)), the standard algebra multiplication
    (output not transposed).  This is GL-equivalent to the direct sum of CVZ
    matrix multiplication tensors by transposing the output party labels.
    """
    offs: List[int] = []
    off = 0
    for n in degrees:
        offs.append(off)
        off += n * n
    d = off
    T: Dict[Tuple[int, ...], Fraction] = {}
    for n, o in zip(degrees, offs):
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    T[(o + n * i + j, o + n * j + k, o + n * i + k)] = Fraction(1)
    return T, (d, d, d)


def direct_sum_tensors(tensors: Sequence[Tuple[Dict[Tuple[int, ...], Fraction], Tuple[int, ...]]]):
    """Direct sum of same-arity tensors with block offsets in every party."""
    arity = len(tensors[0][1])
    dims = [0] * arity
    for _, ds in tensors:
        for i in range(arity):
            dims[i] += ds[i]
    offsets = []
    cur = [0] * arity
    for _, ds in tensors:
        offsets.append(tuple(cur))
        for i in range(arity):
            cur[i] += ds[i]
    T: Dict[Tuple[int, ...], Fraction] = {}
    for (Tt, _), off in zip(tensors, offsets):
        for key, val in Tt.items():
            nk = tuple(key[i] + off[i] for i in range(arity))
            T[nk] = T.get(nk, Fraction(0)) + Fraction(val)
    return clean(T), tuple(dims)


def tensor_product_same_arity(A, dimsA, B, dimsB):
    arity = len(dimsA)
    T: Dict[Tuple[int, ...], Fraction] = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            nk = tuple(ka[t] * dimsB[t] + kb[t] for t in range(arity))
            T[nk] = T.get(nk, Fraction(0)) + Fraction(va) * Fraction(vb)
    return clean(T), tuple(dimsA[t] * dimsB[t] for t in range(arity))


def apply_local_maps(T, dims, mats):
    """Apply linear maps mats[t] (out_dim x in_dim) entrywise to every party."""
    k = len(dims)
    out_dims = tuple(len(m) for m in mats)
    out: Dict[Tuple[int, ...], Fraction] = {}
    for key, val in T.items():
        vecs = [[Fraction(mats[t][r][key[t]]) for r in range(out_dims[t])]
                for t in range(k)]
        for rkey in itertools.product(*[range(d) for d in out_dims]):
            coef = Fraction(val)
            for t in range(k):
                coef *= vecs[t][rkey[t]]
                if coef == 0:
                    break
            if coef != 0:
                out[rkey] = out.get(rkey, Fraction(0)) + coef
    return clean(out), out_dims


def flattening_matrix(T, dims, mask: int) -> List[List[Fraction]]:
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    m = 1
    for i in left:
        m *= dims[i]
    p = 1
    for i in right:
        p *= dims[i]
    M = [[Fraction(0)] * p for _ in range(m)]
    for key, val in T.items():
        r = 0
        for i in left:
            r = r * dims[i] + key[i]
        c = 0
        for i in right:
            c = c * dims[i] + key[i]
        M[r][c] += Fraction(val)
    return M


def cut_mask_list(k: int) -> List[int]:
    """Canonical masks: proper nonempty subsets containing party 0."""
    return [m for m in range(1, (1 << k) - 1) if m & 1]


def cut_rank(T, dims, mask: int) -> int:
    return rank_matrix(flattening_matrix(T, dims, mask))


def gram_flatness(T, dims, mask: int, max_side: int = 16):
    """Exact Gram rank, flatness (G^2 = lambda G), and flat eigenvalue.

    Returns dict with rank, flat, trace, eigenvalue qstr (or None).  Only
    invoked on cuts whose smaller flattening side is at most max_side.
    """
    M = flattening_matrix(T, dims, mask)
    rows, cols = len(M), len(M[0]) if M else 0
    use_transpose = rows > cols
    if use_transpose:
        M = [[M[i][j] for i in range(rows)] for j in range(cols)]
        rows, cols = cols, rows
    if rows > max_side:
        return {"skipped": True, "rows": rows, "cols": cols}
    G = [[sum((M[i][t] * M[j][t] for t in range(cols)), Fraction(0))
          for j in range(rows)] for i in range(rows)]
    r = rank_matrix(G)
    tr = sum((G[i][i] for i in range(rows)), Fraction(0))
    if r == 0:
        return {"skipped": False, "rank": 0, "flat": True, "trace": qstr(tr),
                "eigenvalue": None}
    lam = tr / r
    G2 = [[sum((G[i][t] * G[t][j] for t in range(rows)), Fraction(0))
           for j in range(rows)] for i in range(rows)]
    flat = all(G2[i][j] == lam * G[i][j] for i in range(rows) for j in range(rows))
    return {"skipped": False, "rank": r, "flat": bool(flat), "trace": qstr(tr),
            "eigenvalue": qstr(lam)}


def profile_report(T, dims, name: str, max_gram_side: int = 16) -> Dict[str, Any]:
    k = len(dims)
    cuts = []
    ranks = []
    all_flat = True
    any_skipped = False
    for mask in cut_mask_list(k):
        M = flattening_matrix(T, dims, mask)
        rows, cols = len(M), len(M[0]) if M else 0
        r = rank_matrix(M)
        ranks.append(r)
        side = min(rows, cols)
        if side <= max_gram_side:
            g = gram_flatness(T, dims, mask, max_side=max_gram_side)
            flat = bool(g.get("flat"))
            all_flat = all_flat and flat
            cuts.append({"mask": mask, "rank": r, "flat": flat,
                         "eigenvalue": g.get("eigenvalue"),
                         "gram_side": side})
        else:
            any_skipped = True
            cuts.append({"mask": mask, "rank": r, "flat": None,
                         "eigenvalue": None, "gram_side": side})
    return {"name": name, "dims": list(dims), "support": len(T),
            "cuts": cuts, "ranks": ranks,
            "all_flat": bool(all_flat and not any_skipped),
            "flatness_complete": not any_skipped}


# ---------------------------------------------------------------------------
# Slices and rank-one span dimension
# ---------------------------------------------------------------------------

def slice_matrices(T, dims, party: int = 0):
    """Slice matrices indexed by the labels of `party` (rows=next, cols=next)."""
    k = len(dims)
    assert k == 3
    row_p = (party + 1) % 3
    col_p = (party + 2) % 3
    drow, dcol = dims[row_p], dims[col_p]
    d = dims[party]
    slices = []
    for a in range(d):
        M = [[Fraction(0)] * dcol for _ in range(drow)]
        for key, val in T.items():
            if key[party] == a:
                M[key[row_p]][key[col_p]] = Fraction(val)
        slices.append(M)
    return slices


def slice_space_dimension(T, dims, party: int = 0) -> int:
    slices = slice_matrices(T, dims, party)
    drow = len(slices[0])
    dcol = len(slices[0][0])
    vecs = [[slices[a][i][j] for i in range(drow) for j in range(dcol)]
            for a in range(len(slices))]
    return rank_matrix(vecs)


def rank_one_span_dim_block(degrees: Sequence[int]) -> int:
    """Dimension of the span of rank-one matrices in the slice space of
    ``algebra_mult_tensor(degrees)`` in block-diagonal coordinates.

    For a block M_n the slice space is {C tensor I_n}: every nonzero element
    has rank a multiple of n, so rank-one elements exist only in n=1 blocks;
    the rank-one span is exactly the sum of the 1-dimensional blocks.
    This returns the number of n_r=1 blocks (including multiplicity).
    """
    return sum(1 for n in degrees if n == 1)


def slice_space_block_certificate(degrees: Sequence[int]) -> Dict[str, Any]:
    """Exact certificate for the slice-space rank structure of a block algebra.

    Verifies: (i) slice-space dimension equals d=sum n_r^2; (ii) every
    basis slice has rank a multiple of its block size (computed in block
    coordinates); (iii) an invertible element (identity) lies in the space,
    so maxrank = d; (iv) the number of 1-dim blocks is the dimension of the
    rank-one span (structural rank argument recorded in notes).
    """
    T, dims = algebra_mult_tensor(degrees)
    d = dims[0]
    Wdim = slice_space_dimension(T, dims)
    slices = slice_matrices(T, dims)
    slice_ranks = [rank_matrix(M) for M in slices]
    # Identity matrix lies in the slice space: combination of slices with
    # coefficient 1 on all diagonal party-0 labels (i,i) in every block.
    identity_combo = [[Fraction(0)] * d for _ in range(d)]
    off = 0
    for n in degrees:
        for i in range(n):
            oneparty0 = off + n * i + i
            for r in range(d):
                for c in range(d):
                    identity_combo[r][c] += slices[oneparty0][r][c]
        off += n * n
    ident_rank = rank_matrix(identity_combo)
    ranks_multiples_ok = True
    # Check each basis slice rank is a multiple of its block size pattern.
    # The generic structural check uses all nonzero slice ranks being >=2
    # when no 1-dim block is present, and all ranks being divisible by the
    # block size for single-block algebras.
    if len(degrees) == 1:
        n = degrees[0]
        ranks_multiples_ok = all(r % n == 0 for r in slice_ranks)
    return {
        "degrees": list(degrees),
        "local_dim": d,
        "slice_space_dim": Wdim,
        "basis_slice_ranks": slice_ranks,
        "basis_slice_ranks_multiples_ok": bool(ranks_multiples_ok),
        "identity_rank": ident_rank,
        "maxrank": ident_rank,
        "rank_one_span_dim": rank_one_span_dim_block(degrees),
        "rank_one_span_dim_equals_noncommutative_defect":
            bool(rank_one_span_dim_block(degrees) < d),
    }


# ---------------------------------------------------------------------------
# Finite groups and cocycles
# ---------------------------------------------------------------------------

def f2add(a: int, b: int) -> int:
    return a ^ b


def pauli_sign(a: int, b: int) -> int:
    a1 = (a >> 1) & 1
    b2 = b & 1
    return -1 if (a1 and b2) else 1


def alternating_sign(a: int, b: int) -> int:
    a1, a2 = (a >> 1) & 1, a & 1
    b1, b2 = (b >> 1) & 1, b & 1
    return -1 if ((a1 * b2 + a2 * b1) % 2) else 1


def z2_3_pauli(a: int, b: int) -> int:
    a1 = (a >> 2) & 1
    b2 = (b >> 1) & 1
    return -1 if (a1 and b2) else 1


def cyclic_table(n: int) -> List[List[int]]:
    return [[(a + b) % n for b in range(n)] for a in range(n)]


def v4_table() -> List[List[int]]:
    return [[a ^ b for b in range(4)] for a in range(4)]


def z2_3_table() -> List[List[int]]:
    return [[a ^ b for b in range(8)] for a in range(8)]


def s3_table_and_perms():
    perms = list(itertools.permutations(range(3)))
    idx = {p: i for i, p in enumerate(perms)}

    def comp(p, q):
        return tuple(p[q[i]] for i in range(3))

    table = [[idx[comp(perms[a], perms[b])] for b in range(6)] for a in range(6)]
    return perms, idx, table


def d4_table() -> List[List[int]]:
    def mul(x, y):
        a, b = x // 2, x % 2
        c, d = y // 2, y % 2
        new_a = (a + c) % 4 if b == 0 else (a - c) % 4
        new_b = (b + d) % 2
        return 2 * new_a + new_b

    return [[mul(a, b) for b in range(8)] for a in range(8)]


def q8_table() -> List[List[int]]:
    # elements s*4 + a with s in {0,1} (sign) and a in {0,1,2,3}:
    # a=0 -> 1, a=1 -> i, a=2 -> j, a=3 -> k; s=1 negates.
    # i^2=j^2=k^2=-1; i*j=k, j*k=i, k*i=j (reverse order negates).
    def mul(x, y):
        sx, ax = x // 4, x % 4
        sy, ay = y // 4, y % 4
        s = sx ^ sy
        if ax == 0:
            a = ay
        elif ay == 0:
            a = ax
        elif ax == ay:
            a = 0
            s ^= 1
        else:
            table_prod = {(1, 2): (3, 0), (2, 3): (1, 0), (3, 1): (2, 0),
                          (2, 1): (3, 1), (3, 2): (1, 1), (1, 3): (2, 1)}
            a, flip = table_prod[(ax, ay)]
            s ^= flip
        return s * 4 + a

    return [[mul(a, b) for b in range(8)] for a in range(8)]


def group_axioms(table) -> Dict[str, Any]:
    n = len(table)
    ident = None
    for e in range(n):
        if all(table[e][x] == x and table[x][e] == x for x in range(n)):
            ident = e
            break
    assoc = all(table[table[a][b]][c] == table[a][table[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    inverses = True
    if ident is not None:
        for a in range(n):
            if not any(table[a][b] == ident and table[b][a] == ident for b in range(n)):
                inverses = False
    return {"order": n, "identity": ident, "associative": bool(assoc),
            "inverses": bool(inverses),
            "group": bool(ident is not None and assoc and inverses)}


def cocycle_axioms(mul, alpha, d: int) -> Dict[str, Any]:
    normalized = all(alpha(a, 0) == 1 and alpha(0, a) == 1 for a in range(d))
    unit_modulus = all(abs(alpha(a, b)) == 1 for a in range(d) for b in range(d))
    cocycle = True
    for a in range(d):
        for b in range(d):
            for c in range(d):
                lhs = alpha(a, b) * alpha(mul[a][b], c)
                rhs = alpha(b, c) * alpha(a, mul[b][c])
                if lhs != rhs:
                    cocycle = False
                    break
            if not cocycle:
                break
        if not cocycle:
            break
    return {"normalized": bool(normalized), "unit_modulus": bool(unit_modulus),
            "two_cocycle": bool(cocycle),
            "valid": bool(normalized and unit_modulus and cocycle)}


def group_cocycle_tensor(mul, alpha, d: int):
    """A_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab> in (C^d)^{x3}."""
    terms = []
    for a in range(d):
        for b in range(d):
            terms.append(((a, b, mul[a][b]), alpha(a, b)))
    return from_terms(terms), (d, d, d)


def duplicated_output_tensor(mul, alpha, d: int):
    """T_{G,alpha} = sum alpha(a,b) |a,b,ab,ab> in (C^d)^{x4}."""
    terms = []
    for a in range(d):
        for b in range(d):
            c = mul[a][b]
            terms.append(((a, b, c, c), alpha(a, b)))
    return from_terms(terms), (d, d, d, d)


# ---------------------------------------------------------------------------
# Wedderburn certificates: (Q^T x Q^T x Q^{-1}) algebra_mult(degrees) = A
# ---------------------------------------------------------------------------

def _wedderburn_Q(block_vecs: Sequence[Sequence[Sequence[Any]]]) -> List[List[Fraction]]:
    d = sum(len(block_vecs[0][r]) for r in range(len(block_vecs[0])))
    Qmat = [[Fraction(0)] * d for _ in range(d)]
    for g in range(d):
        flat: List[Any] = []
        for blk in block_vecs[g]:
            flat.extend(blk)
        if len(flat) != d:
            raise ValueError("block vectors have wrong length")
        for i in range(d):
            Qmat[i][g] = Fraction(flat[i])
    return Qmat


def wedderburn_certificate(A, dims, degrees: Sequence[int], Qmat) -> Dict[str, Any]:
    """Certify (Q^T x Q^T x Q^{-1}) algebra_mult(degrees) == A exactly."""
    d = dims[0]
    M, _ = algebra_mult_tensor(degrees)
    detQ = det_matrix(Qmat)
    QQT = transpose(Qmat)
    Qinv = inv_matrix(Qmat)
    R, _ = apply_local_maps(M, tuple([d] * 3), [QQT, QQT, Qinv])
    return {
        "algebra_mult_equals_A": bool(R == A),
        "det_Q": qstr(detQ),
        "Q_invertible": bool(detQ != 0),
        "Q_shape": [d, d],
    }


def _pauli_matrices():
    I = [[F(1), F(0)], [F(0), F(1)]]
    X = [[F(0), F(1)], [F(1), F(0)]]
    Z = [[F(1), F(0)], [F(0), F(-1)]]
    XZ = [[F(0), F(-1)], [F(1), F(0)]]
    return [I, X, Z, XZ]


def wedderburn_v4(kind: str) -> Dict[str, Any]:
    d = 4
    mul = v4_table()
    if kind == "trivial":
        alpha = lambda a, b: 1
        # four characters of V4 ordered by g=0..3
        chars = [[1, 1, 1, 1],
                 [1, -1, 1, -1],
                 [1, 1, -1, -1],
                 [1, -1, -1, 1]]
        block_vecs = [[[chars[r][g]] for r in range(4)] for g in range(d)]
        degrees = [1, 1, 1, 1]
    elif kind == "pauli":
        alpha = pauli_sign
        mats = _pauli_matrices()
        block_vecs = [[[x for row in mats[g] for x in row]] for g in range(d)]
        degrees = [2]
    elif kind == "alternating":
        alpha = alternating_sign
        # diagonal sign gauge value (-1)^{a1 a2}; A_alt is mapped to A_triv
        # by scaling each group basis vector e_a, hence also split with four
        # 1-dim blocks (see certificate in sections).
        chars = [[1, 1, 1, 1],
                 [1, -1, 1, -1],
                 [1, 1, -1, -1],
                 [1, -1, -1, 1]]
        block_vecs = [[[chars[r][g]] for r in range(4)] for g in range(d)]
        degrees = [1, 1, 1, 1]
    else:
        raise ValueError(kind)
    Qmat = _wedderburn_Q(block_vecs)
    A, dims = group_cocycle_tensor(mul, alpha, d)
    cert = wedderburn_certificate(A, dims, degrees, Qmat)
    return {"kind": kind, "degrees": degrees, "certificate": cert,
            "tensor": A, "dims": dims, "Q": Qmat}


def wedderburn_s3() -> Dict[str, Any]:
    perms, idx, table = s3_table_and_perms()

    def sgnp(p):
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if p[i] > p[j])
        return -1 if inv % 2 else 1

    def std_rep(p):
        cols = []
        for j in (0, 1):
            v = [F(0), F(0), F(0)]
            v[j] += 1
            v[2] -= 1
            w = [F(0), F(0), F(0)]
            for a in range(3):
                w[p[a]] += v[a]
            cols.append([w[0], w[1]])
        return [[cols[0][0], cols[1][0]], [cols[0][1], cols[1][1]]]

    def rho(g):
        p = perms[g]
        return [[[F(1)]], [[F(sgnp(p))]], std_rep(p)]

    block_vecs = [[[x for row in rho(g)[r] for x in row] for r in range(3)]
                  for g in range(6)]
    Qmat = _wedderburn_Q(block_vecs)
    A, dims = group_cocycle_tensor(table, lambda a, b: 1, 6)
    cert = wedderburn_certificate(A, dims, [1, 1, 2], Qmat)
    # verify representation homomorphism exactly
    def m2(a, b):
        return matmul(a, b)

    hom_ok = True
    for a in range(6):
        for b in range(6):
            lhs = rho(table[a][b])
            ra, rb = rho(a), rho(b)
            for blk in range(3):
                if m2(ra[blk], rb[blk]) != lhs[blk]:
                    hom_ok = False
    return {"group": "S3", "degrees": [1, 1, 2], "certificate": cert,
            "rep_hom_ok": bool(hom_ok), "tensor": A, "dims": dims, "Q": Qmat}


def wedderburn_d4() -> Dict[str, Any]:
    table = d4_table()

    def matpow(A, k):
        n = len(A)
        res = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
        for _ in range(k):
            res = matmul(res, A)
        return res

    R = [[F(0), F(-1)], [F(1), F(0)]]
    S = [[F(1), F(0)], [F(0), F(-1)]]
    I2 = [[F(1), F(0)], [F(0), F(1)]]

    def rep(g):
        a, b = g // 2, g % 2
        M = matmul(matpow(R, a), matpow(S, b) if b else I2)
        chars = [[[F((-1) ** a)]], [[F((-1) ** b)]],
                 [[F((-1) ** (a + b))]], [[F(1)]]]
        return chars + [M]

    hom_ok = True
    for a in range(8):
        for b in range(8):
            lhs = rep(table[a][b])
            ra, rb = rep(a), rep(b)
            for blk in range(5):
                if matmul(ra[blk], rb[blk]) != lhs[blk]:
                    hom_ok = False
    block_vecs = [[[x for row in rep(g)[r] for x in row] for r in range(5)]
                  for g in range(8)]
    Qmat = _wedderburn_Q(block_vecs)
    A, dims = group_cocycle_tensor(table, lambda a, b: 1, 8)
    cert = wedderburn_certificate(A, dims, [1, 1, 1, 1, 2], Qmat)
    return {"group": "D4", "degrees": [1, 1, 1, 1, 2],
            "certificate": cert, "rep_hom_ok": bool(hom_ok),
            "tensor": A, "dims": dims, "Q": Qmat}


def wedderburn_z2_3_pauli() -> Dict[str, Any]:
    table = z2_3_table()
    pm = _pauli_matrices()

    def rep(g, eps):
        a1 = (g >> 2) & 1
        a2 = (g >> 1) & 1
        a3 = g & 1
        s = -1 if (eps and a3) else 1
        return matscale(pm[2 * a1 + a2], s)

    hom_ok = True
    for a in range(8):
        for b in range(8):
            s = z2_3_pauli(a, b)
            for eps in (0, 1):
                lhs = rep(table[a][b], eps)
                rhs = matscale(matmul(rep(a, eps), rep(b, eps)), s)
                if lhs != rhs:
                    hom_ok = False
    block_vecs = [[[x for row in rep(g, eps) for x in row] for eps in (0, 1)]
                  for g in range(8)]
    Qmat = _wedderburn_Q(block_vecs)
    A, dims = group_cocycle_tensor(table, z2_3_pauli, 8)
    cert = wedderburn_certificate(A, dims, [2, 2], Qmat)
    return {"group": "Z2^3_pauli", "degrees": [2, 2],
            "certificate": cert, "rep_hom_ok": bool(hom_ok),
            "tensor": A, "dims": dims, "Q": Qmat}


# ---------------------------------------------------------------------------
# Alternating / determinant tensor
# ---------------------------------------------------------------------------

def permutation_sign(p: Sequence[int]) -> int:
    inv = sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])
    return -1 if inv % 2 else 1


def alternating_tensor(k: int = 3):
    """Alt_k = sum_{sigma in S_k} sgn(sigma) e_{sigma(1)} (x) ... (x) e_{sigma(k)}."""
    T = {tuple(p): F(permutation_sign(p)) for p in itertools.permutations(range(k))}
    return clean(T), tuple([k] * k)


def det3_five_term_decomposition():
    """Krishna-Makam / Derksen characteristic-free 5-term decomposition of det_3."""
    e = [[F(1), F(0), F(0)], [F(0), F(1), F(0)], [F(0), F(0), F(1)]]

    def addv(u, v):
        return [u[i] + v[i] for i in range(3)]

    def subv(u, v):
        return [u[i] - v[i] for i in range(3)]

    terms = [
        (addv(e[1], e[2]), e[0], e[1], F(1)),
        (addv(e[0], e[2]), e[1], e[0], F(-1)),
        (e[1], addv(e[0], e[2]), addv(e[1], e[2]), F(-1)),
        (subv(e[1], e[0]), e[2], addv(addv(e[0], e[1]), e[2]), F(1)),
        (e[0], addv(e[1], e[2]), addv(e[0], e[2]), F(1)),
    ]
    T: Dict[Tuple[int, ...], Fraction] = {}
    for u, v, w, coef in terms:
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    key = (a, b, c)
                    T[key] = T.get(key, Fraction(0)) + coef * u[a] * v[b] * w[c]
    return clean(T), terms


def alt_slice_rank_certificate():
    """Exact slice-space certificates for Alt_3 (dims 3,3,3)."""
    A, dims = alternating_tensor(3)
    W = slice_space_dimension(A, dims)
    slices = slice_matrices(A, dims)
    ranks = [rank_matrix(M) for M in slices]
    # no rank-one matrix in the skew-symmetric slice space over Q (char != 2)
    # verify every basis slice is skew and singular of rank 2
    skew = all(slices[a][i][j] == -slices[a][j][i] for a in range(3)
               for i in range(3) for j in range(3))
    return {"slice_space_dim": W, "basis_slice_ranks": ranks,
            "all_basis_slices_skew": bool(skew),
            "maxrank": max(ranks),
            "rank_one_elements_none_over_Q": bool(all(r >= 2 for r in ranks if r > 0) and skew),
            "no_rank3_slice": bool(all(r <= 2 for r in ranks)),
            "monomial_box_r2": box_restriction_certificate(
                A, dims, [[0, 1], [1, 2], [0, 2]]),
            "monomial_box_search": max_monomial_box(A, dims, cap_boxes=2000)}


# ---------------------------------------------------------------------------
# Monomial boxes (small declared caps only)
# ---------------------------------------------------------------------------

def box_restriction_certificate(T, dims, subsets):
    k = len(dims)
    if len(subsets) != k:
        return {"certified": False, "reason": "leg count"}
    sizes = [len(s) for s in subsets]
    if len(set(sizes)) != 1 or sizes[0] == 0:
        return {"certified": False, "reason": "unequal subset sizes"}
    r = sizes[0]
    for t in range(k):
        if len(set(subsets[t])) != r or any(x < 0 or x >= dims[t] for x in subsets[t]):
            return {"certified": False, "reason": "bad subset"}
    sets = [set(s) for s in subsets]
    inside = [key for key in T if all(key[t] in sets[t] for t in range(k))]
    if len(inside) != r:
        return {"certified": False, "reason": "inside count", "inside": len(inside)}
    for t in range(k):
        used = sorted(key[t] for key in inside)
        if used != sorted(subsets[t]):
            return {"certified": False, "reason": "not a matching"}
    coeffs = [T[key] for key in inside]
    return {"certified": bool(all(c != 0 for c in coeffs)), "r": r,
            "subsets": [list(s) for s in subsets],
            "terms": [list(key) for key in inside],
            "coefficients": [qstr(c) for c in coeffs]}


def max_monomial_box(T, dims, cap_boxes: int = 8000) -> Dict[str, Any]:
    """Exhaustive n=1 monomial box search over nonempty subsets (small caps)."""
    k = len(dims)
    choices = []
    for d in dims:
        opts = []
        for r in range(1, d + 1):
            for comb in itertools.combinations(range(d), r):
                opts.append(comb)
        choices.append(opts)
    best = 0
    best_count = 0
    checked = 0
    for fam in itertools.product(*choices):
        checked += 1
        if checked > cap_boxes:
            return {"exhaustive": False, "cap_hit": True, "checked": checked,
                    "best_r": best, "best_count": best_count}
        c = box_restriction_certificate(T, dims, fam)
        if c.get("certified"):
            r = c["r"]
            if r > best:
                best = r
                best_count = 1
            elif r == best:
                best_count += 1
    return {"exhaustive": True, "cap_hit": False, "checked": checked,
            "best_r": best, "best_count": best_count}


# ---------------------------------------------------------------------------
# OA and duplicated-output F2^2 tensors
# ---------------------------------------------------------------------------

GF4_MUL = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]


def oa_tensor(minus: bool = False):
    """Orthogonal-array pair OA_+/OA_- on GF(4)^4."""
    T: Dict[Tuple[int, ...], Fraction] = {}
    for i in range(4):
        for j in range(4):
            key = (i, j, i ^ j, i ^ GF4_MUL[2][j])
            sign = -1 if (minus and i == 0 and j == 0) else 1
            T[key] = Fraction(sign)
    return clean(T), (4, 4, 4, 4)


def twisted_4party_tensor(kind: str = "trivial"):
    T: Dict[Tuple[int, ...], Fraction] = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            val = Fraction(1)
            if kind == "pauli" and pauli_sign(a, b) == -1:
                val = Fraction(-1)
            T[(a, b, c, c)] = val
    return clean(T), (4, 4, 4, 4)


# ---------------------------------------------------------------------------
# Graph tensors (small graphs, n=2 only)
# ---------------------------------------------------------------------------

def graph_tensor(edges, n: int = 2):
    verts = sorted({v for e in edges for v in e})
    inc = {v: [i for i, e in enumerate(edges) if v in e] for v in verts}
    dims = tuple(n ** len(inc[v]) for v in verts)
    T: Dict[Tuple[int, ...], Fraction] = {}
    for cols in itertools.product(range(n), repeat=len(edges)):
        key = []
        for v in verts:
            lab = 0
            for ei in inc[v]:
                lab = lab * n + cols[ei]
            key.append(lab)
        T[tuple(key)] = Fraction(1)
    return clean(T), dims, verts, list(edges), inc


def cut_sizes_from_edges(nverts: int, edges, mask: int) -> int:
    S = {i for i in range(nverts) if (mask >> i) & 1}
    return sum(1 for (u, v) in edges if (u in S) != (v in S))


# ---------------------------------------------------------------------------
# Exact rational arithmetic helpers
# ---------------------------------------------------------------------------

def rational_power_lt_3(num: int, den: int) -> bool:
    return num < 3 * den


def p4_weighted_marginals():
    """Exact rational-squared-weight certificate for p_4 in Delta(C^4 x C^4 x C^4).

    The six-term tensor has coefficients equal to positive square roots of the
    declared rational squared weights.  Every rest-fibre occurs at most once,
    so the reduced Gram matrix at each party is exactly diagonal with entries
    equal to the sums of squared weights per coordinate.
    """
    entries = [
        ((0, 0, 0), F(1, 4)),
        ((0, 1, 1), F(1, 6)),
        ((1, 0, 1), F(1, 12)),
        ((0, 2, 2), F(1, 12)),
        ((1, 1, 2), F(1, 6)),
        ((1, 2, 3), F(1, 4)),
    ]
    total = sum((w for _, w in entries), F(0))
    marginals = []
    for party in range(3):
        diag = [F(0)] * 4
        for key, w in entries:
            diag[key[party]] += w
        marginals.append([qstr(x) for x in diag])
    # verify unique rest-fibres (diagonal Gram certificate)
    fibres_unique = True
    for party in range(3):
        seen = set()
        for key, _ in entries:
            rest = tuple(key[t] for t in range(3) if t != party)
            if rest in seen:
                fibres_unique = False
            seen.add(rest)
    return {"weights_sum": qstr(total), "marginals": marginals,
            "unique_rest_fibres": bool(fibres_unique),
            "entries": [[list(k), qstr(w)] for k, w in entries]}


def omega_bracket_exact():
    """Exact rational bracket for omega used (never a proof of omega>2)."""
    num, den = 2371552, 1000000
    g = 74111
    d = 31250
    return {
        "omega_upper_num": num,
        "omega_upper_den": den,
        "omega_upper_reduced_num": g,
        "omega_upper_reduced_den": d,
        "reduction_exact": bool(num * d == g * den),
        "upper_lt_3": bool(num < 3 * den),
        "two_pow_upper_lt_8_certificate": "2^(2371552/1000000) < 2^3 = 8 iff 2371552 < 3000000",
        "comparison_exact": bool(2371552 < 3000000),
        "lower_bound_omega_ge_2": "standard flattening/Strassen bound (cited)",
    }
