"""Exact core for Round-18 lane ``round18_geometry_monotones``.

Owned lane paths only.  All arithmetic is exact: Python ``int`` and
:class:`fractions.Fraction`.  No floating point, randomness, wall clock,
third-party numerical library or sibling-lane import occurs in this module,
``sections.py``, ``run_all.py``, ``data/results.json`` or ``manifest.json``.

Conventions
-----------
* A ``k``-tensor is a pair ``(dims, supp)`` where ``dims`` is a tuple of
  positive ints and ``supp`` maps index tuples of length ``k`` to nonzero
  integer amplitudes.  Global nonzero scaling never changes any invariant
  defined here.
* A **slicing scheme** is a triple ``(row, col, fixed)`` partitioning the leg
  set ``[k]``: legs ``row``/``col`` become the row/column indices of the
  slice matrices and the legs in ``fixed`` label the slices.  For a 4-party
  tensor the primary scheme is ``row=0, col=1, fixed=(2,3)``.
* For a scheme with equal row and column dimensions ``d`` the **slice span**
  ``L(T)`` is the span of the nonzero slice matrices in ``Mat_d(Q)`` and the
  **slice algebra** ``A(T)`` is the (non-unital) associative subalgebra of
  ``Mat_d(Q)`` spanned by all finite products of slices.  ``dim L(T)`` equals
  the flattening rank across the bipartition ``{row, col} | fixed``, a
  cut-rank/gauge spectral point value.
* All linear algebra is exact over ``Q`` by fraction arithmetic
  (``rref``/``rank``/``nullspace``); characteristic polynomials are computed
  by the Faddeev-LeVerrier recursion over ``Q``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction
Matrix = List[List[F]]
Tensor = Tuple[Tuple[int, ...], Dict[Tuple[int, ...], int]]

CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


# ---------------------------------------------------------------------------
# exact rational matrix algebra
# ---------------------------------------------------------------------------


def zeros(d: int, e: Optional[int] = None) -> Matrix:
    e = d if e is None else e
    return [[F(0)] * e for _ in range(d)]


def eye(d: int) -> Matrix:
    return [[F(1) if i == j else F(0) for j in range(d)] for i in range(d)]


def mat_copy(A: Sequence[Sequence[F]]) -> Matrix:
    return [[F(x) for x in row] for row in A]


def mat_mul(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[F(0)] * n for _ in range(m)]
    for i in range(m):
        Ai = A[i]
        Ci = C[i]
        for t in range(k):
            a = Ai[t]
            if a:
                Bt = B[t]
                for j in range(n):
                    b = Bt[j]
                    if b:
                        Ci[j] += a * b
    return C


def mat_sub(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> Matrix:
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_scale(A: Sequence[Sequence[F]], c: F) -> Matrix:
    return [[c * x for x in row] for row in A]


def mat_is_zero(A: Sequence[Sequence[F]]) -> bool:
    return all(x == 0 for row in A for x in row)


def flat(M: Sequence[Sequence[F]]) -> List[F]:
    return [F(M[i][j]) for i in range(len(M)) for j in range(len(M[0]))]


def unflat(v: Sequence[F], d: int) -> Matrix:
    return [[F(v[i * d + j]) for j in range(d)] for i in range(d)]


def rref(rows: Sequence[Sequence[F]], ncols: int):
    """Reduced row echelon form over Q.  Returns ``(red_rows, pivots)``."""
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


def rank(rows: Sequence[Sequence[F]], ncols: int) -> int:
    if not rows:
        return 0
    red, _ = rref(rows, ncols)
    return len(red)


def reduce_vec(red: Sequence[Sequence[F]], piv: Sequence[int], v: Sequence[F]) -> List[F]:
    w = [F(x) for x in v]
    for row, p in zip(red, piv):
        f = w[p]
        if f:
            w = [w[j] - f * row[j] for j in range(len(w))]
    return w


def rref_add(basis: Sequence[Sequence[F]], pivs: Sequence[int], v: Sequence[F],
             ncols: int):
    """Incrementally add ``v`` to an RREF basis.  Returns (basis, pivs, added)."""
    w = reduce_vec(basis, pivs, v)
    c = None
    for j in range(ncols):
        if w[j] != 0:
            c = j
            break
    if c is None:
        return [list(r) for r in basis], list(pivs), False
    pv = w[c]
    w = [x / pv for x in w]
    new_basis: List[List[F]] = []
    new_pivs: List[int] = []
    inserted = False
    for row, p in zip(basis, pivs):
        r = list(row)
        if p < c and r[c] != 0:
            f = r[c]
            r = [r[t] - f * w[t] for t in range(ncols)]
        if not inserted and c < p:
            new_basis.append(w)
            new_pivs.append(c)
            inserted = True
        new_basis.append(r)
        new_pivs.append(p)
    if not inserted:
        new_basis.append(w)
        new_pivs.append(c)
    return new_basis, new_pivs, True


def nullspace(rows: Sequence[Sequence[F]], ncols: int) -> List[List[F]]:
    """Basis of the nullspace of the row system ``rows`` (as row vectors)."""
    if not rows:
        return [[F(1) if t == i else F(0) for t in range(ncols)] for i in range(ncols)]
    red, piv = rref(rows, ncols)
    pset = set(piv)
    free = [c for c in range(ncols) if c not in pset]
    basis = []
    for f in free:
        v = [F(0)] * ncols
        v[f] = F(1)
        for row, p in zip(red, piv):
            v[p] = -row[f]
        basis.append(v)
    return basis


def charpoly(A: Sequence[Sequence[F]]) -> List[F]:
    """Characteristic polynomial det(x I - A) by Faddeev-LeVerrier over Q.

    Returns ``[c_0, ..., c_n]`` with ``c_0 = 1`` and
    ``det(x I - A) = sum_k c_k x^{n-k}``.
    """
    n = len(A)
    M = mat_copy(A)
    c = [F(1)] + [F(0)] * n
    B = eye(n)
    for k in range(1, n + 1):
        AB = mat_mul(M, B)
        tr = F(0)
        for i in range(n):
            tr += AB[i][i]
        ck = -tr / k
        c[k] = ck
        B = [[AB[i][j] + (ck if i == j else F(0)) for j in range(n)] for i in range(n)]
    return c


# ---------------------------------------------------------------------------
# tensors
# ---------------------------------------------------------------------------


def _g2add(a: int, b: int) -> int:
    return (((a >> 1) ^ (b >> 1)) << 1) | ((a & 1) ^ (b & 1))


def _bits(a: int) -> Tuple[int, int]:
    return ((a >> 1) & 1, a & 1)


def tensor_T_trivial() -> Tensor:
    return ((4, 4, 4, 4), {(a, b, _g2add(a, b), _g2add(a, b)): 1
                           for a in range(4) for b in range(4)})


def tensor_T_pauli() -> Tensor:
    s = {}
    for a in range(4):
        for b in range(4):
            a1, _a2 = _bits(a)
            _b1, b2 = _bits(b)
            s[(a, b, _g2add(a, b), _g2add(a, b))] = -1 if (a1 * b2) % 2 else 1
    return ((4, 4, 4, 4), s)


def tensor_T_alt() -> Tensor:
    s = {}
    for a in range(4):
        for b in range(4):
            a1, a2 = _bits(a)
            b1, b2 = _bits(b)
            s[(a, b, _g2add(a, b), _g2add(a, b))] = -1 if (a1 * b2 + a2 * b1) % 2 else 1
    return ((4, 4, 4, 4), s)


def tensor_K4() -> Tensor:
    """CVZ graph tensor T_2(C_4): K_4 = sum |(i,j),(j,k),(k,l),(l,i)>."""
    s = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = 1
    return ((4, 4, 4, 4), s)


def _gf4_mul(x: int, y: int) -> int:
    """GF(4) multiplication with encoding lowbit + highbit*omega, omega^2=omega+1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def tensor_OA(minus: bool = False) -> Tensor:
    """Irredundant OA(16,4,4,2) over GF(4): rows (i, j, i+j, i+omega j).

    ``OA_plus`` has all phases +1; ``OA_minus`` has phase -1 at (i,j)=(0,0).
    """
    s = {}
    for i in range(4):
        for j in range(4):
            s[(i, j, i ^ j, _gf4_mul(i, 2) ^ j)] = -1 if (minus and i == 0 and j == 0) else 1
    return ((4, 4, 4, 4), s)


