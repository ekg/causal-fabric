"""Exact grammar / DAG inference and compressed access for finite bit tables.

Lane 8 of Round 5B.  Everything here is exact integer/boolean arithmetic and
exact structural equality; there is no approximate matching, hashing equality,
floating-point ratio, or asymptotic claim.

Representations implemented
--------------------------
1. ``SLP``: straight-line grammar over a declared finite alphabet.  Primary
   inference is deterministic RePair over the exact token sequence (adjacent
   pair -> new nonterminal, choosing the most frequent pair, ties broken
   lexicographically; stop when no pair occurs twice).  A second tie-break
   ``lexmax`` exists only as an independent same-string grammar for exact
   equality checks.
2. ``BlockDAG``: hash-consed balanced dyadic repeated-block DAG over a binary
   string.  Identical aligned sub-blocks share one node.
3. ``BDDManager``: reduced ordered binary decision diagram (ROBDD) over the
   Boolean truth table columns of a finite table, shared per input-variable
   count and fixed decision order.  For a fixed variable order the ROBDD root
   tuple is a canonical exact representation, so root equality is exact
   equality of the represented bit table.

All three support exact evaluation/random access without expanding the whole
sequence, exact equality without full expansion where possible, and a localized
point-update operation with explicit size accounting.  ``expand()`` is provided
for independent verification and is never used by query/equality/update paths.

Declared cost-unit encoding conventions
---------------------------------------
Units are bits, kept in separate fields; they are never combined into a vague
scalar.  For each representation the exact program-bit formula is implemented
in its ``program_bits()`` helper and restated in ``notes.md``:

* SLP: ``sym_bits = max(1, ceil_log2(num_symbols))`` for the declared alphabet
  size plus nonterminals; ``arity_bits = max(1, ceil_log2(max_arity+1))``.
  Header = rule-count field + start-symbol field + declared arity-field width;
  each rule costs ``arity_bits + len(rhs) * sym_bits``.  Terminal symbols are
  encoded directly in the symbol number space (for a token SLP of width c the
  alphabet size is ``2^c``, so a terminal costs about c bits).
* BlockDAG: each internal node costs two child ids; leaf bits 0/1 are implicit;
  header stores root length and internal-node count.
* ROBDD: each reachable internal node costs one decision-level id and two child
  ids; the root table stores one root id per output column plus a header.  The
  canonical variable order is declared, not stored (zero order-table bits).
* Table/interface metadata and a materialized key->row-index encoder table are
  accounted separately by the caller; they are identical across representations
  for a fixed finite table in the dense declared-order variant.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


def ceil_log2(n: int) -> int:
    """Least k >= 0 with 2^k >= n (``ceil_log2(1) == 0``)."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def bit_width(n: int) -> int:
    """Positive integer encoding width for a count/id field (at least 1 bit)."""
    return max(1, ceil_log2(n))


# ---------------------------------------------------------------------------
# Straight-line program (SLP)
# ---------------------------------------------------------------------------

_SLP_NEXT_GID = 1


def _next_slp_gid() -> int:
    global _SLP_NEXT_GID
    gid = _SLP_NEXT_GID
    _SLP_NEXT_GID += 1
    return gid


