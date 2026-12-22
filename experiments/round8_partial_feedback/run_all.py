"""Deterministic driver for Round 8 lane C1.

Run from repository root:

    python3 -m experiments.round8_partial_feedback.run_all
    python3 -m pytest -q tests/test_round8_partial_feedback.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .checker import build_results

LANE_DIR = Path(__file__).resolve().parent
SOURCE_FILES = (
    "__init__.py",
    "core.py",
    "witnesses.py",
    "checker.py",
    "run_all.py",
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_manifest(results_bytes: bytes) -> dict:
    return {
        "lane": "round8-c1-partial-feedback-theory",
        "results_file": "results.json",
        "results_bytes": len(results_bytes),
        "results_sha256": _sha256(results_bytes),
        "source_sha256": {
            name: _sha256((LANE_DIR / name).read_bytes()) for name in SOURCE_FILES
        },
    }


def main() -> None:
    results = build_results()
    if not results["all_checks_passed"]:
        failed = [k for k, v in results["checks"].items() if not v]
        raise SystemExit(f"checks failed: {failed}")
    results_bytes = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode()
    (LANE_DIR / "results.json").write_bytes(results_bytes)
    manifest = build_manifest(results_bytes)
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(
        "round8_partial_feedback: all checks passed; "
        f"results.json {len(results_bytes)} bytes sha256={manifest['results_sha256']}"
    )


if __name__ == "__main__":
    main()
