"""Exact compressed-cell query algorithms for structurally easy ECA rules.

All algorithms are for a fixed rule, a cyclic row of length N represented by
an SLP of size g, a cell index i and a binary time T.  They use O(g) SLP node
pieces/accesses and O(log N + log T) integer arithmetic, never row expansion.
The functions raise ValueError for rules outside the certified easy classes.
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

from . import algebra
from .slp import (
    SLP,
    complement_slp,
    cyclic_ones,
    cyclic_parity_agg,
    cyclic_raw_agg,
    find_first_pair_cyclic,
    find_last_pair_cyclic,
    random_access_with_visits,
    reverse_slp,
    row_has_pair,
    row_length,
)

SPECIAL_RULES = {23, 168, 224, 232, 234, 248}


class _Stats:
    def __init__(self) -> None:
        self.visits = 0
        self.bit_reads = 0

    def add(self, visits: int) -> None:
        self.visits += int(visits)


def _get_bit(slp: SLP, index: int, stats: _Stats) -> int:
    b, v = random_access_with_visits(slp, index)
    stats.bit_reads += 1
    stats.add(v)
    return b


def _eval_local_rule(
    slp: SLP, R_tables: Tuple[Tuple[int, ...], ...], t: int, center: int, stats: _Stats
) -> int:
    w = 0
    for off in range(-t, t + 1):
        w = (w << 1) | _get_bit(slp, center + off, stats)
    return R_tables[t][w]


def _ceil_div(a: int, b: int) -> int:
    return -((-a) // b)


def _combine(op: str, a: int, b: int) -> int:
    return (a | b) if op == "OR" else (a & b)


# ---------------------------------------------------------------------------
# Category dispatch
# ---------------------------------------------------------------------------

def query_class(rule: int) -> Optional[Tuple[str, object]]:
    """Return a certified query category for a rule, or None.

    Categories:
      ("eventual", (t0,p))
      ("pure_range", (op, offsets))
      ("shift_idempotent", (shift,))
      ("shift_square", (shift, g, (t0,p)))
      ("majority", ())
      ("rule23", ())
      ("oriented", (kind,))
    """
    r = int(rule)
    if r in SPECIAL_RULES:
        if r == 232:
            return ("majority", ())
        if r == 23:
            return ("rule23", ())
        return ("oriented", (r,))
    cert = algebra.eventual_period_certificate(r, 6)
    if cert is not None:
        return ("eventual", cert)
    spec = algebra.pure_range_offsets(r)
    if spec is not None:
        return ("pure_range", spec)
    shifts = algebra.shift_idempotent_shifts(r)
    if shifts:
        return ("shift_idempotent", (shifts[0],))
    for s, g in algebra.shift_square_factors(r):
        if g == r:
            continue
        cg = algebra.eventual_period_certificate(g, 6)
        if cg is not None:
            return ("shift_square", (s, g, cg))
    return None


# ---------------------------------------------------------------------------
# Individual category implementations
# ---------------------------------------------------------------------------

def _query_eventual(slp: SLP, rule: int, cell: int, T: int, cert, stats: _Stats) -> int:
    t0, p = cert
    if T >= t0:
        te = t0 + ((T - t0) % p)
    else:
        te = T
    tables = algebra._cached_tables(rule, max(te, 1))
    return _eval_local_rule(slp, tables, te, cell, stats)


def _query_pure_range(slp: SLP, i: int, T: int, spec, stats: _Stats) -> int:
    op, offs = spec
    N = row_length(slp)
    if len(offs) == 1:
        o = offs[0]
        return _get_bit(slp, i + o * T, stats)
    if offs in ((-1, 0, 1), (0, 1), (-1, 0)):
        lo = offs[0] * T
        hi = offs[-1] * T
        length = hi - lo + 1
        if length >= N:
            val, v = cyclic_raw_agg(slp, 0, N, op)
        else:
            val, v = cyclic_raw_agg(slp, i + lo, length, op)
        stats.add(v)
        return val
    if offs == (-1, 1):
        # Positions i - T + 2k, k=0..T.
        if N % 2 == 1:
            period = N
        else:
            period = N // 2
        if T + 1 >= period:
            if N % 2 == 1:
                val, v = cyclic_raw_agg(slp, 0, N, op)
                stats.add(v)
                return val
            parity = (i - T) & 1
            val, v = cyclic_parity_agg(slp, 0, N, parity, op)
            stats.add(v)
            return val
        # Split the unwrapped arithmetic progression into <=3 linear runs of
        # constant wrap quotient (2T < 2N because T+1 < period <= N).
        start = i - T
        q_min = start // N
        q_max = (start + 2 * T) // N
        val: Optional[int] = None
        for q in range(q_min, q_max + 1):
            k_lo = max(0, _ceil_div(q * N - start, 2))
            k_hi = min(T, ((q + 1) * N - 1 - start) // 2)
            if k_lo > k_hi:
                continue
            a = start + 2 * k_lo - q * N
            b = start + 2 * k_hi - q * N
            seg_len = b - a + 1
            seg_parity = a & 1
            sv, visits = cyclic_parity_agg(slp, a, seg_len, seg_parity, op)
            stats.add(visits)
            val = sv if val is None else _combine(op, val, sv)
        assert val is not None
        return val
    raise ValueError("unsupported pure range offsets: %r" % (offs,))


def _query_shift_idempotent(slp: SLP, rule: int, i: int, T: int, shift: int, stats: _Stats) -> int:
    if T == 0:
        return _get_bit(slp, i, stats)
    j = i + shift * (T - 1)
    l = _get_bit(slp, j - 1, stats)
    c = _get_bit(slp, j, stats)
    h = _get_bit(slp, j + 1, stats)
    return algebra.rule_value(rule, l, c, h)


def _query_shift_square(
    slp: SLP, rule: int, i: int, T: int, params, stats: _Stats
) -> int:
    s, g, certg = params
    t0, p = certg
    Rr = algebra._cached_tables(rule, 6)
    Rg = algebra._cached_tables(g, 6)
    if T == 0:
        return _get_bit(slp, i, stats)
    if T % 2 == 0:
        k = T // 2
        if k >= t0:
            tg = t0 + ((k - t0) % p)
            j = i + s * k
            return _eval_local_rule(slp, Rg, tg, j, stats)
        return _eval_local_rule(slp, Rr, T, i, stats)
    k = (T - 1) // 2
    if k >= t0:
        tg = t0 + ((k - t0) % p)
        j = i + s * k
        # F_rule o F_g^{tg} needs radius tg+1 around j; evaluate three
        # radius-tg subwindows using the outer rule.
        vals = []
        for d in (-1, 0, 1):
            vals.append(_eval_local_rule(slp, Rg, tg, j + d, stats))
        return algebra.rule_value(rule, vals[0], vals[1], vals[2])
    return _eval_local_rule(slp, Rr, T, i, stats)


def _majority_nearest_equal_pair(slp: SLP, i: int, T: int, stats: _Stats) -> Optional[int]:
    """Return majority output or None if the light-cone window is alternating."""
    N = row_length(slp)
    if not row_has_pair(slp, "equal"):
        return None
    L = min(T, N)
    best: Optional[Tuple[int, int]] = None  # (distance, value)
    # Left candidate: pair start q <= i, with q >= i-L; pairs [q,q+1] inside
    # cell interval [i-L, i+2).
    q, visits = find_last_pair_cyclic(slp, i - L, L + 2, "equal")
    stats.add(visits)
    if q is not None and q <= i and q >= i - T:
        dist = max(0, i - q - 1)
        val = _get_bit(slp, q, stats)
        best = (dist, val)
    # Right candidate: pair start q >= i+1 within q <= i+T-1.
    if L >= 1:
        q2, visits2 = find_first_pair_cyclic(slp, i + 1, L, "equal")
        stats.add(visits2)
        if q2 is not None and q2 >= i + 1 and q2 <= i + T - 1:
            dist = q2 - i
            val = _get_bit(slp, q2, stats)
            if best is None or dist < best[0]:
                best = (dist, val)
    if best is not None and best[0] <= T:
        return best[1]
    return None


def _query_majority(slp: SLP, i: int, T: int, stats: _Stats) -> int:
    if T == 0:
        return _get_bit(slp, i, stats)
    res = _majority_nearest_equal_pair(slp, i, T, stats)
    if res is not None:
        return res
    return _get_bit(slp, i, stats) ^ (T & 1)


def _query_rule23(slp: SLP, i: int, T: int, stats: _Stats) -> int:
    val = _query_majority(slp, i, T, stats)
    return val ^ (T & 1)


def _query_oriented_234(slp: SLP, i: int, T: int, stats: _Stats) -> int:
    """Canonical monotone oriented-growth rule 234: y_i = h | (l & c)."""
    if T == 0:
        return _get_bit(slp, i, stats)
    N = row_length(slp)
    j = i + T
    if _get_bit(slp, j, stats) == 1:
        return 1
    span = min(2 * T, N)
    if span < 2:
        return 0
    q, visits = find_last_pair_cyclic(slp, j - span, span, "11")
    stats.add(visits)
    if q is None:
        return 0
    length = j - q - 1  # cells q+2 .. j inclusive
    ones, v = cyclic_ones(slp, q + 2, length)
    stats.add(v)
    zeros = length - ones
    return 1 if zeros <= T else 0


def _query_oriented(slp: SLP, rule: int, i: int, T: int, stats: _Stats) -> int:
    if rule == 234:
        return _query_oriented_234(slp, i, T, stats)
    if rule == 248:
        # Linear reverse L equals T_{-1} R where R is cyclic reflection; since
        # F_234 commutes with shifts, query R x at -i via L x at -i-1.
        rev = reverse_slp(slp)
        return _query_oriented_234(rev, -i - 1, T, stats)
    if rule == 168:
        comp = complement_slp(slp)
        return 1 - _query_oriented_234(comp, i, T, stats)
    if rule == 224:
        rev_comp = reverse_slp(complement_slp(slp))
        return 1 - _query_oriented_234(rev_comp, -i - 1, T, stats)
    raise ValueError("not an oriented rule")


# ---------------------------------------------------------------------------
# Public entry points
# ---------------------------------------------------------------------------

def _query_cell(slp: SLP, rule: int, cell: int, T: int, stats: _Stats) -> int:
    cls = query_class(rule)
    if cls is None:
        raise ValueError("rule %d is not in a certified query-easy class" % rule)
    kind, params = cls
    if kind == "eventual":
        return _query_eventual(slp, rule, cell, T, params, stats)
    if kind == "pure_range":
        return _query_pure_range(slp, cell, T, params, stats)
    if kind == "shift_idempotent":
        return _query_shift_idempotent(slp, rule, cell, T, params[0], stats)
    if kind == "shift_square":
        return _query_shift_square(slp, rule, cell, T, params, stats)
    if kind == "majority":
        return _query_majority(slp, cell, T, stats)
    if kind == "rule23":
        return _query_rule23(slp, cell, T, stats)
    if kind == "oriented":
        return _query_oriented(slp, rule, cell, T, stats)
    raise AssertionError("unreachable")


def query_cell(slp: SLP, rule: int, cell: int, T: int) -> int:
    stats = _Stats()
    return _query_cell(slp, int(rule), int(cell), int(T), stats)


def query_cell_with_stats(slp: SLP, rule: int, cell: int, T: int) -> Tuple[int, Dict[str, int]]:
    stats = _Stats()
    val = _query_cell(slp, int(rule), int(cell), int(T), stats)
    return val, {"visits": stats.visits, "bit_reads": stats.bit_reads}
