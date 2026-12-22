"""Straight-line programs over a finite alphabet.

A size-``g`` SLP is a hash-consed binary-concatenation grammar with ``g``
nodes (terminals included) generating a word of length at most ``2^(g-1)``.
This module is self-contained and uses exact integer data only.

Only the operations needed by the Round-7B hardness reductions are provided:
building words and repeated blocks, seed-plus-padding words of exponential
length, point queries, bounded expansion, and minimal-period tests on short
explicit words.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "sym" or "cat"
    length: int
    symbol: int = 0
    left: int = -1
    right: int = -1


class SLPBuilder:
    """Hash-consed binary-concatenation SLP builder over an integer alphabet."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._symbols: Dict[int, int] = {}
        self._cats: Dict[Tuple[int, int], int] = {}
        self.root: int = -1

    def symbol(self, value: int) -> int:
        value = int(value)
        if value in self._symbols:
            return self._symbols[value]
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "sym", 1, symbol=value))
        self._symbols[value] = nid
        return nid

    def cat(self, left: int, right: int) -> int:
        if left < 0 or right < 0:
            raise ValueError("child node id must be non-negative")
        key = (left, right)
        if key in self._cats:
            return self._cats[key]
        nid = len(self.nodes)
        length = self.nodes[left].length + self.nodes[right].length
        self.nodes.append(SLPNode(nid, "cat", length, left=left, right=right))
        self._cats[key] = nid
        return nid

    def repeat(self, node: int, k: int) -> int:
        """Concatenate ``node`` with itself ``k`` times using O(log k) cats."""
        if k <= 0:
            raise ValueError("repeat count must be positive")
        if node < 0:
            raise ValueError("invalid node")
        if k == 1:
            return node
        powers: List[int] = [node]
        while (1 << len(powers)) <= k:
            powers.append(self.cat(powers[-1], powers[-1]))
        result = -1
        bit = 0
        rem = k
        while rem:
            if rem & 1:
                result = powers[bit] if result < 0 else self.cat(result, powers[bit])
            rem >>= 1
            bit += 1
        return result

    def from_word(self, word: Sequence[int]) -> int:
        """Balanced hash-consed grammar for a finite nonempty word."""
        if not word:
            raise ValueError("empty word is not representable")
        values = [int(v) for v in word]

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return self.symbol(values[lo])
            mid = (lo + hi) // 2
            return self.cat(build(lo, mid), build(mid, hi))

        return build(0, len(values))

    def set_word(self, word: Sequence[int]) -> int:
        self.root = self.from_word(word)
        return self.root

    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @property
    def terminal_count(self) -> int:
        return sum(1 for node in self.nodes if node.op == "sym")

    @property
    def cat_count(self) -> int:
        return sum(1 for node in self.nodes if node.op == "cat")


def slp_length(builder: SLPBuilder) -> int:
    if builder.root < 0:
        raise ValueError("empty grammar")
    return builder.nodes[builder.root].length


def slp_point_query(builder: SLPBuilder, pos: int) -> Tuple[int, int]:
    """Return ``(symbol, inspected_node_count)`` for zero-based ``pos``."""
    if builder.root < 0:
        raise ValueError("empty grammar")
    if not (0 <= pos < slp_length(builder)):
        raise IndexError(pos)
    visited = 0
    node_id = builder.root
    while True:
        visited += 1
        node = builder.nodes[node_id]
        if node.op == "sym":
            return node.symbol, visited
        left = builder.nodes[node.left]
        if pos < left.length:
            node_id = node.left
        else:
            pos -= left.length
            node_id = node.right


def slp_expand(builder: SLPBuilder, max_len: int = 200000) -> Tuple[int, ...]:
    if builder.root < 0:
        raise ValueError("empty grammar")
    if slp_length(builder) > max_len:
        raise ValueError(f"expansion exceeds bounded max_len={max_len}")
    memo: Dict[int, Tuple[int, ...]] = {}

    def rec(node_id: int) -> Tuple[int, ...]:
        if node_id in memo:
            return memo[node_id]
        node = builder.nodes[node_id]
        if node.op == "sym":
            out = (node.symbol,)
        else:
            out = rec(node.left) + rec(node.right)
        memo[node_id] = out
        return out

    return rec(builder.root)


def slp_seed_padding(
    seed: Sequence[int], pad_symbol: int, width: int
) -> SLPBuilder:
    """SLP for ``seed`` followed by ``width - len(seed)`` copies of ``pad_symbol``.

    The builder has ``O(len(seed) + log width)`` nodes even when ``width`` is
    exponential.  This is the ``periodic-background + finite-seed`` encoding
    used by the binary-horizon hardness reductions.
    """
    if width < len(seed):
        raise ValueError("width smaller than seed")
    if width <= 0:
        raise ValueError("width must be positive")
    b = SLPBuilder()
    if seed:
        seed_node = b.from_word(seed)
        tail = width - len(seed)
        if tail == 0:
            b.root = seed_node
        else:
            pad_node = b.repeat(b.symbol(pad_symbol), tail)
            b.root = b.cat(seed_node, pad_node)
    else:
        b.root = b.repeat(b.symbol(pad_symbol), width)
    return b


def slp_periodic(block: Sequence[int], repeats: int) -> SLPBuilder:
    if not block or repeats <= 0:
        raise ValueError("block must be nonempty and repeats positive")
    b = SLPBuilder()
    node = b.from_word(block)
    b.root = b.repeat(node, repeats)
    return b


def max_length_for_size(g: int) -> int:
    """Maximum expansion length of an SLP with ``g`` nodes (terminals included)."""
    if g <= 0:
        return 0
    return 1 << (g - 1)


def minimal_period(word: Sequence[int]) -> Optional[int]:
    """Return the smallest period ``p`` dividing ``len(word)``, or None.

    Only used on short explicit rows; a periodic ring row of period ``p`` can
    be simulated on a ``p``-cell ring instead of an ``N``-cell ring.
    """
    n = len(word)
    if n == 0:
        return None
    for p in range(1, n + 1):
        if n % p:
            continue
        if all(word[i] == word[i % p] for i in range(n)):
            return p
    return None


def is_pure_periodic(word: Sequence[int]) -> bool:
    """True iff the word is a repetition of a strictly shorter block."""
    p = minimal_period(word)
    return p is not None and p < len(word)
