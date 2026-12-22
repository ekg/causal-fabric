"""Run the Round-15 A5 bench lane; write data/results.json and manifest.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round15_bench/__init__.py",
    "experiments/round15_bench/eca.py",
    "experiments/round15_bench/model.py",
    "experiments/round15_bench/fsm.py",
    "experiments/round15_bench/r54_family.py",
    "experiments/round15_bench/panel.py",
    "experiments/round15_bench/core.py",
    "experiments/round15_bench/run_all.py",
    "experiments/round15_bench/notes.md",
    "experiments/round15_bench/claims.tsv",
    "tests/test_round15_bench.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_results_sha256(results: Dict[str, object]) -> str:
    payload = json.dumps(results, indent=2, sort_keys=True) + "\n"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main() -> None:
    results = core.collect()
    # Deterministic re-run equality: collect() a second time and compare the
    # canonical JSON digest.  The digest is recorded inside the results file.
    rerun = core.collect()
    digest_first = canonical_results_sha256(results)
    digest_second = canonical_results_sha256(rerun)
    results["determinism"] = {
        "rerun_equal": digest_first == digest_second,
        "digest_sha256": digest_first,
        "rerun_digest_sha256": digest_second,
        "replication_count": 2,
    }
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
        "lane": core.LANE,
        "owner": core.OWNER,
        "round": 15,
        "command": "python3 -m experiments.round15_bench.run_all",
        "test_command": "python3 -m pytest -q tests/test_round15_bench.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "results_bytes": out.stat().st_size,
        "source_sha256": sources,
        "parameters": results["caps"],
        "counts": results["counts"],
        "checks_summary": results["checks_summary"],
        "missing_source_files": missing,
        "determinism": results["determinism"],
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
        "| panel kinds",
        cs["panel_rule_kinds"],
        "| growth",
        cs["r54_growth_success"],
        "/",
        cs["r54_growth_checks"],
        "| repair",
        cs["r54_repair_success"],
        "/",
        cs["r54_repair_safe_trials"],
        "| overgrowth_resistant",
        cs["r54_overgrowth_resistant"],
        "| heldout",
        cs["heldout_checks_total"],
        "| heldout failures",
        cs["heldout_failures_total"],
        "| checks failures",
        cs["checks_failures_total"],
        "| rerun_equal",
        results["determinism"]["rerun_equal"],
        "| missing sources",
        len(missing),
    )


if __name__ == "__main__":
    main()
