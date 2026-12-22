"""Exact ECA primitives and exact linear algebra for Round-12 lane B2.

Conventions (ROUND12_BRIEF.md, ROUND11_BRIEF.md):

* ECA rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost; synchronous
  radius-one update with neighbours ``(i-1) mod N`` and ``(i+1) mod N``.
  ``shift_s(w)[i] = w[(i - s) mod p]`` moves patterns right for ``s > 0``.
* Open blocks: cells ``0..N-1`` with zero padding outside.
* A k-site window ``(x_i, ..., x_{i+k-1})`` is encoded as an integer with
  ``x_i`` as the most significant bit, i.e. ``sum_j x_{i+j} * 2^(k-1-j)``.

All arithmetic is exact integer, GF(p), or rational (``fractions.Fraction``).
No floating point, random sampling, or wall-clock dependence is used.
"""

from __future__ import annotations

import hashlib
from collections import deque
from fractions import Fraction
from functools import lru_cache
from math import gcd, lcm
from typing import Dict, Iterable, List, Sequence, Tuple

from itertools import product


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
    """Sorted occupied cell indices of a non-negative bit integer."""
    out: List[int] = []
    while x:
        low = x & -x
        out.append(low.bit_length() - 1)
        x ^= low
    return out


def shift_right_int(x: int, s: int, n: int) -> int:
    """Cyclic right shift of an n-bit integer (pattern moves right for s>0)."""
    s %= n
    mask = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & mask


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """Canonical SHA-256 of a fixed-width hex row series."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


def minimal_spatial_period(word: str) -> int:
    """Minimal positive p with word periodic of period p."""
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


# ---------------------------------------------------------------------------
# Exact GF(2), GF(p) and rational linear algebra
# ---------------------------------------------------------------------------


def rref_q(rows: Sequence[Sequence], m: int) -> Tuple[List[List[Fraction]], List[int]]:
    """Exact RREF over Q; deterministic pivot/free ordering."""
    A = [[x if isinstance(x, Fraction) else Fraction(x) for x in row] for row in rows]
    if any(len(row) != m for row in A):
        raise ValueError("row length mismatch")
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


def rref_nullspace_q(rows: Sequence[Sequence], m: int) -> Tuple[List[List[Fraction]], List[int]]:
    """Exact basis of {v in Q^m : rows @ v = 0} and pivot columns."""
    A, pivots = rref_q(rows, m)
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


def vector_space_basis_q(vectors: Sequence[Sequence[int]]) -> Tuple[List[List[Fraction]], List[int]]:
    """RREF row basis for a sequence of integer/Fraction vectors."""
    if not vectors:
        return [], []
    A, pivots = rref_q(vectors, len(vectors[0]))
    return A[: len(pivots)], pivots


def primitive_integer_vector(vec: Sequence[Fraction]) -> List[int]:
    """Clear denominators and divide by gcd, making the first nonzero positive."""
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
    """Exact nullspace over GF(p) for a prime p."""
    if p < 2:
        raise ValueError("modulus must be prime >= 2")
    A = [[int(x) % p for x in row] for row in rows]
    for row in A:
        if len(row) != m:
            raise ValueError("row length mismatch")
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


def _row_basis_gfp(rows: Sequence[Sequence[int]], m: int, p: int) -> List[List[int]]:
    """Incremental row-space basis over GF(p) (pivot keyed, not RREF)."""
    basis: Dict[int, List[int]] = {}
    for row in rows:
        if len(row) != m:
            raise ValueError("row length mismatch")
        v = [int(x) % p for x in row]
        for c in sorted(basis):
            if v[c]:
                fac = v[c]
                b = basis[c]
                for j in range(c, m):
                    v[j] = (v[j] - fac * b[j]) % p
        c0 = None
        for j in range(m):
            if v[j]:
                c0 = j
                break
        if c0 is None:
            continue
        inv = pow(v[c0], p - 2, p)
        basis[c0] = [(a * inv) % p for a in v]
    return [basis[c] for c in sorted(basis)]


def rowspace_basis_gfp(rows: Sequence[Sequence[int]], m: int, p: int) -> Tuple[int, List[List[int]]]:
    """Return (rank, nullspace basis over GF(p))."""
    basis = _row_basis_gfp(rows, m, p)
    return len(basis), nullspace_mod_prime(basis, m, p)


def _row_basis_q(rows: Sequence[Sequence], m: int) -> List[List[Fraction]]:
    """Incremental row-space basis over Q (pivot keyed, not RREF)."""
    basis: Dict[int, List[Fraction]] = {}
    for row in rows:
        if len(row) != m:
            raise ValueError("row length mismatch")
        v = [x if isinstance(x, Fraction) else Fraction(x) for x in row]
        for c in sorted(basis):
            if v[c] != 0:
                fac = v[c]
                b = basis[c]
                for j in range(c, m):
                    v[j] -= fac * b[j]
        c0 = None
        for j in range(m):
            if v[j] != 0:
                c0 = j
                break
        if c0 is None:
            continue
        pv = v[c0]
        basis[c0] = [a / pv for a in v]
    return [basis[c] for c in sorted(basis)]


def rowspace_basis_q(rows: Sequence[Sequence], m: int) -> Tuple[int, List[List[Fraction]]]:
    """Return (rank, nullspace basis over Q)."""
    basis = _row_basis_q(rows, m)
    ns, _ = rref_nullspace_q(basis, m)
    return len(basis), ns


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
    if len(vector) != m or any(len(row) != m for row in basis):
        raise ValueError("vector length mismatch")
    int_basis = gf2_basis_int(
        sum((int(a) & 1) << j for j, a in enumerate(row)) for row in basis
    )
    w = sum((int(a) & 1) << j for j, a in enumerate(vector))
    while w:
        b = w.bit_length() - 1
        if b in int_basis:
            w ^= int_basis[b]
        else:
            return False
    return True


# ---------------------------------------------------------------------------
# Trivial local-density subspaces
# ---------------------------------------------------------------------------


def _bits_to_int(bits: Sequence[int]) -> int:
    val = 0
    for b in bits:
        val = (val << 1) | (int(b) & 1)
    return val


def _int_to_bits(k: int, index: int) -> Tuple[int, ...]:
    if index < 0 or index >= (1 << k):
        raise ValueError("window index out of range")
    return tuple((index >> (k - 1 - j)) & 1 for j in range(k))


def trivial_density_basis(k: int) -> List[List[int]]:
    """Basis of trivial k-site densities on a ring.

    A density is trivial if it is the constant density or a total difference
    ``g(prefix) - g(suffix)`` for some ``g`` on k-1 sites.  Its ring sum is
    then either ``const * N`` or identically zero.
    """
    if k < 1:
        raise ValueError("k must be >= 1")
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


def staggered_trivial_density_basis(k: int) -> List[List[int]]:
    """Basis of staggered-trivial k-site densities on an even ring.

    For ``Q_phi(x) = sum_i (-1)^i phi(x_i..x_{i+k-1})`` on an even ring, the
    constant density and densities ``g(prefix) + g(suffix)`` sum identically to
    zero.
    """
    if k < 1:
        raise ValueError("k must be >= 1")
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
            v[w] = (1 if prefix == gi else 0) + (1 if suffix == gi else 0)
        if any(v):
            vecs.append(v)
    return vecs


def _quotient_by_trivial(
    solution_basis: Sequence[Sequence[Fraction]], k: int, trivial_basis: Sequence[Sequence[int]]
) -> Dict:
    """Quotient a Q solution subspace by a declared trivial subspace."""
    m = 1 << k
    triv_rows, triv_piv = vector_space_basis_q(trivial_basis)
    trivial_dim = len(triv_piv)
    basis_so_far = [list(row) for row in triv_rows]
    nontrivial: List[List[int]] = []
    for row in solution_basis:
        rem = [Fraction(x) for x in row]
        if basis_so_far:
            A, piv = rref_q(basis_so_far, m)
            for i, c in enumerate(piv):
                if rem[c] != 0:
                    fac = rem[c]
                    for j in range(c, m):
                        rem[j] -= fac * A[i][j]
        if any(x != 0 for x in rem):
            prim = primitive_integer_vector(rem)
            nontrivial.append(prim)
            basis_so_far.append([Fraction(a) for a in prim])
    return {
        "trivial_dim": trivial_dim,
        "nontrivial_dim": len(nontrivial),
        "nontrivial_basis": nontrivial,
    }


# ---------------------------------------------------------------------------
# Translation-invariant local additive densities (coboundary / de Bruijn)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=64)
def cycle_constraint_rows(rule: int, k: int) -> Tuple[Tuple[int, ...], ...]:
    """De Bruijn transfer-graph cycle constraints on k-site densities.

    Nodes are (k+1)-bit windows; each (k+2)-bit word w is a directed edge
    ``prefix(w) -> suffix(w)``.  The local change of ``Q_phi`` is
    ``H_phi(w) = phi(F(w_0..w_2),...,F(w_{k-1}..w_{k+1})) - phi(w_1..w_k)``.
    ``H_phi`` telescopes on every ring iff it is a potential difference
    ``G(suffix) - G(prefix)``, equivalently iff its sum along every directed
    cycle vanishes.  We build a spanning tree of the de Bruijn graph and use
    each non-tree edge to produce one exact integer constraint on phi.
    """
    if k < 1:
        raise ValueError("support k must be >= 1")
    V = 1 << (k + 1)
    E = 1 << (k + 2)
    mask_v = V - 1
    edge_from = [0] * E
    edge_to = [0] * E
    adj: List[List[Tuple[int, int, int]]] = [[] for _ in range(V)]
    for w in range(E):
        u = w >> 1
        v = w & mask_v
        edge_from[w] = u
        edge_to[w] = v
        adj[u].append((v, w, 1))
        adj[v].append((u, w, -1))
    parent = [-1] * V
    parent_edge = [-1] * V
    parent_sign = [0] * V
    parent[0] = 0
    dq = deque([0])
    visited = 1
    tree_edges = set()
    while dq:
        u = dq.popleft()
        for v, w, sgn in adj[u]:
            if parent[v] == -1:
                parent[v] = u
                parent_edge[v] = w
                parent_sign[v] = sgn
                tree_edges.add(w)
                visited += 1
                dq.append(v)
    if visited != V:
        raise RuntimeError("de Bruijn graph is not connected")
    children: List[List[int]] = [[] for _ in range(V)]
    for v in range(1, V):
        children[parent[v]].append(v)
    nphi = 1 << k
    # G(node) as coefficient vector over phi, with G(root) = 0.
    G: List[List[int] | None] = [None] * V
    G[0] = [0] * nphi
    stack = [0]
    while stack:
        u = stack.pop()
        for v in children[u]:
            w = parent_edge[v]
            sgn = parent_sign[v]
            bits = [(w >> (k + 1 - j)) & 1 for j in range(k + 2)]
            y = [rule_bit(rule, bits[j], bits[j + 1], bits[j + 2]) for j in range(k)]
            yi = _bits_to_int(y)
            suffix = _bits_to_int(bits[1 : 1 + k])
            hrow = [0] * nphi
            hrow[yi] += 1
            hrow[suffix] -= 1
            gu = G[u]
            if gu is None:
                raise RuntimeError("tree order error")
            G[v] = [gu[j] + sgn * hrow[j] for j in range(nphi)]
            stack.append(v)
    rows: List[Tuple[int, ...]] = []
    for w in range(E):
        if w in tree_edges:
            continue
        u = edge_from[w]
        v = edge_to[w]
        bits = [(w >> (k + 1 - j)) & 1 for j in range(k + 2)]
        y = [rule_bit(rule, bits[j], bits[j + 1], bits[j + 2]) for j in range(k)]
        yi = _bits_to_int(y)
        suffix = _bits_to_int(bits[1 : 1 + k])
        gu = G[u]
        gv = G[v]
        if gu is None or gv is None:
            raise RuntimeError("missing path potential")
        row = [gu[j] - gv[j] for j in range(nphi)]
        row[yi] += 1
        row[suffix] -= 1
        if any(row):
            rows.append(tuple(row))
    return tuple(rows)


def de_bruijn_graph_stats(k: int) -> Dict:
    V = 1 << (k + 1)
    E = 1 << (k + 2)
    return {"support_k": k, "vertices": V, "edges": E, "cycle_space_dimension": E - V + 1}


def local_additive_cycle_q(rule: int, k: int) -> Dict:
    """Exact Q nontrivial k-site additive densities via de Bruijn cycles."""
    m = 1 << k
    rows = [list(r) for r in cycle_constraint_rows(rule, k)]
    basis, pivots = rref_nullspace_q(rows, m)
    phi_dim = len(basis)
    quotient = _quotient_by_trivial(basis, k, trivial_density_basis(k))
    if quotient["trivial_dim"] > phi_dim:
        raise RuntimeError("trivial subspace is not contained in solution space")
    return {
        "rule": rule,
        "support_k": k,
        "constraint_rows": len(rows),
        "variables": m,
        "rank": len(pivots),
        "phi_space_dim": phi_dim,
        "trivial_dim": quotient["trivial_dim"],
        "nontrivial_dim": quotient["nontrivial_dim"],
        "nontrivial_basis": quotient["nontrivial_basis"],
        "method": "de_bruijn_cycle_nullspace_Q",
    }


def local_additive_cycle_mod(rule: int, k: int, p: int) -> Dict:
    """Modular rank of the de Bruijn cycle constraints.

    If ``rank_mod == 2^k - trivial_dim`` then every rational conserved density
    is trivial: ``rank_mod <= rank_Q <= 2^k - trivial_dim`` forces equality.
    """
    m = 1 << k
    rows = [list(r) for r in cycle_constraint_rows(rule, k)]
    rank, null_basis = rowspace_basis_gfp(rows, m, p)
    _, triv_piv = vector_space_basis_q(trivial_density_basis(k))
    trivial_dim = len(triv_piv)
    max_rank = m - trivial_dim
    return {
        "rule": rule,
        "support_k": k,
        "prime": p,
        "variables": m,
        "rank_mod": rank,
        "nullity_mod": len(null_basis),
        "trivial_dim": trivial_dim,
        "max_rank_allowed_by_trivial_subspace": max_rank,
        "exact_nonexistence_certificate": rank == max_rank,
    }


def local_additive_coboundary_q(rule: int, k: int) -> Dict:
    """Direct coboundary linear system over Q (cross-check for the cycle solver)."""
    L = k + 2
    nphi = 1 << k
    ng = 1 << (k + 1)
    m = nphi + ng
    rows: List[List[int]] = []
    for w in product((0, 1), repeat=L):
        y = [rule_bit(rule, w[j], w[j + 1], w[j + 2]) for j in range(k)]
        row = [0] * m
        row[_bits_to_int(y)] += 1
        row[_bits_to_int(w[1 : 1 + k])] -= 1
        row[nphi + _bits_to_int(w[1 : 1 + k + 1])] -= 1
        row[nphi + _bits_to_int(w[0 : k + 1])] += 1
        if any(row):
            rows.append(row)
    full_basis, pivots = rref_nullspace_q(rows, m)
    projected = [v[:nphi] for v in full_basis]
    phi_rows, phi_piv = vector_space_basis_q(projected)
    quotient = _quotient_by_trivial(phi_rows, k, trivial_density_basis(k))
    return {
        "rule": rule,
        "support_k": k,
        "equations": len(rows),
        "unknowns": m,
        "full_nullity": len(full_basis),
        "phi_space_dim": len(phi_piv),
        "trivial_dim": quotient["trivial_dim"],
        "nontrivial_dim": quotient["nontrivial_dim"],
        "nontrivial_basis": quotient["nontrivial_basis"],
    }


def local_additive_ring_q(rule: int, n: int, k: int) -> Dict:
    """Direct exhaustive finite-ring system for k-site additive densities."""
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
    quotient = _quotient_by_trivial(basis, k, trivial_density_basis(k))
    return {
        "rule": rule,
        "ring_size": n,
        "support_k": k,
        "states_enumerated": 1 << n,
        "equations": len(rows),
        "rank": len(pivots),
        "phi_space_dim": len(basis),
        "trivial_dim": quotient["trivial_dim"],
        "nontrivial_dim": quotient["nontrivial_dim"],
        "nontrivial_basis": quotient["nontrivial_basis"],
    }


# ---------------------------------------------------------------------------
# Staggered (sublattice-alternating) local additive densities
# ---------------------------------------------------------------------------


def staggered_local_additive_coboundary_q(rule: int, k: int) -> Dict:
    """Exact Q staggered densities Q=sum_i (-1)^i phi(x_i..x_{i+k-1}).

    On an even ring the change telescopes iff
    ``H_phi(w) = G(suffix) + G(prefix)`` for some (k+1)-site G.  On an odd ring
    the alternating sign is not periodic, so even rings are the declared model.
    """
    L = k + 2
    nphi = 1 << k
    ng = 1 << (k + 1)
    m = nphi + ng
    rows: List[List[int]] = []
    for w in product((0, 1), repeat=L):
        y = [rule_bit(rule, w[j], w[j + 1], w[j + 2]) for j in range(k)]
        row = [0] * m
        row[_bits_to_int(y)] += 1
        row[_bits_to_int(w[1 : 1 + k])] -= 1
        row[nphi + _bits_to_int(w[1 : 1 + k + 1])] -= 1
        row[nphi + _bits_to_int(w[0 : k + 1])] -= 1
        if any(row):
            rows.append(row)
    full_basis, _ = rref_nullspace_q(rows, m)
    projected = [v[:nphi] for v in full_basis]
    phi_rows, phi_piv = vector_space_basis_q(projected)
    quotient = _quotient_by_trivial(
        phi_rows, k, staggered_trivial_density_basis(k)
    )
    return {
        "rule": rule,
        "support_k": k,
        "equations": len(rows),
        "unknowns": m,
        "full_nullity": len(full_basis),
        "phi_space_dim": len(phi_piv),
        "trivial_dim": quotient["trivial_dim"],
        "nontrivial_dim": quotient["nontrivial_dim"],
        "nontrivial_basis": quotient["nontrivial_basis"],
    }


def staggered_local_additive_ring_q(rule: int, n: int, k: int) -> Dict:
    """Direct exhaustive even-ring check of staggered additive densities."""
    if n % 2 != 0:
        raise ValueError("staggered model requires an even ring size")
    m = 1 << k
    rows: List[List[int]] = []
    for x in range(1 << n):
        y = step_ring(x, rule, n)
        v = [0] * m
        for i in range(n):
            sign = 1 if i % 2 == 0 else -1
            wx = 0
            wy = 0
            for j in range(k):
                wx = (wx << 1) | ((x >> ((i + j) % n)) & 1)
                wy = (wy << 1) | ((y >> ((i + j) % n)) & 1)
            v[wx] -= sign
            v[wy] += sign
        if any(v):
            rows.append(v)
    basis, pivots = rref_nullspace_q(rows, m)
    quotient = _quotient_by_trivial(
        basis, k, staggered_trivial_density_basis(k)
    )
    return {
        "rule": rule,
        "ring_size": n,
        "support_k": k,
        "states_enumerated": 1 << n,
        "equations": len(rows),
        "rank": len(pivots),
        "phi_space_dim": len(basis),
        "trivial_dim": quotient["trivial_dim"],
        "nontrivial_dim": quotient["nontrivial_dim"],
        "nontrivial_basis": quotient["nontrivial_basis"],
    }


# ---------------------------------------------------------------------------
# Open-block local additive densities
# ---------------------------------------------------------------------------


def open_local_additive_ring_q(rule: int, n: int, k: int) -> Dict:
    """Exact open-block solver Q_phi(F_open(x)) = Q_phi(x), zero-padded."""
    m = 1 << k
    rows: List[List[int]] = []
    for x in range(1 << n):
        y = step_open(x, rule, n)
        v = [0] * m
        for i in range(n):
            wx = 0
            wy = 0
            for j in range(k):
                pos = i + j
                bx = (x >> pos) & 1 if 0 <= pos < n else 0
                by = (y >> pos) & 1 if 0 <= pos < n else 0
                wx = (wx << 1) | bx
                wy = (wy << 1) | by
            v[wx] -= 1
            v[wy] += 1
        if any(v):
            rows.append(v)
    basis, pivots = rref_nullspace_q(rows, m)
    return {
        "rule": rule,
        "open_size": n,
        "support_k": k,
        "states_enumerated": 1 << n,
        "equations": len(rows),
        "rank": len(pivots),
        "phi_space_dim": len(basis),
        "basis": [primitive_integer_vector(v) for v in basis],
        "constant_density_only": len(basis) == 1,
    }


# ---------------------------------------------------------------------------
# Raw-spin linear invariants over GF(p) and Q
# ---------------------------------------------------------------------------


def raw_spin_difference_rows(rule: int, n: int) -> List[List[int]]:
    """Rows ``F(x)_i - x_i`` (integer difference, NOT XOR) over all x."""
    rows: List[List[int]] = []
    for x in range(1 << n):
        y = step_ring(x, rule, n)
        rows.append([((y >> i) & 1) - ((x >> i) & 1) for i in range(n)])
    return rows


def raw_spin_linear_invariants(
    rule: int, n: int, primes: Sequence[int] = (2, 3, 5, 7), include_q: bool = True
) -> Dict:
    """All raw-spin linear functionals ``a.x`` conserved for every binary x.

    A functional ``a.x = sum_i a_i x_i`` over a field is conserved for every
    ``x in {0,1}^n`` iff ``a`` is orthogonal (over that field) to the span of
    the integer difference vectors ``F(x) - x``.  For a nonlinear CA these
    are exact finite checks for the declared ring size n.
    """
    rows = raw_spin_difference_rows(rule, n)
    by_p: Dict[str, Dict] = {}
    for p in primes:
        rank, basis = rowspace_basis_gfp(rows, n, p)
        by_p[str(p)] = {
            "rank": rank,
            "nullity": len(basis),
            "basis_vectors": basis,
        }
    out = {
        "rule": rule,
        "ring_size": n,
        "states_enumerated": 1 << n,
        "fields": by_p,
    }
    if include_q:
        rank_q, basis_q = rowspace_basis_q(rows, n)
        q_basis = [primitive_integer_vector(v) for v in basis_q]
        out["Q"] = {
            "rank": rank_q,
            "nullity": len(q_basis),
            "basis_vectors": q_basis,
        }
    return out
