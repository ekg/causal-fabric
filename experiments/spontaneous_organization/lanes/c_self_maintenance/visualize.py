"""Accessible SVG + metadata for Lane C self-maintenance trajectories."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

HERE = Path(__file__).resolve().parent
for _p in (str(HERE),):
    if _p not in sys.path:
        sys.path.append(_p)
import c_world as cw  # noqa: E402

RAW = HERE / "data" / "raw.json"
VIZ = HERE / "visualizations"
SVG = VIZ / "lane_c_self_maintenance.svg"
META = VIZ / "metadata.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_traj(raw: Dict[str, Any], label: str) -> Dict[str, Any]:
    for t in raw["trajectories"]:
        if t["label"] == label:
            return t
    raise KeyError(label)


def kind_for_trajectory(label: str) -> str:
    if "ring" in label or "maintenance" in label:
        return "ring"
    if "path" in label or "tree" in label:
        return "path"
    if "K4" in label or "highest_seed" in label or "extinction" in label:
        return "complete"
    return "complete"


def node_positions(kind: str, cx: float, cy: float, r: float) -> Dict[int, Tuple[float, float]]:
    if kind == "path":
        xs = [cx - 1.2 * r + k * 0.8 * r for k in range(4)]
        return {i: (xs[i], cy) for i in range(4)}
    # ring / complete: place on circle
    out = {}
    for i in range(4):
        ang = math.radians(90 - 90 * i)
        out[i] = (cx + r * math.cos(ang), cy + r * math.sin(ang))
    return out


def mini_panel(
    x: float,
    y: float,
    title: str,
    state: Sequence[int],
    kind: str,
) -> List[str]:
    w, h = 200, 150
    pairs = cw.pairs_for(4, kind)
    n = 4
    pos = node_positions(kind, x + w / 2, y + 72, 42)
    out = [
        f'<g transform="translate(0,0)">',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fbfbfd" stroke="#c9ced6"/>',
        f'<text x="{x + 10}" y="{y + 18}" font-size="11" font-family="sans-serif" fill="#222">{title}</text>',
    ]
    # edges
    for k, (a, b) in enumerate(pairs):
        val = int(state[n + k]) if len(state) > n + k else 0
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        if val > 0:
            ai, aj = int(state[a]), int(state[b])
            if ai == 1 and aj == 1:
                color, dash, sw = "#2f6f3e", "", 3
            elif ai + aj == 1:
                color, dash, sw = "#b5651d", "5,3", 2.5
            else:
                color, dash, sw = "#9b1c1c", "2,3", 2
            out.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="{sw}" stroke-dasharray="{dash}"/>'
            )
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            out.append(
                f'<text x="{mx:.1f}" y="{my - 3:.1f}" font-size="9" text-anchor="middle" '
                f'font-family="sans-serif" fill="{color}">{val}</text>'
            )
    # nodes
    for i in range(4):
        px, py = pos[i]
        active = int(state[i]) == 1
        fill = "#2f6f3e" if active else "#eef0f3"
        stroke = "#1c4526" if active else "#9aa1ab"
        txtfill = "#ffffff" if active else "#333333"
        out.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="12" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        )
        out.append(
            f'<text x="{px:.1f}" y="{py + 3.5:.1f}" font-size="10" text-anchor="middle" '
            f'font-family="sans-serif" fill="{txtfill}">{i}</text>'
        )
    out.append("</g>")
    return out


def build_svg(raw: Dict[str, Any]) -> str:
    formation = find_traj(raw, "formation_cycle_ring_C4")
    main_n = find_traj(raw, "maintenance_node_decay_and_conduct_repair")
    main_e = find_traj(raw, "maintenance_edge_decay_and_renew")
    failure = find_traj(raw, "failure_tree_bridge_unavailable")
    recovery = find_traj(raw, "recovery_via_inactive_bridge_K4")
    extinction = find_traj(raw, "extinction_single_seed")

    rows: List[Tuple[str, List[Tuple[str, List[int], str]]]] = [
        (
            "Formation: boundary growth + conduct + renew (C4 ring)",
            [
                ("seed 0", formation["steps"][0]["state"], "ring"),
                ("after conduct/recruit", formation["steps"][7]["state"], "ring"),
                ("closed cycle S_cycle", formation["steps"][11]["state"], "ring"),
            ],
        ),
        (
            "Local maintenance: node decay repaired by pathway conduct",
            [
                ("S_cycle", main_n["steps"][0]["state"], "ring"),
                ("decay_node_0", main_n["steps"][1]["state"], "ring"),
                ("conduct_1_to_0 restores", main_n["steps"][2]["state"], "ring"),
            ],
        ),
        (
            "Local maintenance: edge decay repaired by renew",
            [
                ("S_cycle", main_e["steps"][0]["state"], "ring"),
                ("decay_edge_03 (2->1)", main_e["steps"][1]["state"], "ring"),
                ("renew_03 restores", main_e["steps"][2]["state"], "ring"),
            ],
        ),
        (
            "Failed closure: bridge edge exhausted (P4 path)",
            [
                ("S_tree all nodes active", failure["steps"][0]["state"], "path"),
                ("edge 01 lifetime 1", failure["steps"][1]["state"], "path"),
                ("edge 01 unavailable", failure["steps"][2]["state"], "path"),
            ],
        ),
        (
            "Recovery depends on supplied potential: K4 bridge via inactive node 2",
            [
                ("damaged {0,1}, no edges", recovery["steps"][0]["state"], "complete"),
                ("two boundary grows", recovery["steps"][2]["state"], "complete"),
                ("conduct activates 2", recovery["steps"][3]["state"], "complete"),
            ],
        ),
        (
            "Extinction: sole seed decays to all-inactive absorbing state",
            [
                ("seed 0", extinction["steps"][0]["state"], "complete"),
                ("decay_node_0", extinction["steps"][1]["state"], "complete"),
                ("no enabled events", extinction["steps"][1]["state"], "complete"),
            ],
        ),
    ]
    width = 660
    row_h = 165
    height = 40 + row_h * len(rows)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Lane C self-maintaining causal-fabric representative trajectories</title>',
        '<desc id="desc">Six rows of local-event trajectories. Green nodes are active, grey inactive. Solid green edges are interior active pathways labelled with lifetime; dashed orange edges are active boundary pathways with one active endpoint; dotted dark red edges are orphan active pathways with no active endpoint. Panels show formation, node and edge maintenance, bridge-edge failure, K4 recovery through an inactive bridge node, and extinction.</desc>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="12" y="24" font-size="15" font-family="sans-serif" font-weight="bold" fill="#111">Lane C: symmetric local-event formation, maintenance, failure and recovery</text>',
    ]
    for r_idx, (row_title, panels) in enumerate(rows):
        y0 = 34 + r_idx * row_h
        out.append(
            f'<text x="12" y="{y0 + 6}" font-size="12" font-family="sans-serif" fill="#222">{row_title}</text>'
        )
        for p_idx, (ptitle, state, kind) in enumerate(panels):
            x0 = 12 + p_idx * 214
            out.extend(mini_panel(x0, y0 + 14, ptitle, state, kind))
    out.append("</svg>")
    return "\n".join(out)


def write_all() -> Dict[str, Any]:
    raw = json.loads(RAW.read_text())
    VIZ.mkdir(parents=True, exist_ok=True)
    svg_text = build_svg(raw)
    SVG.write_text(svg_text)
    meta = {
        "schema": "lane_c_self_maintenance_viz_metadata_v1",
        "figures": [
            {
                "path": "visualizations/lane_c_self_maintenance.svg",
                "role": "trajectory_summary",
                "title": "Lane C self-maintaining causal-fabric representative trajectories",
                "desc": "Formation, maintenance, failed bridge closure, K4 potential-dependent recovery, extinction.",
                "sha256": sha256(SVG),
            }
        ],
        "raw_files": {"data/raw.json": sha256(RAW)},
        "trajectory_labels_retained": [t["label"] for t in raw["trajectories"]],
        "key_semantics": {
            "node_active": "green circle state 0/1 active-per-name; inactive grey",
            "interior_edge": "solid green active edge with both endpoints active, number is lifetime",
            "boundary_edge": "dashed orange active edge with exactly one active endpoint",
            "orphan_edge": "dotted dark red active edge with zero active endpoints",
            "maintenance": "conduct restores decayed node via active edge; renew restores edge lifetime via active endpoints",
            "failure": "two decays exhaust a bridge edge; XOR grow cannot rebuild between two active endpoints",
            "recovery_dependence": "identical damaged state repaired in K4 via inactive bridge node 2; unrecoverable in P4 constructively",
        },
        "generator_script_sha256": sha256(Path(__file__)),
    }
    META.write_text(json.dumps(meta, indent=2, sort_keys=True))
    return meta


def check() -> bool:
    meta = json.loads(META.read_text())
    ok = True
    raw_sha = sha256(RAW)
    for rel, expected in meta["raw_files"].items():
        actual = sha256(HERE / rel)
        line = f"raw {rel} sha256 match={actual == expected}"
        print(line)
        ok = ok and actual == expected
    for fig in meta["figures"]:
        p = HERE / fig["path"]
        exists = p.exists()
        actual = sha256(p) if exists else None
        text = p.read_text() if exists else ""
        accessible = all(tok in text for tok in ('role="img"', "<title", "<desc"))
        match = actual == fig["sha256"]
        print(f"figure {fig['path']} exists={exists} sha256_match={match} accessible_tokens={accessible}")
        ok = ok and exists and match and accessible
    print(f"metadata check {'PASS' if ok else 'FAIL'}")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        raise SystemExit(0 if check() else 1)
    meta = write_all()
    print(json.dumps(meta["figures"], indent=2))


if __name__ == "__main__":
    main()
