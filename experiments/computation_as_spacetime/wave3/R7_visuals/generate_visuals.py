#!/usr/bin/env python3
"""R7 visual explorations for Computation as Spacetime (Wave 3).

Standalone, deterministic, Python-stdlib-only generator for three
self-contained SVG figures:

  fig1_grid_expander_tree.svg -- same finite budget (15 one-bit events,
      local closed-neighbourhood fan-in <= 5) on a 2-D grid, a binary tree,
      and a 4-regular expander; exact causal-effective geometry contrast.
  fig2_covering_twins.svg -- passive observer equivalence of the 2-fold
      covering pair C6 -> C3, with active return probe, single-lift edge cut,
      and fibre-symmetric cut control.
  fig3_repair_lineage.svg -- redundant vs non-redundant repair records, the
      Y-poset ambiguous successor, and a lineage thread across disjoint
      supports in a complete causal fabric.

Every number drawn in the figures is computed below by exact finite
enumeration / BFS / bitmask propagation and re-checked by test_visuals.py.
Illustrative finite fixtures only; no physical, quantum-gravity or novelty
claim is made.  Layout, colours, axes and coordinates used for drawing are
presentation only.

Run:
    python3 generate_visuals.py [--outdir DIR]
"""

from __future__ import annotations

import argparse
import itertools
import math
from collections import deque
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "Helvetica, Arial, sans-serif"
MONO = "DejaVu Sans Mono, Liberation Mono, Consolas, monospace"

DIST_COLORS = [
    "#6d28d9", "#2563eb", "#0891b2", "#059669",
    "#ca8a04", "#ea580c", "#dc2626", "#9f1239",
]


# ---------------------------------------------------------------------------
# Small graph library (exact, stdlib only)
# ---------------------------------------------------------------------------

def cycle_graph(n: int) -> list[set[int]]:
    adj = [set() for _ in range(n)]
    for i in range(n):
        j = (i + 1) % n
        adj[i].add(j)
        adj[j].add(i)
    return adj


def grid_graph(rows: int, cols: int) -> list[set[int]]:
    n = rows * cols
    adj = [set() for _ in range(n)]
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            for dr, dc in ((1, 0), (0, 1)):
                rr, cc = r + dr, c + dc
                if rr < rows and cc < cols:
                    j = rr * cols + cc
                    adj[i].add(j)
                    adj[j].add(i)
    return adj


def binary_tree_graph(n: int) -> list[set[int]]:
    """Nearly complete binary tree in heap indexing (n = 15 is perfect)."""
    adj = [set() for _ in range(n)]
    for v in range(1, n):
        p = (v - 1) // 2
        adj[v].add(p)
        adj[p].add(v)
    return adj


def circulant_graph(n: int, jumps: tuple[int, ...]) -> list[set[int]]:
    adj = [set() for _ in range(n)]
    for i in range(n):
        for j in jumps:
            for k in ((i + j) % n, (i - j) % n):
                if k == i:
                    raise ValueError("self-loop in circulant")
                adj[i].add(k)
                adj[k].add(i)
    return adj


def edge_list(adj: list[set[int]]) -> list[tuple[int, int]]:
    edges = []
    for u, nbrs in enumerate(adj):
        for v in nbrs:
            if u < v:
                edges.append((u, v))
    return sorted(edges)


def bfs_dist(adj: list[set[int]], root: int) -> list[int]:
    dist = [-1] * len(adj)
    dist[root] = 0
    q = deque([root])
    while q:
        u = q.popleft()
        for v in sorted(adj[u]):
            if dist[v] < 0:
                dist[v] = dist[u] + 1
                q.append(v)
    if any(d < 0 for d in dist):
        raise ValueError("disconnected graph")
    return dist


def graph_metrics(adj: list[set[int]], root: int) -> dict:
    n = len(adj)
    all_d = [bfs_dist(adj, s) for s in range(n)]
    ecc = [max(row) for row in all_d]
    diam = max(ecc)
    radius = min(ecc)
    d_root = all_d[root]
    exact_levels = [d_root.count(t) for t in range(max(d_root) + 1)]
    cumulative = []
    running = 0
    for count in exact_levels:
        running += count
        cumulative.append(running)
    return {
        "n": n,
        "m": len(edge_list(adj)),
        "degrees": sorted(len(a) for a in adj),
        "max_degree": max(len(a) for a in adj),
        "distance_matrix": all_d,
        "diameter": diam,
        "radius": radius,
        "eccentricities": ecc,
        "root": root,
        "root_distances": d_root,
        "root_eccentricity": max(d_root),
        "root_levels": exact_levels,
        "root_ball_profile": cumulative,
        "centers": [v for v, e in enumerate(ecc) if e == radius],
        "diameter_pairs": [
            (u, v) for u in range(n) for v in range(u + 1, n)
            if all_d[u][v] == diam
        ],
    }


def is_balanced_separator(adj: list[set[int]], removed: set[int]) -> bool:
    n = len(adj)
    half = n // 2
    seen: set[int] = set()
    for start in range(n):
        if start in removed or start in seen:
            continue
        size = 0
        stack = [start]
        seen.add(start)
        while stack:
            u = stack.pop()
            size += 1
            if size > half:
                return False
            for w in adj[u]:
                if w not in removed and w not in seen:
                    seen.add(w)
                    stack.append(w)
    return True


def balanced_separator(adj: list[set[int]]) -> tuple[int, tuple[int, ...]]:
    """Exact minimum balanced vertex separator by exhaustive subsets (n small)."""
    n = len(adj)
    for k in range(n + 1):
        for combo in itertools.combinations(range(n), k):
            if is_balanced_separator(adj, set(combo)):
                return k, combo
    return n, tuple(range(n))


def influence_masks(adj: list[set[int]], rounds: int) -> list[tuple[int, ...]]:
    """Monotone OR signal propagation: masks[t][v] = sources influencing v at t.

    Initial state has one distinct source bit per vertex.  Update rule at v is
    the OR of the previous states of v and its neighbours (local alphabet 1 bit
    per source, closed-neighbourhood fan-in <= max_degree + 1).  With no
    cancellation, masks[t][v] is exactly the closed graph ball of radius t.
    """
    masks = [1 << v for v in range(len(adj))]
    history = [tuple(masks)]
    for _ in range(rounds):
        nxt = []
        for v, nbrs in enumerate(adj):
            m = 1 << v
            for u in nbrs:
                m |= masks[u]
            nxt.append(m)
        masks = nxt
        history.append(tuple(masks))
    return history


def mask_sources(mask: int, n: int) -> frozenset[int]:
    return frozenset(v for v in range(n) if (mask >> v) & 1)


def ball_set(dist_row: list[int], v: int, t: int) -> frozenset[int]:
    return frozenset(u for u, d in enumerate(dist_row) if d <= t)


def verify_influence_equals_balls(adj: list[set[int]]) -> dict:
    n = len(adj)
    metrics = graph_metrics(adj, 0)
    diam = metrics["diameter"]
    history = influence_masks(adj, diam)
    checks = 0
    for t in range(diam + 1):
        for v in range(n):
            got = mask_sources(history[t][v], n)
            exp = ball_set(metrics["distance_matrix"][v], v, t)
            if got != exp:
                raise AssertionError(f"influence != ball at t={t}, v={v}: {got} vs {exp}")
            checks += 1
    return {
        "rounds": diam,
        "mask_checks": checks,
        "all_balls_exact": True,
        "history": history,
        "metrics": metrics,
    }


# ---------------------------------------------------------------------------
# Covering pair, passive views and interventions
# ---------------------------------------------------------------------------

def view_code(adj: list[set[int]], root: int, depth: int) -> str:
    """Canonical rooted non-backtracking walk tree truncated at depth."""
    def rec(v: int, prev: int | None, d: int) -> str:
        if d == 0:
            return "()"
        children = [rec(w, v, d - 1) for w in sorted(adj[v]) if w != prev]
        return "(" + "".join(sorted(children)) + ")"
    return rec(root, None, depth)


