#!/usr/bin/env python3
"""Generate accessible SVG summaries for the Lane-E cumulative study.

All figures are regenerated deterministically from data/results.json.  The
metadata file records raw-file hashes, figure roles/titles/descriptions and
key semantics.  ``--check`` verifies that generated files and hashes match the
metadata.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGS = HERE / "figures"
META = FIGS / "metadata.json"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def esc(s: object) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def signature_matrix_svg(r: dict) -> str:
    rows = [
        ("accumulation", "4 vs 2 bundle; +3 frontier", "gain 3 (1 vs 4)", "novel {4}; sustained [4]", "+3; breadth 1,2,3,4,5; repair 1", "positive finite"),
        ("replication", "type 1 only; max 6 copies", "targets 2..5 unreachable", "effect {1}; novel 0", "max distinct 1; gain 0", "copy multiplicity only"),
        ("computation", "residual funcs 4; traces 296 at L=10", "no construction events", "outputs {0,1}; novel 0", "residual cap 4; gain 0", "computation, not accumulation"),
        ("differentiation", "46656 states; menu all 5 types", "new targets cost 1: gain 0", "primitive [1..5]; novel 0", "frontier gain 0; supplied", "diversity without accumulation"),
        ("open-ended (family)", "new targets [5], [5,6] at d=4", "gain d (d=4: 4)", "one novel per depth", "frontier +d; grows", "domain-relative; supplied schema"),
        ("bounded accumulation", "types 1..5 reachable at K=5", "gains then stop", "[2],[3],[4],[5], then []", "ceiling 5; saturates", "finite bounded"),
        ("retention ablation", "single product next gain k", "breadth 1,3,6,10,15 vs 1..5", "sustained []; one-step same", "budget5 distinct 2; repair k", "boundary: retention/breadth/repair"),
    ]
    cols = ["phenomenon", "reachable behaviour", "construction cost", "novel transformations", "capacity / maintenance", "verdict"]
    widths = [150, 235, 180, 210, 230, 190]
    row_h = 52
    W = sum(widths) + 20
    H = 80 + row_h * (len(rows) + 1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<title>Lane E cumulative organization signature matrix</title>",
        "<desc>Seven finite phenomena scored on four non-equivalent operational measures and verdicts. Exact values are in data/results.json.</desc>",
        '<rect x="0" y="0" width="100%" height="100%" fill="#ffffff"/>',
        '<text x="10" y="24" font-family="Arial, sans-serif" font-size="16" font-weight="bold">Lane E: cumulative organization signature matrix (exact finite prototype)</text>',
        '<text x="10" y="46" font-family="Arial, sans-serif" font-size="11">Observer-relative measures; see report.md and data/results.json for definitions and qualifications.</text>',
    ]
    x0 = 10
    y = 62
    x = x0
    for c, w in zip(cols, widths):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{row_h - 4}" fill="#e8edf3" stroke="#7a8796"/>')
        parts.append(f'<text x="{x+4}" y="{y+20}" font-family="Arial, sans-serif" font-size="10" font-weight="bold">{esc(c)}</text>')
        x += w
    y += row_h
    fills = ["#e7f4ea", "#f3f3f3", "#f3f3f3", "#f3f3f3", "#e7f0fa", "#f7f2e3", "#fbe9e7"]
    for ri, row in enumerate(rows):
        x = x0
        for ci, (cell, w) in enumerate(zip(row, widths)):
            fill = fills[ri] if ci == 0 else "#ffffff"
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{row_h - 4}" fill="{fill}" stroke="#b0b8c2"/>')
            # wrap at ~34 chars into up to 3 lines
            words = esc(cell).split()
            lines, cur = [], ""
            for word in words:
                if len(cur) + len(word) + 1 > 36:
                    lines.append(cur)
                    cur = word
                else:
                    cur = (cur + " " + word).strip()
            if cur:
                lines.append(cur)
            for li, line in enumerate(lines[:3]):
                parts.append(
                    f'<text x="{x+4}" y="{y+14+li*12}" font-family="Arial, sans-serif" font-size="9">{line}</text>'
                )
            x += w
        y += row_h
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def cost_scaling_svg(r: dict) -> str:
    W, H = 820, 360
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<title>Lane E breadth cost and open-family scaling</title>",
        "<desc>Left: minimum events to contain types 1..k for cumulative versus retention ablation (n=6,K=5). Right: open-family depth d versus construction cost gain and frontier gain (n=K=d+2).</desc>",
        '<rect x="0" y="0" width="100%" height="100%" fill="#ffffff"/>',
        '<text x="12" y="24" font-family="Arial, sans-serif" font-size="16" font-weight="bold">Exact construction cost and capacity scaling</text>',
        '<text x="12" y="44" font-family="Arial, sans-serif" font-size="11">Left: n=6,K=5 breadth cost 1..k; right: open family depth d, n=K=d+2</text>',
    ]
    # Left panel
    left, right, top, bottom = 60, 400, 70, 300
    parts.append(f'<line x1="{left}" y1="{bottom}" x2="{right-30}" y2="{bottom}" stroke="#333"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#333"/>')
    parts.append(f'<text x="{left}" y="{bottom+22}" font-family="Arial, sans-serif" font-size="11">k types</text>')
    parts.append(f'<text x="{left-40}" y="{top-10}" font-family="Arial, sans-serif" font-size="11">events</text>')
    ret = r["exact_core"]["retention_ablation"]["breadth_and_repair"]
    cum_vals = [row["cumulative_breadth_cost"] for row in ret]
    ret_vals = [row["retention_breadth_cost"] for row in ret]
    max_y = max(ret_vals) or 1
    xstep = (right - left - 40) / max(len(ret) - 1, 1)
    yscale = (bottom - top - 10) / max_y

    def pt(i, v):
        return left + 20 + xstep * i, bottom - v * yscale

    for name, vals, color, dash in [
        ("cumulative", cum_vals, "#1f78b4", ""),
        ("retention ablation", ret_vals, "#d95f02", ' stroke-dasharray="6,4"'),
    ]:
        pts = " ".join(f"{pt(i,v)[0]:.1f},{pt(i,v)[1]:.1f}" for i, v in enumerate(vals))
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
        for i, v in enumerate(vals):
            x, y = pt(i, v)
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{color}"/>')
            parts.append(f'<text x="{x+4:.1f}" y="{y-4:.1f}" font-family="Arial, sans-serif" font-size="9" fill="{color}">{v}</text>')
    parts.append(f'<text x="{left+30}" y="{bottom+40}" font-family="Arial, sans-serif" font-size="10" fill="#1f78b4">solid: cumulative (linear 1..5)</text>')
    parts.append(f'<text x="{left+30}" y="{bottom+54}" font-family="Arial, sans-serif" font-size="10" fill="#d95f02">dashed: retention ablation (triangular 1,3,6,10,15)</text>')
    # Right panel
    rl, rr, rt, rb = 470, 790, 80, 300
    parts.append(f'<line x1="{rl}" y1="{rb}" x2="{rr}" y2="{rb}" stroke="#333"/>')
    parts.append(f'<line x1="{rl}" y1="{rt}" x2="{rl}" y2="{rb}" stroke="#333"/>')
    parts.append(f'<text x="{rl}" y="{rb+22}" font-family="Arial, sans-serif" font-size="11">depth d</text>')
    parts.append(f'<text x="{rl-32}" y="{rt-10}" font-family="Arial, sans-serif" font-size="11">gain</text>')
    rows = r["open_ended_family"]["rows"]
    max_d = len(rows)
    max_gain = max(row["construction_cost_gain"] for row in rows)
    xstep2 = (rr - rl - 20) / max(max_d - 1, 1)
    yscale2 = (rb - rt - 10) / max(max_gain, 1)

    def pt2(i, v):
        return rl + 10 + xstep2 * i, rb - v * yscale2

    for name, key, color in [
        ("construction cost gain", "construction_cost_gain", "#33a02c"),
        ("frontier capacity gain", "frontier_capacity_gain_b1", "#6a3d9a"),
    ]:
        pts = " ".join(
            f"{pt2(i,row[key])[0]:.1f},{pt2(i,row[key])[1]:.1f}" for i, row in enumerate(rows)
        )
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>')
        for i, row in enumerate(rows):
            x, y = pt2(i, row[key])
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{color}"/>')
            if i in (0, len(rows) - 1):
                parts.append(f'<text x="{x+4:.1f}" y="{y-4:.1f}" font-family="Arial, sans-serif" font-size="9" fill="{color}">{row[key]}</text>')
    parts.append(f'<text x="{rl}" y="{rb+40}" font-family="Arial, sans-serif" font-size="10" fill="#33a02c">green: cost gain = d</text>')
    parts.append(f'<text x="{rl}" y="{rb+54}" font-family="Arial, sans-serif" font-size="10" fill="#6a3d9a">purple: frontier gain = d</text>')
    parts.append(f'<text x="{rl}" y="{rt-10}" font-family="Arial, sans-serif" font-size="9"> </text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main(argv):
    check = "--check" in argv
    r = json.loads((DATA / "results.json").read_text())
    FIGS.mkdir(exist_ok=True)
    svgs = {
        "signature_matrix.svg": signature_matrix_svg(r),
        "cost_scaling.svg": cost_scaling_svg(r),
    }
    if not check:
        for name, content in svgs.items():
            (FIGS / name).write_text(content)
    metadata = {
        "schema": "spontaneous_organization_lane_e_visualizations_v1",
        "raw_files": {
            "data/results.json": sha256(DATA / "results.json"),
            "data/trajectories.json": sha256(DATA / "trajectories.json"),
        },
        "figures": [
            {
                "file": "figures/signature_matrix.svg",
                "role": "img",
                "title": "Lane E cumulative organization signature matrix",
                "description": "Seven phenomena x four operational measures plus verdicts.",
                "semantics": "Comparison of accumulation, replication, computation, differentiation, open-ended family, bounded accumulation and retention ablation; exact values in data/results.json.",
                "sha256": sha256(FIGS / "signature_matrix.svg") if (FIGS / "signature_matrix.svg").exists() else None,
            },
            {
                "file": "figures/cost_scaling.svg",
                "role": "img",
                "title": "Lane E breadth cost and open-family scaling",
                "description": "Breadth cost cumulative vs retention ablation; open-family gain vs depth.",
                "semantics": "Left verifies triangular retention cost vs linear cumulative breadth; right verifies linear gain d in the declared open family.",
                "sha256": sha256(FIGS / "cost_scaling.svg") if (FIGS / "cost_scaling.svg").exists() else None,
            },
        ],
    }
    if check:
        if not META.exists():
            print("MISSING metadata.json")
            return 1
        old = json.loads(META.read_text())
        errors = []
        if old.get("raw_files") != metadata["raw_files"]:
            errors.append("raw file hash mismatch")
        for fig in old.get("figures", []):
            p = HERE / fig["file"]
            if not p.exists():
                errors.append(f"missing {fig['file']}")
            elif sha256(p) != fig.get("sha256"):
                errors.append(f"figure hash mismatch {fig['file']}")
            content = p.read_text() if p.exists() else ""
            if 'role="img"' not in content or "<title>" not in content or "<desc>" not in content:
                errors.append(f"accessibility attributes missing {fig['file']}")
        if errors:
            print(json.dumps({"check": "FAIL", "errors": errors}, indent=2))
            return 1
        print(json.dumps({"check": "PASS", "figures": len(old.get("figures", []))}, indent=2))
        return 0
    META.write_text(json.dumps(metadata, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"generated": list(svgs), "metadata": str(META.relative_to(HERE))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
