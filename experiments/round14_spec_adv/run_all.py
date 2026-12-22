"""Run the Round-14 ``spec-adv`` lane and write deterministic results.

Usage from repo root:
    python3 -m experiments.round14_spec_adv.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/round14_spec_adv"
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"

SOURCE_PATHS = [
    "experiments/round14_spec_adv/__init__.py",
    "experiments/round14_spec_adv/core.py",
    "experiments/round14_spec_adv/run_all.py",
    "experiments/round14_spec_adv/notes.md",
    "experiments/round14_spec_adv/claims.tsv",
    "tests/test_round14_spec_adv.py",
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
        "lane": core.LANE_DIR_NAME,
        "owner": "round14-spec-adv",
        "round": 14,
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "results_bytes": RESULTS_PATH.stat().st_size,
        "source_sha256": source_hashes,
        "command": core.COMMAND,
        "test_command": "python3 -m pytest -q tests/test_round14_spec_adv.py",
        "deterministic": True,
        "parameters": {
            "lane": core.LANE_DIR_NAME,
            "audited_lanes": core.LANE_DIRS,
            "ledger_verdicts": sorted(core.LEDGER_VERDICTS),
            "convention_fields": core.CONVENTION_FIELDS,
            "caps_note": "comparison-only finite checks; no floating point, RNG or wall-clock dependence",
        },
        "read_only_targets": core.LANE_DIRS
        + ["sources/round14_*", "proofs/lean/Round14.lean", "tests/test_round14_lean.py"],
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    t = results["totals"]
    print(
        "round14_spec_adv:",
        "lanes", t["lanes_audited"],
        "schema_checks", t["schema_checks_total"],
        "schema_failed", t["schema_checks_failed"],
        "contract_violations", t["contract_violations"],
        "hygiene_deviations", t["hygiene_deviations"],
        "convention_anchors", t["convention_anchors_total"],
        "convention_failed", t["convention_anchors_failed"],
        "witnesses", t["convention_witnesses"],
        "axiom_checks", t["axiom_checks_total"],
        "axiom_failed", t["axiom_checks_failed"],
        "rederivation_checks", t["rederivation_checks_total"],
        "rederivation_failed", t["rederivation_checks_failed"],
        "ledger", t["ledger_entries"],
        "consistent", t["ledger_consistent"],
        "consistent_with_declared_scope", t["ledger_consistent_with_declared_scope"],
        "needs_qualification", t["ledger_needs_qualification"],
        "conflict", t["ledger_conflict"],
    )


if __name__ == "__main__":
    main()
