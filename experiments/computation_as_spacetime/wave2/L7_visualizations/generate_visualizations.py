#!/usr/bin/env python3
"""L7 visualizations for Computation as Spacetime (Wave 2).

Standalone, deterministic, Python-stdlib-only generator producing three
self-contained SVG figures:

  fig1_ca_glider_fabric.svg -- complete spacetime causal fabric of a small
      ECA with one glider highlighted by an intrinsic (order+label) rule;
  fig2_foliations.svg -- the same causal fabric under two different
      linked antichain foliations (presentations);
  fig3_parity_obstruction.svg -- local-to-global compatibility obstruction
      in a parity constraint network (odd vs even cycle).

No coordinates, object labels, or temporal slices enter the object-detection
predicate: it uses only the event set, the reachability order, and event
labels. Coordinates used for drawing are a declared presentation only.

Run:
    python3 generate_visualizations.py [--outdir DIR]
"""

from __future__ import annotations

import argparse
import colorsys
import itertools
from collections import Counter, defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

W_DEFAULT = 13
T_DEFAULT = 9
SEED_DEFAULT = (2, 3)  # adjacent pair of live cells at t = 0
RULE_NUMBER = 80  # ECA 80: 110 -> 1, 100 -> 1, all other neighborhoods -> 0

FONT = "Helvetica, Arial, sans-serif"
MONO = "DejaVu Sans Mono, Liberation Mono, Consolas, monospace"


# ---------------------------------------------------------------------------
# Finite cellular automaton and complete causal fabric
# ---------------------------------------------------------------------------

def eca_table(rule_number: int) -> dict[tuple[int, int, int], int]:
    """Truth table of an elementary CA, keyed by (left, centre, right)."""
    neighborhoods = list(itertools.product((1, 0), repeat=3))
    bits = [(rule_number >> (7 - i)) & 1 for i in range(8)]
    return dict(zip(neighborhoods, bits))


def simulate_eca(
    width: int = W_DEFAULT,
    steps: int = T_DEFAULT,
    seeds: tuple[int, ...] = SEED_DEFAULT,
    rule_number: int = RULE_NUMBER,
    boundary: int = 0,
) -> list[list[int]]:
    """Finite open-boundary (fixed zero outside) ECA spacetime rows."""
    table = eca_table(rule_number)
    row = [0] * width
    for x in seeds:
        if not 0 <= x < width:
            raise ValueError(f"seed {x} outside width {width}")
        row[x] = 1
    grid = [row]
    for _ in range(steps - 1):
        prev = grid[-1]
        nxt = []
        for x in range(width):
            left = prev[x - 1] if x > 0 else boundary
            centre = prev[x]
            right = prev[x + 1] if x + 1 < width else boundary
            nxt.append(table[(left, centre, right)])
        grid.append(nxt)
    return grid


def build_fabric(
    width: int = W_DEFAULT,
    steps: int = T_DEFAULT,
    seeds: tuple[int, ...] = SEED_DEFAULT,
    rule_number: int = RULE_NUMBER,
) -> dict:
    """Build F = (E, covers, labels, reaches).

    E is all sites x in [0, width) and times t in [0, steps).  Covers run from
    (x, t) to (x + dx, t + 1) for dx in {-1, 0, 1} when both endpoints are in E.
    No temporal slice or spatial coordinate is privileged in the order: the
    layers are only the generating presentation of this finite fabric.
    """
    grid = simulate_eca(width, steps, seeds, rule_number)
    events = [(x, t) for t in range(steps) for x in range(width)]
    labels = {(x, t): grid[t][x] for x in range(width) for t in range(steps)}
    covers = []
    for t in range(steps - 1):
        for x in range(width):
            for dx in (-1, 0, 1):
                nx = x + dx
                if 0 <= nx < width:
                    covers.append(((x, t), (nx, t + 1)))
    reaches = reachability(events, covers)
    return {
        "width": width,
        "steps": steps,
        "rule_number": rule_number,
        "seeds": tuple(seeds),
        "grid": grid,
        "events": events,
        "labels": labels,
        "covers": covers,
        "reaches": reaches,
    }


def reachability(events: list, covers: list) -> dict:
    """Transitive closure of the cover relation: reaches[u] = {v : u < v}."""
    succ = {e: [] for e in events}
    for u, v in covers:
        succ[u].append(v)
    out = {}
    for e in events:
        seen = set()
        stack = list(succ[e])
        while stack:
            v = stack.pop()
            if v not in seen:
                seen.add(v)
                stack.extend(succ[v])
        out[e] = seen
    return out


