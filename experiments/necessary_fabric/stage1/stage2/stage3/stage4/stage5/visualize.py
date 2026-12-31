"""Deterministic accessible Stage-5 SVG visualizations and metadata."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any, Dict
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in HERE.parents if (p / ".git").exists()), HERE)
DEFAULT_RAW = HERE / "data" / "raw.json"
DEFAULT_OUT = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3" / "stage4" / "stage5" / "visualizations"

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
    ih = raw["infinite_horizon_pomdp"]; sf = raw["shortcut_response_formula"]; isl = raw["infinite_site_limit"]
    b1 = [_text(36, 56, "Stage-5 noisy-probe plateau and infinite-horizon values", 17, "bold")]
    y = 96
    pe = ih["plateau_explanation"]
    for k in ("one_probe_then_repair_success", "two_probe_bayes_then_repair_success", "three_probe_majority_then_repair_success"):
        b1.append(_text(36, y, f"{k}={pe[k]}", 12)); y += 24
    b1.append(_text(36, y + 8, "majority odd probes p=1/4: " + ", ".join(f"n{r['probe_count']}={r['success_probability']}" for r in ih["majority_probe_values_p1_4"]), 11)); y += 42
    b1.append(_text(36, y, f"infinite-horizon supremum: {ih['majority_limit']['infinite_horizon_supremum']}", 12)); y += 24
    b1.append(_text(36, y, f"pre-memory infinite: {ih['pre_memory_infinite']}", 11))
    svg1 = _svg("Stage-5 infinite-horizon POMDP values", "H2/H3 plateau 3/4 explained by two-probe error; majority values and infinite-horizon limits.", "\n".join(b1))
    b2 = [_text(36, 56, "Stage-5 exact single-shortcut response formula", 17, "bold")]
    y = 96
    ex = sf["exhaustive_checks"]
    b2.append(_text(36, y, f"exhaustive n=2,3,4: source-target checks={ex['source_target_checks']} vertex checks={ex['vertex_distance_checks']} violations={ex['violation_count']} max delta n<=4={ex['max_delta_n_le_4']}", 11)); y += 28
    for k, v in sf["structured_families"].items():
        b2.append(_text(36, y, f"{k}: delta={v['delta']} formula_matches={v['formula_matches']}", 11)); y += 22
    b2.append(_text(36, y + 8, "d_new(s,v)=min(d(s,v), 1+d(t,v)); Delta=sum max(0, d(s,v)-1-d(t,v))", 12, "bold"))
    svg2 = _svg("Stage-5 one-shortcut response formula", "Exact formula verified on all directed graphs n<=4 with 49544 checks and zero violations; structured families.", "\n".join(b2))
    b3 = [_text(36, 56, "Stage-5 infinite-site limit and open scopes", 17, "bold")]
    y = 96
    b3.append(_text(36, y, "finite line repair costs n-1 for n=1..14; infinite path has unbounded per-target cost and no uniform finite budget", 11)); y += 30
    sym = isl["infinite_limit"]["symbolic_properties"]
    for k, v in sym.items():
        b3.append(_text(36, y, f"{k}: {v}", 10)); y += 26
    b3.append(_text(36, y + 8, "Open/scoped: general continuous-observation/infinite-horizon POMDPs, general infinite networks, general multi-shortcut shared-fabric laws, all physical lifts unclaimed.", 11))
    svg3 = _svg("Stage-5 infinite-site limit and dispositions", "Symbolic infinite-path reachability/uniform budget boundary and open scopes.", "\n".join(b3))
    semantic = {
        "pomdp_plateau": pe,
        "pomdp_majority": ih["majority_probe_values_p1_4"],
        "pomdp_limits": ih["majority_limit"],
        "pomdp_pre_memory": ih["pre_memory_infinite"],
        "shortcut_formula_statement": sf["theorem_statement"],
        "shortcut_formula_exhaustive": ex,
        "shortcut_structured": sf["structured_families"],
        "infinite_site_rows": isl["finite_line_rows"],
        "infinite_site_symbolic": sym,
    }
    meta = {
        "schema": "necessary_fabric_stage5_visual_metadata_v1",
        "stage": "necessary_fabric_stage5",
        "svg_count": 3,
        "figures": {
            "pomdp_plateau_limits.svg": {"title": "Stage-5 infinite-horizon POMDP values", "role": "img"},
            "shortcut_formula.svg": {"title": "Stage-5 one-shortcut response formula", "role": "img"},
            "infinite_site_scope.svg": {"title": "Stage-5 infinite-site limit and open scopes", "role": "img"},
        },
        "semantic_values": semantic,
        "semantic_values_sha256": hashlib.sha256(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "checksums": {"raw.json": None},
    }
    return {"svgs": {"pomdp_plateau_limits.svg": svg1, "shortcut_formula.svg": svg2, "infinite_site_scope.svg": svg3}, "metadata": meta}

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

if __name__ == "__main__": raise SystemExit(main())
