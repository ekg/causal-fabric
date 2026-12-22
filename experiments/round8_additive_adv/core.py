"""Fresh exact primitives for the Round-8 lane A5 adversarial audit.

This module is an independent implementation (it does not import any sibling
Round-7/8 experimental module).  All arithmetic is exact integer, Boolean or
GF(2); no floating point, random sampling or wall-clock timing is used.

Geometry/rule conventions
-------------------------
``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1``.

An affine radius-one rule has
``f(l,c,h) = A*l XOR B*c XOR C*h XOR E``.  Its linear part is the additive
rule with the same ``(A,B,C)`` and ``E=0``.  With
``p(S) = sum_{d in D} S^d``, one step is
``y_i = XOR_{d in D} x_{i-d} + E``; the mapping from the calibration
neighbours is ``d=-1`` for the right neighbour ``h = x_{i+1}``, ``d=0`` for
the centre, and ``d=1`` for the left neighbour ``l = x_{i-1}``.

Boundary models
---------------
* ``ring``: finite periodic ring of width ``N`` (indices mod N).
* ``infinite``: infinite line, initial row supported on ``[0,N)`` and zero
  outside, local rule applied everywhere.
* ``open``: finite block ``[0,N)`` with cells outside fixed to zero at every
  step (absorbing zero boundary).

An SLP is a hash-consed binary-concatenation straight-line program with
terminal nodes (one bit, length 1) and ordered concatenation nodes
(``cat(a,b)``, length ``len(a)+len(b)``) referencing earlier nodes.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


class ResourceLimitError(RuntimeError):
    """Raised when an explicitly capped exact computation exceeds its cap."""


class NotAffineRuleError(ValueError):
    """Raised when an affine-only routine is called for a nonlinear rule."""


class ModelError(ValueError):
    """Raised for an unsupported boundary model."""


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Rule classification (fresh computation from the 8-bit truth table)
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def affine_coefficients(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return (A,B,C,E) iff ``rule`` is affine, else None."""
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                want = (a * left) ^ (b * center) ^ (c * right) ^ e
                if rule_bit(rule, left, center, right) != want:
                    return None
    return (a, b, c, e)


AFFINE_RULES: Tuple[int, ...] = tuple(
    r for r in range(256) if affine_coefficients(r) is not None
)
ADDITIVE_RULES: Tuple[int, ...] = tuple(
    r for r in AFFINE_RULES if affine_coefficients(r)[3] == 0
)


def is_affine_rule(rule: int) -> bool:
    return affine_coefficients(rule) is not None


def polynomial_terms(rule: int) -> Tuple[int, ...]:
    """Return D subset {-1,0,1} with y_i = XOR_{d in D} x_{i-d}."""
    coeff = affine_coefficients(rule)
    if coeff is None:
        raise NotAffineRuleError(rule)
    a, b, c, _e = coeff
    terms: List[int] = []
    if c:
        terms.append(-1)
    if b:
        terms.append(0)
    if a:
        terms.append(1)
    return tuple(sorted(terms))


def affine_constant_bit(rule: int, T: int, D: Sequence[int]) -> int:
    """Uniform affine constant after T steps on ring/infinite line."""
    if affine_coefficients(rule)[3] == 0 or T == 0:
        return 0
    m = len(D) & 1
    return 1 if m == 0 else (T & 1)


