"""Hierarchical (DAG/SLP-style) transducer programs for CA spacetime regions.

Program nodes
-------------
``OPEN_REPEAT(rule, width)``
    One synchronous open-block step on a homogeneous width-``width`` row with
    external boundary pair ``(L, R)``.  Stores the rule (shared rule library)
    and the width; it does not expand the width into per-cell program nodes.
``SERIES(A, B)``
    Vertical/time composition of two open blocks with the same width.
    ``A`` runs first; its top row feeds ``B``'s initial row; boundary streams
    and endpoint traces concatenate.
``PARALLEL(A, B)``
    Side-by-side coupled composition of two open blocks with the same horizon.
    The local rule at cell ``i`` is read from ``A`` (``i < width(A)``) or
    ``B`` (``i >= width(A)``); the two blocks share their adjacent boundary
    cells at every time layer.
``FEEDBACK(A)``
    Wrap an open block ``A`` into a closed ring by feeding each time layer's
    right endpoint trace back as the left boundary input and vice versa.

Repeated blocks use balanced binary sharing: ``series_power(base, k)`` builds
``P_j = SERIES(P_{j-1}, P_{j-1})`` and combines binary digits of ``k``, so the
program DAG has ``O(log k)`` SERIES nodes rather than ``k`` unrolled copies.

Cost model (declared explicitly, reported componentwise)
--------------------------------------------------------
* ``program_node_bits``: 3-bit opcode + child references of fixed width
  ``ceil(log2(max(1,node_count)))``, plus primitive rule index and width
  metadata.
* ``rule_library_bits``: 16 bits per distinct rule (shared once per program).
* ``external_port_table_bits``: one direction bit plus a port-index of width
  ``ceil(log2(max(1,n_ports)))`` for each external input/output bit.
* ``residual_interface_bits``: explicit wiring cost of every composition node
  (SERIES shared row wires + boundary split; PARALLEL and FEEDBACK cross-links
  per time layer).  These are the residual interface overheads.
* ``encoder_bits = 0``: external configurations are raw ordered port bits
  (identity wiring), so no state-encoder table is needed.

Runtime is counted separately in exact rule evaluations, rule-lookup calls and
measured wall-clock time; hierarchical program compression does not imply a
matching query speedup.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import ca


def ceil_log2(n: int) -> int:
    if n <= 0:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class ProgramNode:
    id: int
    op: str  # "open_repeat", "series", "parallel", "feedback"
    width: int
    horizon: int
    rule: int = 0
    children: Tuple[int, ...] = ()


class ProgramBuilder:
    def __init__(self) -> None:
        self.nodes: List[ProgramNode] = []
        self._index: Dict[Tuple, int] = {}

    def _new(self, op: str, width: int, horizon: int, rule: int = 0, children: Sequence[int] = ()) -> int:
        key = (op, width, horizon, rule, tuple(children))
        if key in self._index:
            return self._index[key]
        nid = len(self.nodes)
        self.nodes.append(ProgramNode(nid, op, width, horizon, rule, tuple(children)))
        self._index[key] = nid
        return nid

    def open_repeat(self, rule: int, width: int) -> int:
        if width < 1:
            raise ValueError("width must be positive")
        return self._new("open_repeat", width, 1, rule=rule)

    def series(self, a: int, b: int) -> int:
        na, nb = self.nodes[a], self.nodes[b]
        if na.width != nb.width:
            raise ValueError("series width mismatch")
        if na.op == "feedback" or nb.op == "feedback":
            raise ValueError("series of closed-ring feedback nodes is not defined")
        return self._new("series", na.width, na.horizon + nb.horizon, children=(a, b))

    def parallel(self, a: int, b: int) -> int:
        na, nb = self.nodes[a], self.nodes[b]
        if na.horizon != nb.horizon:
            raise ValueError("parallel horizon mismatch")
        if na.op == "feedback" or nb.op == "feedback":
            raise ValueError("parallel of closed-ring feedback nodes is not defined")
        return self._new("parallel", na.width + nb.width, na.horizon, children=(a, b))

    def feedback(self, a: int) -> int:
        na = self.nodes[a]
        if na.op == "feedback":
            raise ValueError("nested feedback is not defined")
        return self._new("feedback", na.width, na.horizon, children=(a,))

    def series_power(self, base: int, k: int) -> int:
        if k < 1:
            raise ValueError("series_power count must be positive")
        if k == 1:
            return base
        # P_j = base repeated 2^j times, shared by DAG hash-consing.
        powers = [base]
        j = 1
        while (1 << j) <= k:
            prev = powers[-1]
            powers.append(self.series(prev, prev))
            j += 1
        result = -1
        rem = k
        bit = 0
        while rem:
            if rem & 1:
                result = powers[bit] if result == -1 else self.series(result, powers[bit])
            rem >>= 1
            bit += 1
        return result

    def reachable(self, root: int) -> List[int]:
        seen: Set[int] = set()
        stack = [root]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            for ch in self.nodes[i].children:
                if ch not in seen:
                    stack.append(ch)
        return sorted(seen)


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def program_metrics(root: int, builder: ProgramBuilder, observe: str = "top") -> Dict[str, int]:
    ids = builder.reachable(root)
    n = max(1, len(ids))
    ref = max(1, ceil_log2(n))
    rules = sorted({builder.nodes[i].rule for i in ids if builder.nodes[i].op == "open_repeat"})
    rule_idx_bits = max(1, ceil_log2(max(1, len(rules))))
    root_node = builder.nodes[root]
    w, h = root_node.width, root_node.horizon
    if root_node.op == "feedback":
        if observe == "top":
            n_outputs = w
        elif observe == "spacetime":
            n_outputs = w * h
        else:
            raise ValueError(observe)
        n_inputs = w
        expanded_cells = w * h
        kind = "ring"
    else:
        n_inputs = w + 2 * h
        n_outputs = w + 2 * h
        expanded_cells = w * h
        kind = "open"
    program_node_bits = 0
    residual_interface_bits = 0
    residual_interface_bits_regular = 0
    op_counts: Dict[str, int] = {}
    for i in ids:
        node = builder.nodes[i]
        op_counts[node.op] = op_counts.get(node.op, 0) + 1
        if node.op == "open_repeat":
            program_node_bits += 3 + rule_idx_bits + max(1, ceil_log2(node.width + 1))
        elif node.op in ("series", "parallel"):
            program_node_bits += 3 + 2 * ref
            a, b = (builder.nodes[ch] for ch in node.children)
            if node.op == "series":
                ww = a.width
                residual_interface_bits += ww * max(1, ceil_log2(max(1, ww))) + max(
                    1, ceil_log2(a.horizon + 1)
                )
                residual_interface_bits_regular += max(1, ceil_log2(a.horizon + 1))
            else:
                hh = a.horizon
                total_w = a.width + b.width
                residual_interface_bits += 2 * hh * (
                    1 + max(1, ceil_log2(max(1, total_w)))
                )
                residual_interface_bits_regular += max(1, ceil_log2(a.width + 1))
        elif node.op == "feedback":
            program_node_bits += 3 + ref
            hh = node.horizon
            ww = node.width
            residual_interface_bits += 2 * hh * (
                1 + max(1, ceil_log2(max(1, ww + 2 * hh)))
            )
            residual_interface_bits_regular += max(1, ceil_log2(ww + 1)) + max(
                1, ceil_log2(hh + 1)
            )
        else:
            raise ValueError(node.op)
    program_node_bits += ref  # root reference
    rule_library_bits = 16 * len(rules)
    n_ports = n_inputs + n_outputs
    port_table_bits = n_ports * (1 + max(1, ceil_log2(max(1, n_ports))))
    total_regular = (
        program_node_bits
        + rule_library_bits
        + port_table_bits
        + residual_interface_bits_regular
    )
    return {
        "kind": kind,
        "observe": observe,
        "reachable_nodes": len(ids),
        "op_counts": op_counts,
        "width": w,
        "horizon": h,
        "input_count": n_inputs,
        "output_count": n_outputs,
        "expanded_cells": expanded_cells,
        "expanded_area_bits": expanded_cells,
        "distinct_rules": len(rules),
        "program_node_bits": program_node_bits,
        "rule_library_bits": rule_library_bits,
        "external_port_table_bits": port_table_bits,
        "residual_interface_bits": residual_interface_bits,
        "residual_interface_bits_regular": residual_interface_bits_regular,
        "total_program_bits": (
            program_node_bits
            + rule_library_bits
            + port_table_bits
            + residual_interface_bits
        ),
        "total_program_bits_regular_interface": total_regular,
        "encoder_bits": 0,
    }


# ---------------------------------------------------------------------------
# Exact rule schedule and evaluation
# ---------------------------------------------------------------------------


def _rule_at(
    builder: ProgramBuilder, node_id: int, cell: int, t: int, counter: Dict[str, int]
) -> int:
    counter["rule_at_calls"] = counter.get("rule_at_calls", 0) + 1
    node = builder.nodes[node_id]
    if node.op == "open_repeat":
        if not (0 <= cell < node.width and t == 0):
            raise IndexError((node.id, cell, t))
        return node.rule
    if node.op == "series":
        a, b = (builder.nodes[ch] for ch in node.children)
        if t < a.horizon:
            return _rule_at(builder, node.children[0], cell, t, counter)
        return _rule_at(builder, node.children[1], cell, t - a.horizon, counter)
    if node.op == "parallel":
        a, b = (builder.nodes[ch] for ch in node.children)
        if cell < a.width:
            return _rule_at(builder, node.children[0], cell, t, counter)
        return _rule_at(builder, node.children[1], cell - a.width, t, counter)
    raise ValueError(f"cannot read open rule schedule from {node.op}")


def eval_open_program(
    builder: ProgramBuilder,
    root: int,
    row: Sequence[int],
    boundaries: Sequence[Tuple[int, int]],
) -> dict:
    """Evaluate an open-block program on a concrete initial row/boundary stream."""
    node = builder.nodes[root]
    if node.op == "feedback":
        raise ValueError("use eval_feedback_program for a ring program")
    w, h = node.width, node.horizon
    if len(row) != w or len(boundaries) != h:
        raise ValueError("shape mismatch")
    x = tuple(int(b) & 1 for b in row)
    lt: List[int] = []
    rt: List[int] = []
    counter: Dict[str, int] = {"rule_at_calls": 0, "rule_evals": 0}
    for t in range(h):
        lt.append(x[0])
        rt.append(x[w - 1])
        left, right = boundaries[t]
        new_row: List[int] = []
        for i in range(w):
            rule = _rule_at(builder, root, i, t, counter)
            l = left if i == 0 else x[i - 1]
            c = x[i]
            r = right if i == w - 1 else x[i + 1]
            new_row.append(ca.rule_bit(rule, l, c, r))
            counter["rule_evals"] += 1
        x = tuple(new_row)
    return {
        "top": x,
        "lt": tuple(lt),
        "rt": tuple(rt),
        "rule_evals": counter["rule_evals"],
        "rule_at_calls": counter["rule_at_calls"],
    }


def eval_feedback_program(
    builder: ProgramBuilder,
    root: int,
    row: Sequence[int],
    observe: str = "top",
) -> dict:
    """Evaluate a closed-ring feedback program on a concrete initial row."""
    node = builder.nodes[root]
    if node.op != "feedback":
        raise ValueError("not a feedback program")
    child = node.children[0]
    w, h = node.width, node.horizon
    if len(row) != w:
        raise ValueError("shape mismatch")
    x = tuple(int(b) & 1 for b in row)
    counter: Dict[str, int] = {"rule_at_calls": 0, "rule_evals": 0}
    rows: List[Tuple[int, ...]] = []
    for t in range(h):
        rules = [_rule_at(builder, child, i, t, counter) for i in range(w)]
        new_row = []
        for i in range(w):
            l = x[(i - 1) % w]
            c = x[i]
            r = x[(i + 1) % w]
            new_row.append(ca.rule_bit(rules[i], l, c, r))
            counter["rule_evals"] += 1
        x = tuple(new_row)
        rows.append(x)
    if observe == "top":
        return {
            "top": x,
            "rule_evals": counter["rule_evals"],
            "rule_at_calls": counter["rule_at_calls"],
        }
    if observe == "spacetime":
        return {
            "spacetime": tuple(b for r in rows for b in r),
            "rule_evals": counter["rule_evals"],
            "rule_at_calls": counter["rule_at_calls"],
        }
    raise ValueError(observe)


def query_cell_ring(
    builder: ProgramBuilder,
    root: int,
    row: Sequence[int],
    t: int,
    cell: int,
) -> dict:
    """Single-cell causal-cone query on a feedback/ring program (no full grid)."""
    node = builder.nodes[root]
    if node.op != "feedback":
        raise ValueError("not a feedback program")
    child = node.children[0]
    w, h = node.width, node.horizon
    if not (0 <= t <= h) or len(row) != w:
        raise ValueError("bad query/time/row")
    memo: Dict[Tuple[int, int], int] = {}
    counter: Dict[str, int] = {"rule_at_calls": 0, "rule_evals": 0, "cache_hits": 0}

    def rec(s: int, j: int) -> int:
        jj = j % w
        key = (s, jj)
        if key in memo:
            counter["cache_hits"] += 1
            return memo[key]
        if s == 0:
            val = int(row[jj]) & 1
        else:
            rule = _rule_at(builder, child, jj, s - 1, counter)
            left = rec(s - 1, jj - 1)
            center = rec(s - 1, jj)
            right = rec(s - 1, jj + 1)
            val = ca.rule_bit(rule, left, center, right)
            counter["rule_evals"] += 1
        memo[key] = val
        return val

    value = rec(t, cell)
    return {
        "value": value,
        "cells_evaluated": len(memo),
        "rule_evals": counter["rule_evals"],
        "rule_at_calls": counter["rule_at_calls"],
        "cache_hits": counter["cache_hits"],
    }


def query_cell_open(
    builder: ProgramBuilder,
    root: int,
    row: Sequence[int],
    boundaries: Sequence[Tuple[int, int]],
    t: int,
    cell: int,
) -> dict:
    """Single-cell causal-cone query on an open-block program."""
    node = builder.nodes[root]
    if node.op == "feedback":
        raise ValueError("use query_cell_ring for feedback")
    w, h = node.width, node.horizon
    if not (0 <= t <= h) or not (0 <= cell < w) or len(row) != w or len(boundaries) != h:
        raise ValueError("bad query/time/shape")
    memo: Dict[Tuple[int, int], int] = {}
    counter: Dict[str, int] = {"rule_at_calls": 0, "rule_evals": 0, "cache_hits": 0}

    def rec(s: int, j: int) -> int:
        key = (s, j)
        if key in memo:
            counter["cache_hits"] += 1
            return memo[key]
        if s == 0:
            val = int(row[j]) & 1
        else:
            rule = _rule_at(builder, root, j, s - 1, counter)
            if j == 0:
                left = boundaries[s - 1][0]
            else:
                left = rec(s - 1, j - 1)
            center = rec(s - 1, j)
            if j == w - 1:
                right = boundaries[s - 1][1]
            else:
                right = rec(s - 1, j + 1)
            val = ca.rule_bit(rule, left, center, right)
            counter["rule_evals"] += 1
        memo[key] = val
        return val

    value = rec(t, cell)
    return {
        "value": value,
        "cells_evaluated": len(memo),
        "rule_evals": counter["rule_evals"],
        "rule_at_calls": counter["rule_at_calls"],
        "cache_hits": counter["cache_hits"],
    }


# ---------------------------------------------------------------------------
# Canonical builders
# ---------------------------------------------------------------------------


def build_open_program(rule: int, w: int, h: int) -> Tuple[ProgramBuilder, int]:
    b = ProgramBuilder()
    base = b.open_repeat(rule, w)
    root = b.series_power(base, h)
    return b, root


def build_ring_program(rule: int, n: int, h: int) -> Tuple[ProgramBuilder, int]:
    b = ProgramBuilder()
    base = b.open_repeat(rule, n)
    open_root = b.series_power(base, h)
    root = b.feedback(open_root)
    return b, root


def build_parallel_program(
    rule_a: int, w_a: int, rule_b: int, w_b: int, h: int, repeat_b: int = 1
) -> Tuple[ProgramBuilder, int]:
    """Build a side-by-side coupled block: A width w_a plus B repeated repeat_b times."""
    b = ProgramBuilder()
    a = b.open_repeat(rule_a, w_a)
    bbase = b.open_repeat(rule_b, w_b)
    # Spatial repetition via binary parallel DAG sharing.
    pieces = [bbase]
    j = 1
    while (1 << j) <= repeat_b:
        prev = pieces[-1]
        pieces.append(b.parallel(prev, prev))
        j += 1
    right = -1
    rem = repeat_b
    bit = 0
    while rem:
        if rem & 1:
            right = pieces[bit] if right == -1 else b.parallel(right, pieces[bit])
        rem >>= 1
        bit += 1
    # Both sides must have the same horizon before parallel composition.
    left = a if h == 1 else b.series_power(a, h)
    right = right if h == 1 else b.series_power(right, h)
    return b, b.parallel(left, right)
