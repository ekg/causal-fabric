"""Run all Round-8 X4 A/B/C model-bridge checks and write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect() -> dict:
    results = c.run_all_checks()
    results["status_labels"] = "proved, independently reproduced, numerically supported, conjectural, refuted"
    results["reproduction"] = {
        "run": "python3 -m experiments.round8_bridge.run_all",
        "tests": "python3 -m pytest -q tests/test_round8_bridge.py",
    }
    return results


def main() -> None:
    results = collect()
    out = ROOT / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    source_files = [
        "models.py",
        "core.py",
        "counterexamples.py",
        "checks.py",
        "run_all.py",
    ]
    manifest = {
        "command": "python3 -m experiments.round8_bridge.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": results["parameters"],
        "total_checks": results["total_checks"],
        "total_failures": results["total_failures"],
        "source_sha256": {
            name: _sha256(ROOT / name) for name in source_files
        },
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out} ({results['total_checks']} checks, {results['total_failures']} failures)")


if __name__ == "__main__":
    main()