class SLP:
    """Straight-line grammar over terminals ``0..alphabet_size-1``.

    Nonterminal symbol ids are ``alphabet_size + rule_index``.  Rules are kept
    in topological order (every child symbol id is smaller than its parent id),
    which makes lengths available in one pass and gives a canonical encoding.
    ``start`` may be a terminal (for a length-one sequence) or a nonterminal.
    """

    __slots__ = (
        "alphabet_size",
        "rules",
        "lengths",
        "start",
        "max_depth",
        "terminal_width",
        "_gid",
    )

    def __init__(
        self,
        alphabet_size: int,
        rules: Sequence[Sequence[int]],
        start: int,
        *,
        terminal_width: int = 1,
        gid: Optional[int] = None,
    ) -> None:
        if alphabet_size < 2:
            raise ValueError("alphabet_size must be at least 2")
        if start < 0 or start >= alphabet_size + len(rules):
            raise ValueError("start symbol out of range")
        self.alphabet_size = int(alphabet_size)
        self.rules: Tuple[Tuple[int, ...], ...] = tuple(
            tuple(int(c) for c in rhs) for rhs in rules
        )
        self.start = int(start)
        self.terminal_width = int(terminal_width)
        self._gid = _next_slp_gid() if gid is None else int(gid)

        lengths: List[int] = []
        depths: List[int] = []
        for idx, rhs in enumerate(self.rules):
            if not rhs:
                raise ValueError(f"rule {idx} has empty right-hand side")
            total = 0
            depth = 0
            parent_sym = self.alphabet_size + idx
            for child in rhs:
                if child < 0 or child >= parent_sym:
                    raise ValueError(
                        f"rule {idx} child {child} not terminal or earlier nonterminal"
                    )
                if child < self.alphabet_size:
                    clen = 1
                    cdepth = 0
                else:
                    cidx = child - self.alphabet_size
                    clen = lengths[cidx]
                    cdepth = depths[cidx]
                total += clen
                if cdepth > depth:
                    depth = cdepth
            lengths.append(total)
            depths.append(depth + 1)
        self.lengths: Tuple[int, ...] = tuple(lengths)
        if self.start < self.alphabet_size:
            self.max_depth = 0
        else:
            self.max_depth = depths[self.start - self.alphabet_size]
        if self.total_length < 1:
            raise ValueError("grammar must generate at least one symbol")

    # -- basic O(1) accessors ------------------------------------------------
    def is_terminal(self, sym: int) -> bool:
        return sym < self.alphabet_size

    def length_of(self, sym: int) -> int:
        if sym < self.alphabet_size:
            return 1
        return self.lengths[sym - self.alphabet_size]

    @property
    def total_length(self) -> int:
        return self.length_of(self.start)

    def rhs(self, sym: int) -> Tuple[int, ...]:
        if sym < self.alphabet_size:
            raise ValueError("terminal symbol has no rule")
        return self.rules[sym - self.alphabet_size]

    # -- construction --------------------------------------------------------
    @classmethod
    def from_repair(
        cls,
        sequence: Sequence[int],
        alphabet_size: int,
        *,
        tie: str = "lexmin",
        terminal_width: int = 1,
    ) -> "SLP":
        """Deterministic RePair grammar for an exact finite symbol sequence."""
        if tie not in ("lexmin", "lexmax"):
            raise ValueError("tie must be 'lexmin' or 'lexmax'")
        seq = [int(x) for x in sequence]
        if not seq:
            raise ValueError("cannot compress an empty sequence")
        if any(x < 0 or x >= alphabet_size for x in seq):
            raise ValueError("symbol outside declared alphabet")
        if len(seq) == 1:
            return cls(alphabet_size, [], seq[0], terminal_width=terminal_width)
        next_sym = alphabet_size
        binary_rules: List[Tuple[int, int]] = []
        work = seq
        while len(work) > 1:
            counts: Counter = Counter()
            for i in range(len(work) - 1):
                counts[(work[i], work[i + 1])] += 1
            max_count = max(counts.values())
            if max_count < 2:
                break
            candidates = [p for p, c in counts.items() if c == max_count]
            best = min(candidates) if tie == "lexmin" else max(candidates)
            p0, p1 = best
            new_work: List[int] = []
            i = 0
            n = len(work)
            while i < n:
                if i + 1 < n and work[i] == p0 and work[i + 1] == p1:
                    new_work.append(next_sym)
                    i += 2
                else:
                    new_work.append(work[i])
                    i += 1
            binary_rules.append((p0, p1))
            next_sym += 1
            work = new_work
        rules: List[Tuple[int, ...]] = list(binary_rules)
        if len(work) == 1:
            start = work[0]
        else:
            start = alphabet_size + len(rules)
            rules.append(tuple(work))
        return cls(
            alphabet_size,
            rules,
            start,
            terminal_width=terminal_width,
        )

    @classmethod
    def from_rules(
        cls,
        alphabet_size: int,
        rules: Sequence[Sequence[int]],
        start: int,
        *,
        terminal_width: int = 1,
    ) -> "SLP":
        return cls(alphabet_size, rules, start, terminal_width=terminal_width)

    # -- expansion and random access ----------------------------------------
    def expand(self) -> Tuple[int, ...]:
        """Full expansion (verification only; never used for queries)."""
        out: List[int] = []
        stack: List[int] = [self.start]
        while stack:
            sym = stack.pop()
            if sym < self.alphabet_size:
                out.append(sym)
            else:
                rhs = self.rules[sym - self.alphabet_size]
                for child in reversed(rhs):
                    stack.append(child)
        return tuple(out)

    def symbol_at(self, pos: int) -> Tuple[int, int]:
        """Return ``(terminal_value, rule_visits)`` for global position ``pos``."""
        if pos < 0 or pos >= self.total_length:
            raise IndexError("position outside grammar expansion")
        sym = self.start
        p = pos
        visits = 0
        while sym >= self.alphabet_size:
            visits += 1
            rhs = self.rules[sym - self.alphabet_size]
            for child in rhs:
                clen = self.length_of(child)
                if p < clen:
                    sym = child
                    break
                p -= clen
            else:  # pragma: no cover - lengths guarantee a child is found
                raise AssertionError("length bookkeeping failed")
        return sym, visits

    def slice_symbols(self, start: int, length: int) -> Tuple[List[int], int]:
        """Extract a contiguous terminal range without expanding other parts.

        Returns ``(symbols, nonterminal_visits)``.  Subtrees outside the
        requested range are skipped, so the full string is never materialized.
        """
        if start < 0 or length < 0 or start + length > self.total_length:
            raise IndexError("slice outside grammar expansion")
        if length == 0:
            return [], 0
        end = start + length
        out: List[int] = []
        visits = 0
        stack: List[Tuple[int, int]] = [(self.start, 0)]
        while stack:
            sym, off = stack.pop()
            slen = self.length_of(sym)
            if off + slen <= start or off >= end:
                continue
            if sym < self.alphabet_size:
                out.append(sym)
                continue
            visits += 1
            rhs = self.rules[sym - self.alphabet_size]
            child_items: List[Tuple[int, int]] = []
            child_off = off
            for child in rhs:
                child_items.append((child, child_off))
                child_off += self.length_of(child)
            for item in reversed(child_items):
                stack.append(item)
        return out, visits

    # -- exact equality without full expansion ------------------------------
    def equal_exact(self, other: "SLP") -> Dict[str, object]:
        return slp_equal_exact(self, other)

    # -- localized path-copy update -----------------------------------------
    def update_symbol(self, pos: int, new_terminal: int) -> Dict[str, object]:
        """Return a new SLP with terminal at ``pos`` replaced by ``new_terminal``.

        The update descends one root-to-leaf path, creates only the copied rules
        on that path, and shares all untouched rules with this grammar.  It
        never expands the string.  The returned dict includes the new grammar
        and exact path/rule accounting; unreachable rules are reported and can
        be dropped by ``compacted()``.
        """
        if new_terminal < 0 or new_terminal >= self.alphabet_size:
            raise ValueError("new_terminal outside declared alphabet")
        if pos < 0 or pos >= self.total_length:
            raise IndexError("position outside grammar expansion")
        path: List[Tuple[int, int]] = []
        sym = self.start
        p = pos
        while sym >= self.alphabet_size:
            rhs = self.rules[sym - self.alphabet_size]
            acc = 0
            for idx, child in enumerate(rhs):
                clen = self.length_of(child)
                if p < acc + clen:
                    path.append((sym, idx))
                    sym = child
                    p -= acc
                    break
                acc += clen
            else:  # pragma: no cover
                raise AssertionError("length bookkeeping failed")
        old_terminal = sym
        if old_terminal == new_terminal:
            return {
                "changed": False,
                "path_depth": len(path),
                "rules_added": 0,
                "new_slp": self,
            }
        rules = list(self.rules)
        rhs_to_sym: Dict[Tuple[int, ...], int] = {}
        for idx, rhs in enumerate(self.rules):
            rhs_to_sym.setdefault(rhs, self.alphabet_size + idx)
        new_child = int(new_terminal)
        rules_added = 0
        for anc_sym, child_idx in reversed(path):
            old_rhs = self.rules[anc_sym - self.alphabet_size]
            new_rhs_list = list(old_rhs)
            new_rhs_list[child_idx] = new_child
            new_rhs = tuple(new_rhs_list)
            parent = rhs_to_sym.get(new_rhs)
            if parent is None:
                parent = self.alphabet_size + len(rules)
                rules.append(new_rhs)
                rhs_to_sym[new_rhs] = parent
                rules_added += 1
            new_child = parent
        new_slp = SLP(
            self.alphabet_size,
            rules,
            new_child,
            terminal_width=self.terminal_width,
        )
        return {
            "changed": True,
            "path_depth": len(path),
            "rules_added": rules_added,
            "new_slp": new_slp,
            "old_terminal": old_terminal,
            "new_terminal": int(new_terminal),
        }

    def reachable_rule_indices(self) -> Tuple[int, ...]:
        reachable: set[int] = set()
        stack: List[int] = [self.start]
        while stack:
            sym = stack.pop()
            if sym < self.alphabet_size:
                continue
            idx = sym - self.alphabet_size
            if idx in reachable:
                continue
            reachable.add(idx)
            stack.extend(self.rules[idx])
        return tuple(sorted(reachable))

    def compacted(self) -> "SLP":
        old_indices = self.reachable_rule_indices()
        remap: Dict[int, int] = {}
        new_rules: List[Tuple[int, ...]] = []
        for old_idx in old_indices:
            old_sym = self.alphabet_size + old_idx
            remap[old_sym] = self.alphabet_size + len(new_rules)
            old_rhs = self.rules[old_idx]
            mapped = tuple(
                remap.get(child, child) if child >= self.alphabet_size else child
                for child in old_rhs
            )
            new_rules.append(mapped)
        if self.start < self.alphabet_size:
            new_start = self.start
        else:
            new_start = remap[self.start]
        return SLP(
            self.alphabet_size,
            new_rules,
            new_start,
            terminal_width=self.terminal_width,
        )

    # -- exact encoding size -------------------------------------------------
    def program_bits(self) -> Dict[str, int]:
        num_rules = len(self.rules)
        num_symbols = self.alphabet_size + num_rules
        sym_bits = bit_width(num_symbols)
        max_arity = max((len(r) for r in self.rules), default=0)
        arity_bits = bit_width(max_arity + 1)
        rule_count_bits = bit_width(num_rules + 1)
        header_bits = rule_count_bits + sym_bits + arity_bits
        rule_bits = sum(arity_bits + len(r) * sym_bits for r in self.rules)
        return {
            "program_bits": header_bits + rule_bits,
            "header_bits": header_bits,
            "rule_bits": rule_bits,
            "rule_count": num_rules,
            "symbol_count": num_symbols,
            "sym_bits": sym_bits,
            "arity_bits": arity_bits,
            "max_arity": max_arity,
            "max_depth": self.max_depth,
            "expanded_length": self.total_length,
        }


