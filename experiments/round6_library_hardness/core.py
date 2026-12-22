"""Exact complexity reductions and small-instance bounds for heterogeneous
program libraries (Round 6 lane 7).

The exact economics model is inherited from ``experiments.r5b_library.core``:
a type has a compiled-program realization ``(p, q, g)`` and a per-instance
direct-table realization ``(t, b, 1)``; the declared scalar is

    storage_bits + lambda * compile_gates + mu * runtime_operations.

This module keeps that accounting unchanged and adds:

* static subset compilation: exact 0/1-knapsack reduction from an abstract
  library accounting model, pseudo-polynomial DP, explicit-catalog
  tractability bound, and greedy/LP bounds;
* dynamic offline cache: exact interval-selection characterization, explicit
  0/1-knapsack reduction for bypass-enabled caching, and domain mapping of
  the cited strong general-caching hardness result;
* a task-coverage extension (one compiled program can serve several tasks)
  and its exact Set Cover reduction;
* multi-host placement: H=1 reduction to static knapsack, fixed-compiled-set
  decomposition into independent per-host knapsacks, and a valid per-pair
  relaxation lower bound.

All numerical quantities here are exact integers or exact ``Fraction``
values.  The abstract reductions use arbitrary nonnegative integer metrics;
they are *not* claimed to be realizable by the restricted CA-catalog metric
family (see ``ca_static_dp_work_bound`` and notes.md).
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import e
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.r5b_library import core as lib


# ---------------------------------------------------------------------------
# Abstract library records (same fields consumed by r5b_library.core)
# ---------------------------------------------------------------------------


def _nonneg_int(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return int(value)


def abstract_type(
    type_id: str,
    *,
    program_storage_bits: int,
    table_storage_bits: int,
    program_compile_gates: int = 0,
    table_compile_gates: int = 0,
    state_bits: int = 0,
    program_runtime_gate_evals_per_step: int = 0,
    table_runtime_lookups_per_step: int = 1,
    w: int = 0,
) -> Dict:
    """Build an abstract type record with declared nonnegative integer metrics.

    The record uses the exact key names read by ``r5b_library.core``;
    ``rules`` is empty because no CA semantics are asserted for abstract
    metric choices.
    """
    return {
        "id": str(type_id),
        "w": _nonneg_int("w", w),
        "rules": [],
        "state_bits": _nonneg_int("state_bits", state_bits),
        "table_entries": 0,
        "table_storage_bits": _nonneg_int("table_storage_bits", table_storage_bits),
        "table_compile_gates": _nonneg_int("table_compile_gates", table_compile_gates),
        "table_runtime_lookups_per_step": _nonneg_int(
            "table_runtime_lookups_per_step", table_runtime_lookups_per_step
        ),
        "program_storage_bits": _nonneg_int(
            "program_storage_bits", program_storage_bits
        ),
        "program_compile_gates": _nonneg_int(
            "program_compile_gates", program_compile_gates
        ),
        "program_runtime_gate_evals_per_step": _nonneg_int(
            "program_runtime_gate_evals_per_step",
            program_runtime_gate_evals_per_step,
        ),
    }


# ---------------------------------------------------------------------------
# 0/1 knapsack: source solvers and bounds
# ---------------------------------------------------------------------------


def _check_knapsack(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Tuple[List[int], List[int], int]:
    if len(weights) != len(values):
        raise ValueError("weights and values must have equal length")
    ws = [_nonneg_int("weight", w) for w in weights]
    vs = [_nonneg_int("value", v) for v in values]
    if any(w == 0 for w in ws):
        raise ValueError("reduction weights must be positive; zero weights are degenerate")
    cap = _nonneg_int("capacity", capacity)
    return ws, vs, cap


def knapsack_exact(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Exhaustive exact 0/1 knapsack solver for small instances.

    Maximizes total value with total weight <= capacity.  Empty selection is
    always feasible.  Ties are resolved by the smallest mask, but all
    optimal masks and the optimal value are reported.
    """
    ws, vs, cap = _check_knapsack(weights, values, capacity)
    m = len(ws)
    best_value = 0
    best_masks: List[int] = []
    for mask in range(1 << m):
        weight = 0
        value = 0
        for i in range(m):
            if (mask >> i) & 1:
                weight += ws[i]
                value += vs[i]
        if weight > cap:
            continue
        if value > best_value:
            best_value = value
            best_masks = [mask]
        elif value == best_value:
            best_masks.append(mask)
    best_mask = min(best_masks) if best_masks else 0
    best_weight = sum(ws[i] for i in range(m) if (best_mask >> i) & 1)
    return {
        "m": m,
        "capacity": cap,
        "best_value": best_value,
        "best_weight": best_weight,
        "best_mask": best_mask,
        "optimal_masks": sorted(best_masks),
        "optimal_count": len(best_masks),
    }


