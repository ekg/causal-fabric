"""General-k combinatorial bounds and graph partition formulas.

The uniform-dimension cut-rank bound depends only on the simple quantity
``m(n, k) = min(ceil(n / k), k - 1)``.  The same quantity controls the
complete-graph Bell-product optimum via ``a * (n - a)``.  All exhaustive
graph checks are exact integer cut-size enumerations.
"""

from __future__ import annotations

from itertools import combinations


def simple_cut_minimax_exponent(n, k):
    """Universal exponent bound ``m(n,k) = min(ceil(n/k), k-1)``.

    For a tensor on ``n`` ports with local dimension at most ``d`` and any
    partition into ``k`` nonempty blocks, some block has flattening rank at
    most ``d**m(n, k)``.
    """
    if not (2 <= k <= n):
        raise ValueError("require 2 <= k <= n")
    return min((n + k - 1) // k, k - 1)


def simple_sum_bound_exponent(n, k):
    """Universal bound on the sum of block log-cut-ranks: ``min(n, 2k-2)``."""
    if not (2 <= k <= n):
        raise ValueError("require 2 <= k <= n")
    return min(n, 2 * (k - 1))


def compositions(n, k):
    """Yield all positive integer k-tuples summing to ``n`` (bounded use)."""
    if k == 1:
        yield (n,)
        return
    for first in range(1, n - k + 2):
        for rest in compositions(n - first, k - 1):
            yield (first,) + rest


def brute_min_max_generic_exponent(n, k):
    """Min over compositions of ``max_i min(b_i, n-b_i)`` (generic tensor)."""
    return min(
        max(min(b, n - b) for b in comp)
        for comp in compositions(n, k)
    )


def brute_min_sum_generic_exponent(n, k):
    """Min over compositions of ``sum_i min(b_i, n-b_i)`` (generic tensor)."""
    return min(
        sum(min(b, n - b) for b in comp)
        for comp in compositions(n, k)
    )


def combinatorial_lemma_checks(max_n=9):
    """Exhaustively compare the closed-form bounds with compositions."""
    checks = 0
    max_mismatches = 0
    sum_mismatches = 0
    for n in range(2, max_n + 1):
        for k in range(2, n + 1):
            checks += 1
            if brute_min_max_generic_exponent(n, k) != simple_cut_minimax_exponent(n, k):
                max_mismatches += 1
            if brute_min_sum_generic_exponent(n, k) != simple_sum_bound_exponent(n, k):
                sum_mismatches += 1
    return {
        "max_n": max_n,
        "checks": checks,
        "max_mismatches": max_mismatches,
        "sum_mismatches": sum_mismatches,
        "all_ok": max_mismatches == 0 and sum_mismatches == 0,
    }


def cp_universal_upper(k):
    """Universal CP-rank upper bound ``2**(2k-3)`` from singleton peeling."""
    if k < 2:
        raise ValueError("require k >= 2")
    return 1 << (2 * k - 3)


def cp_generic_lower(n, k):
    """Lower bound ``2**m(n,k)`` for a generic full-cut tensor."""
    return 1 << simple_cut_minimax_exponent(n, k)


# ---------------------------------------------------------------------------
# Exact graph block-cut formulas for Bell-product vertex-port tensors
# ---------------------------------------------------------------------------

def complete_graph_optimum(n, k):
    """Min over k-block vertex partitions of max_B |B|(n-|B|)."""
    a = simple_cut_minimax_exponent(n, k)
    return a * (n - a)


def star_graph_optimum(n, k):
    """Min over k-block vertex partitions of max_B |delta(B)| for K_{1,n-1}."""
    if not (2 <= k <= n):
        raise ValueError("require 2 <= k <= n")
    return k - 1


def path_graph_optimum(n, k):
    """Min over k-block vertex partitions of max_B |delta(B)| for P_n."""
    if not (2 <= k <= n):
        raise ValueError("require 2 <= k <= n")
    if n == 2:
        return 1
    return 1 if k == 2 else 2


def block_cut_size_edges(n, edges, block_mask):
    return sum(
        1
        for u, v in edges
        if ((block_mask >> u) & 1) != ((block_mask >> v) & 1)
    )


def exhaustive_graph_optimum(n, edges, k):
    """Exact min over all k-block vertex partitions of max block cut size."""
    from experiments.r5b_partition.partitions import set_partitions_masks

    best = None
    best_partition = None
    for part in set_partitions_masks(n, k):
        value = max(block_cut_size_edges(n, edges, block) for block in part)
        if best is None or value < best:
            best = value
            best_partition = part
    return best, best_partition


def graph_formula_panel(max_n=7):
    """Exhaustively verify star/complete/path formulas for small n,k."""
    checks = 0
    mismatches = []
    for n in range(2, max_n + 1):
        path_edges = [(i, i + 1) for i in range(n - 1)]
        star_edges = [(0, i) for i in range(1, n)]
        complete_edges = list(combinations(range(n), 2))
        for k in range(2, n + 1):
            for name, edges, formula in (
                ("path", path_edges, path_graph_optimum(n, k)),
                ("star", star_edges, star_graph_optimum(n, k)),
                ("complete", complete_edges, complete_graph_optimum(n, k)),
            ):
                exact, _ = exhaustive_graph_optimum(n, edges, k)
                checks += 1
                if exact != formula:
                    mismatches.append({
                        "graph": name, "n": n, "k": k,
                        "exact": exact, "formula": formula,
                    })
    return {
        "max_n": max_n,
        "checks": checks,
        "mismatches": mismatches,
        "all_ok": not mismatches,
    }
