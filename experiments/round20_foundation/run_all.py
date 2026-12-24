"""Deterministic runner for the Round-20 lane `round20_foundation`.

Usage (from repo root):
    python3 -m experiments.round20_foundation.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources, the
runner, notes, claim ledger and test file.  No floating point, randomness,
wall clock or sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round20_foundation"
OWNER = "round20-foundation"
ROUND = 20
PREFIX = "R20FND-"
COMMAND = "python3 -m experiments.round20_foundation.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_foundation.py"

SOURCE_NAMES = [
    "__init__.py", "core.py", "sections.py", "run_all.py",
    "notes.md", "claims.tsv",
]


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
        "claim_prefix": PREFIX,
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
    test_path = ROOT / "tests" / "test_round20_foundation.py"
    if test_path.exists():
        source_sha["tests/test_round20_foundation.py"] = sha256_file(test_path)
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
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact int finite partition-lattice tables, executable total tables, "
            "exhaustive certificate evaluation over all X, constructive witness "
            "reconstruction, exact bounded backtracking solver/selector, raw "
            "product cross-checks, bounded exhaustive enumerations and analytic "
            "self-contained proofs"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int and finite partition/codebook tables; no floats, no "
                "RNG, no clock, no third-party or sibling-lane imports"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "no_third_party_import": True,
            "caps": results["conventions"]["declared_caps"],
            "theorems": {k: v["title"] for k, v in results["theorems"].items()},
            "cost_coordinates": results["conventions"]["cost_coordinates"],
            "model_axiom_count": len(results["conventions"]["model_axioms"]),
            "no_primary_source_imported": True,
        },
        "solver_entrypoint": results["solver_specification"]["entrypoint"],
        "selection_entrypoint": results["solver_specification"]["selection_entrypoint"],
        "optimization_entrypoint": results["solver_specification"]["optimization_entrypoint"],
        "verification": results["solver_specification"]["verification"],
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> int:
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(f"lane={LANE} checks={manifest['checks_passed']}/{manifest['check_count']} "
          f"all_checks_passed={manifest['all_checks_passed']} "
          f"claims={manifest['claim_count']} results_sha256={manifest['results_sha256']}")
    return 0 if manifest["all_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