def comparability_components(nodes: list, reaches: dict) -> list[list]:
    """Connected components of the undirected comparability graph on nodes."""
    node_set = set(nodes)
    adj = {u: set() for u in nodes}
    for u in nodes:
        for v in reaches[u]:
            if v in node_set:
                adj[u].add(v)
                adj[v].add(u)
    seen = set()
    comps = []
    for start in nodes:
        if start in seen:
            continue
        comp = []
        stack = [start]
        seen.add(start)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(sorted(comp, key=lambda e: (e[1], e[0])))
    comps.sort(key=lambda c: (-len(c), c))
    return comps


def detect_intrinsic_object(fabric: dict) -> dict:
    """Detect the background-relative defect component using only (E, <, labels).

    Rule: background label = modal event label; defect support D = events whose
    label differs from background; objects = maximal comparability-connected
    components of D.  The largest component is reported (and flagged unique if
    there is exactly one).  No event coordinate or supplied object template is
    used.
    """
    events = fabric["events"]
    labels = fabric["labels"]
    reaches = fabric["reaches"]
    counts = Counter(labels[e] for e in events)
    background, _ = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    defects = [e for e in events if labels[e] != background]
    comps = comparability_components(defects, reaches)
    primary = comps[0] if comps else []
    return {
        "background_label": background,
        "label_counts": dict(sorted(counts.items())),
        "defect_support": sorted(defects, key=lambda e: (e[1], e[0])),
        "components": comps,
        "component_count": len(comps),
        "object_events": primary,
        "unique_component": len(comps) == 1,
    }


def max_matching_size(nodes: list, reaches: dict) -> int:
    """Maximum bipartite matching for Dilworth's theorem."""
    nodes = list(nodes)
    reach_sets = {u: set(reaches.get(u, ())) & set(nodes) for u in nodes}
    match_right: dict = {}

    def augment(u, seen):
        for v in reach_sets[u]:
            if v in seen:
                continue
            seen.add(v)
            if v not in match_right or augment(match_right[v], seen):
                match_right[v] = u
                return True
        return False

    return sum(1 for u in nodes if augment(u, set()))


def poset_width(nodes: list, reaches: dict) -> int:
    """Width of the induced subposet (Dilworth: |P| - max matching)."""
    return len(nodes) - max_matching_size(nodes, reaches)


def poset_height(nodes: list, reaches: dict) -> int:
    """Height (longest chain cardinality) of the induced subposet."""
    nodes = list(nodes)
    ordered = sorted(nodes, key=lambda e: (e[1], e[0]))
    dp = {}
    for v in ordered:
        best = 0
        for u in nodes:
            if v in reaches.get(u, ()):
                best = max(best, dp.get(u, 1))
        dp[v] = best + 1
    return max(dp.values()) if dp else 0


def cover_connected(nodes: list, covers: list) -> bool:
    """Whether the undirected graph of induced cover edges is connected."""
    node_set = set(nodes)
    adj = {u: set() for u in nodes}
    for u, v in covers:
        if u in node_set and v in node_set:
            adj[u].add(v)
            adj[v].add(u)
    if not nodes:
        return False
    seen = {nodes[0]}
    stack = [nodes[0]]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(nodes)


# ---------------------------------------------------------------------------
# Foliations (antichain slicings) of the same fabric
# ---------------------------------------------------------------------------

def standard_slice(e: tuple[int, int]) -> int:
    """Horizontal slicing: equal-time layers, T_h(x,t) = t."""
    return e[1]


def tilted_slice(e: tuple[int, int]) -> int:
    """Tilted slicing S(x,t) = 2t + x, with boundary singletons merged.

    Raw keys 0 and 1 are merged into one slice (two same-time events at the
    initial boundary), and raw keys 27 and 28 are merged into one slice (two
    same-time events at the final boundary).  The result is a 27-slice linked
    antichain foliation for this finite fabric.
    """
    x, t = e
    raw = 2 * t + x
    if raw <= 1:
        return 0
    if raw >= 27:
        return 26
    return raw - 1


def analyze_slicing(fabric: dict, slice_fn) -> dict:
    """Check the foliation axioms used here for a slicing map on a finite E."""
    events = fabric["events"]
    reaches = fabric["reaches"]
    fibers: dict[int, list] = defaultdict(list)
    for e in events:
        fibers[slice_fn(e)].append(e)
    keys = sorted(fibers)
    fibers = {k: sorted(fibers[k], key=lambda e: (e[1], e[0])) for k in keys}

    order_preserving = all(
        slice_fn(u) < slice_fn(v) for u in events for v in reaches[u]
    )
    antichain_fibers = all(
        not any(v in reaches[u] for u in members for v in members if u != v)
        for members in fibers.values()
    )
    adjacent_linked = all(
        any(v in reaches[u] for u in fibers[a] for v in fibers[b])
        for a, b in zip(keys, keys[1:])
    )
    partition = sorted(tuple(sorted(members)) for members in fibers.values())
    return {
        "keys": keys,
        "fibers": fibers,
        "slice_count": len(keys),
        "partition": partition,
        "order_preserving": order_preserving,
        "antichain_fibers": antichain_fibers,
        "adjacent_linked": adjacent_linked,
        "linked_foliation": bool(order_preserving and antichain_fibers and adjacent_linked),
    }


