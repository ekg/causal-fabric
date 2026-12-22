"""Exact reduced ordered decision diagrams for global CA ring transducers.

For a fixed ring width ``w`` and rule ``r``, the one-step global map is
``F_r : {0,1}^w -> {0,1}^w``.  Each output bit is a Boolean function of the w
input bits.  We build the *shared* reduced ordered binary decision diagram
(ROBDD) of all w output functions under the fixed natural input order
``x_0, x_1, ..., x_{w-1}``:

- terminals are ids 0 and 1;
- an internal node is (level, child0, child1), reduced by merging identical
  subfunctions and skipping levels where both children agree;
- nodes are hash-consed across all output bits of the same rule.

The pair ``(w, natural_order)`` is part of the representation declaration;
variable-order optimization is not attempted (and is NP-hard in general, see
notes.md external citation).  ``dd_encoding_bits`` is one concrete injective
fixed-width encoding of the reduced DAG, not a minimal code.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from .core import step_ring_int


def _ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def global_ring_table(rule: int, w: int) -> Tuple[int, ...]:
    return tuple(step_ring_int(rule, x, w) for x in range(1 << w))


def shared_robdd_for_table(
    table: Sequence[int], w: int, order: Sequence[int] | None = None
) -> Dict[str, object]:
    """Build shared ROBDD of output bits of a table mapping w bits -> w bits."""
    if len(table) != (1 << w):
        raise ValueError("table length does not match w")
    if order is None:
        order = tuple(range(w))
    order = tuple(order)
    if sorted(order) != list(range(w)):
        raise ValueError("order must be a permutation of range(w)")

    # Shared nodes across all output bits.
    nodes: Dict[Tuple[int, int, int], int] = {}
    next_id = [2]

    def mk(level: int, c0: int, c1: int) -> int:
        if c0 == c1:
            return c0
        key = (level, c0, c1)
        i = nodes.get(key)
        if i is not None:
            return i
        i = next_id[0]
        next_id[0] += 1
        nodes[key] = i
        return i

    roots: List[int] = []
    separate_node_sum = 0
    for out_bit in range(w):
        values = [(table[x] >> out_bit) & 1 for x in range(1 << w)]

        # Shared build (uses global nodes/mk).
        def build_shared(level: int, fixed: int) -> int:
            if level == w:
                return values[fixed]
            var = order[level]
            c0 = build_shared(level + 1, fixed)
            c1 = build_shared(level + 1, fixed | (1 << var))
            return mk(level, c0, c1)

        roots.append(build_shared(0, 0))

        # Separate per-output build for comparison (no sharing across outputs).
        local_nodes: Dict[Tuple[int, int, int], int] = {}

        def mk_local(level: int, c0: int, c1: int) -> int:
            if c0 == c1:
                return c0
            key = (level, c0, c1)
            i = local_nodes.get(key)
            if i is not None:
                return i
            i = 2 + len(local_nodes)
            local_nodes[key] = i
            return i

        def build_sep(level: int, fixed: int) -> int:
            if level == w:
                return values[fixed]
            var = order[level]
            c0 = build_sep(level + 1, fixed)
            c1 = build_sep(level + 1, fixed | (1 << var))
            return mk_local(level, c0, c1)

        build_sep(0, 0)
        separate_node_sum += 2 + len(local_nodes)

    internal = len(nodes)
    total = internal + 2  # plus terminal nodes 0,1
    return {
        "internal_nodes": internal,
        "total_nodes": total,
        "separate_node_sum": separate_node_sum,
        "roots": tuple(roots),
        "order": order,
        "nodes": {node_id: key for key, node_id in nodes.items()},
    }


def shared_robdd(rule: int, w: int, order: Sequence[int] | None = None) -> Dict[str, object]:
    table = global_ring_table(rule, w)
    return shared_robdd_for_table(table, w, order=order)


def dd_encoding_bits(w: int, internal_nodes: int) -> int:
    """Concrete fixed-width bit cost for a shared ROBDD with ``internal_nodes``.

    Each internal node stores: level in [0, w-1] (ceil(log2 w) bits, at least
    1) and two child references drawn from 2 terminals + ``internal_nodes``
    nonterminals (2*ceil(log2(2+internal_nodes)) bits).  The w output roots
    each store one reference (w*ceil(log2(2+internal_nodes)) bits).  Terminals
    0/1 need no label bits.  This is a valid injective encoding of the DAG,
    not a claim of minimal encoding.
    """
    if w < 1 or internal_nodes < 0:
        raise ValueError("invalid dd parameters")
    level_bits = max(1, _ceil_log2(w))
    ref_bits = _ceil_log2(2 + internal_nodes)
    return (
        internal_nodes * (level_bits + 2 * ref_bits) + w * ref_bits
    )


def explicit_table_bits(w: int) -> int:
    return w * (1 << w)


def evaluate_shared_robdd(info: Dict[str, object], x: int) -> int:
    """Evaluate the shared ROBDD represented by ``info`` on input integer x."""
    nodes = info["nodes"]
    order = info["order"]
    out = 0
    for out_bit, root in enumerate(info["roots"]):
        node_id = int(root)
        while node_id >= 2:
            level, c0, c1 = nodes[node_id]
            var = int(order[level])
            bit = (x >> var) & 1
            node_id = int(c1 if bit else c0)
        if node_id == 1:
            out |= 1 << out_bit
    return out


def robdd_table(info: Dict[str, object], w: int) -> Tuple[int, ...]:
    return tuple(evaluate_shared_robdd(info, x) for x in range(1 << w))
