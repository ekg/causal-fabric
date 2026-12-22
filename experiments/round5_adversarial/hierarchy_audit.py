"""Round-5 lane-8 independent audit of grammar/DAG-compressed CA spacetime.

Fresh minimal SLP/DAG over an elementary-CA layer, with exact expansion
comparison on all inputs, held-out nonlinear/linear rules, exact series
composition for open rectangles with boundary traces, and declared size/query
accounting.  No other Round-5 lane module is imported.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Mapping, Sequence, Tuple


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> (4 * left + 2 * centre + right)) & 1


def ring_step(rule: int, row: Sequence[int]) -> Tuple[int, ...]:
    n = len(row)
    return tuple(
        rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    )


def ring_evolve(rule: int, row: Sequence[int], t: int) -> Tuple[int, ...]:
    cur = tuple(row)
    for _ in range(t):
        cur = ring_step(rule, cur)
    return cur


def open_block_direct(
    rule: int,
    x0: Sequence[int],
    left_bits: Sequence[int],
    right_bits: Sequence[int],
) -> Dict[str, Any]:
    """Direct open-block evolution with pre-update endpoint trace emission."""
    h = len(left_bits)
    w = len(x0)
    cur = list(x0)
    traces = []
    for t in range(h):
        traces.append((cur[0], cur[w - 1]))
        nxt = []
        for i in range(w):
            l = left_bits[t] if i == 0 else cur[i - 1]
            c = cur[i]
            r = right_bits[t] if i == w - 1 else cur[i + 1]
            nxt.append(rule_bit(rule, l, c, r))
        cur = nxt
    return {"final": tuple(cur), "trace_pairs": traces}


# ---------------------------------------------------------------------------
# Fresh SLP/DAG program
# ---------------------------------------------------------------------------


class DAGNode:
    pass


class LayerNode(DAGNode):
    def __init__(self, rule: int, w: int) -> None:
        self.rule = rule
        self.w = w


class SeriesNode(DAGNode):
    def __init__(self, left: int, right: int) -> None:
        self.left = left
        self.right = right


class RepeatNode(DAGNode):
    def __init__(self, child: int, count: int) -> None:
        self.child = child
        self.count = count


class Program:
    def __init__(self, nodes: Sequence[DAGNode], root: int) -> None:
        self.nodes = list(nodes)
        self.root = int(root)

    def eval(self, row: Sequence[int]) -> Tuple[Tuple[int, ...], Dict[str, Any]]:
        """Evaluate one input row; count node evals, gate evals, layer steps."""
        counters = {"node_evals": 0, "gate_evals": 0, "layer_steps": 0}

        def ev(idx: int, x: Tuple[int, ...]) -> Tuple[int, ...]:
            node = self.nodes[idx]
            counters["node_evals"] += 1
            if isinstance(node, LayerNode):
                counters["layer_steps"] += 1
                counters["gate_evals"] += node.w
                return ring_step(node.rule, x)
            if isinstance(node, SeriesNode):
                y = ev(node.left, x)
                return ev(node.right, y)
            if isinstance(node, RepeatNode):
                cur = x
                for _ in range(node.count):
                    cur = ev(node.child, cur)
                return cur
            raise TypeError(node)

        y = ev(self.root, tuple(row))
        return y, counters


def build_power_program(rule: int, w: int, t: int, mode: str = "slp") -> Program:
    nodes: List[DAGNode] = [LayerNode(rule, w)]
    if t == 1:
        return Program(nodes, 0)
    if mode == "repeat":
        nodes.append(RepeatNode(0, t))
        return Program(nodes, 1)
    if mode == "slp":
        roots = [0]
        powers = [1]
        while powers[-1] * 2 <= t:
            idx = len(nodes)
            nodes.append(SeriesNode(roots[-1], roots[-1]))
            roots.append(idx)
            powers.append(powers[-1] * 2)
        used = [idx for pw, idx in zip(powers, roots) if t & pw]
        cur = used[0]
        for idx in used[1:]:
            new = len(nodes)
            nodes.append(SeriesNode(cur, idx))
            cur = new
        return Program(nodes, cur)
    raise ValueError(mode)


def program_size(prog: Program) -> Dict[str, Any]:
    """Declared transparent program-bit accounting (exact integers).

    ``program_bits`` assumes the homogeneous ring wiring is implicit in the
    width field (a uniform CA layer).  ``explicit_wiring_program_bits`` also
    charges 3 neighbor-index fields (ceil_log2(w) bits each) for every output
    cell, so a heterogeneous or explicitly wired layer is not undercharged.
    """
    n = len(prog.nodes)
    ref_bits = (n - 1).bit_length() if n > 1 else 0
    op_bits = 3
    rule_bits = 8
    layer_payload = 0
    explicit_wiring = 0
    series_payload = 0
    repeat_payload = 0
    for node in prog.nodes:
        if isinstance(node, LayerNode):
            # width field plus rule id reference (rule atom stored once)
            layer_payload += op_bits + (node.w).bit_length() + ref_bits
            idx_bits = (node.w - 1).bit_length() if node.w > 1 else 0
            explicit_wiring += node.w * 3 * idx_bits
        elif isinstance(node, SeriesNode):
            series_payload += op_bits + 2 * ref_bits
        elif isinstance(node, RepeatNode):
            repeat_payload += op_bits + ref_bits + max(1, node.count.bit_length())
    total = rule_bits + layer_payload + series_payload + repeat_payload
    return {
        "nodes": n,
        "opcode_bits": op_bits * n,
        "child_ref_bits": ref_bits,
        "rule_bits": rule_bits,
        "layer_payload_bits": layer_payload,
        "series_payload_bits": series_payload,
        "repeat_payload_bits": repeat_payload,
        "program_bits": total,
        "explicit_wiring_bits": explicit_wiring,
        "explicit_wiring_program_bits": total + explicit_wiring,
        "wiring_convention": "program_bits assumes homogeneous uniform ring wiring implicit in width; explicit_wiring_program_bits charges per-cell neighbor indices",
    }


def unrolled_program_bits(rule: int, w: int, t: int) -> int:
    """Bits if each of the t identical layers were listed separately."""
    n = t
    ref_bits = (n - 1).bit_length() if n > 1 else 0
    layer_bits = 3 + (w).bit_length() + ref_bits
    return 8 + t * layer_bits


def flat_table_bits(w: int) -> int:
    """Explicit B_w -> B_w truth table bits (2^w entries x w output bits)."""
    return (1 << w) * w


# ---------------------------------------------------------------------------
# Exact equality checks on held-out rules
# ---------------------------------------------------------------------------


def equality_audit(
    rules: Sequence[int] = (30, 45, 110, 90, 150, 20, 102, 184, 235),
    widths: Sequence[int] = (2, 3),
    times: Sequence[int] = (1, 2, 3, 4),
) -> Dict[str, Any]:
    checks = 0
    mismatches = 0
    details = []
    for rule in rules:
        for w in widths:
            for t in times:
                for mode in ("repeat", "slp"):
                    prog = build_power_program(rule, w, t, mode)
                    for bits in product((0, 1), repeat=w):
                        y, counters = prog.eval(bits)
                        target = ring_evolve(rule, bits, t)
                        checks += 1
                        if y != target:
                            mismatches += 1
                        if counters["gate_evals"] != t * w:
                            mismatches += 1
                        if counters["layer_steps"] != t:
                            mismatches += 1
                details.append({
                    "rule": rule,
                    "w": w,
                    "t": t,
                    "slp_nodes": len(build_power_program(rule, w, t, "slp").nodes),
                    "repeat_nodes": len(build_power_program(rule, w, t, "repeat").nodes),
                    "unrolled_gate_count": t * w,
                    "flat_table_bits": flat_table_bits(w),
                })
    # also a bounded w=4 t=1,2 subset
    for rule in rules:
        for t in (1, 2):
            prog = build_power_program(rule, 4, t, "slp")
            for bits in product((0, 1), repeat=4):
                y, counters = prog.eval(bits)
                checks += 1
                if y != ring_evolve(rule, bits, t) or counters["gate_evals"] != t * 4:
                    mismatches += 1
    return {"checks": checks, "mismatches": mismatches, "rows": details}


def series_composition_audit(
    rules: Sequence[int] = (30, 45, 110, 90, 150),
    widths: Sequence[int] = (2, 3),
) -> Dict[str, Any]:
    """Verify series composition of two h=1 open blocks equals direct h=2."""
    checks = 0
    mismatches = 0
    for rule in rules:
        for w in widths:
            for x0 in product((0, 1), repeat=w):
                for l0, l1, r0, r1 in product((0, 1), repeat=4):
                    direct = open_block_direct(
                        rule, x0, (l0, l1), (r0, r1)
                    )
                    first = open_block_direct(rule, x0, (l0,), (r0,))
                    second = open_block_direct(
                        rule, first["final"], (l1,), (r1,)
                    )
                    composed_final = second["final"]
                    composed_traces = [first["trace_pairs"][0], second["trace_pairs"][0]]
                    checks += 1
                    if (
                        composed_final != direct["final"]
                        or composed_traces != direct["trace_pairs"]
                    ):
                        mismatches += 1
    return {"checks": checks, "mismatches": mismatches}


def cone_query_audit(
    rules: Sequence[int] = (30, 45, 110, 90, 150),
    widths: Sequence[int] = (3, 4),
    times: Sequence[int] = (1, 2, 3, 4),
) -> Dict[str, Any]:
    """Exact single-cell cone query agreement and cone eval count formula."""
    checks = 0
    mismatches = 0

    def cone_value(rule: int, w: int, t: int, cell: int, row: Sequence[int], memo: Dict[Tuple[int, int], int]) -> int:
        if t == 0:
            return row[cell % w]
        key = (t, cell % w)
        if key in memo:
            return memo[key]
        l = cone_value(rule, w, t - 1, (cell - 1) % w, row, memo)
        c = cone_value(rule, w, t - 1, cell % w, row, memo)
        r = cone_value(rule, w, t - 1, (cell + 1) % w, row, memo)
        v = rule_bit(rule, l, c, r)
        memo[key] = v
        return v

    formula_mismatches = 0
    for rule in rules:
        for w in widths:
            for t in times:
                expected_work = sum(min(w, 2 * r + 1) for r in range(t))
                for row in product((0, 1), repeat=w):
                    full = ring_evolve(rule, row, t)
                    for cell in range(w):
                        memo: Dict[Tuple[int, int], int] = {}
                        v = cone_value(rule, w, t, cell, row, memo)
                        checks += 1
                        if v != full[cell]:
                            mismatches += 1
                        if len(memo) != expected_work:
                            formula_mismatches += 1
    return {
        "checks": checks,
        "mismatches": mismatches,
        "cone_formula_mismatches": formula_mismatches,
    }


def accounting_audit(rule: int = 30, w: int = 6, t: int = 16) -> Dict[str, Any]:
    """Exact DAG size vs unrolled circuit vs flat table with query costs."""
    slp = build_power_program(rule, w, t, "slp")
    rep = build_power_program(rule, w, t, "repeat")
    return {
        "rule": rule,
        "w": w,
        "t": t,
        "slp": program_size(slp),
        "repeat": program_size(rep),
        "unrolled_circuit_bits": unrolled_program_bits(rule, w, t),
        "flat_table_bits": flat_table_bits(w),
        "dag_gate_evals_per_full_row_query": t * w,
        "flat_lookup_per_row_query": 1,
        "cone_evals_per_cell_query": sum(min(w, 2 * r + 1) for r in range(t)),
        "dag_bits_over_unrolled_circuit_bits": program_size(slp)["program_bits"]
        / unrolled_program_bits(rule, w, t),
        "flat_bits_over_dag_bits": flat_table_bits(w)
        / program_size(slp)["program_bits"],
    }


def accounting_sweep(
    rule: int = 30,
    widths: Sequence[int] = (3, 4, 6, 8, 10, 12),
    t: int = 16,
) -> List[Dict[str, Any]]:
    """Compact exact ratio sweep showing where compression appears."""
    rows = []
    for w in widths:
        slp = build_power_program(rule, w, t, "slp")
        rep = build_power_program(rule, w, t, "repeat")
        ps = program_size(slp)
        pr = program_size(rep)
        sb = ps["program_bits"]
        rb = pr["program_bits"]
        rows.append(
            {
                "w": w,
                "t": t,
                "slp_bits": sb,
                "repeat_bits": rb,
                "slp_explicit_wiring_bits": ps["explicit_wiring_program_bits"],
                "unrolled_circuit_bits": unrolled_program_bits(rule, w, t),
                "flat_table_bits": flat_table_bits(w),
                "flat_over_slp": flat_table_bits(w) / sb,
                "unrolled_over_slp": unrolled_program_bits(rule, w, t) / sb,
                "slp_exceeds_flat": sb > flat_table_bits(w),
                "slp_explicit_wiring_exceeds_flat": ps["explicit_wiring_program_bits"]
                > flat_table_bits(w),
                "slp_exceeds_unrolled": sb > unrolled_program_bits(rule, w, t),
            }
        )
    return rows