def slicing_linearization(fabric: dict, slice_fn) -> list:
    """A linear extension refining the slicing: order by slice key, tie-break."""
    return sorted(
        fabric["events"],
        key=lambda e: (slice_fn(e), e[1], e[0]),
    )


def is_linear_extension(fabric: dict, order: list) -> bool:
    pos = {e: i for i, e in enumerate(order)}
    if len(order) != len(fabric["events"]):
        return False
    return all(pos[u] < pos[v] for u in fabric["events"] for v in fabric["reaches"][u])


# ---------------------------------------------------------------------------
# Parity constraint networks
# ---------------------------------------------------------------------------

def xor_constraints_analysis(num_variables: int, edges: list[tuple[int, int, int]]):
    """Exhaustively analyse constraints x_i XOR x_j = b on a graph.

    Returns local pair counts, pair-of-edges counts, and global solutions.
    """
    n = num_variables
    assignments = list(itertools.product((0, 1), repeat=n))
    per_edge = []
    for i, j, b in edges:
        sat = [a for a in assignments if (a[i] ^ a[j]) == b]
        per_edge.append(sat)
    per_edge_pair = []
    for e1, e2 in itertools.combinations(range(len(edges)), 2):
        sat = [
            a for a in assignments
            if (a[edges[e1][0]] ^ a[edges[e1][1]]) == edges[e1][2]
            and (a[edges[e2][0]] ^ a[edges[e2][1]]) == edges[e2][2]
        ]
        per_edge_pair.append(sat)
    global_solutions = [
        a for a in assignments
        if all((a[i] ^ a[j]) == b for i, j, b in edges)
    ]
    return {
        "n": n,
        "edges": edges,
        "total_assignments": len(assignments),
        "pair_counts": [len(s) for s in per_edge],
        "edge_pair_counts": [len(s) for s in per_edge_pair],
        "global_solutions": ["".join(map(str, a)) for a in global_solutions],
        "global_count": len(global_solutions),
    }


def parity_triangle_analysis():
    # x=0, y=1, z=2; all three pairwise XORs forced to 1
    return xor_constraints_analysis(3, [(0, 1, 1), (1, 2, 1), (2, 0, 1)])


def parity_square_analysis():
    # x=0, y=1, z=2, w=3; all four cycle XORs forced to 1
    return xor_constraints_analysis(4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 0, 1)])


# ---------------------------------------------------------------------------
# SVG helpers
# ---------------------------------------------------------------------------

def _header(w: int, h: int, title: str, desc: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">',
        f"<title>{escape(title)}</title>",
        f"<desc>{escape(desc)}</desc>",
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#fbfcfe"/>',
    ]


def _text(x, y, s, size=13, fill="#1f2937", weight="normal",
          anchor="start", family=FONT, opacity=None) -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{op}>{escape(str(s))}</text>'
    )


def _line(x1, y1, x2, y2, stroke="#cbd5e1", width=1.0, opacity=None,
          dash=None, cap="round") -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="{cap}"{op}{da}/>'
    )


def _circle(cx, cy, r, fill, stroke="none", width=1.0, opacity=None) -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{width}"{op}/>'
    )


def _rect(x, y, w, h, fill="none", stroke="none", width=1.0, rx=0, opacity=None) -> str:
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{op}/>'
    )


def _polyline(points, stroke, width=2.0, opacity=1.0) -> str:
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return (
        f'<polyline points="{pts}" fill="none" stroke="{stroke}" '
        f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" '
        f'opacity="{opacity}"/>'
    )


def slice_color(index: int, count: int) -> str:
    """Deterministic blue -> warm gradient for slice indices."""
    frac = 0.0 if count <= 1 else index / (count - 1)
    hue = (0.60 - 0.56 * frac) % 1.0
    r, g, b = colorsys.hls_to_rgb(hue, 0.55, 0.62)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


# ---------------------------------------------------------------------------
# Figure 1: complete causal fabric with intrinsic glider
# ---------------------------------------------------------------------------

