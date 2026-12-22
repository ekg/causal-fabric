"""Exact CA primitives and linear algebra for Round-11 lane B1 (conserved laws).

All arithmetic is exact integer, GF(2), or rational (``fractions.Fraction``); no
floating point is used.  Conventions follow ``ROUND11_BRIEF.md``:

* ECA truth table ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``;
* ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost, synchronous
  radius-one update with neighbours ``(i-1) mod N`` and ``(i+1) mod N``;
* open block: cells ``0..N-1`` with zero padding outside;
* word serialisation ``int_to_word`` writes cell 0 first.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import product
from math import gcd, lcm
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# ECA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """ECA local rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def step_ring(x: int, rule: int, n: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    if rule == 110:
        return (((~left) & (center | right)) | (left & (center ^ right))) & mask
    if rule == 54:
        return ((left | right) ^ center) & mask
    if rule == 184:
        return ((left & ~center) | (center & right)) & mask
    if rule == 90:
        return (left ^ right) & mask
    if rule == 102:
        return (center ^ right) & mask
    if rule == 170:
        return right & mask
    if rule == 0:
        return 0
    if rule == 255:
        return mask
    out = 0
    for i in range(n):
        lbit = (x >> ((i - 1) % n)) & 1
        cbit = (x >> i) & 1
        hbit = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, lbit, cbit, hbit):
            out |= 1 << i
    return out


def step_open(x: int, rule: int, n: int) -> int:
    """One exact update on open cells ``0..n-1`` with zero padding outside."""
    if n <= 0:
        raise ValueError("open block must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the declared block")
    out = 0
    for i in range(n):
        lbit = ((x >> (i - 1)) & 1) if i > 0 else 0
        cbit = (x >> i) & 1
        hbit = ((x >> (i + 1)) & 1) if i < n - 1 else 0
        if rule_bit(rule, lbit, cbit, hbit):
            out |= 1 << i
    return out


