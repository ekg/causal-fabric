"""Deterministic accessible Stage-3 SVG visualizations and metadata."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in HERE.parents if (p / ".git").exists()), HERE)
DEFAULT_RAW = HERE / "data" / "raw.json"
DEFAULT_OUT = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3" / "visualizations"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _svg(title: str, desc: str, body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="540" viewBox="0 0 920 540" '
        f'role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n"
        '<rect width="920" height="540" fill="#f8fafc"/>\n'
        f"{body}\n</svg>\n"
    )


def _text(x: int, y: int, s: str, size: int = 13, weight: str = "normal") -> str:
    return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="#111827">{escape(s)}</text>'


def compute_outputs(raw: Dict[str, Any]) -> Dict[str, Any]:
    ap = raw["adaptive_policy_synthesis"]
    st = raw["stochastic_local"]
    ib = raw["infinite_boundary"]
    ff = raw["fabric_families"]
    policy_lines = []
    for name, s in ap["summary"].items():
        policy_lines.append(f"{name}: " + " ".join(f"{k}={v}" for k, v in sorted(s.items())))
    pbody = [_text(36, 56, "Stage-3 adaptive observation-history policy synthesis", 17, "bold")]
    y = 96
    for line in policy_lines:
        pbody.append(_text(36, y, line, 11)); y += 24
    pbody.append(_text(36, y + 10, f"Lean: {ap['lean_theorems'][0]} (no axioms)", 12, "bold"))
    policy_svg = _svg("Stage-3 adaptive policy synthesis", "Exact belief-state AND-OR adaptive policy classes including active probe and pre-observation memory.", "\n".join(pbody))

    sbody = [_text(36, 56, "Stage-3 exact stochastic local-event probabilities", 17, "bold")]
    y = 96
    w = st["worlds"]
    for name in ("deterministic_repair", "retry_repair", "risky_repair"):
        r = w[name]
        sbody.append(_text(36, y, f"{name}: steps={r['step_probabilities']} eventual={r['eventual_hitting_probability']} almost={r['almost_sure_recovery']}", 12)); y += 26
    n = w["noisy_decay"]
    sbody.append(_text(36, y, f"noisy_decay: failure steps={n['failure_step_probabilities']} survival={n['active_survival_step_probabilities']} eventual failure={n['eventual_failure_probability']}", 12)); y += 26
    sbody.append(_text(36, y, f"stochastic_growth word probs={st['stochastic_growth']['word_probabilities']} bound={st['stochastic_growth']['pathwise_event_lower_bound']}", 12))
    stoch_svg = _svg("Stage-3 stochastic local-event probabilities", "Exact rational positive vs almost-sure vs bounded-horizon probabilities and pathwise resource bound.", "\n".join(sbody))

    ibody = [_text(36, 56, "Stage-3 bounded-counter boundary and multi-family response", 17, "bold")]
    y = 96
    for p in ib["pairs"]:
        ibody.append(_text(36, y, f"depth B={p['observer_depth_bound_B']}: W_{p['m']} vs W_{p['m_plus_1']} equal<=B={p['traces_equal_up_to_B']} min_sep={p['minimal_separating_word_length']}", 11)); y += 20
    y += 10
    for name, r in ff["family_summary"].items():
        ibody.append(_text(36, y, f"{name}: diameter {r['diameter_base']}->{r['diameter_shortcut']} response={r['response']}", 11)); y += 18
    rows = ff["interface_scaling"]["rows"]
    ibody.append(_text(36, y + 8, f"interface restricted relation sizes: {[r['restricted_relation_size'] for r in rows]} (3n); full={sorted(set(r['full_relation_size'] for r in rows))}; flag={sorted(set(r['flag_relation_size'] for r in rows))}", 11))
    inf_svg = _svg("Stage-3 infinite boundary and multi-family response", "No uniform finite observation depth separates bounded counters; heterogeneous finite fabric responses; restricted interface relation size 3n.", "\n".join(ibody))

    semantic = {
        "adaptive_policy_summary": ap["summary"],
        "adaptive_lesson": ap["lesson"],
        "stochastic_worlds": st["worlds"],
        "stochastic_growth": st["stochastic_growth"],
        "infinite_boundary_pairs": ib["pairs"],
        "infinite_boundary_statement": ib["for_all_B_statement"],
        "fabric_family_summary": ff["family_summary"],
        "interface_scaling": ff["interface_scaling"],
        "lean_theorems": ap["lean_theorems"],
    }
    meta = {
        "schema": "necessary_fabric_stage3_visual_metadata_v1",
        "stage": "necessary_fabric_stage3",
        "svg_count": 3,
        "figures": {
            "adaptive_policy.svg": {"title": "Stage-3 adaptive policy synthesis", "role": "img"},
            "stochastic_probabilities.svg": {"title": "Stage-3 stochastic local-event probabilities", "role": "img"},
            "infinite_fabric_boundary.svg": {"title": "Stage-3 infinite boundary and multi-family response", "role": "img"},
        },
        "semantic_values": semantic,
        "semantic_values_sha256": hashlib.sha256(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "checksums": {"raw.json": None},
    }
    return {"svgs": {"adaptive_policy.svg": policy_svg, "stochastic_probabilities.svg": stoch_svg, "infinite_fabric_boundary.svg": inf_svg}, "metadata": meta}


def generate(raw_path: Path = DEFAULT_RAW, out_dir: Path = DEFAULT_OUT) -> Dict[str, Any]:
    raw = json.loads(Path(raw_path).read_text())
    out = compute_outputs(raw)
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    for n, t in out["svgs"].items(): (out_dir / n).write_text(t)
    out["metadata"]["checksums"]["raw.json"] = _sha(Path(raw_path))
    (out_dir / "metadata.json").write_text(json.dumps(out["metadata"], indent=2, sort_keys=True) + "\n")
    return {"ok": True, "svg_count": len(out["svgs"]), "out_dir": str(out_dir)}


def check(raw_path: Path = DEFAULT_RAW, out_dir: Path = DEFAULT_OUT) -> Dict[str, Any]:
    raw = json.loads(Path(raw_path).read_text()); out = compute_outputs(raw); out_dir = Path(out_dir)
    errors = []
    for n, t in out["svgs"].items():
        p = out_dir / n
        if not p.exists() or p.read_text() != t:
            errors.append(f"svg mismatch {n}")
        if p.exists() and not all(x in p.read_text() for x in ('role="img"', "<title>", "<desc>", "aria-label")):
            errors.append(f"svg accessibility {n}")
    mp = out_dir / "metadata.json"
    if not mp.exists():
        errors.append("metadata missing")
    else:
        try:
            m = json.loads(mp.read_text())
            if m.get("semantic_values") != out["metadata"]["semantic_values"]:
                errors.append("semantic values mismatch")
            if m.get("checksums", {}).get("raw.json") != _sha(Path(raw_path)):
                errors.append("raw checksum mismatch")
        except Exception as exc:
            errors.append(f"metadata parse {exc}")
    return {"ok": not errors, "errors": errors, "svg_count": len(out["svgs"])}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=DEFAULT_RAW)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = check(a.raw, a.out_dir) if a.check else generate(a.raw, a.out_dir)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