def knapsack_greedy_density(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Plain density-ordered greedy (takes fitting items, skips non-fitting).

    No constant approximation ratio is claimed for this rule alone: a single
    high-density item can block a much more valuable larger item.  Returns
    exact integer value/weight and selected indices.
    """
    ws, vs, cap = _check_knapsack(weights, values, capacity)
    m = len(ws)
    order = sorted(
        range(m), key=lambda i: (-Fraction(vs[i], ws[i]), i)
    )
    weight = 0
    value = 0
    selected: List[int] = []
    for i in order:
        if weight + ws[i] <= cap:
            weight += ws[i]
            value += vs[i]
            selected.append(i)
    return {
        "value": value,
        "weight": weight,
        "selected_indices": sorted(selected),
        "order": order,
    }


def knapsack_greedy_plus_single(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Density greedy augmented by the best single fitting item (1/2-approx).

    Returns ``value = max(density_greedy_value, best_single_value)``.
    """
    ws, vs, cap = _check_knapsack(weights, values, capacity)
    greedy = knapsack_greedy_density(ws, vs, cap)
    best_single_value = 0
    best_single_index: Optional[int] = None
    for i, (w, v) in enumerate(zip(ws, vs)):
        if w <= cap and v > best_single_value:
            best_single_value = v
            best_single_index = i
    if best_single_value > greedy["value"]:
        return {
            "value": best_single_value,
            "weight": ws[best_single_index],
            "selected_indices": [best_single_index],
            "source": "best_single",
        }
    return {
        "value": greedy["value"],
        "weight": greedy["weight"],
        "selected_indices": greedy["selected_indices"],
        "source": "density_greedy",
    }


def knapsack_lp_bound(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Fraction:
    """Exact fractional-knapsack optimum (an upper bound on integer OPT)."""
    ws, vs, cap = _check_knapsack(weights, values, capacity)
    order = sorted(
        range(len(ws)), key=lambda i: (-Fraction(vs[i], ws[i]), i)
    )
    remaining = cap
    total = Fraction(0)
    for i in order:
        if remaining <= 0:
            break
        take = min(remaining, ws[i])
        total += Fraction(vs[i] * take, ws[i])
        remaining -= take
    return total


# ---------------------------------------------------------------------------
# Explicit reduction: 0/1 knapsack -> static subset compilation
# ---------------------------------------------------------------------------


def knapsack_to_static_library(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Map 0/1 knapsack to the abstract static library accounting model.

    For item i construct one type with multiplicity 1, horizon 1, weights
    (lambda, mu) = (0, 0), program storage ``p_i = a_i`` and table fallback
    storage ``t_i = a_i + v_i`` (compile/runtime metrics 0).  Then

        scalar(S) = table_only_scalar - sum_{i in S} v_i

    for every feasible S with sum_{i in S} a_i <= capacity.
    """
    ws, vs, cap = _check_knapsack(weights, values, capacity)
    types = [
        abstract_type(
            f"K{i}",
            program_storage_bits=ws[i],
            table_storage_bits=ws[i] + vs[i],
            program_compile_gates=0,
            table_compile_gates=0,
            state_bits=0,
            program_runtime_gate_evals_per_step=0,
        )
        for i in range(len(ws))
    ]
    return {
        "types": types,
        "multiplicities": [1] * len(ws),
        "h": 1,
        "weight": lib.weights(0, 0),
        "capacity_bits": cap,
        "table_only_scalar": sum(ws[i] + vs[i] for i in range(len(ws))),
    }


def static_reduction_solve(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Solve the mapped static library instance with r5b exact solvers."""
    mapped = knapsack_to_static_library(weights, values, capacity)
    enumerated = lib.enumerate_subsets(
        mapped["types"],
        mapped["multiplicities"],
        mapped["h"],
        mapped["weight"],
        mapped["capacity_bits"],
    )
    dp = lib.subset_knapsack_dp(
        mapped["types"],
        mapped["multiplicities"],
        mapped["h"],
        mapped["weight"],
        mapped["capacity_bits"],
    )
    best_scalar = enumerated["best_scalar_cost"]
    recovered_value = mapped["table_only_scalar"] - best_scalar
    return {
        "mapped": mapped,
        "enumerated": enumerated,
        "dp": dp,
        "best_scalar_cost": best_scalar,
        "recovered_knapsack_value": recovered_value,
        "recovered_mask": enumerated["best"]["compiled_indices"],
        "dp_matches_exhaustive": dp["cost"]["scalar_cost"] == best_scalar,
    }


def static_reduction_check(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Compare source knapsack optimum and mapped library optimum exactly."""
    source = knapsack_exact(weights, values, capacity)
    solved = static_reduction_solve(weights, values, capacity)
    return {
        "source_best_value": source["best_value"],
        "recovered_knapsack_value": solved["recovered_knapsack_value"],
        "match": source["best_value"] == solved["recovered_knapsack_value"],
        "dp_matches_exhaustive": solved["dp_matches_exhaustive"],
        "source_best_mask": source["best_mask"],
        "recovered_mask": solved["recovered_mask"],
        "optimal_scalar": solved["best_scalar_cost"],
    }


# ---------------------------------------------------------------------------
# Restricted CA catalog: explicit-encoding tractability
# ---------------------------------------------------------------------------

CA_CATALOG_SPECS: Tuple[Tuple[str, int, Tuple[int, ...]], ...] = (
    ("W2_A", 2, (30, 90)),
    ("W2_B", 2, (110, 150)),
    ("W3_A", 3, (110, 30, 90)),
    ("W3_B", 3, (150, 60, 204)),
    ("W4_A", 4, (90, 150, 30, 60)),
    ("W4_B", 4, (30, 110, 204, 90)),
)


def ca_catalog() -> List[Dict]:
    """The six Round-5B CA catalog types built by the exact r5b convention."""
    return [
        lib.make_type(type_id, w, rules)
        for type_id, w, rules in CA_CATALOG_SPECS
    ]


def ca_static_dp_work_bound(types: Sequence[Dict], capacity: Optional[int]) -> Dict:
    """Exact DP work bound under the explicit CA catalog representation.

    Each type carries an explicit ``rules`` list of length ``w`` (one 8-bit
    local rule per cell).  Program storage is ``p_i = 8*w_i``; any capacity
    above ``sum_i p_i`` is non-binding, so the 0/1 knapsack DP has at most
    ``min(capacity, sum p_i) + 1`` capacity states per item and
    ``min(capacity, sum p_i) <= 8 * sum_i w_i``.  Since the explicit rule
    lists have total length ``sum_i w_i``, DP work is polynomial in the
    explicit catalog input length.
    """
    m = len(types)
    total_width = sum(int(t["w"]) for t in types)
    total_program_bits = sum(int(t["program_storage_bits"]) for t in types)
    explicit_rule_entries = sum(len(t["rules"]) for t in types)
    if capacity is None:
        cap = total_program_bits
    else:
        cap = min(_nonneg_int("capacity", 0 if capacity is None else capacity), total_program_bits)
    dp_state_count = cap + 1
    dp_work_upper = m * dp_state_count
    return {
        "m": m,
        "total_width": total_width,
        "explicit_rule_entries": explicit_rule_entries,
        "total_program_bits": total_program_bits,
        "effective_capacity_bits": cap,
        "dp_state_count": dp_state_count,
        "dp_work_upper": dp_work_upper,
        "capacity_to_width_bound_holds": cap <= 8 * total_width,
        "program_bits_equal_8_width": all(
            int(t["program_storage_bits"]) == 8 * int(t["w"]) for t in types
        ),
        "input_length_lower_bound": total_width,
        "work_is_o_input_squared": (
            True
            if total_width == 0
            else dp_work_upper <= 9 * total_width * total_width
        ),
    }


# ---------------------------------------------------------------------------
# Dynamic offline cache: interval-selection formulation
# ---------------------------------------------------------------------------


def cache_intervals(sequence: Sequence[int], types: Sequence[Dict]) -> Dict:
    """Consecutive-request intervals for the exact bypass-enabled cache.

    Baseline compile cost is ``sum_t q[seq[t]]`` (every request a miss).  For
    each type i and each consecutive pair of request positions (a, b), an
    interval ``[a, b)`` of size ``p_i`` and weight ``q_i`` represents keeping
    i resident from after request a through request b, saving one compile at
    b.  Pointwise interval capacity on every elementary segment
    ``a <= s < b`` is the cache capacity condition.
    """
    seq = [int(i) for i in sequence]
    m = len(types)
    if any(i < 0 or i >= m for i in seq):
        raise ValueError("sequence contains an out-of-range type index")
    positions: Dict[int, List[int]] = {i: [] for i in range(m)}
    for t, i in enumerate(seq):
        positions[i].append(t)
    intervals = []
    for i, pos in positions.items():
        size = int(types[i]["program_storage_bits"])
        weight = int(types[i]["program_compile_gates"])
        for a, b in zip(pos, pos[1:]):
            intervals.append({
                "type_index": i,
                "start": a,
                "end": b,
                "size": size,
                "weight": weight,
            })
    baseline = sum(int(types[i]["program_compile_gates"]) for i in seq)
    return {
        "sequence": seq,
        "intervals": intervals,
        "baseline_compile_gates": baseline,
        "segments": max(0, len(seq) - 1),
    }


def enumerate_cache_intervals(
    sequence: Sequence[int], types: Sequence[Dict], capacity: int
) -> Dict:
    """Exhaustive exact interval-selection optimum for small instances.

    Returns the maximum selectable saving, baseline compile cost, and exact
    optimal compile cost ``baseline - saving``.  This is an independent
    verification target for ``r5b_library.core.cache_dp``.
    """
    cap = _nonneg_int("capacity", capacity)
    info = cache_intervals(sequence, types)
    intervals = info["intervals"]
    n = len(intervals)
    if n > 20:
        raise ValueError("interval enumeration is intended only for small instances")
    segments = info["segments"]
    best_saving = 0
    best_masks: List[int] = []
    for mask in range(1 << n):
        if segments > 0:
            used = [0] * segments
            feasible = True
            for j, itv in enumerate(intervals):
                if not ((mask >> j) & 1):
                    continue
                for s in range(itv["start"], itv["end"]):
                    if 0 <= s < segments:
                        used[s] += itv["size"]
                        if used[s] > cap:
                            feasible = False
                            break
                if not feasible:
                    break
            if not feasible:
                continue
        saving = 0
        for j, itv in enumerate(intervals):
            if (mask >> j) & 1:
                saving += itv["weight"]
        if saving > best_saving:
            best_saving = saving
            best_masks = [mask]
        elif saving == best_saving:
            best_masks.append(mask)
    best_mask = min(best_masks) if best_masks else 0
    selected = [j for j in range(n) if (best_mask >> j) & 1]
    return {
        "baseline_compile_gates": info["baseline_compile_gates"],
        "max_saving": best_saving,
        "optimal_compile_gates": info["baseline_compile_gates"] - best_saving,
        "best_mask": best_mask,
        "selected_interval_indices": selected,
        "optimal_interval_mask_count": len(best_masks),
    }


# ---------------------------------------------------------------------------
# Explicit reduction: 0/1 knapsack -> bypass-enabled offline cache
# ---------------------------------------------------------------------------


def knapsack_to_cache(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Map 0/1 knapsack to bypass-enabled offline cache (compile-gate objective).

    Type i has program storage ``p_i = a_i`` and compile cost ``q_i = v_i``.
    Sequence is two identical passes ``[0,1,...,m-1, 0,1,...,m-1]``.
    Consecutive-request intervals for all types intersect on the segment
    between the two passes, so a selected interval subset is feasible iff its
    total weight is <= capacity.  The exact optimum is

        cache_opt = 2*sum_i v_i - knapsack_opt.
    """
    ws, vs, cap = _check_knapsack(weights, values, capacity)
    m = len(ws)
    types = [
        abstract_type(
            f"K{i}",
            program_storage_bits=ws[i],
            table_storage_bits=0,
            program_compile_gates=vs[i],
            table_compile_gates=0,
            state_bits=0,
            program_runtime_gate_evals_per_step=0,
        )
        for i in range(m)
    ]
    sequence = list(range(m)) + list(range(m))
    baseline = 2 * sum(vs)
    return {
        "types": types,
        "sequence": sequence,
        "capacity_bits": cap,
        "baseline_compile_gates": baseline,
        "expected_compile_gates": baseline - knapsack_exact(ws, vs, cap)["best_value"],
    }


def cache_reduction_check(
    weights: Sequence[int], values: Sequence[int], capacity: int
) -> Dict:
    """Compare source knapsack optimum and mapped cache DP optimum exactly."""
    mapped = knapsack_to_cache(weights, values, capacity)
    dp = lib.cache_dp(mapped["sequence"], mapped["types"], mapped["capacity_bits"])
    interval = enumerate_cache_intervals(
        mapped["sequence"], mapped["types"], mapped["capacity_bits"]
    )
    source = knapsack_exact(weights, values, capacity)
    predicted = mapped["baseline_compile_gates"] - source["best_value"]
    return {
        "source_best_value": source["best_value"],
        "predicted_compile_gates": predicted,
        "cache_dp_compile_gates": dp["compile_gates"],
        "interval_compile_gates": interval["optimal_compile_gates"],
        "match": dp["compile_gates"] == predicted,
        "interval_matches_dp": interval["optimal_compile_gates"] == dp["compile_gates"],
        "dp_misses": dp["misses"],
        "dp_hits": dp["hits"],
    }


def cache_bypass_vs_mandatory_witness() -> Dict:
    """Exact witness that bypass is a distinct semantics on small sizes.

    Abstract pages P0(size 1, cost 1), P1(size 2, cost 2); capacity 2;
    sequence [0,1,0].  Bypassing P1 keeps P0 resident and costs 3 compile
    gates, while mandatory insertion evicts P0 and costs 4.
    """
    types = [
        abstract_type(
            "P0",
            program_storage_bits=1,
            table_storage_bits=0,
            program_compile_gates=1,
        ),
        abstract_type(
            "P1",
            program_storage_bits=2,
            table_storage_bits=0,
            program_compile_gates=2,
        ),
    ]
    sequence = [0, 1, 0]
    capacity = 2
    dp = lib.cache_dp(sequence, types, capacity)
    mandatory = lib.cache_mandatory_insert_dp(sequence, types, capacity)
    return {
        "sequence": sequence,
        "capacity_bits": capacity,
        "bypass_enabled_compile_gates": dp["compile_gates"],
        "mandatory_insert_compile_gates": mandatory["compile_gates"],
        "strictly_better_with_bypass": dp["compile_gates"] < mandatory["compile_gates"],
        "bypass_enabled_hits": dp["hits"],
        "mandatory_insert_hits": mandatory["hits"],
    }


# ---------------------------------------------------------------------------
# Task-coverage extension and Set Cover reduction
# ---------------------------------------------------------------------------


def coverage_cost(
    programs: Sequence[Dict], penalties: Sequence[int], selected_mask: int
) -> Dict:
    """Storage of selected programs plus penalties of uncovered tasks."""
    m = len(programs)
    n_tasks = len(penalties)
    covered = set()
    storage = 0
    for i, program in enumerate(programs):
        if (selected_mask >> i) & 1:
            storage += _nonneg_int("storage_bits", int(program["storage_bits"]))
            for task in program["covers"]:
                task = int(task)
                if task < 0 or task >= n_tasks:
                    raise ValueError("program covers out-of-range task")
                covered.add(task)
    uncovered = [t for t in range(n_tasks) if t not in covered]
    uncovered_penalty = sum(_nonneg_int("penalty", int(penalties[t])) for t in uncovered)
    return {
        "selected_mask": int(selected_mask),
        "storage_bits": storage,
        "covered_tasks": sorted(covered),
        "uncovered_tasks": uncovered,
        "uncovered_penalty": uncovered_penalty,
        "cost": storage + uncovered_penalty,
    }


def coverage_enumerate_exact(
    programs: Sequence[Dict], penalties: Sequence[int]
) -> Dict:
    """Exhaustive exact minimum-cost task-coverage library for small instances."""
    m = len(programs)
    if m > 16:
        raise ValueError("coverage enumeration intended for small program sets")
    best_cost = None
    best_masks: List[int] = []
    for mask in range(1 << m):
        result = coverage_cost(programs, penalties, mask)
        cost = result["cost"]
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best_masks = [mask]
        elif cost == best_cost:
            best_masks.append(mask)
    best_mask = min(best_masks) if best_masks else 0
    best = coverage_cost(programs, penalties, best_mask)
    return {
        "m": m,
        "best_cost": best_cost,
        "best_mask": best_mask,
        "optimal_masks": sorted(best_masks),
        "optimal_count": len(best_masks),
        "best": best,
    }


def set_cover_exact(universe_size: int, sets: Sequence[Sequence[int]]) -> Dict:
    """Exact minimum-cardinality set cover for small set systems."""
    n = _nonneg_int("universe_size", universe_size)
    m = len(sets)
    if m > 16:
        raise ValueError("set cover enumeration intended for small families")
    set_masks = []
    for s in sets:
        mask = 0
        for task in s:
            task = int(task)
            if task < 0 or task >= n:
                raise ValueError("set contains out-of-range element")
            mask |= 1 << task
        set_masks.append(mask)
    full = (1 << n) - 1
    best_size = None
    best_masks: List[int] = []
    for mask in range(1 << m):
        covered = 0
        size = 0
        for i in range(m):
            if (mask >> i) & 1:
                covered |= set_masks[i]
                size += 1
        if covered != full:
            continue
        if best_size is None or size < best_size:
            best_size = size
            best_masks = [mask]
        elif size == best_size:
            best_masks.append(mask)
    if best_size is None:
        return {"coverable": False, "min_size": None, "optimal_masks": []}
    best_mask = min(best_masks)
    return {
        "coverable": True,
        "min_size": best_size,
        "optimal_masks": sorted(best_masks),
        "best_mask": best_mask,
    }


def set_cover_to_coverage(
    universe_size: int,
    sets: Sequence[Sequence[int]],
    penalty: Optional[int] = None,
) -> Dict:
    """Map Set Cover decision to the task-coverage library extension.

    Each input set becomes a compiled program of storage 1 covering its
    elements; each uncovered element pays penalty ``m + 1`` (where m is the
    number of sets).  Then ``min coverage cost <= k`` iff a Set Cover of size
    at most ``k`` exists, for every ``k <= m``.
    """
    n = _nonneg_int("universe_size", universe_size)
    m = len(sets)
    pen = m + 1 if penalty is None else _nonneg_int("penalty", penalty)
    programs = [
        {
            "id": f"S{i}",
            "covers": tuple(sorted(set(int(x) for x in s))),
            "storage_bits": 1,
        }
        for i, s in enumerate(sets)
    ]
    penalties = [pen] * n
    return {"programs": programs, "penalties": penalties, "set_count": m}


def coverage_reduction_check(
    universe_size: int, sets: Sequence[Sequence[int]]
) -> Dict:
    """Verify Set Cover -> coverage-library decision equivalence for all k."""
    source = set_cover_exact(universe_size, sets)
    mapped = set_cover_to_coverage(universe_size, sets)
    solved = coverage_enumerate_exact(mapped["programs"], mapped["penalties"])
    m = mapped["set_count"]
    decision_mismatches = 0
    for k in range(m + 1):
        src_yes = source["coverable"] and source["min_size"] <= k
        lib_yes = solved["best_cost"] <= k
        if src_yes != lib_yes:
            decision_mismatches += 1
    return {
        "source": source,
        "coverage_best_cost": solved["best_cost"],
        "coverage_best_mask": solved["best_mask"],
        "coverage_optimal_count": solved["optimal_count"],
        "coverable": source["coverable"],
        "min_size": source["min_size"],
        "decision_mismatches": decision_mismatches,
        "exact_cost_relation_holds": (
            (not source["coverable"])
            or solved["best_cost"] == source["min_size"]
        ),
    }


def max_coverage_exact(
    programs: Sequence[Dict], universe_size: int, k: int
) -> Dict:
    """Exact maximum coverage with at most k selected programs."""
    m = len(programs)
    n = _nonneg_int("universe_size", universe_size)
    kk = min(max(0, int(k)), m)
    universe = 0
    masks = []
    for p in programs:
        mask = 0
        for task in p["covers"]:
            task = int(task)
            if 0 <= task < n:
                mask |= 1 << task
        masks.append(mask)
        universe |= mask
    best_covered = 0
    best_masks: List[int] = []
    for sel in range(1 << m):
        if sel.bit_count() > kk:
            continue
        covered = 0
        for i in range(m):
            if (sel >> i) & 1:
                covered |= masks[i]
        count = covered.bit_count()
        if count > best_covered:
            best_covered = count
            best_masks = [sel]
        elif count == best_covered:
            best_masks.append(sel)
    best_mask = min(best_masks) if best_masks else 0
    return {
        "best_covered": best_covered,
        "best_mask": best_mask,
        "optimal_masks": sorted(best_masks),
        "k": kk,
    }


def max_coverage_greedy(
    programs: Sequence[Dict], universe_size: int, k: int
) -> Dict:
    """Standard greedy maximum coverage for cardinality constraint k."""
    m = len(programs)
    n = _nonneg_int("universe_size", universe_size)
    kk = min(max(0, int(k)), m)
    masks = []
    for p in programs:
        mask = 0
        for task in p["covers"]:
            task = int(task)
            if 0 <= task < n:
                mask |= 1 << task
        masks.append(mask)
    covered = 0
    selected: List[int] = []
    for _ in range(kk):
        best_i = None
        best_gain = 0
        for i in range(m):
            if i in selected:
                continue
            gain = (masks[i] & ~covered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best_i = i
        if best_i is None:
            break
        selected.append(best_i)
        covered |= masks[best_i]
    return {
        "covered": covered.bit_count(),
        "selected_indices": sorted(selected),
        "k": kk,
    }


# ---------------------------------------------------------------------------
# Multi-host placement: decomposition and relaxation bound
# ---------------------------------------------------------------------------


def placement_relaxed_lower_bound(
    types: Sequence[Dict],
    host_counts: Sequence[Sequence[int]],
    h: int,
    weight: Dict[str, int],
) -> int:
    """Valid lower bound on multi-host placement scalar cost.

    For each (host, type) pair take the cheaper of the table fallback and the
    per-host compiled-program copy, ignoring global compile gates and all
    host capacity constraints.  State bits are always paid and are included.
    """
    lam = int(weight["compile_gates"])
    mu = int(weight["runtime_ops"])
    h = int(h)
    if h <= 0:
        raise ValueError("horizon must be positive")
    total = 0
    for hi, counts in enumerate(host_counts):
        if len(counts) != len(types):
            raise ValueError("host counts must align with types")
        for i, n in enumerate(counts):
            n = _nonneg_int("multiplicity", int(n))
            typ = types[i]
            w = int(typ["state_bits"])
            t = int(typ["table_storage_bits"])
            b = int(typ["table_compile_gates"])
            p = int(typ["program_storage_bits"])
            g = int(typ["program_runtime_gate_evals_per_step"])
            state = n * w
            table_pair = n * (t + lam * b + mu * h)
            program_pair = p + mu * n * h * g
            total += state + min(table_pair, program_pair)
    return total


def placement_h1_matches_static(
    types: Sequence[Dict],
    multiplicities: Sequence[int],
    capability_bits: int,
    h: int,
    weight: Dict[str, int],
) -> Dict:
    """Check H=1 placement equals the static subset problem exactly."""
    capacity = _nonneg_int("capability_bits", capability_bits)
    placement = lib.placement_analyze(
        types,
        [list(int(n) for n in multiplicities)],
        [capacity],
        h,
        weight,
    )
    static = lib.enumerate_subsets(
        types, multiplicities, h, weight, capacity
    )
    placement_scalar = placement["best"]["scalar_cost"]
    static_scalar = static["best_scalar_cost"]
    return {
        "placement_scalar": placement_scalar,
        "static_scalar": static_scalar,
        "match": placement_scalar == static_scalar,
        "placement_masks": placement["best"]["host_masks"],
        "static_compiled_indices": static["best"]["compiled_indices"],
        "lower_bound": placement_relaxed_lower_bound(
            types, [list(int(n) for n in multiplicities)], h, weight
        ),
        "lower_bound_valid": placement_scalar
        >= placement_relaxed_lower_bound(
            types, [list(int(n) for n in multiplicities)], h, weight
        ),
    }


# ---------------------------------------------------------------------------
# Small-instance benchmark panels (shared by run_benchmark and tests)
# ---------------------------------------------------------------------------


def static_knapsack_panel() -> Dict:
    """Exhaustive m=3 knapsack family: weights, values in {1,2,3}, cap 0..sum."""
    total = 0
    reduction_mismatches = 0
    dp_mismatches = 0
    greedy_lp_violations = 0
    greedy_plus_single_violations = 0
    min_greedy_opt_ratio: Optional[Fraction] = None
    max_lp_opt_ratio: Optional[Fraction] = None
    greedy_suboptimal_count = 0
    worst_greedy = None
    worst_lp = None
    for ws in product((1, 2, 3), repeat=3):
        for vs in product((1, 2, 3), repeat=3):
            max_cap = sum(ws)
            for cap in range(max_cap + 1):
                total += 1
                exact = knapsack_exact(ws, vs, cap)
                check = static_reduction_check(ws, vs, cap)
                if not check["match"]:
                    reduction_mismatches += 1
                if not check["dp_matches_exhaustive"]:
                    dp_mismatches += 1
                greedy = knapsack_greedy_density(ws, vs, cap)
                greedy_plus = knapsack_greedy_plus_single(ws, vs, cap)
                lp = knapsack_lp_bound(ws, vs, cap)
                opt = exact["best_value"]
                if opt > 0:
                    g_ratio = Fraction(greedy["value"], opt)
                    if min_greedy_opt_ratio is None or g_ratio < min_greedy_opt_ratio:
                        min_greedy_opt_ratio = g_ratio
                        worst_greedy = {
                            "weights": list(ws),
                            "values": list(vs),
                            "capacity": cap,
                            "greedy_value": greedy["value"],
                            "exact_value": opt,
                            "ratio": str(g_ratio),
                        }
                    lp_ratio = lp / opt
                    if max_lp_opt_ratio is None or lp_ratio > max_lp_opt_ratio:
                        max_lp_opt_ratio = lp_ratio
                        worst_lp = {
                            "weights": list(ws),
                            "values": list(vs),
                            "capacity": cap,
                            "lp_bound": str(lp),
                            "exact_value": opt,
                            "ratio": str(lp_ratio),
                        }
                    if 2 * greedy_plus["value"] < opt:
                        greedy_plus_single_violations += 1
                    if greedy["value"] < opt:
                        greedy_suboptimal_count += 1
                    if lp < opt:
                        greedy_lp_violations += 1
    return {
        "instances": total,
        "reduction_mismatches": reduction_mismatches,
        "dp_mismatches": dp_mismatches,
        "lp_lower_than_opt_violations": greedy_lp_violations,
        "greedy_plus_single_1_2_violations": greedy_plus_single_violations,
        "greedy_suboptimal_count": greedy_suboptimal_count,
        "min_greedy_opt_ratio": None if min_greedy_opt_ratio is None else str(min_greedy_opt_ratio),
        "max_lp_opt_ratio": None if max_lp_opt_ratio is None else str(max_lp_opt_ratio),
        "worst_greedy_example": worst_greedy,
        "worst_lp_example": worst_lp,
    }


def cache_interval_panel() -> Dict:
    """Exhaustive interval-vs-DP check on short sequences over 3 abstract types.

    Also records two exact small-instance bounds: one compile per distinct
    requested type is a lower bound, and the all-miss baseline is an upper
    bound; the panel counts how often the exact optimum lies strictly between
    them.
    """
    types = [
        abstract_type("A", program_storage_bits=1, table_storage_bits=0, program_compile_gates=2),
        abstract_type("B", program_storage_bits=2, table_storage_bits=0, program_compile_gates=3),
        abstract_type("C", program_storage_bits=3, table_storage_bits=0, program_compile_gates=1),
    ]
    capacities = [0, 1, 2, 3, 4, 5, 6]
    costs = [int(t["program_compile_gates"]) for t in types]
    total = 0
    mismatches = 0
    lower_bound_violations = 0
    upper_bound_violations = 0
    strictly_between_count = 0
    max_opt_over_lower_bound: Optional[Fraction] = None
    worst_lower_bound_example = None
    for length in range(2, 6):
        for seq in product(range(3), repeat=length):
            distinct_cost = sum(costs[i] for i in set(seq))
            baseline = sum(costs[i] for i in seq)
            for cap in capacities:
                total += 1
                dp = lib.cache_dp(seq, types, cap)
                intervals = enumerate_cache_intervals(seq, types, cap)
                if dp["compile_gates"] != intervals["optimal_compile_gates"]:
                    mismatches += 1
                opt = dp["compile_gates"]
                if opt < distinct_cost:
                    lower_bound_violations += 1
                if opt > baseline:
                    upper_bound_violations += 1
                if distinct_cost < opt < baseline:
                    strictly_between_count += 1
                ratio = Fraction(opt, distinct_cost)
                if max_opt_over_lower_bound is None or ratio > max_opt_over_lower_bound:
                    max_opt_over_lower_bound = ratio
                    worst_lower_bound_example = {
                        "sequence": list(seq),
                        "capacity": cap,
                        "distinct_cost_lower_bound": distinct_cost,
                        "no_cache_baseline": baseline,
                        "exact_compile_gates": opt,
                        "ratio": str(ratio),
                    }
    return {
        "types_metrics": [
            {"size": t["program_storage_bits"], "cost": t["program_compile_gates"]}
            for t in types
        ],
        "capacities_checked": capacities,
        "sequence_lengths": [2, 3, 4, 5],
        "checks": total,
        "mismatches": mismatches,
        "lower_bound_one_compile_per_distinct_type_violations": lower_bound_violations,
        "upper_bound_no_cache_baseline_violations": upper_bound_violations,
        "strictly_between_lower_and_upper_count": strictly_between_count,
        "max_opt_over_one_compile_lower_bound": (
            None if max_opt_over_lower_bound is None else str(max_opt_over_lower_bound)
        ),
        "worst_lower_bound_example": worst_lower_bound_example,
        "bypass_vs_mandatory_witness": cache_bypass_vs_mandatory_witness(),
    }


def cache_knapsack_panel() -> Dict:
    """Exhaustive reduction check for m=2,3 weights/values in {1,2,3}."""
    total = 0
    mismatches = 0
    interval_mismatches = 0
    for m in (2, 3):
        for ws in product((1, 2, 3), repeat=m):
            for vs in product((1, 2, 3), repeat=m):
                for cap in range(sum(ws) + 1):
                    total += 1
                    check = cache_reduction_check(ws, vs, cap)
                    if not check["match"]:
                        mismatches += 1
                    if not check["interval_matches_dp"]:
                        interval_mismatches += 1
    return {
        "instances": total,
        "reduction_mismatches": mismatches,
        "interval_dp_mismatches": interval_mismatches,
    }


def coverage_panel() -> Dict:
    """Exhaustive Set Cover -> coverage-library check on universe 3 families.

    All families of 1..4 distinct nonempty subsets of a 3-element universe:
    C(7,1)+C(7,2)+C(7,3)+C(7,4) = 98 families.  Also checks cardinality
    max-coverage greedy on every family for every k.
    """
    from itertools import combinations

    nonempty = [tuple(sorted(s)) for r in (1, 2, 3) for s in combinations(range(3), r)]
    families = []
    for size in range(1, 5):
        for combo in combinations(nonempty, size):
            families.append(combo)
    total = 0
    decision_mismatches = 0
    exact_relation_mismatches = 0
    greedy_checks = 0
    greedy_ratio_min: Optional[Fraction] = None
    for sets in families:
        total += 1
        check = coverage_reduction_check(3, sets)
        decision_mismatches += check["decision_mismatches"]
        if not check["exact_cost_relation_holds"]:
            exact_relation_mismatches += 1
        mapped = set_cover_to_coverage(3, sets)
        m = len(sets)
        for k in range(m + 1):
            exact_cov = max_coverage_exact(mapped["programs"], 3, k)
            greedy_cov = max_coverage_greedy(mapped["programs"], 3, k)
            greedy_checks += 1
            if exact_cov["best_covered"] > 0:
                ratio = Fraction(greedy_cov["covered"], exact_cov["best_covered"])
                if greedy_ratio_min is None or ratio < greedy_ratio_min:
                    greedy_ratio_min = ratio
    return {
        "families_checked": total,
        "decision_mismatches": decision_mismatches,
        "exact_cost_relation_mismatches": exact_relation_mismatches,
        "greedy_max_coverage_checks": greedy_checks,
        "greedy_ratio_min": None if greedy_ratio_min is None else str(greedy_ratio_min),
        "greedy_ratio_min_approx": None
        if greedy_ratio_min is None
        else repr(float(greedy_ratio_min)),
        "greedy_1_minus_1_over_e_approx": repr(float(1 - 1 / e)),
    }


def placement_panel() -> Dict:
    """Deterministic small H=2 placement panel with exact solver and bounds."""
    import random

    rng = random.Random(20260607)
    types = ca_catalog()[:3]  # W2_A, W2_B, W3_A
    h = 2
    presets = [
        ("balanced", lib.weights(1, 1)),
        ("runtime_moderate", lib.weights(1, 20)),
        ("runtime_high", lib.weights(1, 80)),
    ]
    capacities = [(16, 16), (16, 24), (24, 24), (24, 40), (40, 40)]
    cases = []
    total = 0
    lb_violations = 0
    beats_all_local = 0
    beats_host_independent = 0
    max_exact_lb_ratio: Optional[Fraction] = None
    worst_lb_case = None
    for case_index in range(24):
        counts = [[rng.randint(0, 3) for _ in range(len(types))] for _ in range(2)]
        caps = list(capacities[case_index % len(capacities)])
        preset_name, weight = presets[case_index % len(presets)]
        exact = lib.placement_analyze(types, counts, caps, h, weight)
        lb = placement_relaxed_lower_bound(types, counts, h, weight)
        exact_scalar = exact["best"]["scalar_cost"]
        total += 1
        if exact_scalar < lb:
            lb_violations += 1
        if exact_scalar < exact["all_local_tables"]["scalar_cost"]:
            beats_all_local += 1
        if exact_scalar < exact["host_independent_optimum"]["scalar_cost"]:
            beats_host_independent += 1
        ratio = Fraction(exact_scalar, lb) if lb > 0 else Fraction(1, 1)
        if max_exact_lb_ratio is None or ratio > max_exact_lb_ratio:
            max_exact_lb_ratio = ratio
            worst_lb_case = {
                "case_index": case_index,
                "host_counts": counts,
                "host_caps": caps,
                "preset": preset_name,
                "exact_scalar": exact_scalar,
                "lower_bound": lb,
                "ratio": str(ratio),
            }
        cases.append({
            "case_index": case_index,
            "host_counts": counts,
            "host_caps": caps,
            "preset": preset_name,
            "exact_scalar": exact_scalar,
            "all_local_scalar": exact["all_local_tables"]["scalar_cost"],
            "full_replicated_scalar": exact["full_replicated"]["scalar_cost"],
            "full_replicated_feasible": exact["full_replicated"]["feasible"],
            "host_independent_scalar": exact["host_independent_optimum"]["scalar_cost"],
            "relaxed_lower_bound": lb,
            "optimal_host_masks": exact["optimal_host_masks"],
        })
    return {
        "cases": total,
        "types": [t["id"] for t in types],
        "lower_bound_violations": lb_violations,
        "beats_all_local_count": beats_all_local,
        "beats_host_independent_count": beats_host_independent,
        "max_exact_over_lower_bound": None if max_exact_lb_ratio is None else str(max_exact_lb_ratio),
        "worst_lower_bound_case": worst_lb_case,
        "sample_cases": cases[:6],
    }


def placement_h1_panel() -> Dict:
    """Check H=1 placement equals static subset optimum on small CA cases."""
    types = ca_catalog()[:3]
    h = 2
    weight = lib.weights(1, 20)
    total = 0
    mismatches = 0
    lb_violations = 0
    for counts in product(range(0, 4), repeat=3):
        if sum(counts) == 0:
            continue
        for cap in (0, 16, 24, 48, 96):
            total += 1
            check = placement_h1_matches_static(
                types, list(counts), cap, h, weight
            )
            if not check["match"]:
                mismatches += 1
            if not check["lower_bound_valid"]:
                lb_violations += 1
    return {
        "cases": total,
        "mismatches": mismatches,
        "lower_bound_violations": lb_violations,
        "types": [t["id"] for t in types],
    }
