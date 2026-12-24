"""Deterministic runner for Round-18 Wave-12 lane `round18_mm_border3`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_border3"
OWNER = "round18-mm-border3"
ROUND = 18
PREFIX = "R18MB3-"
COMMAND = "python3 -m experiments.round18_mm_border3.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_border3.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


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
        **body,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
    }


def write_results_and_manifest(results: dict) -> dict:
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
    test_path = ROOT / "tests" / "test_round18_mm_border3.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_border3.py"] = sha256_file(test_path)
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
            "exact rational (Fraction) restriction witnesses <8>_3 <= "
            "M_{3,4,4} and <2m>_3 <= M_{m,3,m}, integer-cleared canonical "
            "contraction certificates, exact quadratic / integer-refinement "
            "upper bounds, exact 3-subspace configuration and eigenvalue "
            "compatibility checks, exact Koszul dimension caps and "
            "asymptotic obstruction inequalities, symbolic infinite-family "
            "proof, and primary theorems with versions/URLs/theorem numbers "
            "and response ids"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int and fractions.Fraction only; no floats, no RNG, "
                "no clock, no sibling imports"
            ),
            "field": (
                "Q (hence C and characteristic 0) for explicit witnesses; "
                "quadratic/integer-refinement upper over every field; KMZ "
                "border/geometric rank over an algebraically closed field (C)"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": core.CAPS,
        },
        "notes": (
            "NEW: Q(M_{3,4,4}) = 8 exactly (all permutations of (3,4,4)); "
            "infinite family Q(M_{m,3,m}) = 2m for all m >= 3 via an explicit "
            "rational equality-case witness; m=2 exception Q(M_{2,3,2})=3<4; "
            "asymptotic single-Koszul cap <= n^2 for square M_n (cannot prove "
            "omega>2).  Unchanged: Q(M_5) in [12,14], R(M_3) in [17,23], "
            "R(M_4) in [31,48].  No omega>2 proof or priority claim."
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
        "owner": manifest["owner"],
        "round": manifest["round"],
        "checks": manifest["check_count"],
        "claims": manifest["claim_count"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
