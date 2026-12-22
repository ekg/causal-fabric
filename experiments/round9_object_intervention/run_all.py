"""Generate data/results.json and manifest.json for the object-intervention lane."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_object_intervention import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_object_intervention/__init__.py",
    "experiments/round9_object_intervention/core.py",
    "experiments/round9_object_intervention/run_all.py",
    "experiments/round9_object_intervention/notes.md",
    "experiments/round9_object_intervention/claims.tsv",
    "tests/test_round9_object_intervention.py",
]

DEPENDENCY_FILES = [
    "experiments/round9_object_theory/objects.py",
    "experiments/round9_object_theory/transducers.py",
    "experiments/round9_object_theory/cybernetics.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)
    dependency_hashes = {}
    for rel in DEPENDENCY_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required dependency file missing: {rel}")
        dependency_hashes[rel] = sha256_file(p)

    manifest = {
        "lane": "round9_object_intervention",
        "owner": "round9-object-intervention",
        "round": 9,
        "command": "python3 -m experiments.round9_object_intervention.run_all",
        "test_command": "python3 -m pytest tests/test_round9_object_intervention.py -q",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "dependency_sha256": dependency_hashes,
        "parameters": results["scope"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        "round9_object_intervention",
        "configurations=", len(results["regions"]),
        "horizon=", results["scope"]["horizon"],
        "toy_policies=", results["toy_identifiability"]["policy_count"],
        "results_sha256=", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
