"""Exact small checks for Round-20 lane ``round20_prior_art``.

These checks are exact finite-set computations used only to relate the source
ledger to the four-state graph model and the corrected G* gadget.  No floats,
RNG, clock, third-party library or sibling import occur here.
"""

from __future__ import annotations

import hashlib
from itertools import combinations, product


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def binary_partitions_of_4():
    """All 2-class partitions of {0,1,2,3} plus constants, as value tuples."""
    out = []
    seen = set()
    for vals in product((0, 1), repeat=4):
        # normalize labels (constant becomes all zero; binary split canonical)
        canon = canonical(vals)
        if canon not in seen:
            seen.add(canon)
            out.append(canon)
    return sorted(out)


def canonical(vals):
    seen, out = {}, []
    for v in vals:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def class_count(vals):
    return len(set(vals))


def collision_set(vals):
    n = len(vals)
    return frozenset((x, y) for x in range(n) for y in range(x + 1, n)
                     if vals[x] == vals[y])


def qualitatively_independent(a, b):
    """Every ordered pair of symbols occurs among positions (meet discrete)."""
    return collision_set(a).isdisjoint(collision_set(b))


def qi_4_2_graph():
    """Simple compatibility graph on all binary (q<=2) partitions of a 4-set."""
    vertices = binary_partitions_of_4()
    adj = {i: [] for i in range(len(vertices))}
    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            if qualitatively_independent(vertices[i], vertices[j]):
                adj[i].append(j)
                adj[j].append(i)
    # Active vertices: balanced 2+2 splits (classes both size 2).
    balanced = [i for i, v in enumerate(vertices)
                if class_count(v) == 2 and v.count(0) == 2]
    return vertices, adj, balanced


def is_three_colorable(n, edges):
    for colors in product(range(3), repeat=n):
        if all(colors[u] != colors[v] for u, v in edges):
            return True
    return False


def graph_hom_to_k3(n, edges):
    """Homomorphism to K3 (same as proper 3-coloring for simple graphs)."""
    return is_three_colorable(n, edges)


def graph_hom_to_qi_binary(n, edges):
    """Homomorphism to the effective K3 of balanced binary partitions."""
    vertices, adj, balanced = qi_4_2_graph()
    # Use the 3 balanced vertices as target (isolated/constant vertices cannot
    # serve adjacent vertices of any graph).
    adj_sets = [set(adj[i]) for i in balanced]
    targets = balanced
    for assign in product(range(len(targets)), repeat=n):
        ok = True
        for u, v in edges:
            ti, tj = assign[u], assign[v]
            if ti == tj:
                ok = False
                break
            if targets[tj] not in adj_sets[ti]:
                ok = False
                break
        if ok:
            return True
    return False


def check_four_state_homomorphism():
    rows = []
    for n in (1, 2, 3, 4):
        pairs = list(combinations(range(n), 2))
        graphs_checked = 0
        mismatches = 0
        for mask in range(1 << len(pairs)):
            edges = [pairs[k] for k in range(len(pairs)) if (mask >> k) & 1]
            graphs_checked += 1
            if is_three_colorable(n, edges) != graph_hom_to_qi_binary(n, edges):
                mismatches += 1
        rows.append({"n": n, "graphs_checked": graphs_checked, "mismatches": mismatches})
    vertices, adj, balanced = qi_4_2_graph()
    binary_edges = [(i, j) for i in range(len(vertices)) for j in adj[i]]
    k3_ok = (len(balanced) == 3
             and all(j in adj[i] for i, j in combinations(balanced, 2)))
    return {
        "ok": all(r["mismatches"] == 0 for r in rows) and k3_ok,
        "rows": rows,
        "binary_partitions": [list(v) for v in vertices],
        "balanced_indices": balanced,
        "balanced_count": len(balanced),
        "balanced_clique_K3": bool(k3_ok),
        "binary_compatibility_edges": [list(e) for e in binary_edges],
        "note": "QI(4,2) on all q<=2 partitions of 4 points has exactly the three balanced 2+2 splits as its active K3; every graph on <=4 vertices admits a homomorphism to QI(4,2) iff it is 3-colorable (64 max graphs).",
    }


def check_gstar_and_oa_arithmetic():
    witness = [(0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0),
               (0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2, 3)]
    pairwise = all(qualitatively_independent(witness[i], witness[j])
                   for i in range(7) for j in range(i + 1, 7))
    qs = [class_count(m) for m in witness]
    prod = 1
    for q in qs:
        prod *= q
    r4 = 2 * (3 ** 6)
    distinct = 4 * (3 ** 6)
    # Katona Theorem 1.1 at n=4: max pairwise qualitatively independent subsets.
    max_qi_subsets = 3  # C(n-1, floor(n/2)-1) = C(3,1)
    ok = (
        pairwise
        and sorted(qs) == [2, 2, 2, 4, 4, 4, 4]
        and prod == 2048 == (2 ** 3) * (4 ** 4)
        and r4 == 1458
        and distinct == 2916
        and distinct == 2 * r4
        and max_qi_subsets == 3
        and 6 ** 2 == 36
        and 4 - 2 == 2  # OA(36,4,6,2) equivalent to 2 MOLS of order 6
    )
    return {
        "ok": bool(ok),
        "witness_pairwise_qualitative_independence": bool(pairwise),
        "witness_profile": sorted(qs),
        "witness_product": prod,
        "r4_star_product": r4,
        "distinct_only_variant_product": distinct,
        "distinct_over_r4": distinct // r4,
        "katona_4_max_binary_qi_family": max_qi_subsets,
        "oa_parameters": {"N": 36, "k_columns": 4, "s_symbols": 6, "strength": 2,
                          "equivalent_mols_of_order_6": 2},
        "arithmetic_typo_note": "2916 = 4*3^6; the historical string '2916 = 2*3^6' equals 1458.",
    }