def render_fig1(fabric: dict, detection: dict) -> str:
    width_events = fabric["width"]
    steps = fabric["steps"]
    labels = fabric["labels"]
    covers = fabric["covers"]
    obj = set(detection["object_events"])
    comps = detection["components"]
    bg = detection["background_label"]
    obj_list = detection["object_events"]
    w_obj = poset_width(obj_list, fabric["reaches"])
    h_obj = poset_height(obj_list, fabric["reaches"])

    cell = 42
    top = 112
    grid_w = width_events * cell
    grid_h = steps * cell
    canvas_w = 1000
    left = (canvas_w - grid_w) // 2
    canvas_h = top + grid_h + 172

    def cx(x):
        return left + x * cell + cell / 2

    def cy(t):
        return top + t * cell + cell / 2

    def node(e):
        return cx(e[0]), cy(e[1])

    out = _header(
        canvas_w,
        canvas_h,
        "L7.1 Complete spacetime causal fabric with intrinsic glider",
        "Finite ECA 80 spacetime: all events and causal cover edges; orange "
        "worldtube is the unique maximal comparability-connected non-background "
        "defect component, detected from (E, <, labels) only.",
    )
    out.append(_text(28, 36, "L7.1  Complete spacetime causal fabric — one intrinsic glider",
                     size=20, weight="bold", fill="#0f172a"))
    out.append(_text(28, 60,
                     "ECA rule 80 (110, 100 → 1; otherwise 0), finite open-boundary fabric. "
                     "All 117 events retained; gray edges are direct causal covers (closure = ≺).",
                     size=12.2, fill="#475569"))
    out.append(_text(28, 80,
                     "Axes show the generating presentation only (x horizontal, t downward); "
                     "they are not supplied to the object detector.",
                     size=11.6, fill="#64748b"))
    out.append(_text(left + grid_w / 2, top - 14, "space x  (presentation)",
                     size=12, fill="#475569", anchor="middle"))
    # Rotated time label
    out.append(
        f'<text x="{left - 78}" y="{top + grid_h / 2:.1f}" font-family="{FONT}" font-size="12" '
        f'fill="#475569" text-anchor="middle" '
        f'transform="rotate(-90 {left - 78} {top + grid_h / 2:.1f})">presentation time t (downwards)</text>'
    )

    # soft background worldtube band (presentation aid)
    # D at time t is pair x = 2+t, 3+t for this example.
    x_left_0 = cx(2) - 0.42 * cell
    x_right_0 = cx(3) + 0.42 * cell
    x_left_end = cx(2 + (steps - 1)) - 0.42 * cell
    x_right_end = cx(3 + (steps - 1)) + 0.42 * cell
    y_top_band = cy(0) - 0.34 * cell
    y_bot_band = cy(steps - 1) + 0.34 * cell
    out.append(
        f'<polygon points="{x_left_0:.2f},{y_top_band:.2f} '
        f'{x_left_end:.2f},{y_bot_band:.2f} {x_right_end:.2f},{y_bot_band:.2f} '
        f'{x_right_0:.2f},{y_top_band:.2f}" fill="#f59f00" opacity="0.10"/>'
    )

    # cover edges: all events included
    for u, v in covers:
        x1, y1 = node(u)
        x2, y2 = node(v)
        in_obj = u in obj and v in obj
        if in_obj:
            continue
        out.append(_line(x1, y1, x2, y2, stroke="#cfd8e3", width=1.0, opacity=0.85))

    # highlighted cover edges within object
    for u, v in covers:
        if u in obj and v in obj:
            x1, y1 = node(u)
            x2, y2 = node(v)
            out.append(_line(x1, y1, x2, y2, stroke="#d9480f", width=3.2, opacity=0.92))

    # ticks / presentation labels
    for x in range(width_events):
        out.append(_text(cx(x), top + grid_h + 18, str(x), size=10.5,
                         fill="#94a3b8", anchor="middle", family=MONO))
    for t in range(steps):
        out.append(_text(left - 16, cy(t) + 4, str(t), size=10.5,
                         fill="#94a3b8", anchor="end", family=MONO))

    # events
    for e in fabric["events"]:
        x, y = node(e)
        if e in obj:
            out.append(_circle(x, y, 13.5, fill="none", stroke="#f59f00", width=2.0, opacity=0.85))
            out.append(_circle(x, y, 6.4, fill="#e8590c", stroke="#7c2d12", width=1.1))
        else:
            fill = "#cbd5e1" if labels[e] == bg else "#94a3b8"
            out.append(_circle(x, y, 4.0, fill=fill, stroke="#b8c2cf", width=0.7))

    # legend and structural facts
    ly = top + grid_h + 46
    out.append(_circle(40, ly - 4, 5.0, fill="#cbd5e1", stroke="#b8c2cf", width=0.8))
    out.append(_text(52, ly, "event with background label λ = 0", size=11.4, fill="#334155"))
    out.append(_circle(290, ly - 4, 5.6, fill="#e8590c", stroke="#7c2d12", width=1.0))
    out.append(_text(303, ly, "event with λ = 1 (defect support D)", size=11.4, fill="#334155"))
    out.append(_line(545, ly - 4, 575, ly - 4, stroke="#d9480f", width=3.2))
    out.append(_text(583, ly, "cover within D", size=11.4, fill="#334155"))
    out.append(_line(705, ly - 4, 735, ly - 4, stroke="#cfd8e3", width=1.2))
    out.append(_text(743, ly, "cover of complete fabric", size=11.4, fill="#334155"))

    ly2 = ly + 26
    out.append(_text(40, ly2,
                     "Intrinsic rule (uses only E, ≺, λ): background = modal label; "
                     "D = unique maximal comparability-connected defect component.",
                     size=11.4, fill="#334155"))
    ly3 = ly2 + 22
    out.append(_text(40, ly3,
                     f"Detected: |E| = {len(fabric['events'])}, |D| = {len(obj_list)}, "
                     f"width(D) = {w_obj}, height(D) = {h_obj}, components = {len(comps)}. "
                     "No coordinate, object label, or slice enters detection.",
                     size=11.4, fill="#334155"))
    ly4 = ly3 + 22
    out.append(_text(40, ly4,
                     "D is a background-relative vacuum defect: the infinite extension carries a label-preserving "
                     "translation (x,t) ↦ (x+1,t+1); this finite open-boundary cut does not.",
                     size=11.0, fill="#64748b"))
    ly5 = ly4 + 20
    out.append(_text(40, ly5,
                     "Exact finite check, not a general theorem. Axes and tick labels are presentation only.",
                     size=11.0, fill="#64748b"))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Figure 2: two foliations of the same fabric
