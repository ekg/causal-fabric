"""Exact Boolean truth tables, ROBDDs, and minimum-gate circuits.

Truth-table convention
----------------------
For ``n_vars`` Boolean variables indexed ``0..n_vars-1``, a truth table is a
Python integer whose bit ``i`` (``0 <= i < 2**n_vars``) is the value of the
function on the assignment ``x_j = (i >> j) & 1``.  For elementary CA rules
``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1`` this means the rule integer is
itself the truth table with variable indices ``(j=0: h, j=1: c, j=2: l)``.

Circuit basis
-------------
Free leaves: Boolean inputs and constants 0 and 1.  Unary ``NOT`` = 1 gate;
binary ``AND``, ``OR``, ``XOR`` = 1 gate each (two input references, unlimited
fanout).  Minimum gate counts are obtained by exhaustive breadth-first search
over the set of truth tables available after each gate count.  This search is
exact for the declared basis and gate budget; no other gates are allowed.
"""

from __future__ import annotations

import itertools
from fractions import Fraction
from functools import lru_cache
from typing import Callable, Iterable, Sequence

RULE_VAR_NAMES: tuple[str, ...] = ("h", "c", "l")


# ---------------------------------------------------------------------------
# Truth-table basics
# ---------------------------------------------------------------------------

def all_ones_tt(n_vars: int) -> int:
    return (1 << (1 << n_vars)) - 1


def var_tt(n_vars: int, var: int) -> int:
    if not 0 <= var < n_vars:
        raise ValueError("var out of range")
    tt = 0
    for i in range(1 << n_vars):
        if (i >> var) & 1:
            tt |= 1 << i
    return tt


def tt_eval(tt: int, assignment: int) -> int:
    return (tt >> assignment) & 1


def tt_not(tt: int, n_vars: int) -> int:
    return (~tt) & all_ones_tt(n_vars)


def rule_tt(rule: int) -> int:
    """Truth table of an elementary CA rule (rule integer == truth table)."""
    if not 0 <= rule <= 255:
        raise ValueError("elementary rule must be in 0..255")
    return rule


def rule_form(rule: int) -> str:
    """Human-readable DNF for a 3-variable elementary rule."""
    names = RULE_VAR_NAMES
    terms = []
    for idx in range(8):
        if (rule >> idx) & 1:
            l = (idx >> 2) & 1
            c = (idx >> 1) & 1
            h = idx & 1
            term = ("l" if l else "!l") + ("c" if c else "!c") + ("h" if h else "!h")
            terms.append(term)
    return " | ".join(terms) if terms else "0"


# ---------------------------------------------------------------------------
# Reduced ordered binary decision diagrams (ROBDDs)
# ---------------------------------------------------------------------------

TERM0 = ("T", 0)
TERM1 = ("T", 1)


def _robdd_roots(tt: int, n_vars: int, order: tuple[int, ...]) -> tuple[list, set]:
    """Return order-major value list and canonical node set for one function."""
    n = 1 << n_vars
    vals = [0] * n
    for i in range(n):
        oi = 0
        for depth, var in enumerate(order):
            oi |= ((i >> var) & 1) << (n_vars - 1 - depth)
        vals[oi] = (tt >> i) & 1
    nodes: set = set()
    splits = 0

    def rec(left: int, right: int, depth: int) -> tuple:
        nonlocal splits
        first = vals[left]
        if all(v == first for v in vals[left:right]) or depth == n_vars:
            return ("T", first)
        splits += 1
        mid = (left + right) // 2
        lo = rec(left, mid, depth + 1)
        hi = rec(mid, right, depth + 1)
        if lo == hi:
            return lo
        key = (order[depth], lo, hi)
        nodes.add(key)
        return ("N", key)

    root = rec(0, n, 0)
    return root, nodes, splits


def robdd_stats(tt: int, n_vars: int, order: Sequence[int]) -> dict:
    """Exact ROBDD statistics for one function and one variable order."""
    order_t = tuple(order)
    if sorted(order_t) != list(range(n_vars)):
        raise ValueError("order must be a permutation of variable indices")
    root, nodes, splits = _robdd_roots(tt, n_vars, order_t)
    memo: dict = {}

    def query_stats(node: tuple) -> tuple[int, int, int]:
        if node[0] == "T":
            return 0, 1, 0
        if node in memo:
            return memo[node]
        _, (var, lo, hi) = node
        lo_total, lo_leaves, lo_depth = query_stats(lo)
        hi_total, hi_leaves, hi_depth = query_stats(hi)
        res = (
            lo_total + lo_leaves + hi_total + hi_leaves,
            lo_leaves + hi_leaves,
            1 + max(lo_depth, hi_depth),
        )
        memo[node] = res
        return res

    total, leaves, max_depth = query_stats(root)
    avg = Fraction(total, leaves) if leaves else Fraction(0)
    return {
        "nodes": len(nodes),
        "node_set": frozenset(nodes),
        "root": root,
        "order": order_t,
        "splits": splits,
        "total_decisions": total,
        "assignments": leaves,
        "avg_decisions": avg,
        "max_decisions": max_depth,
    }