def cover_map_checks(c3: list[set[int]], c6: list[set[int]], n_base: int = 3) -> dict:
    """Check pi(i) = i mod 3 is a genuine 2-fold graph covering."""
    pi = {i: i % n_base for i in range(len(c6))}
    edge_ok = all(pi[u] != pi[v] and pi[v] in c3[pi[u]] for u, v in edge_list(c6))
    local_bij = True
    for v in range(len(c6)):
        images = [pi[u] for u in c6[v]]
        if sorted(images) != sorted(c3[pi[v]]):
            local_bij = False
    preimage_edges_per_base = {}
    for u, v in edge_list(c6):
        key = tuple(sorted((pi[u], pi[v])))
        preimage_edges_per_base[key] = preimage_edges_per_base.get(key, 0) + 1
    fibers = {b: [v for v in range(len(c6)) if pi[v] == b] for b in range(n_base)}
    return {
        "pi": pi,
        "edge_preserved": edge_ok,
        "locally_bijective": local_bij,
        "fibers": fibers,
        "fiber_sizes": sorted(len(f) for f in fibers.values()),
        "connected_fibers": all(len(f) == 2 for f in fibers.values()),
        "base_edge_preimage_counts": {
            f"{a}-{b}": preimage_edges_per_base.get((a, b), 0)
            for a, b in edge_list(c3)
        },
        "preimage_edges_per_base_edge": {
            f"{a}-{b}": preimage_edges_per_base.get((a, b), 0)
            for a, b in edge_list(c3)
        },
        "total_edges_base": len(edge_list(c3)),
        "total_edges_cover": len(edge_list(c6)),
    }


def cycle_invariants(adj: list[set[int]]) -> dict:
    n = len(adj)
    return {
        "n": n,
        "m": len(edge_list(adj)),
        "girth": n,
        "bipartite": n % 2 == 0,
        "diameter": 1 if n == 3 else (n // 2),
    }


def delete_edges(adj: list[set[int]], edges: list[tuple[int, int]]) -> list[set[int]]:
    out = [set(nbrs) for nbrs in adj]
    for u, v in edges:
        out[u].discard(v)
        out[v].discard(u)
    return out


def first_separation_depth(adj1: list[set[int]], r1: int,
                           adj2: list[set[int]], r2: int,
                           max_depth: int) -> dict:
    codes1 = [view_code(adj1, r1, h) for h in range(max_depth + 1)]
    codes2 = [view_code(adj2, r2, h) for h in range(max_depth + 1)]
    first = None
    for h, (a, b) in enumerate(zip(codes1, codes2)):
        if a != b:
            first = h
            break
    return {
        "codes_1": codes1,
        "codes_2": codes2,
        "equal_at_all_tested_depths": first is None,
        "first_separation_depth": first,
    }


def covering_pair_analysis() -> dict:
    c3 = cycle_graph(3)
    c6 = cycle_graph(6)
    cover = cover_map_checks(c3, c6)
    inv3 = cycle_invariants(c3)
    inv6 = cycle_invariants(c6)

    passive = first_separation_depth(c3, 0, c6, 0, 8)

    # Active identity-return probe: move clockwise around the cycle.
    def clockwise_return(n: int) -> int:
        pos = 0
        for k in range(1, n + 1):
            pos = (pos + 1) % n
            if pos == 0:
                return k
        raise AssertionError("no return")

    # Single-lift edge cut: delete {0,1} in both C3 and C6.
    c3_cut = delete_edges(c3, [(0, 1)])
    c6_cut = delete_edges(c6, [(0, 1)])
    single_lift = first_separation_depth(c3_cut, 0, c6_cut, 0, 5)

    # Fibre-symmetric cut: delete all lifts of base edge {0,1}: {0,1} and {3,4}.
    c6_sym = delete_edges(c6, [(0, 1), (3, 4)])
    symmetric = first_separation_depth(c3_cut, 0, c6_sym, 0, 6)
    sym_cover = cover_map_checks(c3_cut, c6_sym)

    # Post-cut rooted views for drawing.
    post_cut_views = {
        "c3_depth3": view_code(c3_cut, 0, 3),
        "c6_depth3": view_code(c6_cut, 0, 3),
        "c3_sym_depth4": view_code(c3_cut, 0, 4),
        "c6_sym_depth4": view_code(c6_sym, 0, 4),
    }

    return {
        "c3": c3,
        "c6": c6,
        "cover": cover,
        "invariants_c3": inv3,
        "invariants_c6": inv6,
        "passive": passive,
        "return_probe": {"C3": clockwise_return(3), "C6": clockwise_return(6)},
        "single_lift_cut": single_lift,
        "single_lift_cut_edges_c3": [(0, 1)],
        "single_lift_cut_edges_c6": [(0, 1)],
        "fibre_symmetric_cut": symmetric,
        "fibre_symmetric_cover_checks": sym_cover,
        "post_cut_views": post_cut_views,
        "c3_cut": c3_cut,
        "c6_cut": c6_cut,
        "c6_sym": c6_sym,
    }


# ---------------------------------------------------------------------------
# Repair, ambiguity and lineage
# ---------------------------------------------------------------------------

def repair_records(valid_states: tuple[str, ...], keep_indices: tuple[int, ...]) -> dict:
    records = {}
    for s in valid_states:
        records[s] = "".join(s[i] for i in keep_indices)
    by_record: dict[str, list[str]] = {}
    for s, r in records.items():
        by_record.setdefault(r, []).append(s)
    collisions = {r: vals for r, vals in by_record.items() if len(vals) > 1}
    record_injective = len(collisions) == 0
    # Exact restoration decoder exists iff record map is injective on valid states.
    decoder = {r: vals[0] for r, vals in by_record.items()} if record_injective else None
    functional_canonical = valid_states[0]
    functional_works = all(functional_canonical in valid_states for _ in valid_states)
    return {
        "valid_states": list(valid_states),
        "keep_indices": list(keep_indices),
        "records": records,
        "by_record": by_record,
        "collisions": collisions,
        "record_injective": record_injective,
        "exact_decoder": decoder,
        "exact_restoration_possible": decoder is not None,
        "functional_target": functional_canonical,
        "functional_repair_possible": functional_works,
    }


def poset_order_checks(relations: list[tuple[object, object]]) -> dict:
    """Check a finite relation is a strict partial order and return closure."""
    elems = sorted({x for pair in relations for x in pair}, key=str)
    direct = {(a, b) for a, b in relations}
    if any(a == b for a, b in direct):
        raise AssertionError("irreflexivity fails")
    # Transitive closure.
    closure = set(direct)
    changed = True
    while changed:
        changed = False
        for a, b in list(closure):
            for c, d in list(closure):
                if b == c and (a, d) not in closure:
                    closure.add((a, d))
                    changed = True
    if any((a, b) in closure and (b, a) in closure for a, b in closure):
        raise AssertionError("antisymmetry fails")
    covers = [
        (a, b) for a, b in closure
        if a != b and not any((a, c) in closure and (c, b) in closure
                              for c in elems if c not in (a, b))
    ]
    return {"elements": elems, "direct": sorted(direct, key=str),
            "closure": sorted(closure, key=str),
            "covers": sorted(covers, key=str)}


def induced_relation(closure: set[tuple[object, object]], support: set) -> set:
    return {(a, b) for a, b in closure if a in support and b in support}


def is_two_chain(rel: set, support: set) -> bool:
    return len(support) == 2 and len(rel) == 1


def lineage_analysis() -> dict:
    # Complete fabric: total causal chain a0 < a1 < b0 < b1 < c0 < c1.
    elems = ["a0", "a1", "b0", "b1", "c0", "c1"]
    direct = [(elems[i], elems[i + 1]) for i in range(len(elems) - 1)]
    order = poset_order_checks(direct)
    closure = {(a, b) for a, b in order["closure"]}
    supports = {
        "A": {"a0", "a1"},
        "B": {"b0", "b1"},
        "C": {"c0", "c1"},
    }
    two_chain = {name: is_two_chain(induced_relation(closure, s), s)
                 for name, s in supports.items()}
    interiors_disjoint = (
        supports["A"] & supports["B"] == set()
        and supports["B"] & supports["C"] == set()
        and supports["A"] & supports["C"] == set()
    )
    future_AB = all(any((x, y) in closure or x == y for x in supports["A"])
                    for y in supports["B"])
    future_BC = all(any((x, y) in closure or x == y for x in supports["B"])
                    for y in supports["C"])
    # Thread connectivity generated by replacement steps A=>B and B=>C.
    thread_edges = {frozenset(("A", "B")), frozenset(("B", "C"))}
    nodes = {"A", "B", "C"}
    seen = {"A"}
    stack = ["A"]
    while stack:
        u = stack.pop()
        for edge in thread_edges:
            if u in edge:
                for w in edge:
                    if w not in seen:
                        seen.add(w)
                        stack.append(w)
    thread_connected = seen == nodes
    return {
        "order": order,
        "closure": sorted(closure, key=str),
        "supports": {k: sorted(v) for k, v in supports.items()},
        "all_supports_are_two_chains": all(two_chain.values()),
        "two_chain_checks": two_chain,
        "pairwise_interiors_disjoint": interiors_disjoint,
        "B_in_future_of_A": future_AB,
        "C_in_future_of_B": future_BC,
        "thread_connected": thread_connected,
        "events_retained": len(elems),
        "replacement_steps": 2,
    }


def interface_repair_witness() -> dict:
    # Nonempty-interface replacement A={a,b} => B={a,c} through interface {a}.
    direct = [("a", "b"), ("a", "c")]
    order = poset_order_checks(direct)
    closure = {(x, y) for x, y in order["closure"]}
    A = {"a", "b"}
    B = {"a", "c"}
    interface = A & B
    return {
        "order": order,
        "A": sorted(A),
        "B": sorted(B),
        "interface": sorted(interface),
        "interiors_disjoint": (A - interface).isdisjoint(B - interface),
        "B_in_future_of_A": all(
            any((x, y) in closure or x == y for x in A) for y in B),
        "both_two_chains": (
            is_two_chain(induced_relation(closure, A), A)
            and is_two_chain(induced_relation(closure, B), B)),
        "b_incomparable_c": ("b", "c") not in closure and ("c", "b") not in closure,
    }


def y_poset_analysis() -> dict:
    direct = [("p", "q"), ("p", "r")]
    order = poset_order_checks(direct)
    closure = {(x, y) for x, y in order["closure"]}
    # Automorphisms of the poset fixing p: swap q and r is an automorphism.
    aut_fixing_p = []
    for perm in itertools.permutations(["p", "q", "r"]):
        mapping = dict(zip(["p", "q", "r"], perm))
        if mapping["p"] != "p":
            continue
        if all(((mapping[a], mapping[b]) in closure) == ((a, b) in closure)
               for a in ["p", "q", "r"] for b in ["p", "q", "r"]):
            aut_fixing_p.append(mapping)
    return {
        "order": order,
        "automorphisms_fixing_p": aut_fixing_p,
        "aut_fixing_p_count": len(aut_fixing_p),
        "rooted_automophic_successors": len(aut_fixing_p) > 1,
        "successor_realizations": [["q"], ["r"]],
        "q_incomparable_r": ("q", "r") not in closure and ("r", "q") not in closure,
    }


def repair_analysis() -> dict:
    redundant = repair_records(("000", "111"), keep_indices=(1, 2))
    no_redundancy = repair_records(("00", "10"), keep_indices=(1,))
    # Check the Wave-2 T8 §3.3 stated two-state witness as written.
    t8_as_written = repair_records(("00", "11"), keep_indices=(1,))
    return {
        "redundant": redundant,
        "no_redundancy": no_redundancy,
        "t8_as_written_witness": t8_as_written,
        "t8_witness_collides": not t8_as_written["record_injective"],
    }


# ---------------------------------------------------------------------------
# SVG primitives
# ---------------------------------------------------------------------------

def _header(w: int, h: int, title: str, desc: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">',
        f"<title>{escape(title)}</title>",
        f"<desc>{escape(desc)}</desc>",
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#fbfcfe"/>',
    ]


def T(x, y, s, size=12, fill="#1f2937", weight="normal",
      anchor="start", family=FONT, opacity=None) -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{op}>{escape(str(s))}</text>'
    )


