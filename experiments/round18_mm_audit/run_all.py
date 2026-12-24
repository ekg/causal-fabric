"""Deterministic runner for the Round-18 audit lane `round18_mm_audit`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_mm_audit"
OWNER = "round18-mm-audit"
ROUND = 18
PREFIX = "R18MMA-"
COMMAND = "python3 -m experiments.round18_mm_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_mm_audit.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "Python integers and fractions.Fraction; exact GF(p) modular "
                        "arithmetic for finite-field searches; no floats, no RNG, no clock, "
                        "no sibling or target imports",
    "field": "Q for all finite tensor certificates; C for cited asymptotic/spectral results; "
             "GF(p) for finite-field corroboration of the <3>_3 <= M_2 impossibility",
    "no_floating_point": True,
    "no_randomness": True,
    "no_clock": True,
    "no_sibling_imports": True,
    "read_targets_as_text_only": True,
    "caps": {
        "monomial_box_exhaustive_checked": 3375,
        "monomial_box_search_cap": 20000,
        "gf2_search_triples": 3375,
        "gf3_search_triples": 64000,
        "gf5_reduced_search_triples": 48672,
        "gf5_symmetry_reduction_orbit_check_fields": [2, 3, 5],
        "catalog_tensors": 13,
        "graph_tensors": 6,
        "group_tensors": 2,
        "max_flattening_dimension": 64,
        "note": "bounded exact computations certify finite identities, ranks, profiles and "
                "no-solution search results only; the Q(M_2)<=2 upper bound over C rests on "
                "the audited symbolic proof (and CLVW20 Proposition 15), not on finite search",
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
    test_path = ROOT / "tests" / "test_round18_mm_audit.py"
    if test_path.exists():
        source_sha["tests/test_round18_mm_audit.py"] = sha256_file(test_path)
    verdict_counts = results["verdict_counts"]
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
        "verdict_counts": verdict_counts,
        "target_lane": "round18_mm_connection",
        "target_results_sha256": results["target_snapshot"]["results_sha256"],
        "evidence_type": (
            "independent exact recomputation over Q and GF(p) of target identities, slice "
            "block identity, box and monomial certificates, exhaustive/ symmetry-reduced "
            "finite-field searches, profiles/flatness, Strassen/rectangular certificates, "
            "exact rational omega arithmetic, plus primary-source verification with "
            "versions/URLs/theorem numbers and a verdict/discrepancy ledger"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Independent adversarial audit of round18_mm_connection: Q(M_2)=2 value and "
            "target proof CONFIRMED, but novelty REFUTED (CLVW20 Proposition 15 n=2 already "
            "implies Q(M_2)<=2 and the strict gap vs Qbar=3; Vengrovski 2026 note reports "
            "Q_2=2); R=Rbar=7, Q~(M_2)=4, R~(M_2)=2^omega, single-copy/padding/class-K/GP8 "
            "and graph-tensor ledgers confirmed; Qbar=3 is a C-result (over Q open); "
            "GP1-GP7 equivalence conditional on committed round17_realize; omega bound valid "
            "but stale vs VZ26-reported omega<=9/4; discrepancy register D01-D13."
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
        "verdict_counts": manifest["verdict_counts"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