# ---------------------------------------------------------------------------

def render_fig2(fabric: dict, detection: dict,
                std: dict, tilt: dict) -> str:
    width_events = fabric["width"]
    steps = fabric["steps"]
    covers = fabric["covers"]
    obj = set(detection["object_events"])
    obj_list = detection["object_events"]

    cell = 31
    top = 136
    left1 = 76
    left2 = 596
    grid_w = width_events * cell
    grid_h = steps * cell
    canvas_w = left2 + grid_w + 46
    canvas_h = top + grid_h + 152

    out = _header(
        canvas_w,
        canvas_h,
        "L7.2 Two foliations of the same causal fabric",
        "The same 117-event ECA 80 fabric drawn under two distinct linked "
        "antichain foliations. Slice colors and connectors are presentation "
        "choices; the causal order and event labels are identical.",
    )
    out.append(_text(28, 36, "L7.2  Same causal fabric, two different foliations",
                     size=20, weight="bold", fill="#0f172a"))
    out.append(_text(28, 59,
                     "Identical E, covers, labels and object D as Fig. 1. Left: horizontal slicing T_h(x,t)=t. "
                     "Right: tilted slicing S(x,t)=2t+x with the two boundary singletons merged.",
                     size=12.2, fill="#475569"))
    out.append(_text(28, 79,
                     "Node fill = slice index (blue → warm); colored connectors (right) join events in the same slice "
                     "(hence incomparable); gray = causal covers; dark ring = D.",
                     size=11.5, fill="#64748b"))

    def draw_panel(left: float, slice_fn, analysis: dict, title: str, sub: str,
                   bands: bool, connectors: bool):
        out.append(_text(left, top - 28, title, size=14, weight="bold", fill="#1e293b"))
        out.append(_text(left, top - 10, sub, size=11.2, fill="#64748b"))

        def cx(x):
            return left + x * cell + cell / 2

        def cy(t):
            return top + t * cell + cell / 2

        keys = analysis["keys"]
        key_to_idx = {k: i for i, k in enumerate(keys)}
        n = len(keys)

        if bands:
            for t in range(steps):
                c = slice_color(key_to_idx[slice_fn((0, t))], n)
                out.append(_rect(left, top + t * cell, grid_w, cell, fill=c, opacity=0.09))

        # causal covers
        for u, v in covers:
            out.append(_line(cx(u[0]), cy(u[1]), cx(v[0]), cy(v[1]),
                             stroke="#cfd8e3", width=0.85, opacity=0.72))

        # same-slice connectors (non-causal grouping)
        if connectors:
            for k in keys:
                members = sorted(analysis["fibers"][k], key=lambda e: (e[1], e[0]))
                if len(members) < 2:
                    continue
                pts = [(cx(e[0]), cy(e[1])) for e in members]
                c = slice_color(key_to_idx[k], n)
                out.append(_polyline(pts, stroke=c, width=1.9, opacity=0.60))

        # events
        for e in fabric["events"]:
            x, y = cx(e[0]), cy(e[1])
            c = slice_color(key_to_idx[slice_fn(e)], n)
            if e in obj:
                out.append(_circle(x, y, 5.4, fill=c, stroke="#111827", width=1.7))
            else:
                out.append(_circle(x, y, 3.9, fill=c, stroke="#ffffff", width=0.8))

        # frame
        out.append(_rect(left - 6, top - 6, grid_w + 12, grid_h + 12,
                         fill="none", stroke="#e2e8f0", width=1.2, rx=8))

    draw_panel(left1, standard_slice, std,
               "F1 — standard slicing  T_h(x,t) = t",
               f"{std['slice_count']} slices, each an antichain; linked foliation = {std['linked_foliation']}",
               bands=True, connectors=False)
    draw_panel(left2, tilted_slice, tilt,
               "F2 — tilted slicing  S(x,t) = 2t + x  (endpoints merged)",
               f"{tilt['slice_count']} slices, each an antichain; linked foliation = {tilt['linked_foliation']}",
               bands=False, connectors=True)

    ly = top + grid_h + 44
    out.append(_circle(48, ly - 4, 4.4, fill="#3b82f6", stroke="#ffffff", width=0.8))
    out.append(_text(60, ly, "node color = slice index", size=11.4, fill="#334155"))
    out.append(_line(230, ly - 4, 262, ly - 4, stroke="#cfd8e3", width=1.2))
    out.append(_text(270, ly, "causal cover (direct dependency)", size=11.4, fill="#334155"))
    out.append(_circle(478, ly - 4, 5.2, fill="#94a3b8", stroke="#111827", width=1.7))
    out.append(_text(490, ly, "event of glider support D", size=11.4, fill="#334155"))
    out.append(_line(680, ly - 4, 712, ly - 4, stroke="#d97706", width=2.0))
    out.append(_text(720, ly, "same-slice connector (incomparable)", size=11.4, fill="#334155"))

    ly2 = ly + 25
    out.append(_text(48, ly2,
                     "Checked exhaustively: both maps are strictly order-preserving; every fiber is an antichain; "
                     "consecutive slices have direct causal links; partitions are distinct and cover all 117 events.",
                     size=11.4, fill="#334155"))
    ly3 = ly2 + 23
    out.append(_text(48, ly3,
                     f"F1 fibers: {std['slice_count']} × 13 events. F2 fibers: {tilt['slice_count']} slices of size "
                     f"{min(len(v) for v in tilt['fibers'].values())}–{max(len(v) for v in tilt['fibers'].values())}. "
                     f"Each slicing refines to a linear extension; both present the same intrinsic order ≺.",
                     size=11.4, fill="#334155"))
    ly4 = ly3 + 21
    out.append(_text(48, ly4,
                     "The slice assignment is presentation-dependent (not part of F); linkedness here checks the weak "
                     "Bleybel axioms (cover, antichains, direct links); no claim about the temporal strengthening.",
                     size=11.0, fill="#64748b"))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Figure 3: parity local-to-global obstruction
