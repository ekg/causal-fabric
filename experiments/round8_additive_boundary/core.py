"""Round-8 lane A4 core: exact additive/affine prediction across boundaries.

Everything in this module is exact integer / Boolean / GF(2) arithmetic.
No floating point, random sampling or wall-clock timing is used.

Boundary models (declared explicitly)

``ring``
    Finite periodic ring of width ``N``: cell indices are taken modulo ``N``.
``infinite``
    Infinite line: the initial word is supported on ``[0, N)`` and is zero
    elsewhere; the local rule is applied at every integer cell.  For affine
    rules with a nonzero constant term the support need not stay finite, but
    every single cell still has a finite causal cone.
``open``
    Fixed-zero (absorbing) block ``[0, N)``: cells outside the block are
    clamped to zero at every time step; only cells inside the block are
    updated.  This is NOT the same as zero-extending the *initial* row on an
    infinite line or padding it into a ring.
``padded_ring(M)`` / ``padded_open(M)``
    Encodings, not new physical boundaries: embed the word into width ``M``
    with zero padding and run the ring/open update on width ``M``.

Elementary CA convention (same as prior rounds):
``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1``.  Additive rules are the 8
rules with ``f_r(l,c,h) = A*l XOR B*c XOR C*h``; affine rules additionally
allow a constant ``E``.  For an additive/affine rule the linear part is the
polynomial ``p(S) = sum_{d in D} S^d`` with ``D subset {-1,0,1}`` and
``y_i = XOR_{d in D} x_{i-d}`` (plus ``E`` for affine).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


class ResourceLimitError(RuntimeError):
    """Raised when an explicitly bounded exact computation exceeds its cap."""


class NotAffineRuleError(ValueError):
    """Raised when an affine-only algorithm is called for another rule."""


class ModelError(ValueError):
    """Raised for an unsupported boundary model or encoding."""


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def next_power_of_two(n: int) -> int:
    if n <= 1:
        return 1
    return 1 << (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Elementary rule classification
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def _rule_from_affine(a: int, b: int, c: int, e: int) -> int:
    r = 0
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                v = (a * left) ^ (b * center) ^ (c * right) ^ e
                r |= (v & 1) << (4 * left + 2 * center + right)
    return r


AFFINE_COEFFICIENTS: Dict[int, Tuple[int, int, int, int]] = {}
for _a in (0, 1):
    for _b in (0, 1):
        for _c in (0, 1):
            for _e in (0, 1):
                _r = _rule_from_affine(_a, _b, _c, _e)
                AFFINE_COEFFICIENTS[_r] = (_a, _b, _c, _e)

AFFINE_RULES: Tuple[int, ...] = tuple(sorted(AFFINE_COEFFICIENTS))
ADDITIVE_RULES: Tuple[int, ...] = tuple(
    sorted(r for r, coeff in AFFINE_COEFFICIENTS.items() if coeff[3] == 0)
)
AFFINE_NONLINEAR_RULES: Tuple[int, ...] = tuple(
    sorted(r for r, coeff in AFFINE_COEFFICIENTS.items() if coeff[3] == 1)
)

_KNOWN_D: Dict[int, Tuple[int, ...]] = {
    0: (),
    60: (0, 1),
    90: (-1, 1),
    102: (-1, 0),
    150: (-1, 0, 1),
    170: (-1,),
    204: (0,),
    240: (1,),
}


def affine_coefficients(rule: int) -> Tuple[int, int, int, int]:
    if rule not in AFFINE_COEFFICIENTS:
        raise NotAffineRuleError(f"rule {rule} is not affine")
    return AFFINE_COEFFICIENTS[rule]


def is_affine_rule(rule: int) -> bool:
    return rule in AFFINE_COEFFICIENTS


def is_additive_rule(rule: int) -> bool:
    return rule in ADDITIVE_RULES


def linear_part_rule(rule: int) -> int:
    a, b, c, _e = affine_coefficients(rule)
    return _rule_from_affine(a, b, c, 0)


def rule_constant_term(rule: int) -> int:
    return affine_coefficients(rule)[3]


def polynomial_terms(rule: int) -> Tuple[int, ...]:
    """Return D with y_i = XOR_{d in D} x_{i-d} for the linear part."""
    a, b, c, _e = affine_coefficients(rule)
    terms: List[int] = []
    if c:
        terms.append(-1)
    if b:
        terms.append(0)
    if a:
        terms.append(1)
    return tuple(sorted(terms))


for _r, _d in _KNOWN_D.items():
    if polynomial_terms(_r) != _d:
        raise AssertionError(f"polynomial_terms mismatch for {_r}")

# Linear parts whose term set is symmetric under negation (D = -D).
SYMMETRIC_LINEAR_D = tuple(
    sorted(
        r
        for r in ADDITIVE_RULES
        if set(polynomial_terms(r)) == {-d for d in polynomial_terms(r)}
    )
)


def affine_accumulation(T: int, D: Sequence[int]) -> int:
    """Uniform affine constant after T steps on a ring or infinite line."""
    if T == 0:
        return 0
    m = len(D) & 1
    if m == 0:
        return 1
    return T & 1


# ---------------------------------------------------------------------------
# Straight-line programs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPDNode:
    id: int
    op: str  # "bit" or "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP:
    """Hash-consed binary-concatenation straight-line program."""

    def __init__(self) -> None:
        self.nodes: List[SLPDNode] = []
        self._index: Dict[Tuple[Any, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, b: int) -> int:
        b = int(b) & 1
        if b in self._bits:
            return self._bits[b]
        nid = len(self.nodes)
        self.nodes.append(SLPDNode(nid, "bit", 1, bit=b))
        self._bits[b] = nid
        return nid

    def cat(self, a: int, b: int) -> int:
        if not (0 <= a < len(self.nodes) and 0 <= b < len(self.nodes)):
            raise ValueError("cat children must be existing nodes")
        key = ("cat", a, b)
        if key in self._index:
            return self._index[key]
        length = self.nodes[a].length + self.nodes[b].length
        nid = len(self.nodes)
        self.nodes.append(SLPDNode(nid, "cat", length, left=a, right=b))
        self._index[key] = nid
        return nid

    def repeat(self, node: int, k: int) -> int:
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

    @property
    def length(self) -> int:
        if self.root < 0:
            raise ValueError("empty SLP has no length")
        return self.nodes[self.root].length


def slp_from_word(word: Sequence[int]) -> SLP:
    """Balanced hash-consed grammar; canonical dyadic iff len is a power of 2."""
    if not word:
        raise ValueError("empty word")
    b = SLP()

    def build(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return b.bit(word[lo])
        mid = (lo + hi) // 2
        return b.cat(build(lo, mid), build(mid, hi))

    b.root = build(0, len(word))
    return b


def slp_left_fold(word: Sequence[int]) -> SLP:
    if not word:
        raise ValueError("empty word")
    b = SLP()
    cur = b.bit(word[0])
    for value in word[1:]:
        cur = b.cat(cur, b.bit(value))
    b.root = cur
    return b


def slp_zero(length: int) -> SLP:
    if length <= 0:
        raise ValueError("length must be positive")
    b = SLP()
    b.root = b.repeat(b.bit(0), length)
    return b


def slp_padded_word(word: Sequence[int], padded_length: int) -> SLP:
    if padded_length < len(word) or padded_length <= 0:
        raise ValueError("padded length must be at least word length")
    padded = tuple(int(x) & 1 for x in word) + (0,) * (padded_length - len(word))
    return slp_from_word(padded)


def reachable_node_ids(slp: SLP) -> List[int]:
    if slp.root < 0:
        return []
    seen: Set[int] = set()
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


def slp_query(slp: SLP, pos: int) -> Tuple[int, int]:
    """Return (bit, visited_nodes) by root-to-leaf descent."""
    if slp.root < 0:
        raise ValueError("empty SLP")
    length = slp.length
    if not (0 <= pos < length):
        raise IndexError(pos)
    u = slp.root
    p = pos
    visits = 0
    while True:
        visits += 1
        node = slp.nodes[u]
        if node.op == "bit":
            return node.bit, visits
        left = slp.nodes[node.left]
        if p < left.length:
            u = node.left
        else:
            p -= left.length
            u = node.right


def slp_expand(slp: SLP, max_len: int = 200000) -> Tuple[int, ...]:
    if slp.root < 0:
        raise ValueError("empty SLP")
    if slp.length > max_len:
        raise ResourceLimitError(f"expansion length {slp.length} exceeds {max_len}")
    memo: Dict[int, Tuple[int, ...]] = {}

    def rec(u: int) -> Tuple[int, ...]:
        if u in memo:
            return memo[u]
        node = slp.nodes[u]
        if node.op == "bit":
            out = (node.bit,)
        else:
            out = rec(node.left) + rec(node.right)
        memo[u] = out
        return out

    return rec(slp.root)


def slp_max_depth(slp: SLP) -> int:
    if slp.root < 0:
        return 0
    depths: Dict[int, int] = {}
    for u in reachable_node_ids(slp):
        node = slp.nodes[u]
        if node.op == "bit":
            depths[u] = 1
        else:
            depths[u] = 1 + max(depths[node.left], depths[node.right])
    return depths[slp.root]


def slp_reachable_count(slp: SLP) -> int:
    return len(reachable_node_ids(slp))


def is_canonical_dyadic(slp: SLP) -> bool:
    if slp.root < 0:
        return False
    root_len = slp.nodes[slp.root].length
    if not is_power_of_two(root_len):
        return False
    for u in reachable_node_ids(slp):
        node = slp.nodes[u]
        if node.op == "bit":
            if node.length != 1:
                return False
        else:
            llen = slp.nodes[node.left].length
            rlen = slp.nodes[node.right].length
            if llen != rlen or not is_power_of_two(llen):
                return False
    return True


def reflected_extension_slp(slp: SLP) -> SLP:
    """SLP for [w, 0, reverse(w), 0], length 2N+2, O(g) nodes."""
    b = SLP()

    def clone(u: int) -> int:
        node = slp.nodes[u]
        if node.op == "bit":
            return b.bit(node.bit)
        return b.cat(clone(node.left), clone(node.right))

    def rev(u: int) -> int:
        node = slp.nodes[u]
        if node.op == "bit":
            return b.bit(node.bit)
        return b.cat(rev(node.right), rev(node.left))

    w = clone(slp.root)
    rw = rev(slp.root)
    z = b.bit(0)
    body = b.cat(w, z)
    body = b.cat(body, rw)
    b.root = b.cat(body, z)
    return b


def dyadic_zero(height: int) -> SLP:
    if height < 0:
        raise ValueError("height must be nonnegative")
    b = SLP()
    cur = b.bit(0)
    for _ in range(height):
        cur = b.cat(cur, cur)
    b.root = cur
    return b


def dyadic_delta(height: int, pos: int) -> SLP:
    if height < 0:
        raise ValueError("height must be nonnegative")
    length = 1 << height
    if not (0 <= pos < length):
        raise IndexError(pos)
    b = SLP()
    if height == 0:
        b.root = b.bit(1 if pos == 0 else 0)
        return b
    z = b.bit(0)
    o = b.bit(1)
    zero_cache: Dict[int, int] = {0: z}

    def build_zero(h: int) -> int:
        if h in zero_cache:
            return zero_cache[h]
        zz = build_zero(h - 1)
        node = b.cat(zz, zz)
        zero_cache[h] = node
        return node

    def build(h: int, p: int, offset: int) -> int:
        if h == 0:
            return o if offset == p else z
        half = 1 << (h - 1)
        if p < offset + half:
            return b.cat(build(h - 1, p, offset), build_zero(h - 1))
        return b.cat(build_zero(h - 1), build(h - 1, p, offset + half))

    b.root = build(height, pos, 0)
    return b


def dyadic_periodic_pattern(height: int, pattern: Sequence[int]) -> SLP:
    p = len(pattern)
    if p <= 0 or not is_power_of_two(p):
        raise ValueError("pattern length must be a power of two")
    if height < p.bit_length() - 1:
        raise ValueError("height smaller than pattern height")
    b = SLP()
    rebuilt: Dict[int, int] = {}

    def clone_from(src: SLP, u: int) -> int:
        key = id(src), u
        if key in rebuilt:
            return rebuilt[key]
        node = src.nodes[u]
        if node.op == "bit":
            out = b.bit(node.bit)
        else:
            out = b.cat(clone_from(src, node.left), clone_from(src, node.right))
        rebuilt[key] = out
        return out

    tile = slp_from_word(pattern)
    cur = clone_from(tile, tile.root)
    for _ in range(height - (p.bit_length() - 1)):
        cur = b.cat(cur, cur)
    b.root = cur
    return b


# ---------------------------------------------------------------------------
# Exact bitmask evolution for ring/open/infinite/window reference
# ---------------------------------------------------------------------------


def mask_step(mask: int, rule: int, N: int, boundary: str) -> int:
    """One exact update of an N-cell bitmask under an affine rule."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if N <= 0:
        raise ValueError("N must be positive")
    full = (1 << N) - 1
    mask &= full
    if boundary == "ring":
        left = ((mask << 1) | (mask >> (N - 1))) & full
        right = (mask >> 1) | ((mask & 1) << (N - 1))
    elif boundary == "open":
        left = (mask << 1) & full
        right = mask >> 1
    else:
        raise ModelError(boundary)
    y = 0
    for d in polynomial_terms(rule):
        if d == 1:
            y ^= left
        elif d == 0:
            y ^= mask
        elif d == -1:
            y ^= right
        else:
            raise AssertionError(d)
    if rule_constant_term(rule):
        y ^= full
    return y & full


