"""Deterministic runner for the Round-20 lane `round20_solver_audit`.

Usage (from repo root):
    python3 -m experiments.round20_solver_audit.run_all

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
LANE = "round20_solver_audit"
OWNER = "round20-solver-audit"
ROUND = 20
PREFIX = "R20AUD-"
COMMAND = "python3 -m experiments.round20_solver_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_solver_audit.py"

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
    test_path = ROOT / "tests" / "test_round20_solver_audit.py"
    if test_path.exists():
        source_sha["tests/test_round20_solver_audit.py"] = sha256_file(test_path)
    r19 = results["differential_comparison"]["round19_json_source"]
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
            "independent exact collision-set equivalence-relation enumeration, "
            "exact bounded backtracking solver and plain product cross-check, "
            "explicit message-function witnesses audited on realised tuples, "
            "independently checkable collision refutation trees, metamorphic "
            "invariants and differential comparison against committed "
            "Round-19 foundation solver JSON text"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int and exact finite equivalence-relation enumeration; "
                "no floats, no RNG, no wall clock, no third-party imports and no "
                "import of round19_foundation or round19_gap"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_third_party_import": True,
            "no_sibling_lane_import": True,
            "caps": results["conventions"]["caps"],
            "round19_foundation_json": {
                "path": r19["path"],
                "sha256": r19["sha256"],
                "bytes": r19["bytes"],
                "read_mode": r19["read_mode"],
            },
            "differential_caps_summary": results["differential_caps_report"]["summary"],
            "findings": {f["id"]: {"title": f["title"], "status": f["status"]}
                         for f in results["findings"]},
        },
        "solver_entrypoint": results["solver_specification"]["entrypoint"],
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
