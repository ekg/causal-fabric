"""Deterministic accessible SVGs and metadata for the autonomous-organization study."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any, Dict
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in HERE.parents if (p / ".git").exists()), HERE)
DEFAULT_RAW = HERE / "data" / "raw.json"
DEFAULT_OUT = ROOT / "notes" / "autonomous_organization" / "visualizations"


def _sha(p: Path) -> str: return hashlib.sha256(p.read_bytes()).hexdigest()
def _svg(title, desc, body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="540" viewBox="0 0 920 540" '
            f'role="img" aria-label="{escape(title)}">\n'
            f'<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n'
            '<rect width="920" height="540" fill="#f8fafc"/>\n' + body + '\n</svg>\n')
def _text(x, y, s, size=13, weight="normal"):
    return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="#111827">{escape(s)}</text>'


def compute_outputs(raw: Dict[str, Any]) -> Dict[str, Any]:
    st = raw["study"]
    path = st["topology_comparison"]["by_topology"]["path"]
    inv = st["topology_comparison"]["invariance_summary"]
    b1 = [_text(36, 56, "Autonomous scaffold formation and cumulative organization (path6)", 17, "bold")]
    y = 96
    for step in path["intact"]["growth_trace"]["steps"]:
        b1.append(_text(36, y, f"step {step['step']} action={step['event']} scaffold={step['scaffold']} role={step['role']} raw={step['raw']}", 11)); y += 22
    b1.append(_text(36, y + 8, f"intact goal cost={path['intact']['optimal']['min_events']} witness={path['intact']['optimal']['witness']}", 12, "bold")); y += 28
    b1.append(_text(36, y, f"prevented goal reachable={path['prevented']['optimal']['reachable']} removed total cost={path['removed']['total_min_events_from_start']} matched-budget goal={path['removed']['at_matched_budget_remaining']['goal_reached']}", 11))
    svg1 = _svg("Autonomous cumulative growth", "Path6 scaffold/role growth trace from local raw-neighbor nucleation and intact/prevented/removed comparison.", "\n".join(b1))

    b2 = [_text(36, 56, "Topology comparison: intact / prevented / removed", 17, "bold")]
    y = 96
    for topo in ("path", "cycle", "star", "grid2x3"):
        r = st["topology_comparison"]["by_topology"][topo]
        b2.append(_text(36, y, f"{topo}: intact={r['intact']['optimal']['min_events']} witness={r['intact']['optimal']['witness']} prevented={r['prevented']['optimal']['reachable']} removed_total={r['removed']['total_min_events_from_start']} first_role intact/rem={r['causal_enablement']['first_role_intact']['min_events']}/{r['causal_enablement']['first_role_removed_total_min']}", 10)); y += 30
    b2.append(_text(36, y + 10, f"invariance flags: {inv}", 10))
    svg2 = _svg("Topology comparison of autonomous organization", "Path/cycle/star/grid intact, prevented, removed costs and causal enablement invariance.", "\n".join(b2))

    b3 = [_text(36, 56, "Rule variants, counterexamples, representation and scale", 17, "bold")]
    y = 96
    for k, v in st["rule_variants_path6_and_grid"].items():
        if "goal_reachable" in v:
            b3.append(_text(36, y, f"{k}: reachable={v['goal_reachable']} min={v['goal_min_events']} maxScaf={v['max_scaffold']} maxRole={v['max_role']}", 10)); y += 22
    rep = st["representation_variant"]
    b3.append(_text(36, y + 8, f"representation invariant={rep['representation_invariant_min_cost']} canonical={rep['canonical_min_events']} symbolic={rep['symbolic_min_events']}", 11)); y += 24
    sc = st["scale_study"]
    b3.append(_text(36, y, f"scale checks={sc['checks_total']} all optimal={sc['all_schedules_optimal']} exact n6={sc['exact_n6_all_match']}; min events=k+r", 11)); y += 24
    for c in st["counterexamples"]:
        b3.append(_text(36, y, f"counterexample {c['name']}: {c.get('lesson', c.get('evidence',''))}", 9)); y += 20
    svg3 = _svg("Autonomous organization rule and scale boundaries", "Rule variants, counterexamples, representation invariance, and scale lower-bound checks.", "\n".join(b3))

    semantic = {
        "path_intact_growth_trace": path["intact"]["growth_trace"],
        "path_intact_prevented_removed": {
            "intact": path["intact"]["optimal"],
            "prevented": path["prevented"]["optimal"],
            "removed": path["removed"],
            "causal_enablement": path["causal_enablement"],
        },
        "topology_invariance": inv,
        "topology_summary": {
            t: {
                "intact_min": st["topology_comparison"]["by_topology"][t]["intact"]["optimal"]["min_events"],
                "prevented_reachable": st["topology_comparison"]["by_topology"][t]["prevented"]["optimal"]["reachable"],
                "removed_total": st["topology_comparison"]["by_topology"][t]["removed"]["total_min_events_from_start"],
            }
            for t in ("path", "cycle", "star", "grid2x3")
        },
        "rule_variants": st["rule_variants_path6_and_grid"],
        "counterexamples": st["counterexamples"],
        "representation_variant": rep,
        "scale_summary": {
            "checks_total": sc["checks_total"],
            "all_schedules_optimal": sc["all_schedules_optimal"],
            "exact_n6_all_match": sc["exact_n6_all_match"],
        },
        "principles": st["principles"],
        "lean_theorems": ["first_writer_necessity", "autonomous_accumulation_lower_bound"],
    }
    meta = {
        "schema": "autonomous_organization_visual_metadata_v1",
        "stage": "autonomous_organization_refocus",
        "svg_count": 3,
        "figures": {
            "autonomous_growth.svg": {"title": "Autonomous cumulative growth", "role": "img"},
            "topology_comparison.svg": {"title": "Topology comparison of autonomous organization", "role": "img"},
            "rule_scale_boundaries.svg": {"title": "Autonomous organization rule and scale boundaries", "role": "img"},
        },
        "semantic_values": semantic,
        "semantic_values_sha256": hashlib.sha256(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "checksums": {"raw.json": None},
    }
    return {"svgs": {"autonomous_growth.svg": svg1, "topology_comparison.svg": svg2, "rule_scale_boundaries.svg": svg3}, "metadata": meta}


def generate(raw_path=DEFAULT_RAW, out_dir=DEFAULT_OUT):
    raw = json.loads(Path(raw_path).read_text()); out = compute_outputs(raw); out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    for n, t in out["svgs"].items(): (out_dir / n).write_text(t)
    out["metadata"]["checksums"]["raw.json"] = _sha(Path(raw_path))
    (out_dir / "metadata.json").write_text(json.dumps(out["metadata"], indent=2, sort_keys=True) + "\n")
    return {"ok": True, "svg_count": len(out["svgs"]), "out_dir": str(out_dir)}


def check(raw_path=DEFAULT_RAW, out_dir=DEFAULT_OUT):
    raw = json.loads(Path(raw_path).read_text()); out = compute_outputs(raw); out_dir = Path(out_dir); errors = []
    for n, t in out["svgs"].items():
        p = out_dir / n
        if not p.exists() or p.read_text() != t: errors.append(f"svg mismatch {n}")
        if p.exists() and not all(x in p.read_text() for x in ('role="img"', "<title>", "<desc>", "aria-label")): errors.append(f"svg accessibility {n}")
    mp = out_dir / "metadata.json"
    if not mp.exists(): errors.append("metadata missing")
    else:
        try:
            m = json.loads(mp.read_text())
            if m.get("semantic_values") != out["metadata"]["semantic_values"]: errors.append("semantic mismatch")
            if m.get("checksums", {}).get("raw.json") != _sha(Path(raw_path)): errors.append("raw checksum mismatch")
        except Exception as exc: errors.append(f"metadata parse {exc}")
    return {"ok": not errors, "errors": errors, "svg_count": len(out["svgs"])}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", type=Path, default=DEFAULT_RAW); ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT); ap.add_argument("--check", action="store_true"); ap.add_argument("--json", action="store_true"); a = ap.parse_args()
    res = check(a.raw, a.out_dir) if a.check else generate(a.raw, a.out_dir)
    print(json.dumps(res, indent=2, sort_keys=True)); return 0 if res.get("ok") else 1


if __name__ == "__main__": raise SystemExit(main())
