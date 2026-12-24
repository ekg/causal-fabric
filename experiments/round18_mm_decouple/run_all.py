"""Deterministic runner for Round-18 lane `round18_mm_decouple`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_decouple"
OWNER = "round18-mm-decouple"
ROUND = 18
PREFIX = "R18MMD-"
COMMAND = "python3 -m experiments.round18_mm_decouple.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_decouple.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "Python integers and fractions.Fraction; rational "
                        "certificates; no floats, no RNG, no clock, no sibling imports",
    "field": "Q for all finite tensor profiles, flatness, slice-space and "
             "Wedderburn certificates; asymptotic statements over C via cited theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "monomial_box_cap": 8000,
        "max_gram_side": 16,
        "small_graph_count": 4,
        "graph_vertices_max": 4,
        "group_orders_max": 8,
        "note": "bounded exact computations certify finite facts only; heavy "
                "exhaustive graph-pair search and 5-vertex profiles were deliberately "
                "not run (timebox); asymptotic statements are symbolic proofs or "
                "explicitly cited theorems",
    },
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results() -> dict:
    body = sections.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        **body,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round18_mm_decouple.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_decouple.py"] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact Q rank/Gram/slice-space and Wedderburn linear-map certificates "
            "for finite group/cocycle, alternating/det_3, OA/twisted and graph "
            "tensors; exact rational moment-polytope p_4 certificate; cited "
            "primary theorems with versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Wedderburn reduction generalises the Delta_4/M_2 pair to every finite "
            "group/cocycle A_{G,alpha} vs Delta_d: matched flat profile [d,d,d], "
            "Q~=d, single-copy Q<=d-1/R>=d+1 and monotone maxrank/class-K blind, "
            "universal spectral separator iff omega>2 (no proof of omega>2). "
            "Alt_3=det_3 gives an omega-independent matched-spectrum decoupling "
            "template (Q~=3, R=R_bar=5, maxrank 2 vs 3, spectral invitation open "
            "in [3,5]). Orbit-supremum moment-polytope geometry decouples "
            "conditionally on VBCLNWZ25 Theorem 1.4; multiplicative spectral and "
            "GP1-GP7 do not. Resource operations/powers and unit padding do not "
            "decouple."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "checks": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