def evolve_mask(mask: int, rule: int, N: int, T: int, boundary: str) -> int:
    if T < 0:
        raise ValueError("time must be nonnegative")
    cur = mask & ((1 << N) - 1)
    for _ in range(T):
        cur = mask_step(cur, rule, N, boundary)
    return cur


def ring_bit(mask: int, N: int, rule: int, T: int, i: int) -> int:
    row = evolve_mask(mask, rule, N, T, "ring")
    return (row >> (i % N)) & 1


def open_bit(mask: int, N: int, rule: int, T: int, i: int) -> int:
    row = evolve_mask(mask, rule, N, T, "open")
    if 0 <= i < N:
        return (row >> i) & 1
    return 0


def _infinite_window(mask: int, N: int, rule: int, T: int, i: int) -> Tuple[int, int]:
    """Evolve an exact zero-background window large enough for target ``i``."""
    if T < 0:
        raise ValueError("time must be nonnegative")
    lo = min(0, i) - T - 2
    hi = max(N - 1, i) + T + 2
    width = hi - lo + 1
    init = (mask & ((1 << N) - 1)) << (-lo)
    cur = init & ((1 << width) - 1)
    for _ in range(T):
        cur = mask_step(cur, rule, width, "open")
    return cur, lo


def infinite_bit(mask: int, N: int, rule: int, T: int, i: int) -> int:
    row, lo = _infinite_window(mask, N, rule, T, i)
    idx = i - lo
    return (row >> idx) & 1


