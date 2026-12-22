"""Shared exact utilities for Round-8 lane X3 benchmark.

No floating point, sampling, or wall-clock timing is used in deterministic
results.  Every algorithm below is exact integer/boolean/GF(2) arithmetic with
declared deterministic counters.  Wall-clock measurements live separately in
``data/timings.json`` and are excluded from the deterministic manifest.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


class CandidateRejected(ValueError):
    """Raised when a candidate is applied outside its declared domain.

    ``reason`` is a stable machine-readable code used by the benchmark to
    classify boundary rejections separately from wrong outputs.
    """

    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        super().__init__(f"{reason}: {detail}" if detail else reason)


class ResourceLimitError(RuntimeError):
    """Raised when a bounded exact computation exceeds its declared cap."""


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2**b >= n; defined for n >= 1."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive integer")
    return 0 if n == 1 else (n - 1).bit_length()


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Calibration convention f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def rule_truth_table(rule: int) -> Tuple[int, ...]:
    return tuple(
        rule_bit(rule, left, center, right)
        for left in (0, 1)
        for center in (0, 1)
        for right in (0, 1)
    )


def _rule_from_affine(a: int, b: int, c: int, e: int) -> int:
    r = 0
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                val = (a * left) ^ (b * center) ^ (c * right) ^ e
                r |= (val & 1) << (4 * left + 2 * center + right)
    return r


# rule -> (A_left, B_center, C_right, E_constant)
AFFINE_COEFFICIENTS: Dict[int, Tuple[int, int, int, int]] = {}
for _a in (0, 1):
    for _b in (0, 1):
        for _c in (0, 1):
            for _e in (0, 1):
                AFFINE_COEFFICIENTS[_rule_from_affine(_a, _b, _c, _e)] = (
                    _a,
                    _b,
                    _c,
                    _e,
                )

AFFINE_RULES: Tuple[int, ...] = tuple(sorted(AFFINE_COEFFICIENTS))
ADDITIVE_RULES: Tuple[int, ...] = tuple(
    r for r, coeff in sorted(AFFINE_COEFFICIENTS.items()) if coeff[3] == 0
)
AFFINE_OFFSET_RULES: Tuple[int, ...] = tuple(
    r for r, coeff in sorted(AFFINE_COEFFICIENTS.items()) if coeff[3] == 1
)


def affine_coefficients(rule: int) -> Tuple[int, int, int, int]:
    if rule not in AFFINE_COEFFICIENTS:
        raise CandidateRejected("non_affine_rule", f"rule {rule}")
    return AFFINE_COEFFICIENTS[rule]


def is_affine_rule(rule: int) -> bool:
    return rule in AFFINE_COEFFICIENTS


def linear_part_rule(rule: int) -> int:
    a, b, c, _e = affine_coefficients(rule)
    return _rule_from_affine(a, b, c, 0)


def polynomial_terms(rule: int) -> Tuple[int, ...]:
    """D subset {-1,0,1} with y_i = XOR_{d in D} x_{i-d} for an affine rule."""
    a, b, c, _e = affine_coefficients(rule)
    terms: List[int] = []
    if c:
        terms.append(-1)
    if b:
        terms.append(0)
    if a:
        terms.append(1)
    return tuple(sorted(terms))


def affine_accumulation(T: int, D: Sequence[int]) -> int:
    """Sum_{k=0}^{T-1} m^k over GF(2), m=|D| mod 2."""
    if T < 0:
        raise ValueError("negative time")
    if T == 0:
        return 0
    m = len(D) & 1
    if m == 0:
        return 1
    return T & 1


def anf_gate_ops(rule: int) -> int:
    """Exact AND+XOR gate count of the rule's algebraic normal form."""
    coeffs = [rule_bit(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]
    # Mobius transform over the 3-bit input mask (l bit 2, c bit 1, h bit 0).
    for i in range(3):
        for mask in range(8):
            if mask & (1 << i):
                coeffs[mask] ^= coeffs[mask ^ (1 << i)]
    terms = [(m, v) for m, v in enumerate(coeffs) if v]
    and_ops = sum(max(0, m.bit_count() - 1) for m, _ in terms)
    xor_ops = max(0, len(terms) - 1)
    return and_ops + xor_ops


def step_ring(row: Sequence[int], rule: int) -> Tuple[int, ...]:
    n = len(row)
    tt = rule_truth_table(rule)
    return tuple(
        tt[(row[(i - 1) % n] << 2) | (row[i] << 1) | row[(i + 1) % n]]
        for i in range(n)
    )


def lcg_bits(n: int, seed: int) -> Tuple[int, ...]:
    """Deterministic LCG bit row used to generate held-out inputs."""
    x = seed & 0x7FFFFFFF
    out: List[int] = []
    for _ in range(n):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append((x >> 15) & 1)
    return tuple(out)


def fraction_record(numerator: int, denominator: int) -> Dict[str, Any]:
    """Exact reduced ratio plus explicitly formatted decimal display."""
    if denominator == 0:
        raise ZeroDivisionError("ratio denominator is zero")
    sign = -1 if numerator < 0 else 1
    n = abs(numerator)
    g = gcd(n, denominator)
    n //= g
    d = denominator // g
    n *= sign
    return {
        "numerator": n,
        "denominator": d,
        "text": f"{n}/{d}",
        "decimal_display": f"{n / d:.6f}",
    }


# ---------------------------------------------------------------------------
# Declared deterministic counters (all tracks share this vocabulary)
# ---------------------------------------------------------------------------

COUNTER_KEYS = (
    "slp_node_visits",
    "slp_point_queries",
    "rule_evals",
    "bit_ops",
    "index_ops",
    "matrix_muls",
    "term_updates",
)


def zero_counters() -> Dict[str, int]:
    return {k: 0 for k in COUNTER_KEYS}


def total_ops(counters: Dict[str, int]) -> int:
    """Declared total = node visits + point queries + rule evals + bit + index.

    ``matrix_muls`` and ``term_updates`` are diagnostic breakdowns of work
    already included in ``bit_ops``/``index_ops``; they are not added again.
    """
    return (
        int(counters["slp_node_visits"])
        + int(counters["slp_point_queries"])
        + int(counters["rule_evals"])
        + int(counters["bit_ops"])
        + int(counters["index_ops"])
    )


# ---------------------------------------------------------------------------
# Binary-concatenation straight-line programs (SLP)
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
    """Hash-consed binary-concatenation straight-line program."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._cats: Dict[Tuple[int, int], int] = {}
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
            raise ValueError("cat children must be existing nodes")
        key = (left, right)
        if key in self._cats:
            return self._cats[key]
        nid = len(self.nodes)
        length = self.nodes[left].length + self.nodes[right].length
        self.nodes.append(SLPNode(nid, "cat", length, left=left, right=right))
        self._cats[key] = nid
        return nid

    def repeat(self, node: int, count: int) -> int:
        if count <= 0:
            raise ValueError("repeat count must be positive")
        if count == 1:
            return node
        powers = [node]
        bit = 1
        while (1 << bit) <= count:
            prev = powers[-1]
            powers.append(self.cat(prev, prev))
            bit += 1
        result = -1
        rem = count
        idx = 0
        while rem:
            if rem & 1:
                result = powers[idx] if result == -1 else self.cat(result, powers[idx])
            rem >>= 1
            idx += 1
        assert result != -1
        return result

    @property
    def length(self) -> int:
        if self.root < 0:
            raise ValueError("empty SLP")
        return self.nodes[self.root].length

    def reachable_ids(self) -> List[int]:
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

    def depth_nodes(self) -> int:
        if self.root < 0:
            return 0
        memo: Dict[int, int] = {}

        def rec(u: int) -> int:
            if u in memo:
                return memo[u]
            node = self.nodes[u]
            val = 1 if node.op == "bit" else 1 + max(rec(node.left), rec(node.right))
            memo[u] = val
            return val

        return rec(self.root)

    def is_canonical_dyadic(self) -> bool:
        if self.root < 0:
            return False
        root_len = self.nodes[self.root].length
        if root_len <= 0 or (root_len & (root_len - 1)) != 0:
            return False
        for u in self.reachable_ids():
            node = self.nodes[u]
            if node.op == "bit":
                if node.length != 1:
                    return False
                continue
            llen = self.nodes[node.left].length
            rlen = self.nodes[node.right].length
            if llen != rlen or llen <= 0 or (llen & (llen - 1)) != 0:
                return False
        return True

    def point_query(self, pos: int) -> Tuple[int, int]:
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
            left_node = self.nodes[node.left]
            if p < left_node.length:
                u = node.left
            else:
                p -= left_node.length
                u = node.right

    def expand_with_counts(self, max_len: int = 8192) -> Tuple[Tuple[int, ...], Dict[str, int]]:
        """DFS derivation expansion counting every entered node occurrence."""
        if self.root < 0:
            raise ValueError("empty SLP")
        if self.length > max_len:
            raise ResourceLimitError(
                f"SLP length {self.length} exceeds expansion cap {max_len}"
            )
        counts = {"node_visits": 0, "leaf_writes": 0, "concat_visits": 0}

        def rec(u: int) -> Tuple[int, ...]:
            counts["node_visits"] += 1
            node = self.nodes[u]
            if node.op == "bit":
                counts["leaf_writes"] += 1
                return (node.bit,)
            counts["concat_visits"] += 1
            return rec(node.left) + rec(node.right)

        row = rec(self.root)
        return row, counts

    def program_bits(self) -> Dict[str, int]:
        if self.root < 0:
            raise ValueError("empty SLP")
        reachable = self.reachable_ids()
        g = max(1, len(reachable))
        ref = max(1, ceil_log2(g))
        node_bits = 0
        terminals = 0
        cats = 0
        for u in reachable:
            node = self.nodes[u]
            if node.op == "bit":
                terminals += 1
                node_bits += 2 + 1
            else:
                cats += 1
                node_bits += 2 + 2 * ref
        length = self.length
        length_header = ceil_log2(length + 1)
        total = node_bits + ref + length_header
        return {
            "total_nodes": len(self.nodes),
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
        }


# ---------------------------------------------------------------------------
# Deterministic SLP builders
# ---------------------------------------------------------------------------


def slp_from_word(word: Sequence[int]) -> SLP:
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


def slp_periodic(length: int, pattern: Sequence[int]) -> SLP:
    if not pattern or length <= 0 or length % len(pattern) != 0:
        raise ValueError("length must be positive and divisible by pattern length")
    tile = slp_from_word(pattern)
    b = SLP()
    rebuilt: Dict[int, int] = {}

    def clone(u: int) -> int:
        if u in rebuilt:
            return rebuilt[u]
        node = tile.nodes[u]
        out = b.bit(node.bit) if node.op == "bit" else b.cat(clone(node.left), clone(node.right))
        rebuilt[u] = out
        return out

    b.root = b.repeat(clone(tile.root), length // len(pattern))
    return b


def slp_delta(length: int, pos: int) -> SLP:
    if length <= 0 or not (0 <= pos < length):
        raise ValueError("invalid delta length/position")
    b = SLP()
    z = b.bit(0)
    o = b.bit(1)
    cur = o
    if pos > 0:
        cur = b.cat(b.repeat(z, pos), cur)
    if pos + 1 < length:
        cur = b.cat(cur, b.repeat(z, length - pos - 1))
    b.root = cur
    return b


def slp_zero(length: int) -> SLP:
    if length <= 0:
        raise ValueError("positive length required")
    b = SLP()
    b.root = b.repeat(b.bit(0), length)
    return b


def dyadic_zero(height: int) -> SLP:
    if height < 0:
        raise ValueError("nonnegative height required")
    b = SLP()
    cur = b.bit(0)
    for _ in range(height):
        cur = b.cat(cur, cur)
    b.root = cur
    return b


def dyadic_delta(height: int, pos: int) -> SLP:
    if height < 0 or not (0 <= pos < (1 << height)):
        raise ValueError("invalid dyadic delta")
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
        child = build_zero(h - 1)
        node = b.cat(child, child)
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


def dyadic_periodic(height: int, pattern: Sequence[int]) -> SLP:
    p = len(pattern)
    if p <= 0 or (p & (p - 1)) != 0:
        raise ValueError("canonical periodic pattern length must be a power of two")
    if height < p.bit_length() - 1:
        raise ValueError("height smaller than pattern height")
    tile = slp_from_word(pattern)
    b = SLP()
    rebuilt: Dict[int, int] = {}

    def clone(u: int) -> int:
        if u in rebuilt:
            return rebuilt[u]
        node = tile.nodes[u]
        out = b.bit(node.bit) if node.op == "bit" else b.cat(clone(node.left), clone(node.right))
        rebuilt[u] = out
        return out

    cur = clone(tile.root)
    for _ in range(height - (p.bit_length() - 1)):
        cur = b.cat(cur, cur)
    b.root = cur
    return b


def grammar_metrics(slp: SLP) -> Dict[str, int]:
    bits = slp.program_bits()
    row, exp = slp.expand_with_counts()
    return {
        "node_count": bits["total_nodes"],
        "reachable_nodes": bits["reachable_nodes"],
        "depth_nodes": slp.depth_nodes(),
        "program_bits": bits["program_bits"],
        "explicit_bits": bits["explicit_bits"],
        "derivation_node_visits": exp["node_visits"],
        "expanded_length": len(row),
        "canonical_dyadic": int(slp.is_canonical_dyadic()),
    }
