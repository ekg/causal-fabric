"""Run the B4 adversarial audit and record deterministic results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import audit_checks


LANE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
COMMAND = "python3 -m experiments.round8_rule110_adv.run_all"


def collect():
    return audit_checks.collect()


def main() -> None:
    results = collect()
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(payload)
    manifest = {
        "command": COMMAND,
        "results_file": "results.json",
        "results_sha256": hashlib.sha256(RESULTS_PATH.read_bytes()).hexdigest(),
        "results_bytes": RESULTS_PATH.stat().st_size,
        "total_checks": results["checks"]["total"],
        "total_failures": results["checks"]["failures"],
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        f"lane B4: {results['checks']['total']} checks, "
        f"{results['checks']['failures']} failures"
    )


if __name__ == "__main__":
    main()
