"""Deterministic driver for Round 6 lane 9.

Reproduce from repository root:

    python3 experiments/round6_causal_generator/run_experiments.py

Writes `results.json` (exact rationals encoded as strings) and `manifest.json`
(command, Python version, runtime, SHA-256 of results).  No randomness, no
external data, no floating point in computed decisions.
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

from experiments.round6_causal_generator.checker import build_report, json_safe


def canonical_json(obj) -> str:
    return json.dumps(json_safe(obj), indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run Round 6 lane 9 causal-vs-generator exact experiments"
    )
    parser.add_argument("--max-q", type=int, default=12)
    parser.add_argument("--belief-q-max", type=int, default=8)
    parser.add_argument("--equality-q", type=int, nargs="+", default=[3, 4, 5])
    parser.add_argument("--finite-prefix-length", type=int, default=3)
    args = parser.parse_args(argv)

    start = time.perf_counter()
    report = build_report(
        max_q=args.max_q,
        belief_q_max=args.belief_q_max,
        equality_q=tuple(args.equality_q),
        finite_prefix_length=args.finite_prefix_length,
    )
    elapsed = time.perf_counter() - start
    payload = canonical_json(report)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    out_dir = Path(__file__).resolve().parent
    results_path = out_dir / "results.json"
    manifest_path = out_dir / "manifest.json"
    results_path.write_text(payload)

    manifest = {
        "lane": "9-causal-generator",
        "round": 6,
        "command": (
            "python3 experiments/round6_causal_generator/run_experiments.py "
            f"--max-q {args.max_q} --belief-q-max {args.belief_q_max} "
            f"--equality-q {' '.join(str(q) for q in args.equality_q)} "
            f"--finite-prefix-length {args.finite_prefix_length}"
        ),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "runtime_seconds": round(elapsed, 6),
        "seed": None,
        "randomness": "none; deterministic exact construction and verification",
        "arithmetic": (
            "core: fractions.Fraction exact rationals; report floats: only "
            "fields ending in _rounded (math.log2 display)"
        ),
        "max_q": args.max_q,
        "belief_q_max": args.belief_q_max,
        "equality_q": list(args.equality_q),
        "finite_prefix_length": args.finite_prefix_length,
        "results_sha256": digest,
        "files": [
            "experiments/round6_causal_generator/__init__.py",
            "experiments/round6_causal_generator/exact.py",
            "experiments/round6_causal_generator/hmm.py",
            "experiments/round6_causal_generator/families.py",
            "experiments/round6_causal_generator/analysis.py",
            "experiments/round6_causal_generator/checker.py",
            "experiments/round6_causal_generator/run_experiments.py",
            "experiments/round6_causal_generator/claims.tsv",
            "experiments/round6_causal_generator/notes.md",
            "tests/test_round6_causal_generator.py",
        ],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {results_path} ({len(payload)} bytes)")
    print(f"sha256={digest}")
    print(f"runtime={elapsed:.3f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
