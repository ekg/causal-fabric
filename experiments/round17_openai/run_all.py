"""Deterministic runner for Round-17 lane `openai`.

Usage (from repo root):
    python3 -m experiments.round17_openai.run_all

Writes:
    experiments/round17_openai/data/results.json
    experiments/round17_openai/manifest.json

No network, wall clock, randomness or floating-point arithmetic.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = core.LANE
OWNER = core.OWNER
ROUND = core.ROUND
PREFIX = core.PREFIX
COMMAND = core.COMMAND
TEST_COMMAND = core.TEST_COMMAND


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> dict:
    body = core.build_all()
    return {
        **body,
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    results_path = data_dir / "results.json"
    results_path.write_bytes(blob)
    results_sha = sha256_bytes(blob)

    source_files = [
        "__init__.py",
        "core.py",
        "run_all.py",
        "notes.md",
        "claims.tsv",
    ]
    source_sha = {}
    for name in source_files:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round17_openai.py"
    if test_path.exists():
        source_sha["tests/test_round17_openai.py"] = sha256_file(test_path)

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "parameters": results["parameters"],
        "notes": (
            "Round-17 lane openai: direct primary-source audit of original "
            "OpenAI tensor-geometry proofs (Euclidean revised Dec 10, MM 9/4, "
            "Arithmetic Tensor Geometry, Adelic/Simultaneous Adelic, Lean docs). "
            "Exact URLs/bytes/SHA-256, theorem map and proof-gap audit; exact "
            "algebraic certificates for D_d/U_d spectra, GL equivalence, border "
            "degeneration, ordinary-sum threshold d>=25, flat-law supporting "
            "identities, ATG displayed bound and adelic scalar product-formula "
            "bookkeeping. Honest conditional/underdetermined verdicts preserved."
        ),
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(
        json.dumps(
            {
                "lane": manifest["lane"],
                "results_bytes": manifest["results_bytes"],
                "results_sha256": manifest["results_sha256"],
                "source_files": len(manifest["source_sha256"]),
                "theorem_entries": results["theorem_map_checks"]["entry_count"],
                "verdicts": len(results["verdict_ledger"]),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