def tensor_MM2() -> Tensor:
    """3-party matrix multiplication tensor of M_2 in the matrix-unit basis."""
    s = {}
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                s[(2 * i + j, 2 * j + l, 2 * i + l)] = 1
    return ((4, 4, 4), s)


def tensor_unit(r: int, k: int, d: int) -> Tensor:
    """Unit tensor <r>_k embedded in local dimension d per leg."""
    return (tuple([d] * k), {tuple([j] * k): 1 for j in range(r)})


def tensor_Tx() -> Tensor:
    """Non-semisimple witness T_x = |000> + |011> (proved nonsemisimple here)."""
    return ((2, 2, 2), {(0, 0, 0): 1, (0, 1, 1): 1})


def tensor_mult_witnesses() -> Tuple[Tensor, Tensor]:
    """Exact multiplicativity counterexample pair for dim A and dim Z.

    A0 = |010> has A(A0) = span{E_01} (dim 1); B0 = |010> + |100> has
    A(B0) = span{sigma_x, I} = C^2 (dim 2); A(A0 x B0) has dim 1.
    """
    A0 = ((2, 2, 2), {(0, 1, 0): 1})
    B0 = ((2, 2, 2), {(0, 1, 0): 1, (1, 0, 0): 1})
    return A0, B0


def tensor_monotone_witness() -> Tuple[Tensor, Tensor, List[Matrix]]:
    """Exact restriction-monotonicity counterexample for dim A and dim Z.

    T = |001> + |010> + |011> + |100> has dim A = 3; with the exact local map
    (I, [[1,1],[0,1]], I) one gets S = (I, shear, I) T with dim A = 4.
    """
    T = ((2, 2, 2), {(0, 0, 1): 1, (0, 1, 0): 1, (0, 1, 1): 1, (1, 0, 0): 1})
    maps = [mat_copy(eye(2)), [[F(1), F(1)], [F(0), F(1)]], mat_copy(eye(2))]
    S = ((2, 2, 2), {(0, 0, 0): 1, (0, 0, 1): 2, (0, 1, 0): 1, (0, 1, 1): 1, (1, 0, 0): 1})
    return T, S, maps


