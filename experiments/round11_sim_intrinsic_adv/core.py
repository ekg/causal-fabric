"""Fresh exact primitives for Round-11 lane C2 ``sim-intrinsic-adv``.

This lane is an independent adversarial replication of Round-11 lanes
``simulator``, ``conserved``, ``intrinsic_boundaries`` and ``bench``.  No code
from those lanes is imported: their ``data/results.json`` files are read as
plain JSON data and every algorithm below is implemented from scratch.

All arithmetic is exact integer / Boolean / rational (``fractions.Fraction``)
or finite-field arithmetic, plus SHA-256 over deterministic serializations.
No floating point, randomness or wall-clock dependence is used.

Canonical conventions (ROUND11_BRIEF.md):

* ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``, ``R in 0..255``.
* Ring: cell ``i`` is bit ``i`` of an integer, cell ``0`` leftmost,
  synchronous radius-one update with neighbours ``i-1, i+1 mod N``.
* ``shift_s(w)[i] = w[(i-s) mod p]`` (pattern moves right by ``s > 0``).
* Open block: cells ``0..N-1`` with zero padding outside.
* Defect: ``D_t = X_t XOR B_t`` relative to a declared background trajectory.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# ECA local rule and ring / open-block dynamics
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Project ECA convention ``f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary ECA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def _apply_rule_bits(rule: int, left: int, center: int, right: int, mask: int) -> int:
    """Apply a Boolean ECA rule pointwise to three aligned bit rows (exact)."""
    out = 0
    for lbit in (0, 1):
        ml = left if lbit else (mask ^ left)
        if not ml:
            continue
        for cbit in (0, 1):
            mlc = ml & (center if cbit else (mask ^ center))
            if not mlc:
                continue
            for hbit in (0, 1):
                if (rule >> (4 * lbit + 2 * cbit + hbit)) & 1:
                    out |= mlc & (right if hbit else (mask ^ right))
    return out & mask


def step_ring(x: int, rule: int, n: int, steps: int = 1) -> int:
    """Exact ``steps`` synchronous radius-one ring updates on an ``n``-bit row."""
    if n <= 0:
        raise ValueError("ring size must be positive")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    mask = (1 << n) - 1
    if x < 0 or (x >> n):
        raise ValueError("row has bits outside the ring")
    cur = x
    if rule == 0:
        return 0
    if rule == 255:
        return mask
    for _ in range(steps):
        left = ((cur << 1) & mask) | (cur >> (n - 1))
        right = (cur >> 1) | ((cur & 1) << (n - 1))
        if rule == 110:
            cur = (((~left) & (cur | right)) | (left & (cur ^ right))) & mask
        elif rule == 54:
            cur = ((left | right) ^ cur) & mask
        elif rule == 184:
            cur = ((left & ~cur) | (cur & right)) & mask
        elif rule == 90:
            cur = (left ^ right) & mask
        elif rule == 102:
            cur = (cur ^ right) & mask
        elif rule == 170:
            cur = right
        elif rule == 30:
            cur = (left ^ (cur | right)) & mask
        else:
            cur = _apply_rule_bits(rule, left, cur, right, mask)
    return cur


def step_open(x: int, rule: int, n: int) -> int:
    """Exact one-step open block update on cells ``0..n-1`` with zero padding."""
    if n <= 0:
        raise ValueError("open block must be positive")
    if x < 0 or (x >> n):
        raise ValueError("row has bits outside the declared block")
    out = 0
    for i in range(n):
        lbit = ((x >> (i - 1)) & 1) if i > 0 else 0
        cbit = (x >> i) & 1
        hbit = ((x >> (i + 1)) & 1) if i < n - 1 else 0
        if rule_bit(rule, lbit, cbit, hbit):
            out |= 1 << i
    return out


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_s(x)[i] = x[(i - s) mod n]`` on an ``n``-bit ring."""
    if n <= 0:
        raise ValueError("ring size must be positive")
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def shift_word(word: str, shift: int) -> str:
    """``shift_s(w)[i] = w[(i - s) mod p]`` on a word."""
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    shift %= p
    return "".join(word[(i - shift) % p] for i in range(p))


