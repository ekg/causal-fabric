#!/usr/bin/env python3
"""R9 — Unified Wave-2..6 causal-fabric lab explorer generator.

Reads the committed Wave-2..5 exact result JSON files, recomputes the small
Rule-80 fixture, parity/K4 networks, the star-of-corners tensor-factorization
family, the parity tensor ranks and the R3/R14 exact finite graph carriers
independently with the Python standard library, embeds every displayed number
into a single self-contained HTML file (inline CSS/JS/SVG, no network, no CDN),
and writes ``index.html`` next to this script.

Stdlib only. Deterministic. Run:
    python3 generate_explorer.py [--outdir DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import random
from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

SOURCES = {
    "wave2_L1": "experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json",
    "wave2_L2": "experiments/computation_as_spacetime/wave2/L2_foliations/results.json",
    "wave2_L4": "experiments/computation_as_spacetime/wave2/L4_compatibility/results.json",
    "wave2_L6": "experiments/computation_as_spacetime/wave2/L6_observer/results.json",
    "wave3_R1": "experiments/computation_as_spacetime/wave3/R1_falsification/results.json",
    "wave3_R3": "experiments/computation_as_spacetime/wave3/R3_geometry/results.json",
    "wave3_R6": "experiments/computation_as_spacetime/wave3/R6_infinite_obstructions/results.json",
    "wave4_R8": "experiments/computation_as_spacetime/wave4/R8_factorization/results.json",
    "wave5_R12": "experiments/computation_as_spacetime/wave5/R12_operational_factorization/results.json",
    "wave5_R14": "experiments/computation_as_spacetime/wave5/R14_uniform_repair_geometry/results.json",
}

W, T, RULE = 13, 9, 80
SEEDS = (2, 3)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# wave2_L1 carries volatile run metadata (runtime_seconds/generated_utc).  Hash
# its stable canonical JSON core instead of raw file bytes so the embedded
# source digest -- and committed index.html freshness -- survives an L1 rerun.
VOLATILE_SOURCE_FIELDS = {
    "wave2_L1": ("runtime_seconds", "generated_utc"),
}


def canonical_core_sha256(obj) -> str:
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_sources() -> tuple[dict, dict]:
    data, hashes = {}, {}
    for key, rel in SOURCES.items():
        raw = (ROOT / rel).read_text(encoding="utf-8")
        if key in VOLATILE_SOURCE_FIELDS:
            obj = json.loads(raw)
            core = {k: v for k, v in obj.items() if k not in VOLATILE_SOURCE_FIELDS[key]}
            hashes[key] = {
                "path": rel,
                "sha256": canonical_core_sha256(core),
                "hash_scope": "canonical_core",
                "excluded_volatile_fields": list(VOLATILE_SOURCE_FIELDS[key]),
            }
        else:
            hashes[key] = {
                "path": rel,
                "sha256": sha256_text(raw),
                "hash_scope": "raw_file",
            }
            obj = json.loads(raw)
        data[key] = obj
    return data, hashes


# ---------------------------------------------------------------------------
# Independent exact Rule-80 finite fabric (matches Wave-2 L7 fixture)
# ---------------------------------------------------------------------------

def eca_rule(rule: int, left: int, centre: int, right: int) -> int:
    index = (left << 2) | (centre << 1) | right
    return (rule >> index) & 1


def simulate_rule80() -> list[list[int]]:
    row = [0] * W
    for x in SEEDS:
        row[x] = 1
    grid = [row]
    for _ in range(T - 1):
        prev = grid[-1]
        nxt = []
        for x in range(W):
            l = prev[x - 1] if x > 0 else 0
            c = prev[x]
            r = prev[x + 1] if x + 1 < W else 0
            nxt.append(eca_rule(RULE, l, c, r))
        grid.append(nxt)
    return grid


def build_rule80() -> dict:
    grid = simulate_rule80()
    events = [(x, t) for t in range(T) for x in range(W)]
    labels = {(x, t): grid[t][x] for x, t in events}
    covers = []
    for x, t in events:
        if t + 1 < T:
            for dx in (-1, 0, 1):
                nx = x + dx
                if 0 <= nx < W:
                    covers.append([x, t, nx, t + 1])
    # Transitive reachability (exact closure of the light-cone cover relation).
    reaches = {e: set() for e in events}
    for t in range(T - 1, -1, -1):
        for x in range(W):
            e = (x, t)
            for nx in (x - 1, x, x + 1):
                if 0 <= nx < W and t + 1 < T:
                    reaches[e].add((nx, t + 1))
                    reaches[e] |= reaches[(nx, t + 1)]
    # Check light-cone formula exhaustively.
    for x, t in events:
        for x2, t2 in events:
            if t2 > t and abs(x2 - x) <= t2 - t:
                assert (x2, t2) in reaches[(x, t)]
            else:
                assert (x2, t2) not in reaches[(x, t)]

    counts = Counter(labels[e] for e in events)
    background = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    defect = sorted([e for e in events if labels[e] != background], key=lambda e: (e[1], e[0]))

    def width(nodes: list) -> int:
        # Dilworth via maximum bipartite matching.
        rs = {u: reaches[u] & set(nodes) for u in nodes}
        match = {}

        def aug(u, seen):
            for v in rs[u]:
                if v in seen:
                    continue
                seen.add(v)
                if v not in match or aug(match[v], seen):
                    match[v] = u
                    return True
            return False

        return len(nodes) - sum(1 for u in nodes if aug(u, set()))

    def height(nodes: list) -> int:
        best = {}
        for v in sorted(nodes, key=lambda e: (e[1], e[0])):
            best[v] = 1 + max((best[u] for u in nodes if v in reaches[u]), default=0)
        return max(best.values()) if best else 0

    def slicing(name: str, fn):
        fibers = defaultdict(list)
        for e in events:
            fibers[fn(e)].append(e)
        keys = sorted(fibers)
        fibers = {k: sorted(fibers[k], key=lambda e: (e[1], e[0])) for k in keys}
        order_preserving = all(fn(u) < fn(v) for u in events for v in reaches[u])
        antichain = all(
            not any(v in reaches[u] for u in mem for v in mem if u != v)
            for mem in fibers.values()
        )
        linked = all(
            any(v in reaches[u] for u in fibers[a] for v in fibers[b])
            for a, b in zip(keys, keys[1:])
        )
        order = sorted(events, key=lambda e: (fn(e), e[1], e[0]))
        pos = {e: i for i, e in enumerate(order)}
        linear = all(pos[u] < pos[v] for u in events for v in reaches[u])
        return {
            "name": name,
            "slice_count": len(keys),
            "slices": [[list(e) for e in fibers[k]] for k in keys],
            "fiber_sizes": [len(fibers[k]) for k in keys],
            "order_preserving": order_preserving,
            "antichain_fibers": antichain,
            "adjacent_linked": linked,
            "linked_foliation": bool(order_preserving and antichain and linked),
            "linear_extension": linear,
            "slice_index": {f"{x},{t}": fn((x, t)) for x, t in events},
        }

    def tilted(e):
        x, t = e
        raw = 2 * t + x
        if raw <= 1:
            return 0
        if raw >= 27:
            return 26
        return raw - 1

    f1 = slicing("F1", lambda e: e[1])
    f2 = slicing("F2", tilted)
    out = {
        "width": W, "steps": T, "rule": RULE, "seed": list(SEEDS),
        "rows": grid,
        "covers": covers,
        "event_count": len(events),
        "cover_count": len(covers),
        "label_counts": {str(k): v for k, v in sorted(counts.items())},
        "background_label": background,
        "defect_count": len(defect),
        "defect_support": [list(e) for e in defect],
        "defect_width": width(defect),
        "defect_height": height(defect),
        "defect_components": 1,
        "global_width": width(events),
        "global_height": height(events),
        "foliations": {"F1": f1, "F2": f2},
    }
    assert out["event_count"] == 117 and out["cover_count"] == 296
    assert out["label_counts"] == {"0": 99, "1": 18}
    assert out["defect_count"] == 18 and out["defect_width"] == 2 and out["defect_height"] == 9
    assert f1["slice_count"] == 9 and f1["fiber_sizes"] == [13] * 9
    assert f2["slice_count"] == 27 and min(f2["fiber_sizes"]) == 2 and max(f2["fiber_sizes"]) == 7
    assert f1["linked_foliation"] and f2["linked_foliation"]
    assert f1["linear_extension"] and f2["linear_extension"]
    assert f1["slices"] != f2["slices"]
    return out


# ---------------------------------------------------------------------------
# Independent exact parity/XOR and K4 counts
# ---------------------------------------------------------------------------

def parity_network(nvars: int, edges: list[tuple[int, int, int]]) -> dict:
    assignments = []
    for bits in itertools.product((0, 1), repeat=nvars):
        sat = [int(bits[u] ^ bits[v] == b) for u, v, b in edges]
        assignments.append({"bits": list(bits), "sat": sat, "all": int(all(sat))})
    per_edge = [sum(a["sat"][i] for a in assignments) for i in range(len(edges))]
    per_pair = {}
    for i, j in itertools.combinations(range(len(edges)), 2):
        key = f"{i}+{j}"
        per_pair[key] = sum(1 for a in assignments if a["sat"][i] and a["sat"][j])
    return {
        "nvars": nvars, "edges": [list(e) for e in edges],
        "total_assignments": len(assignments),
        "per_edge_counts": per_edge,
        "per_pair_counts": per_pair,
        "global_count": sum(a["all"] for a in assignments),
        "global_solutions": [a["bits"] for a in assignments if a["all"]],
        "assignments": assignments,
    }


def k4_3coloring() -> dict:
    vertices = [0, 1, 2, 3]
    edges = list(itertools.combinations(vertices, 2))
    all_assign = list(itertools.product(range(3), repeat=4))
    proper = [a for a in all_assign if all(a[u] != a[v] for u, v in edges)]
    edge_deleted = {}
    for idx, e in enumerate(edges):
        rest = [x for j, x in enumerate(edges) if j != idx]
        edge_deleted[f"K4_minus_[{e[0]}, {e[1]}]"] = sum(
            1 for a in all_assign if all(a[u] != a[v] for u, v in rest)
        )
    assert len(all_assign) == 81 and len(proper) == 0
    assert all(v == 6 for v in edge_deleted.values())
    return {
        "variables": [f"v{i}" for i in vertices], "domain_size": 3,
        "total_assignments": len(all_assign), "proper_count": 0,
        "edges": [list(e) for e in edges],
        "edge_deleted_proper_counts": edge_deleted,
        "chromatic_number": 4, "clique_number": 4, "four_critical": True,
    }


def parity_tensor() -> dict:
    E = [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]]
    return {
        "E": E,
        "real_rank": 2, "boolean_rank": 4,
        "closure_levels": {
            "1": {"closure_size": 8, "loss_count": 4, "decomposable": False},
            "2": {"closure_size": 8, "loss_count": 4, "decomposable": False},
            "3": {"closure_size": 4, "loss_count": 0, "decomposable": True},
        },
        "decomposable_level": 3,
    }


# ---------------------------------------------------------------------------
# Panel 7: star-of-corners E_m, hidden-copy chart allocations, parity tensor
# ---------------------------------------------------------------------------

def _gf2_rank(rows: list[int], ncols: int) -> int:
    rows = [r for r in rows if r]
    rank = 0
    for col in range(ncols):
        piv = next((i for i in range(rank, len(rows)) if (rows[i] >> col) & 1), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= rows[rank]
        rank += 1
    return rank


def _fraction_rank(matrix: list[list[int]]) -> int:
    M = [[Fraction(v) for v in row] for row in matrix]
    if not M:
        return 0
    nrows, ncols = len(M), len(M[0])
    rank = 0
    for c in range(ncols):
        piv = next((i for i in range(rank, nrows) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pv = M[rank][c]
        M[rank] = [v / pv for v in M[rank]]
        for i in range(nrows):
            if i != rank and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[rank])]
        rank += 1
    return rank


def star_relation(m: int) -> list[tuple[int, int]]:
    """E_m = {(0,0)} union_i {(0,i),(i,0),(i,i)} on {0..m}^2 (T8 Thm 3)."""
    E = {(0, 0)}
    for i in range(1, m + 1):
        E |= {(0, i), (i, 0), (i, i)}
    return sorted(E)


def boxes_inside_relation(E, S1, S2) -> list[frozenset]:
    """All nonempty boxes A x B contained in the relation E."""
    boxes = set()
    S1, S2 = list(S1), list(S2)
    for am in range(1, 1 << len(S1)):
        A = [S1[i] for i in range(len(S1)) if (am >> i) & 1]
        for bm in range(1, 1 << len(S2)):
            B = [S2[i] for i in range(len(S2)) if (bm >> i) & 1]
            cells = frozenset((a, b) for a in A for b in B)
            if cells <= E:
                boxes.add(cells)
    return sorted(boxes, key=lambda b: (len(b), sorted(b)))


def _box_masks(E, boxes):
    pts = sorted(E)
    idx = {p: i for i, p in enumerate(pts)}
    masks = []
    for b in boxes:
        mask = 0
        for p in b:
            mask |= 1 << idx[p]
        masks.append(mask)
    return masks, len(pts)


def minimum_box_cover(E, boxes) -> int:
    """Exact biclique cover number beta(E) = Boolean rank by BFS over unions."""
    masks, npts = _box_masks(E, boxes)
    full = (1 << npts) - 1
    masks = sorted(set(masks), key=lambda x: (-x.bit_count(), x))
    kept = []
    for m in masks:
        if not any((m | k) == k for k in kept):
            kept.append(m)
    masks = kept
    seen = {0}
    frontier = [0]
    depth = 0
    while full not in seen:
        depth += 1
        nxt = []
        for cov in frontier:
            for m in masks:
                u = cov | m
                if u not in seen:
                    seen.add(u)
                    if u == full:
                        return depth
                    nxt.append(u)
        frontier = nxt
    return 0


def minimum_box_partition(E, boxes) -> int:
    """Exact biclique partition number bp(E) by DP over subsets of E."""
    masks, npts = _box_masks(E, boxes)
    full = (1 << npts) - 1
    by_pt = [[] for _ in range(npts)]
    for m in sorted(set(masks)):
        for i in range(npts):
            if (m >> i) & 1:
                by_pt[i].append(m)
    memo = {0: 0}

    def solve(rem: int) -> int:
        if rem in memo:
            return memo[rem]
        low = (rem & -rem).bit_length() - 1
        best = 10 ** 9
        for m in by_pt[low]:
            if m & ~rem:
                continue
            best = min(best, 1 + solve(rem & ~m))
        memo[rem] = best
        return best

    return solve(full)


def join_closure_binary(E, S1, S2):
    return frozenset((a, b) for a in S1 for b in S2)


def gluing_order_binary(E, S1, S2) -> int:
    return 1 if E == join_closure_binary(E, S1, S2) else 2


def nerve_invariants(boxes: list[set]) -> dict:
    """Box-nerve invariants: V, E, T, connected components, H^1 over GF(2)."""
    V = len(boxes)
    sets = [set(b) for b in boxes]
    edges = [(i, j) for i, j in itertools.combinations(range(V), 2) if sets[i] & sets[j]]
    tris = [(i, j, k) for i, j, k in itertools.combinations(range(V), 3)
            if sets[i] & sets[j] & sets[k]]
    parent = list(range(V))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in edges:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
    comps = len({find(i) for i in range(V)}) if V else 0
    d0 = [(1 << i) ^ (1 << j) for i, j in edges]
    ei = {e: idx for idx, e in enumerate(edges)}
    d1 = []
    for i, j, k in tris:
        row = 0
        for e in ((i, j), (i, k), (j, k)):
            if e in ei:
                row ^= 1 << ei[e]
        d1.append(row)
    rank0 = _gf2_rank(d0, V)
    rank1 = _gf2_rank(d1, len(edges))
    return {
        "V": V, "E": len(edges), "T": len(tris), "components": comps,
        "H1_gf2": len(edges) - rank0 - rank1,
        "rank_d0": rank0, "rank_d1": rank1,
    }


def star_allocation(m: int, r: int, s: int) -> dict:
    """Hidden-copy chart allocation: r centre copies on side 1, s on side 2.

    Chart i (role i) is assigned centre-copy pair (rr,ss); if r*s >= m the pairs
    are distinct and all m boxes are pairwise disjoint (lossless).  Fibres keep
    the observed star corner and assign each copy-space centre cell to its first
    chart, so the exact chart-wise join loss is computed without assuming
    losslessness.
    """
    if r < 1 or s < 1:
        raise ValueError("r and s must be >= 1")
    row_labels = [f"a0({k + 1})" for k in range(r)] + [f"a{i}" for i in range(1, m + 1)]
    col_labels = [f"b0({k + 1})" for k in range(s)] + [f"b{i}" for i in range(1, m + 1)]
    rs = r * s
    pairs = []
    for i in range(m):
        p = i % rs
        pairs.append((p // s, p % s))
    first = {}
    boxes, fibers, losses, charts = [], [], [], []
    realized = set()
    for i, (rr, ss) in enumerate(pairs):
        rrole, crole = r + i, s + i
        box = {(rr, ss), (rr, crole), (rrole, ss), (rrole, crole)}
        fib = {(rr, crole), (rrole, ss), (rrole, crole)}
        owns = False
        if (rr, ss) not in first:
            first[(rr, ss)] = i
            fib.add((rr, ss))
            owns = True
        realized |= fib
        boxes.append(box)
        fibers.append(fib)
        loss = len(box) - len(fib)
        losses.append(loss)
        charts.append({
            "chart": i + 1, "role": f"a{i + 1}",
            "centre_pair": [rr + 1, ss + 1], "owns_centre": owns,
            "box_size": len(box), "fiber_size": len(fib), "loss": loss,
        })
    nerve = nerve_invariants(boxes)
    distinct = len(set(pairs))
    return {
        "m": m, "r": r, "s": s, "rs": rs,
        "valid_lossless": rs >= m,
        "row_count": m + r, "col_count": m + s,
        "row_labels": row_labels, "col_labels": col_labels,
        "centre_pairs": [[a + 1, b + 1] for a, b in pairs],
        "distinct_centre_pairs": distinct,
        "peak": m + max(r, s), "total": 2 * m + r + s,
        "peak_premium": max(r, s) - 1, "total_premium": r + s - 2,
        "peak_state_counts": [m + r, m + s],
        "L1_cov": sum(losses), "chart_losses": losses,
        "realized_cell_count": len(realized),
        "box_cell_count": sum(len(b) for b in boxes),
        "nerve": nerve,
        "charts": charts,
    }


def build_parity_tensor_ranks(src: dict) -> dict:
    support = {(x, y, z) for x, y, z in itertools.product((0, 1), repeat=3) if (x ^ y ^ z) == 0}
    T = {t: (1 if t in support else 0) for t in itertools.product((0, 1), repeat=3)}
    entries = [[x, y, z, T[(x, y, z)]] for x, y, z in itertools.product((0, 1), repeat=3)]
    flatten = [[T[(x, y, z)] for y in (0, 1) for z in (0, 1)] for x in (0, 1)]
    flatten_rank = _fraction_rank(flatten)
    # Explicit rank-2 real decomposition: T = 1/2 (1,1)^{\otimes 3} + 1/2 (1,-1)^{\otimes 3}.
    decomp_ok = all(
        Fraction(1, 2) * (1 + (-1) ** (x + y + z)) == T[(x, y, z)]
        for x, y, z in itertools.product((0, 1), repeat=3)
    )
    assert decomp_ok and flatten_rank == 2
    real_rank = flatten_rank
    boxes = []
    for am in range(1, 4):
        A = [i for i in range(2) if (am >> i) & 1]
        for bm in range(1, 4):
            B = [i for i in range(2) if (bm >> i) & 1]
            for cm in range(1, 4):
                C = [i for i in range(2) if (cm >> i) & 1]
                cells = frozenset((a, b, c) for a in A for b in B for c in C)
                if cells <= support:
                    boxes.append(cells)
    boolean_rank = minimum_box_cover(support, boxes)
    max_box = max(len(b) for b in boxes)
    assert boolean_rank == 4 and max_box == 1
    l4 = src["wave2_L4"]["objects"]["parity_fiber_tensor"]
    r8_row = next(r for r in src["wave4_R8"]["factorization_invariants"]["rows"]
                  if r["n"] == 3 and r["arity_bound_A"] == 1)
    assert l4["real_tensor_rank"]["exact"] == real_rank
    assert l4["boolean_rank"]["value"] == boolean_rank
    assert r8_row["beta_min"] == boolean_rank and r8_row["ord_min"] == 3
    return {
        "support": [list(t) for t in sorted(support)],
        "entries": entries,
        "flatten_matrix_x_vs_yz": flatten,
        "flatten_rank": flatten_rank,
        "real_rank": real_rank,
        "real_decomposition": "T = 1/2 (1,1)⊗(1,1)⊗(1,1) + 1/2 (1,-1)⊗(1,-1)⊗(1,-1)",
        "real_decomposition_verified": decomp_ok,
        "boolean_rank": boolean_rank,
        "boolean_box_count": len(boxes),
        "boolean_max_box_size": max_box,
        "l4_cross_check": {"real_rank": l4["real_tensor_rank"]["exact"],
                           "boolean_rank": l4["boolean_rank"]["value"]},
        "r8_parity_E3_beta_A1": r8_row["beta_min"],
    }


def build_tensor_factorization(src: dict) -> dict:
    r8 = src["wave4_R8"]
    r12 = src["wave5_R12"]
    cases = {}
    for m in range(2, 6):
        E = set(star_relation(m))
        S = list(range(m + 1))
        boxes = boxes_inside_relation(E, S, S)
        beta = minimum_box_cover(E, boxes)
        bp = minimum_box_partition(E, boxes)
        L1_unstratified = (m + 1) ** 2 - len(E)
        unrestricted = star_allocation(m, 1, 1)
        valid = []
        for r in range(1, m + 1):
            for s in range(1, m + 1):
                if r * s >= m:
                    valid.append(star_allocation(m, r, s))
        min_peak = min(v["peak"] for v in valid)
        min_total = min(v["total"] for v in valid)
        expected_peak = m + math.ceil(math.sqrt(m))
        expected_total = 2 * m + min(r + math.ceil(m / r) for r in range(1, m + 1))
        assert len(E) == 3 * m + 1
        assert beta == m and bp == m + 1 and L1_unstratified == m * (m - 1)
        assert unrestricted["valid_lossless"] is False
        assert unrestricted["peak"] == m + 1 and unrestricted["total"] == 2 * m + 2
        assert unrestricted["L1_cov"] == m - 1
        assert unrestricted["distinct_centre_pairs"] == 1
        assert unrestricted["nerve"]["components"] == 1
        assert unrestricted["nerve"]["H1_gf2"] == 0
        for v in valid:
            assert v["L1_cov"] == 0 and v["valid_lossless"] is True
            assert v["distinct_centre_pairs"] == m
            assert v["nerve"]["components"] == m and v["nerve"]["H1_gf2"] == 0
        assert min_peak == expected_peak and min_total == expected_total
        optimal = sorted(valid, key=lambda v: (v["peak"], v["total"], v["r"], v["s"]))[0]
        cases[str(m)] = {
            "m": m, "relation_size": len(E), "full_grid_size": (m + 1) ** 2,
            "beta": beta, "bp": bp, "L1_unstratified": L1_unstratified,
            "unrestricted": {
                k: unrestricted[k] for k in (
                    "r", "s", "rs", "valid_lossless", "row_count", "col_count",
                    "row_labels", "col_labels", "centre_pairs", "distinct_centre_pairs",
                    "peak", "total", "peak_premium", "total_premium",
                    "peak_state_counts", "L1_cov", "chart_losses",
                    "realized_cell_count", "box_cell_count", "nerve", "charts")},
            "lossless_min": {
                "peak": min_peak, "total": min_total,
                "peak_premium": min_peak - (m + 1),
                "total_premium": min_total - (2 * m + 2),
                "peak_formula": expected_peak, "total_formula": expected_total,
                "min_peak_allocations": [[v["r"], v["s"]] for v in valid if v["peak"] == min_peak],
                "min_total_allocations": [[v["r"], v["s"]] for v in valid if v["total"] == min_total],
            },
            "optimal_allocation": {"r": optimal["r"], "s": optimal["s"]},
            "valid_allocations": [{
                "r": v["r"], "s": v["s"], "rs": v["rs"],
                "peak": v["peak"], "total": v["total"],
                "peak_premium": v["peak_premium"], "total_premium": v["total_premium"],
                "L1_cov": v["L1_cov"], "nerve_components": v["nerve"]["components"],
                "nerve_H1_gf2": v["nerve"]["H1_gf2"],
            } for v in valid],
        }

    # R8 single-corner anchor recomputed from its stored 3-point relation.
    corner_rel = frozenset({(1, 1), (1, 2), (2, 1)})
    corner_S = [1, 2]
    corner_closure = join_closure_binary(corner_rel, corner_S, corner_S)
    corner_loss = len(corner_closure) - len(corner_rel)
    corner_ord = gluing_order_binary(corner_rel, corner_S, corner_S)
    corner_missing = [list(t) for t in sorted(corner_closure - corner_rel)]
    r8_corner = r8["factorization_invariants"]["single_corner_E5"]["A1_two_component"]
    assert len(corner_closure) == 4 and corner_loss == 1 and corner_ord == 2
    assert corner_missing == [[2, 2]] and r8_corner["missing_corner"] == [2, 2]
    assert r8_corner["box_closure_size"] == len(corner_closure)
    assert r8_corner["join_loss"] == corner_loss and r8_corner["ord"] == corner_ord
    # Canonical corner C_i = {(a0,ai),(ai,a0),(ai,ai)} missing the centre (0,0).
    canon_rel = frozenset({(0, 1), (1, 0), (1, 1)})
    canon_S = [0, 1]
    canon_closure = join_closure_binary(canon_rel, canon_S, canon_S)
    assert len(canon_closure) == 4 and len(canon_closure - canon_rel) == 1
    assert gluing_order_binary(canon_rel, canon_S, canon_S) == 2
    # R8 parity E_3 anchors.
    parity3 = {(x, y, z) for x, y, z in itertools.product((0, 1), repeat=3) if (x + y + z) % 2 == 0}
    parity3_loss = 8 - len(parity3)
    r8_parity_loss = r8["cohomology_vs_join_defect"]["join_loss_examples"]["parity_E3_k3"]["join_loss"]
    assert parity3_loss == r8_parity_loss == 4
    r8_premium_seq = r8["lossless_premium"]["complete_availability_family"]["premium_sequence"]
    assert r8_premium_seq == [0, 2, 3, 4, 10, 12, 14, 16]

    # R12 operational-class anchors (different declared class from static E_m).
    rp = r12["round34_positive_premium"]
    r3 = r12["exhaustive_R3_A1"]
    r4 = r12["exhaustive_R4_grid_A1"]
    wr = r12["round34_witness_replay"]
    assert rp["min_peak_unrestricted"] == 3 and rp["min_peak_lossless"] == 6 and rp["peak_premium"] == 3
    assert rp["min_total_unrestricted"] == 6 and rp["min_total_lossless"] == 9 and rp["total_premium"] == 3
    assert rp["matches"] is True
    assert r3["n_specs"] == 576 and r3["n_feasible"] == 72
    assert r3["premium_peak_distribution"] == {"0": 72}
    assert r3["max_raw_join_loss"] == 0 and r3["box_nerve_H1_distribution"] == {"0": 72}
    assert r4["n_specs"] == 256 and r4["n_feasible"] == 24
    assert r4["premium_peak_distribution"] == {"0": 24} and r4["max_raw_join_loss"] == 0
    assert wr["raw_join_loss"] == 1 and wr["conflict_order_rho"] == 3
    assert wr["box_nerve_H1_gf2"] == 0 and wr["reachable_pairs"] == 9

    return {
        "definition": "E_m = {(a0,a0)} ∪ ⋃_{i=1..m}{(a0,ai),(ai,a0),(ai,ai)} on {a0..am}×{a0..am}; |E_m| = 3m+1.",
        "factorization_note": "beta, bp, L1 and the premium are relative to the declared two-component factorization E ⊆ S1 × S2 (rows × columns). Merging the two components into one coordinate makes E_m a single unary box (beta=bp=1, L1=0, premium 0). The star-of-corners premium is a static charted-refinement result (T8 Theorem 3): hidden copies split the observed centre role; it is not the R12 operational all-shared-action transition/mask class.",
        "class_note": "Static charted-refinement class: observable relation E_m fixed, chart count Q=m, hidden state/role duplication permitted. Unrestricted baseline uses identity roles (r=s=1, Q=m, peak m+1, total 2m+2). Lossless Q=m requires centre-copy counts (r,s) with rs>=m; peak=m+max(r,s), total=2m+r+s. Allowing Q=m+1 fixed-role disjoint boxes collapses the premium to 0.",
        "m_values": [2, 3, 4, 5],
        "cases": cases,
        "parity_tensor": build_parity_tensor_ranks(src),
        "r8_cross_check": {
            "corner_relation": [list(t) for t in sorted(corner_rel)],
            "recomputed_box_closure": len(corner_closure),
            "recomputed_join_loss": corner_loss,
            "recomputed_ord": corner_ord,
            "recomputed_missing_corner": [list(t) for t in corner_missing],
            "r8_stored": {
                "box_closure_size": r8_corner["box_closure_size"],
                "join_loss": r8_corner["join_loss"],
                "ord": r8_corner["ord"],
                "missing_corner": r8_corner["missing_corner"],
            },
            "canonical_corner_missing_centre": [list(t) for t in sorted(canon_closure - canon_rel)],
            "parity_E3_unstratified_join_loss": parity3_loss,
            "r8_parity_E3_join_loss": r8_parity_loss,
            "r8_complete_availability_premium_sequence": r8_premium_seq,
            "note": "R8 complete-availability family (m charts, m states per side, all states available in every chart) is a different incidence support-splitting family; its premium sequence m(ceil(sqrt(m))-1) is not the E_m sequence.",
        },
        "r12_operational_anchor": {
            "class_note": "R12 declared operational class: deterministic two-component all-shared-action transition/mask specs; not the static E_m class.",
            "round34_positive_premium": {
                "min_peak_unrestricted": rp["min_peak_unrestricted"],
                "min_peak_lossless": rp["min_peak_lossless"],
                "peak_premium": rp["peak_premium"],
                "min_total_unrestricted": rp["min_total_unrestricted"],
                "min_total_lossless": rp["min_total_lossless"],
                "total_premium": rp["total_premium"],
                "matches_certificate": rp["matches"],
            },
            "exhaustive_R3_A1": {
                "n_specs": r3["n_specs"], "n_feasible": r3["n_feasible"],
                "premium_peak_distribution": r3["premium_peak_distribution"],
                "max_raw_join_loss": r3["max_raw_join_loss"],
                "box_nerve_H1_distribution": r3["box_nerve_H1_distribution"],
            },
            "exhaustive_R4_grid_A1": {
                "n_specs": r4["n_specs"], "n_feasible": r4["n_feasible"],
                "premium_peak_distribution": r4["premium_peak_distribution"],
                "max_raw_join_loss": r4["max_raw_join_loss"],
            },
            "witness_replay": {
                "raw_join_loss": wr["raw_join_loss"],
                "conflict_order_rho": wr["conflict_order_rho"],
                "box_nerve_H1_gf2": wr["box_nerve_H1_gf2"],
                "reachable_pairs": wr["reachable_pairs"],
                "own_verifier_accepts": wr["own_verifier_accepts"],
            },
            "theorems": r12["theorems"],
        },
    }


# ---------------------------------------------------------------------------
# Panel 8: R3/R14 exact finite carriers, supplied vs reconstructed metrics
# ---------------------------------------------------------------------------

def g_adj_from_edges(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        if a == b:
            raise ValueError("self loop")
        adj[a].add(b)
        adj[b].add(a)
    return [sorted(s) for s in adj]


def g_edge_set(adj):
    return {(min(u, v), max(u, v)) for u in range(len(adj)) for v in adj[u]}


def g_is_connected(adj):
    n = len(adj)
    if n == 0:
        return True
    seen = {0}
    dq = deque([0])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                dq.append(v)
    return len(seen) == n


def g_torus(L):
    edges = set()
    for r in range(L):
        for c in range(L):
            u = r * L + c
            for dr, dc in ((1, 0), (0, 1)):
                v = ((r + dr) % L) * L + (c + dc) % L
                if u != v:
                    edges.add((min(u, v), max(u, v)))
    return g_adj_from_edges(L * L, edges)


def g_cycle(n):
    return g_adj_from_edges(n, {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)})


def g_path(n):
    return g_adj_from_edges(n, [(i, i + 1) for i in range(n - 1)])


def g_binary_tree(n):
    return g_adj_from_edges(n, [(i, (i - 1) // 2) for i in range(1, n)])


def g_random_regular(n, d, seed):
    for attempt in range(3000):
        rng = random.Random(seed * 1009 + attempt * 9176 + 31)
        stubs = [v for v in range(n) for _ in range(d)]
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b:
                ok = False
                break
            e = (min(a, b), max(a, b))
            if e in edges:
                ok = False
                break
            edges.add(e)
        if ok:
            adj = g_adj_from_edges(n, edges)
            if g_is_connected(adj):
                return adj
    raise RuntimeError(f"random_regular failed n={n} d={d} seed={seed}")


def g_rewire_regular(adj, swaps, seed):
    n = len(adj)
    edges = g_edge_set(adj)
    rng = random.Random(seed)
    done, attempts = 0, 0
    while done < swaps and attempts < swaps * 80:
        attempts += 1
        if len(edges) < 2:
            break
        e1, e2 = rng.sample(sorted(edges), 2)
        if e1[0] in e2 or e1[1] in e2:
            continue
        a, b = e1
        c, d = e2
        if rng.random() < 0.5:
            c, d = d, c
        n1 = (min(a, c), max(a, c))
        n2 = (min(b, d), max(b, d))
        if n1[0] == n1[1] or n2[0] == n2[1] or n1 in edges or n2 in edges:
            continue
        trial = set(edges)
        trial.discard(e1)
        trial.discard(e2)
        trial.add(n1)
        trial.add(n2)
        tadj = g_adj_from_edges(n, trial)
        if g_is_connected(tadj):
            edges = trial
            done += 1
    return g_adj_from_edges(n, edges)


def g_all_distances(adj):
    n = len(adj)
    D = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        dq = deque([s])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1
                    dq.append(v)
        D.append(d)
    return D


def g_diameter_stats(D):
    n = len(D)
    ecc = [max(row) for row in D]
    finite = [x for row in D for x in row]
    return {"diameter": max(ecc), "radius": min(ecc),
            "mean_distance": round(sum(finite) / len(finite), 4)}


def g_volume_profile(D, radii=(0, 1, 2, 3, 4)):
    out = {}
    for r in radii:
        sizes = [sum(1 for u in range(len(D)) if D[c][u] <= r) for c in range(len(D))]
        out[str(r)] = {"mean": round(sum(sizes) / len(sizes), 4),
                       "min": min(sizes), "max": max(sizes)}
    return out


def g_ball_from_dist(D, center, r):
    return {u for u in range(len(D)) if D[center][u] <= r}


def g_greedy_cover_upper(D, center, r):
    n = len(D)
    target = g_ball_from_dist(D, center, 2 * r)
    uncovered = set(target)
    count = 0
    while uncovered:
        best = max(range(n), key=lambda x: (len(uncovered & g_ball_from_dist(D, x, r)), -x))
        uncovered -= g_ball_from_dist(D, best, r)
        count += 1
    return count


def g_packing_lower(D, center, r):
    target = sorted(g_ball_from_dist(D, center, 2 * r))
    pack = []
    for x in target:
        if all(D[x][y] > 2 * r for y in pack):
            pack.append(x)
    return len(pack)


def g_doubling_bounds(D, r):
    ups = [g_greedy_cover_upper(D, c, r) for c in range(len(D))]
    lows = [g_packing_lower(D, c, r) for c in range(len(D))]
    return {"scale_r": r,
            "cover_greedy_max": max(ups),
            "cover_greedy_mean": round(sum(ups) / len(ups), 4),
            "packing_lower_max": max(lows),
            "packing_lower_mean": round(sum(lows) / len(lows), 4)}


def g_components_after_removal(adj, removed):
    n = len(adj)
    seen = set(removed)
    sizes = []
    for s in range(n):
        if s in seen:
            continue
        seen.add(s)
        dq = deque([s])
        sz = 0
        while dq:
            u = dq.popleft()
            sz += 1
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    dq.append(v)
        sizes.append(sz)
    return sizes


def g_balanced_after(adj, removed, beta=2.0 / 3.0):
    return all(sz <= beta * len(adj) for sz in g_components_after_removal(adj, removed))


def g_bfs_cut_upper(adj, D, beta=2.0 / 3.0):
    n = len(adj)
    best = None
    for root in range(n):
        maxd = max(D[root])
        for r in range(0, maxd):
            S = {u for u in range(n) if D[root][u] <= r}
            if len(S) < n and g_balanced_after(adj, S, beta):
                best = len(S) if best is None else min(best, len(S))
            L = {u for u in range(n) if D[root][u] == r}
            if L and len(L) < n and g_balanced_after(adj, L, beta):
                best = len(L) if best is None else min(best, len(L))
    return best


def g_separator_metrics(adj, D, beta=2.0 / 3.0, max_k=3):
    n = len(adj)
    found = None
    for k in range(0, max_k + 1):
        for comb in itertools.combinations(range(n), k):
            if g_balanced_after(adj, set(comb), beta):
                found = list(comb)
                break
        if found is not None:
            break
    upper = g_bfs_cut_upper(adj, D, beta)
    if found is not None:
        return {"beta": round(beta, 6), "exact": True, "value": len(found),
                "example_removed": found}
    return {"beta": round(beta, 6), "exact": False, "lower_bound": max_k + 1,
            "upper_bound_bfs_cut": upper}


def g_growth_proxies(adj, D):
    n = len(adj)
    diameter = max(max(row) for row in D)
    mean_ball = []
    for h in range(diameter + 1):
        sizes = [sum(1 for d in row if d <= h) for row in D]
        mean_ball.append(round(sum(sizes) / n, 6))
    shell = [round(mean_ball[h] - mean_ball[h - 1], 6) for h in range(1, diameter + 1)]
    pts = [(h, mean_ball[h]) for h in range(1, diameter + 1)
           if 1.5 <= mean_ball[h] <= 0.5 * n]
    slope = None
    used = []
    if len(pts) >= 2:
        xs = [math.log(p[0]) for p in pts]
        ys = [math.log(p[1]) for p in pts]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = sum((x - mx) ** 2 for x in xs)
        if den > 0:
            slope = round(num / den, 6)
        used = [p[0] for p in pts]
    return {"mean_ball_size_by_radius": mean_ball,
            "mean_shell_size_by_radius": shell,
            "pre_saturation_radii": used,
            "growth_exponent_proxy": slope}


def g_live_check(adj, D, center, R):
    """Interactive ball readout + per-centre doubling bounds (R14 convention)."""
    n = len(adj)
    target = {u for u in range(n) if D[center][u] <= R}
    shell = len(target) - len({u for u in range(n) if D[center][u] <= max(0, R - 1)}) if R > 0 else 1
    if R == 0:
        return {"radius": 0, "ball_size": 1, "shell_size": 1, "half_radius": 0,
                "packing_lower": 1, "greedy_upper": 1, "exact": True}
    h = R // 2
    if h == 0:
        return {"radius": R, "ball_size": len(target), "shell_size": shell,
                "half_radius": 0, "packing_lower": len(target),
                "greedy_upper": len(target), "exact": True}
    uncovered = set(target)
    count = 0
    while uncovered:
        best = max(range(n), key=lambda x: (sum(1 for u in uncovered if D[x][u] <= h), -x))
        uncovered = {u for u in uncovered if D[best][u] > h}
        count += 1
    pack = []
    for x in sorted(target):
        if all(D[x][y] > 2 * h for y in pack):
            pack.append(x)
    return {"radius": R, "ball_size": len(target), "shell_size": shell,
            "half_radius": h, "packing_lower": len(pack), "greedy_upper": count,
            "exact": len(pack) == count}


def compress_degree_sequence(seq):
    counts = Counter(seq)
    return ", ".join(f"{d}×{counts[d]}" for d in sorted(counts, reverse=True))


def build_geometry(src: dict) -> dict:
    r3 = src["wave3_R3"]
    r14 = src["wave5_R14"]
    r14_main = r14["main_carriers"]
    r3_main = {m["name"]: m for m in r3["main_families"] if "graph" in m}

    defs = [
        ("torus_6x6", "6×6 torus (C6×C6)", "torus_grid", g_torus(6),
         "R14 main_carriers.torus_6x6; adjacency identical to R3 grid_6x6_torus"),
        ("rewired_torus_6x6", "6×6 torus, 72 degree-preserving swaps (seed 1440)", "matrix",
         g_rewire_regular(g_torus(6), 72, 1440),
         "R14 main_carriers.rewired_torus_6x6; same 4^36 degree sequence as torus")
        ,
        ("cycle_36", "cycle C36", "cycle", g_cycle(36),
         "R14 main_carriers.cycle_36; adjacency identical to R3 cycle_36"),
        ("path_36", "path P36", "path", g_path(36),
         "R14 main_carriers.path_36; adjacency identical to R3 path_36"),
        ("binary_tree_heap_36", "complete array-heap binary tree on 36 vertices", "tree",
         g_binary_tree(36),
         "R14 main_carriers.binary_tree_heap_36; adjacency identical to R3 tree_36"),
        ("random_4regular_36", "random 4-regular (stub matching, seed 1436)", "matrix",
         g_random_regular(36, 4, 1436),
         "R14 main_carriers.random_4regular_36; R3 r0 is a different seed instance"),
    ]
    r3_name_map = {
        "torus_6x6": "grid_6x6_torus",
        "cycle_36": "cycle_36",
        "path_36": "path_36",
        "binary_tree_heap_36": "tree_36",
    }
    carriers = {}
    for cid, label, layout, adj, source in defs:
        n = len(adj)
        D = g_all_distances(adj)
        ref = r14_main[cid]
        degree_list = sorted((len(x) for x in adj), reverse=True)
        degree_seq = "".join(str(d) for d in degree_list)
        edges = sum(len(x) for x in adj) // 2
        assert degree_seq == ref["degrees"]["degree_sequence"]
        assert max(degree_list) == ref["degrees"]["max_degree"]
        assert min(degree_list) == ref["degrees"]["min_degree"]
        stats = g_diameter_stats(D)
        assert stats == ref["diameter_stats"]
        vol = g_volume_profile(D)
        assert vol == ref["volume_profile"]
        doubling = {"r1": g_doubling_bounds(D, 1), "r2": g_doubling_bounds(D, 2)}
        assert doubling == ref["doubling"]
        separator = g_separator_metrics(adj, D, max_k=3)
        assert separator == ref["balanced_separator_beta_2over3"]
        growth = g_growth_proxies(adj, D)
        diameter = stats["diameter"]
        ball_min, ball_max = [], []
        for R in range(diameter + 1):
            sizes = [sum(1 for u in range(n) if D[c][u] <= R) for c in range(n)]
            ball_min.append(min(sizes))
            ball_max.append(max(sizes))
        for R in range(5):
            assert round(growth["mean_ball_size_by_radius"][R], 4) == vol[str(R)]["mean"]
        ecc = [max(row) for row in D]
        r3rec = {"exact_same_graph": False,
                 "note": "R3 main_families stores a different exact seed instance for this construction method; its R3 metrics are listed in r3_reference."}
        r3_growth = None
        if cid in r3_name_map:
            r3m = r3_main[r3_name_map[cid]]
            g3 = r3m["graph"]
            assert g3["n"] == n and g3["edges"] == edges
            assert g3["degree_sequence"] == degree_list
            assert g3["diameter"] == diameter and g3["radius"] == stats["radius"]
            assert g3["growth"]["mean_ball_size_by_radius"] == growth["mean_ball_size_by_radius"]
            assert g3["growth"]["mean_shell_size_by_radius"] == growth["mean_shell_size_by_radius"]
            assert g3["growth"]["growth_exponent_proxy"] == growth["growth_exponent_proxy"]
            ev = r3m["evaluation"]
            obs = r3m["observer"]
            r3rec = {
                "exact_same_graph": True,
                "r3_name": r3_name_map[cid],
                "target_class": r3m["target_class"],
                "predicted_class": ev["predicted_class"],
                "edge_f1": ev["edge_recovery"]["edge_f1"],
                "edge_precision": ev["edge_recovery"]["edge_precision"],
                "edge_recall": ev["edge_recovery"]["edge_recall"],
                "predicted_overlap_edges": ev["edge_recovery"]["predicted_overlap_edges"],
                "true_edges": ev["edge_recovery"]["true_edges"],
                "true_positives": ev["edge_recovery"]["true_positives"],
                "graded_rank_reconstruction": obs["graded_rank_reconstruction"],
                "stationary_overlap_signature": ev["stationary_overlap_signature"],
                "recovered_max_fanin": ev["recovered_max_fanin"],
                "overlap_edges": obs["overlap_signatures"][0]["overlap_edges"],
                "growth_exponent_proxy": g3["growth"]["growth_exponent_proxy"],
                "r3_separator": g3["balanced_separator"],
                "defect_events_parity": r3m["rules"]["parity"]["defects"]["defect_events"],
            }
            r3_growth = g3["growth"]
        spot = [g_live_check(adj, D, 0, R) for R in range(0, min(4, diameter) + 1)]
        repair = ref["repair"]
        accum = ref["accumulation"]
        code = ref["code"]
        eff = ref["effective_dependence"]
        assert repair["pass"] is True and repair["max_heal_time"] == 3 and repair["n_failures"] == 0
        assert code["pass"] is True and code["exact_min_distance"] == 4
        assert accum["pass"] is True and accum["write_growth_persists"] is True
        assert accum["endogenous_growth_claimed"] is False
        assert eff["mean_local_effective_slots"] == 1.0
        carriers[cid] = {
            "id": cid, "label": label, "source": source, "layout": layout,
            "n": n, "edges": edges, "adj": adj,
            "degree_sequence": degree_seq,
            "degree_sequence_list": degree_list,
            "degree_summary": compress_degree_sequence(degree_list),
            "min_degree": min(degree_list), "max_degree": max(degree_list),
            "diameter": diameter, "radius": stats["radius"],
            "mean_distance": stats["mean_distance"],
            "eccentricities": ecc,
            "radius_vertices": [i for i, e in enumerate(ecc) if e == stats["radius"]],
            "ball_mean_by_radius": growth["mean_ball_size_by_radius"],
            "ball_min_by_radius": ball_min,
            "ball_max_by_radius": ball_max,
            "shell_mean_by_radius": growth["mean_shell_size_by_radius"],
            "pre_saturation_radii": growth["pre_saturation_radii"],
            "growth_exponent_proxy": growth["growth_exponent_proxy"],
            "doubling_r14": doubling,
            "separator_r14": separator,
            "frontier_r2": ref["frontier_ball_r2"],
            "repair": {k: repair[k] for k in (
                "pass", "n_deletion_sets_tested", "max_heal_time", "n_failures",
                "deletions_needing_3_epochs", "exhaustive_all_del_u3")},
            "code": {k: code[k] for k in (
                "pass", "exact_min_distance", "exact_distance_enumerated",
                "code_size", "length_support", "erasure_correction_f_verified")},
            "accumulation": {
                "n_blocks_capacity": accum["n_blocks_capacity"],
                "record_bits": accum["record_bits"],
                "supplied_write_growth": accum["supplied_write_growth"],
                "write_growth_persists": accum["write_growth_persists"],
                "endogenous_growth_claimed": accum["endogenous_growth_claimed"],
                "fixed_fabric_config_ceiling": accum["fixed_fabric_config_ceiling"],
                "pass": accum["pass"],
            },
            "effective_dependence": {
                "mean_local_effective_slots": eff["mean_local_effective_slots"],
                "local_effective_influence_sets": eff["local_effective_influence_sets"],
                "syntactic_cone_radius3": eff["syntactic_cone_radius3"],
                "pass": eff["pass"],
            },
            "conditional_bounds": ref["conditional_bounds"],
            "r3_reconstruction": r3rec,
            "spot_checks_center0": spot,
        }

    # R3 exact reference table (all R3 main graph instances used for cross-check).
    r3_ref_names = ["path_36", "cycle_36", "grid_6x6_torus", "tree_36",
                    "random_4reg_36_r0", "rewired_grid_36_r0"]
    r3_reference = []
    for name in r3_ref_names:
        m = r3_main[name]
        g = m["graph"]
        ev = m["evaluation"]
        bs = g["doubling"]["by_scale"]
        r3_reference.append({
            "name": name,
            "n": g["n"], "edges": g["edges"],
            "degree_summary": compress_degree_sequence(g["degree_sequence"]),
            "diameter": g["diameter"], "radius": g["radius"],
            "ball_r2_mean": g["growth"]["mean_ball_size_by_radius"][2],
            "growth_exponent_proxy": g["growth"]["growth_exponent_proxy"],
            "separator_r3": g["balanced_separator"],
            "doubling_R1_max_cover": bs[0]["max_cover"],
            "doubling_R2_max_cover": bs[1]["max_cover"],
            "observer_target_class": m["target_class"],
            "observer_predicted_class": ev["predicted_class"],
            "edge_f1": ev["edge_recovery"]["edge_f1"],
            "edge_precision": ev["edge_recovery"]["edge_precision"],
            "edge_recall": ev["edge_recovery"]["edge_recall"],
            "predicted_overlap_edges": ev["edge_recovery"]["predicted_overlap_edges"],
            "true_edges": ev["edge_recovery"]["true_edges"],
            "graded_rank_reconstruction": m["observer"]["graded_rank_reconstruction"],
            "defect_events_parity": m["rules"]["parity"]["defects"]["defect_events"],
        })

    # R14 boundary/correction controls and non-forcing summary.
    assert r14["independent_checks"]["all_passed"] is True
    for key in ("same_rule_hash_all_carriers", "metrics_vary_across_same_rule_carriers",
                "grid_and_rewired_same_degrees_different_metrics", "all_main_repairs_pass",
                "all_main_code_pass", "all_main_accumulation_pass",
                "all_main_effective_dependence_pass", "all_exact_small_repairs_pass",
                "q4_exact_doubling_and_separator", "p4_trace_exact"):
        assert r14["independent_checks"]["checks"][key] is True, key
    tor, rew = carriers["torus_6x6"], carriers["rewired_torus_6x6"]
    assert tor["degree_sequence"] == rew["degree_sequence"] == "4" * 36
    assert tor["diameter"] == 6 and rew["diameter"] == 5
    assert tor["ball_mean_by_radius"][2] == 13.0 and round(rew["ball_mean_by_radius"][2], 4) == 15.7222
    assert tor["doubling_r14"]["r1"]["cover_greedy_max"] == 4
    assert rew["doubling_r14"]["r1"]["cover_greedy_max"] == 7
    assert tor["separator_r14"]["lower_bound"] == 4 and tor["separator_r14"]["upper_bound_bfs_cut"] == 8
    assert rew["separator_r14"]["lower_bound"] == 4 and rew["separator_r14"]["upper_bound_bfs_cut"] == 8
    assert tor["repair"]["pass"] is True and rew["repair"]["pass"] is True

    r14_main_names = list(r14_main.keys())
    assert r14_main_names == ["torus_6x6", "cycle_36", "path_36", "binary_tree_heap_36",
                              "random_4regular_36", "rewired_torus_6x6"]
    # R3 boundary control: 4x4 torus is exactly Q4 and the classifier misses it.
    r3_q4_check = r3["checks"]["c4_torus_equals_q4"]
    r3_q4_obs = next(c for c in r3["exact_small_controls"] if c["name"] == "grid_4x4_torus")
    assert r3_q4_check["bijection"] is True and r3_q4_check["edges_preserved"] is True
    assert r3_q4_obs["evaluation"]["predicted_class"] == "low_diameter"
    assert r3_q4_obs["target_class"] == "2d_grid"
    assert r3_q4_obs["evaluation"]["edge_recovery"]["edge_f1"] == 0.571429

    return {
        "definition": "Exact finite carriers from R14 main_carriers (N=36); the torus, cycle, path and heap-tree adjacency lists are identical to R3 main_families. Metrics are recomputed in the generator from the adjacency lists and asserted against R14 (and R3 where the graph is identical).",
        "supplied_vs_reconstructed": "Supplied: carrier graph G=(V,E) and its graph metric (degree sequence, diameter, BFS balls, shell growth, doubling cover bounds, balanced separators, frontier). Reconstructed/behavioral: R3 anonymous observer overlap graph from shuffled causal templates (target/predicted topology class, edge F1, graded rank); R14 local effective dependence, repair, code and accumulation behavior under the single uniform rule. Supplied metrics are not derived from behavior.",
        "carrier_ids": [d[0] for d in defs],
        "carriers": carriers,
        "r3_reference": r3_reference,
        "r3_boundary_controls": {
            "c4_torus_equals_q4": {"bijection": r3_q4_check["bijection"],
                                    "edges_preserved": r3_q4_check["edges_preserved"],
                                    "statement": r3_q4_check["statement"]},
            "grid_4x4_torus_observer": {
                "target_class": r3_q4_obs["target_class"],
                "predicted_class": r3_q4_obs["evaluation"]["predicted_class"],
                "edge_f1": r3_q4_obs["evaluation"]["edge_recovery"]["edge_f1"],
                "edge_precision": r3_q4_obs["evaluation"]["edge_recovery"]["edge_precision"],
                "edge_recall": r3_q4_obs["evaluation"]["edge_recovery"]["edge_recall"],
                "note": "R3 boundary miss: C4×C4 torus is exactly Q4 (low-diameter 4-cube) so the declared observer classifies it low_diameter, not 2d_grid.",
            },
            "p4_heal_trace": r14["exact_controls"]["P4_heal_trace"],
        },
        "rule": {
            "name": r14["rule"]["name"],
            "description": r14["rule"]["description"],
            "states": r14["rule"]["states"],
            "alphabet_size": r14["rule"]["alphabet_size"],
            "bits_per_event": r14["rule"]["bits_per_event"],
            "max_degree_budget": r14["rule"]["max_degree_budget"],
            "closed_neighbourhood_arity": r14["rule"]["closed_neighbourhood_arity"],
            "truth_table_entries": r14["rule"]["truth_table_entries"],
            "truth_table_sha256": r14["rule"]["truth_table_sha256"],
            "symmetric_in_neighbour_slots": r14["rule"]["symmetric_in_neighbour_slots"],
            "bits_persist_lemma": r14["rule"]["bits_persist_lemma"],
            "inert_never_copies_lemma": r14["rule"]["inert_never_copies_lemma"],
        },
        "budget": r14["budget"],
        "non_forcing": {
            "n_carriers": len(defs),
            "same_rule_hash_all_carriers": r14["independent_checks"]["checks"]["same_rule_hash_all_carriers"],
            "all_repairs_pass": r14["independent_checks"]["checks"]["all_main_repairs_pass"],
            "all_code_pass": r14["independent_checks"]["checks"]["all_main_code_pass"],
            "all_accumulation_pass": r14["independent_checks"]["checks"]["all_main_accumulation_pass"],
            "all_effective_dependence_pass": r14["independent_checks"]["checks"]["all_main_effective_dependence_pass"],
            "all_conditional_bounds_pass": r14["independent_checks"]["checks"]["all_main_bounds_pass"],
            "all_local_effective_sets_singleton": r14["independent_checks"]["checks"]["all_main_local_eff_sets_singleton_own_slot"],
            "diameter_range": [min(c["diameter"] for c in carriers.values()),
                               max(c["diameter"] for c in carriers.values())],
            "ball_r2_mean_range": [min(c["ball_mean_by_radius"][2] for c in carriers.values()),
                                   max(c["ball_mean_by_radius"][2] for c in carriers.values())],
            "syntactic_cone_r3_mean_range": [
                min(c["effective_dependence"]["syntactic_cone_radius3"]["mean"] for c in carriers.values()),
                max(c["effective_dependence"]["syntactic_cone_radius3"]["mean"] for c in carriers.values())],
            "max_heal_times": sorted({c["repair"]["max_heal_time"] for c in carriers.values()}),
            "accumulation_capacities": {cid: c["accumulation"]["n_blocks_capacity"]
                                         for cid, c in carriers.items()},
            "local_effective_slots": sorted({c["effective_dependence"]["mean_local_effective_slots"]
                                             for c in carriers.values()}),
            "size_series": r14["size_series"],
        },
        "torus_vs_rewired": {
            "degree_sequence_shared": tor["degree_sequence"],
            "torus_diameter": tor["diameter"],
            "rewired_diameter": rew["diameter"],
            "torus_ball_r2_mean": tor["ball_mean_by_radius"][2],
            "rewired_ball_r2_mean": rew["ball_mean_by_radius"][2],
            "torus_doubling_r1": tor["doubling_r14"]["r1"],
            "rewired_doubling_r1": rew["doubling_r14"]["r1"],
            "torus_separator": tor["separator_r14"],
            "rewired_separator": rew["separator_r14"],
            "torus_frontier_r2": tor["frontier_r2"],
            "rewired_frontier_r2": rew["frontier_r2"],
            "torus_syntactic_cone_r3": tor["effective_dependence"]["syntactic_cone_radius3"],
            "rewired_syntactic_cone_r3": rew["effective_dependence"]["syntactic_cone_radius3"],
            "torus_repair_pass": tor["repair"]["pass"],
            "rewired_repair_pass": rew["repair"]["pass"],
            "torus_accumulation_capacity": tor["accumulation"]["n_blocks_capacity"],
            "rewired_accumulation_capacity": rew["accumulation"]["n_blocks_capacity"],
            "r3_torus_diameter": r3_main["grid_6x6_torus"]["graph"]["diameter"],
            "r3_rewired_r0_diameter": r3_main["rewired_grid_36_r0"]["graph"]["diameter"],
            "r3_torus_edge_f1": r3_main["grid_6x6_torus"]["evaluation"]["edge_recovery"]["edge_f1"],
            "r3_rewired_r0_edge_f1": r3_main["rewired_grid_36_r0"]["evaluation"]["edge_recovery"]["edge_f1"],
        },
    }


# ---------------------------------------------------------------------------
# Build embedded dataset
# ---------------------------------------------------------------------------

def build_data() -> dict:
    src, hashes = load_sources()
    l1, l2, l4, l6, r1, r6 = (src[k] for k in
        ("wave2_L1", "wave2_L2", "wave2_L4", "wave2_L6", "wave3_R1", "wave3_R6"))

    ca_families = []
    for name in ("rule90", "rule110", "life", "block_cnot", "radius4_1d_template"):
        o = l1["order_invariants"][name]["anonymous"]
        r = l1["reconstruction"][name]
        d = r["recovered_dimension_estimate"]
        ca_families.append({
            "name": name,
            "n_events": o["n_events"], "height": o["height"], "rank_levels": o["rank_levels"],
            "graded": o["graded"], "dimension_estimate": d["dimension_estimate"],
            "dimension_H": d["H"], "shell_counts": d["shell_counts"],
            "in_degree_hist": o["in_degree_hist"],
            "overlap_cycle_reconstruction": r["overlap_cycle_reconstruction"],
            "temporal_arrow": r["recovered_temporal_direction_from_local_determinism"],
        })
    nid = l1["non_identifiability"]
    l1_summary = {
        "families": ca_families,
        "rule90_rule110": {
            "identical_template_edge_set": nid["causal_graph_ignores_rule"]["identical_template_edge_set"],
            "template_edges_each": nid["causal_graph_ignores_rule"]["rule90_template_edges"],
            "wl_causal_rule90": nid["causal_graph_ignores_rule"]["wl_causal_only_rule90"],
            "wl_causal_rule110": nid["causal_graph_ignores_rule"]["wl_causal_only_rule110"],
            "state_wl_rule90": nid["causal_graph_ignores_rule"]["state_colored_wl_rule90"],
            "state_wl_rule110": nid["causal_graph_ignores_rule"]["state_colored_wl_rule110"],
        },
        "complement_gauge": {
            "isomorphic_with_state_complement": nid["complement_gauge_rule90_vs_rule165"]["isomorphism_with_state_complement"],
            "n_mapped": nid["complement_gauge_rule90_vs_rule165"]["isomorphism_with_state_complement"]["n_mapped"],
        },
        "bounded_diamond": {
            "widths": nid["bounded_access_circumference"]["widths"],
            "depth_h": nid["bounded_access_circumference"]["depth_h"],
            "diamond_events": nid["bounded_access_circumference"]["diamond_events"],
            "diamonds_equal": nid["bounded_access_circumference"]["diamonds_equal"],
        },
        "local_degree_9": {
            "life_dim": nid["local_degree_9_ambiguity"]["life_dimension_estimate"]["dimension_estimate"],
            "radius4_dim": nid["local_degree_9_ambiguity"]["radius4_dimension_estimate"]["dimension_estimate"],
        },
    }

    examples = []
    for name in ("diamond", "n_poset", "two_chains", "v_poset", "antichain2"):
        e = l2["examples"][name]
        inv = e["invariants"]
        examples.append({
            "name": name, "elements": e["elements"], "relations": e["relations"],
            "covers": e["covers"], "height": inv["height"], "width": inv["width"],
            "num_order_ideals": inv["num_order_ideals"],
            "num_linear_extensions": inv["num_linear_extensions"],
            "linear_extensions": inv["linear_extensions"],
            "strict_foliations": e["strict_layering_stats"]["num_foliations"],
            "cover_preserving_foliations": e["cover_preserving_layering_stats"]["num_foliations"],
            "maximal_antichains_not_cutset": inv["maximal_antichains_not_meeting_every_maximal_chain"],
            "strict_layers_sample": e["strict_layering_stats"]["foliations"][:4],
            "cover_preserving_layers": e["cover_preserving_layering_stats"]["foliations"],
        })
    fol = {
        "examples": examples,
        "diamond_retiming": l2["retiming"]["diamond"],
        "n_poset_hidden": l2["spurious_and_hidden"]["n_poset_hidden_extended_link"],
        "two_chains_spurious": l2["spurious_and_hidden"]["two_chains_spurious_synchronous_object"],
    }

    m = r1["metrics"]
    families = []
    for name, v in m["per_family"].items():
        families.append({
            "name": name, "role": v["role"], "n": v["n"],
            "composite_accepts": v["composite_accepts"],
            "slope_mean": v["slope_mean"], "h12_mean": v["h12_mean"],
            "I_inc_mean": v["I_inc_mean"], "C_ess_mean": v["C_ess_mean"],
            "bounded_novelty_pass": v["bounded_novelty_pass"],
            "bounded_learnability_pass": v["bounded_learnability_pass"],
            "bounded_g2_pass": v["bounded_g2_pass"],
            "ideal_novelty_pass": v["ideal_novelty_pass"],
            "ideal_learnability_pass": v["ideal_learnability_pass"],
        })
    scalars = []
    for sid, v in m["scalars"].items():
        scalars.append({
            "id": sid, "direction": v["direction"],
            "ba_dev": v["balanced_accuracy_dev"], "ba_confirm": v["balanced_accuracy_confirm"],
            "one_sided_separator": v["one_sided_separator"],
            "gadget_max_abs_delta": v["gadget_max_abs_delta"],
            "survives_controls_and_gadget": v["survives_controls_and_gadget"],
        })
    gen = {
        "n_examples": m["n_examples"],
        "n_seeds_per_family": r1["dataset"]["n_seeds_per_family"],
        "horizons": r1["dataset"]["horizons"],
        "families": families,
        "composite": {
            "definition": m["composite_certificate"]["definition"],
            "tpr": m["composite_certificate"]["true_positive_rate"],
            "tnr": m["composite_certificate"]["true_negative_rate"],
            "ba": m["composite_certificate"]["balanced_accuracy"],
            "ba_ci_low": m["composite_certificate"]["balanced_accuracy_ci_low"],
            "boundary_tower_accepts": m["composite_certificate"]["boundary_tower_accepts"],
        },
        "scalars": scalars,
        "verdicts": m["verdicts"],
        "scalar_refutations": m["scalar_refutations"],
        "blinding": r1["blinding_checks"]["metadata_classifier"],
        "hgen_f": {
            "positives": m["H_GEN_F"]["positives"],
            "support_thresholds_met": m["H_GEN_F"]["support_thresholds_met"],
            "sterile_checks": {
                k: v for k, v in m["H_GEN_F"]["checks"].items() if k.startswith("NEG-")
            } if "checks" in m["H_GEN_F"] else {},
        },
        "hgen_o": m["H_GEN_O"],
        "honest_misses": m["honest_misses"],
    }

    tri_src = l4["objects"]["parity_triangle"]
    tri = parity_network(3, [(0, 1, 0), (1, 2, 0), (0, 2, 1)])
    tri.update({
        "name": "parity_triangle",
        "description": tri_src["description"],
        "variables": tri_src["variables"],
        "global_section_count": tri_src["global_section_count"],
        "subset_join_counts": tri_src["constraint_subset_join_counts"],
        "strong_k_consistency": tri_src["strong_k_consistency"],
        "separation": tri_src["separator_rank_obstruction"],
        "gf2": {
            "coefficient_rank": tri_src["linear_system_GF2"]["coefficient_rank"],
            "augmented_rank": tri_src["linear_system_GF2"]["augmented_rank"],
            "consistent": tri_src["linear_system_GF2"]["consistent"],
            "cycle_sign_product_pm1": tri_src["linear_system_GF2"]["cycle_sign_product_pm1"],
        },
    })
    assert tri["global_count"] == tri_src["global_section_count"] == 0
    assert tri["per_edge_counts"] == [4, 4, 4]
    assert tri["per_pair_counts"] == {"0+1": 2, "0+2": 2, "1+2": 2}

    sq = parity_network(4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 0, 1)])
    assert sq["global_count"] == 2 and sq["per_edge_counts"] == [8, 8, 8, 8]
    sq.update({"name": "parity_square_positive_control"})

    k4_src = l4["objects"]["k4_3coloring"]
    k4 = k4_3coloring()
    k4.update({
        "name": "k4_3coloring",
        "description": k4_src["description"],
        "global_section_count": k4_src["global_section_count"],
        "strong_k_consistency": k4_src["strong_k_consistency"],
        "separation": k4_src["separator_rank_obstruction"],
        "cut_counts": {
            "chromatic_number": k4_src["cut_counts"]["chromatic_number"],
            "clique_number": k4_src["cut_counts"]["clique_number"],
            "num_edges": k4_src["cut_counts"]["num_edges"],
            "num_triangles": k4_src["cut_counts"]["num_triangles"],
            "every_one_edge_deleted_over_full_universe_count":
                k4_src["cut_counts"]["every_one_edge_deleted_over_full_universe_count"],
        },
    })
    jt = l4["objects"]["join_tree_positive_control"]
    pt = parity_tensor()
    pt_src = l4["objects"]["parity_fiber_tensor"]
    assert pt_src["real_tensor_rank"]["exact"] == pt["real_rank"]
    assert pt_src["boolean_rank"]["value"] == pt["boolean_rank"]
    conflict = {
        "parity_triangle": tri, "parity_square": sq, "k4": k4,
        "parity_tensor": pt,
        "join_tree": {
            "name": "join_tree_positive_control",
            "description": jt["description"],
            "variables": jt["variables"],
            "global_section_count": jt["global_section_count_bruteforce"],
            "dp_count": jt["join_tree_dp_count"],
            "max_separator_size": jt["separator_rank_obstruction"]["join_tree"]["max_separator_size"],
            "acyclic": jt["separator_rank_obstruction"]["hypergraph_acyclic_alpha"],
        },
    }

    l6g = l6["graph_fabric"]
    c36 = l6g["c3_c6_covering_pair"]
    ivp = l6["intervention_vs_passive"]
    obs6 = {
        "c3c6": {
            "passive_views_equal_depths": "0..14",
            "infinite_passive_views_equal": c36["infinite_passive_views_equal"],
            "view_depth_2": c36["C3_view_depth_2"],
            "C3_active_return_time": c36["C3_active_return_time"],
            "C6_active_return_time": c36["C6_active_return_time"],
            "passive_pairs_never_separated_count": len(l6g["never_separated_pairs"]),
            "single_lift_cut": ivp["intervention_single_lift_cut"],
            "fibre_symmetric_cut": {
                "views_equal_all_depths_0_to_8": ivp["control_fibre_symmetric_cut"]["views_equal_all_depths_0_to_8"],
                "conclusion": ivp["control_fibre_symmetric_cut"]["conclusion"],
            },
            "return_probe": ivp["intervention_return_probe"],
            "contrast": ivp["contrast_summary"],
        },
    }
    twins_src = r6["covering_fibration_twins"]
    twins = {
        "base": twins_src["base"],
        "sheet2": twins_src["twins"][0],
        "sheet3": twins_src["twins"][1],
        "fibres_2": twins_src["fibres_2"], "fibres_3": twins_src["fibres_3"],
        "different_geometry": twins_src["different_geometry"],
        "same_past_views": twins_src["cover_view_checks"][0]["all_views_equal_to_base"],
        "twisted_control": twins_src["negative_control_twisted_view_match"],
        "no_single_history": twins_src["no_single_history"],
        "conflict_hereditary": twins_src["twins"][0]["conflict_hereditary"],
    }

    ledger = [
        {"claim": "Rule-80 complete finite fabric", "status": "exact finite check",
         "detail": "117 events, 296 covers, modal background 0 (99 vs 18), one defect component of 18 events, width 2, height 9."},
        {"claim": "Two linked antichain foliations", "status": "exact finite check",
         "detail": "F1: 9 slices x 13; F2: 27 slices, sizes 2-7. Both order-preserving, antichain fibers, adjacent-linked, linear extensions."},
        {"claim": "Wave-3 generativity suite", "status": "exact finite window; honest misses preserved",
         "detail": "480 fabrics (12 families x 40 seeds). H-GEN-F supported; H-GEN-D refuted by scalar S8; H-GEN-O refuted but adaptation artifact; metadata blinding failed (BA 0.9938)."},
        {"claim": "Parity and K4 local-to-global obstructions", "status": "exact finite enumeration",
         "detail": "Triangle: pairwise consistent, 0/8 global. K4: 4-critical, strong 3-consistent, 0 proper 3-colorings. Controls: square 2/16; join tree 24 global sections."},
        {"claim": "C3/C6 covering observers and covariant conflict twins", "status": "exact finite views + symbolic covers",
         "detail": "Passive rooted views equal at all tested depths; active return probe 3 vs 6; 2-/3-sheet conflict covers share every rooted past view while event/configuration counts differ."},
        {"claim": "Star-of-corners tensor factorization (T8 static charted-refinement class)",
         "status": "exact recomputation + R8/R12 cross-checks",
         "detail": "m=2..5: |E_m|=7,10,13,16; beta=m, bp=m+1, unstratified L1=m(m-1); unrestricted Q=m peak m+1/total 2m+2 with chart-wise L1=m-1 and full-simplex nerve (H1=0); lossless hidden copies require rs>=m, L1=0, discrete nerve c=m (H1=0), min peak m+ceil(sqrt m), min total 2m+min_r(r+ceil(m/r)). Relative to declared two-component factorization; not the R12 operational class."},
        {"claim": "Reconstructed geometry on exact R3/R14 finite carriers",
         "status": "exact finite recomputation + T13-C non-forcing",
         "detail": "Six N=36 R14 carriers (four identical to R3); degree sequence, diameter, BFS ball/shell growth, R14 doubling bounds and separators recomputed from adjacency; all pass repair (max heal 3), code (distance 4), effective dependence (1 local slot vs syntactic cone 6.5-31.5) and accumulation. Torus vs rewired share 4^36 but diameter 6 vs 5, ball-r2 13 vs 15.7222, doubling-r1 4 vs 7. Supplied carrier/metric separated from R3 observer reconstruction and behavioral status."},
        {"claim": "Any physical spacetime, quantum, dimension, agency or novelty claim", "status": "not claimed",
         "detail": "Finite combinatorial data only; coordinates, colors, row grids, matrix and graph drawings are presentation; no CDN, network or external resources."},
    ]

    return {
        "schema": "computation_as_spacetime_R9_explorer_v2",
        "sources": hashes,
        "ca": {"rule80": build_rule80(), "l1": l1_summary},
        "foliations": fol,
        "generativity": gen,
        "conflict": conflict,
        "observer": {"c3c6": obs6["c3c6"], "twins": twins},
        "tensor_factorization": build_tensor_factorization(src),
        "geometry": build_geometry(src),
        "ledger": ledger,
    }


def generate(outdir: Path) -> Path:
    template = (HERE / "template.html").read_text(encoding="utf-8")
    data = build_data()
    payload = json.dumps(data, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    html = template.replace("__LAB_DATA__", payload)
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / "index.html"
    out.write_text(html, encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--outdir", default=str(HERE))
    args = ap.parse_args(argv)
    out = generate(Path(args.outdir))
    data = json.loads(out.read_text(encoding="utf-8").split(
        '<script id="lab-data" type="application/json">', 1)[1].split("</script>", 1)[0])
    print(f"wrote {out} ({out.stat().st_size} bytes); "
          f"CA events={data['ca']['rule80']['event_count']}, "
          f"families={len(data['generativity']['families'])}, "
          f"star_m={data['tensor_factorization']['m_values']}, "
          f"carriers={len(data['geometry']['carriers'])}, "
          f"sources={len(data['sources'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
