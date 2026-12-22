"""Run the Round-12 `spec-adv` audit lane and write deterministic results.

Usage from repo root:
    python3 -m experiments.round12_spec_adv.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/round12_spec_adv"
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"

SOURCE_PATHS = [
    "experiments/round12_spec_adv/__init__.py",
    "experiments/round12_spec_adv/core.py",
    "experiments/round12_spec_adv/run_all.py",
    "experiments/round12_spec_adv/notes.md",
    "experiments/round12_spec_adv/claims.tsv",
    "tests/test_round12_spec_adv.py",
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
        p = ROOT / rel
        if p.exists():
            source_hashes[rel] = sha256(p)
    manifest = {
        "lane": core.THIS_LANE,
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": core.COMMAND,
        "deterministic": True,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    t = results["totals"]
    print(
        "round12_spec_adv:",
        "contract_checks", t["schema_contract_checks"],
        "contract_violations", t["schema_contract_violations"],
        "hygiene_deviations", t["schema_hygiene_deviations"],
        "convention_witnesses", t["convention_witnesses"],
        "declaration_gaps", t["declaration_gaps"],
        "rederivation_checks", t["rederivation_checks"],
        "rederivation_failures", t["rederivation_failures"],
        "reconciliation_checks", t["reconciliation_checks"],
        "reconciliation_failures", t["reconciliation_failures"],
        "sustained_checks", t["sustained_checks"],
        "sustained_failures", t["sustained_failures"],
        "ledger_entries", t["ledger_entries"],
        "ledger_verdicts", t["ledger_verdicts"],
    )


if __name__ == "__main__":
    main()