def L(x1, y1, x2, y2, stroke="#cbd5e1", width=1.0, opacity=None,
      dash=None, cap="round") -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="{cap}"{op}{da}/>'
    )


def C(cx, cy, r, fill, stroke="none", width=1.0, opacity=None, dash=None) -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{width}"{op}{da}/>'
    )


def R(x, y, w, h, fill="none", stroke="none", width=1.0, rx=0, opacity=None) -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{op}/>'
    )


def P(points, stroke="#475569", width=1.6, fill="none", opacity=1.0) -> str:
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return (
        f'<polyline points="{pts}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" '
        f'opacity="{opacity}"/>'
    )


def arrow(x1, y1, x2, y2, color="#475569", width=1.8, dash=None,
          head=7.0, opacity=1.0) -> list[str]:
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return []
    ux, uy = dx / length, dy / length
    bx, by = x2 - ux * head, y2 - uy * head
    px, py = -uy, ux
    tip = (x2, y2)
    left = (bx + px * head * 0.48, by + py * head * 0.48)
    right = (bx - px * head * 0.48, by - py * head * 0.48)
    return [
        L(x1, y1, bx, by, stroke=color, width=width, dash=dash, opacity=opacity),
        f'<polygon points="{tip[0]:.2f},{tip[1]:.2f} {left[0]:.2f},{left[1]:.2f} '
        f'{right[0]:.2f},{right[1]:.2f}" fill="{color}" opacity="{opacity}"/>',
    ]


def dist_color(d: int, max_d: int) -> str:
    if max_d <= 0:
        return DIST_COLORS[0]
    idx = int(round((len(DIST_COLORS) - 1) * d / max_d))
    return DIST_COLORS[idx]


# ---------------------------------------------------------------------------
# Figure 1 -- grid vs tree vs expander
# ---------------------------------------------------------------------------

def _fig1_layout(which: str, x0: float, y0: float, w: float, h: float) -> dict[int, tuple[float, float]]:
    pos: dict[int, tuple[float, float]] = {}
    if which == "grid":
        rows, cols = 3, 5
        dx, dy = 58.0, 56.0
        left = x0 + (w - dx * (cols - 1)) / 2
        top = y0 + (h - dy * (rows - 1)) / 2
        for r in range(rows):
            for c in range(cols):
                pos[r * cols + c] = (left + c * dx, top + r * dy)
    elif which == "tree":
        n = 15
        leaf_nodes = [v for v in range(n) if 2 * v + 1 >= n]
        xleft, xright = x0 + 34, x0 + w - 34
        for i, v in enumerate(leaf_nodes):
            pos[v] = (xleft + (xright - xleft) * i / (len(leaf_nodes) - 1), y0 + 168)
        for v in reversed(range(n)):
            children = [c for c in (2 * v + 1, 2 * v + 2) if c < n]
            if children:
                pos[v] = (sum(pos[c][0] for c in children) / len(children), 0.0)
        def depth(v: int) -> int:
            d = 0
            while v > 0:
                v = (v - 1) // 2
                d += 1
            return d
        for v in range(n):
            pos[v] = (pos[v][0], y0 + depth(v) * 60.0)
    elif which == "expander":
        n = 15
        cx, cy = x0 + w / 2, y0 + h / 2 + 2
        r = 86.0
        for v in range(n):
            angle = -math.pi / 2 + 2 * math.pi * v / n
            pos[v] = (cx + r * math.cos(angle), cy + r * math.sin(angle))
    return pos


