"""Exact straight-line programs (SLPs) with random access and range summaries.

A binary SLP is a DAG of nodes:

    leaf(0), leaf(1)           length 1
    concat(left, right)        length len(left) + len(right)

Node contents may be shared (hash-consed by ``(left, right)``), so a row of
length exponential in the grammar size can be represented exactly.  No
expansion is ever performed by queries.

Range summaries track, for each position parity class (relative to the start
of the represented substring), the exact counts and the flags

    all_zero, all_one, any_one.

These are enough to evaluate every window AND/OR normal form in
``structure.py`` (contiguous, parity-stride-2, and alternating parity
patterns) on a compressed row in ``O(g)`` node visits per range query.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass
class QueryStats:
    """Exact operation counters for one or more SLP queries."""

    cell_calls: int = 0
    cell_node_visits: int = 0
    range_calls: int = 0
    range_node_visits: int = 0
    range_full_node_returns: int = 0
    range_partial_node_entries: int = 0
    max_recursion_depth: int = 0

    def merge(self, other: "QueryStats") -> None:
        self.cell_calls += other.cell_calls
        self.cell_node_visits += other.cell_node_visits
        self.range_calls += other.range_calls
        self.range_node_visits += other.range_node_visits
        self.range_full_node_returns += other.range_full_node_returns
        self.range_partial_node_entries += other.range_partial_node_entries
        self.max_recursion_depth = max(self.max_recursion_depth, other.max_recursion_depth)

    def as_dict(self) -> Dict[str, int]:
        return {
            "cell_calls": self.cell_calls,
            "cell_node_visits": self.cell_node_visits,
            "range_calls": self.range_calls,
            "range_node_visits": self.range_node_visits,
            "range_full_node_returns": self.range_full_node_returns,
            "range_partial_node_entries": self.range_partial_node_entries,
            "max_recursion_depth": self.max_recursion_depth,
        }


@dataclass
class Summary:
    """Summary of a substring with parity relative to its own start."""

    length: int
    count: Tuple[int, int] = (0, 0)
    all_zero: Tuple[bool, bool] = (True, True)
    all_one: Tuple[bool, bool] = (True, True)
    any_one: Tuple[bool, bool] = (False, False)


_EMPTY_SUMMARY = Summary(0, (0, 0), (True, True), (True, True), (False, False))


def _combine(a: Summary, b: Summary) -> Summary:
    shift = a.length & 1
    count = [0, 0]
    all_zero = [True, True]
    all_one = [True, True]
    any_one = [False, False]
    for p in (0, 1):
        q = p ^ shift
        count[p] = a.count[p] + b.count[q]
        all_zero[p] = a.all_zero[p] and b.all_zero[q]
        all_one[p] = a.all_one[p] and b.all_one[q]
        any_one[p] = a.any_one[p] or b.any_one[q]
    return Summary(a.length + b.length, (count[0], count[1]), (all_zero[0], all_zero[1]), (all_one[0], all_one[1]), (any_one[0], any_one[1]))


class SLP:
    """Hash-consed binary straight-line program generating a finite bitstring."""

    def __init__(self) -> None:
        self.nodes: List[Tuple[object, ...]] = []
        self.lengths: List[int] = []
        self.summaries: List[Summary] = []
        self.depths: List[int] = []
        self._leaf_cache: Dict[int, int] = {}
        self._concat_cache: Dict[Tuple[int, int], int] = {}
        self.root: Optional[int] = None

    # ---- construction -------------------------------------------------
    def add_leaf(self, bit: int) -> int:
        bit = int(bit)
        if bit not in (0, 1):
            raise ValueError("bits must be 0 or 1")
        if bit in self._leaf_cache:
            return self._leaf_cache[bit]
        idx = len(self.nodes)
        self.nodes.append(("leaf", bit))
        self.lengths.append(1)
        if bit == 0:
            self.summaries.append(Summary(1, (1, 0), (True, True), (False, True), (False, False)))
        else:
            self.summaries.append(Summary(1, (1, 0), (False, True), (True, True), (True, False)))
        self.depths.append(1)
        self._leaf_cache[bit] = idx
        return idx

    def add_concat(self, left: int, right: int) -> int:
        key = (left, right)
        if key in self._concat_cache:
            return self._concat_cache[key]
        if not (0 <= left < len(self.nodes) and 0 <= right < len(self.nodes)):
            raise ValueError("concat references unknown node")
        idx = len(self.nodes)
        self.nodes.append(("concat", left, right))
        self.lengths.append(self.lengths[left] + self.lengths[right])
        self.summaries.append(_combine(self.summaries[left], self.summaries[right]))
        self.depths.append(1 + max(self.depths[left], self.depths[right]))
        self._concat_cache[key] = idx
        return idx

    @classmethod
    def from_bits(cls, bits: Sequence[int]) -> "SLP":
        """Build a balanced SLP for an explicit small bitstring."""
        slp = cls()
        if not bits:
            raise ValueError("SLP requires at least one bit")
        idxs = [slp.add_leaf(int(b)) for b in bits]

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return idxs[lo]
            mid = (lo + hi) // 2
            return slp.add_concat(build(lo, mid), build(mid, hi))

        slp.root = build(0, len(idxs))
        return slp

    @classmethod
    def from_periodic(cls, pattern: Sequence[int], repetitions: int) -> "SLP":
        """Repeat an explicit pattern ``repetitions`` times (power of two or not)."""
        if repetitions < 1:
            raise ValueError("repetitions must be positive")
        base = cls.from_bits(pattern)
        # Decompose repetitions in binary, building doubling powers as shared DAGs.
        powers = [base.root]
        while (1 << len(powers)) <= repetitions:
            prev = powers[-1]
            powers.append(base.add_concat(prev, prev))
        acc: Optional[int] = None
        for bit_index in range(repetitions.bit_length()):
            if (repetitions >> bit_index) & 1:
                node = powers[bit_index]
                acc = node if acc is None else base.add_concat(acc, node)
        assert acc is not None
        base.root = acc
        return base

    @classmethod
    def constant(cls, bit: int, length: int) -> "SLP":
        """SLP for ``bit`` repeated ``length`` times."""
        if length < 1:
            raise ValueError("length must be positive")
        slp = cls()
        leaf = slp.add_leaf(bit)
        # binary doubling powers + fold
        powers = [leaf]
        while (1 << len(powers)) <= length:
            prev = powers[-1]
            powers.append(slp.add_concat(prev, prev))
        acc: Optional[int] = None
        for bit_index in range(length.bit_length()):
            if (length >> bit_index) & 1:
                node = powers[bit_index]
                acc = node if acc is None else slp.add_concat(acc, node)
        assert acc is not None
        slp.root = acc
        return slp

    # ---- properties ---------------------------------------------------
    @property
    def size(self) -> int:
        return len(self.nodes)

    @property
    def length(self) -> int:
        if self.root is None:
            raise ValueError("empty SLP has no length")
        return self.lengths[self.root]

    @property
    def depth(self) -> int:
        if self.root is None:
            raise ValueError("empty SLP has no root")
        return self.depths[self.root]

    # ---- random access ------------------------------------------------
    def cell(self, pos: int, stats: Optional[QueryStats] = None) -> int:
        """Exact bit at zero-based position ``pos`` in O(depth) node visits."""
        if self.root is None:
            raise ValueError("empty SLP")
        n = self.length
        if not 0 <= pos < n:
            raise IndexError(f"position {pos} out of range for length {n}")
        node = self.root
        offset = pos
        if stats is not None:
            stats.cell_calls += 1
        while True:
            if stats is not None:
                stats.cell_node_visits += 1
            kind = self.nodes[node][0]
            if kind == "leaf":
                return int(self.nodes[node][1])
            left = int(self.nodes[node][1])
            right = int(self.nodes[node][2])
            llen = self.lengths[left]
            if offset < llen:
                node = left
            else:
                offset -= llen
                node = right

    # ---- substring summaries -----------------------------------------
    def _range_summary_rec(
        self, node: int, l: int, r: int, stats: Optional[QueryStats], depth: int
    ) -> Summary:
        if stats is not None:
            stats.range_node_visits += 1
            if depth > stats.max_recursion_depth:
                stats.max_recursion_depth = depth
        if l == 0 and r == self.lengths[node]:
            if stats is not None:
                stats.range_full_node_returns += 1
            return self.summaries[node]
        if stats is not None:
            stats.range_partial_node_entries += 1
        if l >= r:
            return _EMPTY_SUMMARY
        kind = self.nodes[node][0]
        if kind == "leaf":
            return self.summaries[node]
        left = int(self.nodes[node][1])
        right = int(self.nodes[node][2])
        llen = self.lengths[left]
        parts: List[Summary] = []
        if l < llen:
            parts.append(self._range_summary_rec(left, l, min(r, llen), stats, depth + 1))
        if r > llen:
            parts.append(self._range_summary_rec(right, max(0, l - llen), r - llen, stats, depth + 1))
        if not parts:
            return _EMPTY_SUMMARY
        if len(parts) == 1:
            return parts[0]
        return _combine(parts[0], parts[1])

    def range_summary(
        self, start: int, end: int, stats: Optional[QueryStats] = None
    ) -> Summary:
        """Summary of ``[start, end)`` with parity relative to ``start``."""
        if self.root is None:
            raise ValueError("empty SLP")
        if not (0 <= start <= end <= self.length):
            raise IndexError(f"bad range [{start},{end}) for length {self.length}")
        if stats is not None:
            stats.range_calls += 1
        return self._range_summary_rec(self.root, start, end, stats, 0)

    def abs_parity_summary(
        self, start: int, end: int, stats: Optional[QueryStats] = None
    ) -> Dict[str, object]:
        """Range summary indexed by *absolute* position parity mod 2."""
        s = self.range_summary(start, end, stats)
        offset_parity = start & 1
        all_zero = [True, True]
        all_one = [True, True]
        any_one = [False, False]
        count = [0, 0]
        for p in (0, 1):
            q = p ^ offset_parity
            all_zero[q] = s.all_zero[p]
            all_one[q] = s.all_one[p]
            any_one[q] = s.any_one[p]
            count[q] = s.count[p]
        return {
            "length": s.length,
            "count": count,
            "all_zero": all_zero,
            "all_one": all_one,
            "any_one": any_one,
        }

    def root_abs_parity_summary(self) -> Dict[str, object]:
        """Parity summary of the entire root string (absolute parity)."""
        if self.root is None:
            raise ValueError("empty SLP")
        s = self.summaries[self.root]
        return {
            "length": s.length,
            "count": [s.count[0], s.count[1]],
            "all_zero": [s.all_zero[0], s.all_zero[1]],
            "all_one": [s.all_one[0], s.all_one[1]],
            "any_one": [s.any_one[0], s.any_one[1]],
        }


__all__ = ["QueryStats", "Summary", "SLP"]