def _spans_equal(
    g1: SLP,
    sym1: int,
    off1: int,
    g2: SLP,
    sym2: int,
    off2: int,
    length: int,
    memo: Dict[Tuple[int, int, int, int, int, int, int], bool],
    stats: Dict[str, int],
) -> bool:
    stats["calls"] += 1
    if length == 0:
        return True
    key = (g1._gid, sym1, off1, g2._gid, sym2, off2, length)
    cached = memo.get(key)
    if cached is not None:
        stats["memo_hits"] += 1
        return cached
    t1 = sym1 < g1.alphabet_size
    t2 = sym2 < g2.alphabet_size
    if t1 and t2:
        result = sym1 == sym2
        memo[key] = result
        if result:
            stats["terminal_equal_shortcuts"] += 1
        return result
    if g1 is g2 and sym1 == sym2 and off1 == off2:
        stats["same_span_shortcuts"] += 1
        memo[key] = True
        return True

    def range_chunks(g: SLP, sym: int, off: int, n: int) -> List[Tuple[int, int, int]]:
        if sym < g.alphabet_size:
            if off != 0 or n != 1:
                raise AssertionError("terminal span must have length one")
            return [(sym, 0, 1)]
        rhs = g.rules[sym - g.alphabet_size]
        chunks: List[Tuple[int, int, int]] = []
        c_off = 0
        end = off + n
        for child in rhs:
            clen = g.length_of(child)
            ov_start = max(off, c_off)
            ov_end = min(end, c_off + clen)
            if ov_start < ov_end:
                chunks.append((child, ov_start - c_off, ov_end - ov_start))
            c_off += clen
            if c_off >= end:
                break
        return chunks

    chunks1 = range_chunks(g1, sym1, off1, length)
    chunks2 = range_chunks(g2, sym2, off2, length)
    i = j = 0
    o1 = chunks1[0][1]
    o2 = chunks2[0][1]
    rem1 = chunks1[0][2]
    rem2 = chunks2[0][2]
    result = True
    while i < len(chunks1) and j < len(chunks2):
        m = rem1 if rem1 < rem2 else rem2
        if not _spans_equal(
            g1,
            chunks1[i][0],
            o1,
            g2,
            chunks2[j][0],
            o2,
            m,
            memo,
            stats,
        ):
            result = False
            break
        o1 += m
        o2 += m
        rem1 -= m
        rem2 -= m
        if rem1 == 0:
            i += 1
            if i < len(chunks1):
                o1 = chunks1[i][1]
                rem1 = chunks1[i][2]
        if rem2 == 0:
            j += 1
            if j < len(chunks2):
                o2 = chunks2[j][1]
                rem2 = chunks2[j][2]
    if result and (i != len(chunks1) or j != len(chunks2)):
        raise AssertionError("aligned SLP range decomposition did not consume both sides")
    memo[key] = result
    return result