def padded_ring_bit(mask: int, N: int, M: int, rule: int, T: int, i: int) -> int:
    if M < N or M <= 0:
        raise ValueError("padding width must be >= N")
    row = evolve_mask(mask, rule, M, T, "ring")
    return (row >> (i % M)) & 1


def padded_open_bit(mask: int, N: int, M: int, rule: int, T: int, i: int) -> int:
    if M < N or M <= 0:
        raise ValueError("padding width must be >= N")
    row = evolve_mask(mask, rule, M, T, "open")
    if 0 <= i < M:
        return (row >> i) & 1
    return 0


def model_bit(
    mask: int,
    N: int,
    rule: int,
    T: int,
    i: int,
    model: str,
    M: Optional[int] = None,
) -> int:
    if model == "ring":
        return ring_bit(mask, N, rule, T, i)
    if model == "infinite":
        return infinite_bit(mask, N, rule, T, i)
    if model == "open":
        return open_bit(mask, N, rule, T, i)
    if model == "padded_ring":
        if M is None:
            raise ValueError("padded_ring requires M")
        return padded_ring_bit(mask, N, M, rule, T, i)
    if model == "padded_open":
        if M is None:
            raise ValueError("padded_open requires M")
        return padded_open_bit(mask, N, M, rule, T, i)
    raise ModelError(model)


