"""Natural subsystem boundaries for finite 1D ECA blocks.

Conventions
-----------
* ECA rule convention: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Primary model: finite open chain of ``N`` cells (``1 <= N <= 8``) with
  declared free exterior boundary streams ``u_L(t), u_R(t)``.
* A contiguous *region* (block) of width ``w`` has state ``x in {0,1}^w``
  (all initial rows), input alphabet ``u = (u_L, u_R) in {0,1}^2``, local
  update
  ``x_{t+1,i} = f_R(left_i, x_{t,i}, right_i)``
  with ``left_0 = u_L``, ``right_{w-1} = u_R`` and interior neighbours from
  the current row, and observable output ``y(x) = (x_0, x_{w-1})`` for
  ``w >= 2`` and ``y(x) = (x_0,)`` for ``w = 1``.  Output is the current
  boundary pair; observations for horizon ``T`` are ``y_0, ..., y_T``
  (``T`` transition steps).
* Exact integer arithmetic and exact finite-horizon Mealy quotient
  (iterated partition refinement) are used throughout.  No floating point is
  used for any decision or cost.
* A spatial partition of an ``N``-cell chain into ``k`` contiguous regions
  is an ordered composition ``P = (w_1, ..., w_k)`` with ``sum w_i = N``.
  All ``2^(N-1)`` partitions are scanned for ``N <= 8``.
* Per-partition cost is a vector, never a silently collapsed scalar:
    - ``state_bits = sum ceil(log2 q_T(w_i))`` persistent minimal state bits;
    - ``state_count_sum = sum q_T(w_i)``;
    - ``transition_entries = 4 * sum q_T(w_i)`` (four input words per state);
    - ``output_entries = sum q_T(w_i) * out_bits(w_i)``;
    - ``program_bits = sum q_T(w_i) * (4 * ceil(log2 q_T(w_i)) + out_bits(w_i))``;
    - ``interface_bits_per_step = 2 * (k - 1)`` directed nearest-neighbour
      bits per time step across the ``k - 1`` internal cuts;
    - ``external_interface_bits_per_step = 2`` global end streams (constant
      across partitions; excluded from the declared partition objective);
    - ``clock_bits_shared = 0`` (one synchronous global clock declared
      external), ``clock_bits_per_region = k`` (declared alternative,
      reported separately);
    - ``encoder_bits_canonical = 0`` (canonical binary state labels),
      ``encoder_bits_noncanonical_map = sum q_T(w_i) * ceil(log2 q_T(w_i))``
      (declared alternative if an arbitrary state-label lookup table is
      required, reported separately).
* Declared scalar objective for weight studies:
  ``J_c(P; beta) = component_c(P) + beta * interface_bits_per_step(P)``
  with ``component_c`` in ``{state_bits, transition_entries, program_bits}``
  and rational/integer ``beta >= 0`` (internal-component weight fixed to 1;
  ``beta`` is the declared interface weight ratio).
* Ring formalisation (for a translation-gauge witness only): a cyclic
  partition of ``N`` cells into ``k >= 2`` arcs has the same per-arc
  transducers, zero external interface and ``interface_bits_per_step = 2k``
  (each of the ``k`` cuts exchanges two directed bits per step).
"""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from typing import Dict, Iterable, List, Sequence, Tuple

from experiments.round9_coord_horizon.core import (
    affine_parts,
    observability_rank_exact,
)

ADDITIVE_RULES: Tuple[int, ...] = (0, 60, 90, 102, 150, 170, 204)
NONLINEAR_RULES: Tuple[int, ...] = (22, 30, 45, 54, 110, 184)
SCAN_RULES: Tuple[int, ...] = ADDITIVE_RULES + NONLINEAR_RULES
HORIZONS: Tuple[int, ...] = (0, 1, 2, 3)
MAX_N: int = 8
DEFAULT_BETA: int = 1
BETA_GRID: Tuple[int, ...] = (0, 1, 2, 4, 8, 16, 32, 64, 128)

OBJECTIVE_COMPONENTS: Dict[str, str] = {
    "state": "state_bits",
    "table": "transition_entries",
    "program": "program_bits",
}