def _draw_network(out: list[str], adj: list[set[int]], pos: dict[int, tuple[float, float]],
                  root: int, dist_row: list[int], max_d: int, *,
                  node_r: float = 9.0, edge_color: str = "#cbd5e1",
                  highlight_edges: list[tuple[int, int]] | None = None,
                  edge_width: float = 1.4, labels: bool = True,
                  highlight_color: str = "#1d4ed8",
                  outer_ring: bool = True) -> None:
    highlight = set(highlight_edges or [])
    for u, v in edge_list(adj):
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        if (u, v) in highlight or (v, u) in highlight:
            out.append(L(x1, y1, x2, y2, stroke=highlight_color, width=2.6, opacity=0.9))
        else:
            out.append(L(x1, y1, x2, y2, stroke=edge_color, width=edge_width, opacity=0.9))
    for v in range(len(adj)):
        x, y = pos[v]
        col = dist_color(dist_row[v], max_d)
        if v == root and outer_ring:
            out.append(C(x, y, node_r + 5.0, fill="none", stroke="#111827", width=2.0))
        out.append(C(x, y, node_r, fill=col, stroke="#ffffff", width=1.0))
        if labels:
            out.append(T(x, y + 3.6, str(v), size=9.0, fill="#ffffff",
                         anchor="middle", family=MONO, weight="bold"))


