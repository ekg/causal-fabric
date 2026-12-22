"""Run the Round-14 bench lane; write data/results.json and manifest.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round14_bench/__init__.py",
    "experiments/round14_bench/eca.py",
    "experiments/round14_bench/closure.py",
    "experiments/round14_bench/constructs.py",
    "experiments/round14_bench/core.py",
    "experiments/round14_bench/run_all.py",
    "experiments/round14_bench/notes.md",
    "experiments/round14_bench/claims.tsv",
    "tests/test_round14_bench.py",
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
        "lane": "round14_bench",
        "owner": "round14-bench",
        "round": 14,
        "command": "python3 -m experiments.round14_bench.run_all",
        "test_command": "python3 -m pytest -q tests/test_round14_bench.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "results_bytes": out.stat().st_size,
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
    print(
        "wrote",
        out,
        "| bytes",
        out.stat().st_size,
        "| rules",
        cs["rules_total"],
        "| molecules/interfaces",
        cs["molecule_species_total"],
        "/",
        cs["interface_species_total"],
        "| reaction probes",
        cs["reaction_probes_total"],
        "| status totals",
        cs["reaction_status_totals"],
        "| core sizes",
        cs["core_sizes_by_rule"],
        "| organizational status",
        cs["organizational_status_by_rule"],
        "| heldout",
        cs["heldout_checks_total"],
        "| invariant failures",
        cs["invariant_failures_total"],
        "| missing sources",
        len(missing),
    )


if __name__ == "__main__":
    main()
