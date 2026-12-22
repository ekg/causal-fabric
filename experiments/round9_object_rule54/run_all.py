"""Generate `data/results.json` and `manifest.json` for the Rule-54 lane."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_object_rule54 import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_object_rule54/core.py",
    "experiments/round9_object_rule54/run_all.py",
    "experiments/round9_object_rule54/notes.md",
    "experiments/round9_object_rule54/claims.tsv",
    "tests/test_round9_object_rule54.py",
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

    manifest = {
        "lane": "round9_object_rule54",
        "command": "python3 -m experiments.round9_object_rule54.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["scope"]["caps"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        "round9_object_rule54",
        "moving_objects=", results["summary"]["canonical_moving_object_count"],
        "transducers=", results["summary"]["transducer_count"],
        "controls=", results["summary"]["control_count"],
        "results_sha256=", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
