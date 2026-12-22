"""Run the Round-13 bench lane; write data/results.json and manifest.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round13_bench/__init__.py",
    "experiments/round13_bench/eca.py",
    "experiments/round13_bench/core.py",
    "experiments/round13_bench/run_all.py",
    "experiments/round13_bench/notes.md",
    "experiments/round13_bench/claims.tsv",
    "tests/test_round13_bench.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = core.collect()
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
        "lane": "round13_bench",
        "owner": "round13-bench",
        "command": "python3 -m experiments.round13_bench.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "source_sha256": sources,
        "parameters": results["caps"],
        "counts": results["counts"],
        "checks_summary": results["checks_summary"],
        "missing_source_files": missing,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    cs = results["counts"]
    chk = results["checks_summary"]
    print(
        "wrote",
        out,
        "| census candidates",
        cs["census_candidates_total"],
        "| family backgrounds/tracks",
        cs["background_families_total"],
        "/",
        cs["family_tracks_total"],
        "| seeds/samples",
        cs["seeds_tested_total"],
        "/",
        cs["segmentation_samples_total"],
        "| segments/interfaces",
        cs["segment_count_total"],
        "/",
        cs["interface_count_total"],
        "| collisions",
        cs["collisions_detected_total"],
        "| witness diff counts",
        cs["long_witness_diff_counts"],
        "| witness velocities",
        cs["long_witness_interface_velocities"],
        "| invariant failures",
        chk["invariant_failures_total"],
        "| missing sources",
        len(missing),
    )


if __name__ == "__main__":
    main()