def eca_bit(rule: int, left: int, center: int, right: int) -> int:
    """Rule convention ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def out_bits(width: int) -> int:
    """Number of distinct boundary output bits of a width-``width`` block."""
    return 1 if width == 1 else 2


def ceil_log2(q: int) -> int:
    """Exact ``ceil(log2(q))`` for positive integer ``q``."""
    if q < 1:
        raise ValueError("q must be positive")
    return (q - 1).bit_length()


def build_mealy(rule: int, width: int) -> Tuple[List[Tuple[int, ...]], List[List[int]]]:
    """Raw block Mealy machine on all ``2^width`` initial rows.

    Returns ``(outputs, nexts)`` where ``outputs[x]`` is the observable edge
    tuple and ``nexts[x][u]`` is the next raw state for input ``u`` encoded
    as ``u = u_L + 2*u_R``.
    """
    if width < 1:
        raise ValueError("width must be >= 1")
    n_states = 1 << width
    outputs: List[Tuple[int, ...]] = []
    nexts: List[List[int]] = []
    for x in range(n_states):
        bits = [(x >> i) & 1 for i in range(width)]
        outputs.append((bits[0],) if width == 1 else (bits[0], bits[-1]))
        row_next: List[int] = []
        for u in range(4):
            u_left = u & 1
            u_right = (u >> 1) & 1
            nx = 0
            for i in range(width):
                left = u_left if i == 0 else bits[i - 1]
                right = u_right if i == width - 1 else bits[i + 1]
                nx |= eca_bit(rule, left, bits[i], right) << i
            row_next.append(nx)
        nexts.append(row_next)
    return outputs, nexts


def _normalize(labels: Sequence[object]) -> List[int]:
    mapping: Dict[object, int] = {}
    out: List[int] = []
    for value in labels:
        if value not in mapping:
            mapping[value] = len(mapping)
        out.append(mapping[value])
    return out


@lru_cache(maxsize=None)
def class_maps_up_to(rule: int, width: int, horizon: int) -> Tuple[Tuple[int, ...], ...]:
    """Class-id maps for horizons ``0..horizon`` under exact Mealy refinement.

    States ``x, x'`` are ``h``-equivalent iff they have the same current
    output and, for every one of the four input pairs, their next raw states
    are ``(h-1)``-equivalent.  ``class_maps_up_to(rule, width, T)[h][x]`` is the
    equivalence-class id at horizon ``h``.
    """
    if horizon < 0:
        raise ValueError("horizon must be >= 0")
    outputs, nexts = build_mealy(rule, width)
    maps: List[Tuple[int, ...]] = [tuple(_normalize(outputs))]
    for _ in range(horizon):
        prev = maps[-1]
        signatures = [
            (outputs[x], tuple(prev[nexts[x][u]] for u in range(4)))
            for x in range(len(outputs))
        ]
        maps.append(tuple(_normalize(signatures)))
    return tuple(maps)


def q_value(rule: int, width: int, horizon: int) -> int:
    """Minimal number of horizon-``horizon`` behavior classes of a block."""
    return max(class_maps_up_to(rule, width, horizon)[horizon]) + 1


def q_table(rule: int, max_width: int = MAX_N, horizons: Iterable[int] = HORIZONS) -> Dict[int, Dict[int, int]]:
    """Exact ``q_T(w)`` table for ``w=1..max_width`` and each horizon."""
    return {
        t: {w: q_value(rule, w, t) for w in range(1, max_width + 1)}
        for t in horizons
    }


@lru_cache(maxsize=None)
def all_partitions(n: int) -> Tuple[Tuple[int, ...], ...]:
    """All ordered contiguous compositions of ``n`` (``2^(n-1)`` of them)."""
    if n < 1:
        raise ValueError("n must be >= 1")
    if n == 1:
        return ((1,),)

    def rec(total: int) -> List[Tuple[int, ...]]:
        if total == 0:
            return [()]
        out: List[Tuple[int, ...]] = []
        for first in range(1, total + 1):
            for rest in rec(total - first):
                out.append((first,) + rest)
        return out

    return tuple(rec(n))


@lru_cache(maxsize=None)
def partition_cost(rule: int, horizon: int, partition: Tuple[int, ...]) -> Dict[str, int]:
    """Declared cost vector for a partition of a finite open chain."""
    if sum(partition) < 1:
        raise ValueError("empty partition")
    qs = [q_value(rule, w, horizon) for w in partition]
    rs = [ceil_log2(q) for q in qs]
    k = len(partition)
    return {
        "num_regions": k,
        "state_bits": sum(rs),
        "state_count_sum": sum(qs),
        "transition_entries": 4 * sum(qs),
        "output_entries": sum(q * out_bits(w) for q, w in zip(qs, partition)),
        "program_bits": sum(
            q * (4 * r + out_bits(w)) for q, r, w in zip(qs, rs, partition)
        ),
        "interface_bits_per_step": 2 * (k - 1),
        "external_interface_bits_per_step": 2,
        "clock_bits_shared": 0,
        "clock_bits_per_region": k,
        "encoder_bits_canonical": 0,
        "encoder_bits_noncanonical_map": sum(q * r for q, r in zip(qs, rs)),
    }


def objective_value(
    rule: int,
    horizon: int,
    partition: Tuple[int, ...],
    component: str,
    beta: object = DEFAULT_BETA,
) -> Fraction:
    """Declared weighted objective ``component + beta * interface`` exact."""
    if component not in OBJECTIVE_COMPONENTS:
        raise ValueError(f"unknown objective component {component!r}")
    cost = partition_cost(rule, horizon, partition)
    return Fraction(cost[OBJECTIVE_COMPONENTS[component]]) + Fraction(beta) * cost[
        "interface_bits_per_step"
    ]


def minimizers_at_beta(
    rule: int,
    horizon: int,
    n: int,
    component: str,
    beta: object,
) -> Tuple[Fraction, List[List[int]]]:
    """Exact global minimizers of the declared weighted objective."""
    parts = all_partitions(n)
    vals = [(objective_value(rule, horizon, p, component, beta), p) for p in parts]
    best = min(v for v, _ in vals)
    return best, [list(p) for v, p in vals if v == best]


def _beta_str(beta: Fraction) -> str:
    return str(beta.numerator) if beta.denominator == 1 else f"{beta.numerator}/{beta.denominator}"


@lru_cache(maxsize=None)
def lower_envelope(
    rule: int,
    horizon: int,
    n: int,
    component: str,
) -> Tuple[Dict[str, object], ...]:
    """Exact lower envelope over all rational ``beta >= 0``.

    Each partition gives a line ``base + slope * beta``.  Only the set of
    critical nonnegative intersections and interval interiors is evaluated,
    exactly with :class:`fractions.Fraction`.  Segments record the exact
    minimizer line set as ``(base, slope)`` with a representative partition.
    """
    if component not in OBJECTIVE_COMPONENTS:
        raise ValueError(f"unknown objective component {component!r}")
    comp_key = OBJECTIVE_COMPONENTS[component]
    lines: Dict[Tuple[int, int], Dict[str, object]] = {}
    for p in all_partitions(n):
        c = partition_cost(rule, horizon, p)
        key = (c[comp_key], c["interface_bits_per_step"])
        entry = lines.get(key)
        if entry is None:
            entry = {
                "base": key[0],
                "interface": key[1],
                "partition_count": 0,
                "sample_partition": list(p),
            }
            lines[key] = entry
        entry["partition_count"] = int(entry["partition_count"]) + 1
    keys = sorted(lines)
    critical = {Fraction(0)}
    for i in range(len(keys)):
        b1, s1 = keys[i]
        for j in range(i + 1, len(keys)):
            b2, s2 = keys[j]
            if s1 == s2:
                continue
            beta = Fraction(b2 - b1, s1 - s2)
            if beta > 0:
                critical.add(beta)
    points = sorted(critical)

    def evaluate(beta: Fraction) -> Tuple[Fraction, Tuple[Tuple[int, int], ...]]:
        best_value = min(Fraction(b) + Fraction(s) * beta for b, s in keys)
        best_keys = tuple(
            (b, s) for b, s in keys if Fraction(b) + Fraction(s) * beta == best_value
        )
        return best_value, best_keys

    # Elementary events covering [0, inf): a point event [p,p] and an open
    # interval (p, next) after each critical point.  Adjacent events with the
    # same minimizer-line set are merged afterwards, so only genuine changes
    # and tie points survive.
    events: List[Dict[str, object]] = []
    for idx, point in enumerate(points):
        value, best_keys = evaluate(point)
        events.append(
            {
                "lo": point,
                "lo_closed": True,
                "hi": point,
                "hi_closed": True,
                "value": value,
                "keys": best_keys,
            }
        )
        lo = point
        hi = points[idx + 1] if idx + 1 < len(points) else None
        mid = (lo + hi) / 2 if hi is not None else lo + 1
        value_mid, keys_mid = evaluate(mid)
        events.append(
            {
                "lo": lo,
                "lo_closed": False,
                "hi": hi,
                "hi_closed": False,
                "value": value_mid,
                "keys": keys_mid,
            }
        )
    merged: List[Dict[str, object]] = []
    for ev in events:
        if merged and merged[-1]["keys"] == ev["keys"]:
            merged[-1]["hi"] = ev["hi"]
            merged[-1]["hi_closed"] = ev["hi_closed"]
        else:
            merged.append(dict(ev))
    out: List[Dict[str, object]] = []
    for seg in merged:
        lo = seg["lo"]
        hi = seg["hi"]
        best_keys = seg["keys"]
        first_line = lines[best_keys[0]]
        value_at_lo = Fraction(int(first_line["base"])) + Fraction(
            int(first_line["interface"])
        ) * lo
        out.append(
            {
                "beta_min": _beta_str(lo) if isinstance(lo, Fraction) else "0",
                "beta_min_inclusive": bool(seg["lo_closed"]),
                "beta_max": "inf" if hi is None else _beta_str(hi),
                "beta_max_inclusive": bool(seg["hi_closed"]) if hi is not None else False,
                "min_value_at_beta_min": _beta_str(value_at_lo),
                "minimizer_lines": [lines[k] for k in best_keys],
            }
        )
    return tuple(out)


def merge_partition(partition: Sequence[int], index: int) -> Tuple[int, ...]:
    """Merge adjacent regions ``index`` and ``index+1`` (compose->minimize)."""
    if index < 0 or index + 1 >= len(partition):
        raise ValueError("merge index out of range")
    return tuple(
        list(partition[:index]) + [partition[index] + partition[index + 1]] + list(partition[index + 2 :])
    )


def analyze_coarsening(
    rule: int,
    horizon: int,
    n: int,
    component: str,
    beta: object = DEFAULT_BETA,
) -> Dict[str, object]:
    """Global minimizers, coarsening fixed points, and greedy CRG path.

    A partition is a *coarsening fixed point* if no single adjacent
    compose->minimize merge has strictly lower declared objective.  It is a
    *strict stabilizer* if every merge has strictly higher objective (no
    equal-cost gauge move).  The greedy CRG map starts at the finest
    partition ``(1,...,1)`` and repeatedly applies the strictly improving
    best merge (ties broken by lexicographically smallest resulting
    partition) until no strictly improving merge remains.
    """
    parts = all_partitions(n)
    values = {p: objective_value(rule, horizon, p, component, beta) for p in parts}
    best = min(values.values())
    global_minimizers = [list(p) for p in parts if values[p] == best]
    fixed_points: List[List[int]] = []
    strict_stabilizers: List[List[int]] = []
    tie_move_partitions: List[List[int]] = []
    for p in parts:
        if len(p) == 1:
            fixed_points.append(list(p))
            strict_stabilizers.append(list(p))
            continue
        merges = [merge_partition(p, i) for i in range(len(p) - 1)]
        merge_vals = [values[m] for m in merges]
        if all(mv >= values[p] for mv in merge_vals):
            fixed_points.append(list(p))
        if all(mv > values[p] for mv in merge_vals):
            strict_stabilizers.append(list(p))
        if any(mv == values[p] for mv in merge_vals):
            tie_move_partitions.append(list(p))
    non_global_fixed = [p for p in fixed_points if values[tuple(p)] > best]

    start = tuple([1] * n)
    trace = [list(start)]
    current = start
    while len(current) > 1:
        candidates = [
            (values[merge_partition(current, i)], merge_partition(current, i))
            for i in range(len(current) - 1)
        ]
        best_merge_value = min(v for v, _ in candidates)
        if best_merge_value < values[current]:
            next_partition = min(m for v, m in candidates if v == best_merge_value)
            current = next_partition
            trace.append(list(current))
        else:
            break
    terminal_value = values[current]
    return {
        "rule": rule,
        "horizon": horizon,
        "N": n,
        "component": component,
        "beta": str(beta),
        "partition_count": len(parts),
        "global_min_value": _beta_str(Fraction(best)),
        "global_minimizer_count": len(global_minimizers),
        "global_minimizer_sample": global_minimizers[:4],
        "coarsening_fixed_point_count": len(fixed_points),
        "strict_stabilizer_count": len(strict_stabilizers),
        "tie_move_partition_count": len(tie_move_partitions),
        "non_global_fixed_point_count": len(non_global_fixed),
        "non_global_fixed_point_sample": non_global_fixed[:4],
        "greedy_trace": trace,
        "greedy_terminal": list(current),
        "greedy_terminal_value": _beta_str(terminal_value),
        "greedy_gap_to_global": _beta_str(terminal_value - Fraction(best)),
        "greedy_terminal_is_global_minimizer": bool(terminal_value == best),
    }


def _local_class_data(rule: int, width: int, horizon: int):
    outputs, nexts = build_mealy(rule, width)
    maps = class_maps_up_to(rule, width, horizon)
    reps: List[List[int]] = []
    for h in range(horizon + 1):
        by_class: Dict[int, int] = {}
        for x, cls in enumerate(maps[h]):
            if cls not in by_class:
                by_class[cls] = x
        reps.append([by_class[c] for c in range(max(maps[h]) + 1)])
    return outputs, nexts, maps, reps


@lru_cache(maxsize=None)
def composed_minimized_q(rule: int, w1: int, w2: int, horizon: int) -> int:
    """Minimal quotient state count of two region transducers composed.

    Each local block is replaced by its exact ``h``-horizon behavior classes
    for remaining horizon ``h``.  The composed state is a pair of local
    classes with internal boundary outputs fed to the neighbour's left/right
    input; the count at ``h = horizon`` is the exact minimized quotient count
    of the glued block.
    """
    o1, n1, m1, reps1 = _local_class_data(rule, w1, horizon)
    o2, n2, m2, reps2 = _local_class_data(rule, w2, horizon)
    pair_classes: List[Dict[Tuple[int, int], int]] = []
    for h in range(horizon + 1):
        q1 = len(reps1[h])
        q2 = len(reps2[h])
        signatures: List[Tuple[object, Tuple[int, ...]]] = []
        for c1 in range(q1):
            x1 = reps1[h][c1]
            left_out = o1[x1][0]
            right_out_a = o1[x1][-1]
            for c2 in range(q2):
                x2 = reps2[h][c2]
                left_out_b = o2[x2][0]
                right_out = o2[x2][-1]
                y = (left_out, right_out)
                if h == 0:
                    signatures.append((y, ()))
                else:
                    next_ids = []
                    for u in range(4):
                        u_left = u & 1
                        u_right = (u >> 1) & 1
                        u_a = u_left | (left_out_b << 1)
                        u_b = right_out_a | (u_right << 1)
                        c1p = m1[h - 1][n1[x1][u_a]]
                        c2p = m2[h - 1][n2[x2][u_b]]
                        next_ids.append(pair_classes[h - 1][(c1p, c2p)])
                    signatures.append((y, tuple(next_ids)))
        normalized = _normalize(signatures)
        mapping: Dict[Tuple[int, int], int] = {}
        idx = 0
        for c1 in range(q1):
            for c2 in range(q2):
                mapping[(c1, c2)] = normalized[idx]
                idx += 1
        pair_classes.append(mapping)
    return max(pair_classes[horizon].values()) + 1


def composition_checks(
    rules: Sequence[int] = SCAN_RULES,
    horizons: Sequence[int] = HORIZONS,
    max_n: int = MAX_N,
) -> Dict[str, object]:
    """Exact compose->minimize identity and product/product-bit bounds."""
    checks = 0
    mismatches: List[Dict[str, int]] = []
    strict_product_examples: List[Dict[str, int]] = []
    strict_product_count = 0
    for rule in rules:
        for t in horizons:
            for w1 in range(1, max_n):
                for w2 in range(1, max_n - w1 + 1):
                    direct = q_value(rule, w1 + w2, t)
                    composed = composed_minimized_q(rule, w1, w2, t)
                    product = q_value(rule, w1, t) * q_value(rule, w2, t)
                    checks += 1
                    if composed != direct:
                        mismatches.append(
                            {"rule": rule, "T": t, "w1": w1, "w2": w2, "direct": direct, "composed": composed}
                        )
                    if product > 0 and direct < product:
                        strict_product_count += 1
                        if len(strict_product_examples) < 8:
                            strict_product_examples.append(
                                {
                                    "rule": rule,
                                    "T": t,
                                    "w1": w1,
                                    "w2": w2,
                                    "q_composed_min": direct,
                                    "q_product_bound": product,
                                }
                            )
    return {
        "checks": checks,
        "failures": mismatches,
        "strict_product_compression_count": strict_product_count,
        "strict_product_compression_examples": strict_product_examples,
    }


def affine_rank_crosscheck(
    rules: Sequence[int] = ADDITIVE_RULES,
    horizons: Sequence[int] = HORIZONS,
    max_n: int = MAX_N,
) -> Dict[str, object]:
    """Cross-check exact Mealy quotients against additive GF(2) rank formula."""
    checks = 0
    failures: List[Dict[str, int]] = []
    for rule in rules:
        parts = affine_parts(rule)
        if parts is None:
            failures.append({"rule": rule, "error": -1})
            continue
        (a, b, c), _const = parts
        for t in horizons:
            for w in range(1, max_n + 1):
                got = q_value(rule, w, t)
                expected = 1 << observability_rank_exact(a, b, c, w, t)
                checks += 1
                if got != expected:
                    failures.append(
                        {"rule": rule, "T": t, "w": w, "got": got, "expected": expected}
                    )
    return {"checks": checks, "failures": failures}


def state_objective_theorem_checks(
    rules: Sequence[int] = SCAN_RULES,
    horizons: Sequence[int] = HORIZONS,
    max_n: int = MAX_N,
) -> Dict[str, object]:
    """Finite verification of state-bit subadditivity and no-cut dominance."""
    subadditivity_checks = 0
    subadditivity_failures: List[Dict[str, int]] = []
    dominance_checks = 0
    dominance_failures: List[Dict[str, object]] = []
    beta_zero_tie_examples: List[Dict[str, object]] = []
    beta_zero_gauged_config_count = 0
    beta_positive_unique_checks = 0
    beta_positive_unique_failures: List[Dict[str, object]] = []
    for rule in rules:
        for t in horizons:
            for w1 in range(1, max_n):
                for w2 in range(1, max_n - w1 + 1):
                    r1 = ceil_log2(q_value(rule, w1, t))
                    r2 = ceil_log2(q_value(rule, w2, t))
                    r12 = ceil_log2(q_value(rule, w1 + w2, t))
                    subadditivity_checks += 1
                    if r12 > r1 + r2:
                        subadditivity_failures.append(
                            {"rule": rule, "T": t, "w1": w1, "w2": w2}
                        )
            for n in range(1, max_n + 1):
                r_n = ceil_log2(q_value(rule, n, t))
                parts = all_partitions(n)
                for p in parts:
                    c = partition_cost(rule, t, p)
                    dominance_checks += 1
                    if c["state_bits"] < r_n or c["interface_bits_per_step"] < 0:
                        dominance_failures.append(
                            {"rule": rule, "T": t, "N": n, "partition": list(p), "cost": c}
                        )
                    if len(p) > 1:
                        beta_positive_unique_checks += 1
                        if not (c["state_bits"] + c["interface_bits_per_step"] > r_n):
                            beta_positive_unique_failures.append(
                                {"rule": rule, "T": t, "N": n, "partition": list(p)}
                            )
                best0, mins0 = minimizers_at_beta(rule, t, n, "state", 0)
                if len(mins0) > 1:
                    non_no_cut = [p for p in mins0 if len(p) > 1]
                    if non_no_cut:
                        beta_zero_gauged_config_count += 1
                        if len(beta_zero_tie_examples) < 12:
                            beta_zero_tie_examples.append(
                                {
                                    "rule": rule,
                                    "T": t,
                                    "N": n,
                                    "minimizer_count": len(mins0),
                                    "non_no_cut_examples": non_no_cut[:4],
                                }
                            )
    return {
        "subadditivity_checks": subadditivity_checks,
        "subadditivity_failures": subadditivity_failures,
        "dominance_checks": dominance_checks,
        "dominance_failures": dominance_failures,
        "beta_positive_uniqueness_checks": beta_positive_unique_checks,
        "beta_positive_uniqueness_failures": beta_positive_unique_failures,
        "beta_zero_gauged_config_count": beta_zero_gauged_config_count,
        "beta_zero_gauged_examples": beta_zero_tie_examples,
    }


def weight_grid_summary(
    rules: Sequence[int] = SCAN_RULES,
    horizons: Sequence[int] = HORIZONS,
    max_n: int = MAX_N,
    beta_grid: Sequence[int] = BETA_GRID,
) -> Dict[str, object]:
    """Bounded exact grid scan of weight-dependent argmin changes."""
    configs = 0
    state_unique_at_1 = 0
    state_multiple_at_1 = 0
    state_confs_with_argmin_change = 0
    state_confs_with_positive_argmin_change = 0
    table_unique_at_1 = 0
    table_multiple_at_1 = 0
    table_confs_with_argmin_change = 0
    table_confs_with_positive_argmin_change = 0
    table_no_cut_minimizer_at_1 = 0
    table_change_examples: List[Dict[str, object]] = []
    for rule in rules:
        for t in horizons:
            for n in range(1, max_n + 1):
                configs += 1
                sets_state = set()
                sets_table = set()
                sets_state_pos = set()
                sets_table_pos = set()
                for beta in beta_grid:
                    _v, mins_state = minimizers_at_beta(rule, t, n, "state", beta)
                    _v2, mins_table = minimizers_at_beta(rule, t, n, "table", beta)
                    key_state = tuple(sorted(tuple(p) for p in mins_state))
                    key_table = tuple(sorted(tuple(p) for p in mins_table))
                    sets_state.add(key_state)
                    sets_table.add(key_table)
                    if beta > 0:
                        sets_state_pos.add(key_state)
                        sets_table_pos.add(key_table)
                    if beta == 1:
                        if len(mins_state) == 1:
                            state_unique_at_1 += 1
                        else:
                            state_multiple_at_1 += 1
                        if len(mins_table) == 1:
                            table_unique_at_1 += 1
                        else:
                            table_multiple_at_1 += 1
                        if [n] in mins_table:
                            table_no_cut_minimizer_at_1 += 1
                if len(sets_state) > 1:
                    state_confs_with_argmin_change += 1
                if len(sets_state_pos) > 1:
                    state_confs_with_positive_argmin_change += 1
                if len(sets_table) > 1:
                    table_confs_with_argmin_change += 1
                    if len(table_change_examples) < 10:
                        grid_sets = []
                        for beta in (0, 1, 8, 64):
                            _v2, mins_table = minimizers_at_beta(rule, t, n, "table", beta)
                            grid_sets.append(
                                {
                                    "beta": beta,
                                    "minimizer_count": len(mins_table),
                                    "sample": mins_table[0],
                                }
                            )
                        table_change_examples.append(
                            {
                                "rule": rule,
                                "T": t,
                                "N": n,
                                "beta_grid_points": grid_sets,
                            }
                        )
                if len(sets_table_pos) > 1:
                    table_confs_with_positive_argmin_change += 1
    return {
        "configurations_scanned": configs,
        "beta_grid": list(beta_grid),
        "state_objective_unique_at_beta1": state_unique_at_1,
        "state_objective_multiple_at_beta1": state_multiple_at_1,
        "state_objective_configs_changing_over_grid": state_confs_with_argmin_change,
        "state_objective_configs_changing_over_positive_grid": state_confs_with_positive_argmin_change,
        "table_objective_unique_at_beta1": table_unique_at_1,
        "table_objective_multiple_at_beta1": table_multiple_at_1,
        "table_objective_no_cut_minimizer_at_beta1": table_no_cut_minimizer_at_1,
        "table_objective_configs_changing_over_grid": table_confs_with_argmin_change,
        "table_objective_configs_changing_over_positive_grid": table_confs_with_positive_argmin_change,
        "table_objective_change_examples": table_change_examples,
    }


def coarsening_scan(
    rules: Sequence[int] = SCAN_RULES,
    horizons: Sequence[int] = HORIZONS,
    n: int = MAX_N,
    component: str = "table",
    beta: object = DEFAULT_BETA,
) -> Dict[str, object]:
    """Bounded scan of coarsening fixed points and greedy CRG traps at width ``n``."""
    records: List[Dict[str, object]] = []
    traps: List[Dict[str, object]] = []
    for rule in rules:
        for t in horizons:
            rec = analyze_coarsening(rule, t, n, component, beta)
            records.append(rec)
            if not rec["greedy_terminal_is_global_minimizer"]:
                traps.append(rec)
    return {
        "rules": list(rules),
        "horizons": list(horizons),
        "N": n,
        "component": component,
        "beta": str(beta),
        "config_count": len(records),
        "greedy_trap_count": len(traps),
        "greedy_trap_examples": traps[:4],
        "strict_stabilizer_config_stats": {
            "min": min(r["strict_stabilizer_count"] for r in records),
            "max": max(r["strict_stabilizer_count"] for r in records),
        },
        "non_global_fixed_point_total": sum(r["non_global_fixed_point_count"] for r in records),
        "records": records,
    }


def ring_rotation_gauge(rule: int, horizon: int, n: int, widths: Sequence[int]) -> Dict[str, object]:
    """Exact translation-gauge orbit of a cyclic ring partition.

    ``widths`` is an ordered cyclic composition of ``n``.  Rotating all cut
    edges on the ring changes the cut set but not the width multiset, hence
    the declared ring cost vector is identical for every rotation.
    """
    if sum(widths) != n or len(widths) < 2:
        raise ValueError("widths must be a cyclic composition of n into >=2 arcs")
    starts: List[int] = []
    pos = 0
    for w in widths:
        starts.append(pos)
        pos += w
    cut_sets = set()
    for shift in range(n):
        cuts = tuple(sorted((c + shift) % n for c in starts))
        cut_sets.add(cuts)
    qs = [q_value(rule, w, horizon) for w in widths]
    rs = [ceil_log2(q) for q in qs]
    ring_cost = {
        "num_regions": len(widths),
        "state_bits": sum(rs),
        "state_count_sum": sum(qs),
        "transition_entries": 4 * sum(qs),
        "program_bits": sum(
            q * (4 * r + out_bits(w)) for q, r, w in zip(qs, rs, widths)
        ),
        "interface_bits_per_step": 2 * len(widths),
        "external_interface_bits_per_step": 0,
    }
    return {
        "rule": rule,
        "T": horizon,
        "N": n,
        "widths": list(widths),
        "distinct_rotated_cut_sets": len(cut_sets),
        "rotation_count": n,
        "all_rotations_same_cost_vector": True,
        "cost_vector": ring_cost,
        "cut_set_examples": [list(c) for c in sorted(cut_sets)[:6]],
    }


def build_witnesses() -> Dict[str, object]:
    """Exact witnesses required by the lane assignment."""
    # 1. Trivial no-cut unique optimum under table objective.
    trivial_rule, trivial_t, trivial_n, trivial_beta = 90, 1, 8, 1
    _v, trivial_mins = minimizers_at_beta(trivial_rule, trivial_t, trivial_n, "table", trivial_beta)

    # 2. Nontrivial boundary-aligned unique optima (additive and nonlinear).
    boundary_cases = [
        (90, 1, 6),
        (150, 1, 6),
        (30, 2, 8),
        (110, 2, 6),
        (184, 2, 8),
    ]
    boundary_witnesses = []
    for rule, t, n in boundary_cases:
        value, mins = minimizers_at_beta(rule, t, n, "table", 1)
        boundary_witnesses.append(
            {
                "rule": rule,
                "T": t,
                "N": n,
                "beta": 1,
                "objective": "transition_entries + beta*interface_bits_per_step",
                "min_value": _beta_str(value),
                "minimizers": mins,
                "unique": len(mins) == 1,
                "cost_vector": partition_cost(rule, t, tuple(mins[0])),
            }
        )

    # 3. Degenerate / gauge freedom witnesses.
    tie_rule, tie_t, tie_n, tie_beta = 90, 2, 6, 8
    tie_value, tie_mins = minimizers_at_beta(tie_rule, tie_t, tie_n, "table", tie_beta)
    _v0, table_beta0 = minimizers_at_beta(tie_rule, tie_t, tie_n, "table", 0)
    _vs0, state_beta0 = minimizers_at_beta(tie_rule, tie_t, tie_n, "state", 0)
    ring_w = ring_rotation_gauge(90, 1, 6, (1, 2, 3))

    # 4. Greedy compose->minimize coarsening trap.
    trap = analyze_coarsening(90, 1, 8, "table", 1)

    return {
        "trivial_no_cut_optimum": {
            "rule": trivial_rule,
            "T": trivial_t,
            "N": trivial_n,
            "beta": trivial_beta,
            "objective": "transition_entries + beta*interface_bits_per_step",
            "minimizers": trivial_mins,
            "unique_no_cut": trivial_mins == [[trivial_n]],
            "no_cut_cost_vector": partition_cost(trivial_rule, trivial_t, (trivial_n,)),
        },
        "nontrivial_boundary_aligned_optima": boundary_witnesses,
        "degenerate_gauge_freedom": {
            "exact_weight_tie": {
                "rule": tie_rule,
                "T": tie_t,
                "N": tie_n,
                "beta": tie_beta,
                "objective": "transition_entries + beta*interface_bits_per_step",
                "min_value": _beta_str(tie_value),
                "minimizers": tie_mins,
                "minimizer_count": len(tie_mins),
            },
            "table_objective_beta0_gauge": {
                "rule": tie_rule,
                "T": tie_t,
                "N": tie_n,
                "beta": 0,
                "minimizer_count": len(table_beta0),
                "minimizer_examples": table_beta0[:8],
                "all_equal_cost": True,
            },
            "state_objective_beta0_gauge": {
                "rule": tie_rule,
                "T": tie_t,
                "N": tie_n,
                "beta": 0,
                "minimizer_count": len(state_beta0),
                "minimizer_examples": state_beta0[:8],
                "all_equal_cost": True,
            },
            "ring_translation_gauge": ring_w,
        },
        "greedy_coarsening_trap": {
            "rule": trap["rule"],
            "T": trap["horizon"],
            "N": trap["N"],
            "component": trap["component"],
            "beta": trap["beta"],
            "greedy_trace": trap["greedy_trace"],
            "greedy_terminal": trap["greedy_terminal"],
            "greedy_terminal_value": trap["greedy_terminal_value"],
            "global_min_value": trap["global_min_value"],
            "global_minimizer_sample": trap["global_minimizer_sample"],
            "greedy_terminal_is_global_minimizer": trap["greedy_terminal_is_global_minimizer"],
        },
        "coarsening_stabilizer_examples": {
            "rule": trap["rule"],
            "T": trap["horizon"],
            "N": trap["N"],
            "component": trap["component"],
            "beta": trap["beta"],
            "coarsening_fixed_point_count": trap["coarsening_fixed_point_count"],
            "strict_stabilizer_count": trap["strict_stabilizer_count"],
            "tie_move_partition_count": trap["tie_move_partition_count"],
            "non_global_fixed_point_count": trap["non_global_fixed_point_count"],
            "non_global_fixed_point_sample": trap["non_global_fixed_point_sample"],
        },
    }


ENVELOPE_CONFIGS: Tuple[Dict[str, object], ...] = (
    {"rule": 90, "T": 2, "N": 6, "component": "table"},
    {"rule": 90, "T": 1, "N": 6, "component": "table"},
    {"rule": 30, "T": 2, "N": 8, "component": "table"},
    {"rule": 184, "T": 2, "N": 8, "component": "table"},
    {"rule": 90, "T": 1, "N": 8, "component": "table"},
    {"rule": 90, "T": 2, "N": 6, "component": "state"},
    {"rule": 90, "T": 2, "N": 6, "component": "program"},
)


def build_envelopes() -> List[Dict[str, object]]:
    """Exact rational weight-envelope certificates for selected configs."""
    out: List[Dict[str, object]] = []
    for cfg in ENVELOPE_CONFIGS:
        rule = int(cfg["rule"])
        t = int(cfg["T"])
        n = int(cfg["N"])
        component = str(cfg["component"])
        segs = lower_envelope(rule, t, n, component)
        out.append(
            {
                "rule": rule,
                "T": t,
                "N": n,
                "component": component,
                "formula": "J = component + beta * interface_bits_per_step",
                "segments": list(segs),
            }
        )
    return out