# ---------------------------------------------------------------------------
# Straight-line programs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "bit" or "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP:
    """Hash-consed binary-concatenation SLP."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._index: Dict[Tuple[Any, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, value: int) -> int:
        value = int(value) & 1
        if value in self._bits:
            return self._bits[value]
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "bit", 1, bit=value))
        self._bits[value] = nid
        return nid

    def cat(self, left: int, right: int) -> int:
        if not (0 <= left < len(self.nodes) and 0 <= right < len(self.nodes)):
            raise ValueError("cat children must exist and precede the parent")
        key = ("cat", left, right)
        if key in self._index:
            return self._index[key]
        nid = len(self.nodes)
        length = self.nodes[left].length + self.nodes[right].length
        self.nodes.append(SLPNode(nid, "cat", length, left=left, right=right))
        self._index[key] = nid
        return nid

    @property
    def length(self) -> int:
        if self.root < 0:
            return 0
        return self.nodes[self.root].length

    def reachable(self) -> List[int]:
        if self.root < 0:
            return []
        seen = set()
        stack = [self.root]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            node = self.nodes[u]
            if node.op == "cat":
                stack.append(node.left)
                stack.append(node.right)
        return sorted(seen)

    def expand(self, max_len: int = 1_000_000) -> Tuple[int, ...]:
        if self.root < 0:
            raise ValueError("empty SLP")
        if self.length > max_len:
            raise ResourceLimitError(
                f"expansion length {self.length} exceeds cap {max_len}"
            )
        memo: Dict[int, Tuple[int, ...]] = {}

        def rec(u: int) -> Tuple[int, ...]:
            if u in memo:
                return memo[u]
            node = self.nodes[u]
            out = (node.bit,) if node.op == "bit" else rec(node.left) + rec(node.right)
            memo[u] = out
            return out

        return rec(self.root)

    def access(self, pos: int) -> Tuple[int, int]:
        if self.root < 0:
            raise ValueError("empty SLP")
        if not (0 <= pos < self.length):
            raise IndexError(pos)
        u = self.root
        p = pos
        visits = 0
        while True:
            visits += 1
            node = self.nodes[u]
            if node.op == "bit":
                return node.bit, visits
            left_len = self.nodes[node.left].length
            if p < left_len:
                u = node.left
            else:
                p -= left_len
                u = node.right

    def depth_map(self) -> Dict[int, int]:
        depths: Dict[int, int] = {}
        for u in self.reachable():
            node = self.nodes[u]
            if node.op == "bit":
                depths[u] = 1
            else:
                depths[u] = 1 + max(depths[node.left], depths[node.right])
        return depths

    def depth(self) -> int:
        if self.root < 0:
            return 0
        return self.depth_map()[self.root]

    def canonical_dyadic(self) -> bool:
        if self.root < 0:
            return False
        root_len = self.nodes[self.root].length
        if root_len <= 0 or (root_len & (root_len - 1)) != 0:
            return False
        for u in self.reachable():
            node = self.nodes[u]
            if node.op == "bit":
                if node.length != 1:
                    return False
            else:
                llen = self.nodes[node.left].length
                rlen = self.nodes[node.right].length
                if llen != rlen or llen <= 0 or (llen & (llen - 1)) != 0:
                    return False
        return True

    def root_height(self) -> Optional[int]:
        n = self.length
        if n <= 0 or (n & (n - 1)) != 0:
            return None
        return n.bit_length() - 1


def slp_from_word(word: Sequence[int]) -> SLP:
    """Balanced split-by-half builder (canonical dyadic iff len is 2^H)."""
    if len(word) == 0:
        raise ValueError("empty word")
    slp = SLP()

    def rec(seq: Tuple[int, ...]) -> int:
        if len(seq) == 1:
            return slp.bit(seq[0])
        mid = len(seq) // 2
        return slp.cat(rec(seq[:mid]), rec(seq[mid:]))

    slp.root = rec(tuple(int(b) & 1 for b in word))
    return slp


def slp_left_fold(word: Sequence[int]) -> SLP:
    if len(word) == 0:
        raise ValueError("empty word")
    slp = SLP()
    cur = slp.bit(word[0])
    for value in word[1:]:
        cur = slp.cat(cur, slp.bit(value))
    slp.root = cur
    return slp


def slp_balanced_nondyadic(word: Sequence[int]) -> SLP:
    """Depth-O(log N) grammar whose splits are deliberately unaligned.

    For lengths >= 4 the split is ``n//2 - 1`` versus the rest, so on a
    power-of-two root the children are not equal power-of-two halves.  This is
    a concrete balanced-but-not-canonical-dyadic grammar.
    """
    if len(word) == 0:
        raise ValueError("empty word")
    slp = SLP()

    def rec(seq: Tuple[int, ...]) -> int:
        n = len(seq)
        if n == 1:
            return slp.bit(seq[0])
        if n >= 4 and (n & (n - 1)) == 0:
            mid = n // 2 - 1
        else:
            mid = n // 2
        return slp.cat(rec(seq[:mid]), rec(seq[mid:]))

    slp.root = rec(tuple(int(b) & 1 for b in word))
    return slp


def slp_dyadic_zero(height: int) -> SLP:
    if height < 0:
        raise ValueError("height must be nonnegative")
    slp = SLP()
    cur = slp.bit(0)
    for _ in range(height):
        cur = slp.cat(cur, cur)
    slp.root = cur
    return slp


def slp_dyadic_constant(height: int, value: int) -> SLP:
    if height < 0:
        raise ValueError("height must be nonnegative")
    slp = SLP()
    cur = slp.bit(value)
    for _ in range(height):
        cur = slp.cat(cur, cur)
    slp.root = cur
    return slp


def slp_dyadic_delta(height: int, pos: int) -> SLP:
    if height < 0:
        raise ValueError("height must be nonnegative")
    length = 1 << height
    if not (0 <= pos < length):
        raise IndexError(pos)
    slp = SLP()
    if height == 0:
        slp.root = slp.bit(1 if pos == 0 else 0)
        return slp
    zero = slp.bit(0)
    one = slp.bit(1)
    zero_cache: Dict[int, int] = {0: zero}

    def zero_of(h: int) -> int:
        if h not in zero_cache:
            zero_cache[h] = slp.cat(zero_of(h - 1), zero_of(h - 1))
        return zero_cache[h]

    def build(h: int, offset: int) -> int:
        if h == 0:
            return one if offset == pos else zero
        half = 1 << (h - 1)
        if pos < offset + half:
            return slp.cat(build(h - 1, offset), zero_of(h - 1))
        return slp.cat(zero_of(h - 1), build(h - 1, offset + half))

    slp.root = build(height, 0)
    return slp


def _zero_of_length(slp: SLP, length: int) -> int:
    """Build a zero word of exact length using O(log length) nodes."""
    if length <= 0:
        raise ValueError("zero length must be positive")
    zero = slp.bit(0)
    powers: Dict[int, int] = {0: zero}

    def pow_zero(h: int) -> int:
        if h not in powers:
            powers[h] = slp.cat(pow_zero(h - 1), pow_zero(h - 1))
        return powers[h]

    nodes: List[int] = []
    bit = 0
    rem = length
    while rem:
        if rem & 1:
            nodes.append(pow_zero(bit))
        rem >>= 1
        bit += 1
    cur = nodes[-1]
    for u in reversed(nodes[:-1]):
        cur = slp.cat(cur, u)
    return cur


def slp_fibonacci_padded(k: int) -> SLP:
    """SLP for Fibonacci word F_k (F_1='0', F_2='01') padded with zeros to 2^H.

    The unpadded grammar has O(k) hash-consed nodes; padding adds O(log N)
    nodes.  Returns the SLP; ``slp.length == 2^H`` is the next power of two
    of ``len(F_k)``.
    """
    if k < 1:
        raise ValueError("k must be >= 1")
    slp = SLP()
    b0 = slp.bit(0)
    b1 = slp.bit(1)
    if k == 1:
        fib, fib_len = b0, 1
    elif k == 2:
        fib, fib_len = slp.cat(b0, b1), 2
    else:
        prev2, len2 = b0, 1  # F_1
        prev1, len1 = slp.cat(b0, b1), 2  # F_2
        for _ in range(3, k + 1):
            cur = slp.cat(prev1, prev2)
            prev2, prev1 = prev1, cur
            len2, len1 = len1, len1 + len2
        fib, fib_len = prev1, len1
    target = 1 << (fib_len - 1).bit_length()
    pad_len = target - fib_len
    slp.root = slp.cat(fib, _zero_of_length(slp, pad_len)) if pad_len else fib
    return slp


def program_bits(slp: SLP) -> Dict[str, Any]:
    """Declared R6-style serialization (terminal 3 bits, cat 2+2R, ref R, header)."""
    reach = slp.reachable()
    g = max(1, len(reach))
    ref = max(1, ceil_log2(g))
    node_bits = 0
    terminals = 0
    cats = 0
    for u in reach:
        node = slp.nodes[u]
        if node.op == "bit":
            terminals += 1
            node_bits += 3
        else:
            cats += 1
            node_bits += 2 + 2 * ref
    length = slp.length
    header = ceil_log2(length + 1) if length > 0 else 0
    total = node_bits + ref + header
    return {
        "reachable_nodes": len(reach),
        "terminal_nodes": terminals,
        "cat_nodes": cats,
        "ref_bits": ref,
        "node_bits": node_bits,
        "length_header_bits": header,
        "program_bits": total,
        "expanded_length": length,
        "explicit_bits": length,
    }


def distinct_aligned_dyadic_blocks(word: Sequence[int]) -> Dict[str, Any]:
    """Count distinct dyadic-aligned blocks at every level of a 2^H word.

    A canonical dyadic grammar must create one hash-consed node per distinct
    aligned block content (two nodes for equal content can be merged), so the
    total is the exact minimum node count of a canonical dyadic grammar for
    this word.
    """
    n = len(word)
    if n <= 0 or (n & (n - 1)) != 0:
        raise ValueError("word length must be a power of two")
    by_level: Dict[str, int] = {}
    total = 0
    length = 1
    while length <= n:
        blocks = {
            tuple(word[start : start + length]) for start in range(0, n, length)
        }
        by_level[str(length)] = len(blocks)
        total += len(blocks)
        length <<= 1
    return {
        "word_length": n,
        "height": n.bit_length() - 1,
        "by_block_length": by_level,
        "total_distinct_aligned_blocks": total,
    }


def occurrence_offset_counts(slp: SLP, max_occurrences: int = 200_000) -> Dict[str, Any]:
    """Enumerate ``(node_id, offset)`` pairs in the expanded parse tree.

    The offset is the absolute starting position of that node occurrence.
    """
    if slp.root < 0:
        return {"pairs": 0, "nodes": 0, "per_node": {}, "limit_hit": False}
    counts: Dict[int, set] = {}
    stack = [(slp.root, 0)]
    seen_pairs = 0
    while stack:
        u, offset = stack.pop()
        seen_pairs += 1
        if seen_pairs > max_occurrences:
            return {
                "pairs": seen_pairs,
                "nodes": len(counts),
                "per_node": {str(k): len(v) for k, v in counts.items()},
                "limit_hit": True,
            }
        counts.setdefault(u, set()).add(offset)
        node = slp.nodes[u]
        if node.op == "cat":
            left_node = slp.nodes[node.left]
            stack.append((node.right, offset + left_node.length))
            stack.append((node.left, offset))
    return {
        "pairs": sum(len(v) for v in counts.values()),
        "nodes": len(counts),
        "per_node": {str(k): len(v) for k, v in sorted(counts.items())},
        "limit_hit": False,
    }


def enumerate_hashconsed_slps(g_max: int):
    """Enumerate small hash-consed reachable SLPs with root = last node.

    Nodes are in topological order and unique; at most one terminal of each
    bit and at most one cat node per ordered child pair.  Every node is
    reachable from the last node.  This is a declared bounded enumeration
    class, not all possible grammar encodings.
    """
    for g in range(1, g_max + 1):
        rules: List[SLPNode] = []
        used_bits: set = set()
        used_pairs: set = set()

        def rec(i: int):
            if i == g:
                slp = SLP()
                slp.nodes = list(rules)
                slp.root = g - 1
                if len(slp.reachable()) != g:
                    return
                yield slp
                return
            options: List[Tuple[str, Any]] = []
            # Terminal nodes occupy a prefix of the node list and their bits
            # are ordered 0 then 1; this matches the declared canonical
            # enumeration class and removes duplicate encodings of one DAG.
            terminals_only_so_far = all(n.op == "bit" for n in rules)
            # Terminal prefix, ordered 0 < 1.  A grammar using only terminal 1
            # is allowed; a terminal bit 0 may not follow terminal 1.
            if terminals_only_so_far and 0 not in used_bits and 1 not in used_bits:
                options.append(("bit", 0))
            if terminals_only_so_far and 1 not in used_bits:
                options.append(("bit", 1))
            for a in range(i):
                for b in range(i):
                    if (a, b) not in used_pairs:
                        options.append(("cat", (a, b)))
            for op, arg in options:
                if op == "bit":
                    used_bits.add(arg)
                    rules.append(SLPNode(i, "bit", 1, bit=arg))
                    yield from rec(i + 1)
                    rules.pop()
                    used_bits.remove(arg)
                else:
                    a, b = arg
                    used_pairs.add(arg)
                    rules.append(
                        SLPNode(
                            i,
                            "cat",
                            rules[a].length + rules[b].length,
                            left=a,
                            right=b,
                        )
                    )
                    yield from rec(i + 1)
                    rules.pop()
                    used_pairs.remove(arg)

        yield from rec(0)


# ---------------------------------------------------------------------------
# Brute-force exact CA evolution
# ---------------------------------------------------------------------------


def evolve_ring(rule: int, word: Sequence[int], T: int) -> Tuple[int, ...]:
    if T < 0:
        raise ValueError("T must be nonnegative")
    n = len(word)
    arr = [int(b) & 1 for b in word]
    for _ in range(T):
        arr = [
            rule_bit(rule, arr[(i - 1) % n], arr[i], arr[(i + 1) % n])
            for i in range(n)
        ]
    return tuple(arr)


def evolve_open(rule: int, word: Sequence[int], T: int) -> Tuple[int, ...]:
    if T < 0:
        raise ValueError("T must be nonnegative")
    n = len(word)
    arr = [int(b) & 1 for b in word]
    for _ in range(T):
        nxt = []
        for i in range(n):
            left = arr[i - 1] if i > 0 else 0
            right = arr[i + 1] if i + 1 < n else 0
            nxt.append(rule_bit(rule, left, arr[i], right))
        arr = nxt
    return tuple(arr)


def evolve_infinite_window(
    rule: int, word: Sequence[int], T: int, lo: int, hi: int
) -> Tuple[int, ...]:
    """Exact values at final positions ``lo..hi`` on the infinite zero-bg line."""
    if T < 0:
        raise ValueError("T must be nonnegative")
    if hi < lo:
        return ()
    n = len(word)
    init_lo = lo - T
    init_hi = hi + T
    arr = [int(word[x]) if 0 <= x < n else 0 for x in range(init_lo, init_hi + 1)]
    for _ in range(T):
        arr = [
            rule_bit(rule, arr[k - 1], arr[k], arr[k + 1])
            for k in range(1, len(arr) - 1)
        ]
    # After T steps arr[0] is final position init_lo + T == lo
    return tuple(arr[: hi - lo + 1])


def query_brute(
    rule: int, word: Sequence[int], T: int, i: int, model: str
) -> int:
    n = len(word)
    if model == "ring":
        return evolve_ring(rule, word, T)[i % n]
    if model == "open":
        if not (0 <= i < n):
            return 0
        return evolve_open(rule, word, T)[i]
    if model == "infinite":
        return evolve_infinite_window(rule, word, T, i, i)[0]
    raise ModelError(model)


# ---------------------------------------------------------------------------
# Exact Frobenius support and scalar coefficient automata
# ---------------------------------------------------------------------------


def frobenius_support(
    D: Sequence[int],
    T: int,
    modulus: Optional[int] = None,
    max_terms: int = 100_000,
    max_updates: int = 5_000_000,
) -> Dict[int, int]:
    """Support of p(S)^T as parity dictionary, optionally modulo ``modulus``.

    Raises ResourceLimitError when an explicit cap is exceeded.
    """
    if T < 0:
        raise ValueError("T must be nonnegative")
    support: Dict[int, int] = {0: 1}
    updates = 0
    bit = 0
    t = T
    while t:
        if t & 1:
            nxt: Dict[int, int] = {}
            for exp in support:
                for d in D:
                    e2 = exp + d * (1 << bit)
                    if modulus is not None:
                        e2 %= modulus
                    updates += 1
                    if updates > max_updates:
                        raise ResourceLimitError("max_updates exceeded")
                    nxt[e2] = nxt.get(e2, 0) ^ 1
            support = {e: v for e, v in nxt.items() if v}
            if len(support) > max_terms:
                raise ResourceLimitError("max_terms exceeded")
        t >>= 1
        bit += 1
    return support


def scalar_coefficient_ring_dyadic(
    D: Sequence[int], T: int, x: int, N: int
) -> int:
    """Coefficient of exponent x mod N in p(S)^T for dyadic N=2^H."""
    if N <= 0 or (N & (N - 1)) != 0:
        raise ValueError("dyadic-ring coefficient requires N=2^H")
    H = N.bit_length() - 1
    xr = x % N
    states: Dict[int, int] = {0: 1}  # carry -> parity
    for r in range(H):
        xbit = (xr >> r) & 1
        Tbit = (T >> r) & 1
        digits = D if Tbit else (0,)
        nxt: Dict[int, int] = {}
        for c, val in states.items():
            if not val:
                continue
            for d in digits:
                if ((c + d - xbit) & 1) == 0:
                    c2 = (c + d - xbit) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ val
        states = {c: v for c, v in nxt.items() if v}
    coeff = sum(states.values()) & 1
    if len(D) % 2 == 0 and (T >> H) != 0:
        coeff = 0
    return coeff


def scalar_coefficient_infinite(D: Sequence[int], T: int, x: int) -> int:
    """Coefficient of exponent x in p(S)^T on the integer line."""
    L = max(T.bit_length(), abs(x).bit_length(), 1) + 3
    states: Dict[int, int] = {0: 1}
    for r in range(L):
        xbit = (x >> r) & 1  # Python negative shifts give two's-complement bits
        Tbit = (T >> r) & 1
        digits = D if Tbit else (0,)
        nxt: Dict[int, int] = {}
        for c, val in states.items():
            if not val:
                continue
            for d in digits:
                if ((c + d - xbit) & 1) == 0:
                    c2 = (c + d - xbit) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ val
        states = {c: v for c, v in nxt.items() if v}
    target = -1 if x < 0 else 0
    return states.get(target, 0) & 1


def support_output_from_support(
    support: Sequence[int],
    word: Sequence[int],
    i: int,
    model: str,
) -> int:
    """XOR word at ``i - exponent`` over support entries (without affine const)."""
    n = len(word)
    out = 0
    if model == "ring":
        for exp in support:
            out ^= int(word[(i - exp) % n])
    elif model == "infinite":
        for exp in support:
            pos = i - exp
            if 0 <= pos < n:
                out ^= int(word[pos])
    else:
        raise ModelError(model)
    return out


def predict_terms(
    slp: SLP,
    rule: int,
    T: int,
    i: int,
    model: str,
    max_len: int = 200_000,
    max_terms: int = 50_000,
    max_updates: int = 2_000_000,
) -> Dict[str, Any]:
    """Independent exact Frobenius-term baseline on an SLP row."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if model not in ("ring", "infinite"):
        raise ModelError(model)
    D = polynomial_terms(rule)
    N = slp.length
    support = frobenius_support(
        D,
        T,
        modulus=N if model == "ring" else None,
        max_terms=max_terms,
        max_updates=max_updates,
    )
    word = slp.expand(max_len=max_len)
    linear = support_output_from_support(tuple(sorted(support)), word, i, model)
    const = affine_constant_bit(rule, T, D)
    return {
        "bit": linear ^ const,
        "linear_bit": linear,
        "affine_constant": const,
        "support_size": len(support),
        "support_offsets": tuple(sorted(support)),
        "slp_point_queries": len(support),
    }