def word_to_int(word: str, n: int | None = None) -> int:
    """Encode a left-to-right bit string (cell 0 first; repeated if ``n``)."""
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    x = 0
    p = len(word)
    for i in range(n):
        ch = word[i % p]
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    """Serialise an ``n``-bit row with cell 0 first."""
    if n <= 0:
        raise ValueError("row must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def offsets_from_int(x: int) -> List[int]:
    """Sorted occupied cell indices of a bit integer."""
    out: List[int] = []
    while x:
        low = x & -x
        out.append(low.bit_length() - 1)
        x ^= low
    return out


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """Canonical SHA-256 of a fixed-width hex row series."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


# ---------------------------------------------------------------------------
# GF(2) linear algebra
# ---------------------------------------------------------------------------


def gf2_rref(rows: Sequence[Sequence[int]], m: int) -> Tuple[List[List[int]], List[int]]:
    """RREF over GF(2); returns (matrix, pivot_columns)."""
    A = [[int(a) & 1 for a in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        for i in range(len(A)):
            if i != r and A[i][c]:
                row_i = A[i]
                row_r = A[r]
                for j in range(c, m):
                    row_i[j] ^= row_r[j]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    return A, pivots


def gf2_nullspace(rows: Sequence[Sequence[int]], m: int) -> List[List[int]]:
    """Exact basis of {v in GF(2)^m : rows @ v = 0}."""
    A, pivots = gf2_rref(rows, m)
    pivot_set = set(pivots)
    free = [c for c in range(m) if c not in pivot_set]
    basis: List[List[int]] = []
    for fc in free:
        v = [0] * m
        v[fc] = 1
        for i, c in enumerate(pivots):
            v[c] = A[i][fc]
        basis.append(v)
    return basis


def gf2_rank(rows: Sequence[Sequence[int]], m: int) -> int:
    return len(gf2_rref(rows, m)[1])


def gf2_basis_int(vectors: Iterable[int]) -> Dict[int, int]:
    """Incremental highest-bit GF(2) basis of integer vectors."""
    basis: Dict[int, int] = {}
    for v in vectors:
        w = v
        while w:
            b = w.bit_length() - 1
            if b in basis:
                w ^= basis[b]
            else:
                basis[b] = w
                break
    return basis


def gf2_in_span(vector: Sequence[int], basis: Sequence[Sequence[int]], m: int) -> bool:
    """Whether ``vector`` lies in the GF(2) span of ``basis``."""
    target = [int(a) & 1 for a in vector]
    A, pivots = gf2_rref([list(v) for v in basis], m)
    rem = target[:]
    for i, c in enumerate(pivots):
        if rem[c]:
            for j in range(c, m):
                rem[j] ^= A[i][j]
    return not any(rem)


def linear_invariants_gf2(rule: int, n: int) -> Dict:
    """All GF(2)-linear functionals a.x conserved by the nonlinear/linear CA.

    A functional ``a.x = sum_i a_i x_i mod 2`` is conserved for every state x
    iff ``a`` is orthogonal to the GF(2) span of ``{F(x) + x : x in {0,1}^n}``.
    The state enumeration is exact and bounded by the declared small ``n``.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    diffs = [step_ring(x, rule, n) ^ x for x in range(1 << n)]
    basis = gf2_basis_int(diffs)
    rows = [[(v >> j) & 1 for j in range(n)] for v in basis.values()]
    kernel = gf2_nullspace(rows, n)
    return {
        "rule": rule,
        "n": n,
        "states_enumerated": 1 << n,
        "difference_span_rank": len(basis),
        "linear_invariant_nullity": len(kernel),
        "basis_bitstrings": [int_to_word(sum(bit << i for i, bit in enumerate(v)), n) for v in kernel],
        "basis_vectors": kernel,
    }


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------


def rref_nullspace_q(rows: Sequence[Sequence], m: int) -> Tuple[List[List[Fraction]], List[int]]:
    """Exact RREF nullspace over Q; deterministic pivot/free ordering."""
    A = [[x if isinstance(x, Fraction) else Fraction(x) for x in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        if pv != 1:
            A[r] = [a / pv for a in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                row_i = A[i]
                row_r = A[r]
                for j in range(c, m):
                    row_i[j] -= fac * row_r[j]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    pivot_set = set(pivots)
    free = [c for c in range(m) if c not in pivot_set]
    basis: List[List[Fraction]] = []
    for fc in free:
        v = [Fraction(0)] * m
        v[fc] = Fraction(1)
        for i, c in enumerate(pivots):
            v[c] = -A[i][fc]
        basis.append(v)
    return basis, pivots


def rref_q(rows: Sequence[Sequence], m: int) -> Tuple[List[List[Fraction]], List[int]]:
    """RREF over Q returning the reduced matrix and pivot columns."""
    A = [[x if isinstance(x, Fraction) else Fraction(x) for x in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        if pv != 1:
            A[r] = [a / pv for a in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                row_i = A[i]
                row_r = A[r]
                for j in range(c, m):
                    row_i[j] -= fac * row_r[j]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    return A, pivots


def primitive_integer_vector(vec: Sequence[Fraction]) -> List[int]:
    """Clear denominators and divide by the gcd, making the first nonzero positive."""
    den = 1
    for x in vec:
        den = lcm(den, x.denominator)
    ints = [int(x * den) for x in vec]
    g = 0
    for a in ints:
        g = gcd(g, abs(a))
    if g:
        ints = [a // g for a in ints]
    for a in ints:
        if a != 0:
            if a < 0:
                ints = [-b for b in ints]
            break
    return ints


def nullspace_mod_prime(rows: Sequence[Sequence[int]], m: int, p: int) -> List[List[int]]:
    """Nullspace over GF(p) for a prime p."""
    if p < 2:
        raise ValueError("modulus must be prime >= 2")
    A = [[int(x) % p for x in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        A[r] = [(a * inv) % p for a in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] % p:
                fac = A[i][c]
                A[i] = [(A[i][j] - fac * A[r][j]) % p for j in range(m)]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    pivot_set = set(pivots)
    free = [c for c in range(m) if c not in pivot_set]
    basis: List[List[int]] = []
    for fc in free:
        v = [0] * m
        v[fc] = 1
        for i, c in enumerate(pivots):
            v[c] = (-A[i][fc]) % p
        basis.append(v)
    return basis


# ---------------------------------------------------------------------------
# Local additive conserved charges over Q
# ---------------------------------------------------------------------------


def _bits_to_int(bits: Sequence[int]) -> int:
    val = 0
    for b in bits:
        val = (val << 1) | (int(b) & 1)
    return val


def trivial_density_basis(k: int) -> List[List[int]]:
    """Basis of trivial k-site densities: constants and total differences.

    A density ``phi`` is trivial if its ring sum is identically zero
    (``phi(w) = g(prefix) - g(suffix)`` for ``g`` on k-1 sites) or if it is the
    constant density (ring sum = const * N).  Both are conserved by every CA.
    """
    m = 1 << k
    vecs: List[List[int]] = [[1] * m]
    if k == 1:
        return vecs
    mask = (1 << (k - 1)) - 1
    for gi in range(1 << (k - 1)):
        v = [0] * m
        for w in range(m):
            prefix = w >> 1
            suffix = w & mask
            v[w] = (1 if prefix == gi else 0) - (1 if suffix == gi else 0)
        if any(v):
            vecs.append(v)
    return vecs


def vector_space_basis_q(vectors: Sequence[Sequence[int]]) -> Tuple[List[List[Fraction]], List[int]]:
    """RREF basis for the row space of integer/Fraction vectors (as RREF rows)."""
    if not vectors:
        return [], []
    A, pivots = rref_q(vectors, len(vectors[0]))
    rows = A[: len(pivots)]
    return rows, pivots


def local_additive_charge_coboundary(rule: int, k: int) -> Dict:
    """Exact Q-space of k-site additive conserved densities via coboundary test.

    Let ``Q_phi(x) = sum_i phi(x_i..x_{i+k-1})`` on a ring.  Then
    ``Q_phi(F(x)) - Q_phi(x) = sum_i H_phi(x_{i-1}..x_{i+k})`` where
    ``H_phi(w) = phi(F(w_0..w_2),...,F(w_{k-1}..w_{k+1})) - phi(w_1..w_k)``.
    ``H_phi`` telescopes to zero on every ring iff there is ``G`` on ``k+1``
    bits with ``H_phi(w) = G(w_1..w_{k+1}) - G(w_0..w_k)``.  Solving this
    exact linear system over Q gives a sufficient (and for all-rings
    conservation necessary) certificate for every ring size.
    """
    L = k + 2
    nphi = 1 << k
    ng = 1 << (k + 1)
    m = nphi + ng

    def phi_idx(bits: Sequence[int]) -> int:
        return _bits_to_int(bits)

    def g_idx(bits: Sequence[int]) -> int:
        return _bits_to_int(bits)

    rows: List[List[int]] = []
    for w in product((0, 1), repeat=L):
        y = [rule_bit(rule, w[j], w[j + 1], w[j + 2]) for j in range(k)]
        row = [0] * m
        row[phi_idx(y)] += 1
        row[phi_idx(w[1 : 1 + k])] -= 1
        row[nphi + g_idx(w[1 : 1 + k + 1])] -= 1
        row[nphi + g_idx(w[0 : k + 1])] += 1
        if any(row):
            rows.append(row)

    full_basis, pivots = rref_nullspace_q(rows, m)
    projected = [v[:nphi] for v in full_basis]
    phi_space_rows, phi_pivots = vector_space_basis_q(projected)
    phi_dim = len(phi_pivots)

    trivial_rows, trivial_pivots = vector_space_basis_q(trivial_density_basis(k))
    trivial_dim = len(trivial_pivots)

    # Quotient phi-space by the trivial subspace; return primitive representatives.
    basis_so_far = [list(row) for row in trivial_rows]
    nontrivial: List[List[int]] = []
    for row in phi_space_rows:
        cand = list(row)
        # reduce by RREF of basis_so_far
        rem = list(cand)
        if basis_so_far:
            A, piv = rref_q(basis_so_far, nphi)
            for i, c in enumerate(piv):
                if rem[c] != 0:
                    fac = rem[c]
                    for j in range(c, nphi):
                        rem[j] -= fac * A[i][j]
        if any(x != 0 for x in rem):
            unchanged = primitive_integer_vector(rem)
            nontrivial.append(unchanged)
            basis_so_far.append([Fraction(a) for a in unchanged])

    return {
        "rule": rule,
        "support_k": k,
        "equations": len(rows),
        "unknowns": m,
        "full_nullity": len(full_basis),
        "phi_space_dimension": phi_dim,
        "trivial_dimension": trivial_dim,
        "nontrivial_dimension": phi_dim - trivial_dim,
        "nontrivial_basis": nontrivial,
        "certificate": "coboundary_identity",
    }


def local_additive_charge_ring(rule: int, n: int, k: int) -> Dict:
    """Direct exhaustive ring-system check of k-site additive conserved densities.

    Builds the exact rational system ``Q_phi(F(x)) = Q_phi(x)`` for every
    ``x in {0,1}^n``; exact for the declared finite ring and used as an
    independent cross-check of the coboundary certificate.
    """
    m = 1 << k
    rows: List[List[int]] = []
    for x in range(1 << n):
        y = step_ring(x, rule, n)
        v = [0] * m
        for i in range(n):
            wx = 0
            wy = 0
            for j in range(k):
                wx = (wx << 1) | ((x >> ((i + j) % n)) & 1)
                wy = (wy << 1) | ((y >> ((i + j) % n)) & 1)
            v[wx] -= 1
            v[wy] += 1
        if any(v):
            rows.append(v)
    basis, pivots = rref_nullspace_q(rows, m)
    phi_dim = len(basis)
    _, trivial_pivots = vector_space_basis_q(trivial_density_basis(k))
    return {
        "rule": rule,
        "n": n,
        "support_k": k,
        "states_enumerated": 1 << n,
        "equations": len(rows),
        "phi_space_dimension": phi_dim,
        "trivial_dimension": len(trivial_pivots),
        "nontrivial_dimension": phi_dim - len(trivial_pivots),
        "basis": [primitive_integer_vector(v) for v in basis],
    }