# ---------------------------------------------------------------------------
# Exact ring polynomial exponentiation for arbitrary width N and binary T
# ---------------------------------------------------------------------------


def _poly_mul_cyclic(a: int, b: int, N: int) -> Tuple[int, int]:
    """Multiply GF(2) polynomials modulo S^N - 1.  Returns (product, xor_ops)."""
    mask = (1 << N) - 1
    res = 0
    x = a & mask
    xor_ops = 0
    while x:
        lsb = x & -x
        e = lsb.bit_length() - 1
        if e == 0:
            shifted = b
        else:
            shifted = ((b << e) | (b >> (N - e))) & mask
        res ^= shifted
        xor_ops += 1
        x ^= lsb
    return res & mask, xor_ops


def ring_poly_power(D: Sequence[int], T: int, N: int) -> Dict[str, Any]:
    """Exact support of p(S)^T in GF(2)[S]/(S^N - 1), binary T."""
    if N <= 0:
        raise ValueError("N must be positive")
    if T < 0:
        raise ValueError("time must be nonnegative")
    mask = (1 << N) - 1
    base = 0
    for d in D:
        base ^= 1 << (d % N)
    res = 1  # polynomial 1
    mults = 0
    xor_ops = 0
    tt = T
    while tt:
        if tt & 1:
            res, ops = _poly_mul_cyclic(res, base, N)
            mults += 1
            xor_ops += ops
        tt >>= 1
        if tt:
            base, ops = _poly_mul_cyclic(base, base, N)
            mults += 1
            xor_ops += ops
    support = tuple(i for i in range(N) if (res >> i) & 1)
    return {
        "support": support,
        "support_size": len(support),
        "polynomial_mask": res,
        "cyclotomic_multiplications": mults,
        "cyclic_xor_operations": xor_ops,
        "N": N,
        "T": T,
        "D": tuple(D),
        "raw_unfolded_terms": (0 if T > 0 and len(D) == 0 else len(D) ** T.bit_count()),
    }


def dyadic_high_bit_shortcut(D: Sequence[int], T: int, N: int) -> Optional[int]:
    """If N=2^H and |D| even / odd, collapse T to an effective low exponent.

    Returns None if the map is identically zero, otherwise an effective time
    T_eff such that p(S)^T == p(S)^T_eff on the dyadic ring.
    """
    if not is_power_of_two(N):
        raise ValueError("dyadic ring width required")
    H = N.bit_length() - 1
    m = len(D) & 1
    if (T >> H) != 0 and m == 0:
        return None
    return T & (N - 1) if H > 0 else 0


def ring_linear_bit_from_mask(mask: int, support: Sequence[int], N: int, target: int) -> int:
    out = 0
    for e in support:
        j = (target % N - e) % N
        out ^= (mask >> j) & 1
    return out