def slp_equal_exact(g1: SLP, g2: SLP) -> Dict[str, object]:
    """Exact equality of two SLP expansions without materializing either.

    Exact range decomposition: whenever both sides address the same span in
    the same grammar the check short-circuits; terminal chunks compare values.
    Worst-case work is bounded by the number of aligned symbol-span pairs
    visited (recorded as ``calls``), never by allocating an expanded string.
    """
    if g1.total_length != g2.total_length:
        return {
            "equal": False,
            "calls": 1,
            "memo_hits": 0,
            "same_span_shortcuts": 0,
            "terminal_equal_shortcuts": 0,
            "reason": "length_mismatch",
        }
    stats = {
        "calls": 0,
        "memo_hits": 0,
        "same_span_shortcuts": 0,
        "terminal_equal_shortcuts": 0,
    }
    if g1 is g2:
        return {
            "equal": True,
            "calls": 1,
            "memo_hits": 0,
            "same_span_shortcuts": 1,
            "terminal_equal_shortcuts": 0,
            "reason": "identical_object",
        }
    memo: Dict[Tuple[int, int, int, int, int, int, int], bool] = {}
    equal = _spans_equal(
        g1,
        g1.start,
        0,
        g2,
        g2.start,
        0,
        g1.total_length,
        memo,
        stats,
    )
    return {
        "equal": bool(equal),
        "calls": stats["calls"],
        "memo_hits": stats["memo_hits"],
        "same_span_shortcuts": stats["same_span_shortcuts"],
        "terminal_equal_shortcuts": stats["terminal_equal_shortcuts"],
    }


