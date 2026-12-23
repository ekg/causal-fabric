"""Deterministic runner for the Round-18 lane `round18_mm_connection`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_connection"
OWNER = "round18-mm-connection"
ROUND = 18
PREFIX = "R18MM-"
COMMAND = "python3 -m experiments.round18_mm_connection.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_connection.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "Python integers and fractions.Fraction; rational "
                        "certificates; no floats, no RNG, no clock, no sibling imports",
    "field": "Q for all finite tensor profiles, flatness and box certificates; "
             "asymptotic statements over C via cited spectral-point theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "catalog_tensors": 14,
        "graph_tensors": 6,
        "group_tensors": 2,
        "monomial_box_exhaustive_checked": 3375,
        "monomial_box_search_cap": 20000,
        "max_flattening_dimension": 64,
        "flatness_exact_limit": 64,
        "note": "bounded exact computations certify finite identities, ranks, "
                "profiles and boxes only; asymptotic statements are symbolic proofs "
                "or explicitly cited theorems",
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
    test_path = ROOT / "tests" / "test_round18_mm_connection.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_connection.py"] = sha256_file(test_path)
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
            "exact Q rational flattening ranks and Gram flatness checks, exact box "
            "restrictions, exact Strassen 7-term and rectangular factorisation "
            "certificates, exact graph-tensor cut-rank profiles, exact D4/Q8 group "
            "tensor profiles, and cited primary theorems with versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Q(M_2)=2 proved exactly (while border subrank Q_bar(M_2)=3 cited KMZ20); "
            "M_2=T_2(C_3), K_4=T_2(C_4), M_2 tensor M_2=M_4; R(M_2)=7 exact; "
            "Delta_4/M_2 spectral/GP1-GP7 separation iff omega>2 (conditional); "
            "single-copy Q/R/border-rank separate Delta_4/M_2 unconditionally; "
            "party padding and GP1-GP7 geometry do not decouple, while k=4 matched "
            "pairs and non-bipartite graph tensors remain open; no omega>2 claim."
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
