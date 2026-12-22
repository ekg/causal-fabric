"""Exact small port-partition optimization and deterministic heuristics."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations

from .gf2_tensors import (
    canonical_bipartitions,
    cut_vector_gf2,
    exact_rank_table,
    pair_cut_rank_gf2,
    sorted_cut_signature,
    support_indices,
)
from .partitions import equal_three_partitions


# ---------------------------------------------------------------------------
# Exhaustive finite-field tensor optimization
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def exhaustive_3qubit_gf2():
    """All 256 GF(2) tensors on 3 qubit ports: cut signatures vs exact CP rank."""
    table = exact_rank_table(3)
    sig_ranks = defaultdict(Counter)
    labeled_ranks = defaultdict(Counter)
    for mask in range(1 << 8):
        cv = cut_vector_gf2(mask, 3)
        sig = sorted_cut_signature(cv)
        r = int(table[mask])
        sig_ranks[sig][r] += 1
        labeled_ranks[cv][r] += 1
    w_mask = (1 << 1) | (1 << 2) | (1 << 4)
    ghz_mask = (1 << 0) | (1 << 7)
    multi_sigs = {sig: dict(ranks) for sig, ranks in sig_ranks.items() if len(ranks) > 1}
    multi_labeled = {cv: dict(ranks) for cv, ranks in labeled_ranks.items() if len(ranks) > 1}
    return {
        "num_tensors": 1 << 8,
        "rank_distribution": dict(sorted(Counter(int(table[m]) for m in range(256)).items())),
        "num_sorted_cut_signatures": len(sig_ranks),
        "num_labeled_cut_vectors": len(labeled_ranks),
        "multi_rank_sorted_signatures": {
            str(list(sig)): ranks for sig, ranks in sorted(multi_sigs.items())
        },
        "multi_rank_labeled_vectors": {
            str(list(cv)): ranks for cv, ranks in sorted(multi_labeled.items())
        },
        "minimal_witness": {
            "w_state_mask": w_mask,
            "ghz_state_mask": ghz_mask,
            "w_cut_vector": list(cut_vector_gf2(w_mask, 3)),
            "ghz_cut_vector": list(cut_vector_gf2(ghz_mask, 3)),
            "cut_vectors_equal": cut_vector_gf2(w_mask, 3) == cut_vector_gf2(ghz_mask, 3),
            "w_exact_cp_rank_gf2": int(table[w_mask]),
            "ghz_exact_cp_rank_gf2": int(table[ghz_mask]),
        },
    }


@lru_cache(maxsize=None)
def exhaustive_4qubit_gf2():
    """All 65536 GF(2) 4-port tensors with exact optimized partition costs.

    Computes for every tensor:
      * exact 4-party CP rank ``R4``;
      * exact ``R3_min = min_{pair} rank of the 3-party tensor merging pair``;
      * exact ``R2_min = min_{bipartition} flattening rank`` (2-party CP rank);
      * full labeled/sorted cut vector/profile;
      * mismatch counts for deterministic min-pair-cut heuristics.
    """
    table4 = exact_rank_table(4)
    pairs = list(combinations(range(4), 2))
    table3 = {pair: exact_rank_table(4, pair) for pair in pairs}
    r4_counts = Counter()
    r3_counts = Counter()
    r2_counts = Counter()
    sig_to_triples = defaultdict(set)
    labeled_to_triples = defaultdict(set)
    triple_counts = Counter()

    lex_mismatch = 0
    optimistic_mismatch = 0
    lex_gap = Counter()
    lex_example = None
    optimistic_example = None
    for mask in range(1 << 16):
        cv = cut_vector_gf2(mask, 4)
        sig = sorted_cut_signature(cv)
        r4 = int(table4[mask])
        r3_table = {pair: int(table3[pair][mask]) for pair in pairs}
        r3 = min(r3_table.values())
        r2 = min(cv)
        r4_counts[r4] += 1
        r3_counts[r3] += 1
        r2_counts[r2] += 1
        sig_to_triples[sig].add((r4, r3, r2))
        labeled_to_triples[cv].add((r4, r3))
        triple_counts[(sig, r4, r3, r2)] += 1

        pair_cuts = {pair: pair_cut_rank_gf2(mask, *pair) for pair in pairs}
        min_cut = min(pair_cuts.values())
        candidates = [pair for pair in pairs if pair_cuts[pair] == min_cut]
        if r3_table[candidates[0]] != r3:
            lex_mismatch += 1
            lex_gap[r3_table[candidates[0]] - r3] += 1
            if lex_example is None:
                lex_example = {
                    "mask": mask,
                    "support_states": support_indices(mask, 4),
                    "exact_R3_min": r3,
                    "lex_pair": list(candidates[0]),
                    "lex_rank": r3_table[candidates[0]],
                    "min_cut_pairs": [list(p) for p in candidates],
                    "pair_ranks": {f"{i}{j}": v for (i, j), v in r3_table.items()},
                    "pair_cuts": {f"{i}{j}": v for (i, j), v in pair_cuts.items()},
                }
        best_among_min_cut = min(r3_table[p] for p in candidates)
        if best_among_min_cut != r3:
            optimistic_mismatch += 1
            if optimistic_example is None:
                optimistic_example = {"mask": mask, "exact_R3_min": r3,
                                      "best_among_min_cut": best_among_min_cut}

    named = {}
    for name, mask in [
        ("ghz4", (1 << 7) | (1 << 8)),
        ("w4", (1 << 1) | (1 << 2) | (1 << 4) | (1 << 8)),
        ("rank6_all_cut_2", 27606),
        ("heuristic_lex_counterexample", 20),
    ]:
        cv = cut_vector_gf2(mask, 4)
        r3_table = {pair: int(table3[pair][mask]) for pair in pairs}
        named[name] = {
            "mask": mask,
            "support_states": support_indices(mask, 4),
            "cut_vector": list(cv),
            "R4": int(table4[mask]),
            "R3_min": min(r3_table.values()),
            "R2_min": min(cv),
            "pair_ranks": {f"{i}{j}": v for (i, j), v in r3_table.items()},
        }
    return {
        "num_tensors": 1 << 16,
        "rank4_distribution": dict(sorted(r4_counts.items())),
        "rank3_min_distribution": dict(sorted(r3_counts.items())),
        "rank2_min_distribution": dict(sorted(r2_counts.items())),
        "num_sorted_cut_signatures": len(sig_to_triples),
        "num_labeled_cut_vectors": len(labeled_to_triples),
        "sorted_signatures_with_multiple_rank_triples": {
            str(list(sig)): sorted([list(t) for t in triples])
            for sig, triples in sorted(sig_to_triples.items())
            if len(triples) > 1
        },
        "labeled_vectors_with_multiple_rank_pairs": {
            str(list(cv)): sorted([list(t) for t in triples])
            for cv, triples in sorted(labeled_to_triples.items())
            if len(triples) > 1
        },
        "unique_(signature,R4,R3,R2)_classes": len(triple_counts),
        "heuristics": {
            "min_pair_cut_lex_tie_mismatches": lex_mismatch,
            "min_pair_cut_lex_gap_distribution": dict(sorted(lex_gap.items())),
            "min_pair_cut_lex_example": lex_example,
            "min_pair_cut_optimistic_tie_mismatches": optimistic_mismatch,
            "min_pair_cut_optimistic_example": optimistic_example,
        },
        "named": named,
    }


# ---------------------------------------------------------------------------
# Graph cut-size partition optimization and deterministic heuristics
# ---------------------------------------------------------------------------

def edges_from_mask(n, mask):
    edges = []
    idx = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (mask >> idx) & 1:
                edges.append((i, j))
            idx += 1
    return edges


def block_cut_size(n, edges, block_mask):
    return sum(
        1 for u, v in edges
        if ((block_mask >> u) & 1) != ((block_mask >> v) & 1)
    )


def exact_best_equal_three_partition(n, edges):
    """Exact min over equal 3-block partitions of max block cut size."""
    if n % 3 != 0:
        raise ValueError("n must be divisible by 3")
    best = None
    best_part = None
    for part in equal_three_partitions(n, n // 3):
        val = max(block_cut_size(n, edges, b) for b in part)
        if best is None or val < best:
            best = val
            best_part = part
    return best, best_part


def greedy_min_cut_pairing(n, edges):
    """Pair vertices greedily by smallest pair cut; requires even n."""
    if n % 6 != 0:
        raise ValueError("this greedy pairing heuristic expects n divisible by 6")
    alive = set(range(n))
    blocks = []
    while alive:
        best = None
        for u, v in combinations(sorted(alive), 2):
            mask = (1 << u) | (1 << v)
            val = block_cut_size(n, edges, mask)
            key = (val, u, v)
            if best is None or key < best[0]:
                best = (key, (u, v))
        u, v = best[1]
        blocks.append((1 << u) | (1 << v))
        alive.remove(u)
        alive.remove(v)
    return max(block_cut_size(n, edges, b) for b in blocks), tuple(blocks)


def recursive_balanced_min_cut(n, edges):
    """Recursive balanced min-cut heuristic for equal 3-block partition."""
    if n % 6 != 0:
        raise ValueError("recursive balanced heuristic expects n divisible by 6")
    s = n // 3
    full = (1 << n) - 1
    # First split off one block A of size s minimizing its cut.
    best_a = None
    for comb in combinations(range(1, n), s - 1):
        A = 1
        for q in comb:
            A |= 1 << q
        val = block_cut_size(n, edges, A)
        key = (val, A)
        if best_a is None or key < best_a[0]:
            best_a = (key, A)
    A = best_a[1]
    rem = [q for q in range(n) if not ((A >> q) & 1)]
    first = rem[0]
    rest = rem[1:]
    best_b = None
    for comb in combinations(rest, s - 1):
        B = 1 << first
        for q in comb:
            B |= 1 << q
        C = full ^ A ^ B
        val = max(
            block_cut_size(n, edges, A),
            block_cut_size(n, edges, B),
            block_cut_size(n, edges, C),
        )
        key = (val, B)
        if best_b is None or key < best_b[0]:
            best_b = (key, B)
    B = best_b[1]
    C = full ^ A ^ B
    return max(block_cut_size(n, edges, b) for b in (A, B, C)), (A, B, C)


def min_degree_elimination_order(n, edges):
    """Min-degree elimination order with fill edges (a treewidth heuristic)."""
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    alive = (1 << n) - 1
    order = []
    while alive:
        chosen = None
        chosen_key = None
        for v in range(n):
            if (alive >> v) & 1:
                deg = (adj[v] & alive & ~(1 << v)).bit_count()
                key = (deg, v)
                if chosen_key is None or key < chosen_key:
                    chosen_key = key
                    chosen = v
        order.append(chosen)
        nb = adj[chosen] & alive & ~(1 << chosen)
        m = nb
        while m:
            lsb = m & -m
            u = lsb.bit_length() - 1
            m ^= lsb
            adj[u] |= nb & ~(1 << u)
        alive &= ~(1 << chosen)
    return order


def elimination_order_partition_heuristic(n, edges):
    """Split a min-degree elimination order into three equal consecutive blocks."""
    if n % 6 != 0:
        raise ValueError("order heuristic expects n divisible by 6")
    s = n // 3
    order = min_degree_elimination_order(n, edges)
    blocks = []
    for i in range(3):
        mask = 0
        for q in order[i * s:(i + 1) * s]:
            mask |= 1 << q
        blocks.append(mask)
    return max(block_cut_size(n, edges, b) for b in blocks), tuple(blocks)


@lru_cache(maxsize=None)
def _permutations_tuple(n):
    return tuple(permutations(range(n)))


def exact_treewidth(n, edges):
    """Exact treewidth by exhaustive elimination orderings (n <= 6)."""
    if n > 6:
        raise ValueError("exact_treewidth brute force intended for n <= 6")
    adj0 = [0] * n
    for u, v in edges:
        adj0[u] |= 1 << v
        adj0[v] |= 1 << u
    best = n
    for perm in _permutations_tuple(n):
        adj = adj0[:]
        alive = (1 << n) - 1
        width = 0
        for v in perm:
            nb = adj[v] & alive & ~(1 << v)
            d = nb.bit_count()
            if d > width:
                width = d
                if width >= best:
                    break
            m = nb
            while m:
                lsb = m & -m
                u = lsb.bit_length() - 1
                m ^= lsb
                adj[u] |= nb & ~(1 << u)
            alive &= ~(1 << v)
        if width < best:
            best = width
    return best


@lru_cache(maxsize=None)
def graph_partition_panel(n=6, include_treewidth=False):
    """Exact equal 3-block graph partition panel plus heuristics.

    n=6 enumerates all ``2**15 = 32768`` labeled graphs; equal blocks have
    size 2 (15 unordered partitions per graph).  If ``include_treewidth`` is
    true, exact treewidth is also computed for each graph to compare with the
    partition objective.
    """
    if n != 6:
        raise ValueError("exhaustive graph panel is fixed at n=6")
    m = n * (n - 1) // 2
    exact_dist = Counter()
    fail_greedy = 0
    fail_recursive = 0
    fail_order = 0
    examples = {}
    tw_to_opts = defaultdict(set)
    opt_to_tws = defaultdict(set)
    tw_opt_example = {}
    opt_tw_example = {}
    for mask in range(1 << m):
        edges = edges_from_mask(n, mask)
        exact, exact_part = exact_best_equal_three_partition(n, edges)
        exact_dist[exact] += 1
        gv, gp = greedy_min_cut_pairing(n, edges)
        rv, rp = recursive_balanced_min_cut(n, edges)
        ov, op = elimination_order_partition_heuristic(n, edges)
        if gv != exact:
            fail_greedy += 1
            examples.setdefault("greedy_failure", {
                "graph_mask": mask, "edges": [list(e) for e in edges],
                "exact": exact, "heuristic": gv,
                "exact_partition_masks": list(exact_part),
                "heuristic_partition_masks": list(gp),
            })
        if rv != exact:
            fail_recursive += 1
            examples.setdefault("recursive_min_cut_failure", {
                "graph_mask": mask, "edges": [list(e) for e in edges],
                "exact": exact, "heuristic": rv,
                "exact_partition_masks": list(exact_part),
                "heuristic_partition_masks": list(rp),
            })
        if ov != exact:
            fail_order += 1
            examples.setdefault("elimination_order_failure", {
                "graph_mask": mask, "edges": [list(e) for e in edges],
                "exact": exact, "heuristic": ov,
                "exact_partition_masks": list(exact_part),
                "heuristic_partition_masks": list(op),
                "elimination_order": min_degree_elimination_order(n, edges),
            })
        if include_treewidth:
            tw = exact_treewidth(n, edges)
            tw_to_opts[tw].add(exact)
            opt_to_tws[exact].add(tw)
            tw_opt_example.setdefault((tw, exact), mask)
            opt_tw_example.setdefault((exact, tw), mask)
    out = {
        "n_vertices": n,
        "num_graphs": 1 << m,
        "exact_optimum_distribution": dict(sorted(exact_dist.items())),
        "greedy_min_cut_pairing_failures": fail_greedy,
        "recursive_balanced_min_cut_failures": fail_recursive,
        "min_degree_elimination_order_failures": fail_order,
        "failure_examples": examples,
    }
    if include_treewidth:
        out["treewidth_to_possible_optima"] = {
            str(tw): sorted(vals) for tw, vals in sorted(tw_to_opts.items())
        }
        out["optimum_to_possible_treewidths"] = {
            str(opt): sorted(vals) for opt, vals in sorted(opt_to_tws.items())
        }
        # deterministic examples of non-determination in both directions
        same_tw_examples = {}
        for tw, opts in sorted(tw_to_opts.items()):
            if len(opts) > 1:
                opts = sorted(opts)
                pair = (opts[0], opts[-1])
                same_tw_examples[str(tw)] = {
                    "optima": list(pair),
                    "graph_masks": {
                        str(opt): tw_opt_example[(tw, opt)] for opt in pair
                    },
                }
        same_opt_examples = {}
        for opt, tws in sorted(opt_to_tws.items()):
            if len(tws) > 1:
                tws = sorted(tws)
                pair = (tws[0], tws[-1])
                same_opt_examples[str(opt)] = {
                    "treewidths": list(pair),
                    "graph_masks": {
                        str(tw): opt_tw_example[(opt, tw)] for tw in pair
                    },
                }
        out["same_treewidth_different_optimum_examples"] = same_tw_examples
        out["same_optimum_different_treewidth_examples"] = same_opt_examples
    return out
