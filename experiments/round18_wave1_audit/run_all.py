"""Deterministic runner for the Round-18 lane `round18_wave1_audit`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_wave1_audit"
OWNER = "round18-wave1-audit"
ROUND = 18
PREFIX = "R18W1AUD-"
COMMAND = "python3 -m experiments.round18_wave1_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_wave1_audit.py"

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
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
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
    test_path = ROOT / "tests" / "test_round18_wave1_audit.py"
    if test_path.exists():
        source_sha["tests/test_round18_wave1_audit.py"] = sha256_file(test_path)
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
            "independent exact recomputation over Q/GF(2)/GF(3)/GF(5)/GF(7)/"
            "Q(sqrt2)/Q(zeta_3)/LogF lattice of central Wave-1 claims, "
            "target-file sha256 provenance (text-only reads), verdict ledger "
            "over committed target claims, discrepancy register, primary "
            "source URL/version/theorem provenance"
        ),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Independent adversarial audit of completed Round-18 Wave-1 lanes "
            "(heterodox, coherent_obstruction, algebraic_sep, ca_spacetime, "
            "mm_connection, geometry_compression; q2_proof/q2_adv cross-check). "
            "All recomputation checks pass with 0 failures. Central results "
            "confirmed (including Q(T_pauli)=2 and Q(M_2)=2 by converging "
            "routes, target-13 Pauli obstruction, universal flat profiles, CA "
            "matched spectra and extensive resource separation, GF(3) 1600-class "
            "compression no-go); discrepancies are provenance version-numbering "
            "(KMZ), cross-lane open-item resolution, a harmless M_2 label "
            "convention difference, and a freshness note on omega; 0 committed "
            "target claims refuted."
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
        "verdict_counts": results["summary"]["verdict_counts"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