# ---------------------------------------------------------------------------

def _xor_table_svg(x: float, y: float) -> list[str]:
    """8-row truth table for (x,y,z) and the three triangle parities."""
    rows = []
    for a in itertools.product((0, 1), repeat=3):
        vals = [a[0] ^ a[1], a[1] ^ a[2], a[2] ^ a[0]]
        all_pass = all(v == 1 for v in vals)
        rows.append((a, vals, all_pass))

    out = []
    col_x = [x + 18, x + 46, x + 74]
    headers = ["x", "y", "z", "x⊕y", "y⊕z", "z⊕x", "all 3 = 1?"]
    hx = [x + 18, x + 46, x + 74, x + 112, x + 158, x + 204, x + 256]
    row_h = 16.0
    out.append(_rect(x, y, 360, 20 + len(rows) * row_h + 8,
                     fill="#ffffff", stroke="#dbe3ee", width=1.0, rx=6))
    for h, xx in zip(headers, hx):
        out.append(_text(xx, y + 15, h, size=10.4, weight="bold",
                         fill="#334155", family=MONO))
    out.append(_line(x + 8, y + 20, x + 352, y + 20, stroke="#e2e8f0", width=1.0))
    for r_i, (a, vals, all_pass) in enumerate(rows):
        yy = y + 35 + r_i * row_h
        if r_i % 2 == 0:
            out.append(_rect(x + 8, yy - 11.5, 344, row_h, fill="#f8fafc", rx=2))
        for xx, v in zip(col_x, a):
            out.append(_text(xx, yy, str(v), size=10.4, fill="#1e293b", family=MONO))
        for xx, v in zip(hx[3:6], vals):
            out.append(_text(xx, yy, str(v), size=10.4,
                             fill="#15803d" if v == 1 else "#b91c1c", family=MONO))
        out.append(_text(hx[6], yy, "✓" if all_pass else "✗", size=10.8,
                         fill="#15803d" if all_pass else "#b91c1c", weight="bold"))
    return out