# ---------------------------------------------------------------------------
# Independent 4-state dyadic matrix contraction (fresh convention)
# ---------------------------------------------------------------------------
#
# State = (borrow b in {0,1}, carry c in {-1,0}).  For a block of height h at
# an aligned dyadic position, M[p] is a 4-bit mask of destination states q
# from source state p, summing (mod 2) over all 1-bits of the block at
# positions whose low h bits drive p -> q.  Matrices are composed with
# row-source GF(2) multiplication.

STATES: Tuple[Tuple[int, int], ...] = (
    (0, -1),
    (0, 0),
    (1, -1),
    (1, 0),
)
STATE_INDEX: Dict[Tuple[int, int], int] = {s: i for i, s in enumerate(STATES)}
START_STATE = STATE_INDEX[(0, 0)]
MAT_IDENTITY: Tuple[int, ...] = (1, 2, 4, 8)
MAT_ZERO: Tuple[int, ...] = (0, 0, 0, 0)


def gf2_mat_mul(A: Sequence[int], B: Sequence[int]) -> Tuple[int, ...]:
    out = [0, 0, 0, 0]
    for p in range(4):
        row = A[p]
        acc = 0
        for q in range(4):
            if (row >> q) & 1:
                acc ^= B[q]
        out[p] = acc
    return tuple(out)


