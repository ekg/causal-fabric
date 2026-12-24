"""Deterministic runner for Round-18 Wave-9 lane `round18_mm_higher`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_higher"
OWNER = "round18-mm-higher"
ROUND = 18
PREFIX = "R18MMH-"
COMMAND = "python3 -m experiments.round18_mm_higher.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_higher.py"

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
    test_path = ROOT / "tests" / "test_round18_mm_higher.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_higher.py"] = sha256_file(test_path)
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
            "exact Q/GF(2) ranks and integer tensor identities, closed-form "
            "Koszul dimension caps with brute-force verification, exhaustive "
            "0/1 projection search for the M_2 Koszul certificate, bounded "
            "clean coordinate matching DFS witnesses, exact rational quadratic/"
            "integer-refinement bounds and asymptotic limit identities, "
            "composite and squared-format subrank windows, exact rational "
            "omega comparisons, and cited primary theorems with versions/URLs/"
            "theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int, fractions.Fraction, exact GF(2) bitsets; no "
                "floats, no RNG, no clock, no sibling imports"
            ),
            "field": (
                "Q and GF(2) for finite certificates; C for asymptotic/"
                "spectral statements and the KMZ border/GR formula"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": core.CAPS,
        },
        "notes": (
            "Closed-form Koszul dimension cap for M_n: 2n^2-2 (even n), "
            "2n^4/(n^2+1) (odd n), strictly below 2n^2-1 for even n; "
            "asymptotic quadratic bound equals min-cut gauge; self-contained "
            "Koszul certificate Rbar(M_2)>=6; improved squared/composite and "
            "side-5/6 rectangular subrank lower bounds; candidate invariant "
            "no-gos; no omega>2 proof; target windows Q(M_5) [12,14], "
            "Q(M_{3,4,4}) [7,8], R(M_3) [17,23], R(M_4) [31,48] unchanged."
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
