"""Round-7 lane 5 core: exact SLP random access and additive/affine ECA prediction.

Everything in this module is exact integer / GF(2) / boolean arithmetic.  No
floating point, sampling, or wall-clock timing is used.

Models
------
* ``ring``     : finite periodic ring of width ``N`` (cell indices mod N).
* ``infinite`` : infinite line with the initial row supported on ``[0, N)``
                 and zero outside; the local rule is applied on the whole line.
* ``open``     : finite block ``[0, N)`` with cells outside the block fixed to
                 zero at every time step (absorbing zero boundary).

Elementary CA convention
------------------------
``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1``.  A rule is *additive* when
``f_r(l,c,h) = A*l XOR B*c XOR C*h`` for bits ``A,B,C`` and *affine* when one
further constant bit ``E`` is allowed.  The additive elementary rules are
``{0, 60, 90, 102, 150, 170, 204, 240}``; the 16 affine rules also include
their complements ``{15, 51, 85, 105, 153, 165, 195, 255}``.

For an additive rule ``p(S) = sum_{d in D} S^d`` (``D subset {-1,0,1}``),
one update on a row is ``y_i = XOR_{d in D} x_{i-d}``.  The affine variant
adds the constant ``1`` to every updated cell.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


class ResourceLimitError(RuntimeError):
    """Raised when an explicitly bounded exact computation exceeds its cap."""


class NotAffineRuleError(ValueError):
    """Raised when an algorithm requiring an additive/affine rule is called otherwise."""


class ModelError(ValueError):
    """Raised for an unsupported model or boundary condition."""


def ceil_log2(n: int) -> int:
    """Exact ceil(log2(n)) for integer n >= 1; 0 for n <= 1."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Elementary CA classification
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Calibration convention f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def _rule_from_affine_coefficients(a: int, b: int, c: int, e: int) -> int:
    r = 0
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                value = (a * left) ^ (b * center) ^ (c * right) ^ e
                r |= (value & 1) << (4 * left + 2 * center + right)
    return r


# rule -> (A_left, B_center, C_right, E_constant)
AFFINE_COEFFICIENTS: Dict[int, Tuple[int, int, int, int]] = {}
for _a in (0, 1):
    for _b in (0, 1):
        for _c in (0, 1):
            for _e in (0, 1):
                _r = _rule_from_affine_coefficients(_a, _b, _c, _e)
                AFFINE_COEFFICIENTS[_r] = (_a, _b, _c, _e)

AFFINE_RULES: Tuple[int, ...] = tuple(sorted(AFFINE_COEFFICIENTS))
ADDITIVE_RULES: Tuple[int, ...] = tuple(
    sorted(r for r, coeff in AFFINE_COEFFICIENTS.items() if coeff[3] == 0)
)
AFFINE_NONLINEAR_RULES: Tuple[int, ...] = tuple(
    sorted(r for r, coeff in AFFINE_COEFFICIENTS.items() if coeff[3] == 1)
)


def affine_coefficients(rule: int) -> Tuple[int, int, int, int]:
    if rule not in AFFINE_COEFFICIENTS:
        raise NotAffineRuleError(f"rule {rule} is not affine")
    return AFFINE_COEFFICIENTS[rule]


def is_affine_rule(rule: int) -> bool:
    return rule in AFFINE_COEFFICIENTS


def is_additive_rule(rule: int) -> bool:
    return rule in ADDITIVE_RULES


def linear_part_rule(rule: int) -> int:
    """Complement rule with the same linear coefficients and constant 0."""
    a, b, c, _e = affine_coefficients(rule)
    return _rule_from_affine_coefficients(a, b, c, 0)


def rule_constant_term(rule: int) -> int:
    return affine_coefficients(rule)[3]


def polynomial_terms(rule: int) -> Tuple[int, ...]:
    """Return D subset {-1,0,1} with y_i = XOR_{d in D} x_{i-d}.

    For an affine rule, returns D for its linear part.  The exponent d is the
    power of S in p(S) = sum_{d in D} S^d, so coefficient of S^i in p(S)x is
    x_{i-d}.  Thus f = A*left XOR B*center XOR C*right yields
    d=-1 for C (right neighbour x_{i+1}), d=0 for B, d=1 for A.
    """
    a, b, c, _e = affine_coefficients(rule)
    terms: List[int] = []
    if c:
        terms.append(-1)
    if b:
        terms.append(0)
    if a:
        terms.append(1)
    return tuple(sorted(terms))


# Known mapping checked against Round-6 lane 5.
_KNOWN_RULE_D: Dict[int, Tuple[int, ...]] = {
    0: (),
    60: (0, 1),
    90: (-1, 1),
    102: (-1, 0),
    150: (-1, 0, 1),
    170: (-1,),
    204: (0,),
    240: (1,),
}
for _r, _d in _KNOWN_RULE_D.items():
    if polynomial_terms(_r) != _d:
        raise AssertionError(f"polynomial_terms mismatch for rule {_r}")


def affine_accumulation(T: int, D: Sequence[int]) -> int:
    """Uniform affine constant after T steps on a ring or infinite line.

    For p(S) with |D| = m, p(S) maps the all-ones configuration U to m*U
    (mod 2).  The affine update x' = p(S)x + U gives
    x_T = p(S)^T x_0 + (sum_{k=0}^{T-1} m^k) U.  Over GF(2) this coefficient
    is 1 iff (m=0 mod 2 and T >= 1) or (m=1 mod 2 and T odd).
    """
    if T == 0:
        return 0
    m = len(D) & 1
    if m == 0:
        return 1
    return T & 1


