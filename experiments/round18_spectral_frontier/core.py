"""Exact core for the Round-18 spectral-frontier lane.

Owned paths: ``experiments/round18_spectral_frontier/**`` and
``tests/test_round18_spectral_frontier.py``.  No floating point, randomness,
wall clock, third-party library or sibling-lane import enters this module.
Committed sibling lanes are read only as hashed text/JSON/TSV artefacts by
``run_all.py``; they are never imported.

Declared conventions (identical to the committed Round-17 canon)
---------------------------------------------------------------
* A ``k``-tensor ``T`` is an element of ``V_1 (x) ... (x) V_k``.  Every
  catalogue tensor has integer amplitudes and is stored with exact
  ``fractions.Fraction`` entries over ``Q``; functional statements are over
  ``C``.
* Restriction ``S <= T`` iff ``S = (A_1 (x) ... (x) A_k) T`` for linear maps
  ``A_i``.  Direct sum ``(+)`` places the summands in orthogonal blocks;
  Kronecker product ``(x)`` groups the ``i``-th legs.  Unit tensor
  ``<r>_k = sum_{j=1}^r e_j^{(x) k}``.
* A **universal spectral point** (CVZ arXiv:1709.07851v3 Section 1.1) is a
  map ``phi`` from ``k``-tensors to ``R_{>= 0}`` with
  (S1) normalisation ``phi(<r>_k) = r``,
  (S2) restriction monotonicity ``S <= T => phi(S) <= phi(T)``,
  (S3) multiplicativity ``phi(S (x) T) = phi(S) phi(T)``,
  (S4) direct-sum additivity ``phi(S (+) T) = phi(S) + phi(T)``.
* Bipartitions are encoded by integer masks ``m`` with bit 0 set and
  ``m != (1 << k) - 1`` (canonical masks: ``k = 3`` -> ``1, 3, 5``;
  ``k = 4`` -> ``1, 3, 5, 7, 9, 11, 13``).  Bit ``i`` of ``m`` is party ``i``.
* ``R_b(T)`` is the flattening (cut) rank across bipartition ``b``.
  ``rho_b(T) = Tr_{b^c} |T><T| / <T,T>``; a cut is **flat** when every
  nonzero eigenvalue of ``rho_b`` equals ``1/R_b`` (exact integer criterion
  ``r G^2 = tr(G) G`` for the integer Gram matrix ``G = M M^T``);
  **balanced** when ``rho_i = I/d_i`` for every party.
* **Class K** (the declared Round-18 construction class) consists of:
  (K1) cut/gauge ranks ``R_b`` (CVZ Example 1.4);
  (K2) singleton quantum functionals ``F^{delta_b} = F_{delta_b}``
       (these equal ``R_b``, CVZ Theorem 3.30 / Corollary 3.31);
  (K3) support/slice-rank type upper functionals and support size;
  (K4) groupings (cut ranks after merging parties);
  (K5) laminar lower/upper quantum functionals ``F_theta``, ``F^theta``
       (BCFLN / VZ26 arXiv:2611.34664v1 Theorem 6.8), evaluated exactly on
       the catalogue via the all-cuts-flat evaluation theorem proved in
       Section 2 of the notes.
* Bounded exact scans carry declared caps and certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from math import gcd
from typing import Any, Dict, Iterable, List, Sequence, Tuple

Tensor = Tuple[Dict[Tuple[int, ...], Fraction], Tuple[int, ...]]


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------

def _lcm(a: int, b: int) -> int:
    return a * b // gcd(a, b)


def rref(mat: Sequence[Sequence[Any]]) -> Tuple[List[List[Fraction]], List[int]]:
    """Exact reduced row echelon form over Q."""
    A = [[Fraction(x) for x in row] for row in mat]
    if not A:
        return [], []
    m = len(A)
    n = len(A[0])
    r = 0
    piv: List[int] = []
    for c in range(n):
        p = None
        for i in range(r, m):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    return A, piv


def rank_q(mat: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q."""
    if not mat:
        return 0
    if not mat[0]:
        return 0
    return len(rref(mat)[1])


def _all_ints(mat: Sequence[Sequence[Any]]) -> bool:
    for row in mat:
        for x in row:
            if not isinstance(x, int):
                return False
    return True


def rank_int(mat: Sequence[Sequence[Any]]) -> int:
    """Exact integer rank by fraction-free (Bareiss) elimination."""
    A = [[int(x) for x in row] for row in mat]
    if not A:
        return 0
    m = len(A)
    n = len(A[0])
    r = 0
    prev = 1
    for c in range(n):
        p = None
        for i in range(r, m):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        if p != r:
            A[r], A[p] = A[p], A[r]
        piv = A[r][c]
        for i in range(r + 1, m):
            aic = A[i][c]
            if aic != 0:
                for j in range(c + 1, n):
                    num = A[i][j] * piv - aic * A[r][j]
                    if prev != 1:
                        num //= prev
                    A[i][j] = num
                A[i][c] = 0
        prev = piv
        r += 1
        if r == m:
            break
    return r


