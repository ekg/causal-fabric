"""Exact reduction of a purely periodic ring row to a small ring.

If the initial row of length ``N = p*k`` is the repetition of a block of
length ``p``, translation invariance gives ``x_t[i] = y_t[i mod p]`` where
``y_t`` is the evolution of the ``p``-cell ring started from the block.
Thus an exponentially wide but purely periodic row carries only ``p`` ring
cells of state and never yields EXPTIME-hardness merely through its width.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from . import ca_core as ca


def simulate_block_ring(
    block: Sequence[int], q: int, rule_fn_or_table, steps: int
) -> Tuple[int, ...]:
    return ca.simulate_qary_ring(block, q, rule_fn_or_table, steps)


def verify_periodic_reduction(
    block: Sequence[int],
    repeats: int,
    q: int,
    rule_fn_or_table,
    steps: int,
) -> Dict[str, object]:
    """Compare N-ring evolution with p-ring evolution at every position."""
    p = len(block)
    if p == 0 or repeats <= 0:
        raise ValueError("block must be nonempty and repeats positive")
    n = p * repeats
    row = tuple(block) * repeats
    wide = ca.simulate_qary_ring(row, q, rule_fn_or_table, steps)
    small = ca.simulate_qary_ring(block, q, rule_fn_or_table, steps)
    matches = all(wide[i] == small[i % p] for i in range(n))
    return {
        "p": p,
        "repeats": repeats,
        "N": n,
        "steps": steps,
        "matches": matches,
        "wide_row": wide if n <= 64 else None,
        "small_row": small,
    }


def cycle_predict_periodic(
    block: Sequence[int],
    q: int,
    rule_fn_or_table,
    index: int,
    steps: int,
    max_states: int = 100000,
) -> Dict[str, object]:
    """Exact prediction for a purely periodic row at arbitrary binary ``steps``.

    Detects the preperiod and period of the ``p``-cell ring orbit and jumps
    directly to ``steps``.  Bounded by ``max_states``; for ``p = O(log input)``
    the state space ``q^p`` is polynomial.
    """
    p = len(block)
    if p == 0:
        raise ValueError("empty block")
    current = tuple(int(v) for v in block)
    seen: Dict[Tuple[int, ...], int] = {current: 0}
    states: List[Tuple[int, ...]] = [current]
    mu = 0
    lam = 1
    t = 0
    while True:
        current = ca.simulate_qary_ring(current, q, rule_fn_or_table, 1)
        t += 1
        if current in seen:
            mu = seen[current]
            lam = t - mu
            break
        if len(states) > max_states:
            raise ValueError("periodic orbit exceeded max_states cap")
        seen[current] = t
        states.append(current)
    if steps < len(states):
        target = states[steps]
    else:
        idx = mu + (steps - mu) % lam
        target = states[idx]
    return {
        "p": p,
        "preperiod": mu,
        "period": lam,
        "iterations": t,
        "value": target[index % p],
        "target_state": target,
    }
