"""Deterministic accessible Stage-4 SVG visualizations and metadata."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any, Dict
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in HERE.parents if (p / ".git").exists()), HERE)
DEFAULT_RAW = HERE / "data" / "raw.json"
DEFAULT_OUT = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3" / "stage4" / "visualizations"

def _sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _svg(title, desc, body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="540" viewBox="0 0 920 540" '
            f'role="img" aria-label="{escape(title)}">\n'
            f'<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n'
            '<rect width="920" height="540" fill="#f8fafc"/>\n' + body + '\n</svg>\n')
def _text(x, y, s, size=13, weight="normal"):
    return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="#111827">{escape(s)}</text>'

def compute_outputs(raw: Dict[str, Any]) -> Dict[str, Any]:
    pom = raw["stochastic_pomdp"]; isu = raw["infinite_site_uniformity"]; frl = raw["fabric_response_law"]
    b1 = [_text(36, 56, "Stage-4 finite-horizon stochastic POMDP optimal success", 17, "bold")]
    y = 96
    for label, w in pom["worlds"].items():
        vals = [r["optimal_success_probability"] for r in w["horizon_values"]]
        b1.append(_text(36, y, f"{label}: H0..4 = {vals}", 12)); y += 26
    for r in pom["pre_memory_comparison_p1_4"]:
        b1.append(_text(36, y, f"pre-memory H{r['horizon']}: no={r['no_pre_memory_success']} with={r['with_pre_memory_success']}", 12)); y += 22
    svg1 = _svg("Stage-4 stochastic POMDP horizon values", "Exact rational belief-DP optimal probabilities for noisy probe and pre-damage observation memory comparisons.", "\n".join(b1))
    b2 = [_text(36, 56, "Stage-4 line repair nonuniformity and bounded-eccentricity shortcut law", 17, "bold")]
    y = 96
    b2.append(_text(36, y, "line repair min events: " + ", ".join(f"n{r['n']}={r['min_repair_events']}" for r in isu["line_repair_rows"]), 11)); y += 30
    ex = frl["exhaustive_small_graphs"]
    b2.append(_text(36, y, f"diameter/ecc<=2 exhaustive: graphs n=2,3,4; source cases={ex['eccentricity_le_2_source_cases']} checks={ex['source_target_checks']} violations={ex['violation_count']} maxdelta={ex['max_observed_delta']}", 11)); y += 30
    for k in ("ring6_shortcut_0_to_3", "ring8_shortcut_0_to_4", "path6_shortcut_0_to_5"):
        r = frl["eccentricity_gt_2_counterexamples"][k]
        b2.append(_text(36, y, f"{k}: ecc={r['eccentricity']} delta={r['source_sum_delta']} new_d={r['new_distances']}", 11)); y += 22
    svg2 = _svg("Stage-4 infinite-site budget and shortcut response law", "Line repair costs grow n-1 with no uniform finite budget; eccentricity<=2 cap-1 law and larger-diameter counterexamples.", "\n".join(b2))
    b3 = [_text(36, 56, "Stage-4 disposition summary", 17, "bold")]
    lines = [
        "Pre-damage memory/noisy probing: exact finite-horizon POMDP DP; noisy p=1/4 H4=27/32; pre-memory 1 vs no-memory below 1.",
        "Stochastic positive vs almost-sure: resolved in Stage 3 and extended by POMDP horizon values; general adaptive controllers scoped/open.",
        "Infinite-site uniformity: line repair n-1 events each finite n; no single finite uniform budget over unbounded n.",
        "Shared-fabric law: source eccentricity <=2 + one shortcut => delta <=1 (exhaustive n<=4); ring/path eccentricity>2 delta 6/12/4; general law open.",
        "All physical/quantum/gravity lifts remain unclaimed.",
    ]
    y = 100
    for l in lines:
        b3.append(_text(36, y, l, 11)); y += 34
    svg3 = _svg("Stage-4 dispositions", "Summary of resolved/scoped Stage-4 carried tensions and open scopes.", "\n".join(b3))
    semantic = {
        "pomdp_worlds": pom["worlds"],
        "pomdp_pre_memory": pom["pre_memory_comparison_p1_4"],
        "infinite_site_rows": isu["line_repair_rows"],
        "infinite_site_statement": isu["no_uniform_budget_statement"],
        "fabric_law_exhaustive": ex,
        "fabric_law_counterexamples": frl["eccentricity_gt_2_counterexamples"],
        "fabric_law_statement": frl["theorem_statement"],
        "lean_theorems": ["bounded_counter_no_uniform_finite_depth", "bounded_counter_separating_word"],
    }
    meta = {
        "schema": "necessary_fabric_stage4_visual_metadata_v1",
        "stage": "necessary_fabric_stage4",
        "svg_count": 3,
        "figures": {
            "pomdp_horizons.svg": {"title": "Stage-4 stochastic POMDP horizon values", "role": "img"},
            "infinite_site_and_shortcut_law.svg": {"title": "Stage-4 infinite-site budget and shortcut response law", "role": "img"},
            "stage4_dispositions.svg": {"title": "Stage-4 dispositions", "role": "img"},
        },
        "semantic_values": semantic,
        "semantic_values_sha256": hashlib.sha256(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "checksums": {"raw.json": None},
    }
    return {"svgs": {"pomdp_horizons.svg": svg1, "infinite_site_and_shortcut_law.svg": svg2, "stage4_dispositions.svg": svg3}, "metadata": meta}

def generate(raw_path=DEFAULT_RAW, out_dir=DEFAULT_OUT):
    raw = json.loads(Path(raw_path).read_text()); out = compute_outputs(raw); out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    for n, t in out["svgs"].items(): (out_dir / n).write_text(t)
    out["metadata"]["checksums"]["raw.json"] = _sha(raw_path)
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
            if m.get("checksums", {}).get("raw.json") != _sha(raw_path): errors.append("raw checksum mismatch")
        except Exception as exc: errors.append(f"metadata parse {exc}")
    return {"ok": not errors, "errors": errors, "svg_count": len(out["svgs"])}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", type=Path, default=DEFAULT_RAW); ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT); ap.add_argument("--check", action="store_true"); ap.add_argument("--json", action="store_true"); a = ap.parse_args()
    res = check(a.raw, a.out_dir) if a.check else generate(a.raw, a.out_dir)
    print(json.dumps(res, indent=2, sort_keys=True)); return 0 if res.get("ok") else 1

if __name__ == "__main__":
    raise SystemExit(main())
