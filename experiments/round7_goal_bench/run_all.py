"""Run the Round-7 lane-10 benchmark, queue self-tests and evaluator.

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
The queue evaluation report is embedded in ``results.json`` (summary only);
its own criteria check fields that do not depend on that embedded report.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import benchmark as benchmark_mod
from .evaluate_queue import SCHEMA_VERSION, evaluate_queue_file

ROOT = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    results = benchmark_mod.collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    # First write makes results.json available to queue criteria such as Q-9.
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")

    def write_manifest() -> None:
        current = out.read_bytes()
        manifest = {
            "command": "python3 -m experiments.round7_goal_bench.run_all",
            "results_file": "results.json",
            "results_sha256": hashlib.sha256(current).hexdigest(),
            "results_bytes": len(current),
            "parameters": {
                "verification_small_N_max": benchmark_mod.VERIFY_SMALL_N_MAX,
                "verification_small_T_max": benchmark_mod.VERIFY_SMALL_T_MAX,
                "verification_medium_grids": benchmark_mod.VERIFY_MEDIUM_GRIDS,
                "additive_k_max": benchmark_mod.ADDITIVE_K_MAX,
                "nonlinear_k_max": benchmark_mod.NONLINEAR_K_MAX,
                "large_N_log2": 30,
                "benchmark_rules": benchmark_mod.ca.BENCHMARK_RULES,
                "queue_schema_version": SCHEMA_VERSION,
            },
        }
        (ROOT / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        )

    # Preliminary manifest so the done-task evidence list (which includes
    # manifest.json) exists during queue evaluation; rewritten below.
    write_manifest()

    self_tests = benchmark_mod.queue_evaluator_self_tests(
        queue_path=REPO_ROOT / "mission_queue.json",
        repo_root=REPO_ROOT,
    )
    queue_report = evaluate_queue_file(
        queue_path=REPO_ROOT / "mission_queue.json",
        repo_root=REPO_ROOT,
    )
    results["checks"]["queue_evaluator_self_tests"] = self_tests
    results["queue_validation"] = {
        "ok": queue_report.get("ok"),
        "queue_path": queue_report.get("queue_path"),
        "schema_version": SCHEMA_VERSION,
        "errors": queue_report.get("errors", []),
        "warnings": queue_report.get("warnings", []),
        "summary": queue_report.get("summary", {}),
        "criteria": queue_report.get("criteria", []),
    }
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    write_manifest()
    print(
        "wrote results and manifest; "
        f"verification_failures={results['checks']['verification']['failure_count']} "
        f"large_failures={results['checks']['large_closed_form']['failure_count']} "
        f"queue_selftest_failures={self_tests['failure_count']} "
        f"queue_ok={queue_report.get('ok')}"
    )
    if not queue_report.get("ok") or self_tests["failure_count"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