def robdd_eval_root(root: tuple, assignment: int) -> int:
    """Evaluate a ROBDD root object on an assignment integer."""
    node = root
    while node[0] == "N":
        var, lo, hi = node[1]
        node = hi if ((assignment >> var) & 1) else lo
    return node[1]


def robdd_size(tt: int, n_vars: int, order: Sequence[int]) -> int:
    _, nodes, _ = _robdd_roots(tt, n_vars, tuple(order))
    return len(nodes)


def all_orders(n_vars: int) -> list[tuple[int, ...]]:
    return list(itertools.permutations(range(n_vars)))


@lru_cache(maxsize=None)
def _best_robdd_cached(tt: int, n_vars: int) -> dict:
    orders = all_orders(n_vars)
    stats = [robdd_stats(tt, n_vars, order) for order in orders]
    min_nodes = min(s["nodes"] for s in stats)
    best = min(
        (s for s in stats if s["nodes"] == min_nodes),
        key=lambda s: (s["avg_decisions"], s["order"]),
    )
    return {
        "min_nodes": min_nodes,
        "best_order": best["order"],
        "best_avg_decisions": best["avg_decisions"],
        "best_max_decisions": best["max_decisions"],
        "best_splits": best["splits"],
        "best_node_set": best["node_set"],
        "order_node_counts": {
            tuple(order): robdd_size(tt, n_vars, order) for order in orders
        },
    }


def best_robdd(tt: int, n_vars: int) -> dict:
    """Exact minimum node count over all variable orders (n_vars <= 6)."""
    return dict(_best_robdd_cached(tt, n_vars))


def best_robdd_min_nodes(tt: int, n_vars: int) -> int:
    return _best_robdd_cached(tt, n_vars)["min_nodes"]


def shared_multiroot_robdd(
    family: Sequence[int],
    n_vars: int,
    orders: Sequence[Sequence[int]] | None = None,
) -> dict:
    """Best common-order union of ROBDD nodes across a family of functions.

    For one common variable order the shared multi-root node table is the
    union of the individual canonical node sets.  Reports the minimum union
    size over the enumerated orders (all orders by default), plus the
    individual minimum node counts and whether one common order attains them.
    """
    fam = list(family)
    if not fam:
        raise ValueError("nonempty family required")
    if orders is None:
        order_list = all_orders(n_vars)
    else:
        order_list = [tuple(o) for o in orders]
    best = None
    for order in order_list:
        union: set = set()
        sizes = []
        for tt in fam:
            _, nodes, _ = _robdd_roots(tt, n_vars, order)
            union |= nodes
            sizes.append(len(nodes))
        entry = {
            "order": order,
            "union_nodes": len(union),
            "sum_nodes_under_order": sum(sizes),
            "sizes_under_order": sizes,
            "union_node_set": frozenset(union),
        }
        if (
            best is None
            or entry["union_nodes"] < best["union_nodes"]
            or (
                entry["union_nodes"] == best["union_nodes"]
                and entry["sum_nodes_under_order"] < best["sum_nodes_under_order"]
            )
        ):
            best = entry
    individual = [best_robdd_min_nodes(tt, n_vars) for tt in fam]
    best = dict(best)
    best["individual_min_nodes"] = individual
    best["sum_individual_min_nodes"] = sum(individual)
    best["common_order_attains_individual_minima"] = (
        best["sizes_under_order"] == individual
    )
    return best


