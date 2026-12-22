"""Exact associative monoids and SLP range/periodic aggregation.

All summaries are finite exact integer/boolean records; ``None`` denotes
max-plus minus infinity or an absent parity class.  ``combine(a, b)`` always
returns the summary of the concatenation ``a`` followed by ``b``.  Block
summaries store local position parities relative to the start of their own
block; ``combine`` shifts the right block's parity by ``len(a) mod 2`` and
shifts its prefix-score by ``2*ones(a) - len(a)``.

No expansion of the SLP is performed by ``range_summary`` or
``periodic_summary``; the only recursion is along the two interval boundary
paths of the grammar (at most O(g) inspected nodes).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .slp import SLP, SLPNode, ceil_log2


# ---------------------------------------------------------------------------
# BitSummary: AND / OR / parity / count by local parity + prefix-max score
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BitSummary:
    """Summary of a finite bit block.

    ``ones[p]``        count of 1 bits at local positions q == p (mod 2);
    ``all_ones[p]``    True iff every local position of parity p is 1
                       (vacuously True if that parity is absent);
    ``any_one[p]``     True iff at least one local position of parity p is 1;
    ``max_pref[p]``    max over local q of parity p of ``2*c(q) - q`` where
                       ``c(q) = sum_{t=0..q} bit_t`` (inclusive prefix sum);
                       ``None`` if no local position of parity p exists.
    """

    length: int
    ones: Tuple[int, int]
    all_ones: Tuple[bool, bool]
    any_one: Tuple[bool, bool]
    max_pref: Tuple[Optional[int], Optional[int]]


EMPTY_BIT_SUMMARY = BitSummary(
    length=0,
    ones=(0, 0),
    all_ones=(True, True),
    any_one=(False, False),
    max_pref=(None, None),
)


def bit_summary_from_bit(bit: int) -> BitSummary:
    b = int(bit) & 1
    return BitSummary(
        length=1,
        ones=(b, 0),
        all_ones=(bool(b), True),
        any_one=(bool(b), False),
        max_pref=(2 * b, None),
    )


def parity_count(length: int, parity: int) -> int:
    """Number of q in 0..length-1 with q mod 2 == parity."""
    if length <= 0:
        return 0
    if parity == 0:
        return (length + 1) // 2
    return length // 2


def combine_bit_summary(a: BitSummary, b: BitSummary) -> BitSummary:
    la = a.length
    lb = b.length
    shift_parity = la & 1
    shift_score = 2 * (a.ones[0] + a.ones[1]) - la

    ones = [0, 0]
    all_ones = [True, True]
    any_one = [False, False]
    max_pref: List[Optional[int]] = [None, None]

    for p in (0, 1):
        # Right block local parity q maps to global parity q ^ shift_parity.
        bq = p ^ shift_parity
        ones[p] = a.ones[p] + b.ones[bq]

        present_a = parity_count(la, p) > 0
        present_b = parity_count(lb, bq) > 0
        all_ones[p] = (a.all_ones[p] or not present_a) and (
            b.all_ones[bq] or not present_b
        )
        any_one[p] = bool(a.any_one[p] or b.any_one[bq])

        best = a.max_pref[p]
        if b.max_pref[bq] is not None:
            cand = shift_score + b.max_pref[bq]  # type: ignore[operator]
            best = cand if best is None or cand > best else best
        max_pref[p] = best

    return BitSummary(
        length=la + lb,
        ones=(ones[0], ones[1]),
        all_ones=(all_ones[0], all_ones[1]),
        any_one=(any_one[0], any_one[1]),
        max_pref=(max_pref[0], max_pref[1]),
    )


def bit_summary_of_word(word: Sequence[int]) -> BitSummary:
    acc = EMPTY_BIT_SUMMARY
    for bit in word:
        acc = combine_bit_summary(acc, bit_summary_from_bit(bit))
    return acc


# ---------------------------------------------------------------------------
# AnchorSummary: adjacent-equal edges for majority-rule query
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AnchorSummary:
    """Summary of a block for adjacent-equal (anchor) detection.

    ``first_edge``/``last_edge`` are 0-based local indices j with j+1 < length
    and bit_j == bit_{j+1}; ``None`` when no internal edge exists.  Boundary
    edges between concatenated blocks are added by ``combine_anchor_summary``.
    """

    length: int
    first_bit: int
    last_bit: int
    has_edge: bool
    first_edge: Optional[int]
    last_edge: Optional[int]
    first_edge_value: int
    last_edge_value: int


EMPTY_ANCHOR_SUMMARY = AnchorSummary(
    length=0,
    first_bit=0,
    last_bit=0,
    has_edge=False,
    first_edge=None,
    last_edge=None,
    first_edge_value=0,
    last_edge_value=0,
)


def anchor_summary_from_bit(bit: int) -> AnchorSummary:
    b = int(bit) & 1
    return AnchorSummary(
        length=1,
        first_bit=b,
        last_bit=b,
        has_edge=False,
        first_edge=None,
        last_edge=None,
        first_edge_value=0,
        last_edge_value=0,
    )


def combine_anchor_summary(a: AnchorSummary, b: AnchorSummary) -> AnchorSummary:
    if a.length == 0:
        return b
    if b.length == 0:
        return a
    la = a.length
    boundary_eq = a.last_bit == b.first_bit
    boundary_edge = la - 1

    if a.has_edge:
        first_edge = a.first_edge
        first_val = a.first_edge_value
    elif boundary_eq:
        first_edge = boundary_edge
        first_val = a.last_bit
    elif b.has_edge:
        first_edge = la + b.first_edge  # type: ignore[operator]
        first_val = b.first_edge_value
    else:
        first_edge = None
        first_val = 0

    if b.has_edge:
        last_edge = la + b.last_edge  # type: ignore[operator]
        last_val = b.last_edge_value
    elif boundary_eq:
        last_edge = boundary_edge
        last_val = a.last_bit
    elif a.has_edge:
        last_edge = a.last_edge
        last_val = a.last_edge_value
    else:
        last_edge = None
        last_val = 0

    return AnchorSummary(
        length=la + b.length,
        first_bit=a.first_bit,
        last_bit=b.last_bit,
        has_edge=bool(a.has_edge or b.has_edge or boundary_eq),
        first_edge=first_edge,
        last_edge=last_edge,
        first_edge_value=first_val,
        last_edge_value=last_val,
    )


def anchor_summary_of_word(word: Sequence[int]) -> AnchorSummary:
    acc = EMPTY_ANCHOR_SUMMARY
    for bit in word:
        acc = combine_anchor_summary(acc, anchor_summary_from_bit(bit))
    return acc


# ---------------------------------------------------------------------------
# Max-plus 3x3 matrices for the monotone chain DP
# ---------------------------------------------------------------------------

# A matrix is a 3-tuple of 3-tuples of Optional[int]; None means -infinity.
MaxPlusMatrix = Tuple[
    Tuple[Optional[int], Optional[int], Optional[int]],
    Tuple[Optional[int], Optional[int], Optional[int]],
    Tuple[Optional[int], Optional[int], Optional[int]],
]


def maxplus_mul(a: MaxPlusMatrix, b: MaxPlusMatrix) -> MaxPlusMatrix:
    """Max-plus matrix product ``a * b`` (composition a after b)."""
    out = [[None, None, None] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            best: Optional[int] = None
            for k in range(3):
                av = a[i][k]
                bv = b[k][j]
                if av is None or bv is None:
                    continue
                cand = av + bv
                best = cand if best is None or cand > best else best
            out[i][j] = best
    return (
        (out[0][0], out[0][1], out[0][2]),
        (out[1][0], out[1][1], out[1][2]),
        (out[2][0], out[2][1], out[2][2]),
    )


IDENTITY_MAXPLUS: MaxPlusMatrix = (
    (0, None, None),
    (None, 0, None),
    (None, None, 0),
)

# Per-bit transition matrices for the recurrence
#   dp[i] = 1 + max(0, dp[i-1], dp[i-2])   if bit_i == selected
#   dp[i] = -infinity                      otherwise
# with state vector [dp[i-2], dp[i-1], 0] -> [dp[i-1], dp[i], 0].
CHAIN_SELECTED: MaxPlusMatrix = (
    (None, 0, None),
    (1, 1, 1),
    (None, None, 0),
)
CHAIN_UNSELECTED: MaxPlusMatrix = (
    (None, 0, None),
    (None, None, None),
    (None, None, 0),
)


def chain_matrix_from_bit(bit: int, selected: int) -> MaxPlusMatrix:
    return CHAIN_SELECTED if (int(bit) & 1) == selected else CHAIN_UNSELECTED


def combine_chain_summary(
    a: MaxPlusMatrix, b: MaxPlusMatrix
) -> MaxPlusMatrix:
    """Summary of block A followed by block B."""
    return maxplus_mul(b, a)


def chain_dp_end(summary: MaxPlusMatrix) -> Optional[int]:
    """dp at the last position after scanning the summarized block."""
    return summary[1][2]


# ---------------------------------------------------------------------------
# Generic summary precomputation, finite range queries and periodic powering
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RangeStats:
    pieces: int
    combines: int
    inspected_nodes: int


def precompute_summaries(
    slp: SLP, from_bit: Callable[[int], object], combine: Callable[[object, object], object]
) -> List[object]:
    out: List[object] = []
    for node in slp.nodes:
        if node.op == "bit":
            out.append(from_bit(node.bit))
        else:
            out.append(combine(out[node.left], out[node.right]))  # type: ignore[arg-type]
    return out


def finite_range_summary(
    slp: SLP,
    pre: Sequence[object],
    left: int,
    right: int,
    combine: Callable[[object, object], object],
    empty: object,
) -> Tuple[object, RangeStats]:
    """Summary of expansion positions [left, right), with 0 <= left <= right <= N."""
    n = slp.length
    if not (0 <= left <= right <= n):
        raise ValueError("range outside expansion")
    if left == right:
        return empty, RangeStats(0, 0, 0)
    pieces: List[object] = []
    inspected = 0

    def rec(node_id: int, start: int, end: int) -> None:
        nonlocal inspected
        if right <= start or end <= left:
            return
        inspected += 1
        if left <= start and end <= right:
            pieces.append(pre[node_id])
            return
        node = slp.nodes[node_id]
        if node.op == "cat":
            mid = start + slp.nodes[node.left].length
            rec(node.left, start, mid)
            rec(node.right, mid, end)

    rec(slp.root, 0, n)
    acc = empty
    combines = 0
    for piece in pieces:
        acc = combine(acc, piece)
        combines += 1
    return acc, RangeStats(len(pieces), combines, inspected)


def monoid_power(
    base: object,
    exponent: int,
    combine: Callable[[object, object], object],
    empty: object,
) -> Tuple[object, int]:
    """Return ``base^exponent`` under ``combine`` and the number of combines."""
    if exponent < 0:
        raise ValueError("negative exponent")
    result = empty
    cur = base
    n = exponent
    combines = 0
    while n > 0:
        if n & 1:
            result = combine(result, cur)
            combines += 1
        n >>= 1
        if n:
            cur = combine(cur, cur)
            combines += 1
    return result, combines


def periodic_summary(
    slp: SLP,
    pre: Sequence[object],
    start: int,
    length: int,
    combine: Callable[[object, object], object],
    empty: object,
) -> Tuple[object, Dict[str, int]]:
    """Summary of the periodic extension of the SLP word over a logical range.

    The expansion word of period ``N = slp.length`` is extended to all integer
    positions by ``x[p] = word[p mod N]``.  Returns the summary of positions
    ``start, start+1, ..., start+length-1`` in that order plus exact operation
    counters.
    """
    n = slp.length
    if n <= 0:
        raise ValueError("empty grammar has no periodic extension")
    if length < 0:
        raise ValueError("negative length")
    info = {
        "period": n,
        "requested_length": length,
        "range_pieces": 0,
        "power_combines": 0,
        "full_periods": 0,
    }
    if length == 0:
        return empty, info

    r = start % n
    remaining = length
    acc = empty

    # Suffix of the first period (or a partial prefix if the range fits).
    take = min(remaining, n - r)
    if take > 0:
        part, stats = finite_range_summary(
            slp, pre, r, r + take, combine, empty
        )
        acc = combine(acc, part)
        info["range_pieces"] += stats.pieces
        remaining -= take

    # Whole periods.
    if remaining >= n:
        q = remaining // n
        info["full_periods"] = q
        powered, pcomb = monoid_power(pre[slp.root], q, combine, empty)  # type: ignore[arg-type]
        acc = combine(acc, powered)
        info["power_combines"] += pcomb
        remaining -= q * n

    # Prefix of the next period.
    if remaining > 0:
        part, stats = finite_range_summary(
            slp, pre, 0, remaining, combine, empty
        )
        acc = combine(acc, part)
        info["range_pieces"] += stats.pieces
    return acc, info


def bits_summary_precomputed(slp: SLP) -> List[BitSummary]:
    return precompute_summaries(slp, bit_summary_from_bit, combine_bit_summary)  # type: ignore[return-value]


def anchors_summary_precomputed(slp: SLP) -> List[AnchorSummary]:
    return precompute_summaries(  # type: ignore[return-value]
        slp, anchor_summary_from_bit, combine_anchor_summary
    )


def chain_summary_precomputed(slp: SLP, selected: int) -> List[MaxPlusMatrix]:
    return precompute_summaries(  # type: ignore[return-value]
        slp,
        lambda b: chain_matrix_from_bit(b, selected),
        combine_chain_summary,
    )


def bit_summary_range(
    slp: SLP, pre: List[BitSummary], left: int, right: int
) -> Tuple[BitSummary, RangeStats]:
    return finite_range_summary(  # type: ignore[return-value]
        slp, pre, left, right, combine_bit_summary, EMPTY_BIT_SUMMARY
    )


def bit_summary_periodic(
    slp: SLP, pre: List[BitSummary], start: int, length: int
) -> Tuple[BitSummary, Dict[str, int]]:
    return periodic_summary(  # type: ignore[return-value]
        slp, pre, start, length, combine_bit_summary, EMPTY_BIT_SUMMARY
    )