def render_fig3(tri: dict, sq: dict) -> str:
    canvas_w, canvas_h = 1120, 640
    out = _header(
        canvas_w,
        canvas_h,
        "L7.3 Local-to-global compatibility obstruction in a parity constraint network",
        "Odd XOR cycle of length 3 has pairwise local sections but no global assignment; "
        "even cycle of length 4 has two global assignments. Exhaustive finite check.",
    )
    out.append(_text(28, 36, "L7.3  Local-to-global compatibility obstruction — XOR constraint network",
                     size=20, weight="bold", fill="#0f172a"))
    out.append(_text(28, 60,
                     "Each edge carries a locally satisfiable constraint x_i ⊕ x_j = 1. "
                     "Local and pairwise compatibility need not glue to a global section.",
                     size=12.2, fill="#475569"))

    # panel backgrounds
    out.append(_rect(28, 82, 584, 512, fill="#f8fafc", stroke="#e2e8f0", width=1.1, rx=12))
    out.append(_rect(636, 82, 456, 512, fill="#f8fafc", stroke="#e2e8f0", width=1.1, rx=12))

    # ---------------- panel A: triangle ----------------
    out.append(_text(52, 112, "A. Odd parity cycle (triangle): no global section",
                     size=15.5, weight="bold", fill="#1e293b"))

    def edge_label(x1, y1, x2, y2, text, color, lx, ly, angle=0):
        out.append(_line(x1, y1, x2, y2, stroke=color, width=4.2, cap="butt"))
        wbox, hbox = 86, 24
        out.append(_rect(lx - wbox / 2, ly - hbox / 2, wbox, hbox,
                         fill="#ffffff", stroke=color, width=1.3, rx=5))
        out.append(_text(lx, ly + 4.5, text, size=12.0, weight="bold", fill=color,
                         anchor="middle", family=MONO))

    tx, ty = 300, 184
    lx0, ly0 = 196, 330
    rx0, ry0 = 404, 330
    # triangle edges
    edge_label(tx, ty, lx0, ly0, "x⊕y=1", "#2563eb", 238, 250)
    edge_label(lx0, ly0, rx0, ry0, "y⊕z=1", "#7c3aed", 300, 330)
    edge_label(rx0, ry0, tx, ty, "z⊕x=1", "#db2777", 362, 250)
    # vertices
    for (vx, vy), name, col in [((tx, ty), "x", "#2563eb"),
                                ((lx0, ly0), "y", "#7c3aed"),
                                ((rx0, ry0), "z", "#db2777")]:
        out.append(_circle(vx, vy, 21, fill="#ffffff", stroke=col, width=2.4))
        out.append(_text(vx, vy + 5.5, name, size=15, weight="bold", fill=col,
                         anchor="middle", family=MONO))

    total_tri = tri["total_assignments"]
    out.append(_text(52, 368,
                     f"Local sections: each edge alone {tri['pair_counts'][0]}/{total_tri} assignments; "
                     f"each pair of edges {tri['edge_pair_counts'][0]}/{total_tri};",
                     size=11.8, fill="#334155"))
    out.append(_text(52, 386,
                     f"all three edges: {tri['global_count']}/{total_tri} global assignments (exhaustive check).",
                     size=11.8, fill="#334155"))
    out.append(_text(52, 406,
                     "XOR of the three equations: (x⊕y)⊕(y⊕z)⊕(z⊕x) = 0, but 1⊕1⊕1 = 1. "
                     "Contradiction.",
                     size=11.4, fill="#b91c1c", weight="bold"))
    out.extend(_xor_table_svg(70, 418))

    # ---------------- panel B: square ----------------
    out.append(_text(660, 112, "B. Even parity cycle (square): 2 global sections",
                     size=15.5, weight="bold", fill="#0f766e"))

    sx1, sy1 = 770, 212
    sx2, sy2 = 950, 212
    sx3, sy3 = 950, 382
    sx4, sy4 = 770, 382
    green = "#0f766e"
    teal2 = "#0e7490"
    # square edges; labels placed outside the square to avoid the centre badge
    edge_label(sx1, sy1, sx2, sy2, "x⊕y=1", green, (sx1 + sx2) / 2, sy1 - 22)
    edge_label(sx2, sy2, sx3, sy3, "y⊕z=1", teal2, sx2 + 50, (sy2 + sy3) / 2)
    edge_label(sx4, sy4, sx3, sy3, "w⊕z=1", green, (sx3 + sx4) / 2, sy3 + 22)
    edge_label(sx1, sy1, sx4, sy4, "x⊕w=1", teal2, sx1 - 50, (sy1 + sy4) / 2)
    for (vx, vy), name in [((sx1, sy1), "x"), ((sx2, sy2), "y"),
                           ((sx3, sy3), "z"), ((sx4, sy4), "w")]:
        out.append(_circle(vx, vy, 21, fill="#ffffff", stroke=green, width=2.4))
        out.append(_text(vx, vy + 5.5, name, size=15, weight="bold", fill=green,
                         anchor="middle", family=MONO))

    # centre badge
    out.append(_rect(790, 258, 150, 78, fill="#ecfdf5", stroke="#6ee7b7", width=1.4, rx=10))
    out.append(_text(865, 283, "✓  2 global sections", size=12.8, weight="bold",
                     fill="#047857", anchor="middle"))
    for i, sol in enumerate(sq["global_solutions"]):
        out.append(_text(865, 306 + i * 18, f"(x,y,z,w)={sol}", size=11.4,
                         fill="#065f46", anchor="middle", family=MONO))

    total_sq = sq["total_assignments"]
    out.append(_text(660, 436,
                     f"Exhaustive: {sq['global_count']}/{total_sq} assignments satisfy all four edges; "
                     f"each edge alone {sq['pair_counts'][0]}/{total_sq};",
                     size=11.0, fill="#334155"))
    out.append(_text(660, 453,
                     f"each pair of edges {sq['edge_pair_counts'][0]}/{total_sq}. "
                     "XOR of all four equations: 0 = 0 (consistent).",
                     size=11.0, fill="#0f766e", weight="bold"))
    out.append(_text(660, 479,
                     "Local sections on the four edges glue: the parity defect around the",
                     size=11.0, fill="#475569"))
    out.append(_text(660, 496,
                     "cycle is even. The triangle's odd cycle has defect 1: no global section.",
                     size=11.0, fill="#475569"))
    out.append(_text(660, 522,
                     "Sheaf-style reading: local sections may fail to glue (Abramsky &",
                     size=10.4, fill="#64748b"))
    out.append(_text(660, 538,
                     "Brandenburger 2011, arXiv:1102.0264). Exact finite XOR constraint",
                     size=10.4, fill="#64748b"))
    out.append(_text(660, 554,
                     "network; no quantum-measurement or physical claim is made.",
                     size=10.4, fill="#64748b"))

    out.append(_text(40, 616,
                     "Computation as Spacetime — Wave 2 laboratory visualization L7. "
                     "All counts on this figure are computed by exhaustive enumeration in generate_visualizations.py.",
                     size=10.5, fill="#94a3b8"))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Assembly / CLI