def predict_ring_slp(slp: SLP, rule: int, T: int, i: int) -> Dict[str, Any]:
    """Exact ring query for an arbitrary SLP using polynomial exponentiation."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if T < 0:
        raise ValueError("time must be nonnegative")
    N = slp.length
    D = polynomial_terms(linear_part_rule(rule))
    poly = ring_poly_power(D, T, N)
    linear_bit = 0
    queries = 0
    visits = 0
    for e in poly["support"]:
        j = (i % N - e) % N
        b, v = slp_query(slp, j)
        linear_bit ^= b
        queries += 1
        visits += v
    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": "ring",
        "rule": rule,
        "time": T,
        "target": i,
        "ring_width": N,
        "support_size": poly["support_size"],
        "xor_operations": max(0, poly["support_size"] - 1),
        "cyclotomic_multiplications": poly["cyclotomic_multiplications"],
        "cyclic_xor_operations": poly["cyclic_xor_operations"],
        "slp_queries": queries,
        "slp_node_visits": visits,
        "declared_memory_bits": (
            16 * poly["cyclotomic_multiplications"]
            + poly["support_size"] * max(1, ceil_log2(max(2, N)))
        ),
    }


def predict_ring_mask(mask: int, N: int, rule: int, T: int, i: int) -> Dict[str, Any]:
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    D = polynomial_terms(linear_part_rule(rule))
    poly = ring_poly_power(D, T, N)
    linear_bit = ring_linear_bit_from_mask(mask, poly["support"], N, i)
    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": "ring",
        "rule": rule,
        "time": T,
        "target": i,
        "ring_width": N,
        "support_size": poly["support_size"],
        "cyclotomic_multiplications": poly["cyclotomic_multiplications"],
        "cyclic_xor_operations": poly["cyclic_xor_operations"],
    }


# ---------------------------------------------------------------------------
# Exact infinite-line coefficients and queries
# ---------------------------------------------------------------------------


def coefficient_infinite(D: Sequence[int], T: int, x: int) -> int:
    """Coefficient of S^x in p(S)^T on the integer line (GF(2)).

    Parity DP over the carry c in {-1,0}; O(bitlen(T)+bitlen(|x|)) bit steps.
    """
    if T < 0:
        raise ValueError("time must be nonnegative")
    states: Dict[int, int] = {0: 1}
    L = max(T.bit_length(), abs(x).bit_length() + 2, 2) + 3
    sign = 1 if x < 0 else 0
    for r in range(L):
        Tb = (T >> r) & 1
        xb = (x >> r) & 1
        digits = D if Tb else (0,)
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


def coefficient_ring_dyadic(D: Sequence[int], T: int, x: int, N: int) -> int:
    """Coefficient of S^(x mod N) in p(S)^T mod (S^N - 1), N = 2^H."""
    if not is_power_of_two(N):
        raise ValueError("dyadic ring width required")
    H = N.bit_length() - 1
    m = len(D) & 1
    if (T >> H) != 0 and m == 0:
        return 0
    x_mod = x % N
    states: Dict[int, int] = {0: 1}
    for r in range(H):
        Tb = (T >> r) & 1
        xb = (x_mod >> r) & 1
        digits = D if Tb else (0,)
        nxt: Dict[int, int] = {}
        for c, v in states.items():
            for d in digits:
                if ((c + d - xb) & 1) == 0:
                    c2 = (c + d - xb) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ v
        states = {c: v for c, v in nxt.items() if v}
    total = 0
    for v in states.values():
        total ^= v
    return total


def closed_form_infinite(rule: int, T: int, x: int) -> int:
    """Independent closed forms for 7 additive rules (not Rule 150)."""
    if T < 0:
        raise ValueError("time must be nonnegative")
    if rule == 0:
        return 1 if (T == 0 and x == 0) else 0
    if rule == 60:
        if not (0 <= x <= T):
            return 0
        return 1 if (x & ~T) == 0 else 0
    if rule == 90:
        if x < -T or x > T:
            return 0
        diff = T - x
        if diff & 1:
            return 0
        s = diff // 2
        if not (0 <= s <= T):
            return 0
        return 1 if (s & ~T) == 0 else 0
    if rule == 102:
        if x > 0 or x < -T:
            return 0
        return 1 if ((-x) & ~T) == 0 else 0
    if rule == 170:
        return 1 if x == -T else 0
    if rule == 204:
        return 1 if x == 0 else 0
    if rule == 240:
        return 1 if x == T else 0
    raise ValueError(f"no independent closed form for rule {rule}")


def frobenius_support_infinite(
    D: Sequence[int],
    T: int,
    max_terms: int = 200000,
    max_updates: int = 20000000,
) -> Dict[str, Any]:
    """Exact support of p(S)^T on the integer line with parity cancellation."""
    if T < 0:
        raise ValueError("time must be nonnegative")
    support: Set[int] = {0}
    updates = 0
    max_support = 1
    bit_pos = 0
    tt = T
    while tt:
        if tt & 1:
            factor = [d << bit_pos for d in D]
            nxt: Set[int] = set()
            for e in support:
                for v in factor:
                    updates += 1
                    if updates > max_updates:
                        raise ResourceLimitError(f"term updates exceeded {max_updates}")
                    ne = e + v
                    if ne in nxt:
                        nxt.remove(ne)
                    else:
                        nxt.add(ne)
            support = nxt
            if len(support) > max_terms:
                raise ResourceLimitError(f"term support exceeded {max_terms}")
            max_support = max(max_support, len(support))
        tt >>= 1
        bit_pos += 1
    return {
        "support": tuple(sorted(support)),
        "support_size": len(support),
        "max_support": max_support,
        "term_updates": updates,
        "set_bits_processed": T.bit_count(),
    }


def predict_infinite_slp_terms(
    slp: SLP,
    rule: int,
    T: int,
    i: int,
    max_terms: int = 200000,
    max_updates: int = 20000000,
) -> Dict[str, Any]:
    """Exact infinite-line query for an arbitrary SLP by Frobenius terms."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    D = polynomial_terms(linear_part_rule(rule))
    N = slp.length
    data = frobenius_support_infinite(
        D, T, max_terms=max_terms, max_updates=max_updates
    )
    linear_bit = 0
    queries = 0
    visits = 0
    in_range = 0
    for x in data["support"]:
        j = i - x
        if not (0 <= j < N):
            continue
        in_range += 1
        b, v = slp_query(slp, j)
        linear_bit ^= b
        queries += 1
        visits += v
    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": "infinite",
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "support_size": data["support_size"],
        "terms_in_range": in_range,
        "term_updates": data["term_updates"],
        "slp_queries": queries,
        "slp_node_visits": visits,
        "xor_operations": max(0, in_range - 1),
        "declared_term_memory_bits": data["support_size"]
        * max(1, ceil_log2(max(2, N + 2 * max(1, T.bit_length())))),
    }


