"""Exact program-library and caching economics for heterogeneous CA regions.

Model summary
-------------
A region type is a width-``w`` open block with local elementary rules
``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1``.  Its one-step transition is the
exact Round-3/4 convention ``x' = block_step(rules, w, x, b)`` with
``b = 2*L + R`` in ``{0,1,2,3}``.  Two exact realizations of the transition
function are priced:

* ``table`` (per-instance direct table): next state for every pair
  ``(x, b)`` in ``{0,1}^w x {0,1}^2``.  Storage is ``4*2^w*w`` bits, compile
  work is ``4*2^w*w`` cell-rule output evaluations (one per stored
  next-state bit), runtime is one table lookup per block step.
* ``program`` (compiled local-rule program): the ``w`` 8-bit local truth
  tables.  Storage is ``8*w`` bits, compile work is ``8*w`` truth-table
  output bits, runtime is ``w`` cell-rule gate evaluations per block step.

Both realizations keep the same ``w``-bit block state per instance.  State
bits are counted once per instance in every design and cancel in design
differences.  A shared compiled-program library stores one program per
compiled type and serves every instance of that type (a *library hit*); an
instance of a type that is not compiled stores its own table (a *table
fallback*).  Storage, compile gates, runtime lookups and runtime gate
evaluations are always reported separately.  Scalarised totals are explicit
integer-weight sums

    scalar = total_storage_bits
             + lambda_compile * compile_gates
             + mu_runtime * runtime_operations

where ``runtime_operations`` is the declared unit sum of table lookups and
program cell-rule gate evaluations; weights are explicit parameters and
units are never mixed silently.  Dynamic caching adds an explicit cache
storage capacity and counts hits/misses/evictions.  No asymptotic claim is
made from these finite exact enumerations.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_use import core as ca

# Exact local-rule LUT program and direct-table conventions.
TRUTH_TABLE_BITS_PER_CELL = 8
BOUNDARY_PAIRS = 4

# Declared scalarisation presets: (compile weight lambda, runtime weight mu).
WEIGHT_PRESETS: Dict[str, Tuple[int, int]] = {
    "storage_only": (0, 0),
    "storage_compile": (1, 0),
    "storage_runtime": (0, 1),
    "balanced": (1, 1),
    "compile_heavy": (4, 1),
    "runtime_heavy": (1, 4),
    "runtime_moderate": (1, 20),
    "runtime_high": (1, 80),
}


def weights(lambda_compile: int, mu_runtime: int) -> Dict[str, int]:
    """Explicit scalarisation weights for compile gates and runtime units."""
    if lambda_compile < 0 or mu_runtime < 0:
        raise ValueError("weights must be nonnegative integers")
    return {
        "compile_gates": int(lambda_compile),
        "runtime_ops": int(mu_runtime),
    }


# ---------------------------------------------------------------------------
# Region type metrics and exact verification
# ---------------------------------------------------------------------------


def make_type(type_id: str, w: int, rules: Sequence[int]) -> Dict:
    """Exact table/program metrics for a width-w block type."""
    w = int(w)
    if w < 1:
        raise ValueError("block width must be positive")
    rules_t = ca.normalize_rules(rules, w)
    table_entries = BOUNDARY_PAIRS * (1 << w)
    table_bits = table_entries * w
    return {
        "id": str(type_id),
        "w": w,
        "rules": list(rules_t),
        "state_bits": w,
        "table_entries": table_entries,
        "table_storage_bits": table_bits,
        "table_compile_gates": table_bits,
        "table_runtime_lookups_per_step": 1,
        "program_storage_bits": TRUTH_TABLE_BITS_PER_CELL * w,
        "program_compile_gates": TRUTH_TABLE_BITS_PER_CELL * w,
        "program_runtime_gate_evals_per_step": w,
    }


def build_block_table(w: int, rules: Sequence[int]) -> Dict[Tuple[int, int], int]:
    """Direct transition table {(x, b): x'} built by exact block_step."""
    rules_t = ca.normalize_rules(rules, w)
    return {
        (x, b): ca.block_step(rules_t, w, x, b)
        for x in range(1 << w)
        for b in range(BOUNDARY_PAIRS)
    }


def run_compiled_program(w: int, rules: Sequence[int], x: int, b: int) -> int:
    """Evaluate the compiled local-rule LUT program on (x, b)."""
    rules_t = ca.normalize_rules(rules, w)
    L = (b >> 1) & 1
    R = b & 1
    out = 0
    for i in range(w):
        left = L if i == 0 else (x >> (i - 1)) & 1
        centre = (x >> i) & 1
        right = R if i == w - 1 else (x >> (i + 1)) & 1
        table = rules_t[i]
        out |= ((table >> (4 * left + 2 * centre + right)) & 1) << i
    return out


def verify_compiled_program(w: int, rules: Sequence[int]) -> Dict:
    """Check the compiled LUT program equals block_step on every (x, b)."""
    rules_t = ca.normalize_rules(rules, w)
    table = build_block_table(w, rules_t)
    entries = 0
    mismatches = 0
    for (x, b) in sorted(table):
        entries += 1
        if run_compiled_program(w, rules_t, x, b) != table[(x, b)]:
            mismatches += 1
    return {"entries_checked": entries, "mismatches": mismatches, "ok": mismatches == 0}


# ---------------------------------------------------------------------------
# Static library cost vectors
# ---------------------------------------------------------------------------


def design_cost(
    types: Sequence[Dict],
    multiplicities: Sequence[int],
    compiled_indices: Iterable[int],
    h: int,
    weight: Dict[str, int],
    capacity: Optional[int] = None,
) -> Dict:
    """Exact cost vector for a static shared-library design.

    ``compiled_indices`` is the set of type indices whose compiled program is
    resident in the shared library.  Every other type uses per-instance
    direct tables.  ``capacity`` (if given) bounds the shared program
    storage in bits; the returned ``feasible`` flag records compliance.
    """
    if len(types) != len(multiplicities):
        raise ValueError("types and multiplicities must have equal length")
    compiled = set(int(i) for i in compiled_indices)
    if any(i < 0 or i >= len(types) for i in compiled):
        raise ValueError("compiled index out of range")
    h = int(h)
    if h < 0:
        raise ValueError("horizon must be nonnegative")
    if h == 0:
        raise ValueError("horizon must be positive for runtime accounting")
    lam = int(weight["compile_gates"])
    mu = int(weight["runtime_ops"])

    state_bits = 0
    program_storage_bits = 0
    table_storage_bits = 0
    compile_gates = 0
    runtime_table_lookups = 0
    runtime_program_gate_evals = 0
    library_hits = 0
    table_fallbacks = 0
    per_type = []
    for i, (typ, n) in enumerate(zip(types, multiplicities)):
        n = int(n)
        if n < 0:
            raise ValueError("multiplicities must be nonnegative")
        t = int(typ["table_storage_bits"])
        b = int(typ["table_compile_gates"])
        p = int(typ["program_storage_bits"])
        q = int(typ["program_compile_gates"])
        g = int(typ["program_runtime_gate_evals_per_step"])
        w = int(typ["state_bits"])
        state_bits += n * w
        if i in compiled:
            program_storage_bits += p
            compile_gates += q
            runtime_program_gate_evals += n * h * g
            library_hits += n
            row = {
                "type_index": i,
                "type_id": typ["id"],
                "multiplicity": n,
                "compiled": True,
                "program_storage_bits": p,
                "table_storage_bits": 0,
                "compile_gates": q,
                "runtime_program_gate_evals": n * h * g,
                "runtime_table_lookups": 0,
                "library_hits": n,
                "table_fallbacks": 0,
            }
        else:
            table_storage_bits += n * t
            compile_gates += n * b
            runtime_table_lookups += n * h
            table_fallbacks += n
            row = {
                "type_index": i,
                "type_id": typ["id"],
                "multiplicity": n,
                "compiled": False,
                "program_storage_bits": 0,
                "table_storage_bits": n * t,
                "compile_gates": n * b,
                "runtime_program_gate_evals": 0,
                "runtime_table_lookups": n * h,
                "library_hits": 0,
                "table_fallbacks": n,
            }
        per_type.append(row)

    total_storage_bits = state_bits + program_storage_bits + table_storage_bits
    runtime_ops_total = runtime_table_lookups + runtime_program_gate_evals
    scalar_cost = (
        total_storage_bits
        + lam * compile_gates
        + mu * runtime_ops_total
    )
    feasible = capacity is None or program_storage_bits <= int(capacity)
    return {
        "compiled_indices": sorted(compiled),
        "multiplicities": [int(n) for n in multiplicities],
        "h": h,
        "weights": {"compile_gates": lam, "runtime_ops": mu},
        "capacity_bits": None if capacity is None else int(capacity),
        "feasible": bool(feasible),
        "state_bits": state_bits,
        "program_storage_bits": program_storage_bits,
        "table_storage_bits": table_storage_bits,
        "total_storage_bits": total_storage_bits,
        "compile_gates": compile_gates,
        "runtime_table_lookups": runtime_table_lookups,
        "runtime_program_gate_evals": runtime_program_gate_evals,
        "runtime_ops_total": runtime_ops_total,
        "library_hits": library_hits,
        "table_fallbacks": table_fallbacks,
        "scalar_cost": scalar_cost,
        "per_type": per_type,
    }


def delta_components(types: Sequence[Dict], multiplicities: Sequence[int],
                     h: int, weight: Dict[str, int]) -> List[Dict]:
    """Per-type shared-program minus per-instance-table cost differences.

    The scalar difference includes only terms that change between the two
    realizations (state bits cancel); ``scalar_delta < 0`` means compiling
    that type's shared program is cheaper than its per-instance tables.
    """
    lam = int(weight["compile_gates"])
    mu = int(weight["runtime_ops"])
    out = []
    for i, (typ, n) in enumerate(zip(types, multiplicities)):
        n = int(n)
        t = int(typ["table_storage_bits"])
        b = int(typ["table_compile_gates"])
        p = int(typ["program_storage_bits"])
        q = int(typ["program_compile_gates"])
        g = int(typ["program_runtime_gate_evals_per_step"])
        d_storage = p - n * t
        d_compile = q - n * b
        d_runtime_ops = n * h * (g - 1)
        d_scalar = d_storage + lam * d_compile + mu * d_runtime_ops
        out.append({
            "type_index": i,
            "type_id": typ["id"],
            "multiplicity": n,
            "delta_storage_bits": d_storage,
            "delta_compile_gates": d_compile,
            "delta_runtime_ops": d_runtime_ops,
            "delta_scalar_cost": d_scalar,
        })
    return out


def single_type_threshold(typ: Dict, h: int, weight: Dict[str, int]) -> Dict:
    """Exact crossover thresholds for homogeneous n copies of one type.

    Shared program strictly beats per-instance tables in scalar cost iff

        n * (t + lambda*b - mu*h*(g-1)) > p + lambda*q.

    Storage-only and compile-only thresholds follow by dropping the other
    terms.  State bits cancel.
    """
    lam = int(weight["compile_gates"])
    mu = int(weight["runtime_ops"])
    t = int(typ["table_storage_bits"])
    b = int(typ["table_compile_gates"])
    p = int(typ["program_storage_bits"])
    q = int(typ["program_compile_gates"])
    g = int(typ["program_runtime_gate_evals_per_step"])
    numerator = p + lam * q
    denom = t + lam * b - mu * h * (g - 1)
    storage_min = p // t + 1
    compile_min = q // b + 1
    if denom > 0:
        scalar_min = numerator // denom + 1
        scalar_tie_n = numerator // denom if numerator % denom == 0 else None
    else:
        scalar_min = None
        scalar_tie_n = None
    return {
        "type_id": typ["id"],
        "w": typ["w"],
        "h": h,
        "weights": {"compile_gates": lam, "runtime_ops": mu},
        "num_constant": numerator,
        "denominator_per_copy": denom,
        "storage_only_min_n": storage_min,
        "compile_only_min_n": compile_min,
        "scalar_min_n_strict": scalar_min,
        "scalar_tie_n": scalar_tie_n,
        "runtime_gate_gap_per_step": g - 1,
    }


# ---------------------------------------------------------------------------
# Exact subset-compilation / library placement solvers
# ---------------------------------------------------------------------------


def enumerate_subsets(
    types: Sequence[Dict],
    multiplicities: Sequence[int],
    h: int,
    weight: Dict[str, int],
    capacity: Optional[int] = None,
) -> Dict:
    """Exhaustively price all 2^m compiled-program subsets."""
    m = len(types)
    rows = []
    feasible_rows = []
    for mask in range(1 << m):
        indices = [i for i in range(m) if (mask >> i) & 1]
        cost = design_cost(types, multiplicities, indices, h, weight, capacity)
        row = {"mask": mask, "compiled_indices": indices, **cost}
        rows.append(row)
        if cost["feasible"]:
            feasible_rows.append(row)
    if not feasible_rows:
        raise ValueError("no feasible subset under capacity")
    best_scalar = min(r["scalar_cost"] for r in feasible_rows)
    optimal = [r for r in feasible_rows if r["scalar_cost"] == best_scalar]
    optimal_masks = sorted(r["mask"] for r in optimal)
    best = min(
        optimal,
        key=lambda r: (
            r["program_storage_bits"],
            len(r["compiled_indices"]),
            r["mask"],
        ),
    )
    return {
        "m": m,
        "capacity_bits": None if capacity is None else int(capacity),
        "rows": rows,
        "feasible_count": len(feasible_rows),
        "best_scalar_cost": best_scalar,
        "optimal_masks": optimal_masks,
        "optimal_subset_count": len(optimal_masks),
        "best": best,
    }


def subset_knapsack_dp(
    types: Sequence[Dict],
    multiplicities: Sequence[int],
    h: int,
    weight: Dict[str, int],
    capacity: int,
) -> Dict:
    """Exact 0/1 knapsack DP for the capacity-constrained subset problem.

    Total scalar cost = table_only scalar + sum_{i in S} delta_i with
    weight sum_{i in S} p_i <= capacity.  Used to cross-check exhaustive
    enumeration and to solve slightly larger small instances.
    """
    capacity = int(capacity)
    if capacity < 0:
        raise ValueError("capacity must be nonnegative")
    deltas = delta_components(types, multiplicities, h, weight)
    base = design_cost(types, multiplicities, [], h, weight, capacity)
    m = len(types)
    inf = None
    dp: List[Optional[int]] = [inf] * (capacity + 1)
    dp[0] = 0
    masks: List[int] = [0] * (capacity + 1)
    for i in range(m):
        p = int(types[i]["program_storage_bits"])
        d = int(deltas[i]["delta_scalar_cost"])
        if p > capacity:
            continue
        for c in range(capacity, p - 1, -1):
            prev = dp[c - p]
            if prev is None:
                continue
            cand = prev + d
            if dp[c] is None or cand < dp[c] or (cand == dp[c] and (masks[c - p] | (1 << i)) < masks[c]):
                dp[c] = cand
                masks[c] = masks[c - p] | (1 << i)
    best_c = None
    best_delta = None
    best_mask = None
    for c in range(capacity + 1):
        if dp[c] is None:
            continue
        key = (dp[c], masks[c])
        if best_delta is None or key < (best_delta, best_mask):
            best_c, best_delta, best_mask = c, dp[c], masks[c]
    indices = [i for i in range(m) if (best_mask >> i) & 1]
    cost = design_cost(types, multiplicities, indices, h, weight, capacity)
    return {
        "capacity_bits": capacity,
        "best_mask": best_mask,
        "compiled_indices": indices,
        "delta_sum": best_delta,
        "capacity_used": best_c,
        "table_only_scalar_cost": base["scalar_cost"],
        "predicted_scalar_cost": base["scalar_cost"] + best_delta,
        "cost": cost,
    }


def analyze_population(
    types: Sequence[Dict],
    multiplicities: Sequence[int],
    h: int,
    weight: Dict[str, int],
    capacity: Optional[int] = None,
    include_rows: bool = False,
) -> Dict:
    """Exact optimal subset plus named baselines and regime flags."""
    m = len(types)
    if m > 12:
        # Exhaustive is fine for the tiny panels used in this lane; for
        # larger libraries require the DP path explicitly.
        if capacity is None:
            raise ValueError("capacity required for m > 12")
    deltas = delta_components(types, multiplicities, h, weight)
    if m <= 12:
        ex = enumerate_subsets(types, multiplicities, h, weight, capacity)
        partial = ex["best"]
        optimal_masks = ex["optimal_masks"]
        optimal_subset_count = ex["optimal_subset_count"]
        rows = ex["rows"] if include_rows else None
        dp_cross = None
        if capacity is not None:
            dp = subset_knapsack_dp(types, multiplicities, h, weight, capacity)
            dp_cross = {
                "matches_exhaustive_scalar": dp["cost"]["scalar_cost"] == partial["scalar_cost"],
                "dp_mask": dp["best_mask"],
            }
    else:
        if capacity is None:
            raise ValueError("capacity required for m > 12")
        dp = subset_knapsack_dp(types, multiplicities, h, weight, capacity)
        partial = dp["cost"]
        optimal_masks = [dp["best_mask"]]
        optimal_subset_count = 1
        rows = None
        dp_cross = {"solver": "knapsack_dp_only"}

    all_indices = list(range(m))
    table_only = design_cost(types, multiplicities, [], h, weight, capacity)
    full_library = design_cost(types, multiplicities, all_indices, h, weight, capacity)
    hom_indices = [i for i, d in enumerate(deltas) if d["delta_scalar_cost"] < 0]
    homogeneous_group = design_cost(types, multiplicities, hom_indices, h, weight, capacity)
    if m > 0:
        dominant_index = max(range(m), key=lambda i: (int(multiplicities[i]), -i))
    else:
        dominant_index = None
    dominant_only = (
        design_cost(types, multiplicities, [dominant_index], h, weight, capacity)
        if dominant_index is not None else table_only
    )
    best_single = None
    for i in range(m):
        if capacity is not None and int(types[i]["program_storage_bits"]) > int(capacity):
            continue
        cost = design_cost(types, multiplicities, [i], h, weight, capacity)
        if best_single is None or (cost["scalar_cost"], cost["program_storage_bits"], i) < (
            best_single["cost"]["scalar_cost"],
            best_single["cost"]["program_storage_bits"],
            best_single["type_index"],
        ):
            best_single = {"type_index": i, "cost": cost}

    p_opt = partial
    beats_table = p_opt["scalar_cost"] < table_only["scalar_cost"]
    beats_full_scalar = p_opt["scalar_cost"] < full_library["scalar_cost"]
    beats_full = (not full_library["feasible"]) or beats_full_scalar
    is_partial = (
        len(p_opt["compiled_indices"]) > 0
        and len(p_opt["compiled_indices"]) < m
    )
    regime = "tie"
    if len(p_opt["compiled_indices"]) == 0:
        regime = "table_only"
    elif len(p_opt["compiled_indices"]) == m:
        regime = "full_library"
    else:
        regime = "partial"
    return {
        "m": m,
        "capacity_bits": None if capacity is None else int(capacity),
        "h": h,
        "weights": {"compile_gates": int(weight["compile_gates"]), "runtime_ops": int(weight["runtime_ops"])},
        "deltas": deltas,
        "table_only": table_only,
        "full_library": full_library,
        "homogeneous_group_sharing": homogeneous_group,
        "dominant_type_sharing": dominant_only,
        "dominant_index": dominant_index,
        "best_single_type_compilation": best_single,
        "partial_library_optimum": p_opt,
        "optimal_masks": optimal_masks,
        "optimal_subset_count": optimal_subset_count,
        "regime": regime,
        "is_partial_optimum": is_partial,
        "partial_beats_table_only": beats_table,
        "partial_beats_full_library_scalar": beats_full_scalar,
        "partial_beats_full_library_including_infeasible": beats_full,
        "full_library_feasible": full_library["feasible"],
        "homogeneous_group_feasible": homogeneous_group["feasible"],
        "partial_beats_homogeneous_group_scalar": p_opt["scalar_cost"] < homogeneous_group["scalar_cost"],
        "partial_equals_homogeneous_group": p_opt["compiled_indices"] == homogeneous_group["compiled_indices"],
        "partial_beats_dominant_scalar": p_opt["scalar_cost"] < dominant_only["scalar_cost"],
        "partial_beats_all_or_none": bool(is_partial and beats_table and beats_full),
        "dp_cross_check": dp_cross,
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Dynamic cache replacement (exact offline DP and policies)
# ---------------------------------------------------------------------------


def _cache_result(
    seq: Sequence[int],
    types: Sequence[Dict],
    capacity: int,
    compile_gates: int,
    misses_by_type: Sequence[int],
    policy: str,
) -> Dict:
    m = len(types)
    misses_list = [int(x) for x in misses_by_type]
    totals = [0] * m
    for i in seq:
        totals[int(i)] += 1
    hits_list = [totals[i] - misses_list[i] for i in range(m)]
    misses = sum(misses_list)
    L = len(seq)
    runtime_gate_evals = sum(
        int(types[int(i)]["program_runtime_gate_evals_per_step"]) for i in seq
    )
    return {
        "policy": policy,
        "sequence": [int(i) for i in seq],
        "capacity_bits": int(capacity),
        "requests": L,
        "hits": L - misses,
        "misses": misses,
        "hit_rate": str(Fraction(L - misses, L)) if L else "0",
        "compile_gates": int(compile_gates),
        "misses_by_type": misses_list,
        "hits_by_type": hits_list,
        "runtime_program_gate_evals": int(runtime_gate_evals),
        "runtime_produced_program_bits": int(compile_gates),
        "evictions": None,
    }


def cache_dp(seq: Sequence[int], types: Sequence[Dict], capacity: int) -> Dict:
    """Exact offline optimal compiled-program cache replacement.

    State is the set of resident type indices (bitmask) with total program
    bits <= capacity.  Each request executes the compiled program; a hit
    costs 0 compile gates, a miss costs the type's compile gates and may
    insert the freshly compiled program (evicting any feasible subset).
    Minimises total compile gates, tie-breaking by fewer misses then
    miss-vector lexicographics.  Runtime program gate evaluations are
    identical across all policies and reported separately.
    """
    seq = [int(i) for i in seq]
    m = len(types)
    capacity = int(capacity)
    if capacity < 0:
        raise ValueError("capacity must be nonnegative")
    p = [int(t["program_storage_bits"]) for t in types]
    q = [int(t["program_compile_gates"]) for t in types]

    def mask_bits(mask: int) -> int:
        return sum(p[i] for i in range(m) if (mask >> i) & 1)

    # value = (compile_gates, misses, misses_vector_tuple)
    zero_vec = tuple(0 for _ in range(m))
    dp: Dict[int, Tuple[int, int, Tuple[int, ...]]] = {0: (0, 0, zero_vec)}
    for req in seq:
        bit = 1 << req
        next_dp: Dict[int, Tuple[int, int, Tuple[int, ...]]] = {}

        def relax(mask: int, val: Tuple[int, int, Tuple[int, ...]]) -> None:
            cur = next_dp.get(mask)
            if cur is None or val < cur:
                next_dp[mask] = val

        for mask, val in dp.items():
            cost, misses, miss_vec = val
            if mask & bit:
                relax(mask, val)
                continue
            new_cost = cost + q[req]
            new_misses = misses + 1
            new_vec = list(miss_vec)
            new_vec[req] += 1
            new_val = (new_cost, new_misses, tuple(new_vec))
            # Option 1: do not retain the program.
            relax(mask, new_val)
            # Option 2: retain it, possibly keeping any feasible subset.
            if p[req] <= capacity:
                room = capacity - p[req]
                sub = mask
                while True:
                    if mask_bits(sub) <= room:
                        relax(sub | bit, new_val)
                    if sub == 0:
                        break
                    sub = (sub - 1) & mask
        dp = next_dp
    best_val = min(dp.values())
    return _cache_result(
        seq, types, capacity, best_val[0], best_val[2], "offline_dp_optimal"
    )


def _simulate_cache_policy(
    seq: Sequence[int], types: Sequence[Dict], capacity: int, policy: str
) -> Dict:
    seq = [int(i) for i in seq]
    m = len(types)
    capacity = int(capacity)
    p = [int(t["program_storage_bits"]) for t in types]
    q = [int(t["program_compile_gates"]) for t in types]
    cache: List[int] = []
    bits = 0
    misses_by_type = [0] * m
    compile_gates = 0
    evictions = 0
    if policy not in ("fifo", "lru", "belady"):
        raise ValueError(policy)

    # Last-use / insertion metadata.
    order: List[int] = []  # for fifo/lru: oldest first
    for idx, req in enumerate(seq):
        bit = 1 << req
        if req in cache:
            if policy == "lru":
                order.remove(req)
                order.append(req)
            continue
        # Miss: compile and attempt insertion.
        misses_by_type[req] += 1
        compile_gates += q[req]
        if p[req] > capacity:
            continue
        while cache and bits + p[req] > capacity:
            if policy == "fifo":
                victim = order[0]
            elif policy == "lru":
                victim = order[0]
            else:
                # Farthest next use after idx; no future use treated as +inf.
                def next_use(j: int) -> Tuple[int, int]:
                    nxt = None
                    for t in range(idx + 1, len(seq)):
                        if seq[t] == j:
                            nxt = t
                            break
                    return (10 ** 9 if nxt is None else nxt, j)

                victim = max(cache, key=next_use)
            cache.remove(victim)
            order.remove(victim)
            bits -= p[victim]
            evictions += 1
        # Belady/LRU/FIFO all insert when it fits after evictions.
        cache.append(req)
        order.append(req)
        bits += p[req]
    result = _cache_result(
        seq, types, capacity, compile_gates, misses_by_type, policy
    )
    result["evictions"] = evictions
    return result


def cache_belady(seq: Sequence[int], types: Sequence[Dict], capacity: int) -> Dict:
    return _simulate_cache_policy(seq, types, capacity, "belady")


def cache_lru(seq: Sequence[int], types: Sequence[Dict], capacity: int) -> Dict:
    return _simulate_cache_policy(seq, types, capacity, "lru")


def cache_fifo(seq: Sequence[int], types: Sequence[Dict], capacity: int) -> Dict:
    return _simulate_cache_policy(seq, types, capacity, "fifo")


def cache_no_cache(seq: Sequence[int], types: Sequence[Dict]) -> Dict:
    result = cache_dp(seq, types, 0)
    result["policy"] = "no_cache"
    return result


def cache_full(seq: Sequence[int], types: Sequence[Dict]) -> Dict:
    """Cache every distinct requested type once (no evictions)."""
    seq = [int(i) for i in seq]
    distinct = sorted(set(seq))
    needed = sum(int(types[i]["program_storage_bits"]) for i in distinct)
    misses_by_type = [0] * len(types)
    compile_gates = 0
    seen = set()
    for req in seq:
        if req not in seen:
            seen.add(req)
            misses_by_type[req] += 1
            compile_gates += int(types[req]["program_compile_gates"])
    result = _cache_result(
        seq, types, needed, compile_gates, misses_by_type, "full_cache"
    )
    result["evictions"] = 0
    return result


def cache_capacity_frontier(
    seq: Sequence[int],
    types: Sequence[Dict],
    compile_weight: int = 1,
) -> Dict:
    """Exact capacity-vs-compile frontier and storage-price optimal intervals.

    Only subset sums of program sizes need be considered: any capacity
    between two subset sums admits exactly the same cache states as the
    lower subset sum while costing more storage.  A capacity row is
    strictly optimal at storage price sigma (bits per compile gate) iff

        sigma*B + lambda*compile_gates

    is uniquely minimised among the frontier rows.
    """
    seq = [int(i) for i in seq]
    present = sorted(set(seq))
    sums = {0}
    for i in present:
        p = int(types[i]["program_storage_bits"])
        sums |= {s + p for s in list(sums)}
    capacities = sorted(sums)
    rows = []
    for cap in capacities:
        dp = cache_dp(seq, types, cap)
        rows.append({
            "capacity_bits": cap,
            "compile_gates": dp["compile_gates"],
            "misses": dp["misses"],
            "hits": dp["hits"],
            "hit_rate": dp["hit_rate"],
        })
    # Lower envelope with exact strict-optimality intervals.
    intervals = []
    for r in rows:
        B, C = r["capacity_bits"], r["compile_gates"]
        lower = None  # sigma must be > lower
        upper = None  # sigma must be < upper
        possible = True
        for o in rows:
            if o is r:
                continue
            Bo, Co = o["capacity_bits"], o["compile_gates"]
            if Bo == B:
                if Co <= C:
                    possible = False
                    break
                continue
            # Need sigma*(B-Bo) + lam*(C-Co) < 0.
            if B > Bo:
                # Need sigma < lam*(Co-C)/(B-Bo); equal or higher compile
                # at smaller capacity dominates this row.
                if Co <= C:
                    possible = False
                    break
                bound = Fraction(compile_weight * (Co - C), B - Bo)
                upper = bound if upper is None or bound < upper else upper
            else:
                # Need sigma > lam*(C-Co)/(Bo-B).  If C <= Co this row has
                # both smaller capacity and no larger compile cost, so it
                # dominates the larger row and no lower bound is imposed.
                if C > Co:
                    bound = Fraction(compile_weight * (C - Co), Bo - B)
                    lower = bound if lower is None or bound > lower else lower
        if possible and (lower is None or upper is None or lower < upper):
            intervals.append({
                "capacity_bits": B,
                "compile_gates": C,
                "sigma_lower": None if lower is None else str(lower),
                "sigma_upper": None if upper is None else str(upper),
            })
        else:
            intervals.append({
                "capacity_bits": B,
                "compile_gates": C,
                "sigma_lower": None,
                "sigma_upper": None,
                "strictly_optimal_never": True,
            })
    return {
        "sequence": seq,
        "compile_weight": int(compile_weight),
        "rows": rows,
        "storage_price_intervals": intervals,
    }


def search_weighted_belady_counterexample(
    types: Sequence[Dict],
    capacities: Sequence[int],
    max_len: int = 9,
    bypass_allowed: bool = True,
) -> Optional[Dict]:
    """Smallest lexicographic sequence where farthest-in-future is suboptimal.

    Compares ``cache_belady`` (farthest-in-future eviction with mandatory
    insertion on miss) against ``cache_dp`` (exact offline, bypass allowed) or
    against the mandatory-insertion DP when ``bypass_allowed`` is false.
    """
    m = len(types)
    if m < 2:
        return None
    for L in range(2, max_len + 1):
        for tup in product(range(m), repeat=L):
            if len(set(tup)) < 2:
                continue
            seq = list(tup)
            for cap in capacities:
                bel = cache_belady(seq, types, cap)
                if bypass_allowed:
                    opt = cache_dp(seq, types, cap)
                else:
                    opt = cache_mandatory_insert_dp(seq, types, cap)
                if bel["compile_gates"] > opt["compile_gates"]:
                    return {
                        "sequence": seq,
                        "capacity_bits": int(cap),
                        "bypass_allowed_in_optimum": bool(bypass_allowed),
                        "belady": bel,
                        "offline_dp": opt,
                        "belady_regret_gates": bel["compile_gates"] - opt["compile_gates"],
                        "belady_extra_misses": bel["misses"] - opt["misses"],
                    }
    return None


def cache_mandatory_insert_dp(
    seq: Sequence[int], types: Sequence[Dict], capacity: int
) -> Dict:
    """Exact offline cache DP with mandatory insertion on every miss.

    Used to isolate the eviction-choice component of a Belady failure: a
    program that fits is always inserted (evicting as needed), never
    bypassed.  Still allows eviction of any feasible subset.
    """
    seq = [int(i) for i in seq]
    m = len(types)
    capacity = int(capacity)
    p = [int(t["program_storage_bits"]) for t in types]
    q = [int(t["program_compile_gates"]) for t in types]

    def mask_bits(mask: int) -> int:
        return sum(p[i] for i in range(m) if (mask >> i) & 1)

    zero_vec = tuple(0 for _ in range(m))
    dp: Dict[int, Tuple[int, int, Tuple[int, ...]]] = {0: (0, 0, zero_vec)}
    for req in seq:
        bit = 1 << req
        next_dp: Dict[int, Tuple[int, int, Tuple[int, ...]]] = {}

        def relax(mask: int, val: Tuple[int, int, Tuple[int, ...]]) -> None:
            cur = next_dp.get(mask)
            if cur is None or val < cur:
                next_dp[mask] = val

        for mask, val in dp.items():
            cost, misses, miss_vec = val
            if mask & bit:
                relax(mask, val)
                continue
            new_cost = cost + q[req]
            new_misses = misses + 1
            new_vec = list(miss_vec)
            new_vec[req] += 1
            new_val = (new_cost, new_misses, tuple(new_vec))
            if p[req] > capacity:
                relax(mask, new_val)
                continue
            room = capacity - p[req]
            sub = mask
            while True:
                if mask_bits(sub) <= room:
                    relax(sub | bit, new_val)
                if sub == 0:
                    break
                sub = (sub - 1) & mask
        dp = next_dp
    best_val = min(dp.values())
    return _cache_result(
        seq, types, capacity, best_val[0], best_val[2], "offline_mandatory_insert_dp"
    )


def weighted_belady_abstract_search(
    sizes: Sequence[int],
    compile_costs: Sequence[int],
    capacities: Sequence[int],
    max_len: int = 8,
    bypass_allowed: bool = True,
) -> Optional[Dict]:
    """Counterexample search for an abstract weighted cache with p_i, q_i.

    Uses the same cache_dp/cache_belady machinery through explicit type
    metric dicts so program sizes and compile costs can be varied
    independently (e.g., different compiler costs at equal size).
    """
    types = []
    for idx, (p, q) in enumerate(zip(sizes, compile_costs)):
        types.append({
            "id": f"A{idx}",
            "w": 0,
            "rules": [],
            "state_bits": 0,
            "table_entries": 0,
            "table_storage_bits": 0,
            "table_compile_gates": 0,
            "table_runtime_lookups_per_step": 0,
            "program_storage_bits": int(p),
            "program_compile_gates": int(q),
            "program_runtime_gate_evals_per_step": 0,
        })
    return search_weighted_belady_counterexample(
        types, capacities, max_len, bypass_allowed=bypass_allowed
    )


# ---------------------------------------------------------------------------
# Multi-host placement of shared compiled programs
# ---------------------------------------------------------------------------


def host_independent_optimum(
    types: Sequence[Dict],
    host_counts: Sequence[Sequence[int]],
    host_caps: Sequence[int],
    h: int,
    weight: Dict[str, int],
) -> Dict:
    """Sum of per-host static subset optima (compile charged per host)."""
    per_host = []
    total_storage = 0
    total_compile = 0
    total_runtime_lookups = 0
    total_runtime_program = 0
    total_state = 0
    total_hits = 0
    total_fallbacks = 0
    masks = []
    for counts, cap in zip(host_counts, host_caps):
        ex = enumerate_subsets(types, counts, h, weight, cap)
        best = ex["best"]
        per_host.append({
            "compiled_indices": best["compiled_indices"],
            "scalar_cost": best["scalar_cost"],
            "cost": best,
        })
        masks.append(best["compiled_indices"])
        total_storage += best["total_storage_bits"]
        total_compile += best["compile_gates"]
        total_runtime_lookups += best["runtime_table_lookups"]
        total_runtime_program += best["runtime_program_gate_evals"]
        total_state += best["state_bits"]
        total_hits += best["library_hits"]
        total_fallbacks += best["table_fallbacks"]
    total_scalar = total_storage + int(weight["compile_gates"]) * total_compile + int(weight["runtime_ops"]) * (total_runtime_lookups + total_runtime_program)
    return {
        "per_host": per_host,
        "masks": masks,
        "state_bits": total_state,
        "program_storage_bits": sum(
            int(types[i]["program_storage_bits"])
            for idx, host_mask in enumerate(masks) for i in host_mask
        ),
        "total_storage_bits": total_storage,
        "compile_gates": total_compile,
        "runtime_table_lookups": total_runtime_lookups,
        "runtime_program_gate_evals": total_runtime_program,
        "scalar_cost": total_scalar,
        "library_hits": total_hits,
        "table_fallbacks": total_fallbacks,
    }


def placement_cost_for_masks(
    types: Sequence[Dict],
    host_counts: Sequence[Sequence[int]],
    masks: Sequence[Sequence[int]],
    h: int,
    weight: Dict[str, int],
    host_caps: Optional[Sequence[int]] = None,
) -> Dict:
    """Cost vector for placing compiled types at each host.

    Program compilation is charged once per type if placed on any host;
    program storage and runtime are per host; uncovered instances use
    per-instance tables.  ``masks`` is a list of compiled-index lists, one
    per host.
    """
    lam = int(weight["compile_gates"])
    mu = int(weight["runtime_ops"])
    H = len(host_counts)
    m = len(types)
    if len(masks) != H:
        raise ValueError("one compiled mask per host required")
    mask_sets = [set(int(i) for i in mask) for mask in masks]
    program_storage_bits = 0
    table_storage_bits = 0
    state_bits = 0
    compile_table = 0
    runtime_table_lookups = 0
    runtime_program = 0
    library_hits = 0
    table_fallbacks = 0
    for hi in range(H):
        if len(host_counts[hi]) != m:
            raise ValueError("host counts must align with types")
        for i in range(m):
            typ = types[i]
            n = int(host_counts[hi][i])
            w = int(typ["state_bits"])
            t = int(typ["table_storage_bits"])
            b = int(typ["table_compile_gates"])
            p = int(typ["program_storage_bits"])
            g = int(typ["program_runtime_gate_evals_per_step"])
            state_bits += n * w
            if i in mask_sets[hi]:
                program_storage_bits += p
                runtime_program += n * h * g
                library_hits += n
            else:
                table_storage_bits += n * t
                compile_table += n * b
                runtime_table_lookups += n * h
                table_fallbacks += n
    compiled_anywhere = sorted(set().union(*mask_sets)) if mask_sets else []
    compile_program = sum(int(types[i]["program_compile_gates"]) for i in compiled_anywhere)
    compile_gates = compile_program + compile_table
    total_storage_bits = state_bits + program_storage_bits + table_storage_bits
    runtime_ops_total = runtime_table_lookups + runtime_program
    scalar = total_storage_bits + lam * compile_gates + mu * runtime_ops_total
    per_host_storage = []
    feasible = True
    for hi in range(H):
        used = sum(int(types[i]["program_storage_bits"]) for i in mask_sets[hi])
        per_host_storage.append(used)
        if host_caps is not None and used > int(host_caps[hi]):
            feasible = False
    return {
        "masks": [sorted(s) for s in mask_sets],
        "compiled_anywhere": compiled_anywhere,
        "host_program_storage_bits": per_host_storage,
        "feasible": feasible,
        "state_bits": state_bits,
        "program_storage_bits": program_storage_bits,
        "table_storage_bits": table_storage_bits,
        "total_storage_bits": total_storage_bits,
        "compile_program_gates": compile_program,
        "compile_table_gates": compile_table,
        "compile_gates": compile_gates,
        "runtime_table_lookups": runtime_table_lookups,
        "runtime_program_gate_evals": runtime_program,
        "runtime_ops_total": runtime_ops_total,
        "library_hits": library_hits,
        "table_fallbacks": table_fallbacks,
        "scalar_cost": scalar,
    }


def placement_analyze(
    types: Sequence[Dict],
    host_counts: Sequence[Sequence[int]],
    host_caps: Sequence[int],
    h: int,
    weight: Dict[str, int],
) -> Dict:
    """Exact exhaustive multi-host placement plus named baselines."""
    H = len(host_counts)
    m = len(types)
    host_options = []
    for hi in range(H):
        opts = []
        for mask in range(1 << m):
            indices = [i for i in range(m) if (mask >> i) & 1]
            used = sum(int(types[i]["program_storage_bits"]) for i in indices)
            if used <= int(host_caps[hi]):
                opts.append(indices)
        host_options.append(opts)

    best = None
    optimal_configs = []
    feasible_count = 0
    for combo in product(*host_options):
        feasible_count += 1
        cfg = placement_cost_for_masks(
            types, host_counts, combo, h, weight, host_caps
        )
        cfg["host_masks"] = [list(c) for c in combo]
        if best is None or cfg["scalar_cost"] < best["scalar_cost"]:
            best = cfg
            optimal_configs = [cfg]
        elif cfg["scalar_cost"] == best["scalar_cost"]:
            optimal_configs.append(cfg)
    if best is None:
        raise ValueError("no feasible placement")

    all_local = placement_cost_for_masks(
        types, host_counts, [[] for _ in range(H)], h, weight, host_caps
    )
    all_full = placement_cost_for_masks(
        types, host_counts, [list(range(m)) for _ in range(H)], h, weight, host_caps
    )
    host_ind = host_independent_optimum(types, host_counts, host_caps, h, weight)
    optimal_masks = sorted(cfg["host_masks"] for cfg in optimal_configs)
    covered_host_type_pairs = sum(len(mask) for mask in best["host_masks"])
    is_partial = 0 < covered_host_type_pairs < H * m
    beats_local = best["scalar_cost"] < all_local["scalar_cost"]
    beats_full = (not all_full["feasible"]) or best["scalar_cost"] < all_full["scalar_cost"]
    return {
        "H": H,
        "m": m,
        "host_caps": [int(c) for c in host_caps],
        "host_counts": [[int(n) for n in row] for row in host_counts],
        "h": h,
        "weights": {"compile_gates": int(weight["compile_gates"]), "runtime_ops": int(weight["runtime_ops"])},
        "feasible_config_count": feasible_count,
        "best": best,
        "optimal_config_count": len(optimal_configs),
        "optimal_host_masks": optimal_masks,
        "all_local_tables": all_local,
        "full_replicated": all_full,
        "host_independent_optimum": host_ind,
        "is_partial_placement": is_partial,
        "partial_beats_all_local": beats_local,
        "partial_beats_full_replicated_including_infeasible": beats_full,
        "partial_beats_host_independent_scalar": best["scalar_cost"] < host_ind["scalar_cost"],
        "partial_beats_all_or_none": bool(is_partial and beats_local and beats_full),
    }
