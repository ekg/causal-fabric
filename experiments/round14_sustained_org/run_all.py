"""Deterministic driver for Round-14 lane B3 ``sustained-org``.

Writes ``data/results.json`` and ``manifest.json`` inside this lane directory.
Run from the repository root:

    python3 -m experiments.round14_sustained_org.run_all

The driver records SHA-256 over deterministic ASCII JSON and repo-relative
source hashes for core/run_all/notes/claims/test/init.  No floating point,
randomness or wall-clock dependence is used.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

LANE = "round14_sustained_org"
OWNER = "round14-sustained-org"
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round14_sustained_org/__init__.py",
    "experiments/round14_sustained_org/core.py",
    "experiments/round14_sustained_org/run_all.py",
    "experiments/round14_sustained_org/notes.md",
    "experiments/round14_sustained_org/claims.tsv",
    "tests/test_round14_sustained_org.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results = core.build_results()
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path = data_dir / "results.json"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required lane source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "command": "python3 -m experiments.round14_sustained_org.run_all",
        "test_command": "python3 -m pytest -q tests/test_round14_sustained_org.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["caps"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    s = results["summary"]
    print(
        "round14_sustained_org:",
        "checks", results["checks"]["total"],
        "failures", results["checks"]["failures"],
        "organization_class", s["organization_class_size"],
        "collisions_in_horizon", s["collisions_in_horizon"],
        "perturbation_events_in_horizon", s["perturbation_events_in_horizon"],
        "max_recovery_delay", s["max_recovery_delay"],
        "repeated_maintenance_verdict", s["repeated_maintenance_verdict"],
        "phase0_single_cell_restored", s["phase0_single_cell_restored"],
        "phase0_single_cell_non_restored", s["phase0_single_cell_non_restored"],
        "results_sha256", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
