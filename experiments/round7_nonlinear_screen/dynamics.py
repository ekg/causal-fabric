"""Exact finite-ring dynamics for all 256 elementary cellular automata.

States are N-bit integers with bit i equal to cell x_i on the periodic ring
Z/NZ.  One update is computed by exact bitwise masks (no floating point, no
sampling).  Every quantity returned is an exact integer/boolean of the full
transition map F : {0,1}^N -> {0,1}^N.

Finite-ring observations are exact for the stated ring size N.  They are not
silently promoted to statements about all N or the infinite line; local-map
theorems on the infinite line live in ``rules.py`` and ``structure.py``.
"""

from __future__ import annotations

from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from .rules import rule_output


def _rot_right(x: int, k: int, n: int, full: int) -> int:
    k %= n
    if k == 0:
        return x
    return ((x >> k) | (x << (n - k))) & full


def ring_step(
    state: int, rule: int, n: int, *, full: Optional[int] = None
) -> int:
    """One synchronous radius-one update of an N-bit periodic ring."""
    if n < 1:
        raise ValueError("ring size must be positive")
    full_mask = ((1 << n) - 1) if full is None else full
    left = _rot_right(state, -1, n, full_mask)   # bit i = x_{i-1}
    center = state
    right = _rot_right(state, 1, n, full_mask)   # bit i = x_{i+1}
    inv_left = full_mask ^ left
    inv_center = full_mask ^ center
    inv_right = full_mask ^ right
    pattern = [0] * 8
    for v in range(8):
        ml = left if (v >> 2) & 1 else inv_left
        mc = center if (v >> 1) & 1 else inv_center
        mh = right if v & 1 else inv_right
        pattern[v] = ml & mc & mh
    out = 0
    for v in range(8):
        if (rule >> v) & 1:
            out |= pattern[v]
    return out


def evolve_ring(state: int, rule: int, n: int, steps: int) -> int:
    """Exact T-step evolution of one periodic-ring configuration."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    full = (1 << n) - 1
    cur = state & full
    for _ in range(steps):
        cur = ring_step(cur, rule, n, full=full)
    return cur


def step_table(rule: int, n: int) -> List[int]:
    """Exhaustive table ``step[x] = F_rule(x)`` on all 2^N ring states."""
    full = (1 << n) - 1
    return [ring_step(x, rule, n, full=full) for x in range(1 << n)]


def _lcm(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return a // gcd(a, b) * b


def analyze_transition_table(table: Sequence[int]) -> Dict[str, object]:
    """Exact functional-graph summary of a deterministic map on a finite set."""
    m = len(table)
    if m == 0 or (m & (m - 1)) != 0:
        raise ValueError("state count must be a positive power of two")
    n = m.bit_length() - 1
    full = m - 1
    image = set(table)
    indeg = [0] * m
    for v in table:
        indeg[v] += 1
    # Kahn peel
    queue = [x for x in range(m) if indeg[x] == 0]
    peeled: List[int] = []
    head = 0
    work = indeg[:]
    while head < len(queue):
        u = queue[head]
        head += 1
        peeled.append(u)
        v = table[u]
        work[v] -= 1
        if work[v] == 0:
            queue.append(v)
    cycle_nodes = [x for x in range(m) if work[x] > 0]
    seen = [False] * m
    cycles: List[int] = []
    for x in cycle_nodes:
        if seen[x]:
            continue
        length = 0
        cur = x
        while not seen[cur]:
            seen[cur] = True
            length += 1
            cur = table[cur]
        cycles.append(length)
    depth = [0] * m
    for u in reversed(peeled):
        depth[u] = depth[table[u]] + 1
    max_preperiod = max(depth) if depth else 0
    cyclic_states = len(cycle_nodes)
    fixed_points = sum(1 for x, y in enumerate(table) if x == y)
    is_bijection = len(image) == m
    finite_order: Optional[int] = None
    if is_bijection:
        order = 1
        for c in cycles:
            order = _lcm(order, c)
        finite_order = order
    # Eventually invariant: every cycle is a fixed point.
    eventually_invariant = max(cycles) == 1 if cycles else True
    # Eventually constant: all orbits end at the same fixed point.
    eventual_constant_state: Optional[int] = None
    eventual_constant_bit: Optional[int] = None
    if len(cycles) == 1 and cycles[0] == 1:
        anchor = cycle_nodes[0]
        eventual_constant_state = anchor
        if anchor == 0:
            eventual_constant_bit = 0
        elif anchor == full:
            eventual_constant_bit = 1
    parity_conserved = all(
        (table[x].bit_count() & 1) == (x.bit_count() & 1) for x in range(m)
    )
    weight_conserved = all(table[x].bit_count() == x.bit_count() for x in range(m))
    identity = all(table[x] == x for x in range(m))
    shift_left = all(
        table[x] == _rot_right(x, -1, n, full) for x in range(m)
    )
    shift_right = all(
        table[x] == _rot_right(x, 1, n, full) for x in range(m)
    )
    const0 = all(table[x] == 0 for x in range(m))
    const1 = all(table[x] == full for x in range(m))
    return {
        "n": n,
        "image_size": len(image),
        "is_bijection": is_bijection,
        "finite_order": finite_order,
        "fixed_points": fixed_points,
        "all_zeros_fixed": table[0] == 0,
        "all_ones_fixed": table[full] == full,
        "num_cycles": len(cycles),
        "max_cycle_length": max(cycles) if cycles else 0,
        "cyclic_states": cyclic_states,
        "max_preperiod": max_preperiod,
        "eventually_invariant": eventually_invariant,
        "eventual_constant_state": eventual_constant_state,
        "eventual_constant_bit": eventual_constant_bit,
        "parity_conserved": parity_conserved,
        "weight_conserved": weight_conserved,
        "is_identity": identity,
        "is_shift_left": shift_left,
        "is_shift_right": shift_right,
        "is_constant_map": const0 or const1,
    }


def analyze_ring(rule: int, n: int) -> Dict[str, object]:
    return analyze_transition_table(step_table(rule, n))


def scan_rings(
    rules: Sequence[int], n_values: Sequence[int]
) -> Dict[int, Dict[int, Dict[str, object]]]:
    """Exact per-rule, per-N ring summary for the requested rules and sizes."""
    out: Dict[int, Dict[int, Dict[str, object]]] = {}
    for r in rules:
        out[r] = {}
        for n in n_values:
            out[r][n] = analyze_ring(r, n)
    return out


__all__ = [
    "ring_step",
    "evolve_ring",
    "step_table",
    "analyze_transition_table",
    "analyze_ring",
    "scan_rings",
]