# ---------------------------------------------------------------------------
# Exact minimum-gate circuits by exhaustive state-set search
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _exact_gate_counts_cached(
    n_vars: int, max_gates: int
) -> tuple[dict[int, int], dict, dict]:
    if n_vars < 1:
        raise ValueError("n_vars must be >= 1")
    assignments = 1 << n_vars
    function_count = 1 << assignments
    all_ones = function_count - 1
    variables = tuple(var_tt(n_vars, j) for j in range(n_vars))
    base = frozenset((0, all_ones) + variables)
    level = {base}
    reached: dict[int, int] = {f: 0 for f in base}
    states_per_depth = [1]
    reached_counts = [len(reached)]

    def candidates(st: frozenset[int]) -> set[int]:
        nodes = sorted(st)
        cand = {((~a) & all_ones) for a in nodes}
        for i, a in enumerate(nodes):
            for b in nodes[i:]:
                cand.add(a & b)
                cand.add(a | b)
                cand.add(a ^ b)
                # symmetric ops already added; XOR/AND/OR commutative
        return cand

    for depth in range(1, max_gates + 1):
        new_level: set[frozenset[int]] = set()
        for st in level:
            cand = candidates(st)
            for f in cand:
                if f not in st:
                    new_level.add(frozenset(st | {f}))
        level = new_level
        states_per_depth.append(len(level))
        funcs = set()
        for st in level:
            funcs.update(st)
        for f in funcs:
            if f not in reached:
                reached[f] = depth
        reached_counts.append(len(reached))
        if len(reached) == function_count and depth >= 2:
            # All functions have exact minima; deeper search is unnecessary.
            break
    # Fill any functions not reached under budget with max_gates+1 sentinel.
    min_gates = {f: reached.get(f, max_gates + 1) for f in range(function_count)}
    info = {
        "n_vars": n_vars,
        "truth_table_count": function_count,
        "max_gates_searched": len(states_per_depth) - 1,
        "states_per_depth": states_per_depth,
        "functions_reached_per_depth": reached_counts,
        "basis": ["NOT", "AND", "OR", "XOR"],
        "free_leaves": ["inputs", "0", "1"],
    }
    return min_gates, info, {}


def exact_min_gate_counts(n_vars: int, max_gates: int = 5) -> dict:
    """Exact minimum single-output gate counts for all n_vars Boolean functions.

    Returns a dict with ``min_gates`` (truth table -> integer), and search
    certificate metadata.  Raises if not all functions are reached.
    """
    min_gates, info, _ = _exact_gate_counts_cached(n_vars, max_gates)
    missing = [f for f, g in min_gates.items() if g > max_gates]
    if missing:
        raise RuntimeError(
            f"{len(missing)} functions not reached with <= {max_gates} gates"
        )
    return {
        "min_gates": dict(min_gates),
        "metadata": dict(info),
    }


@lru_cache(maxsize=None)
def _exact_multi_gate_cached(
    n_vars: int, max_gates: int, targets: tuple[tuple[int, ...], ...]
) -> dict:
    """Exact joint multi-output gate minima for requested target sets."""
    assignments = 1 << n_vars
    all_ones = (1 << assignments) - 1
    variables = tuple(var_tt(n_vars, j) for j in range(n_vars))
    base = frozenset((0, all_ones) + variables)
    level = {base}
    results: dict[tuple[int, ...], int | None] = {t: None for t in targets}
    depth_states = [len(level)]

    def candidates(st: frozenset[int]) -> set[int]:
        nodes = sorted(st)
        cand = {((~a) & all_ones) for a in nodes}
        for i, a in enumerate(nodes):
            for b in nodes[i:]:
                cand.add(a & b)
                cand.add(a | b)
                cand.add(a ^ b)
        return cand

    for depth in range(0, max_gates + 1):
        if depth > 0:
            new_level: set[frozenset[int]] = set()
            for st in level:
                for f in candidates(st):
                    if f not in st:
                        new_level.add(frozenset(st | {f}))
            level = new_level
            depth_states.append(len(level))
        for target in targets:
            if results[target] is not None:
                continue
            tset = set(target)
            if any(tset.issubset(st) for st in level):
                results[target] = depth
        if all(v is not None for v in results.values()):
            break
    return {
        "results": results,
        "states_per_depth": depth_states,
        "max_gates_searched": max_gates,
    }


def exact_min_gates_multi(
    n_vars: int,
    target_tables: Sequence[Sequence[int]],
    max_gates: int = 5,
) -> dict:
    """Exact minimum joint gate count to compute all outputs of each target set."""
    normalized = tuple(tuple(sorted(set(t))) for t in target_tables)
    raw = _exact_multi_gate_cached(n_vars, max_gates, normalized)
    return {
        "results": [raw["results"][t] for t in normalized],
        "targets": [list(t) for t in normalized],
        "metadata": {
            "states_per_depth": raw["states_per_depth"],
            "max_gates_searched": raw["max_gates_searched"],
        },
    }


# ---------------------------------------------------------------------------
# Explicit circuits and evaluation
# ---------------------------------------------------------------------------

CIRCUIT_OPS = ("NOT", "AND", "OR", "XOR")


