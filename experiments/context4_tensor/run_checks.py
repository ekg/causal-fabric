"""Deterministic certificate runner for Round-4 lane 5.

Usage:
    python3 -m experiments.context4_tensor.run_checks

Writes ``experiments/context4_tensor/data/results.json`` with exact certificate
data, code hashes, and validation cross-checks.  All ranks are exact GF(2) or
exact rational (``fractions.Fraction``); no floating point or SVD is used.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from . import witnesses

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> dict:
    t0 = time.time()
    cert = witnesses.full_certificate()
    metadata = {
        "schema": "context4-tensor-lane5-v1",
        "created_by": "experiments.context4_tensor.run_checks",
        "arithmetic": "exact GF(2) row rank and exact Q Fractions; no numerical SVD",
        "code_sha256": {
            name: _sha256_file(HERE / name)
            for name in [
                "__init__.py",
                "core.py",
                "witnesses.py",
                "run_checks.py",
            ]
        },
    }
    out = {
        "metadata": metadata,
        "certificates": cert,
    }
    out["metadata"]["runtime_seconds"] = round(time.time() - t0, 3)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / "results.json"
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out


if __name__ == "__main__":
    result = main()
    summary = result["certificates"]["summary"]
    print(
        json.dumps(
            {
                "path": "experiments/context4_tensor/data/results.json",
                "unrestricted_exhaustive_ok": summary["unrestricted_exhaustive_ok"],
                "block_exhaustive_ok": summary["block_exhaustive_ok"],
                "projection_exhaustive_ok": summary["projection_exhaustive_ok"],
                "all_strict_gaps_verified": summary["all_strict_gaps_verified"],
                "runtime_seconds": result["metadata"]["runtime_seconds"],
            },
            indent=1,
        )
    )
