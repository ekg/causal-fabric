"""Run the Round-11 bench lane; write data/results.json and manifest.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import bench

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round11_bench/__init__.py",
    "experiments/round11_bench/rules.py",
    "experiments/round11_bench/bench.py",
    "experiments/round11_bench/run_all.py",
    "experiments/round11_bench/notes.md",
    "experiments/round11_bench/claims.tsv",
    "tests/test_round11_bench.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = bench.collect()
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
        "lane": "round11_bench",
        "command": "python3 -m experiments.round11_bench.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "source_sha256": sources,
        "parameters": results["caps"],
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
        "| census candidates",
        cs["census_candidates_total"],
        "| scan backgrounds",
        cs["scan_backgrounds_total"],
        "| seeds tested/accepted",
        cs["scan_seeds_tested_total"],
        "/",
        cs["scan_seeds_accepted_total"],
        "| species",
        cs["scan_species_total"],
        "| transducers built",
        cs["transducers_built_total"],
        "| collision probes/detected",
        cs["collision_probes_total"],
        "/",
        cs["collision_detected_total"],
        "| invariant failures",
        cs["census_failures_total"]
        + cs["block_shift_failures_total"]
        + cs["scan_failures_total"]
        + cs["certificate_failures_total"]
        + cs["transducer_quotient_failures_total"]
        + cs["transducer_trajectory_failures_total"]
        + cs["transducer_independent_failures_total"]
        + cs["transducer_quotient_holdout_failures_total"]
        + cs["holdout_species_failures_total"]
        + cs["external_vector_failures_total"]
        + cs["random_row_control_failures_total"]
        + cs["padding_threshold_failures_total"]
        + cs["collision_failures_total"],
        "| missing sources",
        len(missing),
    )


if __name__ == "__main__":
    main()