# ---------------------------------------------------------------------------
# Straight-line programs (binary concatenation grammar)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "bit" or "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP1:
    """Hash-consed binary concatenation straight-line program."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._index: Dict[Tuple[Any, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, b: int) -> int:
        b = int(b) & 1
        if b in self._bits:
            return self._bits[b]
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "bit", 1, bit=b))
        self._bits[b] = nid
        return nid

    def cat(self, a: int, b: int) -> int:
        if not (0 <= a < len(self.nodes) and 0 <= b < len(self.nodes)):
            raise ValueError("cat children must be existing nodes")
        key = ("cat", a, b)
        if key in self._index:
            return self._index[key]
        la = self.nodes[a].length
        lb = self.nodes[b].length
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "cat", la + lb, left=a, right=b))
        self._index[key] = nid
        return nid

    def repeat(self, node: int, k: int) -> int:
        """Concatenate ``node`` with itself ``k`` times using O(log k) nodes."""
        if k <= 0:
            raise ValueError("repeat count must be positive")
        if k == 1:
            return node
        powers = [node]
        j = 1
        while (1 << j) <= k:
            prev = powers[-1]
            powers.append(self.cat(prev, prev))
            j += 1
        result = -1
        rem = k
        j = 0
        while rem:
            if rem & 1:
                result = powers[j] if result == -1 else self.cat(result, powers[j])
            rem >>= 1
            j += 1
        return result

    def power2(self, node: int, k: int) -> int:
        """Concatenate ``node`` 2^k times using exactly k cat nodes."""
        cur = node
        for _ in range(k):
            cur = self.cat(cur, cur)
        return cur

    @property
    def length(self) -> int:
        if self.root < 0:
            raise ValueError("empty SLP has no length")
        return self.nodes[self.root].length


def slp_from_word(word: Sequence[int]) -> SLP1:
    """Balanced hash-consed grammar for a finite word.

    If ``len(word)`` is a power of two, every split is equal-length and the
    grammar is canonical dyadic.  For non-dyadic lengths the root and some
    internal nodes have unequal child lengths and the grammar is not canonical
    dyadic even though its height is O(log N).
    """
    if not word:
        raise ValueError("empty word")
    b = SLP1()

    def build(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return b.bit(word[lo])
        mid = (lo + hi) // 2
        return b.cat(build(lo, mid), build(mid, hi))

    b.root = build(0, len(word))
    return b


def slp_left_fold(word: Sequence[int]) -> SLP1:
    """Left-associated grammar whose leaf depth is len(word)."""
    if not word:
        raise ValueError("empty word")
    b = SLP1()
    cur = b.bit(word[0])
    for value in word[1:]:
        cur = b.cat(cur, b.bit(value))
    b.root = cur
    return b


def slp_zero(length: int) -> SLP1:
    if length <= 0:
        raise ValueError("length must be positive")
    b = SLP1()
    b.root = b.repeat(b.bit(0), length)
    return b


def slp_delta(length: int, pos: int) -> SLP1:
    """Grammar for the length-``length`` row with a single 1 at ``pos``."""
    if length <= 0:
        raise ValueError("length must be positive")
    if not (0 <= pos < length):
        raise IndexError(pos)
    b = SLP1()
    z = b.bit(0)
    o = b.bit(1)
    left = b.repeat(z, pos) if pos > 0 else -1
    right = b.repeat(z, length - pos - 1) if pos + 1 < length else -1
    cur = o
    if left != -1:
        cur = b.cat(left, cur)
    if right != -1:
        cur = b.cat(cur, right)
    b.root = cur
    return b


def slp_periodic(length: int, pattern: Sequence[int]) -> SLP1:
    """Length-``length`` grammar for a periodic repetition of ``pattern``."""
    if not pattern:
        raise ValueError("empty pattern")
    if length <= 0 or length % len(pattern) != 0:
        raise ValueError("length must be positive and divisible by pattern length")
    tile = slp_from_word(pattern)
    b = SLP1()
    # Copy tile nodes into b by rebuilding through cat/bit for hash-consing.
    rebuilt: Dict[int, int] = {}

    def clone(i: int) -> int:
        if i in rebuilt:
            return rebuilt[i]
        node = tile.nodes[i]
        if node.op == "bit":
            out = b.bit(node.bit)
        else:
            out = b.cat(clone(node.left), clone(node.right))
        rebuilt[i] = out
        return out

    tile_root = clone(tile.root)
    b.root = b.repeat(tile_root, length // len(pattern))
    return b


def canonical_dyadic_from_word(word: Sequence[int]) -> SLP1:
    """Build the canonical dyadic grammar for a power-of-two length word."""
    n = len(word)
    if n <= 0 or (n & (n - 1)) != 0:
        raise ValueError("canonical dyadic root length must be a power of two")
    b = slp_from_word(word)
    if not is_canonical_dyadic(b):
        raise AssertionError("balanced builder did not produce dyadic grammar")
    return b


def dyadic_zero(height: int) -> SLP1:
    """Canonical dyadic grammar for 0^(2^height); node count height+1."""
    if height < 0:
        raise ValueError("height must be nonnegative")
    b = SLP1()
    cur = b.bit(0)
    for _ in range(height):
        cur = b.cat(cur, cur)
    b.root = cur
    return b


def dyadic_delta(height: int, pos: int) -> SLP1:
    """Canonical dyadic grammar for delta at ``pos`` in 0^(2^height)."""
    if height < 0:
        raise ValueError("height must be nonnegative")
    length = 1 << height
    if not (0 <= pos < length):
        raise IndexError(pos)
    b = SLP1()
    if height == 0:
        b.root = b.bit(1 if pos == 0 else 0)
        return b
    z = b.bit(0)
    o = b.bit(1)

    def build(h: int, p: int, offset: int) -> int:
        if h == 0:
            return o if offset == p else z
        half = 1 << (h - 1)
        if p < offset + half:
            left = build(h - 1, p, offset)
            right = build_zero(h - 1)
        else:
            left = build_zero(h - 1)
            right = build(h - 1, p, offset + half)
        return b.cat(left, right)

    zero_cache: Dict[int, int] = {0: z}

    def build_zero(h: int) -> int:
        if h in zero_cache:
            return zero_cache[h]
        zz = build_zero(h - 1)
        node = b.cat(zz, zz)
        zero_cache[h] = node
        return node

    b.root = build(height, pos, 0)
    return b


def dyadic_periodic_pattern(height: int, pattern: Sequence[int]) -> SLP1:
    """Canonical dyadic grammar for a power-of-two pattern repeated to 2^height."""
    p = len(pattern)
    if p <= 0 or (p & (p - 1)) != 0:
        raise ValueError("canonical periodic pattern length must be a power of two")
    if height < p.bit_length() - 1:
        raise ValueError("height is smaller than the pattern height")
    tile = canonical_dyadic_from_word(pattern)
    b = SLP1()
    rebuilt: Dict[int, int] = {}

    def clone(i: int) -> int:
        if i in rebuilt:
            return rebuilt[i]
        node = tile.nodes[i]
        if node.op == "bit":
            out = b.bit(node.bit)
        else:
            out = b.cat(clone(node.left), clone(node.right))
        rebuilt[i] = out
        return out

    cur = clone(tile.root)
    for _ in range(height - (p.bit_length() - 1)):
        cur = b.cat(cur, cur)
    b.root = cur
    return b


def reachable_node_ids(slp: SLP1) -> List[int]:
    if slp.root < 0:
        return []
    seen = set()
    stack = [slp.root]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        node = slp.nodes[u]
        if node.op == "cat":
            stack.append(node.left)
            stack.append(node.right)
    return sorted(seen)


def slp_node_depths(slp: SLP1) -> Dict[int, int]:
    """Root-to-leaf node count (including leaf) for every reachable node."""
    depths: Dict[int, int] = {}
    for u in reachable_node_ids(slp):
        node = slp.nodes[u]
        if node.op == "bit":
            depths[u] = 1
        else:
            depths[u] = 1 + max(depths[node.left], depths[node.right])
    return depths


def slp_max_depth(slp: SLP1) -> int:
    if slp.root < 0:
        return 0
    return slp_node_depths(slp)[slp.root]


def slp_program_bits(slp: SLP1) -> Dict[str, Any]:
    """Declared exact bit encoding (Round-6 lane-6 convention)."""
    reachable = reachable_node_ids(slp)
    g = max(1, len(reachable))
    ref = max(1, ceil_log2(g))
    node_bits = 0
    terminals = 0
    cats = 0
    for u in reachable:
        node = slp.nodes[u]
        if node.op == "bit":
            terminals += 1
            node_bits += 2 + 1
        else:
            cats += 1
            node_bits += 2 + 2 * ref
    length = slp.nodes[slp.root].length if slp.root >= 0 else 0
    length_header = ceil_log2(length + 1) if length > 0 else 0
    total = node_bits + ref + length_header
    return {
        "total_nodes": len(slp.nodes),
        "reachable_nodes": len(reachable),
        "terminal_nodes": terminals,
        "cat_nodes": cats,
        "ref_bits": ref,
        "root_ref_bits": ref,
        "node_bits": node_bits,
        "length_header_bits": length_header,
        "program_bits": total,
        "expanded_length": length,
        "explicit_bits": length,
        "explicit_bits_with_header": length + length_header if length else 0,
    }


def is_canonical_dyadic(slp: SLP1) -> bool:
    """True iff root length is 2^H and every cat has equal power-of-two children."""
    if slp.root < 0:
        return False
    root_len = slp.nodes[slp.root].length
    if root_len <= 0 or (root_len & (root_len - 1)) != 0:
        return False
    for u in reachable_node_ids(slp):
        node = slp.nodes[u]
        if node.op == "bit":
            if node.length != 1:
                return False
        else:
            llen = slp.nodes[node.left].length
            rlen = slp.nodes[node.right].length
            if llen != rlen:
                return False
            if llen <= 0 or (llen & (llen - 1)) != 0:
                return False
    return True


def slp_expand(slp: SLP1, max_len: int = 200000) -> Tuple[int, ...]:
    if slp.root < 0:
        raise ValueError("empty SLP")
    if slp.length > max_len:
        raise ResourceLimitError(
            f"expansion length {slp.length} exceeds cap {max_len}"
        )
    memo: Dict[int, Tuple[int, ...]] = {}

    def rec(i: int) -> Tuple[int, ...]:
        if i in memo:
            return memo[i]
        node = slp.nodes[i]
        if node.op == "bit":
            out = (node.bit,)
        else:
            out = rec(node.left) + rec(node.right)
        memo[i] = out
        return out

    return rec(slp.root)


def slp_query(slp: SLP1, pos: int) -> Tuple[int, int]:
    """Return (bit, inspected node count) by root-to-leaf descent."""
    if slp.root < 0:
        raise ValueError("empty SLP")
    length = slp.length
    if not (0 <= pos < length):
        raise IndexError(pos)
    i = slp.root
    p = pos
    visited = 0
    while True:
        visited += 1
        node = slp.nodes[i]
        if node.op == "bit":
            return node.bit, visited
        left = slp.nodes[node.left]
        if p < left.length:
            i = node.left
        else:
            p -= left.length
            i = node.right


# ---------------------------------------------------------------------------
# 4-state GF(2) linear automaton for additive-rule coefficients
# ---------------------------------------------------------------------------
#
# State = (borrow b in {0,1}, coefficient carry c in {-1,0}).
# Digits d_r lie in D subset {-1,0,1}; the carry recurrence
#     (c + d_r - x_r) even,  c' = (c + d_r - x_r)/2
# preserves c in {-1,0}.  For a fixed shift x, x_r are the bits of x
# (two's complement on the line; mod 2^H on a dyadic ring).

STATE_LIST: Tuple[Tuple[int, int], ...] = (
    (0, -1),
    (0, 0),
    (1, -1),
    (1, 0),
)
STATE_INDEX: Dict[Tuple[int, int], int] = {s: i for i, s in enumerate(STATE_LIST)}
START_STATE_INDEX = STATE_INDEX[(0, 0)]
MAT_IDENTITY: Tuple[int, ...] = (1, 2, 4, 8)  # rows as 4-bit ints
MAT_ZERO: Tuple[int, ...] = (0, 0, 0, 0)


def gf2_mat_mul(A: Sequence[int], B: Sequence[int]) -> Tuple[int, ...]:
    """Multiply two 4x4 GF(2) matrices stored as 4 row bitmasks."""
    C = [0, 0, 0, 0]
    for i in range(4):
        row = A[i]
        out = 0
        for k in range(4):
            if (row >> k) & 1:
                out ^= B[k]
        C[i] = out
    return tuple(C)


def gf2_mat_vec(A: Sequence[int], v: int) -> int:
    """Apply 4x4 matrix A to a state vector bitmask v (column convention)."""
    out = 0
    for i in range(4):
        if (A[i] & v).bit_count() & 1:
            out |= 1 << i
    return out


def _transition_matrix(
    D: Sequence[int], Tbit: int, xbit: int
) -> Tuple[int, ...]:
    """4x4 GF(2) transition from a fixed target/shift bit and time bit."""
    rows = [0, 0, 0, 0]
    digits = D if Tbit else (0,)
    for u, (_b, c) in enumerate(STATE_LIST):
        for d in digits:
            if ((c + d - xbit) & 1) == 0:
                c2 = (c + d - xbit) // 2
                if c2 in (-1, 0):
                    rows[u] ^= 1 << STATE_INDEX[(_b, c2)]
    return tuple(rows)


def _transition_matrix_shift(
    D: Sequence[int], Tbit: int, i_bit: int, j_bit: int, b: int, c: int
) -> int:
    """Destination state bitmask for one low-bit subtraction transition."""
    t = i_bit - j_bit - b
    xbit = t & 1
    b2 = 1 if t < 0 else 0
    digits = D if Tbit else (0,)
    out = 0
    for d in digits:
        if ((c + d - xbit) & 1) == 0:
            c2 = (c + d - xbit) // 2
            if c2 in (-1, 0):
                out ^= 1 << STATE_INDEX[(b2, c2)]
    return out


def build_low_transitions(
    D: Sequence[int], T: int, i: int, height: int
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    """Build per-bit transition pairs (A^{j_bit=0}, A^{j_bit=1}) for r<height.

    ``x = i - j`` where ``j`` is the position bitstring.  Low ``height`` bits
    of ``j`` are variable; ``i`` may be any integer (its bits are Python's
    two's-complement bits).  Level 0 is the least significant bit.
    """
    lows: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    D_tuple = tuple(D)
    for r in range(height):
        ib = (i >> r) & 1
        Tb = (T >> r) & 1
        pair: List[Tuple[int, ...]] = []
        for jb in (0, 1):
            rows = [0, 0, 0, 0]
            for u, (b, c) in enumerate(STATE_LIST):
                rows[u] = _transition_matrix_shift(D_tuple, Tb, ib, jb, b, c)
            pair.append(tuple(rows))
        lows.append((pair[0], pair[1]))
    return lows


def final_accept_mask_infinite(
    D: Sequence[int], T: int, i: int, height: int
) -> Tuple[int, int]:
    """Return (state_accept_mask_after_low_bits, high_levels_processed).

    Folds all bit levels from the top down to ``height`` into a column vector
    over the four states after the ``height`` low position bits.  On the
    infinite line exact equality requires final carry c = -sign(x), where
    x = i-j and sign(x) = (i<0) or (i>=0 and final borrow=1).
    """
    D_tuple = tuple(D)
    L = max(
        height,
        T.bit_length() + 1,
        (abs(i) + (1 << height)).bit_length() + 1,
        2,
    ) + 4
    acc = 0
    for u, (b, c) in enumerate(STATE_LIST):
        sign = 1 if i < 0 else b
        if c == -sign:
            acc |= 1 << u
    v = acc
    for r in range(L - 1, height - 1, -1):
        ib = (i >> r) & 1
        Tb = (T >> r) & 1
        rows = [0, 0, 0, 0]
        for u, (b, c) in enumerate(STATE_LIST):
            rows[u] = _transition_matrix_shift(D_tuple, Tb, ib, 0, b, c)
        v = gf2_mat_vec(tuple(rows), v)
    return v, L - height


# ---------------------------------------------------------------------------
# Canonical dyadic fast query (constant-size GF(2) matrix contraction)
# ---------------------------------------------------------------------------


def predict_dyadic(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
) -> Dict[str, Any]:
    """Exact query for an affine rule from a canonical dyadic grammar.

    ``model='ring'`` requires root length N = 2^H and uses cyclic wrap.
    ``model='infinite'`` treats the grammar row as supported on
    ``[0, 2^H)`` inside an infinite zero background; target ``i`` may be any
    integer.  Cost is O(g + H + log T) exact GF(2) row operations with 4x4
    matrices, independent of N and T expansion.
    """
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if not is_canonical_dyadic(slp):
        raise ValueError("predict_dyadic requires a canonical dyadic grammar")
    if model not in ("ring", "infinite"):
        raise ModelError(model)
    if T < 0:
        raise ValueError("time must be nonnegative")
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    N = slp.length
    H = N.bit_length() - 1

    if model == "ring":
        i_eff = i % N
        high_pop = (T >> H).bit_count()
        m = len(D) & 1
        high_factor = 1 if (m == 1 or high_pop == 0) else 0
        if high_factor == 0:
            linear_bit = 0
            lows = []
            accept_mask = 0
            high_levels = 0
            shortcut_zero = True
        else:
            lows = build_low_transitions(D, T, i_eff, H)
            accept_mask = 0b1111  # sum over all carry states and final borrow
            high_levels = 0
            shortcut_zero = False
    else:
        i_eff = i
        lows = build_low_transitions(D, T, i_eff, H)
        accept_mask, high_levels = final_accept_mask_infinite(D, T, i_eff, H)
        shortcut_zero = accept_mask == 0

    if shortcut_zero:
        linear_bit = 0
        node_evals = 0
        matrix_muls = 0
        matrix_rows_xored = 0
    else:
        reachable = reachable_node_ids(slp)
        mats: Dict[int, Tuple[int, ...]] = {}
        node_evals = 0
        matrix_muls = 0
        matrix_rows_xored = 0
        for u in reachable:
            node = slp.nodes[u]
            if node.op == "bit":
                mats[u] = MAT_IDENTITY if node.bit else MAT_ZERO
                node_evals += 1
            else:
                left_node = slp.nodes[node.left]
                right_node = slp.nodes[node.right]
                level = node.length.bit_length() - 1
                if node.length != (1 << level):
                    raise ValueError("non-power-of-two node in dyadic grammar")
                if left_node.length != (1 << (level - 1)) or right_node.length != (
                    1 << (level - 1)
                ):
                    raise ValueError("canonical dyadic split violation")
                A0, A1 = lows[level - 1]
                ML = mats[node.left]
                MR = mats[node.right]
                X = gf2_mat_mul(ML, A0)
                Y = gf2_mat_mul(MR, A1)
                matrix_muls += 2
                # Exact row-operation count: each matmul iterates rows and
                # XORs selected rows; count selected row XORs plus row combines.
                matrix_rows_xored += sum(
                    (ML[r] >> k).bit_count() & 1
                    for r in range(4)
                    for k in range(4)
                ) + sum(
                    (MR[r] >> k).bit_count() & 1
                    for r in range(4)
                    for k in range(4)
                )
                mats[u] = tuple(X[r] ^ Y[r] for r in range(4))
                matrix_rows_xored += 4
                node_evals += 1
        M_root = mats[slp.root]
        linear_bit = (M_root[START_STATE_INDEX] & accept_mask).bit_count() & 1

    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    result_bit = linear_bit ^ affine_const
    transition_bits = 16 * (2 * H + 1)
    matrix_bits = 16 * node_evals
    return {
        "bit": result_bit,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "grammar_height": H,
        "grammar_nodes_reachable": len(reachable_node_ids(slp)),
        "node_evaluations": node_evals,
        "matrix_multiplications": matrix_muls,
        "matrix_row_operations": matrix_rows_xored,
        "transition_build_levels": H,
        "high_levels_processed": high_levels,
        "shortcut_zero": shortcut_zero,
        "declared_matrix_bits": matrix_bits,
        "declared_transition_bits": transition_bits,
        "declared_memory_bits": matrix_bits + transition_bits,
    }


# ---------------------------------------------------------------------------
# Frobenius term enumeration for arbitrary SLPs
# ---------------------------------------------------------------------------


def frobenius_terms(
    D: Sequence[int],
    T: int,
    modulus: Optional[int] = None,
    max_terms: int = 200000,
    max_updates: int = 20000000,
) -> Dict[str, Any]:
    """Support of p(S)^T as a parity-aggregated shift dictionary.

    Iterates over the set bits of ``T``; for each set bit j multiplies the
    current support by ``{d * 2^j : d in D}`` and cancels duplicate exponents
    mod 2 (and optionally modulo ``modulus``).  All work is bounded by
    ``max_terms`` (support size) and ``max_updates`` (pair updates).
    """
    D_tuple = tuple(int(d) for d in D)
    if T < 0:
        raise ValueError("time must be nonnegative")
    if modulus is not None and modulus <= 0:
        raise ValueError("modulus must be positive")
    # Dyadic ring optimisation: for j >= H, d*2^j == 0 mod 2^H, so each
    # set bit contributes a factor |D| mod 2.
    effective_T = T
    if modulus is not None and (modulus & (modulus - 1)) == 0:
        H = modulus.bit_length() - 1
        m = len(D_tuple) & 1
        if (T >> H) != 0 and m == 0:
            return {
                "terms": {},
                "support_size": 0,
                "max_support": 0,
                "term_updates": 0,
                "set_bits_processed": 0,
                "shortcut_zero": True,
                "modulus": modulus,
            }
        effective_T = T & (modulus - 1) if H > 0 else 0
    support = {0: 1}
    updates = 0
    max_support = 1
    bits_processed = 0
    bit_pos = 0
    tt = effective_T
    while tt:
        if tt & 1:
            bits_processed += 1
            factor = [d << bit_pos for d in D_tuple]
            if modulus is not None:
                factor = [v % modulus for v in factor]
            nxt: Dict[int, int] = {}
            for e in support:
                for v in factor:
                    updates += 1
                    if updates > max_updates:
                        raise ResourceLimitError(
                            f"term updates exceeded cap {max_updates}"
                        )
                    ne = e + v
                    if modulus is not None:
                        ne %= modulus
                    nxt[ne] = nxt.get(ne, 0) ^ 1
            support = {e: 1 for e, c in nxt.items() if c}
            if len(support) > max_terms:
                raise ResourceLimitError(
                    f"term support {len(support)} exceeded cap {max_terms}"
                )
            max_support = max(max_support, len(support))
        tt >>= 1
        bit_pos += 1
    return {
        "terms": support,
        "support_size": len(support),
        "max_support": max_support,
        "term_updates": updates,
        "set_bits_processed": bits_processed,
        "shortcut_zero": False,
        "modulus": modulus,
    }


def predict_slp_terms(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
    max_terms: int = 200000,
    max_updates: int = 20000000,
) -> Dict[str, Any]:
    """Exact query for an affine rule from an arbitrary SLP by Frobenius terms.

    The support of p(S)^T is enumerated before cancellation modulo the ring
    width (for ``model='ring'``) or on the integer line (``model='infinite'``).
    Cost is O(g * terms_in_range * depth) <= O(g * support_size) SLP node
    inspections plus support enumeration; it is polynomial in g and T but not
    claimed polynomial in log T for arbitrary SLP.
    """
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if model not in ("ring", "infinite"):
        raise ModelError(model)
    if T < 0:
        raise ValueError("time must be nonnegative")
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    N = slp.length
    modulus = N if model == "ring" else None
    term_data = frobenius_terms(
        D, T, modulus=modulus, max_terms=max_terms, max_updates=max_updates
    )
    terms = term_data["terms"]
    linear_bit = 0
    slp_queries = 0
    slp_node_visits = 0
    terms_in_range = 0
    xor_ops = 0
    target = i % N if model == "ring" else i
    for x in sorted(terms):
        if model == "ring":
            j = (target - x) % N
        else:
            j = target - x
            if not (0 <= j < N):
                continue
        terms_in_range += 1
        b, visits = slp_query(slp, j)
        slp_queries += 1
        slp_node_visits += visits
        linear_bit ^= b
        xor_ops += 1
    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    result_bit = linear_bit ^ affine_const
    return {
        "bit": result_bit,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "support_size": term_data["support_size"],
        "max_support": term_data["max_support"],
        "term_updates": term_data["term_updates"],
        "set_bits_processed": term_data["set_bits_processed"],
        "shortcut_zero": term_data["shortcut_zero"],
        "terms_in_range": terms_in_range,
        "slp_queries": slp_queries,
        "slp_node_visits": slp_node_visits,
        "xor_operations": max(0, xor_ops - 1),
        "declared_term_memory_bits": (
            term_data["support_size"]
            * max(1, ceil_log2(max(2, N if model == "ring" else max(1, len(terms)))))
        ),
    }


# ---------------------------------------------------------------------------
# Generic memoized causal-cone reference (all rules and boundary models)
# ---------------------------------------------------------------------------


def predict_generic_cone(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
    max_cells: int = 200000,
) -> Dict[str, Any]:
    """Exact memoized causal-cone recursion; reference for all elementary rules.

    Counts distinct computed cells, local rule evaluations, base SLP queries
    and SLP node inspections.  Bounded by ``max_cells``.
    """
    if model not in ("ring", "infinite", "open"):
        raise ModelError(model)
    if T < 0:
        raise ValueError("time must be nonnegative")
    if T + 1 > max_cells:
        raise ResourceLimitError(
            f"cone depth/cell bound: time {T} exceeds max_cells {max_cells}"
        )
    N = slp.length
    memo: Dict[Tuple[int, int], int] = {}
    stats = {
        "rule_evaluations": 0,
        "slp_queries": 0,
        "slp_node_visits": 0,
        "boundary_zeros": 0,
    }

    def get(t: int, pos: int) -> int:
        if model == "ring":
            pos %= N
        elif model == "open":
            if pos < 0 or pos >= N:
                stats["boundary_zeros"] += 1
                return 0
        key = (t, pos)
        if key in memo:
            return memo[key]
        if len(memo) >= max_cells:
            raise ResourceLimitError(f"cone cells exceeded cap {max_cells}")
        if t == 0:
            if 0 <= pos < N:
                b, visits = slp_query(slp, pos)
                stats["slp_queries"] += 1
                stats["slp_node_visits"] += visits
                val = b
            else:
                val = 0
        else:
            left = get(t - 1, pos - 1)
            center = get(t - 1, pos)
            right = get(t - 1, pos + 1)
            stats["rule_evaluations"] += 1
            val = rule_bit(rule, left, center, right)
        memo[key] = val
        return val

    bit = get(T, i)
    return {
        "bit": bit,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "computed_cells": len(memo),
        **stats,
    }


# ---------------------------------------------------------------------------
# Expansion baseline
# ---------------------------------------------------------------------------


def predict_expanded_baseline(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
    max_len: int = 20000,
    max_steps: int = 200,
) -> Dict[str, Any]:
    """Explicitly expand the initial row and simulate; exact baseline."""
    if model not in ("ring", "infinite", "open"):
        raise ModelError(model)
    if T < 0:
        raise ValueError("time must be nonnegative")
    if T > max_steps:
        raise ResourceLimitError(f"time {T} exceeds baseline cap {max_steps}")
    row = slp_expand(slp, max_len=max_len)
    N = len(row)
    if model == "ring":
        cur = list(row)
        for _ in range(T):
            cur = [
                rule_bit(rule, cur[(p - 1) % N], cur[p], cur[(p + 1) % N])
                for p in range(N)
            ]
        bit = cur[i % N]
        width = N
    elif model == "open":
        cur = list(row)
        for _ in range(T):
            nxt = []
            for p in range(N):
                left = cur[p - 1] if p > 0 else 0
                center = cur[p]
                right = cur[p + 1] if p + 1 < N else 0
                nxt.append(rule_bit(rule, left, center, right))
            cur = nxt
        bit = cur[i] if 0 <= i < N else 0
        width = N
    else:
        # Choose a window containing support [0,N), target i, and T-cell
        # padding on both sides; outside initial support is zero.
        pad = T + 2
        lo = min(0, i) - pad
        hi = max(N - 1, i) + pad
        width = hi - lo + 1
        if width > max_len:
            raise ResourceLimitError(
                f"infinite-line baseline window {width} exceeds cap {max_len}"
            )
        cur = [0] * width
        for p, b in enumerate(row):
            cur[p - lo] = b
        for _ in range(T):
            nxt = [0] * width
            for pidx in range(1, width - 1):
                nxt[pidx] = rule_bit(
                    rule, cur[pidx - 1], cur[pidx], cur[pidx + 1]
                )
            cur = nxt
        idx = i - lo
        bit = cur[idx] if 0 <= idx < width else 0
    return {
        "bit": bit,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "expanded_row_bits": N,
        "simulation_width": width,
        "simulation_steps": T,
        "simulation_rule_evaluations": width * T,
        "peak_storage_bits": width,
    }


# ---------------------------------------------------------------------------
# Exact large-N / large-T formulas
# ---------------------------------------------------------------------------


def _scalar_coefficient_infinite(D: Sequence[int], T: int, x: int) -> int:
    """Coefficient of S^x in p(S)^T on the integer line (GF(2))."""
    D_tuple = tuple(D)
    L = max(T.bit_length(), abs(x).bit_length() + 2, 2) + 3
    states: Dict[int, int] = {0: 1}
    sign = 1 if x < 0 else 0
    for r in range(L):
        Tb = (T >> r) & 1
        xb = (x >> r) & 1
        digits = D_tuple if Tb else (0,)
        nxt: Dict[int, int] = {}
        for c, v in states.items():
            for d in digits:
                if ((c + d - xb) & 1) == 0:
                    c2 = (c + d - xb) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ v
        states = {c: v for c, v in nxt.items() if v}
        if not states:
            return 0
    return states.get(-sign, 0)


def _scalar_coefficient_ring_dyadic(D: Sequence[int], T: int, x: int, N: int) -> int:
    """Coefficient of S^(x mod N) in p(S)^T mod (S^N - 1), N = 2^H."""
    if N <= 0 or (N & (N - 1)) != 0:
        raise ValueError("dyadic ring width required")
    D_tuple = tuple(D)
    H = N.bit_length() - 1
    m = len(D_tuple) & 1
    if (T >> H) != 0 and m == 0:
        return 0
    x_mod = x % N
    states: Dict[int, int] = {0: 1}
    for r in range(H):
        Tb = (T >> r) & 1
        xb = (x_mod >> r) & 1
        digits = D_tuple if Tb else (0,)
        nxt: Dict[int, int] = {}
        for c, v in states.items():
            for d in digits:
                if ((c + d - xb) & 1) == 0:
                    c2 = (c + d - xb) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ v
        states = {c: v for c, v in nxt.items() if v}
    # All final carries represent exponents congruent to x mod N; sum them.
    total = 0
    for v in states.values():
        total ^= v
    return total


def coefficient_power_additive(
    rule: int, T: int, x: int, modulus: Optional[int] = None
) -> int:
    """Exact coefficient of p(S)^T at exponent x (or mod dyadic modulus).

    For an affine rule, uses its linear part (the affine constant is handled
    by :func:`predict_delta_formula`).
    """
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    if T < 0:
        raise ValueError("time must be nonnegative")
    if modulus is None:
        return _scalar_coefficient_infinite(D, T, x)
    N = int(modulus)
    if N <= 0 or (N & (N - 1)) != 0:
        raise ValueError(
            "coefficient_power_additive modulus must be a power of two"
        )
    return _scalar_coefficient_ring_dyadic(D, T, x, N)


def closed_form_rule90_infinite(T: int, x: int) -> int:
    """Lucas/signed-binary closed form for Rule 90 on the infinite line."""
    if T < 0:
        raise ValueError("time must be nonnegative")
    if x < -T or x > T:
        return 0
    diff = T - x
    if diff & 1:
        return 0
    s = diff // 2
    if not (0 <= s <= T):
        return 0
    return 1 if (s & ~T) == 0 else 0


def closed_form_rule60_infinite(T: int, x: int) -> int:
    if T < 0:
        raise ValueError("time must be nonnegative")
    if not (0 <= x <= T):
        return 0
    return 1 if (x & ~T) == 0 else 0


def closed_form_rule102_infinite(T: int, x: int) -> int:
    if T < 0:
        raise ValueError("time must be nonnegative")
    if x > 0 or x < -T:
        return 0
    k = -x
    return 1 if (k & ~T) == 0 else 0


def closed_form_rule170_infinite(T: int, x: int) -> int:
    return 1 if x == -T else 0


def closed_form_rule204_infinite(T: int, x: int) -> int:
    return 1 if x == 0 else 0


def closed_form_rule240_infinite(T: int, x: int) -> int:
    return 1 if x == T else 0


def closed_form_rule0_infinite(T: int, x: int) -> int:
    return 1 if (T == 0 and x == 0) else 0


CLOSED_FORM_RULES = (0, 60, 90, 102, 170, 204, 240)


def closed_form_elementary_infinite(rule: int, T: int, x: int) -> int:
    """Independent closed forms for six additive rules (not Rule 150)."""
    if rule == 0:
        return closed_form_rule0_infinite(T, x)
    if rule == 60:
        return closed_form_rule60_infinite(T, x)
    if rule == 90:
        return closed_form_rule90_infinite(T, x)
    if rule == 102:
        return closed_form_rule102_infinite(T, x)
    if rule == 170:
        return closed_form_rule170_infinite(T, x)
    if rule == 204:
        return closed_form_rule204_infinite(T, x)
    if rule == 240:
        return closed_form_rule240_infinite(T, x)
    raise ValueError("no independent closed form supplied for this rule")


def predict_delta_formula(
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
    N: Optional[int] = None,
    seed_pos: int = 0,
) -> Dict[str, Any]:
    """Exact query for an affine rule from a single-site delta initial row.

    ``model='infinite'`` uses the integer-line coefficient formula.
    ``model='ring'`` requires dyadic width ``N`` (power of two).  Huge T and
    N are supported in O(log T + log N) bit steps without expansion.
    """
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if T < 0:
        raise ValueError("time must be nonnegative")
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    if model == "infinite":
        x = i - seed_pos
        linear_bit = coefficient_power_additive(linear_rule, T, x, modulus=None)
        bit_steps = max(T.bit_length(), abs(x).bit_length() + 2, 2) + 3
    elif model == "ring":
        if N is None:
            raise ValueError("ring model requires N")
        if N <= 0 or (N & (N - 1)) != 0:
            raise ValueError("delta ring formula requires dyadic N")
        x = (i - seed_pos) % N
        linear_bit = coefficient_power_additive(linear_rule, T, x, modulus=N)
        bit_steps = N.bit_length() - 1
    else:
        raise ModelError(model)
    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "seed_pos": seed_pos,
        "ring_width": N,
        "coefficient_bit_steps": bit_steps,
    }


def periodic_row_formula(
    pattern: Sequence[int], rule: int, T: int, i: int
) -> Dict[str, Any]:
    """Exact huge-T evolution of a p-periodic row on a ring multiple of p.

    Builds the augmented (p+1)x(p+1) GF(2) transition matrix (including the
    affine constant column) and raises it to power T by binary exponentiation.
    """
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if T < 0:
        raise ValueError("time must be nonnegative")
    p = len(pattern)
    if p <= 0:
        raise ValueError("empty pattern")
    a, b, c, e = affine_coefficients(rule)
    # Linear terms in the local rule: f = A*left XOR B*center XOR C*right XOR e.
    # y_i = XOR over d in D of x_{i-d} XOR e.
    D = polynomial_terms(rule)
    size = p + 1
    const_col = 1 << p
    rows: List[int] = []
    for out_i in range(p):
        row = 0
        for d in D:
            row ^= 1 << ((out_i - d) % p)
        if e:
            row ^= const_col
        rows.append(row)
    rows.append(const_col)  # constant 1 row

    def mat_mul(A: Sequence[int], B: Sequence[int]) -> List[int]:
        C = [0] * size
        for r in range(size):
            out = 0
            row = A[r]
            for k in range(size):
                if (row >> k) & 1:
                    out ^= B[k]
            C[r] = out
        return C

    def mat_pow_vec(M: Sequence[int], exponent: int, vec: int) -> Tuple[int, int]:
        result_rows = [1 << r for r in range(size)]
        mults = 0
        power = list(M)
        ebits = exponent
        while ebits:
            if ebits & 1:
                result_rows = mat_mul(result_rows, power)
                mults += 1
            ebits >>= 1
            if ebits:
                power = mat_mul(power, power)
                mults += 1
        # apply result_rows to initial vector
        out = 0
        for r in range(size):
            if (result_rows[r] & vec).bit_count() & 1:
                out |= 1 << r
        return out, mults

    init_vec = 0
    for j, bit in enumerate(pattern):
        if bit & 1:
            init_vec |= 1 << j
    init_vec |= const_col
    final_vec, mults = mat_pow_vec(rows, T, init_vec)
    bit = (final_vec >> (i % p)) & 1
    return {
        "bit": bit,
        "pattern": tuple(int(x) & 1 for x in pattern),
        "period": p,
        "rule": rule,
        "time": T,
        "target": i,
        "matrix_dimension": size,
        "matrix_multiplications": mults,
        "declared_bit_operations": mults * size * size,
        "result_vector": final_vec,
    }


def periodic_row_bruteforce_length(pattern: Sequence[int], rule: int, T: int) -> Tuple[int, ...]:
    """Small-T direct ring evolution of the period pattern (reference)."""
    p = len(pattern)
    cur = [int(b) & 1 for b in pattern]
    for _ in range(T):
        cur = [
            rule_bit(rule, cur[(j - 1) % p], cur[j], cur[(j + 1) % p])
            for j in range(p)
        ]
    return tuple(cur)


# ---------------------------------------------------------------------------
# Convenience dispatcher
# ---------------------------------------------------------------------------


def predict(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
    method: str = "auto",
    max_terms: int = 200000,
    max_updates: int = 20000000,
    max_cells: int = 200000,
) -> Dict[str, Any]:
    """Dispatch to an exact predictor.

    ``method='auto'`` uses the canonical dyadic fast path when available for
    ring/infinite, otherwise Frobenius term enumeration for ring/infinite and
    generic cone recursion for open blocks.
    """
    if method == "auto":
        if model in ("ring", "infinite") and is_canonical_dyadic(slp):
            return predict_dyadic(slp, rule, T, i, model=model)
        if model in ("ring", "infinite") and is_affine_rule(rule):
            return predict_slp_terms(
                slp,
                rule,
                T,
                i,
                model=model,
                max_terms=max_terms,
                max_updates=max_updates,
            )
        return predict_generic_cone(slp, rule, T, i, model=model, max_cells=max_cells)
    if method == "dyadic":
        return predict_dyadic(slp, rule, T, i, model=model)
    if method == "terms":
        return predict_slp_terms(
            slp,
            rule,
            T,
            i,
            model=model,
            max_terms=max_terms,
            max_updates=max_updates,
        )
    if method == "cone":
        return predict_generic_cone(slp, rule, T, i, model=model, max_cells=max_cells)
    if method == "expanded":
        return predict_expanded_baseline(slp, rule, T, i, model=model)
    raise ValueError(method)