def predict_infinite_slp_cells(
    slp: SLP,
    rule: int,
    T: int,
    i: int,
    max_cells: int = 200000,
) -> Dict[str, Any]:
    """Exact infinite-line query by carry-DP coefficient per initial cell."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    D = polynomial_terms(linear_part_rule(rule))
    N = slp.length
    lo = max(0, i - T)
    hi = min(N - 1, i + T)
    if hi < lo:
        cells = 0
    else:
        cells = hi - lo + 1
    if cells > max_cells:
        raise ResourceLimitError(f"cell window {cells} exceeds cap {max_cells}")
    linear_bit = 0
    queries = 0
    visits = 0
    nonzero_coeffs = 0
    for j in range(lo, hi + 1):
        c = coefficient_infinite(D, T, i - j)
        if c:
            nonzero_coeffs += 1
            b, v = slp_query(slp, j)
            linear_bit ^= b
            queries += 1
            visits += v
    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": "infinite",
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "cell_window": cells,
        "nonzero_coefficients": nonzero_coeffs,
        "slp_queries": queries,
        "slp_node_visits": visits,
        "xor_operations": max(0, nonzero_coeffs - 1),
    }


# ---------------------------------------------------------------------------
# Exact open-boundary matrix exponentiation (all affine rules, binary T)
# ---------------------------------------------------------------------------


def gf2_mat_mul(A: Sequence[int], B: Sequence[int], size: int) -> Tuple[Tuple[int, ...], int]:
    rows: List[int] = []
    xor_ops = 0
    for i in range(size):
        row = 0
        x = A[i]
        while x:
            lsb = x & -x
            k = lsb.bit_length() - 1
            row ^= B[k]
            xor_ops += 1
            x ^= lsb
        rows.append(row)
    return tuple(rows), xor_ops


def gf2_mat_vec(A: Sequence[int], v: int, size: int) -> Tuple[int, int]:
    out = 0
    ops = 0
    for i in range(size):
        if (A[i] & v).bit_count() & 1:
            out |= 1 << i
        ops += 1
    return out, ops


def open_augmented_matrix(rule: int, N: int) -> Tuple[Tuple[int, ...], int]:
    """(N+1)x(N+1) GF(2) augmented transition matrix for an open block."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if N <= 0:
        raise ValueError("N must be positive")
    D = polynomial_terms(linear_part_rule(rule))
    e = rule_constant_term(rule)
    size = N + 1
    rows: List[int] = []
    for i in range(N):
        row = 0
        for d in D:
            j = i - d
            if 0 <= j < N:
                row ^= 1 << j
        if e:
            row ^= 1 << N
        rows.append(row)
    rows.append(1 << N)
    return tuple(rows), size


def open_matrix_power(rule: int, N: int, T: int) -> Dict[str, Any]:
    """Exact augmented transition matrix power M^T for binary T."""
    if T < 0:
        raise ValueError("time must be nonnegative")
    M, size = open_augmented_matrix(rule, N)
    res = tuple(1 << i for i in range(size))
    power = M
    mults = 0
    xor_ops = 0
    e = T
    while e:
        if e & 1:
            res, ops = gf2_mat_mul(res, power, size)
            mults += 1
            xor_ops += ops
        e >>= 1
        if e:
            power, ops = gf2_mat_mul(power, power, size)
            mults += 1
            xor_ops += ops
    return {
        "rows": res,
        "size": size,
        "matrix_multiplications": mults,
        "row_xor_operations": xor_ops,
        "declared_matrix_bits": size * size,
    }


def predict_open_matrix_mask(
    mask: int, N: int, rule: int, T: int, i: int
) -> Dict[str, Any]:
    """Exact open-block query for a bitmask row via augmented matrix power."""
    if not (0 <= i < N):
        # Fixed-zero boundary convention: outside the block is zero.
        return {
            "bit": 0,
            "model": "open",
            "rule": rule,
            "time": T,
            "target": i,
            "black_width": N,
            "matrix_multiplications": 0,
            "row_xor_operations": 0,
            "called_outside": True,
        }
    data = open_matrix_power(rule, N, T)
    v0 = (mask & ((1 << N) - 1)) | (1 << N)
    out, _ops = gf2_mat_vec(data["rows"], v0, data["size"])
    return {
        "bit": (out >> i) & 1,
        "model": "open",
        "rule": rule,
        "time": T,
        "target": i,
        "block_width": N,
        "matrix_multiplications": data["matrix_multiplications"],
        "row_xor_operations": data["row_xor_operations"],
        "declared_matrix_bits": data["declared_matrix_bits"],
        "called_outside": False,
    }


def predict_open_matrix_slp(
    slp: SLP, rule: int, T: int, i: int
) -> Dict[str, Any]:
    """Exact open-block query for an arbitrary SLP via augmented matrix power."""
    N = slp.length
    if not (0 <= i < N):
        return {
            "bit": 0,
            "model": "open",
            "rule": rule,
            "time": T,
            "target": i,
            "block_width": N,
            "slp_queries": 0,
            "slp_node_visits": 0,
            "called_outside": True,
        }
    data = open_matrix_power(rule, N, T)
    row = data["rows"][i]
    const_bit = (row >> N) & 1
    linear_mask = row & ((1 << N) - 1)
    linear_bit = 0
    queries = 0
    visits = 0
    x = linear_mask
    while x:
        lsb = x & -x
        j = lsb.bit_length() - 1
        b, v = slp_query(slp, j)
        linear_bit ^= b
        queries += 1
        visits += v
        x ^= lsb
    return {
        "bit": linear_bit ^ const_bit,
        "linear_bit": linear_bit,
        "affine_constant": const_bit,
        "model": "open",
        "rule": rule,
        "time": T,
        "target": i,
        "block_width": N,
        "matrix_multiplications": data["matrix_multiplications"],
        "row_xor_operations": data["row_xor_operations"],
        "declared_matrix_bits": data["declared_matrix_bits"],
        "slp_queries": queries,
        "slp_node_visits": visits,
        "called_outside": False,
    }


