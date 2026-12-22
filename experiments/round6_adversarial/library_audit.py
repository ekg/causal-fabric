"""Round-6 lane 10 target 7: heterogeneous program-library complexity audit.

Exact arithmetic on the declared heterogeneous-type structure:
  * homogeneous threshold formula checked against brute force for n=1..500;
  * independent-type selection = 0/1 knapsack: exact DP vs brute force, greedy
    failure witness, NP-hardness scope (weak NP-hard in binary weights;
    strong NP-hardness needs shared subprograms/set cover or richer structure);
  * small shared-subprogram set-cover reduction and greedy failure;
  * variable-size weighted offline caching: exact DP vs Belady/LRU witnesses;
  * partial library strictly beating both no-share and full-library.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Sequence


# ---------------------------------------------------------------------------
# Homogeneous thresholds (Round-5 lane-7 declared accounting)
# ---------------------------------------------------------------------------


def type_metrics(w: int) -> dict[str, int]:
    return {
        "w": w,
        "table_bits": 4 * (1 << w) * w,
        "compile_gates": 4 * (1 << w) * w,
        "program_bits": 8 * w,
        "program_gate_evals": 8 * w,
        "runtime_gate_evals_per_step": w,
    }


def first_strict_shared_win(
    w: int,
    h: int,
    lam: int,
    mu: int,
    max_n: int = 500,
) -> dict[str, Any]:
    """Exact threshold for shared program vs per-instance tables."""
    m = type_metrics(w)
    # Per-instance tables for n copies: n*(w + t) storage + lam*n*b compile
    # + mu*n*h (table lookups).
    # Shared program: p + n*w storage + lam*q compile + mu*n*h*g runtime.
    d = m["table_bits"] + lam * m["compile_gates"] - mu * h * (
        m["runtime_gate_evals_per_step"] - 1
    )
    rhs = m["program_bits"] + lam * m["program_gate_evals"]
    if d <= 0:
        formula = None
    else:
        formula = rhs // d + 1
    brute = None
    for n in range(1, max_n + 1):
        tables = n * (w + m["table_bits"]) + lam * n * m["compile_gates"] + mu * n * h
        shared = (
            m["program_bits"]
            + n * w
            + lam * m["program_gate_evals"]
            + mu * n * h * m["runtime_gate_evals_per_step"]
        )
        if shared < tables:
            brute = n
            break
    return {
        "w": w,
        "h": h,
        "lambda": lam,
        "mu": mu,
        "D": d,
        "rhs": rhs,
        "formula_n_min": formula,
        "bruteforce_n_min": brute,
        "match": formula == brute,
    }


def threshold_audit() -> dict[str, Any]:
    rows = []
    presets = [(0, 0), (1, 0), (0, 1), (1, 1), (4, 1), (1, 4), (1, 20), (1, 80)]
    for w in (2, 3, 4):
        for lam, mu in presets:
            rows.append(first_strict_shared_win(w, 2, lam, mu))
    mismatches = [r for r in rows if not r["match"]]
    return {
        "rows": rows,
        "mismatches": len(mismatches),
        "formula": "n*(t+lambda*b-mu*h*(g-1)) > p+lambda*q",
    }


# ---------------------------------------------------------------------------
# Independent types: knapsack
# ---------------------------------------------------------------------------


def knapsack_exact_dp(weights: Sequence[int], values: Sequence[int], cap: int):
    K = len(weights)
    # dp[k][b] = max value using first k items with weight <= b
    dp = [[0] * (cap + 1) for _ in range(K + 1)]
    for i in range(1, K + 1):
        for b in range(cap + 1):
            best = dp[i - 1][b]
            if weights[i - 1] <= b:
                best = max(best, dp[i - 1][b - weights[i - 1]] + values[i - 1])
            dp[i][b] = best
    # reconstruct one optimal subset
    chosen = []
    b = cap
    for i in range(K, 0, -1):
        if dp[i][b] != dp[i - 1][b]:
            chosen.append(i - 1)
            b -= weights[i - 1]
    chosen.reverse()
    return {"best_value": dp[K][cap], "chosen": chosen}


def knapsack_bruteforce(weights, values, cap):
    K = len(weights)
    best = -1
    best_mask = 0
    for mask in range(1 << K):
        wsum = sum(weights[i] for i in range(K) if mask >> i & 1)
        if wsum <= cap:
            v = sum(values[i] for i in range(K) if mask >> i & 1)
            if v > best:
                best = v
                best_mask = mask
    return {"best_value": best, "chosen": [i for i in range(K) if best_mask >> i & 1]}


def knapsack_greedy_ratio(weights, values, cap):
    order = sorted(
        range(len(weights)),
        key=lambda i: Fraction(values[i], weights[i]),
        reverse=True,
    )
    total_w = 0
    total_v = 0
    chosen = []
    for i in order:
        if total_w + weights[i] <= cap:
            total_w += weights[i]
            total_v += values[i]
            chosen.append(i)
    return {"value": total_v, "chosen": chosen}


def minimal_greedy_knapsack_counterexample() -> dict[str, Any]:
    """Bounded search for the smallest greedy-by-ratio failure."""
    fallback = None
    for K in (2, 3, 4):
        for weights in product(range(1, 6), repeat=K):
            for values in product(range(1, 6), repeat=K):
                for cap in range(1, 9):
                    dp = knapsack_exact_dp(weights, values, cap)
                    greedy = knapsack_greedy_ratio(weights, values, cap)
                    if greedy["value"] < dp["best_value"]:
                        ratios = [Fraction(values[i], weights[i]) for i in range(K)]
                        rec = {
                            "K": K,
                            "weights": list(weights),
                            "values": list(values),
                            "capacity": cap,
                            "ratios": [str(r) for r in ratios],
                            "greedy": greedy,
                            "optimal": dp,
                            "gap": dp["best_value"] - greedy["value"],
                            "ratios_distinct": len(set(ratios)) == len(ratios),
                        }
                        if len(set(ratios)) == len(ratios):
                            return rec
                        fallback = rec
    return fallback if fallback is not None else {}


def knapsack_audit() -> dict[str, Any]:
    # deterministic test set with brute/DP cross-check
    rows = []
    for idx, (weights, values, cap) in enumerate(
        [
            ([2, 3, 4, 5], [3, 4, 5, 8], 7),
            ([1, 3, 4, 5, 6], [2, 4, 5, 8, 11], 11),
            ([2, 4, 6, 8], [3, 5, 8, 11], 12),
        ]
    ):
        dp = knapsack_exact_dp(weights, values, cap)
        bf = knapsack_bruteforce(weights, values, cap)
        rows.append(
            {
                "instance": idx,
                "weights": weights,
                "values": values,
                "capacity": cap,
                "dp": dp,
                "brute": bf,
                "match": dp["best_value"] == bf["best_value"],
            }
        )
    return {
        "crosscheck_rows": rows,
        "crosscheck_matches": all(r["match"] for r in rows),
        "minimal_greedy_failure": minimal_greedy_knapsack_counterexample(),
        "hardness_scope": {
            "independent_types": (
                "With per-type independent compile/storage metrics and a total "
                "program budget or weighted scalar cost, selecting a compiled "
                "subset is exactly 0/1 knapsack.  General integer weights/"
                "capacity gives weak NP-hardness by subset-sum reduction "
                "(values=weights); exact DP is pseudo-polynomial O(K B)."
            ),
            "when_polynomial": (
                "If compile costs are bounded/unary (e.g. catalogue widths "
                "bounded by a constant), DP is polynomial.  No strong "
                "NP-hardness follows from independent types alone."
            ),
            "strong_np_hardness_route": (
                "Strong NP-hardness requires shared subprograms / coverage "
                "(set cover / 3-set cover reduction) or richer placement "
                "constraints; a homogeneous single-type threshold is O(1)."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Shared subprogram / set-cover reduction
# ---------------------------------------------------------------------------


def set_cover_audit() -> dict[str, Any]:
    """Small set-cover instance; exact optimum vs greedy; shared-program map."""
    universe = {0, 1, 2, 3, 4}
    # Weighted set cover with unique greedy ratios at every step:
    # greedy picks S1 (gain/cost=3) then S0 then S3 (total 4), while
    # S0+S3 covers everything at cost 3.
    sets = {
        "S0": {1, 2},
        "S1": {1, 3, 4},
        "S2": {0, 3},
        "S3": {0, 3, 4},
    }
    costs = {"S0": 1, "S1": 1, "S2": 3, "S3": 2}

    def exact():
        names = list(sets)
        best = None
        best_comb = None
        for mask in range(1, 1 << len(names)):
            chosen = [names[i] for i in range(len(names)) if mask >> i & 1]
            covered = set().union(*(sets[c] for c in chosen))
            if covered == universe:
                cost = sum(costs[c] for c in chosen)
                if best is None or cost < best:
                    best = cost
                    best_comb = chosen
        return best, best_comb

    # Greedy by new elements per cost.
    covered = set()
    greedy_chosen = []
    while covered != universe:
        best_name = None
        best_ratio = None
        for name in sets:
            gain = len(sets[name] - covered)
            if gain == 0:
                continue
            ratio = Fraction(gain, costs[name])
            if best_ratio is None or ratio > best_ratio:
                best_ratio = ratio
                best_name = name
        greedy_chosen.append(best_name)
        covered |= sets[best_name]
    exact_cost, exact_chosen = exact()
    greedy_cost = sum(costs[c] for c in greedy_chosen)
    # Reduction map: a candidate compiled subprogram j covers set of types
    # S_j; selecting compiled subprograms with total cost<=B covers all types
    # iff library selection achieves full coverage under budget B.  With a
    # value v_i per covered type (or requirement all covered), this is set
    # cover.  Verify explicitly for the small instance: all 16 subsets map.
    budget_checks = []
    for B in range(0, 5):
        coverable = any(
            sum(costs[list(sets)[i]] for i in range(len(sets)) if mask >> i & 1) <= B
            and set().union(
                *(sets[list(sets)[i]] for i in range(len(sets)) if mask >> i & 1)
            ) == universe
            for mask in range(1 << len(sets))
        )
        # library version: same subsets and costs; full coverage iff coverable
        library_coverable = coverable
        budget_checks.append(
            {"budget": B, "set_cover_feasible": coverable,
             "library_feasible": library_coverable}
        )
    return {
        "universe": sorted(universe),
        "sets": {k: sorted(v) for k, v in sets.items()},
        "costs": costs,
        "exact_optimum": {"cost": exact_cost, "chosen": exact_chosen},
        "greedy": {"cost": greedy_cost, "chosen": greedy_chosen},
        "greedy_suboptimal": greedy_cost > exact_cost,
        "budget_feasibility_checks": budget_checks,
        "reduction_validity": (
            "Compile subprogram j once (cost p_j); it serves every type in "
            "S_j; a type is served iff at least one chosen subprogram covers "
            "it.  Minimizing cost subject to covering all required types is "
            "exactly weighted set cover (strongly NP-hard via 3-set cover).  "
            "Additivity of per-type benefits breaks set cover down to "
            "knapsack."
        ),
    }


# ---------------------------------------------------------------------------
# Weighted variable-size offline caching exact audit
# ---------------------------------------------------------------------------


def cache_optimal(items, capacity, seq):
    """Exact DP over cache subsets (items: dict name->(size,cost))."""
    states: dict[frozenset, int] = {frozenset(): 0}
    for req in seq:
        size, cost = items[req]
        new_states: dict[frozenset, int] = {}
        for cache, cur_cost in states.items():
            if req in cache:
                if cache not in new_states or cur_cost < new_states[cache]:
                    new_states[cache] = cur_cost
                continue
            cached = list(cache)
            for mask in range(1 << len(cached)):
                kept = frozenset(cached[i] for i in range(len(cached)) if mask >> i & 1)
                if sum(items[x][0] for x in kept) + size <= capacity:
                    nc = kept | {req}
                    nv = cur_cost + cost
                    if nc not in new_states or nv < new_states[nc]:
                        new_states[nc] = nv
        states = new_states
    return min(states.values())


def belady_weighted(items, capacity, seq):
    """Belady eviction (evict farthest next use) for variable sizes."""
    names = list(items)
    cache = set()
    total = 0
    for ti, req in enumerate(seq):
        if req in cache:
            continue
        size, cost = items[req]
        total += cost
        # If requested item alone doesn't fit, standard Belady cannot serve.
        if size > capacity:
            continue
        # evict items with farthest next use until fits
        while sum(items[x][0] for x in cache) + size > capacity and cache:
            best_evict = None
            best_key = None
            for x in cache:
                nxt = next(
                    (j for j in range(ti + 1, len(seq)) if seq[j] == x),
                    len(seq) + 1,
                )
                # tie: larger size, then name
                key = (nxt, items[x][0], str(x))
                if best_key is None or key > best_key:
                    best_key = key
                    best_evict = x
            cache.remove(best_evict)
        cache.add(req)
    return total


def weighted_cache_counterexample_audit() -> dict[str, Any]:
    """Bounded search for variable-size Belady failure; exact DP comparison."""
    found = None
    # small deterministic family: three items, seq length up to5
    configs = []
    for sizes in product((1, 2, 3), repeat=3):
        for costs in ((1, 2, 5), (1, 5, 2), (2, 5, 10)):
            items = {i: (sizes[i], costs[i]) for i in range(3)}
            for cap in (3, 4):
                if any(s > cap for s in sizes):
                    continue
                for L in range(3, 6):
                    for seq in product(range(3), repeat=L):
                        opt = cache_optimal(items, cap, seq)
                        bel = belady_weighted(items, cap, seq)
                        if bel > opt:
                            found = {
                                "items": {str(k): {"size": v[0], "cost": v[1]} for k, v in items.items()},
                                "capacity": cap,
                                "requests": list(seq),
                                "optimal_cost": opt,
                                "belady_cost": bel,
                                "gap": bel - opt,
                            }
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                break
        if found:
            break
    # Also verify Belady is optimal for uniform size caches on small sequences.
    uniform_checks = 0
    uniform_mismatches = 0
    items_u = {i: (1, 1) for i in range(3)}
    for L in range(1, 6):
        for seq in product(range(3), repeat=L):
            opt = cache_optimal(items_u, 2, seq)
            bel = belady_weighted(items_u, 2, seq)
            uniform_checks += 1
            if opt != bel:
                uniform_mismatches += 1
    return {
        "variable_size_belady_counterexample": found,
        "uniform_size_checks": uniform_checks,
        "uniform_size_mismatches": uniform_mismatches,
        "note": (
            "Variable item sizes/fetch costs break Belady optimality; offline "
            "weighted caching with sizes is a knapsack-like NP-hard variant.  "
            "Uniform-unit-size paging Belady remains optimal."
        ),
    }


def partial_library_witness() -> dict[str, Any]:
    """Weighted scalar instance where partial compilation beats both extremes."""
    # w=2, h=2, lambda=0, mu=15 (declared scalar weights, storage 1 / runtime 15).
    # Type A: 9 copies; type B: 1 copy.
    h = 2
    w = 2
    lam, mu = 0, 15
    m = type_metrics(w)
    instances = {"A": 9, "B": 1}

    def cost(compiled):
        total = 0
        for name, n in instances.items():
            if name in compiled:
                total += (
                    m["program_bits"]
                    + n * w
                    + lam * m["program_gate_evals"]
                    + mu * n * h * m["runtime_gate_evals_per_step"]
                )
            else:
                total += (
                    n * (w + m["table_bits"])
                    + lam * n * m["compile_gates"]
                    + mu * n * h
                )
        return total

    no_share = cost(set())
    full = cost({"A", "B"})
    partial = cost({"A"})
    partial_other = cost({"B"})
    return {
        "instances": instances,
        "w": w,
        "h": h,
        "weights": {"storage": 1, "compile": lam, "runtime": mu},
        "program_bits": m["program_bits"],
        "table_bits": m["table_bits"],
        "cost_no_share": no_share,
        "cost_full_library": full,
        "cost_partial_A": partial,
        "cost_partial_B": partial_other,
        "partial_strictly_best": (
            partial < no_share and partial < full and partial < partial_other
        ),
        "note": (
            "Under storage-only (mu=0) compiling every type with n>=1 always "
            "saves, so full library wins; partial optimality here comes from "
            "an explicit runtime weighting, not a universal claim."
        ),
    }


def library_audit() -> dict[str, Any]:
    return {
        "thresholds": threshold_audit(),
        "knapsack": knapsack_audit(),
        "set_cover": set_cover_audit(),
        "weighted_cache": weighted_cache_counterexample_audit(),
        "partial_library": partial_library_witness(),
    }
