"""Round-6 lane 6: grammar-compressed query bounds.

Exact 1D and 2D straight-line-program (SLP) grammars, deterministic finite
automata / transducers, ROBDD residual-width helpers, and radius-one CA
helpers.  Everything here is exact integer/boolean arithmetic.  No wall-clock
claims and no floating point are used.

Declared bit accounting
-----------------------
SLP node encoding:
  * terminal bit node: 2-bit opcode + 1 value bit = 3 bits;
  * concatenation node (1D ``cat`` or 2D ``hcat``/``vcat``): 2-bit opcode
    + two child references of ``ref = max(1, ceil_log2(node_count))`` bits;
  * root reference: ``ref`` bits;
  * metadata: 1D length header ``ceil_log2(length + 1)`` bits; 2D two
    dimension headers ``ceil_log2(height + 1) + ceil_log2(width + 1)`` bits.
All decompositions are reported componentwise so alternative encodings can be
recomputed from the raw node and reference counts.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, Iterable, List, Sequence, Tuple


Bit = int
Row = Tuple[int, ...]


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# 1D straight-line-program grammar
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLP1Node:
    id: int
    op: str  # "bit" or "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP1Builder:
    """Hash-consed binary concatenation grammar generating a bit string."""

    def __init__(self) -> None:
        self.nodes: List[SLP1Node] = []
        self._index: Dict[Tuple[Any, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, b: int) -> int:
        b = int(b) & 1
        if b in self._bits:
            return self._bits[b]
        nid = len(self.nodes)
        self.nodes.append(SLP1Node(nid, "bit", 1, bit=b))
        self._bits[b] = nid
        return nid

    def cat(self, a: int, b: int) -> int:
        key = ("cat", a, b)
        if key in self._index:
            return self._index[key]
        na, nb = self.nodes[a], self.nodes[b]
        nid = len(self.nodes)
        self.nodes.append(
            SLP1Node(nid, "cat", na.length + nb.length, left=a, right=b)
        )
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


def slp1_from_word(word: Sequence[int]) -> SLP1Builder:
    """Dyadic hash-consed grammar for a finite word (bounded input)."""
    if not word:
        raise ValueError("empty word")
    b = SLP1Builder()

    def build(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return b.bit(word[lo])
        mid = (lo + hi) // 2
        return b.cat(build(lo, mid), build(mid, hi))

    b.root = build(0, len(word))
    return b


def slp1_left_fold(word: Sequence[int]) -> SLP1Builder:
    """Unbalanced left-associated grammar, depth proportional to word length."""
    if not word:
        raise ValueError("empty word")
    b = SLP1Builder()
    cur = b.bit(word[0])
    for value in word[1:]:
        cur = b.cat(cur, b.bit(value))
    b.root = cur
    return b


def slp1_node_count(b: SLP1Builder) -> int:
    return len(b.nodes)


def slp1_depths(b: SLP1Builder) -> List[int]:
    depths = [0] * len(b.nodes)
    for node in b.nodes:
        if node.op == "bit":
            depths[node.id] = 1
        else:
            depths[node.id] = 1 + max(depths[node.left], depths[node.right])
    return depths


def slp1_depth_nodes(b: SLP1Builder) -> int:
    if b.root < 0:
        return 0
    return slp1_depths(b)[b.root]


def slp1_program_bits(b: SLP1Builder) -> Dict[str, int]:
    g = max(1, len(b.nodes))
    ref = max(1, ceil_log2(g))
    node_bits = 0
    for node in b.nodes:
        if node.op == "bit":
            node_bits += 2 + 1
        else:
            node_bits += 2 + 2 * ref
    root = b.nodes[b.root] if b.root >= 0 else None
    length_header = ceil_log2(root.length + 1) if root is not None else 0
    total = node_bits + ref + length_header
    return {
        "node_count": len(b.nodes),
        "ref_bits": ref,
        "node_bits": node_bits,
        "root_ref_bits": ref,
        "length_header_bits": length_header,
        "program_bits": total,
        "expanded_length": root.length if root is not None else 0,
        "explicit_bits": root.length if root is not None else 0,
        "explicit_bits_with_header": (
            root.length + length_header if root is not None else 0
        ),
    }


def slp1_expand(b: SLP1Builder, max_len: int = 200000) -> Tuple[int, ...]:
    if b.root < 0:
        raise ValueError("empty grammar")
    if b.nodes[b.root].length > max_len:
        raise ValueError("expansion exceeds bounded max_len")
    memo: Dict[int, Tuple[int, ...]] = {}

    def rec(i: int) -> Tuple[int, ...]:
        if i in memo:
            return memo[i]
        node = b.nodes[i]
        if node.op == "bit":
            out = (node.bit,)
        else:
            out = rec(node.left) + rec(node.right)
        memo[i] = out
        return out

    return rec(b.root)


def slp1_query(b: SLP1Builder, pos: int) -> Tuple[int, int]:
    """Return (bit, inspected_node_count) by root-to-leaf descent.

    The descent does not expand the string.  ``visited`` counts every node
    record inspected, including the terminal leaf.
    """
    if b.root < 0:
        raise ValueError("empty grammar")
    root = b.nodes[b.root]
    if not (0 <= pos < root.length):
        raise IndexError(pos)
    i = b.root
    p = pos
    visited = 0
    while True:
        visited += 1
        node = b.nodes[i]
        if node.op == "bit":
            return node.bit, visited
        left = b.nodes[node.left]
        if p < left.length:
            i = node.left
        else:
            p -= left.length
            i = node.right


def slp1_query_stats(b: SLP1Builder, max_len: int = 200000) -> Dict[str, Any]:
    if b.root < 0:
        raise ValueError("empty grammar")
    n = b.nodes[b.root].length
    if n > max_len:
        raise ValueError("query census exceeds bounded max_len")
    visits = []
    bits = []
    for p in range(n):
        bit, v = slp1_query(b, p)
        bits.append(bit)
        visits.append(v)
    return {
        "length": n,
        "min_visits": min(visits),
        "max_visits": max(visits),
        "sum_visits": sum(visits),
        "bits": tuple(bits),
    }


# ---------------------------------------------------------------------------
# 2D straight-line-program grammar for fixed rectangular bitmaps
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLP2Node:
    id: int
    op: str  # "bit", "hcat", "vcat"
    height: int
    width: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP2Builder:
    """Hash-consed horizontal/vertical concatenation grammar."""

    def __init__(self) -> None:
        self.nodes: List[SLP2Node] = []
        self._index: Dict[Tuple[Any, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, value: int) -> int:
        value = int(value) & 1
        if value in self._bits:
            return self._bits[value]
        nid = len(self.nodes)
        self.nodes.append(SLP2Node(nid, "bit", 1, 1, bit=value))
        self._bits[value] = nid
        return nid

    def hcat(self, a: int, b: int) -> int:
        na, nb = self.nodes[a], self.nodes[b]
        if na.height != nb.height:
            raise ValueError("hcat height mismatch")
        key = ("hcat", a, b)
        if key in self._index:
            return self._index[key]
        nid = len(self.nodes)
        self.nodes.append(
            SLP2Node(nid, "hcat", na.height, na.width + nb.width, left=a, right=b)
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
            SLP2Node(nid, "vcat", na.height + nb.height, na.width, left=a, right=b)
        )
        self._index[key] = nid
        return nid

    def repeat_h(self, node: int, k: int) -> int:
        if k <= 0:
            raise ValueError("repeat count must be positive")
        if k == 1:
            return node
        cur = node
        powers = [cur]
        j = 1
        while (1 << j) <= k:
            powers.append(self.hcat(powers[-1], powers[-1]))
            j += 1
        result = -1
        rem = k
        j = 0
        while rem:
            if rem & 1:
                result = powers[j] if result == -1 else self.hcat(result, powers[j])
            rem >>= 1
            j += 1
        return result

    def repeat_v(self, node: int, k: int) -> int:
        if k <= 0:
            raise ValueError("repeat count must be positive")
        if k == 1:
            return node
        powers = [node]
        j = 1
        while (1 << j) <= k:
            powers.append(self.vcat(powers[-1], powers[-1]))
            j += 1
        result = -1
        rem = k
        j = 0
        while rem:
            if rem & 1:
                result = powers[j] if result == -1 else self.vcat(result, powers[j])
            rem >>= 1
            j += 1
        return result


def slp2_from_grid(rows: Sequence[Sequence[int]]) -> SLP2Builder:
    """Dyadic recursive half-splitting grammar with hash-consing."""
    if not rows or not rows[0]:
        raise ValueError("empty grid")
    h, w = len(rows), len(rows[0])
    if any(len(r) != w for r in rows):
        raise ValueError("ragged grid")
    b = SLP2Builder()
    memo: Dict[Tuple[int, int, int, int], int] = {}

    def build(r0: int, r1: int, c0: int, c1: int) -> int:
        key = (r0, r1, c0, c1)
        if key in memo:
            return memo[key]
        hh, ww = r1 - r0, c1 - c0
        if hh == 1 and ww == 1:
            node = b.bit(rows[r0][c0])
        elif ww >= hh and ww > 1:
            mid = c0 + ww // 2
            node = b.hcat(build(r0, r1, c0, mid), build(r0, r1, mid, c1))
        else:
            mid = r0 + hh // 2
            node = b.vcat(build(r0, mid, c0, c1), build(mid, r1, c0, c1))
        memo[key] = node
        return node

    b.root = build(0, h, 0, w)
    return b


def slp2_depths(b: SLP2Builder) -> List[int]:
    depths = [0] * len(b.nodes)
    for node in b.nodes:
        if node.op == "bit":
            depths[node.id] = 1
        else:
            depths[node.id] = 1 + max(depths[node.left], depths[node.right])
    return depths


def slp2_depth_nodes(b: SLP2Builder) -> int:
    if b.root < 0:
        return 0
    return slp2_depths(b)[b.root]


def slp2_program_bits(b: SLP2Builder) -> Dict[str, int]:
    g = max(1, len(b.nodes))
    ref = max(1, ceil_log2(g))
    node_bits = 0
    for node in b.nodes:
        if node.op == "bit":
            node_bits += 2 + 1
        else:
            node_bits += 2 + 2 * ref
    root = b.nodes[b.root] if b.root >= 0 else None
    if root is None:
        dim_header = 0
        area = 0
    else:
        dim_header = ceil_log2(root.height + 1) + ceil_log2(root.width + 1)
        area = root.height * root.width
    total = node_bits + ref + dim_header
    return {
        "node_count": len(b.nodes),
        "ref_bits": ref,
        "node_bits": node_bits,
        "root_ref_bits": ref,
        "dimension_header_bits": dim_header,
        "program_bits": total,
        "height": root.height if root is not None else 0,
        "width": root.width if root is not None else 0,
        "expanded_cells": area,
        "explicit_bits": area,
        "explicit_bits_with_header": area + dim_header,
    }


def slp2_expand(b: SLP2Builder, max_cells: int = 100000) -> Tuple[Row, ...]:
    if b.root < 0:
        raise ValueError("empty grammar")
    root = b.nodes[b.root]
    if root.height * root.width > max_cells:
        raise ValueError("expansion exceeds bounded max_cells")
    memo: Dict[int, Tuple[Row, ...]] = {}

    def rec(i: int) -> Tuple[Row, ...]:
        if i in memo:
            return memo[i]
        node = b.nodes[i]
        if node.op == "bit":
            out = ((node.bit,),)
        elif node.op == "hcat":
            a, c = rec(node.left), rec(node.right)
            out = tuple(ra + rb for ra, rb in zip(a, c))
        else:
            out = rec(node.left) + rec(node.right)
        memo[i] = out
        return out

    return rec(b.root)


def slp2_query_cell(b: SLP2Builder, row: int, col: int) -> Tuple[int, int]:
    """Return (bit, inspected_node_count) by root-to-leaf descent."""
    if b.root < 0:
        raise ValueError("empty grammar")
    root = b.nodes[b.root]
    if not (0 <= row < root.height and 0 <= col < root.width):
        raise IndexError((row, col))
    i = b.root
    r, c = row, col
    visited = 0
    while True:
        visited += 1
        node = b.nodes[i]
        if node.op == "bit":
            return node.bit, visited
        if node.op == "hcat":
            left = b.nodes[node.left]
            if c < left.width:
                i = node.left
            else:
                c -= left.width
                i = node.right
        else:
            top = b.nodes[node.left]
            if r < top.height:
                i = node.left
            else:
                r -= top.height
                i = node.right


def slp2_query_stats(b: SLP2Builder, max_cells: int = 20000) -> Dict[str, Any]:
    if b.root < 0:
        raise ValueError("empty grammar")
    root = b.nodes[b.root]
    if root.height * root.width > max_cells:
        raise ValueError("query census exceeds bounded max_cells")
    visits: List[int] = []
    bits: List[List[int]] = []
    for r in range(root.height):
        row_bits = []
        for c in range(root.width):
            bit, v = slp2_query_cell(b, r, c)
            row_bits.append(bit)
            visits.append(v)
        bits.append(row_bits)
    return {
        "height": root.height,
        "width": root.width,
        "min_visits": min(visits),
        "max_visits": max(visits),
        "sum_visits": sum(visits),
        "mean_visits_exact_num": sum(visits),
        "mean_visits_exact_den": len(visits),
        "cells": root.height * root.width,
        "grid": tuple(tuple(r) for r in bits),
    }


# ---------------------------------------------------------------------------
# Deterministic finite automata / transducers
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DFA:
    """Total deterministic finite automaton over a small finite alphabet."""

    name: str
    s: int
    alphabet: Tuple[int, ...]
    start: int
    accepting: Tuple[int, ...]
    # delta[q][symbol_index] -> next state; states are 0..s-1
    delta: Tuple[Tuple[int, ...], ...]

    def symbol_index(self, sym: int) -> int:
        return self.alphabet.index(sym)

    def step(self, q: int, sym: int) -> int:
        return self.delta[q][self.symbol_index(sym)]

    def letter_map(self, sym: int) -> Tuple[int, ...]:
        j = self.symbol_index(sym)
        return tuple(self.delta[q][j] for q in range(self.s))

    def accepts(self, q: int) -> bool:
        return q in self.accepting


def dfa_run(dfa: DFA, word: Sequence[int], start: int | None = None) -> Tuple[int, int]:
    q = dfa.start if start is None else start
    for sym in word:
        q = dfa.step(q, sym)
    return q, len(word)


def dfa_truth_table(dfa: DFA, n: int) -> Tuple[int, ...]:
    """Truth table of acceptance on all length-n words over alphabet (0,1).

    Bit i of the integer index is the i-th word symbol, and the word is read
    in increasing index order.  Only binary alphabets (0,1) are supported.
    """
    out = []
    for x in range(1 << n):
        q = dfa.start
        for i in range(n):
            q = dfa.step(q, (x >> i) & 1)
        out.append(1 if dfa.accepts(q) else 0)
    return tuple(out)


def slp1_transition_maps(slp: SLP1Builder, dfa: DFA) -> Dict[str, Any]:
    """Bottom-up composition of DFA transition maps over an SLP.

    Each node is assigned the function q -> state after reading its expansion.
    For ``cat(a, b)`` the combined map is ``map_b[map_a[q]]``.  The operation
    count charges ``s`` table lookups per distinct terminal letter map and
    ``s`` lookup/composition steps per internal node.
    """
    if slp.root < 0:
        raise ValueError("empty grammar")
    s = dfa.s
    maps: List[Tuple[int, ...]] = []
    letter_maps: Dict[int, Tuple[int, ...]] = {}
    letter_map_builds = 0
    compose_nodes = 0
    terminal_nodes = 0
    for node in slp.nodes:
        if node.op == "bit":
            terminal_nodes += 1
            if node.bit not in letter_maps:
                letter_maps[node.bit] = dfa.letter_map(node.bit)
                letter_map_builds += 1
            maps.append(letter_maps[node.bit])
        else:
            compose_nodes += 1
            left_map = maps[node.left]
            right_map = maps[node.right]
            maps.append(tuple(right_map[left_map[q]] for q in range(s)))
    bit_width = max(1, ceil_log2(s)) if s > 1 else 0
    entries = len(slp.nodes) * s
    return {
        "root_map": maps[slp.root],
        "node_count": len(slp.nodes),
        "terminal_nodes": terminal_nodes,
        "compose_nodes": compose_nodes,
        "letter_map_builds": letter_map_builds,
        "letter_lookup_ops": letter_map_builds * s,
        "compose_lookup_ops": compose_nodes * s,
        "total_transition_lookups": letter_map_builds * s + compose_nodes * s,
        "stored_map_entries_conservative": entries,
        "stored_map_bits_conservative": entries * bit_width,
        "state_bits": bit_width,
        "all_maps": tuple(maps),
    }


def slp1_eval_memo(
    slp: SLP1Builder, dfa: DFA, start: int | None = None
) -> Dict[str, Any]:
    """Memoized recursive evaluation on ``(node, state)`` pairs."""
    if slp.root < 0:
        raise ValueError("empty grammar")
    start_state = dfa.start if start is None else start
    memo: Dict[Tuple[int, int], int] = {}
    calls = 0
    leaf_pairs = 0
    internal_pairs = 0

    def rec(i: int, q: int) -> int:
        nonlocal calls, leaf_pairs, internal_pairs
        calls += 1
        key = (i, q)
        if key in memo:
            return memo[key]
        node = slp.nodes[i]
        if node.op == "bit":
            leaf_pairs += 1
            result = dfa.step(q, node.bit)
        else:
            internal_pairs += 1
            mid = rec(node.left, q)
            result = rec(node.right, mid)
        memo[key] = result
        return result

    final = rec(slp.root, start_state)
    bit_width = max(1, ceil_log2(dfa.s)) if dfa.s > 1 else 0
    entries = len(memo)
    return {
        "final_state": final,
        "memo_entries": entries,
        "bound_g_times_s": len(slp.nodes) * dfa.s,
        "recursive_calls": calls,
        "leaf_pair_transitions": leaf_pairs,
        "internal_pair_evaluations": internal_pairs,
        "cache_bits_estimate": entries * (bit_width + max(1, ceil_log2(max(1, len(slp.nodes))))),
    }


# ---------------------------------------------------------------------------
# ROBDD and residual-width helpers
# ---------------------------------------------------------------------------


class ROBDD:
    """Reduced ordered binary decision diagram over variables 0..n-1."""

    def __init__(self) -> None:
        # Nodes 0 and 1 are the constant terminals.
        self.var: List[int] = [-1, -1]
        self.low: List[int] = [-1, -1]
        self.high: List[int] = [-1, -1]
        self._unique: Dict[Tuple[int, int, int], int] = {}

    def mk(self, var: int, low: int, high: int) -> int:
        if low == high:
            return low
        key = (var, low, high)
        if key in self._unique:
            return self._unique[key]
        idx = len(self.var)
        self.var.append(var)
        self.low.append(low)
        self.high.append(high)
        self._unique[key] = idx
        return idx

    def build_truth(self, truth: Sequence[int], n: int) -> int:
        """Build the ROBDD for variable order 0,1,...,n-1.

        ``truth[x]`` with bit i of x equal to variable i.
        """

        def rec(var: int, value: int) -> int:
            if var == n:
                return 1 if truth[value] else 0
            low = rec(var + 1, value)
            high = rec(var + 1, value | (1 << var))
            return self.mk(var, low, high)

        return rec(0, 0)

    def eval_assign(self, root: int, assign: int) -> int:
        node = root
        while node >= 2:
            v = self.var[node]
            node = self.high[node] if ((assign >> v) & 1) else self.low[node]
        return node

    def validate(self, root: int, truth: Sequence[int], n: int) -> bool:
        return all(
            self.eval_assign(root, x) == (1 if truth[x] else 0)
            for x in range(1 << n)
        )

    def widths(self, root: int, n: int) -> Tuple[int, ...]:
        """Number of distinct internal nodes at each variable level."""
        level_sets: Dict[int, set] = {v: set() for v in range(n)}
        seen = set()
        stack = [root]
        while stack:
            u = stack.pop()
            if u < 2 or u in seen:
                continue
            seen.add(u)
            level_sets[self.var[u]].add(u)
            stack.append(self.low[u])
            stack.append(self.high[u])
        return tuple(len(level_sets[v]) for v in range(n))

    def reachable_internal_count(self, root: int) -> int:
        seen = set()
        stack = [root]
        while stack:
            u = stack.pop()
            if u < 2 or u in seen:
                continue
            seen.add(u)
            stack.append(self.low[u])
            stack.append(self.high[u])
        return len(seen)


def residual_profile(truth: Sequence[int], n: int) -> Tuple[int, ...]:
    """Counts of distinct residual functions after prefixes of length v.

    ``profile[v]`` is the number of distinct suffix-truth-table vectors
    ``s -> truth[prefix | (s << v)]`` as the prefix ranges over ``{0,1}^v``.
    """
    profile = []
    for v in range(n + 1):
        residual_set = set()
        for prefix in range(1 << v):
            vec = tuple(
                truth[prefix | (suffix << v)]
                for suffix in range(1 << (n - v))
            )
            residual_set.add(vec)
        profile.append(len(residual_set))
    return tuple(profile)


# ---------------------------------------------------------------------------
# Radius-one elementary CA helpers (calibration convention)
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def ca_step_ring(row: Sequence[int], rule: int) -> Row:
    n = len(row)
    return tuple(
        rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    )


def ca_step_open(
    row: Sequence[int], rule: int, left: int = 0, right: int = 0
) -> Row:
    """

    One open-block update with fixed outside boundary bits.
    """
    w = len(row)
    out = []
    for i in range(w):
        l = left if i == 0 else row[i - 1]
        c = row[i]
        r = right if i == w - 1 else row[i + 1]
        out.append(rule_bit(rule, l, c, r))
    return tuple(out)


def ca_simulate_ring_grid(
    rule: int, initial: Sequence[int], h: int
) -> List[Row]:
    """Rows x^1..x^h of the closed-ring orbit."""
    x = tuple(int(b) & 1 for b in initial)
    rows: List[Row] = []
    for _ in range(h):
        x = ca_step_ring(x, rule)
        rows.append(x)
    return rows


def ca_simulate_open_grid(
    rule: int, initial: Sequence[int], h: int, left: int = 0, right: int = 0
) -> List[Row]:
    """Rows x^1..x^h of an open block with fixed boundaries."""
    x = tuple(int(b) & 1 for b in initial)
    rows: List[Row] = []
    for _ in range(h):
        x = ca_step_open(x, rule, left, right)
        rows.append(x)
    return rows


def ca_cone_query_from_slp(
    slp: SLP1Builder,
    rule: int,
    t: int,
    target: int,
    ring_width: int,
    memoize_base: bool = True,
) -> Dict[str, Any]:
    """Evaluate ring cell ``x_t[target]`` from an SLP-compressed row x^0.

    Memoized causal-cone recursion over ``(time, position mod N)``.  Counts
    exact local rule evaluations, distinct base input positions, and SLP node
    inspections.  Does not expand the SLP.
    """
    N = ring_width
    if slp.root < 0 or slp.nodes[slp.root].length != N:
        raise ValueError("SLP length must equal ring_width")
    memo: Dict[Tuple[int, int], int] = {}
    base_cache: Dict[int, int] = {}
    stats = {
        "rule_evals": 0,
        "base_queries": 0,
        "base_cache_hits": 0,
        "slp_visits": 0,
        "computed_cells": 0,
    }

    def get(step: int, pos: int) -> int:
        pos %= N
        key = (step, pos)
        if key in memo:
            return memo[key]
        if step == 0:
            if memoize_base and pos in base_cache:
                stats["base_cache_hits"] += 1
                value = base_cache[pos]
            else:
                value, visits = slp1_query(slp, pos)
                stats["base_queries"] += 1
                stats["slp_visits"] += visits
                base_cache[pos] = value
            memo[key] = value
            return value
        left = get(step - 1, pos - 1)
        center = get(step - 1, pos)
        right = get(step - 1, pos + 1)
        stats["rule_evals"] += 1
        value = rule_bit(rule, left, center, right)
        memo[key] = value
        stats["computed_cells"] += 1
        return value

    bit = get(t, target)
    stats["result_bit"] = bit
    stats["computed_cells_total"] = len(memo)
    stats["distinct_base_positions"] = len(base_cache)
    return stats


def rule90_shortcut_query(
    slp: SLP1Builder, t: int, target: int, ring_width: int
) -> Dict[str, Any]:
    """Exact GF(2) binomial shortcut for Rule 90 at time t.

    Rule 90: x_t[i] = XOR over submasks a of t of x_0[(i + 2a - t) mod N].
    The number of terms is 2^popcount(t).
    """
    N = ring_width
    if slp.root < 0 or slp.nodes[slp.root].length != N:
        raise ValueError("SLP length must equal ring_width")
    positions: List[int] = []
    sub = t
    while True:
        positions.append((target + 2 * sub - t) % N)
        if sub == 0:
            break
        sub = (sub - 1) & t
    visits = 0
    value = 0
    for pos in positions:
        bit, v = slp1_query(slp, pos)
        visits += v
        value ^= bit
    return {
        "result_bit": value,
        "terms": len(positions),
        "popcount_t": bin(t).count("1"),
        "slp_visits": visits,
        "term_positions": tuple(positions),
        "xor_operations": max(0, len(positions) - 1),
    }