# ---------------------------------------------------------------------------
# Reflection reduction: open symmetric linear blocks <-> periodic ring of 2N+2
# ---------------------------------------------------------------------------


def reflected_block_mask(mask_N: int, N: int) -> int:
    """Bitmask of [w, 0, reverse(w), 0] in width M=2N+2."""
    M = 2 * N + 2
    out = mask_N & ((1 << N) - 1)
    w = mask_N & ((1 << N) - 1)
    for j in range(N):
        if (w >> j) & 1:
            out |= 1 << (2 * N - j)
    return out & ((1 << M) - 1)


def reflection_constant_mask(N: int) -> int:
    """Ext(ones_N) = positions 0..N-1 and N+1..2N set, boundary sites zero."""
    return reflected_block_mask((1 << N) - 1, N)


def reflection_bit(mask: int, N: int, rule: int, T: int, i: int) -> int:
    """Evolve [w,0,reverse(w),0] on ring M=2N+2 under the rule.

    For linear symmetric D this equals the open fixed-zero evolution on the
    block.  For affine rules the injection at every step is the nonuniform
    reflected constant mask Ext(ones_N), not the uniform all-ones vector.
    """
    if not (0 <= i < N):
        return 0
    M = 2 * N + 2
    block = reflected_block_mask(mask, N)
    c_mask = reflection_constant_mask(N) if rule_constant_term(rule) else 0
    linear_rule = linear_part_rule(rule)
    cur = block
    for _ in range(T):
        cur = mask_step(cur, linear_rule, M, "ring")
        if c_mask:
            cur ^= c_mask
    return (cur >> i) & 1


# ---------------------------------------------------------------------------
# Canonical dyadic 4x4 matrix contraction (ring or infinite model)
# ---------------------------------------------------------------------------

STATE_LIST: Tuple[Tuple[int, int], ...] = ((0, -1), (0, 0), (1, -1), (1, 0))
STATE_INDEX: Dict[Tuple[int, int], int] = {s: i for i, s in enumerate(STATE_LIST)}
START_STATE_INDEX = STATE_INDEX[(0, 0)]
MAT_IDENTITY: Tuple[int, ...] = (1, 2, 4, 8)
MAT_ZERO: Tuple[int, ...] = (0, 0, 0, 0)


def _dest_mask(
    D: Sequence[int], Tbit: int, i_bit: int, j_bit: int, b: int, c: int
) -> int:
    t = i_bit - j_bit - b
    xb = t & 1
    b2 = 1 if t < 0 else 0
    digits = D if Tbit else (0,)
    out = 0
    for d in digits:
        if ((c + d - xb) & 1) == 0:
            c2 = (c + d - xb) // 2
            if c2 in (-1, 0):
                out ^= 1 << STATE_INDEX[(b2, c2)]
    return out


def gf2_4x4_mul(A: Sequence[int], B: Sequence[int]) -> Tuple[Tuple[int, ...], int]:
    rows: List[int] = []
    ops = 0
    for i in range(4):
        row = 0
        x = A[i]
        while x:
            lsb = x & -x
            k = lsb.bit_length() - 1
            row ^= B[k]
            ops += 1
            x ^= lsb
        rows.append(row)
    return tuple(rows), ops


def gf2_4x4_vec(A: Sequence[int], v: int) -> int:
    out = 0
    for i in range(4):
        if (A[i] & v).bit_count() & 1:
            out |= 1 << i
    return out