def kron(T: Tensor, S: Tensor) -> Tensor:
    dimsT, suppT = T
    dimsS, suppS = S
    dims = tuple(dimsT[i] * dimsS[i] for i in range(len(dimsT)))
    out: Dict[Tuple[int, ...], int] = {}
    for i, a in suppT.items():
        for j, b in suppS.items():
            k = tuple(i[t] * dimsS[t] + j[t] for t in range(len(dimsT)))
            out[k] = out.get(k, 0) + a * b
    return (dims, {k: v for k, v in out.items() if v != 0})


def direct_sum(T: Tensor, S: Tensor) -> Tensor:
    dimsT, suppT = T
    dimsS, suppS = S
    dims = tuple(dimsT[i] + dimsS[i] for i in range(len(dimsT)))
    out: Dict[Tuple[int, ...], int] = {}
    for k, v in suppT.items():
        out[k] = out.get(k, 0) + v
    for k, v in suppS.items():
        k2 = tuple(k[i] + dimsT[i] for i in range(len(k)))
        out[k2] = out.get(k2, 0) + v
    return (dims, {k: v for k, v in out.items() if v != 0})


# ---------------------------------------------------------------------------
# slicing
# ---------------------------------------------------------------------------


def slice_matrices(T: Tensor, row: int, col: int, fixed: Sequence[int]) -> Tuple[List[Matrix], int, int]:
    """Return the nonzero slice matrices ``Mat_{d_row x d_col}(Q)``."""
    dims, supp = T
    d = dims[row]
    e = dims[col]
    mats: Dict[Tuple[int, ...], Matrix] = {}
    for idx, amp in supp.items():
        if amp == 0:
            continue
        key = tuple(idx[f] for f in fixed)
        M = mats.get(key)
        if M is None:
            M = zeros(d, e)
            mats[key] = M
        M[idx[row]][idx[col]] += F(amp)
    gens = [M for M in mats.values() if not mat_is_zero(M)]
    return gens, d, e


def primary_slices(T: Tensor) -> Tuple[List[Matrix], int]:
    """Slices for the primary scheme (4-party: 0,1|2,3; 3-party: 0,1|2)."""
    k = len(T[0])
    if k == 4:
        gens, d, _e = slice_matrices(T, 0, 1, (2, 3))
    elif k == 3:
        gens, d, _e = slice_matrices(T, 0, 1, (2,))
    else:
        raise ValueError("unsupported arity")
    return gens, d


