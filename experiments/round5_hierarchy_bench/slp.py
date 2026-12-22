"""Exact 2D straight-line-program (SLP) grammar for rectangular bit arrays.

Terminals are single bits.  Internal nodes are horizontal or vertical binary
concatenations of equal-height/equal-width blocks.  Nodes are hash-consed so
the structure is a DAG.  This is a 2D grammar; it is deliberately *not* a
circuit or a transducer representation.  It compresses fixed spacetime
bitmaps, not the function mapping boundary inputs to outputs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple


def ceil_log2(n: int) -> int:
    if n <= 0:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "bit", "hcat", "vcat"
    height: int
    width: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLPBuilder:
    """Hash-consed 2D concatenation grammar."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._index: Dict[Tuple, int] = {}
        self._bit_nodes: Dict[int, int] = {}
        self.root: int = -1

    # -- terminals ------------------------------------------------------
    def bit(self, b: int) -> int:
        b = int(b) & 1
        if b in self._bit_nodes:
            return self._bit_nodes[b]
        nid = len(self.nodes)
        node = SLPNode(nid, "bit", 1, 1, bit=b)
        self.nodes.append(node)
        self._index[("bit", b)] = nid
        self._bit_nodes[b] = nid
        return nid

    # -- constructors ---------------------------------------------------
    def hcat(self, a: int, b: int) -> int:
        na, nb = self.nodes[a], self.nodes[b]
        if na.height != nb.height:
            raise ValueError("hcat height mismatch")
        key = ("hcat", a, b)
        if key in self._index:
            return self._index[key]
        nid = len(self.nodes)
        self.nodes.append(
            SLPNode(nid, "hcat", na.height, na.width + nb.width, left=a, right=b)
        )
        self._index[key] = nid
        return nid

    def vcat(self, a: int, b: int) -> int:
        na, nb = self.nodes[a], self.nodes[b]
        if na.width != nb.width:
            raise ValueError("vcat width mismatch")
        key = ("vcat", a, b)
        if key in self._index:
            return self._index[key]
        nid = len(self.nodes)
        self.nodes.append(
            SLPNode(nid, "vcat", na.height + nb.height, na.width, left=a, right=b)
        )
        self._index[key] = nid
        return nid

    def repeat_h(self, node: int, k: int) -> int:
        if k <= 0:
            raise ValueError("repeat count must be positive")
        if k == 1:
            return node
        # Balanced binary sharing: P_j = node repeated 2^j times.
        powers = [node]
        j = 1
        while (1 << j) <= k:
            prev = powers[-1]
            powers.append(self.hcat(prev, prev))
            j += 1
        # Decompose k in binary, accumulating from the largest piece.
        result = -1
        rem = k
        bit = 0
        while rem:
            if rem & 1:
                result = powers[bit] if result == -1 else self.hcat(result, powers[bit])
            rem >>= 1
            bit += 1
        return result

    def repeat_v(self, node: int, k: int) -> int:
        if k <= 0:
            raise ValueError("repeat count must be positive")
        if k == 1:
            return node
        powers = [node]
        j = 1
        while (1 << j) <= k:
            prev = powers[-1]
            powers.append(self.vcat(prev, prev))
            j += 1
        result = -1
        rem = k
        bit = 0
        while rem:
            if rem & 1:
                result = powers[bit] if result == -1 else self.vcat(result, powers[bit])
            rem >>= 1
            bit += 1
        return result

    # -- metrics --------------------------------------------------------
    def node_count(self) -> int:
        return len(self.nodes)

    def program_bits(self) -> Dict[str, int]:
        """Declared serialization: 2-bit opcode/node + refs + leaf bit.

        An ``hcat``/``vcat`` node has two child references; fixed reference
        width is ``ceil(log2(node_count))`` (at least 1).  A terminal stores
        its 1-bit value.  The root and dimensions are charged in the metadata
        header separately.
        """
        n = max(1, len(self.nodes))
        ref = max(1, ceil_log2(n))
        struct_bits = 0
        for node in self.nodes:
            struct_bits += 2  # opcode: bit=0, hcat=1, vcat=2
            if node.op == "bit":
                struct_bits += 1
            else:
                struct_bits += 2 * ref
        struct_bits += ref  # root reference
        root = self.nodes[self.root] if self.root >= 0 else None
        dim_bits = 0
        if root is not None:
            dim_bits = 2 * max(1, ceil_log2(max(root.height, root.width) + 1))
        return {
            "node_count": len(self.nodes),
            "program_bits": struct_bits,
            "metadata_bits": dim_bits,
            "program_bits_with_metadata": struct_bits + dim_bits,
            "expanded_cells": root.height * root.width if root is not None else 0,
            "expanded_bits": root.height * root.width if root is not None else 0,
        }

    # -- expansion and queries -----------------------------------------
    def expand(self) -> Tuple[Tuple[int, ...], ...]:
        if self.root < 0:
            raise ValueError("empty grammar")
        memo: Dict[int, Tuple[Tuple[int, ...], ...]] = {}

        def rec(i: int) -> Tuple[Tuple[int, ...], ...]:
            if i in memo:
                return memo[i]
            node = self.nodes[i]
            if node.op == "bit":
                out = ((node.bit,),)
            elif node.op == "hcat":
                a, b = rec(node.left), rec(node.right)
                out = tuple(ra + rb for ra, rb in zip(a, b))
            else:
                out = rec(node.left) + rec(node.right)
            memo[i] = out
            return out

        return rec(self.root)

    def query_cell(self, row: int, col: int) -> Tuple[int, int]:
        """Return (bit, node_visits) without expanding the array."""
        if self.root < 0:
            raise ValueError("empty grammar")
        node = self.nodes[self.root]
        if not (0 <= row < node.height and 0 <= col < node.width):
            raise IndexError((row, col))
        visits = 0
        i = self.root
        r, c = row, col
        while True:
            visits += 1
            cur = self.nodes[i]
            if cur.op == "bit":
                return cur.bit, visits
            if cur.op == "hcat":
                left = self.nodes[cur.left]
                if c < left.width:
                    i = cur.left
                else:
                    c -= left.width
                    i = cur.right
            else:
                top = self.nodes[cur.left]
                if r < top.height:
                    i = cur.left
                else:
                    r -= top.height
                    i = cur.right


