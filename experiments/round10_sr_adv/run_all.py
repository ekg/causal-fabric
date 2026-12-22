"""Run the round10_sr_adv lane; write data/results.json and manifest.json."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round10_sr_adv import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round10_sr_adv/__init__.py",
    "experiments/round10_sr_adv/exact.py",
    "experiments/round10_sr_adv/lightcone.py",
    "experiments/round10_sr_adv/boosts.py",
    "experiments/round10_sr_adv/walk1d.py",
    "experiments/round10_sr_adv/splitstep.py",
    "experiments/round10_sr_adv/doubling.py",
    "experiments/round10_sr_adv/audit.py",
    "experiments/round10_sr_adv/core.py",
    "experiments/round10_sr_adv/run_all.py",
    "experiments/round10_sr_adv/notes.md",
    "experiments/round10_sr_adv/claims.tsv",
    "tests/test_round10_sr_adv.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    result = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    source_hashes = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)

    manifest = {
        "lane": "round10_sr_adv",
        "owner": "round10-sr-adv",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round10_sr_adv.run_all",
        "test_command": "python3 -m pytest tests/test_round10_sr_adv.py -q",
        "deterministic": True,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    totals = result["totals"]
    cc = result["cross_check"]
    print(
        "round10_sr_adv:",
        "checks", totals["checks"],
        "all_ok", totals["all_ok"],
        "failures", len(totals["failures"]),
        "cross_check", f"{cc['n_match']}/{cc['n_compared']} match",
        "disclosed_mismatches", cc["mismatches"],
    )


if __name__ == "__main__":
    main()