def gl_act(T: Tensor, maps: Sequence[Matrix]) -> Tensor:
    """Apply local linear maps ``maps[i]`` (out_dim x in_dim) to leg i."""
    dims, supp = T
    outd = tuple(len(m) for m in maps)
    out: Dict[Tuple[int, ...], int] = {}
    for oidx in product(*[range(d) for d in outd]):
        tot = F(0)
        for iidx, amp in supp.items():
            c = F(amp)
            for i in range(len(dims)):
                c *= maps[i][oidx[i]][iidx[i]]
                if c == 0:
                    break
            tot += c
        if tot != 0:
            assert tot.denominator == 1
            out[oidx] = int(tot)
    return (outd, out)


def det_fraction(M: Sequence[Sequence[F]]) -> F:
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
        for i in range(c + 1, n):
            f = A[i][c] / A[c][c]
            if f:
                for j in range(c, n):
                    A[i][j] -= f * A[c][j]
    return det


# ---------------------------------------------------------------------------
# slice algebra invariants
# ---------------------------------------------------------------------------


class SliceAlgebra:
    """Exact invariants of the associative algebra generated by slices."""

    def __init__(self, gens: Sequence[Matrix], d: int):
        self.d = d
        self.gens = [mat_copy(g) for g in gens]
        basis_red: List[List[F]] = []
        pivs: List[int] = []
        queue = [flat(g) for g in self.gens]
        while queue:
            v = queue.pop(0)
            if all(x == 0 for x in v):
                continue
            basis_red, pivs, added = rref_add(basis_red, pivs, v, d * d)
            if not added:
                continue
            B = unflat(v, d)
            for g in self.gens:
                queue.append(flat(mat_mul(g, B)))
                queue.append(flat(mat_mul(B, g)))
        self.basis_red = basis_red
        self.pivs = pivs
        self.basis = [unflat(b, d) for b in basis_red]
        self.dim = len(self.basis)

    def span_dim(self) -> int:
        return rank([flat(g) for g in self.gens], self.d * self.d)

    def coords(self, v: Sequence[F]) -> List[F]:
        """Coordinates of ``v`` in the RREF basis ``self.basis`` (exact)."""
        w = reduce_vec(self.basis_red, self.pivs, v)
        assert all(x == 0 for x in w), "vector not in slice algebra"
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
        return self.dim - rank(eqs, self.dim)

    def commutator_dim(self) -> int:
        rows = []
        for a in self.basis:
            for b in self.basis:
                X = mat_mul(a, b)
                Y = mat_mul(b, a)
                rows.append([X[i][j] - Y[i][j] for i in range(self.d) for j in range(self.d)])
        return rank(rows, self.d * self.d)

    def left_mult_trace(self, z: Matrix) -> F:
        tr = F(0)
        for j, bj in enumerate(self.basis):
            P = mat_mul(z, bj)
            tr += self.coords(flat(P))[j]
        return tr

    def trace_form_rank(self) -> int:
        n = self.dim
        G = [[self.left_mult_trace(mat_mul(self.basis[i], self.basis[j])) for j in range(n)]
             for i in range(n)]
        return rank(G, n)

    def semisimple(self) -> bool:
        return self.dim > 0 and self.trace_form_rank() == self.dim

    def commutant_basis(self) -> List[Matrix]:
        d = self.d
        eqs = []
        for g in self.gens:
            for i in range(d):
                for j in range(d):
                    r = [F(0)] * (d * d)
                    for k in range(d):
                        r[i * d + k] += g[k][j]
                        r[k * d + j] -= g[i][k]
                    if any(x != 0 for x in r):
                        eqs.append(r)
        return [unflat(v, d) for v in nullspace(eqs, d * d)]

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
        return d * d - rank(eqs, d * d)

    def contains_identity(self) -> bool:
        w = reduce_vec(self.basis_red, self.pivs, flat(eye(self.d)))
        return all(x == 0 for x in w)

    def block_degrees(self) -> Optional[List[int]]:
        """Wedderburn block degrees for semisimple A = sum_i M_{n_i}."""
        if not self.semisimple():
            return None
        return block_degrees(self.dim, self.center_dim())

    def pi_degree(self) -> Optional[int]:
        bd = self.block_degrees()
        return max(bd) if bd else None

    def invariants(self) -> dict:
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