def evaluate_circuit_tables(
    n_vars: int,
    gates: Sequence[tuple[str, int, int | None]],
    outputs: Sequence[int],
) -> list[int]:
    """Evaluate a circuit on all assignments, returning output truth tables.

    Node numbering: inputs are ``0..n_vars-1``, constant 0 is ``n_vars``,
    constant 1 is ``n_vars+1``, and gate ``i`` is ``n_vars+2+i``.  Each gate
    is ``(op, arg1, arg2)``; ``arg2`` is ignored for NOT and ``None``.
    """
    all_ones = all_ones_tt(n_vars)
    tables = [var_tt(n_vars, j) for j in range(n_vars)] + [0, all_ones]
    for idx, (op, a, b) in enumerate(gates):
        for ref in (a, b):
            if ref is not None and not 0 <= ref < len(tables):
                raise ValueError(f"gate {idx} references invalid node {ref}")
        ta = tables[a]
        if op == "NOT":
            val = (~ta) & all_ones
        elif op == "XOR":
            val = ta ^ tables[b]
        elif op == "AND":
            val = ta & tables[b]
        elif op == "OR":
            val = ta | tables[b]
        else:
            raise ValueError(f"unknown gate op {op!r}")
        tables.append(val)
    result = []
    for out in outputs:
        if not 0 <= out < len(tables):
            raise ValueError(f"invalid output node {out}")
        result.append(tables[out])
    return result


def circuit_record(
    n_vars: int,
    gates: Sequence[tuple[str, int, int | None]],
    outputs: Sequence[int],
) -> dict:
    tables = evaluate_circuit_tables(n_vars, gates, outputs)
    op_counts = {op: 0 for op in CIRCUIT_OPS}
    for op, _, _ in gates:
        op_counts[op] += 1
    return {
        "gates": len(gates),
        "op_counts": op_counts,
        "outputs": list(outputs),
        "output_truth_tables": tables,
        "compile_ops": len(gates),
    }


def majority_232_circuit() -> dict:
    """4-gate majority (Rule 232) circuit on variables (l,c,h) = (2,1,0)."""
    # Node numbering: 0=h, 1=c, 2=l, 3=const0, 4=const1, 5.. gates.
    # (l AND c) OR (h AND (l XOR c))
    gates = [
        ("XOR", 2, 1),  # 5: l XOR c
        ("AND", 2, 1),  # 6: l AND c
        ("AND", 0, 5),  # 7: h AND (l XOR c)
        ("OR", 6, 7),   # 8: majority
    ]
    rec = circuit_record(3, gates, [8])
    rec["name"] = "majority_232_4gate"
    rec["formula"] = "(l AND c) OR (h AND (l XOR c))"
    return rec


def complement_pair_universal_circuit() -> dict:
    """5-gate universal circuit for Rule 232 and its complement Rule 23.

    Variables (r,l,c,h) indexed (0,1,2,3): for r=0 output Rule 232; for r=1
    output Rule 23 = NOT Rule 232.  Circuit: majority(l,c,h) XOR r.
    """
    # Node numbering: 0=r, 1=l, 2=c, 3=h, 4=const0, 5=const1, gates 6..
    gates = [
        ("XOR", 1, 2),  # 6: l XOR c
        ("AND", 1, 2),  # 7: l AND c
        ("AND", 3, 6),  # 8: h AND (l XOR c)
        ("OR", 7, 8),   # 9: majority(l,c,h)
        ("XOR", 9, 0),  # 10: majority XOR r
    ]
    return circuit_record(4, gates, [10])


def xnor_2var_circuit() -> dict:
    """Explicit 2-gate XNOR on variables (q,a) indexed (0,1)."""
    gates = [
        ("XOR", 0, 1),  # 4: q XOR a
        ("NOT", 4, None),  # 5: NOT(q XOR a)
    ]
    rec = circuit_record(2, gates, [5])
    rec["name"] = "xnor_2var_2gate"
    return rec


def raw_4state_transition_circuit() -> dict:
    """Explicit 3-gate transition circuit for the 4-state witness.

    Variables (h, l, a) indexed (0,1,2); outputs (h_next, l_next):
      h_next = h XNOR a = NOT(h XOR a)
      l_next = l XOR a
    """
    # Node numbering: 0=h, 1=l, 2=a, 3=const0, 4=const1, gates 5..
    gates = [
        ("XOR", 0, 2),   # 5: h XOR a
        ("NOT", 5, None),  # 6: h XNOR a
        ("XOR", 1, 2),   # 7: l XOR a
    ]
    rec = circuit_record(3, gates, [6, 7])
    rec["name"] = "raw_4state_transition_3gate"
    return rec


def minimal_transition_circuit() -> dict:
    """Explicit 2-gate transition circuit for the 2-state quotient.

    Variables (q,a) indexed (0,1); q_next = q XNOR a.
    """
    rec = xnor_2var_circuit()
    rec["name"] = "minimal_2state_transition_2gate"
    return rec


def truth_table_from_gate_expr(n_vars: int, fn: Callable[[tuple[int, ...]], int]) -> int:
    """Helper: build truth table from a Boolean function on bit tuples."""
    tt = 0
    for i in range(1 << n_vars):
        bits = tuple((i >> j) & 1 for j in range(n_vars))
        tt |= (int(fn(bits)) & 1) << i
    return tt