# ---------------------------------------------------------------------------
# Balanced dyadic repeated-block DAG
# ---------------------------------------------------------------------------


class BlockDAG:
    """Hash-consed balanced repeated-block DAG over a binary sequence.

    Node ids 0 and 1 are terminal bits.  Internal nodes start at id 2 and are
    tuples ``(span_length, left_id, right_id)``; every span splits into
    ``left_length = length // 2`` and ``right_length = length - left_length``.
    Identical aligned sub-blocks share a node id.
    """

    __slots__ = ("length", "nodes", "unique", "root", "_gid")

    def __init__(self, length: int) -> None:
        if length < 1:
            raise ValueError("BlockDAG needs a positive sequence length")
        self.length = int(length)
        self.nodes: List[Optional[Tuple[int, int, int]]] = [None, None]
        self.unique: Dict[Tuple[int, int, int], int] = {}
        self.root = 0
        self._gid = _next_slp_gid()

    @classmethod
    def build(cls, sequence: Sequence[int]) -> "BlockDAG":
        n = len(sequence)
        dag = cls(n)
        if any(int(b) not in (0, 1) for b in sequence):
            raise ValueError("BlockDAG is defined over binary symbols only")

        def rec(start: int, length: int) -> int:
            if length == 1:
                return int(sequence[start])
            left_len = length // 2
            right_len = length - left_len
            left = rec(start, left_len)
            right = rec(start + left_len, right_len)
            key = (length, left, right)
            found = dag.unique.get(key)
            if found is not None:
                return found
            nid = len(dag.nodes)
            dag.nodes.append(key)
            dag.unique[key] = nid
            return nid

        dag.root = rec(0, n)
        return dag

    def internal_count(self) -> int:
        return len(self.nodes) - 2

    def expand(self) -> Tuple[int, ...]:
        out: List[int] = []
        stack: List[int] = [self.root]
        while stack:
            node = stack.pop()
            if node < 2:
                out.append(node)
            else:
                span_len, left, right = self.nodes[node]
                stack.append(right)
                stack.append(left)
        return tuple(out)

    def symbol_at(self, pos: int) -> Tuple[int, int]:
        if pos < 0 or pos >= self.length:
            raise IndexError("position outside BlockDAG")
        node = self.root
        span_len = self.length
        visits = 0
        while node >= 2:
            visits += 1
            node_len, left, right = self.nodes[node]
            if node_len != span_len:
                raise AssertionError("span length mismatch")
            left_len = span_len // 2
            if pos < left_len:
                node = left
                span_len = left_len
            else:
                pos -= left_len
                node = right
                span_len = span_len - left_len
        return node, visits

    def slice_symbols(self, start: int, length: int) -> Tuple[List[int], int]:
        """Extract a contiguous bit range without expanding other blocks."""
        if start < 0 or length < 0 or start + length > self.length:
            raise IndexError("slice outside BlockDAG")
        if length == 0:
            return [], 0
        end = start + length
        out: List[int] = []
        visits = 0
        stack: List[Tuple[int, int, int]] = [(self.root, 0, self.length)]
        while stack:
            node, off, span_len = stack.pop()
            if off + span_len <= start or off >= end:
                continue
            if node < 2:
                out.append(node)
                continue
            visits += 1
            _, left, right = self.nodes[node]
            left_len = span_len // 2
            right_len = span_len - left_len
            stack.append((right, off + left_len, right_len))
            stack.append((left, off, left_len))
        return out, visits

    def equal_exact(self, other: "BlockDAG") -> Dict[str, object]:
        if self.length != other.length:
            return {"equal": False, "calls": 1, "leaf_checks": 0}
        if self is other:
            return {"equal": True, "calls": 1, "leaf_checks": 0}
        stats = {"calls": 0, "leaf_checks": 0}
        memo: Dict[Tuple[int, int], bool] = {}

        def rec(a: int, b: int) -> bool:
            key = (a, b)
            cached = memo.get(key)
            if cached is not None:
                return cached
            stats["calls"] += 1
            if a < 2 or b < 2:
                stats["leaf_checks"] += 1
                result = a == b
                memo[key] = result
                return result
            na = self.nodes[a]
            nb = other.nodes[b]
            if na is None or nb is None or na[0] != nb[0]:
                memo[key] = False
                return False
            result = rec(na[1], nb[1]) and rec(na[2], nb[2])
            memo[key] = result
            return result

        equal = rec(self.root, other.root)
        return {
            "equal": bool(equal),
            "calls": stats["calls"],
            "leaf_checks": stats["leaf_checks"],
        }

    def update_bit(self, pos: int, new_bit: int) -> Dict[str, object]:
        """Path-copy point update, appending only changed path nodes.

        Mutates this DAG's node/unique tables by appending new nodes; old nodes
        remain allocated (reported as dead storage).  Returns exact accounting.
        """
        if new_bit not in (0, 1):
            raise ValueError("new_bit must be 0 or 1")
        if pos < 0 or pos >= self.length:
            raise IndexError("position outside BlockDAG")
        nodes = self.nodes
        unique = self.unique
        before = len(nodes)
        path_visits = 0

        def rec_pos(node: int, span_len: int, local_pos: int) -> int:
            nonlocal path_visits
            path_visits += 1
            if span_len == 1:
                return int(new_bit)
            node_len, left, right = nodes[node]
            if node_len != span_len:
                raise AssertionError("span length mismatch")
            left_len = span_len // 2
            if local_pos < left_len:
                new_left = rec_pos(left, left_len, local_pos)
                new_right = right
            else:
                new_left = left
                new_right = rec_pos(right, span_len - left_len, local_pos - left_len)
            if new_left == left and new_right == right:
                return node
            key = (span_len, new_left, new_right)
            found = unique.get(key)
            if found is not None:
                return found
            nid = len(nodes)
            nodes.append(key)
            unique[key] = nid
            return nid

        old_root = self.root
        new_root = rec_pos(old_root, self.length, pos)
        self.root = new_root
        nodes_added = len(nodes) - before
        reachable = self.reachable_internal_count()
        return {
            "changed": new_root != old_root,
            "nodes_added": nodes_added,
            "total_internal_nodes": len(nodes) - 2,
            "reachable_internal_nodes": reachable,
            "dead_internal_nodes": (len(nodes) - 2) - reachable,
            "path_depth": path_visits,
            "new_root": new_root,
        }

    def reachable_internal_count(self) -> int:
        seen: set[int] = set()
        stack: List[int] = [self.root]
        while stack:
            node = stack.pop()
            if node < 2 or node in seen:
                continue
            seen.add(node)
            _, left, right = self.nodes[node]
            stack.append(left)
            stack.append(right)
        return len(seen)

    def program_bits(self) -> Dict[str, int]:
        internal = self.internal_count()
        reachable = self.reachable_internal_count()
        child_bits = bit_width(internal + 2)
        length_bits = bit_width(self.length + 1)
        count_bits = bit_width(internal + 1)
        header_bits = length_bits + count_bits
        body_bits = internal * 2 * child_bits
        reachable_child_bits = bit_width(reachable + 2)
        reachable_body = reachable * 2 * reachable_child_bits
        compacted_header = length_bits + bit_width(reachable + 1)
        return {
            "program_bits": header_bits + body_bits,
            "header_bits": header_bits,
            "node_bits": body_bits,
            "internal_nodes": internal,
            "reachable_internal_nodes": reachable,
            "child_bits": child_bits,
            "max_depth": ceil_log2(self.length),
            "expanded_length": self.length,
            "compacted_program_bits": compacted_header + reachable_body,
        }