def block_degrees(dim: int, nblocks: int) -> Optional[List[int]]:
    """Sorted multiset of ``nblocks`` positive ints with sum of squares = dim."""
    out: List[List[int]] = []

    def rec_int(rem: int, left: int, maxv: int, acc: List[int]):
        if left == 0:
            if rem == 0:
                out.append(sorted(acc, reverse=True))
            return
        if rem <= 0:
            return
        hi = maxv
        while hi * hi * left < rem:
            hi += 1
        hi = min(rem, hi)
        while hi >= 1:
            if hi * hi <= rem:
                rec_int(rem - hi * hi, left - 1, hi, acc + [hi])
            hi -= 1

    rec_int(dim, nblocks, dim, [])
    return out[0] if out else None


def exact_word_spans(gens: Sequence[Matrix], d: int, max_m: int) -> List[int]:
    """Dimensions of spans of exact-length ``m``-fold products, m = 1..max_m."""
    dims = []
    cur = [mat_copy(g) for g in gens]
    for m in range(1, max_m + 1):
        if m > 1:
            cur = [mat_mul(a, b) for a in cur for b in gens]
        dims.append(rank([flat(M) for M in cur], d * d))
    return dims


def generation_degree(gens: Sequence[Matrix], d: int, max_m: int = 4) -> Optional[int]:
    """Least m with dim(span of exact-length m products) = dim A, or None."""
    A = SliceAlgebra(gens, d)
    spans = exact_word_spans(gens, d, max_m)
    for m, dm in enumerate(spans, start=1):
        if dm == A.dim:
            return m
    return None


# ---------------------------------------------------------------------------
# polynomial identities
# ---------------------------------------------------------------------------


def standard_polynomial(gs: Sequence[Matrix], d: int, k: int) -> Matrix:
    """Standard polynomial s_k(x_1,...,x_k) = sum_sigma sgn(sigma) prod x_sigma."""
    tot = zeros(d)
    for perm in permutations(range(k)):
        inv = sum(1 for i in range(k) for j in range(i + 1, k) if perm[i] > perm[j])
        sign = F(-1) if inv % 2 else F(1)
        M = eye(d)
        for idx in perm:
            M = mat_mul(M, gs[idx])
        for i in range(d):
            for j in range(d):
                tot[i][j] += sign * M[i][j]
    return tot


def standard_identity_holds(gens: Sequence[Matrix], d: int, k: int,
                            cap: int = 4096) -> dict:
    """Check s_k vanishes on every k-tuple of generators (bounded, cap declared)."""
    nz = 0
    tried = 0
    witness = None
    for tup in product(gens, repeat=k):
        if tried >= cap:
            break
        tried += 1
        if not mat_is_zero(standard_polynomial(list(tup), d, k)):
            nz += 1
            if witness is None:
                witness = [[[str(x) for x in row] for row in M] for M in tup]
    return {"checked": tried, "nonzero_tuples": nz, "identity_holds": nz == 0,
            "witness": witness, "cap": cap, "complete_scan": tried == len(gens) ** k}


def matrix_units(d: int) -> List[Matrix]:
    out = []
    for i in range(d):
        for j in range(d):
            M = zeros(d)
            M[i][j] = F(1)
            out.append(M)
    return out


def s4_nonzero_witness_M4(cap: int = 4096) -> dict:
    """Deterministic witness that s_4 is not an identity of M_4.

    Scans k-tuples of the 8 matrix units {E01,E12,E23,E30,E02,E13,E20,E31} in
    fixed lexicographic order until s_4 != 0 (bounded by ``cap`` tuples).
    """
    d = 4
    cands = matrix_units(4)
    chosen = [cands[0 * 4 + 1], cands[1 * 4 + 2], cands[2 * 4 + 3], cands[3 * 4 + 0],
              cands[0 * 4 + 2], cands[1 * 4 + 3], cands[2 * 4 + 0], cands[3 * 4 + 1]]
    names = ["E01", "E12", "E23", "E30", "E02", "E13", "E20", "E31"]
    tried = 0
    for idxs in product(range(len(chosen)), repeat=4):
        tried += 1
        if tried > cap:
            break
        S = standard_polynomial([chosen[i] for i in idxs], d, 4)
        if not mat_is_zero(S):
            return {"found": True, "tried": tried, "cap": cap,
                    "tuple_names": [names[i] for i in idxs],
                    "s4_nonzero": True,
                    "s4_diagonal": [str(S[i][i]) for i in range(d)],
                    "s4_is_diag": all(S[i][j] == 0 for i in range(d) for j in range(d) if i != j)}
    return {"found": False, "tried": tried, "cap": cap}


