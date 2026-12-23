"""Deterministic runner for Round-17 lane `fourparty`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_fourparty"
OWNER = "round17-fourparty"
ROUND = 17
PREFIX = "R17FOUR-"
COMMAND = "python3 -m experiments.round17_fourparty.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_fourparty.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> dict:
    body = core.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "status_labels": {
            "proved": "symbolic proof plus exact Fraction certificates in notes/core",
            "independently reproduced": "standard Bell/EPR normalization and 3-party seed context",
            "numerically supported": "not used",
            "conjectural": "geometric-price separation remains open",
            "refuted": "no counterexample to these claims",
        },
        "conventions": {
            "field": "Q/C tensor amplitudes; exact rational cuts",
            "exact_arithmetic": "int/Fraction; no floats/RNG/clock/sibling imports",
            "scope": "Level-I connected four-party structural separation only",
        },
        **body,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in ["__init__.py", "core.py", "run_all.py", "notes.md", "claims.tsv"]:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round17_fourparty.py"
    if test_path.exists():
        source_sha["tests/test_round17_fourparty.py"] = sha256_file(test_path)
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
        "parameters": results["parameters"],
        "notes": "Connected balanced 4-party matched-B pair T1/T2; exact rank T2=8, T1>=9; all cuts flat/equal; row-space rank-one obstruction; controlled lift of 3-party M2/Delta4 with shared-party Bell; geometric price open.",
    }
    (LANE_DIR / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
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
        "failures": results["summary"]["check_failures"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
