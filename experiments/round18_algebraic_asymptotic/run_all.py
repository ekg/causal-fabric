"""Deterministic runner for the Round-18 lane ``round18_algebraic_asymptotic``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_algebraic_asymptotic"
OWNER = "round18-algebraic-asymptotic"
ROUND = 18
PREFIX = "R18ALAS-"
COMMAND = "python3 -m experiments.round18_algebraic_asymptotic.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_algebraic_asymptotic.py"

SOURCE_NAMES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]

PARAMETERS = {
    "exact_arithmetic": (
        "Python int and fractions.Fraction over Q; Q(zeta_3) as pairs of Fractions; "
        "no floating point, no RNG, no clock, no third-party library, no sibling-lane import"
    ),
    "field": (
        "Q and Q(zeta_3) exact finite certificates; asymptotic statements over C via "
        "cited Strassen/CVZ/WZ25/Alder-Strassen results"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": core.caps_report(),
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
    checks, failed = sections.build_checks()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        "definitions": core.definitions_report(),
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
        },
    }
    return results


def write_results_and_manifest(results: dict) -> dict:
    results_text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    results_path = LANE_DIR / "data" / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(results_text, encoding="utf-8")
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(results_text.encode("utf-8")),
        "results_bytes": len(results_text.encode("utf-8")),
        "check_count": len(results["checks"]),
        "claim_count": claim_count(),
        "evidence_type": (
            "exact Q/Q(zeta_3) group-basis tensor profiles and Gram certificates, "
            "twisted group-algebra associativity/centre/Wedderburn-representation "
            "certificates, exact single-copy rank decompositions and Alder-Strassen "
            "windows, exact asymptotic subrank/rank formulas using Strassen theorems, "
            "conditional omega comparison ledgers, exact rational moment-point "
            "certificate, exact partial-transpose ranks for a matched non-flat pair, "
            "and cited primary theorems with exact versions/URLs/quote hashes"
        ),
        "notes": (
            "Exact Q~(A_{G,alpha})=|G| for all finite twisted group algebras; exact "
            "R~(A_{G,alpha})=sum d_i^omega from Wedderburn blocks; asymptotic "
            "equivalence with the trivial diagonal tensor iff omega=2 (or all blocks "
            "size 1); conditional strict asymptotic separation for any noncommutative "
            "block iff omega>2 (open). Single-copy rank gaps are unconditional. "
            "Conditional moment-polytope separations U_{n^2}/M_n for n=2,3,4 via "
            "2503.22633v1 Theorem 1.4 are single-copy only and do not imply asymptotic "
            "separation. No spectral-point or geometric-price separator is constructed; "
            "an exact balanced matched non-flat pair has PT ranks 14 vs 12."
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "source_sha256": {},
        "claim_ids": [],
    }
    # Source hashes (all committed owned source files plus the test file when present).
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            manifest["source_sha256"][str(p.relative_to(ROOT))] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round18_algebraic_asymptotic.py"
    if test_path.exists():
        manifest["source_sha256"][str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    claims_path = LANE_DIR / "claims.tsv"
    if claims_path.exists():
        ids = []
        for ln in claims_path.read_text(encoding="utf-8").splitlines()[1:]:
            if ln.strip():
                ids.append(ln.split("\t", 1)[0])
        manifest["claim_ids"] = ids
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print("lane=%s checks=%d all_ok=%s results_sha256=%s bytes=%d" % (
        LANE,
        results["summary"]["check_count"],
        results["summary"]["all_checks_passed"],
        manifest["results_sha256"],
        manifest["results_bytes"],
    ))
    if not results["summary"]["all_checks_passed"]:
        print("FAILED:", results["summary"]["failed_checks"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
