"""Deterministic driver for Round 5B lane 6.

Reproduce from the repository root:

    python3 experiments/r5b_causal_stochastic/run_experiments.py

Writes `results.json` (exact rational outputs encoded as strings) and
`manifest.json` (command, Python version, runtime, SHA-256 of results).
No randomness, no external data, no floating point in the computed report
(rounded entropy display fields are named `*_rounded`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.r5b_causal_stochastic.checker import build_report, json_safe


def canonical_json(obj) -> str:
    return json.dumps(json_safe(obj), indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Round 5B lane 6 exact experiments")
    parser.add_argument("--exhaustive-denominator", type=int, default=2)
    args = parser.parse_args(argv)

    start = time.perf_counter()
    report = build_report(exhaustive_denominator=args.exhaustive_denominator)
    elapsed = time.perf_counter() - start
    payload = canonical_json(report)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    out_dir = Path(__file__).resolve().parent
    results_path = out_dir / "results.json"
    manifest_path = out_dir / "manifest.json"
    results_path.write_text(payload)

    manifest = {
        "lane": "6-causal-stochastic",
        "round": "5B",
        "command": (
            "python3 experiments/r5b_causal_stochastic/run_experiments.py "
            f"--exhaustive-denominator {args.exhaustive_denominator}"
        ),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "runtime_seconds": round(elapsed, 6),
        "seed": None,
        "randomness": "none; deterministic exact enumeration",
        "arithmetic": (
            "core: fractions.Fraction exact rationals; "
            "report floats: only fields ending in _rounded (math.log2 display)"
        ),
        "exhaustive_denominator": args.exhaustive_denominator,
        "results_sha256": digest,
        "files": [
            "experiments/r5b_causal_stochastic/__init__.py",
            "experiments/r5b_causal_stochastic/exact_rational.py",
            "experiments/r5b_causal_stochastic/markov.py",
            "experiments/r5b_causal_stochastic/hmm.py",
            "experiments/r5b_causal_stochastic/fixtures.py",
            "experiments/r5b_causal_stochastic/checker.py",
            "experiments/r5b_causal_stochastic/run_experiments.py",
            "experiments/r5b_causal_stochastic/claims.tsv",
            "experiments/r5b_causal_stochastic/notes.md",
            "tests/test_r5b_causal_stochastic.py",
        ],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {results_path} ({len(payload)} bytes)")
    print(f"sha256={digest}")
    print(f"runtime={elapsed:.3f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
