"""Run the Round-10 `qca-spec-adv` lane and write deterministic results.

Usage from repo root:
    python3 -m experiments.round10_spec_adv.run_all
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/round10_spec_adv"
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"

SOURCE_PATHS = [
    "experiments/round10_spec_adv/__init__.py",
    "experiments/round10_spec_adv/core.py",
    "experiments/round10_spec_adv/run_all.py",
    "experiments/round10_spec_adv/notes.md",
    "experiments/round10_spec_adv/claims.tsv",
    "tests/test_round10_spec_adv.py",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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
        "round10_spec_adv:",
        "schema_checks", t["schema_checks"],
        "schema_failures", t["schema_failures"],
        "convention_witnesses", t["convention_witness_count"],
        "axiom_overclaims", t["axiom_overclaim_candidates"],
        "ledger_entries", t["ledger_entries"],
        "counterexamples", t["ledger_counterexamples"],
        "needs_qualification", t["ledger_needs_qualification"],
    )


if __name__ == "__main__":
    main()
