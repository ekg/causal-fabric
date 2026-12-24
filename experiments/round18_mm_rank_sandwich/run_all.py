"""Deterministic runner for Round-18 lane `round18_mm_rank_sandwich`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_rank_sandwich"
OWNER = "round18-mm-rank-sandwich"
ROUND = 18
PREFIX = "R18MMR-"
COMMAND = "python3 -m experiments.round18_mm_rank_sandwich.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_rank_sandwich.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": (
        "Python integers and fractions.Fraction; exact GF(2) bit labels; "
        "rational certificates; no floats, no RNG, no clock, no sibling imports"
    ),
    "field": (
        "Q for all finite tensor, rank, box, graph and table certificates; "
        "asymptotic statements over C via cited theorems; border subrank/GR "
        "formula over an algebraically closed field (C)"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": core.CAPS,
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
    test_path = ROOT / "tests" / "test_round18_mm_rank_sandwich.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_rank_sandwich.py"] = sha256_file(test_path)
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
            "exact Q rational ranks, exact coordinate restriction certificates, "
            "exhaustive finite coordinate-box and graph enumerations, exact "
            "Strassen 7-term and 49-term M_4 certificates, exact twisted "
            "group-algebra and Fourier identities, exact rational omega "
            "comparisons, and cited primary theorems with versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Q(M_2)=2, Q(M_3)=6, Q(M_4)=9 exact; Q(M_5) sharpened to [12,14] "
            "via audited quadratic equality exclusion and exhaustive box maximum 12; "
            "exact rectangular Q table for all 1<=b,a,c<=4 except [7,8] for the "
            "three cyclic permutations of (3,4,4); exact min-dim-1 family; "
            "border/geometric rank sandwiches; asymptotic interval [r^2, r^omega] "
            "with strictness conditional on open omega>2; twisted group-algebra "
            "S_pauli~M_2 and S_trivial~<4>_3; T(G_3) in [4,7] and rank 64."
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
