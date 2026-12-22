"""Run the Round-10 `qca-bench` panels and write committed data + manifest.

Deterministic and timing-free: no wall-clock values, no floating point.
Reproduce from the repository root:

    python3 -m experiments.round10_qca_bench.run_all
    python3 -m pytest -q tests/test_round10_qca_bench.py
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import checks

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = (
    "experiments/round10_qca_bench/__init__.py",
    "experiments/round10_qca_bench/fields.py",
    "experiments/round10_qca_bench/algebras.py",
    "experiments/round10_qca_bench/primitives.py",
    "experiments/round10_qca_bench/panel.py",
    "experiments/round10_qca_bench/dispersion.py",
    "experiments/round10_qca_bench/observables.py",
    "experiments/round10_qca_bench/checks.py",
    "experiments/round10_qca_bench/run_all.py",
    "experiments/round10_qca_bench/notes.md",
    "experiments/round10_qca_bench/claims.tsv",
    "tests/test_round10_qca_bench.py",
)

DISPERSION_COLUMNS = (
    "primitive",
    "momentum_index",
    "z",
    "trace_exact",
    "det_exact",
    "eigenvalue_1_exact",
    "eigenvalue_2_exact",
    "group_velocity_1_exact",
    "group_velocity_2_exact",
    "charpoly_lambda",
)

GAP_COLUMNS = (
    "primitive",
    "target_lambda",
    "unit_circle_bound_deg_gcd",
    "grid12_distinct",
    "grid12_multiplicity",
    "grid24_distinct",
    "grid24_multiplicity",
    "schur_no_unit_circle_roots",
    "certified_exact",
)

LIGHTCONE_COLUMNS = (
    "primitive",
    "implementation",
    "geometry",
    "t",
    "support_size",
    "support_sites",
    "max_graph_distance",
    "cone_radius",
    "inside_cone",
    "term_cap_exceeded",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _csv_value(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return "|".join(str(x) for x in value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return ""
    return value


def _write_csv(path: Path, columns, rows: List[Dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({col: _csv_value(row.get(col)) for col in columns})


def dispersion_rows(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows = []
    for pid, entry in sorted(results["dispersion"].items()):
        for point in entry["grid_momenta"]:
            eigs = point["eigenvalues_exact"] or []
            vels = point["group_velocities_exact"] or []
            rows.append(
                {
                    "primitive": pid,
                    "momentum_index": point["momentum_grid_index"],
                    "z": point["z"],
                    "trace_exact": point["trace_exact"],
                    "det_exact": point["det_exact"],
                    "eigenvalue_1_exact": eigs[0] if len(eigs) > 0 else "",
                    "eigenvalue_2_exact": eigs[1] if len(eigs) > 1 else "",
                    "group_velocity_1_exact": vels[0] if len(vels) > 0 else "",
                    "group_velocity_2_exact": vels[1] if len(vels) > 1 else "",
                    "charpoly_lambda": point["charpoly_lambda"],
                }
            )
    return rows


def gap_rows(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows = []
    for pid, entry in sorted(results["dispersion"].items()):
        for name, row in sorted(entry["gap_closings"].items()):
            if "grid_scans" in row:
                g12 = row["grid_scans"].get("12", {})
                g24 = row["grid_scans"].get("24", {})
                rows.append(
                    {
                        "primitive": pid,
                        "target_lambda": name,
                        "unit_circle_bound_deg_gcd": row["unit_circle_bound_deg_gcd"],
                        "grid12_distinct": g12.get("distinct_momenta"),
                        "grid12_multiplicity": g12.get("multiplicity_sum"),
                        "grid24_distinct": g24.get("distinct_momenta"),
                        "grid24_multiplicity": g24.get("multiplicity_sum"),
                        "schur_no_unit_circle_roots": row.get("schur_no_unit_circle_roots"),
                        "certified_exact": row["certified_exact"],
                    }
                )
            else:
                rows.append(
                    {
                        "primitive": pid,
                        "target_lambda": name,
                        "unit_circle_bound_deg_gcd": row["slice_bound_sum"],
                        "grid12_distinct": None,
                        "grid12_multiplicity": None,
                        "grid24_distinct": None,
                        "grid24_multiplicity": row["grid_multiplicity_sum"],
                        "schur_no_unit_circle_roots": None,
                        "certified_exact": row["certified_exact"],
                    }
                )
    return rows


def lightcone_rows(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows = []
    for key, entries in sorted(results["lightcones"].items()):
        pid, geometry = key.split(":", 1)
        for row in entries:
            if "support_union" in row:
                support = row["support_union"]
                max_dist = max((sum(c) for c in support), default=0)
                rows.append(
                    {
                        "primitive": pid,
                        "implementation": "walk",
                        "geometry": geometry,
                        "t": row["t"],
                        "support_size": row["union_size"],
                        "support_sites": support,
                        "max_graph_distance": max_dist,
                        "cone_radius": max((abs(hi) for _lo, hi in row["cone"]), default=0),
                        "inside_cone": row["inside_cone"],
                        "term_cap_exceeded": False,
                    }
                )
            else:
                rows.append(
                    {
                        "primitive": pid,
                        "implementation": "circuit",
                        "geometry": geometry,
                        "t": row["t"],
                        "support_size": row["support_size"],
                        "support_sites": row["support_sites"],
                        "max_graph_distance": row["max_graph_distance"],
                        "cone_radius": row["cone_radius"],
                        "inside_cone": row["inside_cone"],
                        "term_cap_exceeded": row["term_cap_exceeded"],
                    }
                )
    return rows


def main() -> None:
    results, cost_rows = checks.run_benchmark()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    results_path = data_dir / "results.json"
    results_path.write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    cost_json_path = data_dir / "cost_vectors.json"
    cost_json_path.write_text(
        json.dumps(
            {
                "lane": "round10_qca_bench",
                "columns": list(checks.COST_VECTOR_COLUMNS),
                "row_count": len(cost_rows),
                "rows": cost_rows,
            },
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    cost_csv_path = data_dir / "cost_vectors.csv"
    _write_csv(cost_csv_path, checks.COST_VECTOR_COLUMNS, cost_rows)

    disp_rows = dispersion_rows(results)
    disp_csv_path = data_dir / "dispersion.csv"
    _write_csv(disp_csv_path, DISPERSION_COLUMNS, disp_rows)

    gap = gap_rows(results)
    gap_csv_path = data_dir / "gap_closings.csv"
    _write_csv(gap_csv_path, GAP_COLUMNS, gap)

    lc = lightcone_rows(results)
    lc_csv_path = data_dir / "lightcones.csv"
    _write_csv(lc_csv_path, LIGHTCONE_COLUMNS, lc)

    missing = [rel for rel in SOURCE_FILES if not (ROOT / rel).exists()]
    if missing:
        raise SystemExit(f"missing manifest source files: {missing}")
    source_sha = {rel: sha256(ROOT / rel) for rel in SOURCE_FILES}
    manifest = {
        "lane": "round10_qca_bench",
        "command": "python3 -m experiments.round10_qca_bench.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha,
        "files": {
            "data/results.json": {"sha256": sha256(results_path)},
            "data/cost_vectors.json": {"sha256": sha256(cost_json_path)},
            "data/cost_vectors.csv": {"sha256": sha256(cost_csv_path)},
            "data/dispersion.csv": {"sha256": sha256(disp_csv_path)},
            "data/gap_closings.csv": {"sha256": sha256(gap_csv_path)},
            "data/lightcones.csv": {"sha256": sha256(lc_csv_path)},
        },
        "counts": results["counts"],
        "timing_free": True,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    counts = results["counts"]
    print(
        "qca_bench primitives",
        counts["primitive_count"],
        "cost rows",
        counts["cost_vector_rows"],
        "checks",
        counts["invariant_checks_total"],
        "failures",
        counts["invariant_failures_total"],
    )


if __name__ == "__main__":
    main()
