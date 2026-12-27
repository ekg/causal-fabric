"""Run the NSTC exact_lab experiment, write data/results.json, and verify it.

Usage:
    cd experiments/nstc_inaugural/exact_lab
    python3 run_all.py

The script is deterministic: json.dumps(..., sort_keys=True, indent=2) plus a
trailing newline.  It runs the independent verifier on the produced payload;
if verification fails the exit status is nonzero and ok=false is recorded.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

try:  # direct script execution
    import core
    import verifier
except ImportError:  # pragma: no cover - package execution fallback
    from . import core  # type: ignore
    from . import verifier  # type: ignore

LANE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
SOURCE_FILES = [
    "core.py",
    "verifier.py",
    "run_all.py",
    "README.md",
    "prior_art.md",
    "report.md",
    "tests/test_exact_lab.py",
]


def _sha256_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def canonical_json(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def main() -> int:
    results = core.build_results()
    # Set the candidate status flag true, then let the independent verifier
    # recompute all claims from raw definitions.  Never trust ok without replay.
    results["ok"] = True
    verification = verifier.verify_results(results)
    results["verifier"] = {
        "ok": verification["ok"],
        "stats": verification["stats"],
        "errors": verification["errors"][:50],
    }
    results["ok"] = bool(verification["ok"])

    blob = canonical_json(results).encode("utf-8")
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_bytes(blob)

    source_hashes: dict[str, str] = {}
    for name in SOURCE_FILES:
        path = LANE_DIR / name
        if path.exists():
            source_hashes[name] = _sha256_file(path)

    manifest = {
        "lane": "nstc_inaugural/exact_lab",
        "question": results["question"],
        "version": results["version"],
        "command": "python3 experiments/nstc_inaugural/exact_lab/run_all.py",
        "test_command": "python3 -m pytest -q experiments/nstc_inaugural/exact_lab/tests",
        "results_file": "data/results.json",
        "results_sha256": _sha256_bytes(blob),
        "results_bytes": len(blob),
        "verifier_command": "python3 experiments/nstc_inaugural/exact_lab/verifier.py data/results.json",
        "verifier_ok": results["ok"],
        "check_count": results["summary"]["check_count"],
        "parameters": results["parameters"],
        "source_sha256": source_hashes,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    out = {
        "ok": results["ok"],
        "results_path": str(RESULTS_PATH),
        "results_bytes": len(blob),
        "results_sha256": manifest["results_sha256"],
        "verifier_errors": verification["errors"][:10],
        "census_rows": results["summary"]["census_rows"],
        "witness_count": results["summary"]["witness_count"],
        "check_count": results["summary"]["check_count"],
    }
    print(json.dumps(out, sort_keys=True, indent=2))
    return 0 if results["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