# ---------------------------------------------------------------------------
# bipartite cut data
# ---------------------------------------------------------------------------


def flatten_matrix(T: Tensor, mask: int) -> Tuple[Matrix, int, int]:
    dims, supp = T
    k = len(dims)
    P = [i for i in range(k) if (mask >> i) & 1]
    Q = [i for i in range(k) if not ((mask >> i) & 1)]
    dr = 1
    for i in P:
        dr *= dims[i]
    dc = 1
    for i in Q:
        dc *= dims[i]
    M = [[F(0)] * dc for _ in range(dr)]
    for idx, amp in supp.items():
        r = 0
        for i in P:
            r = r * dims[i] + idx[i]
        c = 0
        for i in Q:
            c = c * dims[i] + idx[i]
        M[r][c] += F(amp)
    return M, dr, dc


def cut_data(T: Tensor, mask: int) -> dict:
    M, dr, dc = flatten_matrix(T, mask)
    r = rank(M, dc)
    G = [[sum(M[i][t] * M[j][t] for t in range(dc)) for j in range(dr)] for i in range(dr)]
    tr = sum(G[i][i] for i in range(dr))
    G2 = mat_mul(G, G)
    flat_cut = all(r * G2[i][j] == tr * G[i][j] for i in range(dr) for j in range(dr))
    cp = charpoly(G)
    return {"mask": mask, "rank": r, "dim_rows": dr, "dim_cols": dc,
            "flat": flat_cut, "trace": int(tr),
            "charpoly": [str(c) for c in cp]}


def cut_profile_4(T: Tensor) -> List[dict]:
    return [cut_data(T, m) for m in CANONICAL_MASKS_4]


def pt_gram_rank_4(T: Tensor, leg: int = 0) -> int:
    """Rank of the partial transpose (in ``leg``) of the (01)|(23) Gram matrix."""
    dims, supp = T
    if dims != (4, 4, 4, 4):
        raise ValueError("only 4x4x4x4")
    M = [[F(0)] * 16 for _ in range(16)]
    for idx, amp in supp.items():
        M[idx[0] * 4 + idx[1]][idx[2] * 4 + idx[3]] += F(amp)
    G = [[sum(M[i][t] * M[j][t] for t in range(16)) for j in range(16)] for i in range(16)]
    if leg == 0:
        PT = [[G[c * 4 + (i % 4)][(i // 4) * 4 + d] for c in range(4) for d in range(4)]
              for i in range(16)]
    else:
        raise ValueError("only leg 0")
    return rank(PT, 16)


# ---------------------------------------------------------------------------
# local-GL stabilizer Lie algebra
# ---------------------------------------------------------------------------


def stabilizer_basis_4(T: Tensor) -> List[List[F]]:
    """Basis of {(A_0,...,A_3) : sum_i A_i . T = 0} in 64 coordinates."""
    dims, supp = T
    if dims != (4, 4, 4, 4):
        raise ValueError("4-party only")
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
                            amp = supp.get(tuple(idx2), 0)
                            if amp:
                                r[leg * 16 + idx[leg] * 4 + j] += F(amp)
                    if any(x != 0 for x in r):
                        eqs.append(r)
    return nullspace(eqs, 64)


def _stab_mats(v: Sequence[F]) -> List[Matrix]:
    return [unflat(v[leg * 16:(leg + 1) * 16], 4) for leg in range(4)]


def stabilizer_bracket(u: Sequence[F], v: Sequence[F]) -> List[F]:
    Mu = _stab_mats(u)
    Mv = _stab_mats(v)
    out: List[F] = []
    for leg in range(4):
        C = mat_mul(Mu[leg], Mv[leg])
        D = mat_mul(Mv[leg], Mu[leg])
        for i in range(4):
            for j in range(4):
                out.append(C[i][j] - D[i][j])
    return out


def stabilizer_invariants_4(T: Tensor) -> dict:
    B = stabilizer_basis_4(T)
    comms = [stabilizer_bracket(u, v) for u in B for v in B]
    return {"dim": len(B), "derived_dim": rank(comms, 64) if comms else 0}
