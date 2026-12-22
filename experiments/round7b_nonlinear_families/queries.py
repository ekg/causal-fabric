"""Exact compressed prediction algorithms for selected nonlinear CA families.

Model
-----
* Fixed elementary CA rule ``R`` in the calibration convention
  ``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1``.
* Initial row ``w_0 in {0,1}^N`` is stored as a binary-concatenation SLP of
  size ``g`` (terminals included) and interpreted periodically on a ring of
  width ``N`` (indices are taken modulo ``N``).
* Query: return ``w_T[i]`` for target index ``i`` and time ``T >= 0`` (an
  arbitrary exact Python integer; bit complexity statements treat T and N as
  binary inputs).

Every method below is exact integer/Boolean arithmetic.  No floating point,
randomness or wall-clock timing is used.  Generic causal-cone evaluation is
included only as a baseline/counterexample; it is polynomial in T, not in
log T.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import rules as rl
from .monoids import (
    EMPTY_ANCHOR_SUMMARY,
    EMPTY_BIT_SUMMARY,
    IDENTITY_MAXPLUS,
    AnchorSummary,
    BitSummary,
    MaxPlusMatrix,
    RangeStats,
    anchor_summary_from_bit,
    anchors_summary_precomputed,
    bit_summary_from_bit,
    bits_summary_precomputed,
    chain_dp_end,
    chain_matrix_from_bit,
    chain_summary_precomputed,
    combine_anchor_summary,
    combine_bit_summary,
    combine_chain_summary,
    finite_range_summary,
    periodic_summary,
)
from .slp import SLP


class AffineEnumerationCapExceeded(RuntimeError):
    """Raised when exact affine offset enumeration exceeds its declared cap."""


def affine_linear_offsets(
    rule: int, time: int, max_terms: int = 20000
) -> Tuple[Optional[Tuple[int, ...]], int, bool]:
    """Exact support of the linear part of an affine rule at time ``time``.

    Uses Frobenius: ``p(S)^time = prod_{b: time_b=1} p(S^(2^b))``.  Returns
    ``(sorted_offsets_or_None, raw_term_budget, capped)``.  When the support
    or intermediate raw combination count exceeds ``max_terms``, loops stop
    and ``capped=True`` (no unbounded enumeration).
    """
    if time < 0:
        raise ValueError("time must be non-negative")
    coeffs = rl.affine_coeffs(rule)
    if coeffs is None:
        raise ValueError("rule is not affine")
    taps = rl.affine_linear_taps(rule)
    if time == 0:
        return (0,), 1, False
    if not taps:
        return (), 1, False

    support = {0}
    raw_terms = 1
    bit_pos = 0
    rem = time
    while rem:
        if rem & 1:
            step = 1 << bit_pos
            new = set()
            for d in support:
                for tap in taps:
                    nd = d + tap * step
                    if nd in new:
                        new.remove(nd)
                    else:
                        new.add(nd)
            raw_terms *= len(taps)
            support = new
            if len(support) > max_terms or raw_terms > max_terms:
                return None, raw_terms, True
        rem >>= 1
        bit_pos += 1
    return tuple(sorted(support)), raw_terms, False


def is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def is_all_ones_bits(n: int) -> bool:
    return n > 0 and (n & (n + 1)) == 0


def generic_cone_query(
    rule: int, target: int, time: int, slp: SLP, max_time: int = 64
) -> Tuple[int, Dict[str, int]]:
    """Memoized causal-cone evaluation baseline (polynomial in T, not log T)."""
    if time < 0:
        raise ValueError("time must be non-negative")
    if time > max_time:
        raise ValueError(f"generic cone query capped at time <= {max_time}")
    n = slp.length
    memo: Dict[Tuple[int, int], int] = {}
    stats = {
        "rule_evals": 0,
        "base_queries": 0,
        "slp_visits": 0,
        "memo_states": 0,
    }

    def rec(t: int, pos: int) -> int:
        pos %= n
        key = (t, pos)
        if key in memo:
            return memo[key]
        if t == 0:
            bit, visits = slp.point(pos)
            stats["base_queries"] += 1
            stats["slp_visits"] += visits
            memo[key] = bit
            return bit
        left = rec(t - 1, pos - 1)
        center = rec(t - 1, pos)
        right = rec(t - 1, pos + 1)
        val = rl.rule_bit(rule, left, center, right)
        stats["rule_evals"] += 1
        memo[key] = val
        return val

    result = rec(time, target % n)
    stats["memo_states"] = len(memo)
    return result, stats


class RulePredictionEngine:
    """Reusable exact query engine for one SLP-compressed ring row."""

    def __init__(self, slp: SLP) -> None:
        if slp.root < 0 or slp.length <= 0:
            raise ValueError("engine requires a non-empty SLP")
        self.slp = slp
        self.N = slp.length
        self._bit_pre: Optional[List[BitSummary]] = None
        self._anchor_pre: Optional[List[AnchorSummary]] = None
        self._chain_pre: Dict[int, List[MaxPlusMatrix]] = {}
        self._reverse_engine: Optional["RulePredictionEngine"] = None
        self._complement_engine: Optional["RulePredictionEngine"] = None
        self.counters: Dict[str, int] = {
            "point_queries": 0,
            "point_visits": 0,
            "periodic_queries": 0,
            "range_pieces": 0,
            "power_combines": 0,
            "affine_terms": 0,
        }

    # -- lazily built summaries / transformed engines -----------------
    def _ensure_bit_pre(self) -> List[BitSummary]:
        if self._bit_pre is None:
            self._bit_pre = bits_summary_precomputed(self.slp)
        return self._bit_pre

    def _ensure_anchor_pre(self) -> List[AnchorSummary]:
        if self._anchor_pre is None:
            self._anchor_pre = anchors_summary_precomputed(self.slp)
        return self._anchor_pre

    def _ensure_chain_pre(self, selected: int) -> List[MaxPlusMatrix]:
        if selected not in self._chain_pre:
            self._chain_pre[selected] = chain_summary_precomputed(
                self.slp, selected
            )
        return self._chain_pre[selected]

    def _reverse(self) -> "RulePredictionEngine":
        if self._reverse_engine is None:
            self._reverse_engine = RulePredictionEngine(self.slp.reverse())
        return self._reverse_engine

    def _complement(self) -> "RulePredictionEngine":
        if self._complement_engine is None:
            self._complement_engine = RulePredictionEngine(
                self.slp.complement()
            )
        return self._complement_engine

    # -- basic operations --------------------------------------------
    def point(self, pos: int) -> int:
        bit, visits = self.slp.point(pos % self.N)
        self.counters["point_queries"] += 1
        self.counters["point_visits"] += visits
        return bit

    def _bit_periodic(self, start: int, length: int) -> BitSummary:
        summary, info = periodic_summary(
            self.slp,
            self._ensure_bit_pre(),
            start,
            length,
            combine_bit_summary,
            EMPTY_BIT_SUMMARY,
        )
        self.counters["periodic_queries"] += 1
        self.counters["range_pieces"] += info["range_pieces"]
        self.counters["power_combines"] += info["power_combines"]
        return summary

    def _anchor_periodic(self, start: int, length: int) -> AnchorSummary:
        summary, info = periodic_summary(
            self.slp,
            self._ensure_anchor_pre(),
            start,
            length,
            combine_anchor_summary,
            EMPTY_ANCHOR_SUMMARY,
        )
        self.counters["periodic_queries"] += 1
        self.counters["range_pieces"] += info["range_pieces"]
        self.counters["power_combines"] += info["power_combines"]
        return summary

    def _chain_periodic(
        self, selected: int, start: int, length: int
    ) -> MaxPlusMatrix:
        summary, info = periodic_summary(
            self.slp,
            self._ensure_chain_pre(selected),
            start,
            length,
            combine_chain_summary,
            IDENTITY_MAXPLUS,
        )
        self.counters["periodic_queries"] += 1
        self.counters["range_pieces"] += info["range_pieces"]
        self.counters["power_combines"] += info["power_combines"]
        return summary  # type: ignore[return-value]

    def _all_ones_range(self, start: int, length: int) -> int:
        s = self._bit_periodic(start, length)
        return int(s.all_ones[0] and s.all_ones[1])

    def _any_one_range(self, start: int, length: int) -> int:
        s = self._bit_periodic(start, length)
        return int(s.any_one[0] or s.any_one[1])

    def _parity_range(self, start: int, length: int) -> int:
        s = self._bit_periodic(start, length)
        return (s.ones[0] + s.ones[1]) & 1

    # -- top-level dispatch ------------------------------------------
    def predict(self, rule: int, target: int, time: int) -> int:
        if time < 0:
            raise ValueError("time must be non-negative")
        target %= self.N
        if time == 0:
            return self.point(target)

        if rule in rl.NILPOTENT_RULES:
            return self._predict_nilpotent(rule, target, time)
        if rl.is_affine(rule):
            return self._predict_affine(rule, target, time)
        if rl.is_monotone(rule):
            return self._predict_monotone(rule, target, time)
        if rule == 23:
            # R23 = complement of self-dual majority M=232; R^T = C^{T mod 2} M^T.
            if time & 1:
                return self._complement().predict(232, target, time)
            return self.predict(232, target, time)
        if rule in rl.ANTITONE_PERIODIC_LOCAL:
            q, p = rl.ANTITONE_PERIODIC_LOCAL[rule]
            return self._predict_eventual_periodic_local(
                rule, target, time, q, p
            )
        if rl.is_one_sided(rule):
            return self._predict_one_sided(rule, target, time)
        if rule in rl.TRAFFIC_RULES:
            if rule == 184:
                return self._predict_traffic184(target, time)
            # 226 = reflection of 184
            rev_target = (self.N - 1 - target) % self.N
            return self._reverse().predict(184, rev_target, time)
        result, _ = generic_cone_query(rule, target, time, self.slp)
        return result

    # -- nilpotent rules ---------------------------------------------
    def _predict_nilpotent(self, rule: int, target: int, time: int) -> int:
        order = rl.NILPOTENT_RULES[rule]
        if time >= order:
            return 0
        # Remaining cases are time == 1 for orders 1/2 (time 0 handled above).
        left = self.point(target - 1)
        center = self.point(target)
        right = self.point(target + 1)
        return rl.rule_bit(rule, left, center, right)

    # -- affine rules ------------------------------------------------
    def _predict_affine(self, rule: int, target: int, time: int) -> int:
        coeffs = rl.affine_coeffs(rule)
        assert coeffs is not None
        a0, _, _, _ = coeffs
        taps = rl.affine_linear_taps(rule)

        if not taps:
            linear = 0
        elif len(taps) == 1:
            linear = self.point(target + taps[0] * time)
        elif is_power_of_two(time):
            k = time.bit_length() - 1
            scale = 1 << k
            linear = 0
            for d in taps:
                linear ^= self.point(target + d * scale)
            self.counters["affine_terms"] += len(taps)
        elif is_all_ones_bits(time):
            tap_set = set(taps)
            if tap_set == {0, 1}:
                linear = self._parity_range(target, time + 1)
            elif tap_set == {0, -1}:
                linear = self._parity_range(target - time, time + 1)
            elif tap_set == {-1, 1}:
                s = self._bit_periodic(target - time, 2 * time + 1)
                linear = s.ones[0] & 1
            else:
                linear = self._affine_enumerate(rule, target, time)
        else:
            linear = self._affine_enumerate(rule, target, time)

        if a0:
            q = len(taps) & 1
            const = 1 if q == 0 else (time & 1)
            return linear ^ const
        return linear

    def _affine_enumerate(self, rule: int, target: int, time: int) -> int:
        offsets, _, capped = affine_linear_offsets(rule, time)
        if capped or offsets is None:
            raise AffineEnumerationCapExceeded(
                "affine coefficient support exceeds declared cap"
            )
        self.counters["affine_terms"] += len(offsets)
        value = 0
        for d in offsets:
            value ^= self.point(target + d)
        return value

    # -- monotone rules ----------------------------------------------
    def _predict_monotone(self, rule: int, target: int, time: int) -> int:
        if rule == 0:
            return 0
        if rule == 255:
            return 1
        if rule == 170:
            return self.point(target + time)
        if rule == 240:
            return self.point(target - time)
        if rule == 204:
            return self.point(target)
        if rule == 128:  # AND over [-T, T]
            return self._all_ones_range(target - time, 2 * time + 1)
        if rule == 254:  # OR over [-T, T]
            return self._any_one_range(target - time, 2 * time + 1)
        if rule == 136:  # AND over [0, T]
            return self._all_ones_range(target, time + 1)
        if rule == 238:  # OR over [0, T]
            return self._any_one_range(target, time + 1)
        if rule == 192:  # AND over [-T, 0]
            return self._all_ones_range(target - time, time + 1)
        if rule == 252:  # OR over [-T, 0]
            return self._any_one_range(target - time, time + 1)
        if rule == 160:  # l & h: parity class offsets -T,-T+2,...,T
            s = self._bit_periodic(target - time, 2 * time + 1)
            return int(s.all_ones[0])
        if rule == 250:  # l | h
            s = self._bit_periodic(target - time, 2 * time + 1)
            return int(s.any_one[0])
        if rule in rl.MONOTONE_LOCAL_ONE_STEP:
            left = self.point(target - 1)
            center = self.point(target)
            right = self.point(target + 1)
            return rl.rule_bit(rule, left, center, right)
        if rule == 232:
            return self._predict_majority(target, time)
        if rule == 168:
            return self._predict_chain(target, time, selected=1, complement=False)
        if rule == 234:
            return self._predict_chain(target, time, selected=0, complement=True)
        if rule == 224:
            rev_target = (self.N - 1 - target) % self.N
            return self._reverse().predict(168, rev_target, time)
        if rule == 248:
            rev_target = (self.N - 1 - target) % self.N
            return self._reverse().predict(234, rev_target, time)
        raise AssertionError(f"unclassified monotone rule {rule}")

    def _predict_chain(
        self, target: int, time: int, selected: int, complement: bool
    ) -> int:
        summary = self._chain_periodic(selected, target - time, 2 * time + 1)
        dp = chain_dp_end(summary)
        exists = dp is not None and dp >= time + 1
        return (0 if exists else 1) if complement else int(exists)

    def _predict_majority(self, target: int, time: int) -> int:
        # Nearest anchor cell (cell in an adjacent equal pair) within cyclic
        # distance <= min(T, N//2); if none, the local alternating region flips
        # every time step.
        max_d = min(time, self.N // 2)

        def has_anchor_in_ball(d: int) -> bool:
            # Edges in [target-d-1, target+d+1] that touch a cell in the ball
            # are exactly edges whose one endpoint is at distance <= d.
            s = self._anchor_periodic(target - d - 1, 2 * d + 3)
            return s.has_edge

        if not has_anchor_in_ball(max_d):
            return self.point(target) ^ (time & 1)

        lo, hi = 0, max_d
        while lo < hi:
            mid = (lo + hi) // 2
            if has_anchor_in_ball(mid):
                hi = mid
            else:
                lo = mid + 1
        d = lo
        if d == 0:
            return self.point(target)

        # At minimal distance d, at least one of target-d, target+d is an
        # anchor cell; any tied anchors have equal value.
        cache: Dict[int, int] = {}

        def bit_at(pos: int) -> int:
            p = pos % self.N
            if p not in cache:
                cache[p] = self.point(p)
            return cache[p]

        def is_anchor_cell(pos: int) -> bool:
            b = bit_at(pos)
            return b == bit_at(pos - 1) or b == bit_at(pos + 1)

        left_pos = target - d
        right_pos = target + d
        left_is = is_anchor_cell(left_pos)
        right_is = is_anchor_cell(right_pos)
        if left_is and right_is:
            lv = bit_at(left_pos)
            rv = bit_at(right_pos)
            if lv != rv:
                raise AssertionError("majority anchor tie with unequal values")
            return lv
        if left_is:
            return bit_at(left_pos)
        if right_is:
            return bit_at(right_pos)
        raise AssertionError("minimal anchor distance search inconsistency")

    # -- number-conserving traffic rule 184 -------------------------
    def _prefix_count_inclusive(self, pos: int) -> int:
        """C(pos) = sum_{j=0..pos} x_j regularized periodically, C(pos)-C(pos-1)=x_pos."""
        total = self._ensure_bit_pre()[self.slp.root].ones[0] + (
            self._ensure_bit_pre()[self.slp.root].ones[1]
        )
        q, r = divmod(pos, self.N)
        # C(r) inclusive = sum_{j=0..r} x_j = ones in [0, r+1)
        prefix_summary, _ = finite_range_summary(
            self.slp,
            self._ensure_bit_pre(),
            0,
            r + 1,
            combine_bit_summary,
            EMPTY_BIT_SUMMARY,
        )
        c_r = prefix_summary.ones[0] + prefix_summary.ones[1]
        return q * total + c_r

    def _traffic_M(self, target: int, time: int) -> int:
        start = target - time
        summary = self._bit_periodic(start, 2 * time + 1)
        max_score0 = summary.max_pref[0]
        if max_score0 is None:
            raise AssertionError("empty bit summary parity in traffic query")
        if max_score0 & 1:
            raise AssertionError("prefix-max score for even positions must be even")
        return self._prefix_count_inclusive(start - 1) + max_score0 // 2

    def _predict_traffic184(self, target: int, time: int) -> int:
        m_i = self._traffic_M(target, time)
        m_prev = self._traffic_M(target - 1, time)
        return (m_i - m_prev) & 1

    # -- antitone local-periodic rules -------------------------------
    def _predict_eventual_periodic_local(
        self, rule: int, target: int, time: int, q: int, period: int
    ) -> int:
        t_eff = time if time < q else q + ((time - q) % period)
        if t_eff == 0:
            return self.point(target)
        # Shrinking causal cone over t_eff steps; t_eff <= q + period - 1 <= 3.
        row = [
            self.point(target + offset)
            for offset in range(-t_eff, t_eff + 1)
        ]
        for _ in range(t_eff):
            new = []
            for i in range(1, len(row) - 1):
                new.append(rl.rule_bit(rule, row[i - 1], row[i], row[i + 1]))
            row = new
        return row[0]

    # -- one-sided nonlinear rules -----------------------------------
    def _predict_one_sided(self, rule: int, target: int, time: int) -> int:
        if rl.is_right_independent(rule) and not rl.is_left_independent(rule):
            rev_target = (self.N - 1 - target) % self.N
            return self._reverse().predict(
                rl.reflect_rule(rule), rev_target, time
            )
        if not rl.is_left_independent(rule):
            raise AssertionError("one-sided dispatch requires left/right independence")
        tt = rl.left_independent_tt(rule)
        if tt == 1:  # NOR(c,h)
            if time & 1:
                m = (time - 1) // 2
                a = self.point(target + m)
                b = self.point(target + m + 1)
                return (1 - a) & (1 - b)
            m = time // 2
            a = self.point(target + m - 1)
            b = self.point(target + m)
            c = self.point(target + m + 1)
            return b | (a & c)
        if tt == 2:  # ~c & h -> ~x_{T-1} & x_T
            return (1 - self.point(target + time - 1)) & self.point(
                target + time
            )
        if tt == 4:  # c & ~h -> x_0 & ~x_1
            return self.point(target) & (1 - self.point(target + 1))
        if tt == 7:  # NAND(c,h)
            if time & 1:
                m = (time - 1) // 2
                a = self.point(target + m)
                b = self.point(target + m + 1)
                return 1 - (a & b)
            m = time // 2
            a = self.point(target + m - 1)
            b = self.point(target + m)
            c = self.point(target + m + 1)
            return b & (a | c)
        if tt == 8:  # c & h -> AND over [0, T]
            return self._all_ones_range(target, time + 1)
        if tt == 11:  # h | ~c -> ~x_{T-1} | x_T
            return (1 - self.point(target + time - 1)) | self.point(
                target + time
            )
        if tt == 13:  # c | ~h -> x_0 | ~x_1
            return self.point(target) | (1 - self.point(target + 1))
        if tt == 14:  # c | h -> OR over [0, T]
            return self._any_one_range(target, time + 1)
        raise AssertionError(
            f"left-independent tt {tt} for rule {rule} reached one-sided method"
        )
