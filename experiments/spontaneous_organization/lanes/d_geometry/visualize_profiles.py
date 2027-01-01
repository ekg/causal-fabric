"""Accessible SVG visualizations for lane D, regenerated from data/results.json.

Run: python3 visualize_profiles.py [--check]
Writes visualizations/*.svg and visualizations/metadata.json.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from typing import Any, Dict, List, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "results.json")
VIS = os.path.join(HERE, "visualizations")

PALETTE = [
    "#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e",
    "#8c564b", "#17becf", "#7f7f7f", "#bcbd22", "#e377c2",
]
DASHES = ["", "6,3", "2,2", "8,3,2,3", "1,2", "10,4", "4,2", ""]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _svg_open(title: str, desc: str, width: int = 980, height: int = 600) -> List[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'  <title id="title">{title}</title>',
        f'  <desc id="desc">{desc}</desc>',
        f'  <rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
    ]


def _text(x: float, y: float, s: str, size: int = 12, weight: str = "normal", fill: str = "#111111", anchor: str = "start") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans, Arial, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def _line_chart(
    title: str, desc: str, xlabel: str, ylabel: str,
    series: Dict[str, List[Tuple[float, float]]],
    ymax: float, width: int = 980, height: int = 620,
) -> str:
    left, right, top, bottom = 80, 240, 64, 76
    plot_w = width - left - right
    plot_h = height - top - bottom
    xmax = max(x for pts in series.values() for x, _ in pts)
    lines = _svg_open(title, desc, width, height)
    # axes
    lines.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#333" stroke-width="1"/>')
    lines.append(f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#333" stroke-width="1"/>')
    # grid/ticks y
    for i in range(5):
        val = ymax * i / 4
        y = top + plot_h - (val / ymax) * plot_h
        lines.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#e5e5e5" stroke-width="1"/>')
        lines.append(_text(left - 8, y + 4, f"{val:g}", size=11, anchor="end"))
    # x ticks
    nticks = min(int(xmax), 8)
    for i in range(nticks + 1):
        val = xmax * i / nticks if nticks else 0
        x = left + (val / xmax) * plot_w
        lines.append(_text(x, top + plot_h + 18, f"{val:g}", size=11, anchor="middle"))
    lines.append(_text(left + plot_w / 2, height - 24, xlabel, size=13, anchor="middle", weight="bold"))
    lines.append(
        f'<text x="22" y="{top + plot_h / 2:.1f}" font-family="DejaVu Sans, Arial, sans-serif" font-size="13" font-weight="bold" fill="#111" transform="rotate(-90 22 {top + plot_h / 2:.1f})" text-anchor="middle">{ylabel}</text>'
    )
    # series
    for idx, (name, pts) in enumerate(series.items()):
        color = PALETTE[idx % len(PALETTE)]
        dash = DASHES[idx % len(DASHES)]
        coords = []
        for x, y in pts:
            px = left + (x / xmax) * plot_w
            py = top + plot_h - (min(y, ymax) / ymax) * plot_h
            coords.append(f"{px:.1f},{py:.1f}")
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'<polyline points="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="2.2"{dash_attr}/>')
        for x, y in pts:
            px = left + (x / xmax) * plot_w
            py = top + plot_h - (min(y, ymax) / ymax) * plot_h
            lines.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{color}"/>')
        # legend entry
        ly = top + 6 + idx * 22
        lines.append(f'<line x1="{left + plot_w + 18}" y1="{ly}" x2="{left + plot_w + 54}" y2="{ly}" stroke="{color}" stroke-width="2.4"{dash_attr}/>')
        lines.append(_text(left + plot_w + 62, ly + 4, name, size=12))
    lines.append("</svg>")
    return "\n".join(lines)


def build_all() -> Dict[str, Any]:
    os.makedirs(VIS, exist_ok=True)
    with open(DATA) as fh:
        results = json.load(fh)

    # Figure 1: mean ball profiles at n=64
    order = ["path64", "cycle64", "grid8x8", "torus8x8", "cube_Q6", "expander64_3regular", "binary_tree64", "star64", "complete64"]
    series = {}
    for topo in order:
        prof = results["structural_n64"][topo]["ball_profiles"]
        series[topo] = [(p["k"], p["mean"]) for p in prof]
    svg1 = _line_chart(
        "Mean causal horizon ball size versus dependency depth on n=64 worlds",
        "Exact mean number of sites within behavioral-influence path distance k of a site, for nine n=64 network families. Curves are computed on the behaviorally derived influence graph (equal to declared adjacency under the uniform rule family). Star and complete saturate at depth 1-2; path/cycle grow linearly; grid/torus grow faster; cube_Q6 has lower diameter than torus8x8 yet larger early ball volumes; binary tree and expander show distinct profiles. This is not a scalar dimension claim.",
        "causal dependency depth k (number of event influence arcs)", "mean |H_i(k)| over sites", series, ymax=64.0,
    )

    # Figure 2: min edge boundary profiles at n=16
    iso_order = ["path16", "star16", "grid4x4", "expander16_3regular", "torus4x4", "cube_Q4", "complete16"]
    series2 = {}
    for topo in iso_order:
        rows = results["structural_n16"][topo]["isoperimetry_profile"]
        series2[topo] = [(r["m"], r["min_edge_boundary"]) for r in rows if r["m"] <= 8]
    svg2 = _line_chart(
        "Exact minimum edge boundary by subset size on n=16 worlds",
        "Exact minimum number of edges leaving an m-site subset, enumerated over all subsets for each m=1..8. path16 and star16 achieve boundary 1 but have edge connectivity 1; complete16 has boundary m(16-m); grid4x4 reaches 4; expander16 reaches 6 at m=8 (above grid4x4=4 but below torus4x4/Q4=8); cube_Q4 and torus4x4 are graph-isomorphic and yield identical profiles. Star boundary 1 and path boundary 1 are distinguished by connectivity and horizon growth, not by boundary alone.",
        "subset size m", "minimum edge boundary", series2, ymax=70.0,
    )

    # Figure 3: matched-budget accessible goal states and redundancy range at n=8
    n8_order = ["path8", "cycle8", "grid2x4", "star8", "wagner_M8", "cube_Q3", "complete8"]
    width, height = 980, 600
    left, top, plot_w, plot_h = 90, 80, 780, 400
    lines = _svg_open(
        "Matched-budget goal-state multiplicity and local producer redundancy on n=8 worlds",
        "Bars show the exact number of distinct goal states reachable within the matched five-event budget from the canonical two-raw preparation on each n=8 topology; numbers above bars give the minimum-maximum producer_sum range over all such goal states. Every topology reaches a goal in exactly five events, so formation success is topology-invariant; accessible goal multiplicity and producer redundancy vary (path8 3 goal states, range 6-7; star8 210, 6; complete8 560, 14).",
        width, height,
    )
    counts = [results["finite_worlds"][t]["formation"]["goal_states_budget_5"] for t in n8_order]
    maxc = max(counts)
    bar_w = plot_w / len(n8_order) * 0.62
    lines.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#333" stroke-width="1"/>')
    lines.append(f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#333" stroke-width="1"/>')
    for i in range(5):
        val = maxc * i / 4
        y = top + plot_h - (val / maxc) * plot_h
        lines.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#e5e5e5" stroke-width="1"/>')
        lines.append(_text(left - 8, y + 4, f"{val:.0f}", size=11, anchor="end"))
    for idx, topo in enumerate(n8_order):
        c = counts[idx]
        cx = left + (idx + 0.5) * plot_w / len(n8_order)
        h = (c / maxc) * plot_h
        y = top + plot_h - h
        color = PALETTE[idx % len(PALETTE)]
        lines.append(f'<rect x="{cx - bar_w / 2:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" fill="{color}" stroke="#333" stroke-width="0.8"/>')
        lines.append(_text(cx, y - 18, str(c), size=12, anchor="middle", weight="bold"))
        hist = results["finite_worlds"][topo]["formation"]["producer_sum_histogram_over_all_goal_states_5"]
        keys = sorted(int(k) for k in hist)
        lines.append(_text(cx, y - 5, f"prod {keys[0]}" + (f"-{keys[-1]}" if keys[0] != keys[-1] else ""), size=10, anchor="middle", fill="#333"))
        lines.append(_text(cx, top + plot_h + 22, topo, size=11, anchor="middle"))
    lines.append(_text(left + plot_w / 2, height - 42, "distinct goal states reachable within matched 5-event budget", size=13, anchor="middle", weight="bold"))
    lines.append(_text(left + plot_w / 2, height - 22, "every n=8 world reaches goal in exactly 5 events; producer_sum is a local redundancy proxy on the 5-site core", size=11, anchor="middle", fill="#333"))
    lines.append("</svg>")
    svg3 = "\n".join(lines)

    files = {
        "horizon_growth_n64.svg": svg1,
        "boundary_profiles_n16.svg": svg2,
        "matched_budget_n8.svg": svg3,
    }
    hashes = {}
    for name, content in files.items():
        path = os.path.join(VIS, name)
        with open(path, "w") as fh:
            fh.write(content)
        hashes[name] = sha256_file(path)

    metadata = {
        "schema": "d_emergent_geometry_visualizations_v1",
        "raw_results_file": "data/results.json",
        "raw_results_sha256": sha256_file(DATA),
        "figures": [
            {
                "file": "horizon_growth_n64.svg",
                "role": "causal horizon growth profiles at n=64 (not a scalar dimension claim)",
                "title": "Mean causal horizon ball size versus dependency depth on n=64 worlds",
                "sha256": hashes["horizon_growth_n64.svg"],
                "semantics": "polyline series are mean |H_i(k)| on behaviorally derived influence graphs for nine n=64 families; exact values in data/results.json structural_n64",
            },
            {
                "file": "boundary_profiles_n16.svg",
                "role": "exact isoperimetric boundary profiles at n=16",
                "title": "Exact minimum edge boundary by subset size on n=16 worlds",
                "sha256": hashes["boundary_profiles_n16.svg"],
                "semantics": "exact minimum edge boundary over all m-subsets, m=1..8; companion vertex-boundary values in structural_n16.isoperimetry_profile",
            },
            {
                "file": "matched_budget_n8.svg",
                "role": "matched-budget goal multiplicity and producer redundancy at n=8",
                "title": "Matched-budget goal-state multiplicity and local producer redundancy on n=8 worlds",
                "sha256": hashes["matched_budget_n8.svg"],
                "semantics": "bar height is formation.goal_states_budget_5; bar label producer_sum range over all budget-5 goal states; all worlds have formation min 5",
            },
        ],
        "accessibility": "each SVG has role=img, <title>, <desc>, direct text labels, distinct colours plus dash/markers, and does not rely on colour alone for identification in text tables",
    }
    with open(os.path.join(VIS, "metadata.json"), "w") as fh:
        json.dump(metadata, fh, indent=2, sort_keys=True)
    return metadata


def check() -> int:
    meta_path = os.path.join(VIS, "metadata.json")
    if not os.path.exists(meta_path):
        print("FAIL metadata missing")
        return 1
    with open(meta_path) as fh:
        meta = json.load(fh)
    errors = []
    if meta.get("raw_results_sha256") != sha256_file(DATA):
        errors.append("raw results sha256 mismatch")
    for fig in meta.get("figures", []):
        path = os.path.join(VIS, fig["file"])
        if not os.path.exists(path):
            errors.append(f"missing {fig['file']}")
            continue
        if sha256_file(path) != fig["sha256"]:
            errors.append(f"sha mismatch {fig['file']}")
        txt = open(path).read()
        for token in ('role="img"', "<title", "<desc"):
            if token not in txt:
                errors.append(f"{fig['file']} missing {token}")
    print(json.dumps({"ok": not errors, "checked": len(meta.get("figures", [])), "errors": errors}))
    return 0 if not errors else 1


def main() -> int:
    if "--check" in sys.argv:
        return check()
    meta = build_all()
    print(json.dumps({"figures": [f["file"] for f in meta["figures"]], "raw_sha256": meta["raw_results_sha256"]}, indent=2))
    return check()


if __name__ == "__main__":
    sys.exit(main())