def word_to_int(word: str, n: Optional[int] = None) -> int:
    """Encode a left-to-right word with cell ``0`` in bit ``0`` (tile to ``n``)."""
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    p = len(word)
    x = 0
    for i in range(n):
        ch = word[i % p]
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    """Serialize an ``n``-bit row with cell ``0`` first."""
    if n <= 0:
        raise ValueError("row must be positive")
    if x < 0 or (x >> n):
        raise ValueError("integer has bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def offsets_from_int(x: int) -> Tuple[int, ...]:
    """Sorted occupied cell indices of a bit integer."""
    out: List[int] = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return tuple(out)


def bit_positions(x: int, n: int) -> List[int]:
    return [i for i in range(n) if (x >> i) & 1]


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and word == word[:d] * (p // d):
            return d
    return p


def canonical_rotation(word: str) -> str:
    p = len(word)
    return min(word[i:] + word[:i] for i in range(p))


def signed_shift(s: int, p: int) -> int:
    """Signed representative of ``s mod p`` in ``(-p/2, p/2]``."""
    s %= p
    if s == 0:
        return 0
    return s if 2 * s <= p else s - p


def temporal_period(p: int, s: int) -> int:
    return 1 if s % p == 0 else p // gcd(p, s)


def lcm(a: int, b: int) -> int:
    if a <= 0 or b <= 0:
        raise ValueError("lcm expects positive integers")
    return a * b // gcd(a, b)


def ceil_log2(q: int) -> int:
    if q <= 1:
        return 0
    return (q - 1).bit_length()


# ---------------------------------------------------------------------------
# Hashing and JSON data loading
# ---------------------------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """SHA-256 of a canonical fixed-width hex row series."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


def sha256_json(obj: object) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(rel_path: str) -> Dict:
    path = ROOT / rel_path
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Exact finite-field and rational linear algebra
# ---------------------------------------------------------------------------


def gf2_rref_ints(rows: Sequence[int], n: int) -> Tuple[List[int], List[int]]:
    """RREF over GF(2) of bit-encoded rows; returns (reduced rows, pivots)."""
    mask = (1 << n) - 1 if n > 0 else 0
    mat = [int(r) & mask for r in rows if (int(r) & mask)]
    r = 0
    pivots: List[int] = []
    for c in range(n):
        piv = None
        for i in range(r, len(mat)):
            if (mat[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        for i in range(len(mat)):
            if i != r and ((mat[i] >> c) & 1):
                mat[i] ^= mat[r]
        pivots.append(c)
        r += 1
        if r == len(mat):
            break
    return mat[:r], pivots


def gf2_nullspace_ints(rows: Sequence[int], n: int) -> Tuple[List[int], List[int]]:
    """Basis (as bit masks) of ``{v in GF(2)^n : row.v = 0 for all rows}``."""
    mat, pivots = gf2_rref_ints(rows, n)
    pivot_set = set(pivots)
    free = [c for c in range(n) if c not in pivot_set]
    basis: List[int] = []
    for fc in free:
        v = 1 << fc
        for i, c in enumerate(pivots):
            if (mat[i] >> fc) & 1:
                v |= 1 << c
        basis.append(v)
    return basis, pivots


def gf2_basis_of_vectors(vectors: Iterable[int]) -> Dict[int, int]:
    """Incremental GF(2) basis keyed by highest set bit."""
    basis: Dict[int, int] = {}
    for v in vectors:
        w = int(v)
        while w:
            b = w.bit_length() - 1
            if b in basis:
                w ^= basis[b]
            else:
                basis[b] = w
                break
    return basis


def gf2_in_span_ints(vector: int, basis_vectors: Sequence[int], n: int) -> bool:
    """Whether ``vector`` lies in the GF(2) span of ``basis_vectors``."""
    basis = gf2_basis_of_vectors(basis_vectors)
    w = int(vector) & ((1 << n) - 1 if n > 0 else 0)
    while w:
        b = w.bit_length() - 1
        if b in basis:
            w ^= basis[b]
        else:
            return False
    return True


def rref_nullspace_q(
    rows: Sequence[Sequence], m: int
) -> Tuple[List[List[Fraction]], List[int]]:
    """Exact RREF nullspace over Q (deterministic pivot ordering)."""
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
                row_i, row_r = A[i], A[r]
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


def rref_q_rows(rows: Sequence[Sequence], m: int) -> Tuple[List[List[Fraction]], List[int]]:
    """RREF over Q of the row space (returns reduced rows and pivots)."""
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
                row_i, row_r = A[i], A[r]
                for j in range(c, m):
                    row_i[j] -= fac * row_r[j]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    return A[:r], pivots


def primitive_int_vector(vec: Sequence[Fraction]) -> List[int]:
    """Clear denominators, divide by gcd, make first nonzero entry positive."""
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
    """Basis of the nullspace over GF(p) for a prime p."""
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


def matrix_rank_q(rows: Sequence[Sequence], m: int) -> int:
    _, pivots = rref_nullspace_q(rows, m)
    return len(pivots)