# ---------------------------------------------------------------------------
# Reduced ordered binary decision diagram (shared ROBDD)
# ---------------------------------------------------------------------------


class BDDManager:
    """Shared ROBDD manager for a fixed input-variable count and order.

    ``order`` lists actual input-bit indices from first (root) decision
    variable to last.  The default is descending bit index, ``[n-1, ..., 0]``,
    which makes truth-table intervals contiguous.  For a fixed ``n_vars`` and
    order, each Boolean function has one canonical root id, so comparing root
    tuples in the same manager is exact equality of the represented functions.
    """

    __slots__ = ("n_vars", "order", "nodes", "unique", "_gid")

    def __init__(self, n_vars: int, order: Optional[Sequence[int]] = None) -> None:
        if n_vars < 1:
            raise ValueError("n_vars must be positive")
        self.n_vars = int(n_vars)
        if order is None:
            self.order: Tuple[int, ...] = tuple(range(self.n_vars - 1, -1, -1))
        else:
            order_tuple = tuple(int(v) for v in order)
            if sorted(order_tuple) != list(range(self.n_vars)):
                raise ValueError("order must be a permutation of 0..n_vars-1")
            self.order = order_tuple
        # Node (level, low, high); ids 0 and 1 are the terminals False/True.
        self.nodes: List[Optional[Tuple[int, int, int]]] = [None, None]
        self.unique: Dict[Tuple[int, int, int], int] = {}
        self._gid = _next_slp_gid()

    def mk(self, level: int, low: int, high: int) -> int:
        if low == high:
            return low
        key = (level, low, high)
        found = self.unique.get(key)
        if found is not None:
            return found
        nid = len(self.nodes)
        self.nodes.append(key)
        self.unique[key] = nid
        return nid

    @property
    def default_contiguous_order(self) -> bool:
        return self.order == tuple(range(self.n_vars - 1, -1, -1))

    def build_column(self, column_bits: Sequence[int]) -> int:
        """Build a root for a truth table indexed by the input bitmask."""
        if not self.default_contiguous_order:
            raise NotImplementedError(
                "build_column implements the default contiguous descending order"
            )
        length = 1 << self.n_vars
        if len(column_bits) != length:
            raise ValueError("column length must be 2**n_vars")
        prefix = [0] * (length + 1)
        for i, value in enumerate(column_bits):
            if value not in (0, 1):
                raise ValueError("column entries must be bits")
            prefix[i + 1] = prefix[i] + int(value)

        def rec(level: int, start: int, seg_len: int) -> int:
            ones = prefix[start + seg_len] - prefix[start]
            if ones == 0:
                return 0
            if ones == seg_len:
                return 1
            if level == self.n_vars:  # pragma: no cover
                raise AssertionError("non-uniform segment at leaf")
            half = seg_len // 2
            low = rec(level + 1, start, half)
            high = rec(level + 1, start + half, half)
            return self.mk(level, low, high)

        return rec(0, 0, length)

    def build_table(self, columns: Sequence[Sequence[int]]) -> Tuple[int, ...]:
        roots = [self.build_column(col) for col in columns]
        return tuple(roots)

    def eval_root(self, root: int, input_index: int) -> Tuple[int, int]:
        """Evaluate one root on one input assignment without expansion."""
        node = root
        visits = 0
        while node >= 2:
            visits += 1
            level, low, high = self.nodes[node]
            bit_index = self.order[level]
            if (input_index >> bit_index) & 1:
                node = high
            else:
                node = low
        return node, visits

    def eval_roots(
        self, roots: Sequence[int], input_index: int
    ) -> Tuple[Tuple[int, ...], int]:
        values: List[int] = []
        total_visits = 0
        for root in roots:
            value, visits = self.eval_root(root, input_index)
            values.append(value)
            total_visits += visits
        return tuple(values), total_visits

    def reachable_internal_nodes(self, roots: Sequence[int]) -> Tuple[int, ...]:
        seen: set[int] = set()
        stack: List[int] = [int(r) for r in roots]
        while stack:
            node = stack.pop()
            if node < 2 or node in seen:
                continue
            seen.add(node)
            _, low, high = self.nodes[node]
            stack.append(low)
            stack.append(high)
        return tuple(sorted(seen))

    def program_bits(self, roots: Sequence[int]) -> Dict[str, int]:
        reachable = self.reachable_internal_nodes(roots)
        n_reach = len(reachable)
        n_cols = len(roots)
        child_bits = bit_width(n_reach + 2)
        var_bits = bit_width(self.n_vars)
        header_bits = (
            bit_width(self.n_vars + 1)
            + bit_width(n_cols + 1)
            + bit_width(n_reach + 1)
        )
        node_bits = n_reach * (var_bits + 2 * child_bits)
        root_bits = n_cols * child_bits
        return {
            "program_bits": header_bits + node_bits + root_bits,
            "header_bits": header_bits,
            "node_bits": node_bits,
            "root_table_bits": root_bits,
            "reachable_nodes": n_reach,
            "internal_nodes_manager_total": len(self.nodes) - 2,
            "child_bits": child_bits,
            "var_bits": var_bits,
            "root_equality_checks": n_cols,
            "variable_order": list(self.order),
            "variable_order_table_bits_canonical": 0,
            "variable_order_table_bits_materialized": self.n_vars
            * bit_width(self.n_vars),
            "expanded_truth_bits": n_cols * (1 << self.n_vars),
        }

    def flip_assignment(self, root: int, input_index: int) -> Dict[str, object]:
        """Return root for the function with one assignment's value flipped.

        Path-copy update through the shared manager; exact, never evaluates
        unrelated assignments.  Counts node visits and newly allocated nodes.
        """
        if input_index < 0 or input_index >= (1 << self.n_vars):
            raise IndexError("input_index outside domain")
        before_nodes = len(self.nodes)
        visits = 0

        def rec(node: int, level: int) -> int:
            nonlocal visits
            visits += 1
            if level == self.n_vars:
                if node >= 2:  # pragma: no cover
                    raise AssertionError("nonterminal at exhausted variable levels")
                return 1 - node
            bit_index = self.order[level]
            bit = (input_index >> bit_index) & 1
            if node < 2:
                if bit == 0:
                    new_low = rec(node, level + 1)
                    return self.mk(level, new_low, node)
                new_high = rec(node, level + 1)
                return self.mk(level, node, new_high)
            node_level, low, high = self.nodes[node]
            if node_level > level:
                if bit == 0:
                    new_low = rec(node, level + 1)
                    return self.mk(level, new_low, node)
                new_high = rec(node, level + 1)
                return self.mk(level, node, new_high)
            if node_level == level:
                if bit == 0:
                    new_low = rec(low, level + 1)
                    return self.mk(level, new_low, high)
                new_high = rec(high, level + 1)
                return self.mk(level, low, new_high)
            raise AssertionError("node level precedes current level")  # pragma: no cover

        new_root = rec(root, 0)
        nodes_added = len(self.nodes) - before_nodes
        return {
            "new_root": new_root,
            "visits": visits,
            "nodes_added": nodes_added,
        }