# ---------------------------------------------------------------------------

def generate_all(outdir: Path) -> dict:
    """Generate the three SVGs and return paths plus computed evidence."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    fabric = build_fabric()
    detection = detect_intrinsic_object(fabric)
    std = analyze_slicing(fabric, standard_slice)
    tilt = analyze_slicing(fabric, tilted_slice)
    tri = parity_triangle_analysis()
    sq = parity_square_analysis()

    outputs = {
        "fig1_ca_glider_fabric.svg": render_fig1(fabric, detection),
        "fig2_foliations.svg": render_fig2(fabric, detection, std, tilt),
        "fig3_parity_obstruction.svg": render_fig3(tri, sq),
    }
    paths = {}
    for name, svg in outputs.items():
        p = outdir / name
        p.write_text(svg + "\n", encoding="utf-8")
        paths[name] = p

    return {
        "paths": paths,
        "fabric": fabric,
        "detection": detection,
        "standard": std,
        "tilted": tilt,
        "triangle": tri,
        "square": sq,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", default=str(Path(__file__).resolve().parent / "outputs"),
                        help="directory for generated SVG files")
    args = parser.parse_args(argv)
    result = generate_all(Path(args.outdir))
    for name, p in result["paths"].items():
        print(f"wrote {p}")
    det = result["detection"]
    print(f"fabric: |E|={len(result['fabric']['events'])}, covers={len(result['fabric']['covers'])}, "
          f"|D|={len(det['object_events'])}, object_components={det['component_count']}")
    print(f"foliations: standard={result['standard']['slice_count']} slices "
          f"(linked={result['standard']['linked_foliation']}), "
          f"tilted={result['tilted']['slice_count']} slices "
          f"(linked={result['tilted']['linked_foliation']})")
    print(f"parity: triangle global={result['triangle']['global_count']}, "
          f"square global={result['square']['global_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