def _low_transitions(
    D: Sequence[int], T: int, i: int, height: int
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    lows: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    for r in range(height):
        ib = (i >> r) & 1
        tb = (T >> r) & 1
        pair: List[Tuple[int, ...]] = []
        for jb in (0, 1):
            rows = [
                _dest_mask(D, tb, ib, jb, b, c) for (b, c) in STATE_LIST
            ]
            pair.append(tuple(rows))
        lows.append((pair[0], pair[1]))
    return lows


def _infinite_accept_mask(
    D: Sequence[int], T: int, i: int, height: int
) -> Tuple[int, int]:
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
        tb = (T >> r) & 1
        rows = tuple(_dest_mask(D, tb, ib, 0, b, c) for (b, c) in STATE_LIST)
        v = gf2_4x4_vec(rows, v)
    return v, L - height


def predict_dyadic(slp: SLP, rule: int, T: int, i: int, model: str = "ring") -> Dict[str, Any]:
    """Exact O(g+H+log T) 4x4 GF(2) contraction for canonical dyadic SLPs.

    Supported models: ring (root length N=2^H, cyclic wrap) and infinite
    (zero background, any target i).  Not defined for fixed-zero open blocks.
    """
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if model not in ("ring", "infinite"):
        raise ModelError(f"dyadic contraction supports ring/infinite, not {model}")
    if not is_canonical_dyadic(slp):
        raise ValueError("grammar is not canonical dyadic")
    if T < 0:
        raise ValueError("time must be nonnegative")
    N = slp.length
    H = N.bit_length() - 1
    D = polynomial_terms(linear_part_rule(rule))

    lows: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    accept_mask = 0
    high_levels = 0
    shortcut_zero = False
    if model == "ring":
        i_eff = i % N
        m = len(D) & 1
        high_factor = 1 if (m == 1 or (T >> H) == 0) else 0
        if high_factor == 0:
            shortcut_zero = True
        else:
            lows = _low_transitions(D, T, i_eff, H)
            accept_mask = 0b1111
    else:
        lows = _low_transitions(D, T, i, H)
        accept_mask, high_levels = _infinite_accept_mask(D, T, i, H)
        shortcut_zero = accept_mask == 0

    node_evals = 0
    matrix_muls = 0
    row_xor_ops = 0
    if shortcut_zero:
        linear_bit = 0
    else:
        reachable = reachable_node_ids(slp)
        mats: Dict[int, Tuple[int, ...]] = {}
        for u in reachable:
            node = slp.nodes[u]
            if node.op == "bit":
                mats[u] = MAT_IDENTITY if node.bit else MAT_ZERO
                node_evals += 1
            else:
                level = node.length.bit_length() - 1
                if node.length != (1 << level):
                    raise ValueError("non-power-of-two node in dyadic grammar")
                if (
                    slp.nodes[node.left].length != (1 << (level - 1))
                    or slp.nodes[node.right].length != (1 << (level - 1))
                ):
                    raise ValueError("canonical dyadic split violation")
                A0, A1 = lows[level - 1]
                ML = mats[node.left]
                MR = mats[node.right]
                X, ops1 = gf2_4x4_mul(ML, A0)
                Y, ops2 = gf2_4x4_mul(MR, A1)
                matrix_muls += 2
                row_xor_ops += ops1 + ops2
                mats[u] = tuple(X[r] ^ Y[r] for r in range(4))
                row_xor_ops += 4
                node_evals += 1
        M_root = mats[slp.root]
        linear_bit = (M_root[START_STATE_INDEX] & accept_mask).bit_count() & 1

    affine_const = affine_accumulation(T, D) if rule_constant_term(rule) else 0
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "height": H,
        "grammar_reachable_nodes": slp_reachable_count(slp),
        "node_evaluations": node_evals,
        "matrix_multiplications": matrix_muls,
        "row_xor_operations": row_xor_ops,
        "high_levels_processed": high_levels,
        "shortcut_zero": shortcut_zero,
        "declared_memory_bits": 16 * node_evals + 32 * (2 * H + 1) + 16,
    }


# ---------------------------------------------------------------------------
# Exact periodic-row reduction (known period dividing N), binary T
# ---------------------------------------------------------------------------


def periodic_row_formula(
    pattern: Sequence[int], rule: int, T: int, i: int
) -> Dict[str, Any]:
    """Exact evolution of a p-periodic row under an affine rule, binary T."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    p = len(pattern)
    if p <= 0:
        raise ValueError("empty pattern")
    D = polynomial_terms(linear_part_rule(rule))
    e = rule_constant_term(rule)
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
    rows.append(const_col)
    M = tuple(rows)
    res = tuple(1 << r for r in range(size))
    power = M
    ebits = T
    mults = 0
    xor_ops = 0
    while ebits:
        if ebits & 1:
            res, ops = gf2_mat_mul(res, power, size)
            mults += 1
            xor_ops += ops
        ebits >>= 1
        if ebits:
            power, ops = gf2_mat_mul(power, power, size)
            mults += 1
            xor_ops += ops
    init_vec = const_col
    for j, bit in enumerate(pattern):
        if int(bit) & 1:
            init_vec |= 1 << j
    final_vec, _ = gf2_mat_vec(res, init_vec, size)
    return {
        "bit": (final_vec >> (i % p)) & 1,
        "pattern": tuple(int(b) & 1 for b in pattern),
        "period": p,
        "rule": rule,
        "time": T,
        "target": i,
        "matrix_dimension": size,
        "matrix_multiplications": mults,
        "row_xor_operations": xor_ops,
        "declared_matrix_bits": size * size,
    }


def periodic_row_bruteforce(pattern: Sequence[int], rule: int, T: int) -> Tuple[int, ...]:
    mask = 0
    for j, b in enumerate(pattern):
        if int(b) & 1:
            mask |= 1 << j
    row = evolve_mask(mask, rule, len(pattern), T, "ring")
    return tuple((row >> j) & 1 for j in range(len(pattern)))


# ---------------------------------------------------------------------------
# Bitmask / word utilities
# ---------------------------------------------------------------------------


def word_to_mask(word: Sequence[int]) -> int:
    mask = 0
    for j, b in enumerate(word):
        if int(b) & 1:
            mask |= 1 << j
    return mask


def mask_to_word(mask: int, N: int) -> Tuple[int, ...]:
    return tuple((mask >> j) & 1 for j in range(N))


def reflected_block_word(word: Sequence[int]) -> Tuple[int, ...]:
    return tuple(int(b) & 1 for b in word) + (0,) + tuple(
        int(b) & 1 for b in reversed(word)
    ) + (0,)