def bdd_roots_equal(
    manager: BDDManager, roots_a: Sequence[int], roots_b: Sequence[int]
) -> Dict[str, object]:
    """Exact canonical equality of two output-root vectors in one manager."""
    if len(roots_a) != len(roots_b):
        return {"equal": False, "root_comparisons": 0, "reason": "column_mismatch"}
    comparisons = 0
    for a, b in zip(roots_a, roots_b):
        comparisons += 1
        if a != b:
            return {"equal": False, "root_comparisons": comparisons}
    return {"equal": True, "root_comparisons": comparisons}


def bdd_roots_equal_by_evaluation(
    manager: BDDManager, roots_a: Sequence[int], roots_b: Sequence[int]
) -> bool:
    """Independent full-domain cross-check used only in verification/tests."""
    if len(roots_a) != len(roots_b):
        return False
    for input_index in range(1 << manager.n_vars):
        for a, b in zip(roots_a, roots_b):
            va, _ = manager.eval_root(a, input_index)
            vb, _ = manager.eval_root(b, input_index)
            if va != vb:
                return False
    return True


# ---------------------------------------------------------------------------
# Exact ratio and accounting helpers
# ---------------------------------------------------------------------------


def exact_ratio(numerator: int, denominator: int) -> Dict[str, str]:
    """Exact integer ratio as a reduced Fraction string plus decimal display."""
    if denominator <= 0:
        raise ValueError("ratio denominator must be positive")
    frac = Fraction(int(numerator), int(denominator))
    return {
        "exact": f"{frac.numerator}/{frac.denominator}",
        "decimal": f"{float(frac):.6f}",
        "numerator": int(numerator),
        "denominator": int(denominator),
    }


def table_metadata_bits(n_vars: int, n_outputs: int) -> int:
    """Declared interface descriptor: three width fields for the finite table."""
    rows = 1 << n_vars
    return bit_width(n_vars + 1) + bit_width(n_outputs + 1) + bit_width(rows + 1)


def materialized_encoder_table_bits(num_rows: int, payload_bits: int) -> int:
    """Generic key->payload-offset encoder table for arbitrary lookup.

    One offset field per input assignment, wide enough to address any payload
    bit start ``0..payload_bits-1``.  The declared dense binary ordering used
    by our tables needs zero stored encoder bits, so this is reported
    separately to expose when interface/encoder storage dominates compression.
    """
    if num_rows < 1 or payload_bits < 1:
        raise ValueError("positive num_rows and payload_bits required")
    return num_rows * bit_width(payload_bits + 1)