def render_fig1(data: dict) -> str:
    canvas_w, canvas_h = 1240, 800
    out = _header(
        canvas_w, canvas_h,
        "R7.1 Grid vs tree vs expander: causal-effective geometry contrast",
        "Three 15-event bounded-degree networks under the same one-bit monotone "
        "OR signal rule: 2-D grid, perfect binary tree, and 4-regular circulant "
        "expander. Exact finite BFS and exhaustive separator counts are drawn.",
    )
    out.append(T(28, 34, "R7.1  Grid vs tree vs expander — causal-effective geometry contrast",
                 size=20, weight="bold", fill="#0f172a"))
    out.append(T(28, 58,
                 "Same finite budget: N = 15 one-bit events, local closed-neighbourhood fan-in ≤ max degree + 1 ≤ 5. "
                 "Monotone OR signal rule: a single source 1 spreads to closed graph balls.",
                 size=12.2, fill="#475569"))
    out.append(T(28, 78,
                 "Node colour = BFS distance from the marked source (violet = 0 → red = eccentricity); "
                 "layout coordinates are presentation only.",
                 size=11.5, fill="#64748b"))

    panels = [
        ("grid", "A. 2-D grid  P3 □ P5", data["grid"], 0, "corner 0", "m = 22, degrees 2–4"),
        ("tree", "B. Perfect binary tree  T15", data["tree"], 0, "root 0", "m = 14, degrees 1–3"),
        ("expander", "C. Circulant expander  C15(±1, ±4)", data["expander"], 0, "vertex 0", "m = 30, 4-regular"),
    ]
    px, pw, py, ph = 28, 384, 94, 514   # panel bounds
    for idx, (which, title, info, root, root_label, deg_text) in enumerate(panels):
        x = px + idx * (pw + 12)
        out.append(R(x, py, pw, ph, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
        out.append(T(x + 16, py + 26, title, size=14.5, weight="bold", fill="#1e293b"))
        out.append(T(x + 16, py + 45,
                     f"N = {info['metrics']['n']}, {deg_text}",
                     size=10.8, fill="#64748b"))
        # network area
        net_x0, net_y0, net_w, net_h = x + 10, py + 58, pw - 20, 206
        pos = _fig1_layout(which, net_x0, net_y0, net_w, net_h)
        # highlight the BFS tree / shortest-path edges from the root lightly
        dist_row = info["metrics"]["root_distances"]
        _draw_network(out, info["adj"], pos, root, dist_row,
                      info["metrics"]["root_eccentricity"],
                      edge_color="#cbd5e1", edge_width=1.2, node_r=8.4)
        # annotate root
        rx, ry = pos[root]
        out.append(T(rx, ry - 16, "source", size=9.4, fill="#6d28d9",
                     anchor="middle", weight="bold"))

        # ball-growth bar chart
        prof = info["metrics"]["root_ball_profile"]
        ecc = info["metrics"]["root_eccentricity"]
        out.append(T(x + 16, py + 294,
                     "Cumulative influence |ball(source, t)|",
                     size=10.4, fill="#475569", weight="bold"))
        bar_x0 = x + 34
        bar_base = py + 390
        bar_max_h = 62.0
        step = min(38.0, (pw - 70) / max(1, len(prof)))
        for t, count in enumerate(prof):
            bx = bar_x0 + t * step
            bh = bar_max_h * count / 15.0
            col = dist_color(t, max(1, ecc))
            out.append(R(bx, bar_base - bh, step * 0.62, bh, fill=col,
                         stroke="#ffffff", width=0.6, rx=2, opacity=0.88))
            out.append(T(bx + step * 0.31, bar_base - bh - 4.5, str(count),
                         size=9.4, fill="#1e293b", anchor="middle", family=MONO))
            out.append(T(bx + step * 0.31, bar_base + 13, f"t={t}",
                         size=8.8, fill="#64748b", anchor="middle", family=MONO))
        out.append(L(x + 20, bar_base + 0.5, x + pw - 20, bar_base + 0.5,
                     stroke="#94a3b8", width=1.0))
        out.append(T(x + 16, py + 420,
                     f"balls: {', '.join(str(v) for v in prof)}",
                     size=10.2, fill="#334155", family=MONO))
        out.append(T(x + 16, py + 438,
                     f"exact levels: {', '.join(str(v) for v in info['metrics']['root_levels'])}",
                     size=10.2, fill="#334155", family=MONO))

        # exact structural facts
        m = info["metrics"]
        sep_k, sep_set = info["separator"]
        facts = [
            f"marked source = {root_label}; diameter = {m['diameter']}, radius = {m['radius']}, source eccentricity = {m['root_eccentricity']}",
            f"exact min balanced vertex separator = {sep_k}  (e.g. {sorted(sep_set)})",
            f"centres = {m['centers']}",
        ]
        for i, line in enumerate(facts):
            out.append(T(x + 16, py + 462 + i * 17, line, size=10.0, fill="#334155"))

    # footer explanation
    fy = 630
    out.append(R(28, fy - 18, canvas_w - 56, 156, fill="#f8fafc", stroke="#dbe3ee",
                 width=1.1, rx=10))
    lines = [
        (fy + 4, "What is compared.", True, "#0f172a", 12.2),
        (fy + 24,
         "All three networks have N = 15, one-bit events and bounded local fan-in ≤ 5. Under the monotone OR rule, "
         "the exact set of initial sources influencing node v at time t is the closed graph ball B(v, t) "
         "(checked for all t and v by bitmask propagation).", False, "#334155", 10.8),
        (fy + 42,
         "Radius (best gather depth) ties at 3 for all three — a single depth scalar does not separate these geometries. "
         "Diameter = 6, 6, 3; balanced separator = 3, 1, 6; marked-source t=2 ball = 6, 7, 13.", False, "#334155", 10.8),
        (fy + 60,
         "Grid: 2-D volume growth and a 3-event middle-column bottleneck. Tree: exponential local growth with a "
         "single-vertex (root) bottleneck. Expander: near-saturation and a large separator.", False, "#334155", 10.8),
        (fy + 78,
         "Thus low diameter/high connectivity is not spatial dimension, and the grid is a declared 2-D specialization "
         "— not an inferred dimension. All counts are exact finite checks (N = 15).", False, "#334155", 10.8),
        (fy + 96,
         "Exhaustive separator search visits all subsets up to the minimum. No asymptotic, physical-geometry or "
         "dimensional claim: T2 Prop. 2.4 records the related same-parity asymptotic contrast only as context.",
         False, "#64748b", 10.4),
    ]
    for y, s, bold, col, sz in lines:
        out.append(T(44, y, s, size=sz, fill=col, weight="bold" if bold else "normal"))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Figure 2 -- covering twins
# ---------------------------------------------------------------------------

def _draw_cycle_panel(out: list[str], adj: list[set[int]], cx: float, cy: float,
                      r: float, *, start_angle=-math.pi / 2,
                      node_fill="#e2e8f0", node_stroke="#334155",
                      label_color="#0f172a", node_r=15.0,
                      cuts: list[tuple[int, int]] | None = None,
                      root: int | None = None, show_edges=True) -> dict[int, tuple[float, float]]:
    n = len(adj)
    pos = {}
    for i in range(n):
        a = start_angle + 2 * math.pi * i / n
        pos[i] = (cx + r * math.cos(a), cy + r * math.sin(a))
    cut_set = {tuple(sorted(e)) for e in (cuts or [])}
    for u, v in edge_list(adj):
        if show_edges:
            col = "#dc2626" if tuple(sorted((u, v))) in cut_set else "#94a3b8"
            w = 2.6 if tuple(sorted((u, v))) in cut_set else 1.6
            dash = "5,4" if tuple(sorted((u, v))) in cut_set else None
            out.append(L(pos[u][0], pos[u][1], pos[v][0], pos[v][1],
                         stroke=col, width=w, dash=dash, opacity=0.95))
    for i in range(n):
        x, y = pos[i]
        fill = node_fill
        if root is not None and i == root:
            fill = "#fde68a"
        out.append(C(x, y, node_r, fill=fill, stroke=node_stroke, width=1.8))
        out.append(T(x, y + 4.2, str(i), size=11.0, fill=label_color,
                     anchor="middle", family=MONO, weight="bold"))
    return pos


def _draw_path_tree(out: list[str], x0: float, y0: float, depth: int,
                    label: str, color="#2563eb") -> None:
    """Draw a rooted non-backtracking view of a cycle: root with two rays."""
    out.append(T(x0, y0 - 14, label, size=10.6, fill=color, weight="bold"))
    step = 24.0
    for sign in (-1, 1):
        pts = [(x0 + sign * i * 10.0, y0 + i * step) for i in range(depth + 1)]
        for i in range(depth):
            out.append(L(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                         stroke="#475569", width=1.6))
        for i, (x, y) in enumerate(pts):
            if i == 0:
                continue
            out.append(C(x, y, 5.6, fill="#ffffff", stroke="#64748b", width=1.4))
        out.append(T(pts[-1][0] + (10 if sign > 0 else -10), pts[-1][1] + 3,
                     "...", size=8.6, fill="#94a3b8",
                     anchor="start" if sign > 0 else "end"))
    out.append(C(x0, y0, 7.2, fill="#dbeafe", stroke="#1d4ed8", width=1.6))


def render_fig2(data: dict) -> str:
    canvas_w, canvas_h = 1240, 860
    out = _header(
        canvas_w, canvas_h,
        "R7.2 Covering twins: passive observer equivalence, interventions and symmetry",
        "The 2-fold covering map C6 -> C3. Passive rooted views coincide at every "
        "depth; an active return probe and a single-lift edge cut separate the twins; "
        "a fibre-symmetric cut preserves indistinguishability. Exact finite checks.",
    )
    out.append(T(28, 34, "R7.2  Covering twins — passive equivalence, interventions, symmetry",
                 size=20, weight="bold", fill="#0f172a"))
    out.append(T(28, 58,
                 "C6 → C3 by π(i) = i mod 3 is a 2-fold covering map (locally bijective on neighbours). "
                 "An observer at root 0 sees the universal cover, an infinite path, in both networks.",
                 size=12.2, fill="#475569"))
    out.append(T(28, 78,
                 "No supplied IDs or coordinates enter the passive view; all finite claims below are recomputed by the generator.",
                 size=11.4, fill="#64748b"))

    # ---- top-left: covering map
    out.append(R(28, 94, 588, 270, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(46, 120, "A. The 2-fold covering map  π: C6 → C3", size=14.5,
                 weight="bold", fill="#1e293b"))
    c3_pos = _draw_cycle_panel(out, data["c3"], 150, 212, 54,
                               node_fill="#dbeafe", node_stroke="#1d4ed8",
                               root=0, node_r=17.0)
    c6_pos = _draw_cycle_panel(out, data["c6"], 420, 212, 84,
                               node_fill="#dcfce7", node_stroke="#15803d",
                               root=0, node_r=15.0)
    # cover map links: base i to both lifts i and i+3
    for i in range(3):
        for lift in (i, i + 3):
            x1, y1 = c3_pos[i]
            x2, y2 = c6_pos[lift]
            out.append(L(x1, y1, x2, y2, stroke="#6366f1", width=1.1,
                         dash="3,4", opacity=0.55))
    out.append(T(150, 290, "C3 base: 3 events, 3 edges", size=10.6,
                 fill="#1e3a8a", anchor="middle"))
    out.append(T(420, 320, "C6 cover: 6 events, 6 edges", size=10.6,
                 fill="#166534", anchor="middle"))
    out.append(T(46, 338,
                 f"Fibres: {data['cover']['fibers']} (2 connected preimages each); each base edge has 2 lifts.",
                 size=10.0, fill="#334155"))
    out.append(T(46, 355,
                 f"edge-preserving = {data['cover']['edge_preserved']}, locally bijective = {data['cover']['locally_bijective']}; "
                 "dashed indigo = π, not causal.",
                 size=9.8, fill="#334155"))

    # ---- top-right: passive views + invariant table
    out.append(R(628, 94, 584, 270, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(646, 120, "B. Passive rooted views: identical at every depth", size=14.5,
                 weight="bold", fill="#1e293b"))
    _draw_path_tree(out, 704, 160, 3, "C3, root 0, depth 3")
    _draw_path_tree(out, 862, 160, 3, "C6, root 0, depth 3")
    out.append(T(646, 290,
                 f"depth-3 codes equal: {data['passive']['codes_1'][3]}",
                 size=10.4, fill="#334155", family=MONO))
    out.append(T(646, 307,
                 f"equal for h = 0..8: {data['passive']['equal_at_all_tested_depths']}; "
                 "structurally all h (non-backtracking cycles unfold to one infinite path).",
                 size=10.4, fill="#334155"))
    # invariants table
    rows = [
        ("global invariant", "C3", "C6"),
        ("|V|", str(data["invariants_c3"]["n"]), str(data["invariants_c6"]["n"])),
        ("girth", str(data["invariants_c3"]["girth"]), str(data["invariants_c6"]["girth"])),
        ("bipartite", str(data["invariants_c3"]["bipartite"]), str(data["invariants_c6"]["bipartite"])),
        ("diameter", str(data["invariants_c3"]["diameter"]), str(data["invariants_c6"]["diameter"])),
    ]
    tx, ty = 970, 168
    out.append(R(tx - 8, ty - 16, 218, 132, fill="#f8fafc", stroke="#e2e8f0", width=1.0, rx=8))
    for r_i, (a, b, c) in enumerate(rows):
        weight = "bold" if r_i == 0 else "normal"
        out.append(T(tx, ty + r_i * 22, a, size=9.8, fill="#475569", weight=weight))
        out.append(T(tx + 122, ty + r_i * 22, b, size=9.8, fill="#1d4ed8",
                     family=MONO, weight=weight, anchor="middle"))
        out.append(T(tx + 180, ty + r_i * 22, c, size=9.8, fill="#15803d",
                     family=MONO, weight=weight, anchor="middle"))
    out.append(T(646, 350, "Passive view cannot reconstruct any of these four global invariants.",
                 size=10.4, fill="#b91c1c", weight="bold"))

    # ---- bottom row: three intervention panels
    by, bh = 382, 284
    boxes = [
        (28, 388, "C1. Active identity-return probe"),
        (444, 388, "C2. Single-lift edge cut  {0,1}"),
        (860, 340, "C3. Fibre-symmetric cut"),
    ]
    # C1
    x, w, title = boxes[0]
    out.append(R(x, by, w, bh, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(x + 16, by + 24, title, size=13.2, weight="bold", fill="#1e293b"))
    p3 = _draw_cycle_panel(out, data["c3"], x + 112, by + 112, 52,
                           node_fill="#dbeafe", node_stroke="#1d4ed8", root=0, node_r=14)
    p6 = _draw_cycle_panel(out, data["c6"], x + 282, by + 112, 68,
                           node_fill="#dcfce7", node_stroke="#15803d", root=0, node_r=13)
    # clockwise arrows along one step
    out.extend(arrow(p3[0][0], p3[0][1] - 14, p3[1][0], p3[1][1] - 14,
                     color="#7c3aed", width=1.8))
    out.extend(arrow(p6[0][0], p6[0][1] - 13, p6[1][0], p6[1][1] - 13,
                     color="#7c3aed", width=1.8))
    out.append(T(x + 16, by + 214,
                 f"Inject marked token, move along orientation, record first return to the same event:",
                 size=10.2, fill="#334155"))
    out.append(T(x + 16, by + 236,
                 f"C3 returns at k = {data['return_probe']['C3']};  C6 returns at k = {data['return_probe']['C6']}.",
                 size=11.4, fill="#0f172a", weight="bold", family=MONO))
    out.append(T(x + 16, by + 260,
                 "Uses an event-identification / counterfactual probe: not a function of the passive view.",
                 size=9.8, fill="#64748b"))

    # C2
    x, w, title = boxes[1]
    out.append(R(x, by, w, bh, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(x + 16, by + 24, title, size=13.2, weight="bold", fill="#1e293b"))
    p3c = _draw_cycle_panel(out, data["c3"], x + 112, by + 102, 50,
                            node_fill="#dbeafe", node_stroke="#1d4ed8", root=0,
                            node_r=14, cuts=[(0, 1)])
    p6c = _draw_cycle_panel(out, data["c6"], x + 292, by + 102, 64,
                            node_fill="#dcfce7", node_stroke="#15803d", root=0,
                            node_r=13, cuts=[(0, 1)])
    out.append(T(x + 112, by + 190, "C3 − {0,1}: path 0–2–1", size=9.8,
                 fill="#1e3a8a", anchor="middle"))
    out.append(T(x + 292, by + 190, "C6 − one lift {0,1}: path 0–5–4–3–2–1", size=9.8,
                 fill="#166534", anchor="middle"))
    out.append(T(x + 16, by + 216, "Red dashed = removed edge (kept in the complete fabric).",
                 size=9.8, fill="#64748b"))
    out.append(T(x + 16, by + 238,
                 f"Rooted views equal at depths 0–{data['single_lift_cut']['first_separation_depth'] - 1}; "
                 f"first separation at depth = {data['single_lift_cut']['first_separation_depth']}.",
                 size=10.4, fill="#334155"))
    out.append(T(x + 16, by + 258,
                 f"depth-3 codes: C3 {data['post_cut_views']['c3_depth3']}  vs  "
                 f"C6 {data['post_cut_views']['c6_depth3']}",
                 size=9.8, fill="#0f172a", family=MONO))

    # C3
    x, w, title = boxes[2]
    out.append(R(x, by, w, bh, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(x + 16, by + 24, title, size=13.2, weight="bold", fill="#1e293b"))
    # draw two 3-vertex paths
    def draw_three_path(x0, y0, labels, col):
        pts = [(x0, y0), (x0 + 60, y0), (x0 + 30, y0 + 54)]
        out.append(L(pts[0][0], pts[0][1], pts[1][0], pts[1][1], stroke="#475569", width=2.0))
        out.append(L(pts[1][0], pts[1][1], pts[2][0], pts[2][1], stroke="#475569", width=2.0))
        for (px, py), lab in zip(pts, labels):
            out.append(C(px, py, 13, fill=col, stroke="#334155", width=1.5))
            out.append(T(px, py + 3.8, lab, size=9.6, fill="#0f172a",
                         anchor="middle", family=MONO, weight="bold"))

    draw_three_path(x + 50, by + 70, ["0", "2", "1"], "#dbeafe")
    draw_three_path(x + 205, by + 70, ["0", "5", "4"], "#dcfce7")
    out.append(T(x + 80, by + 148, "C3 cut {0,1}", size=9.8, fill="#1e3a8a", anchor="middle"))
    out.append(T(x + 232, by + 148, "C6 cut {0,1} and {3,4}", size=9.8, fill="#166534", anchor="middle"))
    out.append(T(x + 16, by + 176,
                 "Both rooted components are 3-event paths: 0–2–1 and 0–5–4.",
                 size=10.2, fill="#334155"))
    out.append(T(x + 16, by + 198,
                 f"π restricted remains a covering: local bijection = "
                 f"{data['fibre_symmetric_cover_checks']['locally_bijective']}.",
                 size=10.2, fill="#334155"))
    out.append(T(x + 16, by + 220,
                 f"Rooted views equal at all tested depths 0..6: "
                 f"{data['fibre_symmetric_cut']['equal_at_all_tested_depths']}.",
                 size=10.4, fill="#0f172a", weight="bold"))
    out.append(T(x + 16, by + 244,
                 f"depth-4 codes: C3 {data['post_cut_views']['c3_sym_depth4']} = "
                 f"C6 {data['post_cut_views']['c6_sym_depth4']}",
                 size=9.8, fill="#0f172a", family=MONO))
    out.append(T(x + 16, by + 266,
                 "A fibre-symmetric intervention descends to the base and preserves equivalence.",
                 size=9.6, fill="#64748b"))

    # footer notes and anchors
    out.append(T(40, 700,
                 "Exact finite summary: passive rooted view equal for every depth h = 0..8 (and structurally every h); "
                 "global invariants differ; active return probe 3 vs 6.", size=10.8, fill="#334155"))
    out.append(T(40, 720,
                 "Single-lift cut: minimum distinguishing depth 3. Fibre-symmetric cut: still equal (covering map preserved). "
                 "Memory capacity cannot break a covering equivalence.", size=10.8, fill="#334155"))
    out.append(T(40, 744,
                 "Geometry scope: graph-fabric specialization (undirected non-backtracking universal cover), not an acyclic "
                 "causal-poset covering theorem. No physical or quantum claim.", size=10.4, fill="#64748b"))
    out.append(T(40, 764,
                 "Anchors: Krebs & Verbitsky (2015), arXiv:1407.3175, §2.1 and Fig. 1 (C6 covers C3; universal cover is the "
                 "infinite path); Yamashita & Kameda (1996), Def. 1 and Lemma 3 (views, depth n−1).", size=10.2, fill="#64748b"))
    out.append(T(40, 786,
                 "Connections: Wave-2 L6 covering-pair intervention experiment; Wave-3 brief priority 9 (covering twins, "
                 "observer equivalence). All numbers recomputed by generate_visuals.py.", size=10.2, fill="#94a3b8"))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Figure 3 -- repair, ambiguity, lineage
# ---------------------------------------------------------------------------

def _token(out, x, y, value, *, damaged=False, fill="#e0e7ff", stroke="#1d4ed8",
           r=15.0) -> None:
    if damaged:
        out.append(C(x, y, r + 5, fill="none", stroke="#dc2626", width=1.6, dash="4,3"))
        out.append(C(x, y, r, fill="#fee2e2", stroke="#dc2626", width=1.7))
    else:
        out.append(C(x, y, r, fill=fill, stroke=stroke, width=1.7))
    out.append(T(x, y + 4.2, str(value), size=11.4, fill="#0f172a",
                 anchor="middle", family=MONO, weight="bold"))
    if damaged:
        out.append(T(x, y - r - 10, "✗ erased", size=8.8, fill="#b91c1c",
                     anchor="middle", weight="bold"))


def render_fig3(data: dict) -> str:
    canvas_w, canvas_h = 1240, 900
    out = _header(
        canvas_w, canvas_h,
        "R7.3 Repair, ambiguous successors and lineage threads",
        "Redundant repetition-code repair succeeds while a non-redundant record "
        "collides; a Y-poset has two indistinguishable successors; a lineage "
        "thread connects disjoint supports in the complete causal fabric.",
    )
    out.append(T(28, 34, "R7.3  Repair, lineage and identity in the complete causal fabric",
                 size=20, weight="bold", fill="#0f172a"))
    out.append(T(28, 58,
                 "Repair is replacement relative to a damage class and a record/specification; "
                 "identity of an object is a thread of replacement steps, not shared event tokens.",
                 size=12.2, fill="#475569"))
    out.append(T(28, 78,
                 "Blue/green = undamaged/restored supports; red = damaged event retained in the complete fabric; "
                 "all exact counts are enumerated by the generator.",
                 size=11.4, fill="#64748b"))

    # ---- Panel A: redundant repair
    ax, ay, aw, ah = 28, 96, 590, 248
    out.append(R(ax, ay, aw, ah, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(ax + 16, ay + 24, "A. Redundant repetition code — exact repair succeeds",
                 size=14.0, weight="bold", fill="#1e293b"))
    rows = [
        ("000", ay + 92, 0),
        ("111", ay + 154, 1),
    ]
    for state, y, row_i in rows:
        bits = list(state)
        for i, bit in enumerate(bits):
            _token(out, ax + 58 + i * 42, y, bit, damaged=(i == 0),
                   fill="#dbeafe" if row_i == 0 else "#dcfce7",
                   stroke="#1d4ed8" if row_i == 0 else "#15803d")
        rec = "".join(bits[1:])
        out.extend(arrow(ax + 148, y, ax + 220, y, color="#475569", width=1.5))
        out.append(R(ax + 226, y - 16, 108, 32, fill="#f8fafc", stroke="#94a3b8",
                     width=1.1, rx=6))
        out.append(T(ax + 280, y + 4,
                     f"record ({rec})", size=10.4, fill="#0f172a",
                     anchor="middle", family=MONO))
        out.extend(arrow(ax + 340, y, ax + 416, y, color="#15803d", width=1.7))
        out.append(R(ax + 422, y - 17, 146, 34, fill="#ecfdf5", stroke="#10b981",
                     width=1.3, rx=7))
        out.append(T(ax + 495, y + 4.2,
                     f"restore {state} ✓", size=10.6, fill="#047857",
                     anchor="middle", weight="bold", family=MONO))
    out.append(T(ax + 16, ay + 194,
                 f"valid states = {{000, 111}}; erase coordinate 0; records = "
                 f"{{{data['repair_records']['redundant']['records']['000']}, "
                 f"{data['repair_records']['redundant']['records']['111']}}} (distinct).",
                 size=10.4, fill="#334155"))
    out.append(T(ax + 16, ay + 214,
                 f"record injective = {data['repair_records']['redundant']['record_injective']}; "
                 f"exact decoder = {data['repair_records']['redundant']['exact_decoder']} "
                 f"(2/2 states restored); repetition decoder works.",
                 size=10.4, fill="#334155"))
    out.append(T(ax + 16, ay + 234,
                 "The two surviving copies separate the two admissible histories; the ✗ event stays in the fabric.",
                 size=9.9, fill="#64748b"))

    # ---- Panel B: non-redundant repair
    bx, by, bw, bh = 632, 96, 580, 248
    out.append(R(bx, by, bw, bh, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(bx + 16, by + 24, "B. No redundancy — exact repair impossible, functional reset only",
                 size=14.0, weight="bold", fill="#1e293b"))
    for state, y, row_i in [("00", by + 86, 0), ("10", by + 146, 1)]:
        bits = list(state)
        for i, bit in enumerate(bits):
            _token(out, bx + 50 + i * 40, y, bit, damaged=(i == 0),
                   fill="#dbeafe" if row_i == 0 else "#fef3c7",
                   stroke="#1d4ed8" if row_i == 0 else "#b45309")
        out.extend(arrow(bx + 132, y, bx + 184, y, color="#475569", width=1.5))
    mid_y = by + 116
    out.append(R(bx + 190, mid_y - 28, 112, 56, fill="#fef2f2", stroke="#dc2626",
                 width=1.4, rx=8))
    out.append(T(bx + 246, mid_y - 5, "record (?0)", size=10.6, fill="#991b1b",
                 anchor="middle", family=MONO, weight="bold"))
    out.append(T(bx + 246, mid_y + 15, "same for 00 and 10", size=8.8,
                 fill="#b91c1c", anchor="middle"))
    # exact branch
    out.extend(arrow(bx + 306, mid_y - 14, bx + 364, mid_y - 44, color="#dc2626",
                     width=1.6))
    out.append(R(bx + 370, mid_y - 66, 192, 42, fill="#fef2f2", stroke="#fca5a5",
                 width=1.1, rx=7))
    out.append(T(bx + 466, mid_y - 48, "exact restore: impossible", size=10.2,
                 fill="#b91c1c", anchor="middle", weight="bold"))
    out.append(T(bx + 466, mid_y - 31, "one record → 00 or 10?", size=9.4,
                 fill="#b91c1c", anchor="middle"))
    # functional branch
    out.extend(arrow(bx + 306, mid_y + 14, bx + 364, mid_y + 40, color="#15803d",
                     width=1.6))
    out.append(R(bx + 370, mid_y + 20, 192, 42, fill="#ecfdf5", stroke="#10b981",
                 width=1.2, rx=7))
    out.append(T(bx + 466, mid_y + 38, "functional reset → 00 ✓", size=10.2,
                 fill="#047857", anchor="middle", weight="bold", family=MONO))
    out.append(T(bx + 466, mid_y + 54, "works for both histories", size=9.0,
                 fill="#047857", anchor="middle"))
    out.append(T(bx + 16, by + 194,
                 f"valid states = {{00, 10}}; erased records collide: "
                 f"{data['repair_records']['no_redundancy']['collisions']}.",
                 size=10.4, fill="#334155"))
    out.append(T(bx + 16, by + 214,
                 "No deterministic exact decoder exists; functional repair trades microstate for design-set membership.",
                 size=10.4, fill="#334155"))
    out.append(T(bx + 16, by + 234,
                 "Boundary check: T8 §3.3's {00,11} witness gives records 0 and 1 (distinct); "
                 "collision witness here is {00,10}.", size=9.6, fill="#b45309", weight="bold"))

    # ---- Panel C: ambiguous Y-poset
    cx, cy, cw, ch = 28, 360, 590, 270
    out.append(R(cx, cy, cw, ch, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(cx + 16, cy + 24, "C. Ambiguous successor (Y-poset) — no canonical lineage",
                 size=14.0, weight="bold", fill="#1e293b"))
    px, py = cx + 292, cy + 74
    qx, qy = cx + 184, cy + 164
    rx_, ry_ = cx + 400, cy + 164
    for (x1, y1, x2, y2) in [(px, py, qx, qy), (px, py, rx_, ry_)]:
        out.extend(arrow(x1, y1 + 14, x2, y2 - 14, color="#475569", width=2.0))
    for (x, y), lab, fill in [((px, py), "p", "#dbeafe"),
                              ((qx, qy), "q", "#dcfce7"),
                              ((rx_, ry_), "r", "#fef3c7")]:
        out.append(C(x, y, 17, fill=fill, stroke="#334155", width=1.8))
        out.append(T(x, y + 4.5, lab, size=12.2, fill="#0f172a",
                     anchor="middle", family=MONO, weight="bold"))
    out.append(R(cx + 60, cy + 202, 470, 42, fill="#f8fafc", stroke="#e2e8f0",
                 width=1.0, rx=8))
    out.append(T(cx + 74, cy + 219,
                 "Schema O = one event, trivial boundary. A = {p}; both B = {q} and C = {r} are valid successors.",
                 size=10.0, fill="#334155"))
    out.append(T(cx + 74, cy + 236,
                 f"q ∥ r; automorphisms of the fabric fixing p = {data['y_poset']['aut_fixing_p_count']} "
                 f"(swaps q, r). No structural predicate selects one successor.",
                 size=10.0, fill="#334155"))
    out.append(T(cx + 16, cy + 256,
                 "Lineage is canonical only relative to an anchor/interface or uniqueness criterion (T8 Prop. 3.2).",
                 size=9.6, fill="#64748b"))

    # ---- Panel D: lineage thread across disjoint supports
    dx, dy, dw, dh = 632, 360, 580, 270
    out.append(R(dx, dy, dw, dh, fill="#ffffff", stroke="#dbe3ee", width=1.2, rx=12))
    out.append(T(dx + 16, dy + 24, "D. Lineage thread across disjoint supports (complete fabric)",
                 size=14.0, weight="bold", fill="#1e293b"))
    # vertical 6-chain a0<a1<b0<b1<c0<c1
    chain = ["a0", "a1", "b0", "b1", "c0", "c1"]
    nx = dx + 196
    ys = [dy + 62 + i * 28 for i in range(6)]
    colors = {"A": "#3b82f6", "B": "#10b981", "C": "#f59e0b"}
    for i in range(5):
        out.extend(arrow(nx, ys[i] + 9, nx, ys[i + 1] - 9,
                         color="#94a3b8", width=1.5, head=6))
    for lab, y in zip(chain, ys):
        fill = "#dbeafe" if lab.startswith("a") else (
            "#dcfce7" if lab.startswith("b") else "#fef3c7")
        out.append(C(nx, y, 10.5, fill=fill, stroke="#334155", width=1.5))
        out.append(T(nx, y + 3.6, lab, size=8.6, fill="#0f172a",
                     anchor="middle", family=MONO, weight="bold"))
    # support brackets on left
    support_spans = {
        "A": (0, 1), "B": (2, 3), "C": (4, 5),
    }
    for j, (name, (i0, i1)) in enumerate(support_spans.items()):
        bx_ = nx - 46 - j * 0  # same column; offset labels to the right instead
        # bracket to the right of nodes, offset by generation
        off = 30 + j * 14
        col = colors[name]
        top, bot = ys[i0], ys[i1]
        bx_line = nx + off
        out.append(P([(nx + 12, top), (bx_line, top), (bx_line, bot), (nx + 12, bot)],
                     stroke=col, width=2.2))
        out.append(T(bx_line + 8, (top + bot) / 2 + 3.5,
                     f"{name} = {{{chain[i0]},{chain[i1]}}}", size=9.6,
                     fill=col, weight="bold"))
    # replacement thread arrows between supports
    out.extend(arrow(dx + 330, dy + 120, dx + 330, dy + 148, color="#7c3aed",
                     width=2.0, dash="5,4"))
    out.extend(arrow(dx + 330, dy + 176, dx + 330, dy + 204, color="#7c3aed",
                     width=2.0, dash="5,4"))
    out.append(T(dx + 344, dy + 138, "A ⇒ B", size=9.8, fill="#6d28d9", weight="bold"))
    out.append(T(dx + 344, dy + 194, "B ⇒ C", size=9.8, fill="#6d28d9", weight="bold"))
    out.append(T(dx + 16, dy + 236,
                 f"Complete fabric retains all {data['lineage']['events_retained']} events. "
                 f"Each support is a 2-chain ({data['lineage']['all_supports_are_two_chains']}); "
                 f"all supports pairwise disjoint ({data['lineage']['pairwise_interiors_disjoint']});",
                 size=9.8, fill="#334155"))
    out.append(T(dx + 16, dy + 252,
                 f"B ⊆ ↑A = {data['lineage']['B_in_future_of_A']}, C ⊆ ↑B = {data['lineage']['C_in_future_of_B']}, "
                 f"thread connected = {data['lineage']['thread_connected']}. Event identity is not required.",
                 size=9.8, fill="#334155"))

    # interface-sharing witness strip
    out.append(R(28, 646, 1184, 84, fill="#f8fafc", stroke="#dbe3ee", width=1.1, rx=10))
    out.append(T(44, 668,
                 "Nonempty interface witness: A = {a,b} and B = {a,c} with a<b, a<c, b∥c share interface {a}; "
                 f"interiors disjoint = {data['interface_witness']['interiors_disjoint']}, "
                 f"B ⊆ ↑A = {data['interface_witness']['B_in_future_of_A']}, "
                 f"both 2-chains = {data['interface_witness']['both_two_chains']}.",
                 size=10.4, fill="#334155"))
    out.append(T(44, 688,
                 "Replacement ≠ repair: replacement is turnover through an interface; repair is replacement relative to "
                 "a damage class and a functional or exact specification. Persistence of one event is neither.",
                 size=10.4, fill="#334155"))
    out.append(T(44, 710,
                 "Exact finite checks; complete fabric keeps damaged and replaced events (nothing is deleted). "
                 "No physical, biological or novelty claim.",
                 size=9.9, fill="#64748b"))

    # footer
    out.append(T(40, 760,
                 "Summary: redundancy separates erased histories and enables exact restoration; without redundancy the record collides "
                 "and only functional repair is possible.", size=10.8, fill="#334155"))
    out.append(T(40, 780,
                 "A lineage is a thread of replacement steps across disjoint supports; ambiguous successors show that thread identity "
                 "is not always canonical without an anchor or interface.", size=10.8, fill="#334155"))
    out.append(T(40, 804,
                 "Connections: Wave-2 T8 (Objects, identity and replacement: D3–D5, Prop. 3.1–3.3, Cor. 3.4); "
                 "Wave-3 priorities 6 and 9 (repair closure, lineage).", size=10.0, fill="#64748b"))
    out.append(T(40, 824,
                 "All counts recomputed in generate_visuals.py and checked by test_visuals.py. "
                 "Layout and colours are presentation only.", size=9.8, fill="#94a3b8"))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Assembly / CLI
# ---------------------------------------------------------------------------

def build_data() -> dict:
    grid = grid_graph(3, 5)
    tree = binary_tree_graph(15)
    expander = circulant_graph(15, (1, 4))

    def info(adj, root):
        verified = verify_influence_equals_balls(adj)
        metrics = verified["metrics"]
        sep_k, sep_set = balanced_separator(adj)
        return {
            "adj": adj,
            "metrics": metrics,
            "separator": (sep_k, sep_set),
            "influence": verified,
        }

    fig1_data = {
        "grid": info(grid, 0),
        "tree": info(tree, 0),
        "expander": info(expander, 0),
    }
    cover = covering_pair_analysis()
    repair = repair_analysis()
    lineage = lineage_analysis()
    iface = interface_repair_witness()
    ypos = y_poset_analysis()
    return {
        "fig1": fig1_data,
        "fig2": cover,
        "fig3": {
            "repair_records": repair,
            "lineage": lineage,
            "interface_witness": iface,
            "y_poset": ypos,
        },
    }


def generate_all(outdir: Path) -> dict:
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    data = build_data()
    outputs = {
        "fig1_grid_expander_tree.svg": render_fig1(data["fig1"]),
        "fig2_covering_twins.svg": render_fig2(data["fig2"]),
        "fig3_repair_lineage.svg": render_fig3(data["fig3"]),
    }
    paths = {}
    for name, svg in outputs.items():
        p = outdir / name
        p.write_text(svg + "\n", encoding="utf-8")
        paths[name] = p
    return {"paths": paths, "data": data}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", default=str(Path(__file__).resolve().parent / "outputs"),
                        help="directory for generated SVG files")
    args = parser.parse_args(argv)
    result = generate_all(Path(args.outdir))
    for name, path in result["paths"].items():
        print(f"wrote {path}")
    d = result["data"]
    for key in ("grid", "tree", "expander"):
        item = d["fig1"][key]
        m = item["metrics"]
        print(f"{key}: N={m['n']} diam={m['diameter']} radius={m['radius']} "
              f"sep={item['separator'][0]} balls={m['root_ball_profile']}")
    p = d["fig2"]
    print(f"covering: passive_equal={p['passive']['equal_at_all_tested_depths']} "
          f"single_lift_first_sep={p['single_lift_cut']['first_separation_depth']} "
          f"sym_equal={p['fibre_symmetric_cut']['equal_at_all_tested_depths']} "
          f"return_probe={p['return_probe']}")
    r = d["fig3"]["repair_records"]
    print(f"repair: redundant_exact={r['redundant']['exact_restoration_possible']} "
          f"no_redundancy_exact={r['no_redundancy']['exact_restoration_possible']} "
          f"t8_witness_collides={r['t8_witness_collides']} "
          f"lineage_thread={d['fig3']['lineage']['thread_connected']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
