"""Run all Round-7B lane-9 benchmark examples/checks and write results+manifest.

Commands:
    python3 -m experiments.round7b_bench.run_all
    python3 -m pytest -q tests/test_round7b_bench.py

Writes ``data/results.json`` (deterministic, hashed by ``manifest.json``),
``manifest.json``, and ``data/timings.json`` (wall-clock, deliberately not
hashed by the deterministic manifest).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, Tuple

from . import checks, examples

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def compute() -> Tuple[Dict[str, object], Dict[int, Dict[str, object]]]:
    profiles = checks.make_profiles(
        relation_t_cap=examples.RELATION_T_CAP,
        fold_t_max=examples.FOLD_T_MAX,
    )
    classification = checks.check_rule_classification(
        profiles,
        relation_t_cap=examples.RELATION_T_CAP,
        fold_t_max=examples.FOLD_T_MAX,
    )
    ring3 = checks.ring_relation_scan(profiles, 3, t_max=4)
    ring4 = checks.ring_relation_scan(profiles, 4, t_max=4)
    false_pos = checks.check_false_positive_witnesses(
        profiles, ring4_scan=ring4
    )
    benchmark = examples.benchmark_grid(profiles)
    reversal = examples.reversal_summary(benchmark["cases"])  # type: ignore[arg-type]
    accounting = examples.accounting_examples(profiles)
    grammar_rows = examples.grammar_table()
    check_results = {
        "classification": classification,
        "ring_relation_n3": ring3,
        "ring_relation_n4": ring4,
        "affine_battery": checks.check_affine_battery(5, 8),
        "cone_battery": checks.check_cone_battery(4, (0, 1, 2, 3, 5)),
        "relation_battery": checks.check_relation_battery(profiles, 4, 10),
        "fold_battery": checks.check_fold_battery(profiles, 4, 10),
        "rule90_battery": checks.check_rule90_battery(4, 10),
        "counter_formulas": checks.check_counter_formulas(),
    }
    results = {
        "lane": "round7b_bench",
        "status_labels": (
            "proved (exhaustive finite-window identities and exact finite "
            "arithmetic), bounded exact verification; no asymptotic fits"
        ),
        "cost_units": (
            "exact SLP node-record inspections, base SLP point queries, local "
            "rule evaluations, declared bit operations (ANF gates plus bit I/O "
            "and XOR/fold toggles), index/loop operations, declared memory "
            "bits; total_ops is the declared unit-cost sum of those counters"
        ),
        "classification_rows": examples.compact_profiles(profiles),
        "rule_classification": classification,
        "grammars": grammar_rows,
        "benchmark": benchmark,
        "reversal_summary": reversal,
        "accounting_examples": accounting,
        "false_positives": false_pos,
        "checks": check_results,
        "parameters": {
            "selected_rules": list(examples.SELECTED_RULES),
            "main_grammars": list(examples.MAIN_GRAMMARS),
            "sizes": list(examples.SIZES),
            "times": list(examples.TIMES),
            "targets": {str(k): v for k, v in examples.TARGETS.items()},
            "lcg_seed": examples.LCG_SEED,
            "relation_t_cap": examples.RELATION_T_CAP,
            "fold_t_max": examples.FOLD_T_MAX,
            "cone_battery_n": 4,
            "cone_battery_t_values": [0, 1, 2, 3, 5],
            "affine_battery_n": 5,
            "affine_battery_t_max": 8,
            "relation_battery_n": 4,
            "relation_battery_t_max": 10,
            "fold_battery_n": 4,
            "fold_battery_t_max": 10,
            "rule90_battery_n": 4,
            "rule90_battery_t_max": 10,
            "ring_relation_scan_n": [3, 4],
            "ring_relation_scan_t_cap": 4,
        },
    }
    return results, profiles


def collect() -> Dict[str, object]:
    results, _ = compute()
    return results


def main() -> None:
    results, profiles = compute()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round7b_bench.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": results["parameters"],
        "timings_file": "data/timings.json",
        "timings_excluded_from_manifest": True,
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    timings = examples.collect_timings(profiles)
    (out_dir / "timings.json").write_text(
        json.dumps(timings, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    print("manifest sha256:", manifest["results_sha256"])
    print("timings:", out_dir / "timings.json")


if __name__ == "__main__":
    main()
