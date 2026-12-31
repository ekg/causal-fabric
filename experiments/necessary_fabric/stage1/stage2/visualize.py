"""Deterministic accessible Stage-2 SVG visualizations and metadata."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
STAGE2 = HERE
ROOT = next((p for p in HERE.parents if (p / ".git").exists()), HERE)
DEFAULT_RAW = STAGE2 / "data" / "raw.json"
DEFAULT_OUT = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "visualizations"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _svg(title: str, desc: str, body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520" '
        f'role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n"
        '<rect width="900" height="520" fill="#f8fafc"/>\n'
        f"{body}\n</svg>\n"
    )


def _text(x: int, y: int, s: str, size: int = 13, weight: str = "normal") -> str:
    return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="#111827">{escape(s)}</text>'


def compute_outputs(raw: Dict[str, Any]) -> Dict[str, Any]:
    pol = raw["policy_classes"]
    fab = raw["fabric_scaling"]
    psum = pol["policy_class_summary"]
    ring_rows = fab["ring_scaling"]
    star_rows = fab["star_scaling"]
    iface = fab["interface_ladder"]
    policy_lines = []
    for kind in ("common_repair", "noncollapsing", "collapsing"):
        c = psum[kind]
        policy_lines.append(
            f"{kind}: common={c['common_word_possible']} feedback={c['state_feedback_possible']} "
            f"fullObs={c['observer_full_possible']} site0={c['observer_site0_possible']} "
            f"coarse={c['observer_coarse_possible']} hiddenLabel={c['hidden_label_possible']}"
        )
    policy_body = [_text(36, 60, "Stage-2 policy-class characterization", 18, "bold")]
    y = 100
    for line in policy_lines:
        policy_body.append(_text(36, y, line, 13))
        y += 28
    policy_body.append(_text(36, y + 18, f"Lean theorem: {pol['lean_theorem']}", 13, "bold"))
    policy_svg = _svg(
        "Stage-2 policy-class characterization",
        "Exact finite policy classes: common open-loop word, state-feedback, full/site0/coarse observer policy, hidden-label policy.",
        "\n".join(policy_body),
    )

    # Scaling chart
    max_delta = max(r["source_sum_delta"] for r in ring_rows)
    bars = [_text(36, 56, "Ring persistent-shortcut source-distance delta vs star constant response", 16, "bold")]
    y = 100
    for r in ring_rows:
        n = r["n"]
        d = r["source_sum_delta"]
        width = int(700 * d / max_delta) if max_delta else 0
        bars.append(_text(36, y + 12, f"ring n={n} delta={d}", 12))
        bars.append(f'<rect x="300" y="{y}" width="{width}" height="18" fill="#2563eb"/>')
        y += 32
    star8 = next(r for r in star_rows if r["n"] == 8)
    bars.append(_text(36, y + 20, f"star hub delta={star8['hub_source_sum_delta']} constant; leaf1 delta={star8['leaf1_source_sum_delta']} constant; diameter={star8['diameter_shortcut']}", 12))
    scaling_svg = _svg(
        "Stage-2 ring vs star geometry-response scaling",
        "Ring source-sum delta grows with n around shortcut target floor(n/2); star hub delta is zero and leaf delta one with diameter two.",
        "\n".join(bars),
    )

    # Interface ladder
    iface_lines = [_text(36, 56, "Observer-interface ladder for ring baseline vs shortcut-installed state", 16, "bold")]
    y = 100
    for row in iface:
        n = row["n"]
        ri = row["restricted_interface"]
        fi = row["full_interface"]
        fr = row["flag_reading_interface"]
        iface_lines.append(_text(36, y, f"n={n}: restricted eq={ri['equivalent']} rel={ri['relation_size']}", 12))
        y += 24
        iface_lines.append(_text(36, y, f"      full eq={fi['equivalent']} rel={fi['relation_size']} witness={fi['witness_word']}", 12))
        y += 24
        iface_lines.append(_text(36, y, f"      flagRead eq={fr['equivalent']} rel={fr['relation_size']} witness={fr['witness_word']}", 12))
        y += 32
    iface_svg = _svg(
        "Stage-2 observer-interface ladder",
        "Restricted signal interface is bisimilar; full interface separates with short_forward witness; flag reading separates at empty word.",
        "\n".join(iface_lines),
    )

    semantic = {
        "policy_class_summary": psum,
        "ring_scaling": ring_rows,
        "star_scaling": star_rows,
        "interface_ladder": iface,
        "lean_theorems": ["state_feedback_policy_retains_distinction", "observer_policy_retains_distinction"],
    }
    metadata = {
        "schema": "necessary_fabric_stage2_visual_metadata_v1",
        "stage": "necessary_fabric_stage2",
        "svg_count": 3,
        "figures": {
            "policy_classes.svg": {"title": "Stage-2 policy-class characterization", "role": "img"},
            "fabric_scaling.svg": {"title": "Stage-2 ring vs star geometry-response scaling", "role": "img"},
            "interface_ladder.svg": {"title": "Stage-2 observer-interface ladder", "role": "img"},
        },
        "semantic_values": semantic,
        "semantic_values_sha256": hashlib.sha256(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "checksums": {"raw.json": None},
    }
    return {"svgs": {"policy_classes.svg": policy_svg, "fabric_scaling.svg": scaling_svg, "interface_ladder.svg": iface_svg}, "metadata": metadata}


def generate(raw_path: Path = DEFAULT_RAW, out_dir: Path = DEFAULT_OUT) -> Dict[str, Any]:
    raw = json.loads(Path(raw_path).read_text())
    out = compute_outputs(raw)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, text in out["svgs"].items():
        (out_dir / name).write_text(text)
    out["metadata"]["checksums"]["raw.json"] = _sha(Path(raw_path))
    (out_dir / "metadata.json").write_text(json.dumps(out["metadata"], indent=2, sort_keys=True) + "\n")
    return {"ok": True, "out_dir": str(out_dir), "svg_count": len(out["svgs"])}


def check(raw_path: Path = DEFAULT_RAW, out_dir: Path = DEFAULT_OUT) -> Dict[str, Any]:
    raw = json.loads(Path(raw_path).read_text())
    out = compute_outputs(raw)
    out_dir = Path(out_dir)
    errors = []
    for name, text in out["svgs"].items():
        p = out_dir / name
        if not p.exists() or p.read_text() != text:
            errors.append(f"svg mismatch {name}")
        if p.exists() and ('role="img"' not in p.read_text() or "<title>" not in p.read_text() or "<desc>" not in p.read_text() or "aria-label" not in p.read_text()):
            errors.append(f"svg accessibility missing {name}")
    meta_path = out_dir / "metadata.json"
    if not meta_path.exists():
        errors.append("metadata missing")
    else:
        try:
            meta = json.loads(meta_path.read_text())
            if meta.get("semantic_values") != out["metadata"]["semantic_values"]:
                errors.append("metadata semantic values mismatch")
            if meta.get("checksums", {}).get("raw.json") != _sha(Path(raw_path)):
                errors.append("metadata raw checksum mismatch")
        except Exception as exc:
            errors.append(f"metadata parse error {exc}")
    return {"ok": not errors, "errors": errors, "svg_count": len(out["svgs"])}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=DEFAULT_RAW)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = check(args.raw, args.out_dir) if args.check else generate(args.raw, args.out_dir)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
