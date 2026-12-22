"""Run the Round-12 bench lane; write data/results.json and manifest.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import closure
from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round12_bench/__init__.py",
    "experiments/round12_bench/core.py",
    "experiments/round12_bench/closure.py",
    "experiments/round12_bench/run_all.py",
    "experiments/round12_bench/notes.md",
    "experiments/round12_bench/claims.tsv",
    "tests/test_round12_bench.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = closure.collect()
    out_dir = BASE / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    sources: Dict[str, str] = {}
    missing = []
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            sources[rel] = sha256_file(path)
        else:
            missing.append(rel)
    manifest = {
        "lane": "round12_bench",
        "command": "python3 -m experiments.round12_bench.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "source_sha256": sources,
        "parameters": {
            "caps": results["caps"],
            "panel": list(core.PANEL),
        },
        "counts": results["counts"],
        "missing_source_files": missing,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    cs = results["counts"]
    print(
        "wrote",
        out,
        "| rules",
        cs["rules_total"],
        "| species unique/selected",
        cs["species_unique_total"],
        "/",
        cs["species_selected_total"],
        "| rounds",
        cs["rounds_total"],
        "| probes/checks/detected",
        cs["collision_probes_total"],
        "/",
        cs["collision_checks_total"],
        "/",
        cs["collision_detected_total"],
        "| transducers built/skipped",
        cs["transducers_built_total"],
        "/",
        cs["transducers_skipped_total"],
        "| statuses",
        cs["closure_status_counts"],
        "| canonicalization checks/failures",
        cs["canonicalization_checks_total"],
        "/",
        cs["canonicalization_failures_total"],
        "| event-driven checks/failures",
        cs["event_driven_checks_total"],
        "/",
        cs["event_driven_failures_total"],
        "| missing sources",
        len(missing),
    )


if __name__ == "__main__":
    main()
