"""Exact straight-line-program (SLP) utilities for binary cyclic rows.

An SLP is a DAG over terminals 0/1 and binary concatenation.  Every node stores
exact length, ones count, first/last bit, OR/AND aggregates and parity-split
OR/AND aggregates.  An interval of a cyclic row is decomposed into at most
O(g) whole grammar nodes (canonical piece decomposition); all query operations
below visit O(g) nodes and never expand the row.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

PREDICATES = ("11", "00", "equal")


def _pred_holds(pred: str, a: int, b: int) -> bool:
    if pred == "11":
        return a == 1 and b == 1
    if pred == "00":
        return a == 0 and b == 0
    if pred == "equal":
        return a == b
    raise ValueError("unknown pair predicate")


class SLP:
    """Exact binary straight-line grammar with cached metadata."""

    def __init__(self) -> None:
        self.nodes: List[Tuple[int, int, int]] = []  # (kind, a, b); kind 0 leaf, 1 concat
        self.length: List[int] = []
        self.ones: List[int] = []
        self.first: List[int] = []
        self.last: List[int] = []
        self.raw_or: List[int] = []
        self.raw_and: List[int] = []
        self.even_or: List[int] = []
        self.even_and: List[int] = []
        self.odd_or: List[int] = []
        self.odd_and: List[int] = []
        self.pair: Dict[str, Dict[str, List[Optional[int]]]] = {
            p: {"has": [], "left": [], "right": []} for p in PREDICATES
        }
        self.root: int = -1

    def add_terminal(self, bit: int) -> int:
        b = int(bit) & 1
        idx = len(self.nodes)
        self.nodes.append((0, b, 0))
        self.length.append(1)
        self.ones.append(b)
        self.first.append(b)
        self.last.append(b)
        self.raw_or.append(b)
        self.raw_and.append(b)
        self.even_or.append(b)
        self.even_and.append(b)
        self.odd_or.append(0)
        self.odd_and.append(1)
        for pred in PREDICATES:
            self.pair[pred]["has"].append(False)
            self.pair[pred]["left"].append(None)
            self.pair[pred]["right"].append(None)
        return idx

    def add_concat(self, left: int, right: int) -> int:
        if not (0 <= left < len(self.nodes) and 0 <= right < len(self.nodes)):
            raise ValueError("concat children must be existing nodes")
        idx = len(self.nodes)
        self.nodes.append((1, left, right))
        L1, L2 = self.length[left], self.length[right]
        self.length.append(L1 + L2)
        self.ones.append(self.ones[left] + self.ones[right])
        self.first.append(self.first[left])
        self.last.append(self.last[right])
        self.raw_or.append(self.raw_or[left] | self.raw_or[right])
        self.raw_and.append(self.raw_and[left] & self.raw_and[right])
        if L1 % 2 == 0:
            self.even_or.append(self.even_or[left] | self.even_or[right])
            self.even_and.append(self.even_and[left] & self.even_and[right])
            self.odd_or.append(self.odd_or[left] | self.odd_or[right])
            self.odd_and.append(self.odd_and[left] & self.odd_and[right])
        else:
            self.even_or.append(self.even_or[left] | self.odd_or[right])
            self.even_and.append(self.even_and[left] & self.odd_and[right])
            self.odd_or.append(self.odd_or[left] | self.even_or[right])
            self.odd_and.append(self.odd_and[left] & self.even_and[right])
        for pred in PREDICATES:
            cands = []
            ll = self.pair[pred]["left"][left]
            lr = self.pair[pred]["right"][left]
            rl = self.pair[pred]["left"][right]
            rr = self.pair[pred]["right"][right]
            if ll is not None:
                cands.append(ll)
            if lr is not None:
                cands.append(lr)
            if rl is not None:
                cands.append(L1 + rl)
            if rr is not None:
                cands.append(L1 + rr)
            # boundary pair: last bit of left, first bit of right
            if _pred_holds(pred, self.last[left], self.first[right]):
                cands.append(L1 - 1)
            if cands:
                self.pair[pred]["has"].append(True)
                self.pair[pred]["left"].append(min(cands))
                self.pair[pred]["right"].append(max(cands))
            else:
                self.pair[pred]["has"].append(False)
                self.pair[pred]["left"].append(None)
                self.pair[pred]["right"].append(None)
        return idx

    def add_concat_of(self, children: Sequence[int]) -> int:
        if not children:
            raise ValueError("need at least one child")
        root = children[0]
        for ch in children[1:]:
            root = self.add_concat(root, ch)
        return root


def from_bits(bits: Sequence[int]) -> SLP:
    if not bits:
        raise ValueError("empty row")
    slp = SLP()
    root = slp.add_terminal(bits[0])
    for b in bits[1:]:
        root = slp.add_concat(root, slp.add_terminal(b))
    slp.root = root
    return slp


def from_pattern(pattern: Sequence[int], repeats: int) -> SLP:
    """Compressed SLP for pattern repeated `repeats` times (doubling)."""
    if not pattern or repeats < 1:
        raise ValueError("pattern nonempty and repeats>=1 required")
    slp = SLP()
    root = slp.add_terminal(pattern[0])
    for b in pattern[1:]:
        root = slp.add_concat(root, slp.add_terminal(b))
    result: Optional[int] = None
    n = int(repeats)
    while n > 0:
        if n & 1:
            result = root if result is None else slp.add_concat(result, root)
        n >>= 1
        if n:
            root = slp.add_concat(root, root)
    assert result is not None
    slp.root = result
    return slp


def reverse_slp(slp: SLP) -> SLP:
    out = SLP()
    for kind, a, b in slp.nodes:
        if kind == 0:
            out.add_terminal(a)
        else:
            out.add_concat(b, a)
    out.root = slp.root
    return out


def complement_slp(slp: SLP) -> SLP:
    out = SLP()
    for kind, a, b in slp.nodes:
        if kind == 0:
            out.add_terminal(1 - a)
        else:
            out.add_concat(a, b)
    out.root = slp.root
    return out


def row_length(slp: SLP) -> int:
    return slp.length[slp.root]


def linear_pieces(slp: SLP, ql: int, qr: int) -> List[Tuple[int, int]]:
    """Decompose linear interval [ql,qr) into (node_id, row_start) pieces."""
    N = row_length(slp)
    if not (0 <= ql <= qr <= N):
        raise ValueError("linear interval out of bounds")
    out: List[Tuple[int, int]] = []

    def rec(node: int, pos: int) -> None:
        end = pos + slp.length[node]
        if qr <= pos or end <= ql:
            return
        if ql <= pos and end <= qr:
            out.append((node, pos))
            return
        kind, a, b = slp.nodes[node]
        if kind == 0:
            # single cell must be covered
            out.append((node, pos))
            return
        rec(a, pos)
        rec(b, pos + slp.length[a])

    rec(slp.root, 0)
    return out


def cyclic_pieces(slp: SLP, start: int, length: int) -> List[Tuple[int, int]]:
    """Decompose unwrapped cyclic interval [start,start+length).

    Pieces are ordered left-to-right and each entry is (node_id, unwrapped_start).
    """
    if length < 0:
        raise ValueError("negative length")
    N = row_length(slp)
    pieces: List[Tuple[int, int]] = []
    pos = int(start)
    remaining = int(length)
    while remaining > 0:
        mod = pos % N
        chunk = min(remaining, N - mod)
        local = linear_pieces(slp, mod, mod + chunk)
        for node, rowpos in local:
            pieces.append((node, pos + (rowpos - mod)))
        pos += chunk
        remaining -= chunk
    return pieces


def random_access_with_visits(slp: SLP, index: int) -> Tuple[int, int]:
    """Return (bit, nodes_visited) for row index modulo N."""
    N = row_length(slp)
    idx = int(index) % N
    node = slp.root
    visits = 0
    while True:
        visits += 1
        kind, a, b = slp.nodes[node]
        if kind == 0:
            return a, visits
        left = a
        if idx < slp.length[left]:
            node = left
        else:
            idx -= slp.length[left]
            node = b


def random_access(slp: SLP, index: int) -> int:
    return random_access_with_visits(slp, index)[0]


def cyclic_ones(slp: SLP, start: int, length: int) -> Tuple[int, int]:
    pieces = cyclic_pieces(slp, start, length)
    return sum(slp.ones[n] for n, _ in pieces), len(pieces)


def _combine(op: str, a: int, b: int) -> int:
    return (a | b) if op == "OR" else (a & b)


def cyclic_raw_agg(slp: SLP, start: int, length: int, op: str) -> Tuple[int, int]:
    pieces = cyclic_pieces(slp, start, length)
    if not pieces:
        return (0 if op == "OR" else 1), 0
    val = slp.raw_and[pieces[0][0]] if op == "AND" else slp.raw_or[pieces[0][0]]
    for node, _ in pieces[1:]:
        v = slp.raw_and[node] if op == "AND" else slp.raw_or[node]
        val = _combine(op, val, v)
    return val, len(pieces)


def cyclic_parity_agg(
    slp: SLP, start: int, length: int, parity: int, op: str
) -> Tuple[int, int]:
    pieces = cyclic_pieces(slp, start, length)
    if not pieces:
        return (0 if op == "OR" else 1), 0
    val: Optional[int] = None
    for node, pos in pieces:
        local_parity = parity ^ (pos & 1)
        if op == "OR":
            v = slp.even_or[node] if local_parity == 0 else slp.odd_or[node]
        else:
            v = slp.even_and[node] if local_parity == 0 else slp.odd_and[node]
        val = v if val is None else _combine(op, val, v)
    assert val is not None
    return val, len(pieces)


def find_last_pair_cyclic(
    slp: SLP, start: int, length: int, pred: str
) -> Tuple[Optional[int], int]:
    """Largest unwrapped pair start q with [q,q+1] inside the cyclic interval."""
    pieces = cyclic_pieces(slp, start, length)
    visits = len(pieces)
    for i in range(len(pieces) - 1, -1, -1):
        node, pos = pieces[i]
        right = slp.pair[pred]["right"][node]
        if right is not None:
            return pos + int(right), visits
        if i > 0:
            prev_node, _ = pieces[i - 1]
            if _pred_holds(pred, slp.last[prev_node], slp.first[node]):
                return pos - 1, visits
    return None, visits


def find_first_pair_cyclic(
    slp: SLP, start: int, length: int, pred: str
) -> Tuple[Optional[int], int]:
    pieces = cyclic_pieces(slp, start, length)
    visits = len(pieces)
    for i, (node, pos) in enumerate(pieces):
        if i > 0:
            prev_node, _ = pieces[i - 1]
            if _pred_holds(pred, slp.last[prev_node], slp.first[node]):
                return pos - 1, visits
        left = slp.pair[pred]["left"][node]
        if left is not None:
            return pos + int(left), visits
    return None, visits


def row_has_pair(slp: SLP, pred: str) -> bool:
    N = row_length(slp)
    if N < 2:
        return False
    if slp.pair[pred]["has"][slp.root]:
        return True
    return _pred_holds(pred, slp.last[slp.root], slp.first[slp.root])