def _low_transition_rows(
    D: Sequence[int], Tbit: int, ibit: int, jbit: int
) -> Tuple[int, ...]:
    rows = [0, 0, 0, 0]
    digits = D if Tbit else (0,)
    for p, (b, c) in enumerate(STATES):
        t = ibit - jbit - b
        xbit = t & 1
        b2 = 1 if t < 0 else 0
        row = 0
        for d in digits:
            if ((c + d - xbit) & 1) == 0:
                c2 = (c + d - xbit) // 2
                if c2 in (-1, 0):
                    row ^= 1 << STATE_INDEX[(b2, c2)]
        rows[p] = row
    return tuple(rows)


def build_low_transitions(
    D: Sequence[int], T: int, i: int, height: int
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    levels = []
    for r in range(height):
        ibit = (i >> r) & 1
        Tbit = (T >> r) & 1
        levels.append(
            (
                _low_transition_rows(D, Tbit, ibit, 0),
                _low_transition_rows(D, Tbit, ibit, 1),
            )
        )
    return levels


def _accept_vector_infinite(D: Sequence[int], T: int, i: int, height: int) -> Tuple[int, int]:
    """Preimage over high bits of the final-state acceptance predicate.

    Returns ``(vector_mask, high_levels)`` where bit p is the parity of final
    accepting states reachable from state p after the low ``height`` bits and
    all higher bits at which ``j=0``.
    """
    L = max(
        height,
        T.bit_length() + 1,
        (abs(i) + (1 << height)).bit_length() + 1,
        2,
    ) + 4
    acc = 0
    for p, (b, c) in enumerate(STATES):
        sign = 1 if i < 0 else b
        if c == -sign:
            acc |= 1 << p
    v = acc
    for r in range(L - 1, height - 1, -1):
        ibit = (i >> r) & 1
        Tbit = (T >> r) & 1
        A = _low_transition_rows(D, Tbit, ibit, 0)
        nxt = 0
        for p in range(4):
            if (A[p] & v).bit_count() & 1:
                nxt |= 1 << p
        v = nxt
    return v, L - height


def dyadic_query(
    slp: SLP,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
) -> Dict[str, Any]:
    """Fresh exact 4-state matrix contraction for canonical dyadic grammars."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if not slp.canonical_dyadic():
        raise ValueError("dyadic_query requires a canonical dyadic grammar")
    if model not in ("ring", "infinite"):
        raise ModelError(model)
    if T < 0:
        raise ValueError("T must be nonnegative")
    D = polynomial_terms(rule)
    N = slp.length
    H = N.bit_length() - 1
    reach = slp.reachable()
    g = len(reach)

    shortcut = False
    lows: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    high_levels = 0
    high_vec = 0
    if model == "ring":
        if len(D) % 2 == 0 and (T >> H) != 0:
            shortcut = True
            linear = 0
        if not shortcut:
            lows = build_low_transitions(D, T, i % N, H)
            high_vec = 0b1111
    else:
        lows = build_low_transitions(D, T, i, H)
        high_vec, high_levels = _accept_vector_infinite(D, T, i, H)
        if high_vec == 0:
            shortcut = True
            linear = 0

    node_evals = 0
    matmuls = 0
    if shortcut:
        linear = 0
    else:
        mats: Dict[int, Tuple[int, ...]] = {}
        for u in reach:
            node = slp.nodes[u]
            if node.op == "bit":
                mats[u] = MAT_IDENTITY if node.bit else MAT_ZERO
                node_evals += 1
            else:
                left = slp.nodes[node.left]
                right = slp.nodes[node.right]
                length = node.length
                if length <= 1 or (length & (length - 1)) != 0:
                    raise ValueError("non-power-of-two cat node in dyadic grammar")
                level = length.bit_length() - 1
                half = 1 << (level - 1)
                if left.length != half or right.length != half:
                    raise ValueError("canonical dyadic split violation")
                A0, A1 = lows[level - 1]
                ML = mats[node.left]
                MR = mats[node.right]
                X = gf2_mat_mul(ML, A0)
                Y = gf2_mat_mul(MR, A1)
                matmuls += 2
                mats[u] = tuple(X[p] ^ Y[p] for p in range(4))
                node_evals += 1
        root_mat = mats[slp.root]
        linear = (root_mat[START_STATE] & high_vec).bit_count() & 1

    const = affine_constant_bit(rule, T, D)
    declared_transition_bits = 16 * (2 * H + 1)
    declared_matrix_bits = 16 * node_evals
    return {
        "bit": linear ^ const,
        "linear_bit": linear,
        "affine_constant": const,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "height": H,
        "grammar_length": N,
        "reachable_nodes": g,
        "node_evals": node_evals,
        "matrix_muls": matmuls,
        "transition_levels": H,
        "high_levels": high_levels,
        "shortcut_zero": shortcut,
        "declared_matrix_bits": declared_matrix_bits,
        "declared_transition_bits": declared_transition_bits,
        "declared_memory_bits": declared_matrix_bits + declared_transition_bits,
        "program_bits": program_bits(slp)["program_bits"],
    }


# ---------------------------------------------------------------------------
# Independent ring matrix-power reference (small N, huge binary T)
# ---------------------------------------------------------------------------


def _gf2_square_mat(rows: Sequence[int], dim: int) -> List[int]:
    out = [0] * dim
    for r in range(dim):
        row = rows[r]
        acc = 0
        for k in range(dim):
            if (row >> k) & 1:
                acc ^= rows[k]
        out[r] = acc
    return out


def _gf2_mat_vec(rows: Sequence[int], vec: int) -> int:
    out = 0
    for r, row in enumerate(rows):
        if (row & vec).bit_count() & 1:
            out |= 1 << r
    return out


_RING_POWER_CACHE: Dict[Tuple[int, int], List[List[int]]] = {}


def _ring_transition_rows(rule: int, n: int) -> List[int]:
    D = polynomial_terms(rule)
    const = affine_coefficients(rule)[3]
    rows: List[int] = []
    for out_pos in range(n):
        row = 0
        for d in D:
            row ^= 1 << ((out_pos - d) % n)
        if const:
            row ^= 1 << n
        rows.append(row)
    rows.append(1 << n)
    return rows


def ring_matrix_powers(rule: int, n: int, bits: int) -> List[List[int]]:
    """Cached powers M^(2^k) of the augmented affine ring transition matrix."""
    key = (rule, n)
    powers = _RING_POWER_CACHE.get(key)
    if powers is None:
        powers = [_ring_transition_rows(rule, n)]
        _RING_POWER_CACHE[key] = powers
    dim = n + 1
    while len(powers) < bits:
        powers.append(_gf2_square_mat(powers[-1], dim))
    return powers


def ring_matrix_power_query(
    rule: int, word: Sequence[int], T: int, i: int
) -> int:
    """Exact affine ring query by binary exponentiation of an (N+1)x(N+1) matrix."""
    if not is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    n = len(word)
    vec = 0
    for pos, bit in enumerate(word):
        if int(bit) & 1:
            vec |= 1 << pos
    vec |= 1 << n  # homogeneous coordinate
    if T > 0:
        powers = ring_matrix_powers(rule, n, T.bit_length())
        e = T
        bit = 0
        while e > 0:
            if e & 1:
                vec = _gf2_mat_vec(powers[bit], vec)
            e >>= 1
            bit += 1
    return (vec >> (i % n)) & 1


# ---------------------------------------------------------------------------
# Exact deterministic decision-tree complexity for small truth tables
# ---------------------------------------------------------------------------


def decision_tree_complexity(table: Sequence[int], n: int) -> int:
    """Exact minimum deterministic decision-tree depth for a Boolean function."""
    if len(table) != 1 << n:
        raise ValueError("truth table size mismatch")

    @lru_cache(maxsize=None)
    def rec(assigned: int, values: int) -> int:
        free = [v for v in range(n) if not ((assigned >> v) & 1)]
        outputs = set()

        def gen(idx: int, mask: int) -> None:
            if idx == len(free):
                outputs.add(int(table[values | mask]) & 1)
                return
            v = free[idx]
            gen(idx + 1, mask)
            gen(idx + 1, mask | (1 << v))

        gen(0, 0)
        if len(outputs) <= 1:
            return 0
        best = n + 1
        for v in free:
            a = assigned | (1 << v)
            c0 = rec(a, values)
            c1 = rec(a, values | (1 << v))
            best = min(best, 1 + max(c0, c1))
        return best

    return rec(0, 0)