def rank_of(mat: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q, using the integer fast path when possible."""
    if not mat:
        return 0
    if not mat[0]:
        return 0
    if _all_ints(mat):
        return rank_int(mat)
    return rank_q(mat)


def nullspace(mat: Sequence[Sequence[Any]], ncols: int) -> List[List[Fraction]]:
    """Basis of {x in Q^ncols : mat x = 0}."""
    A, piv = rref(mat) if mat else ([], [])
    free = [c for c in range(ncols) if c not in piv]
    basis: List[List[Fraction]] = []
    for fc in free:
        v = [Fraction(0)] * ncols
        v[fc] = Fraction(1)
        for row, pc in enumerate(piv):
            v[pc] = -A[row][fc]
        basis.append(v)
    return basis


def in_span(v: Sequence[Any], basis: Sequence[Sequence[Any]]) -> bool:
    if not basis:
        return all(Fraction(x) == 0 for x in v)
    return rank_of(list(basis) + [list(v)]) == len(basis)


def mat_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    n = len(A)
    k = len(B)
    m = len(B[0])
    return [
        [sum(Fraction(A[i][t]) * Fraction(B[t][j]) for t in range(k)) for j in range(m)]
        for i in range(n)
    ]


def mat_vec(M: Sequence[Sequence[Any]]) -> List[Fraction]:
    return [Fraction(x) for row in M for x in row]


# ---------------------------------------------------------------------------
# Exact tensors
# ---------------------------------------------------------------------------

def T_from_int(d: Dict[Tuple[int, ...], Any], dims: Sequence[int]) -> Tensor:
    out = {}
    for k, v in d.items():
        fv = Fraction(v)
        if fv != 0:
            out[k] = int(fv) if fv.denominator == 1 else fv
    return out, tuple(int(x) for x in dims)


def t_add(a: Tensor, b: Tensor) -> Tensor:
    if a[1] != b[1]:
        raise ValueError("dims mismatch")
    out = dict(a[0])
    for k, v in b[0].items():
        out[k] = out.get(k, Fraction(0)) + v
        if out[k] == 0:
            del out[k]
    return out, a[1]


def t_scale(a: Tensor, s: Any) -> Tensor:
    s = Fraction(s)
    if s == 0:
        return {}, a[1]
    return {k: v * s for k, v in a[0].items()}, a[1]


def t_kron(a: Tensor, b: Tensor) -> Tensor:
    """Kronecker product grouping the i-th legs."""
    dimsA, dimsB = a[1], b[1]
    dims = tuple(x * y for x, y in zip(dimsA, dimsB))
    out: Dict[Tuple[int, ...], Fraction] = {}
    for ka, va in sorted(a[0].items()):
        for kb, vb in sorted(b[0].items()):
            key = tuple(x * dy + y for x, y, dy in zip(ka, kb, dimsB))
            out[key] = out.get(key, Fraction(0)) + va * vb
            if out[key] == 0:
                del out[key]
    return out, dims


def t_direct_sum(a: Tensor, b: Tensor) -> Tensor:
    dims = tuple(x + y for x, y in zip(a[1], b[1]))
    out: Dict[Tuple[int, ...], Fraction] = {}
    for k, v in a[0].items():
        out[k] = out.get(k, Fraction(0)) + v
    for k, v in b[0].items():
        key = tuple(x + da for x, da in zip(k, a[1]))
        out[key] = out.get(key, Fraction(0)) + v
    return {k: v for k, v in out.items() if v != 0}, dims


def apply_local(t: Tensor, mats: Sequence[Sequence[Sequence[Any]]]) -> Tensor:
    """Apply local linear maps: mats[i] has shape out_i x in_i."""
    M = [[[Fraction(x) for x in row] for row in mat] for mat in mats]
    dims_in = t[1]
    if len(M) != len(dims_in):
        raise ValueError("wrong number of local maps")
    for mat, d in zip(M, dims_in):
        if len(mat[0]) != d:
            raise ValueError("local map shape mismatch")
    out: Dict[Tuple[int, ...], Fraction] = {}
    for key, val in sorted(t[0].items()):
        choices = []
        for i, (mat, xi) in enumerate(zip(M, key)):
            col = [mat[y][xi] for y in range(len(mat))]
            choices.append([(y, col[y]) for y in range(len(col)) if col[y] != 0])
        if any(len(c) == 0 for c in choices):
            continue
        for combo in product(*choices):
            idx = tuple(y for y, _ in combo)
            c = Fraction(1)
            for _, cc in combo:
                c *= cc
            out[idx] = out.get(idx, Fraction(0)) + val * c
            if out[idx] == 0:
                del out[idx]
    dims = tuple(len(mat) for mat in M)
    return out, dims


def unit_tensor(r: int, k: int) -> Tensor:
    return T_from_int({tuple([i] * k): 1 for i in range(r)}, [r] * k)


def sized_mm_tensor(n1: int, n2: int, n3: int) -> Tensor:
    """Sized matrix-multiplication tensor <n1,n2,n3>:
    sum_{i<n1, j<n2, k<n3} |(i,j),(j,k),(i,k)>, dims (n1 n2, n2 n3, n1 n3)."""
    d: Dict[Tuple[int, int, int], int] = {}
    for i in range(n1):
        for j in range(n2):
            for k in range(n3):
                key = (i * n2 + j, j * n3 + k, i * n3 + k)
                d[key] = d.get(key, 0) + 1
    return T_from_int(d, (n1 * n2, n2 * n3, n1 * n3))


def delta_tensor(r: int = 4) -> Tensor:
    return unit_tensor(r, 3)


def mm2_tensor() -> Tensor:
    return sized_mm_tensor(2, 2, 2)


def k4_tensor() -> Tensor:
    d: Dict[Tuple[int, int, int, int], int] = {}
    for i, j, k, l in product((0, 1), repeat=4):
        key = (2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)
        d[key] = d.get(key, 0) + 1
    return T_from_int(d, (4, 4, 4, 4))


def _gf4_mul(a: int, b: int) -> int:
    tbl = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
    return tbl[a][b]


def _gf4_add(a: int, b: int) -> int:
    return a ^ b


def oa_tensor(sign_minus: bool = False) -> Tensor:
    """OA_plus (all +1) and OA_minus (-1 at (0,0,0,0)), dims (4,4,4,4)."""
    d: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(4):
        for j in range(4):
            key = (i, j, _gf4_add(i, j), _gf4_add(i, _gf4_mul(2, j)))
            v = -1 if (sign_minus and key == (0, 0, 0, 0)) else 1
            d[key] = d.get(key, 0) + v
    return T_from_int(d, (4, 4, 4, 4))


def twisted_tensor(kind: str = "trivial") -> Tensor:
    """T_kind = sum_{a,b in F_2^2} omega(a,b)|a,b,a+b,a+b>, dims (4,4,4,4)."""
    if kind not in ("trivial", "pauli", "alternating"):
        raise ValueError("kind must be 'trivial', 'pauli' or 'alternating'")
    d: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = (a >> 1) & 1, a & 1
            b1, b2 = (b >> 1) & 1, b & 1
            if kind == "pauli":
                s = -1 if (a1 * b2) % 2 else 1
            elif kind == "alternating":
                s = -1 if (a1 * b2 + a2 * b1) % 2 else 1
            else:
                s = 1
            key = (a, b, a ^ b, a ^ b)
            d[key] = d.get(key, 0) + s
    return T_from_int(d, (4, 4, 4, 4))


def w3_tensor() -> Tensor:
    return T_from_int({(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}, (2, 2, 2))


def u3_tensor() -> Tensor:
    d: Dict[Tuple[int, int, int], int] = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            d[key] = d.get(key, 0) + 1
    return T_from_int(d, (3, 3, 3))


def profile_tensor_223() -> Tensor:
    """Exact 3-tensor with canonical cut profile (2,2,3): dims (2,3,2);
    party ranks (R_0, R_1, R_2) = (2,3,2)."""
    return T_from_int({(0, 0, 0): 1, (1, 1, 1): 1, (1, 2, 0): 1}, (2, 3, 2))


def profile_tensor_322() -> Tensor:
    """Exact 3-tensor with canonical cut profile (3,2,2): dims (3,2,3)
    (legs 0 <-> 1 swapped from profile_tensor_223)."""
    t = profile_tensor_223()
    out: Dict[Tuple[int, int, int], int] = {}
    for (a, b, c), v in t[0].items():
        out[(b, a, c)] = out.get((b, a, c), 0) + int(v)
    return T_from_int(out, (3, 2, 3))


def profile_tensor_233() -> Tensor:
    """Exact 3-tensor with canonical cut profile (2,3,3): dims (2,3,3)."""
    return T_from_int({(0, 0, 0): 1, (1, 1, 1): 1, (1, 2, 2): 1}, (2, 3, 3))


def profile_tensor_323() -> Tensor:
    """Exact 3-tensor with canonical cut profile (3,2,3): dims (3,2,3)
    (legs 0 <-> 1 swapped from profile_tensor_233)."""
    t = profile_tensor_233()
    out: Dict[Tuple[int, int, int], int] = {}
    for (a, b, c), v in t[0].items():
        out[(b, a, c)] = out.get((b, a, c), 0) + int(v)
    return T_from_int(out, (3, 2, 3))


def odd_leg_4party_tensor(pos: int) -> Tensor:
    """Exact 4-party tensor with party ranks 2 except rank 3 at party ``pos``
    (three product terms, dims (2,2,2,2) with one 3-dimensional leg)."""
    base = {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1, (1, 0, 0, 2): 1}
    out: Dict[Tuple[int, int, int, int], int] = {}
    others = [i for i in range(4) if i != pos]
    for key, v in base.items():
        new_key = [0, 0, 0, 0]
        new_key[pos] = key[3]
        for src, dst in zip([0, 1, 2], others):
            new_key[dst] = key[src]
        out[tuple(new_key)] = out.get(tuple(new_key), 0) + v
    dims = [2, 2, 2, 2]
    dims[pos] = 3
    return T_from_int(out, dims)


def catalogue() -> Dict[str, Tensor]:
    """The declared exact catalogue (7 target tensors + declared companions)."""
    return {
        "Delta_4": delta_tensor(4),
        "M_2": mm2_tensor(),
        "T_trivial": twisted_tensor("trivial"),
        "T_pauli": twisted_tensor("pauli"),
        "K_4": k4_tensor(),
        "OA_plus": oa_tensor(False),
        "OA_minus": oa_tensor(True),
        "W_3": w3_tensor(),
        "U_3": u3_tensor(),
        "<2>_3": unit_tensor(2, 3),
        "<2>_4": unit_tensor(2, 4),
        "<3>_4": unit_tensor(3, 4),
        "<4>_4": unit_tensor(4, 4),
    }


# ---------------------------------------------------------------------------
# Cuts, flatness, balance, support
# ---------------------------------------------------------------------------

def canonical_masks(k: int) -> List[int]:
    return [m for m in range(1, 1 << k) if (m & 1) and m != (1 << k) - 1]


def flatten(t: Tensor, mask: int) -> List[List[Fraction]]:
    dims = t[1]
    k = len(dims)
    ps = [i for i in range(k) if (mask >> i) & 1]
    qs = [i for i in range(k) if not ((mask >> i) & 1)]
    nr = 1
    for i in ps:
        nr *= dims[i]
    nc = 1
    for i in qs:
        nc *= dims[i]
    zero: Any = 0 if all(isinstance(v, int) for v in t[0].values()) else Fraction(0)
    M = [[zero] * nc for _ in range(nr)]
    for key, val in t[0].items():
        ri = 0
        for i in ps:
            ri = ri * dims[i] + key[i]
        ci = 0
        for i in qs:
            ci = ci * dims[i] + key[i]
        M[ri][ci] = M[ri][ci] + val
    return M


def cut_rank(t: Tensor, mask: int) -> int:
    return rank_of(flatten(t, mask))


def cut_profile(t: Tensor) -> List[int]:
    k = len(t[1])
    return [cut_rank(t, m) for m in canonical_masks(k)]


def party_rank(t: Tensor, i: int) -> int:
    return cut_rank(t, 1 << i)


def gram_matrix(t: Tensor, mask: int) -> List[List[Any]]:
    M = flatten(t, mask)
    r = len(M)
    c = len(M[0])
    return [[sum(M[i][k] * M[j][k] for k in range(c)) for j in range(r)] for i in range(r)]


def is_flat(t: Tensor, mask: int) -> bool:
    """Exact flatness: r G^2 = tr(G) G for the Gram matrix G = M M^T."""
    M = flatten(t, mask)
    r = rank_of(M)
    if r == 0:
        return True
    if all(isinstance(v, int) for v in t[0].values()):
        nr = len(M)
        nc = len(M[0])
        G = [[sum(M[i][k] * M[j][k] for k in range(nc)) for j in range(nr)] for i in range(nr)]
        tr = sum(G[i][i] for i in range(nr))
        for i in range(nr):
            for j in range(nr):
                s2 = 0
                for k in range(nr):
                    s2 += G[i][k] * G[k][j]
                if r * s2 != tr * G[i][j]:
                    return False
        return True
    G = gram_matrix(t, mask)
    n = len(G)
    tr = sum(G[i][i] for i in range(n))
    G2 = [[sum(G[i][k] * G[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    return all(r * G2[i][j] == tr * G[i][j] for i in range(n) for j in range(n))


def all_cuts_flat(t: Tensor) -> bool:
    k = len(t[1])
    return all(is_flat(t, m) for m in canonical_masks(k))


def balanced_check(t: Tensor) -> bool:
    dims = t[1]
    for i in range(len(dims)):
        if party_rank(t, i) != dims[i]:
            return False
        if not is_flat(t, 1 << i):
            return False
    return True


def support_size(t: Tensor) -> int:
    return len(t[0])


def is_concise(t: Tensor) -> bool:
    return all(party_rank(t, i) == t[1][i] for i in range(len(t[1])))


def reduced_density_diagonal(t: Tensor, party: int) -> Dict[str, Any]:
    """Exact reduced density matrix rho_party (as a Fraction matrix) and its
    diagonal, for reporting filtered entropy experiments."""
    dims = t[1]
    k = len(dims)
    others = [i for i in range(k) if i != party]
    nr = dims[party]
    nc = 1
    for i in others:
        nc *= dims[i]
    W = [[Fraction(0)] * nc for _ in range(nr)]
    for key, val in t[0].items():
        ci = 0
        for i in others:
            ci = ci * dims[i] + key[i]
        W[key[party]][ci] += val
    rho = [[sum(W[i][k2] * W[j][k2] for k2 in range(nc)) for j in range(nr)] for i in range(nr)]
    norm = sum(rho[i][i] for i in range(nr))
    rho = [[rho[i][j] / norm for j in range(nr)] for i in range(nr)]
    offdiag_zero = all(rho[i][j] == 0 for i in range(nr) for j in range(nr) if i != j)
    return {
        "party": party,
        "norm_sq": norm,
        "diagonal": [rho[i][i] for i in range(nr)],
        "diagonal_matrix": offdiag_zero,
    }


# ---------------------------------------------------------------------------
# Exact unit-tensor restriction search (bounded, coordinate selections only)
# ---------------------------------------------------------------------------

def unit_equivalence_info(t: Tensor) -> Dict[str, Any] | None:
    """If ``t`` is exactly a sum of r rank-one product terms that are linearly
    independent in every leg, return r and the exact leg-rank certificate (then
    ``t`` is GL-equivalent to ``<r>_k``).  Else None."""
    dims = t[1]
    k = len(dims)
    supp = sorted(t[0].items())
    if not supp:
        return None
    r = len(supp)
    if any(v == 0 for _, v in supp):
        return None
    leg_ranks = []
    for leg in range(k):
        M = [[Fraction(0)] * r for _ in range(dims[leg])]
        for col, (key, _val) in enumerate(supp):
            M[key[leg]][col] = Fraction(1)
        rr = rank_of(M)
        if rr != r:
            return None
        leg_ranks.append(rr)
    return {
        "r": r,
        "leg_independence_ranks": leg_ranks,
        "support_coefficients": [str(v) for _, v in supp],
        "support_indices": [list(key) for key, _ in supp],
    }


def _restrict_by_selection(t: Tensor, keep: Sequence[Sequence[int]]) -> Tensor:
    dims = t[1]
    maps = []
    for i, ks in enumerate(keep):
        M = [
            [Fraction(1) if j == x else Fraction(0) for j in range(dims[i])]
            for x in ks
        ]
        maps.append(M)
    return apply_local(t, maps)


def unit_restriction_search(t: Tensor) -> Dict[str, Any]:
    """Largest r for which a coordinate-selection restriction of ``t`` is
    GL-equivalent to ``<r>_k``.  This certifies ``<r>_k <= t`` (exact
    single-copy subrank lower bound).  Bounded: enumerates all equal-size
    coordinate selections; certifies finite facts only."""
    dims = t[1]
    k = len(dims)
    for r in range(min(dims), 0, -1):
        allchoices = [list(combinations(range(dims[i]), r)) for i in range(k)]
        for keep in product(*allchoices):
            rt = _restrict_by_selection(t, keep)
            info = unit_equivalence_info(rt)
            if info is not None and info["r"] == r:
                return {
                    "max_r": r,
                    "keep": [list(x) for x in keep],
                    "certificate": info,
                }
    return {"max_r": 0, "keep": None, "certificate": None}


# ---------------------------------------------------------------------------
# Exact entropy and rational-power comparisons (no floats anywhere)
# ---------------------------------------------------------------------------

def pow2_H_scaled(weights: Sequence[Any], D: int) -> Fraction:
    """2^(D * H(weights)) as an exact Fraction (weights positive, sum 1,
    D a common multiple of all denominators)."""
    out = Fraction(1)
    for w in weights:
        w = Fraction(w)
        if w <= 0:
            raise ValueError("weights must be positive")
        exp = w * D
        if exp.denominator != 1:
            raise ValueError("D must clear the weight denominators")
        out *= Fraction(1, 1) / (w ** int(exp))
    return out


def entropy_cmp(a: Sequence[Any], b: Sequence[Any]) -> Dict[str, Any]:
    """Exact comparison of Shannon entropies H(a) vs H(b) for rational
    probability vectors.  Returns sign of H(a)-H(b) and the integer
    certificate (raised to the common denominator D)."""
    a = [Fraction(x) for x in a]
    b = [Fraction(x) for x in b]
    if sum(a) != 1 or sum(b) != 1:
        raise ValueError("weights must sum to 1")
    D = 1
    for w in list(a) + list(b):
        D = _lcm(D, w.denominator)
    A = pow2_H_scaled(a, D)
    B = pow2_H_scaled(b, D)
    sign = (A > B) - (A < B)
    return {"sign": sign, "D": D, "lhs_power": str(A), "rhs_power": str(B)}


def integer_root_bracket(n: int, q: int, scale_digits: int) -> Tuple[int, int]:
    """Integers (lo, hi) with lo <= 10^k * n^(1/q) <= hi, hi-lo <= 1."""
    if n < 0:
        raise ValueError("negative radicand")
    ten = 10 ** scale_digits
    target = n * (10 ** (q * scale_digits))
    lo, hi = 0, 1
    while hi ** q <= target:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid ** q <= target:
            lo = mid
        else:
            hi = mid
    if lo ** q == target:
        return lo, lo
    return lo, lo + 1


def _term_bracket(term: Tuple[Fraction, int, int], scale_digits: int) -> Tuple[Fraction, Fraction]:
    """Bracket coef * n^(1/q) by rationals at precision 10^-scale_digits."""
    coef, n, q = term
    coef = Fraction(coef)
    lo, hi = integer_root_bracket(n, q, scale_digits)
    scale = 10 ** scale_digits
    a = coef * Fraction(lo, scale)
    b = coef * Fraction(hi, scale)
    return (a, b) if a <= b else (b, a)


def root_sum_cmp(
    lhs_terms: Sequence[Tuple[Fraction, int, int]],
    rhs_terms: Sequence[Tuple[Fraction, int, int]],
    max_digits: int = 14,
) -> Dict[str, Any]:
    """Certified exact comparison of two finite sums of rational multiples of
    integer q-th roots.  Returns sign and the exact rational brackets used.
    Term = (coefficient Fraction, radicand int >= 0, root index int >= 1)."""
    for digits in range(2, max_digits + 1):
        lo_l = Fraction(0)
        hi_l = Fraction(0)
        for term in lhs_terms:
            if term[1] == 0:
                continue
            a, b = _term_bracket(term, digits)
            lo_l += a
            hi_l += b
        lo_r = Fraction(0)
        hi_r = Fraction(0)
        for term in rhs_terms:
            if term[1] == 0:
                continue
            a, b = _term_bracket(term, digits)
            lo_r += a
            hi_r += b
        if lo_l > hi_r:
            return {"sign": 1, "digits": digits, "lhs": [str(lo_l), str(hi_l)], "rhs": [str(lo_r), str(hi_r)]}
        if hi_l < lo_r:
            return {"sign": -1, "digits": digits, "lhs": [str(lo_l), str(hi_l)], "rhs": [str(lo_r), str(hi_r)]}
    raise RuntimeError("could not decide root sum comparison")


def power_cmp(base_a: Fraction, exp_a: Fraction, base_b: Fraction, exp_b: Fraction) -> Dict[str, Any]:
    """Certified exact comparison base_a^exp_a vs base_b^exp_b for positive
    rationals and rational exponents."""
    base_a = Fraction(base_a)
    base_b = Fraction(base_b)
    exp_a = Fraction(exp_a)
    exp_b = Fraction(exp_b)
    L = _lcm(exp_a.denominator, exp_b.denominator)
    lhs = base_a ** int(exp_a * L)
    rhs = base_b ** int(exp_b * L)
    sign = (lhs > rhs) - (lhs < rhs)
    return {"sign": sign, "raise_to": L, "lhs_power": str(lhs), "rhs_power": str(rhs)}


# ---------------------------------------------------------------------------
# Noncommutative slice algebra, commutator span and the 111-algebra
# ---------------------------------------------------------------------------

def slice_space(t: Tensor, leg: int = 0) -> List[List[List[Fraction]]]:
    """The space spanned by the slices of ``t`` along ``leg``, returned as the
    raw list of slice matrices (only for 3-party tensors with equal dims on the
    two remaining legs)."""
    dims = t[1]
    if len(dims) != 3:
        raise ValueError("slice algebra is declared for 3-party tensors only")
    others = [i for i in range(3) if i != leg]
    if dims[others[0]] != dims[others[1]]:
        raise ValueError("the two non-slice legs must have equal dimension")
    d = dims[others[0]]
    out = []
    for a in range(dims[leg]):
        M = [[Fraction(0)] * d for _ in range(d)]
        for key, val in t[0].items():
            if key[leg] == a:
                M[key[others[0]]][key[others[1]]] = val
        out.append(M)
    return out


def slice_space_basis(t: Tensor, leg: int = 0) -> List[List[List[Any]]]:
    """A basis of the slice space (exact row reduction on vectorised slices)."""
    S = slice_space(t, leg)
    d = len(S[0])
    basis_vecs: List[List[Any]] = []
    basis_mats: List[List[List[Any]]] = []
    for M in S:
        v = mat_vec(M)
        if rank_of(basis_vecs + [v]) > len(basis_vecs):
            basis_vecs.append(v)
            basis_mats.append([[v[i * d + j] for j in range(d)] for i in range(d)])
    return basis_mats


def commutator_span_dim(t: Tensor, leg: int = 0) -> int:
    B = slice_space_basis(t, leg)
    d = len(B[0])
    comms = []
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            C1 = mat_mul(B[i], B[j])
            C2 = mat_mul(B[j], B[i])
            comms.append([[C1[a][b] - C2[a][b] for b in range(d)] for a in range(d)])
    if not comms:
        return 0
    return rank_of([mat_vec(M) for M in comms])


def slice_algebra_dim(t: Tensor, leg: int = 0) -> int:
    """Dimension of the unital associative algebra generated by the slice space
    inside End(C^d)."""
    B = slice_space_basis(t, leg)
    d = len(B[0])
    I = [[Fraction(1) if a == b else Fraction(0) for b in range(d)] for a in range(d)]
    gens = [I] + B
    basis_vecs: List[List[Fraction]] = []

    def add_if_new(v: List[Fraction]) -> bool:
        if rank_of(basis_vecs + [v]) > len(basis_vecs):
            basis_vecs.append(v)
            return True
        return False

    for g in gens:
        add_if_new(mat_vec(g))
    frontier = list(gens)
    while frontier:
        new_frontier = []
        current = [
            [[basis_vecs[k][i * d + j] for j in range(d)] for i in range(d)]
            for k in range(len(basis_vecs))
        ]
        for A in frontier:
            for Bm in current:
                prod = mat_mul(A, Bm)
                if add_if_new(mat_vec(prod)):
                    new_frontier.append(prod)
        frontier = new_frontier
    return len(basis_vecs)


def alg111_data(t: Tensor) -> Tuple[int, List[List[Fraction]], int]:
    """The 111-algebra of a concise 3-party square tensor (Landsberg survey
    Definition 7.3 / Jelisiejew-Pal-Landsberg Theorem 1.10): triples
    (X, Y, Z) in End(A) x End(B) x End(C) with X o_A T = Y o_B T = Z o_C T.
    Returns (dimension, basis vectors, d)."""
    dims = t[1]
    if len(dims) != 3 or len(set(dims)) != 1:
        raise ValueError("111-algebra is declared for 3-party equal-dim tensors")
    d = dims[0]
    nvar = 3 * d * d

    def vidx(which: int, a: int, al: int) -> int:
        return which * d * d + a * d + al

    rows = []
    for a in range(d):
        for b in range(d):
            for c in range(d):
                row1 = [Fraction(0)] * nvar
                row2 = [Fraction(0)] * nvar
                for al in range(d):
                    row1[vidx(0, a, al)] += t[0].get((al, b, c), Fraction(0))
                for be in range(d):
                    row1[vidx(1, b, be)] -= t[0].get((a, be, c), Fraction(0))
                for be in range(d):
                    row2[vidx(1, b, be)] += t[0].get((a, be, c), Fraction(0))
                for ga in range(d):
                    row2[vidx(2, c, ga)] -= t[0].get((a, b, ga), Fraction(0))
                rows.append(row1)
                rows.append(row2)
    basis = nullspace(rows, nvar)
    return len(basis), basis, d


def _split_triple(vec: Sequence[Fraction], d: int) -> Tuple[List[List[Fraction]], ...]:
    def blk(off: int) -> List[List[Fraction]]:
        return [[vec[off + a * d + al] for al in range(d)] for a in range(d)]

    return blk(0), blk(d * d), blk(2 * d * d)


def alg111_report(t: Tensor) -> Dict[str, Any]:
    dim, basis, d = alg111_data(t)
    triples = [_split_triple(v, d) for v in basis]
    commutative = True
    closed = True
    for u in triples:
        for v in triples:
            for leg in range(3):
                if mat_mul(u[leg], v[leg]) != mat_mul(v[leg], u[leg]):
                    commutative = False
                prod = mat_mul(u[leg], v[leg])
                _ = prod
            vec = (
                mat_vec(mat_mul(u[0], v[0]))
                + mat_vec(mat_mul(u[1], v[1]))
                + mat_vec(mat_mul(u[2], v[2]))
            )
            if not in_span(vec, basis):
                closed = False
    I = [[Fraction(1) if a == b else Fraction(0) for b in range(d)] for a in range(d)]
    vecI = mat_vec(I) * 3
    unital = in_span(vecI, basis)
    proj = [[Fraction(0)] * len(basis) for _ in range(d * d)]
    for kk, v in enumerate(basis):
        for i in range(d * d):
            proj[i][kk] = v[i]
    proj_injective = rank_of(proj) == len(basis) if basis else True
    return {
        "dim": dim,
        "d": d,
        "commutative": commutative,
        "closed_under_product": closed,
        "unital": unital,
        "projection_to_A_injective": proj_injective,
    }


# ---------------------------------------------------------------------------
# Cayley 2x2x2 hyperdeterminant (exact)
# ---------------------------------------------------------------------------

def hyperdet(entries: Dict[Tuple[int, int, int], Any]) -> Fraction:
    """Cayley's degree-4 2x2x2 hyperdeterminant, exact over Q."""
    g = lambda a, b, c: Fraction(entries.get((a, b, c), 0))  # noqa: E731
    a000, a001, a010, a011 = g(0, 0, 0), g(0, 0, 1), g(0, 1, 0), g(0, 1, 1)
    a100, a101, a110, a111 = g(1, 0, 0), g(1, 0, 1), g(1, 1, 0), g(1, 1, 1)
    sq = (a000 * a111) ** 2 + (a001 * a110) ** 2 + (a010 * a101) ** 2 + (a100 * a011) ** 2
    pair = (
        a000 * a111 * a001 * a110
        + a000 * a111 * a010 * a101
        + a000 * a111 * a100 * a011
        + a001 * a110 * a010 * a101
        + a001 * a110 * a100 * a011
        + a010 * a101 * a100 * a011
    )
    quad = a000 * a011 * a101 * a110 + a001 * a010 * a100 * a111
    return sq - 2 * pair + 4 * quad


def det_exact(M: Sequence[Sequence[Any]]) -> Fraction:
    """Exact determinant over Q (small matrices; Bareiss-free Fraction elimination)."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    det = Fraction(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            det = -det
        det *= A[c][c]
        pv = A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / pv
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return det


def hyperdet_gl_law_witness() -> Dict[str, Any]:
    """Exact verification of Det((A x B x C)T) = (det A det B det C)^2 Det(T)
    on integer invertible filters."""
    tests = []
    base = {
        "GHZ_3": T_from_int({(0, 0, 0): 1, (1, 1, 1): 1}, (2, 2, 2)),
        "W_3": w3_tensor(),
    }
    filters = [
        ("diag(1,2) x I x I", [[[1, 0], [0, 2]], [[1, 0], [0, 1]], [[1, 0], [0, 1]]]),
        ("[[1,1],[0,1]] x [[1,0],[1,1]] x I",
         [[[1, 1], [0, 1]], [[1, 0], [1, 1]], [[1, 0], [0, 1]]]),
    ]
    for name, tens in sorted(base.items()):
        d0 = hyperdet(tens[0])
        for fname, mats in filters:
            dets = [det_exact(m) for m in mats]
            scale = Fraction(1)
            for x in dets:
                scale *= x
            scale = scale ** 2
            tf = apply_local(tens, mats)
            d1 = hyperdet(tf[0])
            tests.append(
                {
                    "tensor": name,
                    "filter": fname,
                    "det_A_det_B_det_C": [str(x) for x in dets],
                    "Det_before": str(d0),
                    "Det_after": str(d1),
                    "predicted_after": str(d0 * scale),
                    "law_holds": d1 == d0 * scale,
                }
            )
    return {"tests": tests, "all_laws_hold": all(t["law_holds"] for t in tests)}


# ---------------------------------------------------------------------------
# Report builders
# ---------------------------------------------------------------------------

def catalogue_report() -> Dict[str, Any]:
    cat = catalogue()
    out: Dict[str, Any] = {}
    for name in sorted(cat):
        tens = cat[name]
        k = len(tens[1])
        prof = cut_profile(tens)
        flats = [is_flat(tens, m) for m in canonical_masks(k)]
        out[name] = {
            "dims": list(tens[1]),
            "arity": k,
            "support_size": support_size(tens),
            "canonical_masks": canonical_masks(k),
            "cut_profile": prof,
            "flat_per_mask": flats,
            "all_cuts_flat": all(flats),
            "balanced": balanced_check(tens),
            "concise": is_concise(tens),
            "max_cut_rank": max(prof) if prof else 0,
            "min_cut_rank": min(prof) if prof else 0,
        }
    return out


def _is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def class_k_report() -> Dict[str, Any]:
    """Exact class-K value vector on the declared catalogue: gauge vector,
    minimum cut rank (asymptotic slice rank), uniform-theta flat lower/upper
    quantum value with exact power certificates, and pair equality data."""
    cat = catalogue()
    per_tensor: Dict[str, Any] = {}
    for name in sorted(cat):
        tens = cat[name]
        prof = cut_profile(tens)
        k = len(tens[1])
        masks = canonical_masks(k)
        prod_ranks = 1
        for r in prof:
            prod_ranks *= r
        base = {
            "gauge_values": {str(m): r for m, r in zip(masks, prof)},
            "asymptotic_slice_rank_min_cut_rank": min(prof),
            "max_cut_rank": max(prof),
            "uniform_theta_product_of_ranks": prod_ranks,
            "uniform_theta_root_index": len(masks),
            "all_cuts_flat": all_cuts_flat(tens),
            "ranks_powers_of_two": all(_is_power_of_two(r) for r in prof),
        }
        if base["ranks_powers_of_two"]:
            e = 0
            for r in prof:
                e += r.bit_length() - 1
            base["uniform_theta_exponent_log2"] = e
        per_tensor[name] = base

    # exact pairwise comparisons on the uniform-theta flat values
    def uniform_cmp(a: str, b: str) -> Dict[str, Any]:
        pa = per_tensor[a]["uniform_theta_product_of_ranks"]
        pb = per_tensor[b]["uniform_theta_product_of_ranks"]
        ka = per_tensor[a]["uniform_theta_root_index"]
        kb = per_tensor[b]["uniform_theta_root_index"]
        L = _lcm(ka, kb)
        lhs = pa ** (L // ka)
        rhs = pb ** (L // kb)
        return {
            "pair": [a, b],
            "raise_to": L,
            "lhs_integer_power": lhs,
            "rhs_integer_power": rhs,
            "sign": (lhs > rhs) - (lhs < rhs),
        }

    comparisons = [
        uniform_cmp("T_trivial", "OA_plus"),
        uniform_cmp("T_trivial", "K_4"),
        uniform_cmp("K_4", "OA_plus"),
        uniform_cmp("T_trivial", "M_2"),
        uniform_cmp("T_trivial", "Delta_4"),
    ]

    # matched-B groups inside the declared catalogue
    groups: Dict[Tuple[int, Tuple[int, ...]], List[str]] = {}
    for name in sorted(cat):
        key = (len(cat[name][1]), tuple(cut_profile(cat[name])))
        groups.setdefault(key, []).append(name)
    matched = [
        {"arity": k, "profile": list(prof), "members": sorted(v)}
        for (k, prof), v in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[1]))
    ]
    return {
        "per_tensor": per_tensor,
        "uniform_theta_comparisons": comparisons,
        "profile_groups": matched,
    }


def pinning_report() -> Dict[str, Any]:
    """Spectral-pinning lemma: Q~(T) = R~(T) = c forces phi(T) = c for every
    universal spectral point phi (CVZ Proposition 1.6 / VZ26 Theorem 1.1).
    Exact certificates computed in-lane."""
    pins: List[Dict[str, Any]] = []

    # (a) unit tensors: R = Q = r exactly
    for r in (1, 2, 3, 4):
        t = unit_tensor(r, 3)
        prof = cut_profile(t)
        # tensor rank lower bound: every cut rank is <= R (flattening-rank bound);
        # upper bound: the explicit r-term decomposition of the unit tensor
        R_lower = max(prof)
        R_upper = r
        support_terms = support_size(t)
        # subrank: <r>_3 <= <r>_3 gives Q >= r; Q <= min_b R_b since <s>_3 <= T
        # forces s = R_b(<s>_3) <= R_b(T) for every cut b
        Q_lower = r
        Q_upper = min(prof)
        pins.append(
            {
                "tensor": "<%d>_3" % r,
                "profile": prof,
                "support_size": support_terms,
                "R_exact": R_lower if R_lower == R_upper else None,
                "Q_exact": Q_lower if Q_lower == Q_upper else None,
                "pinned_value": r if (R_lower == R_upper == r and Q_lower == Q_upper == r) else None,
                "certificate": "R >= max_b R_b = %d and R <= support = %d (explicit decomposition); Q >= %d and Q <= min_b R_b = %d"
                % (R_lower, support_terms, Q_lower, Q_upper),
            }
        )

    # (b) Delta_4 = <4>_3 is pinned at 4
    d4 = delta_tensor(4)
    d4_prof = cut_profile(d4)
    d4_search = unit_restriction_search(d4)
    pins.append(
        {
            "tensor": "Delta_4",
            "profile": d4_prof,
            "R_exact": 4,
            "Q_exact": 4,
            "pinned_value": 4,
            "certificate": {
                "unit_restriction_search": d4_search,
                "rank_lower_from_flattening": max(d4_prof),
                "rank_upper_from_explicit_decomposition": support_size(d4),
                "note": "R >= max_b R_b = 4 (flattening-rank lower bound) and R <= 4 (explicit four-term decomposition of <4>_3); Q = 4 from the coordinate-selection certificate",
            },
        }
    )

    # (c) sized matrix-multiplication tensors with a 1-dim leg: Q~ = 1, R~ = 2
    one_leg = []
    for name, tens in (
        ("<2,1,1>", sized_mm_tensor(2, 1, 1)),
        ("<1,2,1>", sized_mm_tensor(1, 2, 1)),
        ("<1,1,2>", sized_mm_tensor(1, 1, 2)),
    ):
        prof = cut_profile(tens)
        one_leg.append(
            {
                "tensor": name,
                "dims": list(tens[1]),
                "profile": prof,
                "support_size": support_size(tens),
                "Qtilde_exact": min(prof),
                "Rtilde_exact": max(prof),
                "certificate": "Q~ >= Q and Q~ <= min_b R_b = %d; R~ >= max_b R_b = %d and R~ <= R <= support = %d"
                % (min(prof), max(prof), support_size(tens)),
            }
        )

    # (d) 2-tensors (k = 2): rank pins all spectral points
    mat_tests = []
    for name, d, dims in (
        ("[[1,0],[0,1]]", {(0, 0): 1, (1, 1): 1}, (2, 2)),
        ("[[1,1],[0,1]]", {(0, 0): 1, (0, 1): 1, (1, 1): 1}, (2, 2)),
        ("[[1,2,0],[0,1,3]]", {(0, 0): 1, (0, 1): 2, (1, 1): 1, (1, 2): 3}, (2, 3)),
    ):
        t = T_from_int(d, dims)
        r = cut_rank(t, 1)
        mat_tests.append(
            {
                "matrix": name,
                "dims": list(dims),
                "rank": r,
                "Q_exact": r,
                "R_exact": r,
                "pinned_value": r,
                "certificate": "k = 2: rank is additive and multiplicative; Q = R = rank",
            }
        )

    # (e) closure under direct sum and tensor product of pinned tensors
    t2 = unit_tensor(2, 3)
    t3 = unit_tensor(3, 3)
    ds = t_direct_sum(t2, t3)
    kr = t_kron(t2, t3)
    closure = [
        {
            "operation": "direct_sum",
            "operands": ["<2>_3", "<3>_3"],
            "result_profile": cut_profile(ds),
            "result_equals_unit_5": ds[0] == unit_tensor(5, 3)[0] and ds[1] == (5, 5, 5),
            "pinned_value": 5,
        },
        {
            "operation": "kronecker_product",
            "operands": ["<2>_3", "<3>_3"],
            "result_profile": cut_profile(kr),
            "result_equals_unit_6": kr[0] == unit_tensor(6, 3)[0] and kr[1] == (6, 6, 6),
            "pinned_value": 6,
        },
    ]

    # (f) pins forced by explicit exact restrictions (S <= T => phi(S) <= phi(T))
    restrictions = []
    cat = catalogue()
    for name in ("Delta_4", "M_2", "W_3", "U_3", "<2>_3"):
        res = unit_restriction_search(cat[name])
        restrictions.append(
            {
                "target": name,
                "certified_unit_restriction": res["max_r"],
                "keep": res["keep"],
                "note": "a coordinate-selection restriction equal (up to local GL) to <%d>_3 certifies phi(%s) >= %d for every spectral point phi"
                % (res["max_r"], name, res["max_r"]),
            }
        )
    for name in ("T_trivial", "T_pauli", "K_4", "OA_plus", "OA_minus", "<2>_4", "<3>_4", "<4>_4"):
        res = unit_restriction_search(cat[name])
        restrictions.append(
            {
                "target": name,
                "certified_unit_restriction": res["max_r"],
                "keep": res["keep"],
                "note": "coordinate-selection restriction to <%d>_4" % res["max_r"],
            }
        )

    unpinned = [
        {"tensor": "W_3", "own_endpoint_brackets": ["3*2^(-2/3) (cited) <= Q~", "R~ <= R = 3 (own)"], "committed_interval": "[3*2^(-2/3), 2]"},
        {"tensor": "M_2", "own_endpoint_brackets": ["2 <= Q~ <= 4", "4 <= R~ <= 7"], "committed_interval": "[4, 2^omega]"},
        {"tensor": "T_trivial/T_pauli", "own_endpoint_brackets": ["2 <= Q~ <= 4", "4 <= R~ <= 16"], "committed_interval": "[(729/16)^(1/3), 16]"},
        {"tensor": "K_4", "own_endpoint_brackets": ["2 <= Q~ <= 4", "4 <= R~ <= 16"], "committed_interval": "[4, 16]"},
        {"tensor": "OA_plus/OA_minus", "own_endpoint_brackets": ["3 <= Q~ <= 4", "4 <= R~ <= 16"], "committed_interval": "[3, 16]"},
        {"tensor": "U_3", "own_endpoint_brackets": ["2 <= Q~ <= 3", "3 <= R~ <= 6"], "committed_interval": "[3, 3931/1000)"},
    ]

    return {
        "pinned_unit_tensors": pins,
        "one_leg_sized_mm": one_leg,
        "matrix_pinning_k2": mat_tests,
        "pinned_closure": closure,
        "own_unit_restriction_bounds": restrictions,
        "unpinned_catalogue": unpinned,
    }


def rank_product_report() -> Dict[str, Any]:
    """The rank-product (all-cuts-flat moment-polytope) functional
    ``M^theta(T) = prod_b R_b(T)^{theta_b}``: monotone, multiplicative,
    normalised, but NOT additive for any theta supported on two or more cuts
    (Holder equality case).  Exact certificates."""
    cat = catalogue()

    # multiplicative check on exact Kronecker products (3-party, small dims)
    mult_checks = []
    for a, b in (("Delta_4", "M_2"), ("M_2", "W_3"), ("U_3", "U_3"), ("<2>_3", "M_2")):
        ta, tb = cat[a], cat[b]
        tk = t_kron(ta, tb)
        pa, pb, pk = cut_profile(ta), cut_profile(tb), cut_profile(tk)
        mult_checks.append(
            {
                "factors": [a, b],
                "product_profile": pk,
                "expected": [x * y for x, y in zip(pa, pb)],
                "ranks_multiplicative": pk == [x * y for x, y in zip(pa, pb)],
            }
        )

    # direct-sum sub/super-additivity scan for the declared theta family
    # theta = alpha * delta_{b1} + (1-alpha) * delta_{b2}; for every pair of
    # cuts a declared witness tensor with non-proportional rank ratios is used
    witnesses = []

    def scan(k: int, candidates: Dict[str, Tensor]) -> Dict[str, Any]:
        masks = canonical_masks(k)
        t_unit = unit_tensor(2, k)
        p_unit = cut_profile(t_unit)
        profiles = {name: cut_profile(T) for name, T in sorted(candidates.items())}
        pairs_covered = 0
        instances = []
        uncovered = []
        for i in range(len(masks)):
            for j in range(i + 1, len(masks)):
                chosen = None
                for name in sorted(candidates):
                    p = profiles[name]
                    if p_unit[i] * p[j] != p_unit[j] * p[i]:
                        chosen = name
                        break
                if chosen is None:
                    uncovered.append([masks[i], masks[j]])
                    continue
                pairs_covered += 1
                p = profiles[chosen]
                for num, den in ((1, 2), (1, 3)):
                    x1, x2 = p_unit[i], p_unit[j]
                    y1, y2 = p[i], p[j]
                    lhs_terms = [
                        (
                            Fraction(1),
                            (x1 + y1) ** num * (x2 + y2) ** (den - num),
                            den,
                        )
                    ]
                    rhs_terms = [
                        (Fraction(1), x1 ** num * x2 ** (den - num), den),
                        (Fraction(1), y1 ** num * y2 ** (den - num), den),
                    ]
                    cert = root_sum_cmp(lhs_terms, rhs_terms)
                    instances.append(
                        {
                            "cuts": [masks[i], masks[j]],
                            "alpha": "%d/%d" % (num, den),
                            "witness_S": chosen,
                            "ranks_T": [x1, x2],
                            "ranks_S": [y1, y2],
                            "superadditivity_sign": cert["sign"],
                            "certificate": cert,
                        }
                    )
        return {
            "arity": k,
            "cut_pairs_total": len(masks) * (len(masks) - 1) // 2,
            "cut_pairs_covered": pairs_covered,
            "uncovered_pairs": uncovered,
            "instances": instances,
        }

    cands4 = {
        "T_trivial": cat["T_trivial"],
        "K_4": cat["K_4"],
        "OA_plus": cat["OA_plus"],
    }
    for pos in range(4):
        cands4["S_%d" % pos] = odd_leg_4party_tensor(pos)
    cands3 = {
        "profile_223": profile_tensor_223(),
        "profile_322": profile_tensor_322(),
        "profile_233": profile_tensor_233(),
    }
    scan4 = scan(4, cands4)
    scan3 = scan(3, cands3)
    witnesses = scan4["instances"] + scan3["instances"]
    strict_count = sum(1 for w in witnesses if w["superadditivity_sign"] == 1)
    equality_count = sum(1 for w in witnesses if w["superadditivity_sign"] == 0)
    subadditive_count = sum(1 for w in witnesses if w["superadditivity_sign"] == -1)
    witness_profiles = {
        name: cut_profile(T) for name, T in sorted(list(cands4.items()) + list(cands3.items()))
    }

    # single-cut theta (gauge point) is additive: ranks add on direct sums
    gauge_additivity = None
    t_sum = t_direct_sum(cat["<2>_4"], cat["<3>_4"])
    p_sum = cut_profile(t_sum)
    gauge_additivity = {
        "pair": ["<2>_4", "<3>_4"],
        "profiles": [cut_profile(cat["<2>_4"]), cut_profile(cat["<3>_4"])],
        "sum_profile": p_sum,
        "ranks_add_on_all_cuts": all(
            p_sum[i] == cut_profile(cat["<2>_4"])[i] + cut_profile(cat["<3>_4"])[i] for i in range(7)
        ),
    }

    return {
        "multiplicativity_checks": mult_checks,
        "rank_sum_ranks_add": gauge_additivity,
        "holder_scan_k4": {k: v for k, v in scan4.items() if k != "instances"},
        "holder_scan_k3": {k: v for k, v in scan3.items() if k != "instances"},
        "witness_profiles": witness_profiles,
        "mixed_theta_defects": witnesses,
        "mixed_theta_strict_superadditive_count": strict_count,
        "mixed_theta_equality_count": equality_count,
        "mixed_theta_subadditive_count": subadditive_count,
        "decisive_example": {
            "theta": "1/2 delta_{mask3} + 1/2 delta_{mask5}",
            "T": "<2>_4",
            "S": "T_trivial",
            "M(T)": "2",
            "M(S)": "8",
            "M(T+S)": "sqrt(108)",
            "M(T)+M(S)": "10",
            "certificate": "sqrt(108) > 10 iff 108 > 100",
        },
    }


def qtilde_rtilde_report() -> Dict[str, Any]:
    """Clarification of Q~ vs spectral points, with exact own certificates:
    the sized matrix-multiplication Kronecker identity, the exact 7-term rank
    decomposition of M_2, exact Q~/R~ for one-leg tensors, and the resulting
    exact non-multiplicativity of Q~ and R~ (hence they are not spectral
    points for k >= 3)."""
    m2 = mm2_tensor()
    a = sized_mm_tensor(2, 1, 1)
    b = sized_mm_tensor(1, 2, 1)
    c = sized_mm_tensor(1, 1, 2)
    kron = t_kron(t_kron(a, b), c)

    def rank1_sum(terms: Sequence[Tuple[Sequence[int], Sequence[int], Sequence[int]]], dims: Sequence[int]) -> Tensor:
        acc: Tensor = ({}, tuple(dims))
        for u, v, w in terms:
            dd: Dict[Tuple[int, int, int], Fraction] = {}
            for i in range(dims[0]):
                for j in range(dims[1]):
                    for k in range(dims[2]):
                        val = Fraction(u[i]) * Fraction(v[j]) * Fraction(w[k])
                        if val != 0:
                            dd[(i, j, k)] = val
            acc = t_add(acc, (dd, tuple(dims)))
        return acc

    seven_terms = [
        ([1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]),
        ([0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 1, -1]),
        ([1, 0, 0, 0], [0, 1, 0, -1], [0, 1, 0, 1]),
        ([0, 0, 0, 1], [-1, 0, 1, 0], [1, 0, 1, 0]),
        ([1, 1, 0, 0], [0, 0, 0, 1], [-1, 1, 0, 0]),
        ([-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]),
        ([0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]),
    ]
    acc = rank1_sum(seven_terms, (4, 4, 4))

    # two-term decomposition of <2,1,1> (rank 2)
    one_leg_rank = {
        "<2,1,1>": {"dims": list(a[1]), "profile": cut_profile(a), "support": support_size(a), "rank": max(cut_profile(a))},
        "<1,2,1>": {"dims": list(b[1]), "profile": cut_profile(b), "support": support_size(b), "rank": max(cut_profile(b))},
        "<1,1,2>": {"dims": list(c[1]), "profile": cut_profile(c), "support": support_size(c), "rank": max(cut_profile(c))},
    }

    q_search = unit_restriction_search(m2)
    m2_prof = cut_profile(m2)

    return {
        "kron_identity": {
            "identity": "M_2 = <2,1,1> (x) <1,2,1> (x) <1,1,2>",
            "factor_dims": [list(a[1]), list(b[1]), list(c[1])],
            "kron_dims": list(kron[1]),
            "equals_M2": kron[0] == m2[0] and kron[1] == m2[1],
            "flag": "exact equality of rational tensors",
        },
        "seven_term_rank_certificate": {
            "terms": [list(map(list, t)) for t in seven_terms],
            "sum_equals_M2": acc[0] == m2[0] and acc[1] == m2[1],
            "consequence": "R(M_2) <= 7 hence R~(M_2) <= 7",
        },
        "one_leg_tensors": one_leg_rank,
        "M2_profile": m2_prof,
        "M2_unit_restriction": q_search,
        "consequences": {
            "M2_Q_bounds_own": [q_search["max_r"], min(m2_prof)],
            "M2_R_bounds_own": [max(m2_prof), 7],
            "one_leg_Qtilde_product": 1,
            "one_leg_Rtilde_product": 8,
            "Qtilde_fails_multiplicativity": "Q~(M_2) >= Q(M_2) >= %d > 1 = product of factor Q~"
            % q_search["max_r"],
            "Rtilde_fails_multiplicativity": "R~(M_2) <= R(M_2) <= 7 < 8 = product of factor R~",
        },
    }


def slice_algebra_report() -> Dict[str, Any]:
    """Noncommutative slice-algebra and commutator-span invariants on the
    3-party catalogue, plus the exact invertible-filter witness refuting
    restriction monotonicity (hence refuting them as spectral points)."""
    cat = catalogue()
    rows: Dict[str, Any] = {}
    for name in ("Delta_4", "M_2", "<2>_3", "W_3", "U_3"):
        tens = cat[name]
        S = slice_space_basis(tens, 0)
        rows[name] = {
            "dims": list(tens[1]),
            "slice_space_dim": len(S),
            "commutator_span_dim": commutator_span_dim(tens, 0),
            "slice_algebra_dim": slice_algebra_dim(tens, 0),
        }

    I2 = [[1, 0], [0, 1]]
    B = [[1, 1], [1, 2]]
    Bshear = [[1, 1], [0, 1]]
    base = cat["<2>_3"]
    witnesses = []
    for label, mats in (
        ("I x [[1,1],[1,2]] x I", [I2, B, I2]),
        ("I x [[1,1],[0,1]] x I", [I2, Bshear, I2]),
        ("[[1,1],[1,2]] x I x I", [B, I2, I2]),
        ("[[1,1],[0,1]] x I x I", [Bshear, I2, I2]),
    ):
        dets = [str(det_exact(m)) for m in mats]
        tf = apply_local(base, mats)
        witnesses.append(
            {
                "filter": label,
                "det_of_local_maps": dets,
                "invertible": all(Fraction(x) != 0 for x in dets),
                "profile_after": cut_profile(tf),
                "commutator_span_dim_after": commutator_span_dim(tf, 0),
                "slice_algebra_dim_after": slice_algebra_dim(tf, 0),
            }
        )
    base_comm = rows["<2>_3"]["commutator_span_dim"]
    base_alg = rows["<2>_3"]["slice_algebra_dim"]
    changing = [
        w
        for w in witnesses
        if w["invertible"]
        and (w["commutator_span_dim_after"] != base_comm or w["slice_algebra_dim_after"] != base_alg)
    ]
    return {
        "invariant_values": rows,
        "filter_witnesses": witnesses,
        "non_invariant_witness_count": len(changing),
        "non_invariant_examples": changing[:2],
        "separation_Delta4_vs_M2": {
            "commutator_span_dim": [rows["Delta_4"]["commutator_span_dim"], rows["M_2"]["commutator_span_dim"]],
            "slice_algebra_dim": [rows["Delta_4"]["slice_algebra_dim"], rows["M_2"]["slice_algebra_dim"]],
            "separates": rows["Delta_4"]["commutator_span_dim"] != rows["M_2"]["commutator_span_dim"],
        },
    }


def alg111_catalogue_report() -> Dict[str, Any]:
    cat = catalogue()
    rows: Dict[str, Any] = {}
    for name in ("Delta_4", "M_2", "<2>_3", "W_3", "U_3"):
        rows[name] = alg111_report(cat[name])

    # GL invariance spot-checks and a monotonicity refutation
    I2 = [[1, 0], [0, 1]]
    B = [[1, 1], [1, 2]]
    base = cat["<2>_3"]
    gl_checks = []
    for label, mats in (
        ("I x [[1,1],[1,2]] x I", [I2, B, I2]),
        ("[[1,1],[1,2]] x I x I", [B, I2, I2]),
        ("I x I x [[1,1],[1,2]]", [I2, I2, B]),
    ):
        tf = apply_local(base, mats)
        gl_checks.append(
            {
                "filter": label,
                "dim_before": rows["<2>_3"]["dim"],
                "dim_after": alg111_data(tf)[0],
            }
        )
    D = [[1, 0, 0, 0], [0, 2, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    d4f = apply_local(cat["Delta_4"], [D, I4, I4])
    gl_checks.append(
        {
            "filter": "diag(1,2,1,1) x I_4 x I_4 on Delta_4",
            "dim_before": rows["Delta_4"]["dim"],
            "dim_after": alg111_data(d4f)[0],
        }
    )

    # exact restriction <2>_3 <= M_2 and dimension comparison (monotonicity failure)
    keep = unit_restriction_search(cat["M_2"])["keep"]
    m2 = cat["M_2"]
    restricted = _restrict_by_selection(m2, keep)
    restr_info = unit_equivalence_info(restricted)

    return {
        "dimensions": {k: v["dim"] for k, v in sorted(rows.items())},
        "theorem_7_4_properties": rows,
        "all_theorem_7_4_properties_hold": all(
            v["commutative"] and v["closed_under_product"] and v["unital"] and v["projection_to_A_injective"]
            for v in rows.values()
        ),
        "gl_invariance_spot_checks": gl_checks,
        "gl_invariance_holds_on_checks": all(c["dim_before"] == c["dim_after"] for c in gl_checks),
        "monotonicity_refutation": {
            "restriction": "<2>_3 <= M_2 by coordinate selection",
            "keep": keep,
            "restricted_unit_info": restr_info,
            "dim_of_source_<2>_3": rows["<2>_3"]["dim"],
            "dim_of_target_M2": rows["M_2"]["dim"],
            "monotone_would_require": "dim(<2>_3) <= dim(M_2)",
            "violated": rows["<2>_3"]["dim"] > rows["M_2"]["dim"],
        },
        "separation_Delta4_vs_M2": {
            "111_dim": [rows["Delta_4"]["dim"], rows["M_2"]["dim"]],
            "separates": rows["Delta_4"]["dim"] != rows["M_2"]["dim"],
            "note": "Landsberg survey (Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11) Section 7.4: dim(A^111_T) >= m is necessary for minimal border rank; Delta_4 has d = 4 and attains 4, M_2 attains 1 < 4.",
        },
    }


def invariant_k3_report() -> Dict[str, Any]:
    """Exact 2x2x2 invariant-theory facts and the complete k=3, dims-2
    spectral frontier."""
    ghz = T_from_int({(0, 0, 0): 1, (1, 1, 1): 1}, (2, 2, 2))
    w = w3_tensor()
    # D_2 = |000> + sqrt(2)|111>; store Det via the rational tensor |000> + 2|111>
    d2_scaled = T_from_int({(0, 0, 0): 1, (1, 1, 1): 2}, (2, 2, 2))
    vals = {
        "GHZ_3": str(hyperdet(ghz[0])),
        "W_3": str(hyperdet(w[0])),
        "|000>+2|111>": str(hyperdet(d2_scaled[0])),
    }
    # D_2 itself: Det = (1*sqrt(2))^2 = 2 exactly (recorded by the scaling law)
    d2_det = Fraction(2)
    # W_3 tensor rank exactly 3: <= 3 by support, >= 3 because rank 2 would be
    # GL-equivalent to <2>_3 (concise + 2 product terms) yet Det(W)=0 != 1=Det(<2>_3)
    rank_w = {
        "upper": 3,
        "lower": 3,
        "argument": "rank(W_3) <= 3 (three support terms). If rank(W_3) = 2 then conciseness forces GL-equivalence to <2>_3, but Det(W_3) = 0 != 1 = Det(<2>_3), contradiction.",
    }
    # exact class-K separation of D_2 and W_3: F_theta(D_2) = 2 > (27/4)^(1/3) = F_theta(W_3)
    sep = power_cmp(Fraction(2), Fraction(1), Fraction(27, 4), Fraction(1, 3))
    # complete frontier table at k=3, dims 2 (given cited orbit classification)
    frontier = [
        {"class": "zero", "representative": "0", "interval": ["0", "0"], "pinned": True},
        {"class": "product", "representative": "<1>_3", "interval": ["1", "1"], "pinned": True},
        {"class": "biseparable (rank 2)", "representative": "<2,1,1>", "interval": ["1", "2"], "pinned": False},
        {
            "class": "W class (rank 3, Det=0)",
            "representative": "W_3",
            "interval": [
                "3*2^(-2/3) (cited Strassen 1991 Thm 6.7 via VZ26)",
                "2 (committed R~(W_3)=2; own R(W_3)=3)",
            ],
            "pinned": False,
        },
        {"class": "GHZ class (Det != 0)", "representative": "GHZ_3 = <2>_3", "interval": ["2", "2"], "pinned": True},
    ]
    # D_2 ~ <2>_3 over GL: explicit rational filter diag(1, 2^(1/6)) is not
    # rational, so record the exact integer-filter statement on the standard
    # GHZ representative and the exact Det scaling ratio instead.
    d2_equiv = {
        "statement": "D_2 = (diag(1, 2^(1/6)))^(x3) GHZ_3 over Q(2^(1/6)); hence D_2 is GL-equivalent to <2>_3 and phi(D_2) = 2 for every spectral point.",
        "check": "Det(D_2) = 2 and Det(<2>_3) = 1; the GL law Det((A x B x C)T) = (det A det B det C)^2 Det(T) gives (2^(1/6))^6 = 2.",
    }
    return {
        "hyperdeterminant_values": vals,
        "Det_D2_exact": str(d2_det),
        "Det_GHZ": str(hyperdet(ghz[0])),
        "Det_W": str(hyperdet(w[0])),
        "Det_gl_law": hyperdet_gl_law_witness(),
        "rank_W3": rank_w,
        "separation_D2_vs_W3": {
            "values": "F_theta(D_2) = 2, F_theta(W_3) = (27/4)^(1/3)",
            "comparison": sep,
            "separated": sep["sign"] == 1,
        },
        "frontier_k3_dims2": frontier,
        "frontier_note": "complete given the cited orbit classification (Dur-Vidal-Cirac arXiv:quant-ph/0005115v2 PRA 62 062314; Acin et al. quant-ph/0003050v3) and the cited 3*2^(-2/3) lower endpoint (Strassen 1991 Theorem 6.7 via VZ26)",
        "D2_gl_equivalence": d2_equiv,
    }


def orbit_regularization_report() -> Dict[str, Any]:
    """Orbit-closure degeneration to rank one, Fekete regularisation fixed
    points, and the support-size / min-flattening axiom refutations."""
    out: Dict[str, Any] = {}

    # (a) explicit diagonal-filter degeneration of T_trivial to a rank-one tensor
    cat = catalogue()
    t = cat["T_trivial"]
    weights = [a + b + 2 * (a ^ b) for (a, b, c, d) in sorted(t[0].keys())]
    supports = sorted(t[0].keys())
    # verify that the leading term (0,0,0,0) is the unique minimiser
    leading = min(range(len(supports)), key=lambda i: (weights[i], supports[i]))
    eps = Fraction(1, 2)
    coeffs = []
    for i, key in enumerate(supports):
        coeffs.append((list(key), weights[i], str(eps ** weights[i])))
    unique_leading = (
        supports[leading] == (0, 0, 0, 0)
        and sum(1 for w in weights if w == min(weights)) == 1
    )
    filters = []
    for leg in range(4):
        M = [[Fraction(0)] * 4 for _ in range(4)]
        for x in range(4):
            M[x][x] = eps ** x
        filters.append(M)
    deg = apply_local(t, filters)
    out["orbit_degeneration"] = {
        "tensor": "T_trivial",
        "weight_function": "w(x) = x on F_2^2 labelled 0..3; term weight = w(a)+w(b)+2 w(a xor b)",
        "unique_leading_term": list(supports[leading]),
        "unique_leading": unique_leading,
        "filter_eps": str(eps),
        "filtered_weights": coeffs,
        "filtered_support_size": support_size(deg),
        "argument": "For any nonzero concise tensor T and any monomial order on its support, a one-parameter diagonal filter eps^{w_i(x_i)} exists with a unique leading term; scaling by the leading coefficient shows the GL orbit closure contains a rank-one tensor. Any orbit-min of an invariant that is minimal at rank one (commutator span, slice-algebra dimension, support size) is therefore trivial.",
    }

    # (b) Fekete regularisation fixed points
    fekete = []
    # exact rank multiplicativity on 3-party products
    mult_ok = True
    for a, b in (("Delta_4", "M_2"), ("M_2", "W_3"), ("<2>_3", "U_3"), ("U_3", "U_3")):
        tk = t_kron(cat[a], cat[b])
        pa, pb, pk = cut_profile(cat[a]), cut_profile(cat[b]), cut_profile(tk)
        if pk != [x * y for x, y in zip(pa, pb)]:
            mult_ok = False
    fekete.append(
        {
            "functional": "max-flattening rank max_b R_b",
            "multiplicative": False,
            "witness": "tensor profiles (2,2,3) and (3,2,2): max of Kronecker product (6,4,6) = 6 != 9 = 3*3",
            "regularization": "Fekete limit sup_n (max_b R_b(T^{x n}))^{1/n} = max_b R_b(T) (ranks are exactly multiplicative)",
            "still_not_spectral": True,
        }
    )
    fekete.append(
        {
            "functional": "min-flattening rank min_b R_b",
            "multiplicative": False,
            "witness": "tensor profiles (2,3,3) and (3,2,3): min of Kronecker product (6,6,9) = 6 != 4 = 2*2",
            "regularization": "Fekete limit = itself",
            "still_not_spectral": True,
        }
    )
    fekete.append(
        {
            "functional": "support size",
            "multiplicative": True,
            "additive": True,
            "monotone": False,
            "witness": "supp((A x A x A)<2>_3) = 8 > 2 = supp(<2>_3) with A = [[1,1],[0,1]] invertible",
            "regularization": "Fekete limit = itself (supp(T^{x n}) = supp(T)^n)",
            "still_not_spectral": True,
        }
    )
    fekete.append(
        {
            "functional": "M^theta (rank product, mixed theta)",
            "multiplicative": True,
            "additive": False,
            "monotone": True,
            "witness": "Holder: M^theta(<2>_4 (+) T_trivial) = sqrt(108) > 10 = M^theta(<2>_4) + M^theta(T_trivial)",
            "regularization": "Fekete limit = itself (already multiplicative)",
            "still_not_spectral": True,
        }
    )
    out["fekete_regularization"] = {
        "entries": fekete,
        "rank_multiplicativity_checks_all_pass": mult_ok,
    }

    # (c) explicit min-flattening and max-flattening multiplicativity witnesses
    max_pair = (profile_tensor_223(), profile_tensor_322())
    kmax = t_kron(max_pair[0], max_pair[1])
    pmax = [cut_profile(x) for x in max_pair] + [cut_profile(kmax)]
    min_pair = (profile_tensor_233(), profile_tensor_323())
    kmin = t_kron(min_pair[0], min_pair[1])
    pmin = [cut_profile(x) for x in min_pair] + [cut_profile(kmin)]
    out["misaligned_profiles"] = {
        "max_flattening_witness": {
            "factor_profiles": [pmax[0], pmax[1]],
            "kron_profile": pmax[2],
            "max_values": [max(pmax[2]), max(pmax[0]) * max(pmax[1])],
            "max_flattening_multiplicative": max(pmax[2]) == max(pmax[0]) * max(pmax[1]),
        },
        "min_flattening_witness": {
            "factor_profiles": [pmin[0], pmin[1]],
            "kron_profile": pmin[2],
            "min_values": [min(pmin[2]), min(pmin[0]) * min(pmin[1])],
            "min_flattening_multiplicative": min(pmin[2]) == min(pmin[0]) * min(pmin[1]),
        },
    }

    # (d) support-size monotonicity counterexample
    A = [[1, 1], [0, 1]]
    base = cat["<2>_3"]
    tf = apply_local(base, [A, A, A])
    out["support_monotonicity_counterexample"] = {
        "source": "<2>_3",
        "support_before": support_size(base),
        "filter": "A = [[1,1],[0,1]] on all three legs",
        "det_A": str(det_exact(A)),
        "support_after": support_size(tf),
        "violates_monotonicity": support_size(tf) > support_size(base),
    }

    # (e) rank multiplicativity exact checks recorded above
    return out


def motivating_filter_entropy_report() -> Dict[str, Any]:
    """Exact witness that the filtered spectral region is nontrivial while
    flat tensors maximise every marginal entropy at the identity filter."""
    cat = catalogue()
    t = cat["T_trivial"]
    rho_before = reduced_density_diagonal(t, 1)
    D = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 2, 0], [0, 0, 0, 1]]
    I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    tf = apply_local(t, [I4, D, I4, I4])
    rho_after = reduced_density_diagonal(tf, 1)
    cmp = entropy_cmp(rho_after["diagonal"], rho_before["diagonal"])
    # exact power certificate: H(4/7,1/7,1/7,1/7) < 2 iff 7^7 < 2^22
    return {
        "tensor": "T_trivial",
        "filter": "diag(1,1,2,1) on party 1 (bit index 1)",
        "rho_1_before_diagonal": [str(x) for x in rho_before["diagonal"]],
        "rho_1_after_diagonal": [str(x) for x in rho_after["diagonal"]],
        "before_is_flat_maximal": rho_before["diagonal"] == [Fraction(1, 4)] * 4,
        "entropy_comparison": cmp,
        "entropy_strictly_decreased": cmp["sign"] == -1,
        "integer_certificate": {
            "claim": "H(4/7,1/7,1/7,1/7) < 2 = H(I_4/4)",
            "equivalent": "7^7 < 2^22",
            "lhs": 7 ** 7,
            "rhs": 2 ** 22,
            "holds": 7 ** 7 < 2 ** 22,
        },
        "consequence": "For an all-cuts-flat tensor the identity filter attains the maximum marginal entropy log_2 R_b on every cut, so every lower quantum functional equals the rank product prod_b R_b^{theta_b} exactly (flat evaluation).",
    }


def separation_report() -> Dict[str, Any]:
    """Exact interval/separation ledger for the declared catalogue using the
    interval theorem (VZ26: {phi(T) : phi spectral} = [Q~(T), R~(T)]) and the
    declared/own interval data."""
    cat = catalogue()
    profiles = {name: cut_profile(cat[name]) for name in cat}
    declared_pairs = [
        {
            "pair": ["T_trivial", "T_pauli"],
            "profiles_equal": profiles["T_trivial"] == profiles["T_pauli"],
            "class_K_separates": profiles["T_trivial"] != profiles["T_pauli"],
            "endpoint_brackets_own": [["2 <= Q~ <= 4", "4 <= R~ <= 16"], ["2 <= Q~ <= 4", "4 <= R~ <= 16"]],
            "intervals_committed": ["[(729/16)^(1/3), 16]", "[(729/16)^(1/3), 16]"],
            "separation_status": "open: class-K blind; intervals coincide; needs an exotic spectral point or a Q~ difference",
        },
        {
            "pair": ["OA_plus", "OA_minus"],
            "profiles_equal": profiles["OA_plus"] == profiles["OA_minus"],
            "class_K_separates": profiles["OA_plus"] != profiles["OA_minus"],
            "endpoint_brackets_own": [["3 <= Q~ <= 4", "4 <= R~ <= 16"], ["3 <= Q~ <= 4", "4 <= R~ <= 16"]],
            "intervals_committed": ["[3, 16]", "[3, 16]"],
            "separation_status": "open: class-K blind; intervals coincide",
        },
        {
            "pair": ["M_2", "Delta_4"],
            "profiles_equal": profiles["M_2"] == profiles["Delta_4"],
            "class_K_separates": profiles["M_2"] != profiles["Delta_4"],
            "endpoint_brackets_own": [["2 <= Q~ <= 4", "4 <= R~ <= 7"], ["4 <= Q~ = R~ <= 4"]],
            "intervals_committed": ["[4, 2^omega]", "[4, 4]"],
            "separation_status": "equivalent to omega > 2: Delta_4 is pinned at 4 and [4, 2^omega] != {4} iff omega > 2",
        },
        {
            "pair": ["K_4", "Delta_4"],
            "profiles_equal": profiles["K_4"] == profiles["Delta_4"],
            "class_K_separates": profiles["K_4"] != profiles["Delta_4"],
            "endpoint_brackets_own": [["2 <= Q~ <= 4", "4 <= R~ <= 16"], ["4 <= Q~ = R~ <= 4"]],
            "intervals_committed": ["[4, 16]", "[4, 4]"],
            "separation_status": "separated by class K (profile differs)",
        },
    ]
    return {
        "declared_pairs": declared_pairs,
        "interval_criterion": "By VZ26 the set of values {phi(T) : phi spectral} is exactly [Q~(T), R~(T)]. Hence I_T != I_S (as sets, with exact endpoints) implies some spectral point separates T and S; I_T = I_S = {c} implies none does; equal nondegenerate intervals leave separation open. Own endpoint brackets cannot be substituted for exact endpoints.",
        "own_profile_groups": {
            "T_trivial/T_pauli": profiles["T_trivial"],
            "OA_plus/OA_minus": profiles["OA_plus"],
            "M_2/Delta_4": profiles["M_2"],
            "K_4": profiles["K_4"],
        },
    }
