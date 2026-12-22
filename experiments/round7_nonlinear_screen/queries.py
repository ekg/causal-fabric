"""Exact compressed queries for the two nonlinear cheap-query classes.

Given a fixed rule from

* the shift-relation / bounded-front class (``F^a(x)_0 = F^{a+p}(x)_s``),
  or
* the window AND/OR class (contiguous, parity-stride-2, alternating),

and an SLP for a periodic row ``w_0`` of length N, cell index i and time T
(binary / arbitrary precision integer), compute ``w_T[i]`` exactly without
expanding the row or evolving the spacetime diagram.

The infinite-line local formulas are applied to the periodic extension of
``w_0``; a ring evolution of a periodic row agrees with the infinite-line
evolution of its periodic extension at every cell, so substitution of
``x_j = x_{j mod N}`` is exact even when the window wraps.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from .rules import rule_output
from .slp import QueryStats, SLP
from .structure import WINDOW_KINDS, _WINDOW_KIND_INFO, _window_offsets


# ---------------------------------------------------------------------------
# Exact local evaluation from SLP cell accesses
# ---------------------------------------------------------------------------


def eval_local_cell(
    slp: SLP,
    rule: int,
    center: int,
    t_local: int,
    n: int,
    stats: Optional[QueryStats] = None,
) -> int:
    """Evaluate ``(F^t_local x)_center`` by reading only its radius-t window."""
    arr: List[int] = []
    for d in range(-t_local, t_local + 1):
        pos = (center + d) % n
        arr.append(slp.cell(pos, stats))
    for _ in range(t_local):
        m = len(arr)
        arr = [
            rule_output(rule, arr[i - 1], arr[i], arr[i + 1])
            for i in range(1, m - 1)
        ]
    return arr[0]


def query_relation_rule(
    slp: SLP,
    rule: int,
    i: int,
    T: int,
    n: int,
    relation: Dict[str, object],
    stats: Optional[QueryStats] = None,
) -> int:
    """Exact query using a verified shift relation ``F^a_0 = F^{a+p}_s``.

    The relation gives ``F^{a+p} = R_{-s} F^a``.  For ``T = a + q p + r``
    (``0 <= r < p``) induction gives ``F^T_i = F^{a+r}_{i - q s}``.  For
    ``T < a`` the query is the direct local map ``F^T_i``.
    """
    minimal = relation["minimal"]
    a = int(minimal["a"])
    p = int(minimal["p"])
    s = int(minimal["s"])
    if T < a:
        t_local = T
        center = i
    else:
        q, r = divmod(T - a, p)
        t_local = a + r
        center = i - q * s
    return eval_local_cell(slp, rule, center, t_local, n, stats)


# ---------------------------------------------------------------------------
# Window AND/OR condition checks on a circular row
# ---------------------------------------------------------------------------


def _ceil_div(a: int, b: int) -> int:
    """Exact ceil(a/b) for b > 0 and arbitrary integer a."""
    return -((-a) // b)


def _check_required_on_abs_parity(
    summary: Dict[str, object], required: Tuple[int, int]
) -> bool:
    """Check every position in each absolute parity class equals required[p]."""
    for p in (0, 1):
        if required[p] == 1:
            if not summary["all_one"][p]:
                return False
        else:
            if not summary["all_zero"][p]:
                return False
    return True


def _check_uniform_contiguous_condition(
    slp: SLP, i: int, T: int, n: int, lo: int, hi: int, required: int, stats
) -> bool:
    """Condition: every offset d in [lo,hi] has x_{(i+d) mod n} == required."""
    length = hi - lo + 1
    if length >= n:
        # Every residue appears at least once with the same required value.
        root = slp.root_abs_parity_summary()
        return _check_required_on_abs_parity(root, (required, required))
    start_abs = i + lo
    # Split the absolute interval [start_abs, start_abs+length-1] at multiples of n.
    end_abs = start_abs + length - 1
    q0 = start_abs // n
    q1 = end_abs // n
    for q in range(q0, q1 + 1):
        seg_lo = max(start_abs, q * n)
        seg_hi = min(end_abs, (q + 1) * n - 1)
        if seg_lo > seg_hi:
            continue
        r0 = seg_lo - q * n
        r1 = seg_hi - q * n
        summary = slp.abs_parity_summary(r0, r1 + 1, stats)
        if not _check_required_on_abs_parity(summary, (required, required)):
            return False
    return True


def _check_alternating_contiguous_condition(
    slp: SLP,
    i: int,
    T: int,
    n: int,
    lo: int,
    hi: int,
    alt_base: int,
    stats,
) -> bool:
    """Condition for alternating offsets.

    Required value at offset d is ``alt_base`` if ``(d - T) % 2 == 0`` else
    ``1 - alt_base``.  Returns False immediately if a residue is required to
    take both values (which happens when the window covers the ring more than
    once with odd ring length).
    """
    length = hi - lo + 1
    if length > n and (n & 1):
        # Two occurrences of some residue differ by an odd multiple of n and
        # hence require opposite values.
        return False
    if length >= n:
        if (n & 1) == 0:
            # Ring length even: wrapping preserves offset parity, so each
            # residue has a well-defined required value from its parity.
            phase = (T + i) & 1
            req = [0, 0]
            for p in (0, 1):
                req[p] = alt_base if p == phase else 1 - alt_base
            root = slp.root_abs_parity_summary()
            return _check_required_on_abs_parity(root, (req[0], req[1]))
        # odd n and length == n: each residue appears exactly once; fall through
        # to the segment decomposition (length <= n).
    start_abs = i + lo
    end_abs = i + hi
    q0 = start_abs // n
    q1 = end_abs // n
    for q in range(q0, q1 + 1):
        seg_lo = max(start_abs, q * n)
        seg_hi = min(end_abs, (q + 1) * n - 1)
        if seg_lo > seg_hi:
            continue
        r0 = seg_lo - q * n
        r1 = seg_hi - q * n
        # At absolute position P = r + q*n, offset d = P - i.
        #   d == T (mod 2)  <=>  r == T + i + q*n (mod 2).
        phase = (T + i + q * n) & 1
        req = [0, 0]
        for p in (0, 1):
            req[p] = alt_base if p == phase else 1 - alt_base
        summary = slp.abs_parity_summary(r0, r1 + 1, stats)
        if not _check_required_on_abs_parity(summary, (req[0], req[1])):
            return False
    return True


def _check_stride2_condition(
    slp: SLP, start_abs: int, count: int, required: int, n: int, stats
) -> bool:
    """Condition on positions ``start_abs + 2*k`` (k=0..count-1) modulo n."""
    if count <= 0:
        return True
    if (n & 1) == 0:
        half = n // 2
        parity = start_abs & 1
        if count >= half:
            root = slp.root_abs_parity_summary()
            req = [required, required]
            # Only the covered parity class matters; other class is vacuous?
            # It must not be constrained, so check specifically class parity.
            return (
                root["all_one"][parity]
                if required == 1
                else root["all_zero"][parity]
            )
        # count < half: span < n, split at multiples of n into <=2 segments
        end_abs = start_abs + 2 * (count - 1)
        q0 = start_abs // n
        q1 = end_abs // n
        for q in range(q0, q1 + 1):
            # t range with q*n <= start_abs + 2t <= (q+1)*n
            t_min = _ceil_div(q * n - start_abs, 2)
            t_max = ((q + 1) * n - 1 - start_abs) // 2
            t_min = max(t_min, 0)
            t_max = min(t_max, count - 1)
            if t_min > t_max:
                continue
            r0 = start_abs + 2 * t_min - q * n
            r1 = start_abs + 2 * t_max - q * n
            summary = slp.abs_parity_summary(r0, r1 + 1, stats)
            if required == 1:
                if not summary["all_one"][r0 & 1]:
                    return False
            else:
                if not summary["all_zero"][r0 & 1]:
                    return False
        return True
    # odd n: stride 2 visits every residue with period n
    if count >= n:
        root = slp.root_abs_parity_summary()
        return _check_required_on_abs_parity(root, (required, required))
    end_abs = start_abs + 2 * (count - 1)
    q0 = start_abs // n
    q1 = end_abs // n
    for q in range(q0, q1 + 1):
        t_min = _ceil_div(q * n - start_abs, 2)
        t_max = ((q + 1) * n - 1 - start_abs) // 2
        t_min = max(t_min, 0)
        t_max = min(t_max, count - 1)
        if t_min > t_max:
            continue
        r0 = start_abs + 2 * t_min - q * n
        r1 = start_abs + 2 * t_max - q * n
        summary = slp.abs_parity_summary(r0, r1 + 1, stats)
        if required == 1:
            if not summary["all_one"][r0 & 1]:
                return False
        else:
            if not summary["all_zero"][r0 & 1]:
                return False
    return True


def query_window_rule(
    slp: SLP,
    rule: int,
    i: int,
    T: int,
    n: int,
    spec_kind: str,
    stats: Optional[QueryStats] = None,
) -> int:
    """Exact query for one of the ten window AND/OR rules."""
    connective, support, polarity = _WINDOW_KIND_INFO[spec_kind]
    if spec_kind in ("centered_alternating_and", "centered_alternating_or"):
        lo, hi = -T, T
        alt_base = 1 if spec_kind.endswith("_and") else 0
        cond = _check_alternating_contiguous_condition(
            slp, i, T, n, lo, hi, alt_base, stats
        )
    else:
        required = 1 if connective == "and" else 0
        if support == "centered_all":
            cond = _check_uniform_contiguous_condition(
                slp, i, T, n, -T, T, required, stats
            )
        elif support == "left_interval":
            cond = _check_uniform_contiguous_condition(
                slp, i, T, n, -T, 0, required, stats
            )
        elif support == "right_interval":
            cond = _check_uniform_contiguous_condition(
                slp, i, T, n, 0, T, required, stats
            )
        elif support == "centered_stride2":
            start_abs = i - T
            count = T + 1
            cond = _check_stride2_condition(
                slp, start_abs, count, required, n, stats
            )
        else:
            raise ValueError(f"unknown support {support}")
    if connective == "and":
        return 1 if cond else 0
    return 0 if cond else 1


__all__ = [
    "eval_local_cell",
    "query_relation_rule",
    "query_window_rule",
]
