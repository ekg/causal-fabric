"""Exact binary-concatenation straight-line programs (SLPs) for bit rows.

Declared model and encoding
---------------------------
An SLP is a finite topological list of nodes.  Node 0..g-1 are either

* ``bit`` nodes (terminal symbol 0 or 1), or
* ``cat`` nodes concatenating two earlier nodes.

Hash-consing is optional in the model but used by the builders here: two
syntactically identical nodes are shared, so the counted ``g`` is the number
of stored nodes (terminals included).  The root is a node index; its expansion
is a binary word of length ``N``.  A point query descends from the root to a
terminal and counts every inspected node including the leaf.  No query in
this lane expands the word unless an explicit ``expand`` call (bounded by a
declared ``max_len``) is made for validation.

Declared program-bit serialization (used only for reporting, never for an
asymptotic claim): a terminal costs 3 bits (2-bit opcode + value); a ``cat``
node costs ``2 + 2*ref`` bits where ``ref = max(1, ceil_log2(g))``; the root
reference costs ``ref`` bits and a length header costs ``ceil_log2(N + 1)``
bits.  This matches the Round-6 lane-6 serialization convention.

All arithmetic is exact Python integer arithmetic.  No floating point, random
sampling or wall-clock timing is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


def ceil_log2(n: int) -> int:
    """Least k >= 0 with 2^k >= n; ``ceil_log2(1) == 0``."""
    if n <= 0:
        raise ValueError("ceil_log2 requires n >= 1")
    if n == 1:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "bit" or "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP:
    """Hash-consed binary-concatenation SLP over {0,1}."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._unique: Dict[Tuple[object, ...], int] = {}
        self._bit_nodes: Dict[int, int] = {}
        self.root: int = -1

    # -- construction -------------------------------------------------
    def bit(self, value: int) -> int:
        value = int(value) & 1
        if value in self._bit_nodes:
            return self._bit_nodes[value]
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "bit", 1, bit=value))
        self._bit_nodes[value] = nid
        return nid

    def cat(self, left: int, right: int) -> int:
        key = ("cat", left, right)
        if key in self._unique:
            return self._unique[key]
        ll = self.nodes[left].length
        rl = self.nodes[right].length
        nid = len(self.nodes)
        self.nodes.append(
            SLPNode(nid, "cat", ll + rl, left=left, right=right)
        )
        self._unique[key] = nid
        return nid

    def repeat(self, node: int, count: int) -> int:
        """Concatenate ``node`` with itself ``count`` times (binary powering)."""
        if count <= 0:
            raise ValueError("repeat count must be positive")
        if count == 1:
            return node
        powers = [node]
        j = 1
        while (1 << j) <= count:
            prev = powers[-1]
            powers.append(self.cat(prev, prev))
            j += 1
        result = -1
        rem = count
        j = 0
        while rem:
            if rem & 1:
                result = powers[j] if result < 0 else self.cat(result, powers[j])
            rem >>= 1
            j += 1
        return result

    @classmethod
    def from_word(cls, word: Sequence[int]) -> "SLP":
        """Balanced dyadic recursive grammar for a finite non-empty word."""
        if not word:
            raise ValueError("empty word")
        builder = cls()

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return builder.bit(word[lo])
            mid = (lo + hi) // 2
            return builder.cat(build(lo, mid), build(mid, hi))

        builder.root = build(0, len(word))
        return builder

    # -- transformations ---------------------------------------------
    def reverse(self) -> "SLP":
        """Return a mirror grammar generating the reversed expansion."""
        if self.root < 0:
            raise ValueError("empty grammar")
        out = SLP()
        bit_map: Dict[int, int] = {}
        memo: Dict[int, int] = {}

        def rec(i: int) -> int:
            if i in memo:
                return memo[i]
            node = self.nodes[i]
            if node.op == "bit":
                if i not in bit_map:
                    bit_map[i] = out.bit(node.bit)
                res = bit_map[i]
            else:
                res = out.cat(rec(node.right), rec(node.left))
            memo[i] = res
            return res

        out.root = rec(self.root)
        return out

    def complement(self) -> "SLP":
        """Return a grammar generating the bitwise complement expansion."""
        if self.root < 0:
            raise ValueError("empty grammar")
        out = SLP()
        bit_map: Dict[int, int] = {}
        memo: Dict[int, int] = {}

        def rec(i: int) -> int:
            if i in memo:
                return memo[i]
            node = self.nodes[i]
            if node.op == "bit":
                if i not in bit_map:
                    bit_map[i] = out.bit(1 - node.bit)
                res = bit_map[i]
            else:
                res = out.cat(rec(node.left), rec(node.right))
            memo[i] = res
            return res

        out.root = rec(self.root)
        return out

    # -- metrics and queries -----------------------------------------
    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @property
    def length(self) -> int:
        if self.root < 0:
            return 0
        return self.nodes[self.root].length

    def depth(self) -> int:
        if self.root < 0:
            return 0
        depths = [0] * len(self.nodes)
        for node in self.nodes:
            if node.op == "bit":
                depths[node.id] = 1
            else:
                depths[node.id] = 1 + max(
                    depths[node.left], depths[node.right]
                )
        return depths[self.root]

    def point(self, pos: int) -> Tuple[int, int]:
        """Return ``(bit, visited_nodes)`` by root-to-leaf descent."""
        if self.root < 0:
            raise ValueError("empty grammar")
        root_node = self.nodes[self.root]
        if not (0 <= pos < root_node.length):
            raise IndexError(pos)
        i = self.root
        p = pos
        visited = 0
        while True:
            visited += 1
            node = self.nodes[i]
            if node.op == "bit":
                return node.bit, visited
            left = self.nodes[node.left]
            if p < left.length:
                i = node.left
            else:
                p -= left.length
                i = node.right

    def expand(self, max_len: Optional[int] = None) -> Tuple[int, ...]:
        """Materialize the expansion; explicit bounded validation helper."""
        if self.root < 0:
            raise ValueError("empty grammar")
        n = self.length
        if max_len is not None and n > max_len:
            raise ValueError(f"expansion length {n} exceeds cap {max_len}")
        memo: Dict[int, Tuple[int, ...]] = {}

        def rec(i: int) -> Tuple[int, ...]:
            if i in memo:
                return memo[i]
            node = self.nodes[i]
            if node.op == "bit":
                out = (node.bit,)
            else:
                out = rec(node.left) + rec(node.right)
            memo[i] = out
            return out

        return rec(self.root)

    def program_bits(self) -> Dict[str, int]:
        g = max(1, len(self.nodes))
        ref = max(1, ceil_log2(g))
        node_bits = 0
        for node in self.nodes:
            if node.op == "bit":
                node_bits += 2 + 1
            else:
                node_bits += 2 + 2 * ref
        n = self.length
        header = ceil_log2(n + 1) if n >= 1 else 0
        total = node_bits + ref + header
        return {
            "node_count": len(self.nodes),
            "ref_bits": ref,
            "node_bits": node_bits,
            "root_ref_bits": ref,
            "length_header_bits": header,
            "program_bits": total,
            "expanded_length": n,
            "explicit_bits": n,
        }


def slp_from_word(word: Sequence[int]) -> SLP:
    return SLP.from_word(word)


def periodic_slp(pattern: Sequence[int], repeats: int) -> SLP:
    """SLP for ``pattern`` repeated ``repeats`` times (bounded/capped by caller)."""
    if not pattern:
        raise ValueError("empty pattern")
    if repeats <= 0:
        raise ValueError("repeats must be positive")
    base = SLP.from_word(pattern)
    base.root = base.repeat(base.root, repeats)
    return base