# ---------------------------------------------------------------------------
# Deterministic compressors for concrete bit grids
# ---------------------------------------------------------------------------


def _runs_row_builder(builder: SLPBuilder, row: Sequence[int]) -> int:
    """Run-length + whole-row period grammar for a 1D row."""
    n = len(row)
    if n == 0:
        raise ValueError("empty row")
    # Whole-row period.
    for p in range(1, n + 1):
        if n % p == 0 and all(row[i] == row[i % p] for i in range(n)):
            if p == n:
                break
            base = _runs_row_builder(builder, row[:p])
            return builder.repeat_h(base, n // p)
    # Run-length representation.
    chunks: List[int] = []
    i = 0
    while i < n:
        j = i + 1
        while j < n and row[j] == row[i]:
            j += 1
        run_node = builder.repeat_h(builder.bit(row[i]), j - i)
        chunks.append(run_node)
        i = j
    result = chunks[0]
    for c in chunks[1:]:
        result = builder.hcat(result, c)
    return result


def compress_grid_runs(rows: Sequence[Sequence[int]]) -> SLPBuilder:
    """Two-level grammar: periodic/run-length rows + vertical repetition."""
    if not rows or not rows[0]:
        raise ValueError("empty grid")
    h = len(rows)
    w = len(rows[0])
    if any(len(r) != w for r in rows):
        raise ValueError("ragged grid")
    builder = SLPBuilder()
    # Vertical period over identical row tuples, otherwise run-length.
    row_tuples = [tuple(int(b) for b in r) for r in rows]
    period = h
    for p in range(1, h + 1):
        if h % p == 0 and all(row_tuples[i] == row_tuples[i % p] for i in range(h)):
            period = p
            break
    base_rows = row_tuples[:period]
    # Build each distinct row grammar once.
    row_nodes: Dict[Tuple[int, ...], int] = {}
    col: List[int] = []
    for r in base_rows:
        if r not in row_nodes:
            row_nodes[r] = _runs_row_builder(builder, r)
        col.append(row_nodes[r])
    block = col[0]
    for node in col[1:]:
        block = builder.vcat(block, node)
    builder.root = builder.repeat_v(block, h // period) if h // period > 1 else block
    return builder


def compress_grid_dyadic(rows: Sequence[Sequence[int]]) -> SLPBuilder:
    """Recursive half-splitting grammar with hash-consed shared blocks."""
    if not rows or not rows[0]:
        raise ValueError("empty grid")
    h = len(rows)
    w = len(rows[0])
    if any(len(r) != w for r in rows):
        raise ValueError("ragged grid")
    builder = SLPBuilder()
    memo: Dict[Tuple[int, int, int, int], int] = {}

    def build(r0: int, r1: int, c0: int, c1: int) -> int:
        key = (r0, r1, c0, c1)
        if key in memo:
            return memo[key]
        hh, ww = r1 - r0, c1 - c0
        if hh == 1 and ww == 1:
            node = builder.bit(rows[r0][c0])
        elif ww >= hh and ww > 1:
            mid = c0 + ww // 2
            node = builder.hcat(build(r0, r1, c0, mid), build(r0, r1, mid, c1))
        else:
            mid = r0 + hh // 2
            node = builder.vcat(build(r0, mid, c0, c1), build(mid, r1, c0, c1))
        memo[key] = node
        return node

    builder.root = build(0, h, 0, w)
    return builder


def best_grid_grammar(rows: Sequence[Sequence[int]]) -> Tuple[SLPBuilder, str]:
    """Return the smaller (by program bits with metadata) deterministic grammar."""
    a = compress_grid_runs(rows)
    b = compress_grid_dyadic(rows)
    sa = a.program_bits()["program_bits_with_metadata"]
    sb = b.program_bits()["program_bits_with_metadata"]
    if sa <= sb:
        return a, "runs"
    return b, "dyadic"
