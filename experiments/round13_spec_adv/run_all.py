"""Run the Round-13 ``spec-adv`` lane and write deterministic results.

Usage from repo root:
    python3 -m experiments.round13_spec_adv.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/round13_spec_adv"
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"

SOURCE_PATHS = [
    "experiments/round13_spec_adv/__init__.py",
    "experiments/round13_spec_adv/core.py",
    "experiments/round13_spec_adv/run_all.py",
    "experiments/round13_spec_adv/notes.md",
    "experiments/round13_spec_adv/claims.tsv",
    "tests/test_round13_spec_adv.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = core.run_all()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(results, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": core.THIS_LANE,
        "owner": "round13-spec-adv",
        "round": 13,
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": core.COMMAND,
        "test_command": "python3 -m pytest -q tests/test_round13_spec_adv.py",
        "deterministic": True,
        "read_only_targets": core.LANE_DIRS
        + ["sources/round13_*", "proofs/lean/Round13.lean", "tests/test_round13_lean.py"],
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    t = results["totals"]
    print(
        "round13_spec_adv:",
        "lanes", t["lanes_audited"],
        "schema_checks", t["schema_checks"],
        "schema_violations", t["schema_violations"],
        "hygiene_deviations", t["schema_hygiene_deviations"],
        "convention_missing_anchors", t["convention_missing_anchors"],
        "convention_witnesses", t["convention_witnesses"],
        "axiom_checks", t["axiom_checks"],
        "axiom_failed", t["axiom_failed"],
        "rederivation_checks", t["rederivation_checks"],
        "rederivation_failed", t["rederivation_failed"],
        "ledger", t["ledger_entries"],
        "consistent", t["ledger_consistent"],
        "needs_qualification", t["ledger_needs_qualification"],
        "counterexample", t["ledger_counterexample"],
    )


if __name__ == "__main__":
    main()
