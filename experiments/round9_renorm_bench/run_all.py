"""Run the Round-9 renorm-bench panels and write committed data + manifest.

Deterministic, timing-free: no wall-clock values are written.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import checks, core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = (
    "experiments/round9_renorm_bench/__init__.py",
    "experiments/round9_renorm_bench/core.py",
    "experiments/round9_renorm_bench/checks.py",
    "experiments/round9_renorm_bench/run_all.py",
    "experiments/round9_renorm_bench/notes.md",
    "experiments/round9_renorm_bench/claims.tsv",
    "tests/test_round9_renorm_bench.py",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _csv_value(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return "|".join(str(x) for x in value)
    if isinstance(value, bool):
        return "true" if value else "false"
    return value


def _write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    columns = list(core.COST_VECTOR_COLUMNS)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {col: _csv_value(row[col]) for col in columns}
            )


def main() -> None:
    results, rows = checks.run_benchmark()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    results_path = data_dir / "results.json"
    results_path.write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    cost_json_path = data_dir / "cost_vectors.json"
    cost_json = {
        "lane": "round9_renorm_bench",
        "columns": list(core.COST_VECTOR_COLUMNS),
        "row_count": len(rows),
        "rows": rows,
    }
    cost_json_path.write_text(
        json.dumps(cost_json, sort_keys=True) + "\n", encoding="utf-8"
    )

    cost_csv_path = data_dir / "cost_vectors.csv"
    _write_csv(cost_csv_path, rows)

    missing = [rel for rel in SOURCE_FILES if not (ROOT / rel).exists()]
    if missing:
        raise SystemExit(f"missing manifest source files: {missing}")
    source_sha = {rel: sha256(ROOT / rel) for rel in SOURCE_FILES}
    manifest = {
        "lane": "round9_renorm_bench",
        "command": "python3 -m experiments.round9_renorm_bench.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha,
        "files": {
            "data/results.json": {"sha256": sha256(results_path)},
            "data/cost_vectors.json": {"sha256": sha256(cost_json_path)},
            "data/cost_vectors.csv": {"sha256": sha256(cost_csv_path)},
        },
        "counts": results["counts"],
        "timing_free": True,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    inv = results["invariants"]
    print(
        "renorm_bench rows",
        len(rows),
        "configs",
        results["counts"]["config_count"],
        "q_failures",
        inv["quotient_leq_2pw"]["failure_count"],
        "idem_failures",
        inv["minimization_idempotence"]["failure_count"],
        "replay_failures",
        inv["behavior_replay_equality"]["failure_count"],
        "signature_failures",
        inv["refinement_vs_signature"]["failure_count"],
        "affine_failures",
        results["affine_formula_scan"]["failure_count"],
        "nonaffine_formula_mismatches",
        results["failure_cases"]["non_affine_vs_linear_part_formula"][
            "mismatch_count"
        ],
    )


if __name__ == "__main__":
    main()
