"""Deterministic driver: write data/results.json and manifest.json.

Run from the repository root::

    python3 -m experiments.round13_intrinsic_id.run_all
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Dict

from . import experiments as E

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round13_intrinsic_id"
COMMAND = "python3 -m experiments.round13_intrinsic_id.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round13_intrinsic_id.py"

SOURCE_FILES = [
    f"experiments/{LANE}/__init__.py",
    f"experiments/{LANE}/core.py",
    f"experiments/{LANE}/segmentation.py",
    f"experiments/{LANE}/criteria.py",
    f"experiments/{LANE}/experiments.py",
    f"experiments/{LANE}/run_all.py",
    f"experiments/{LANE}/notes.md",
    f"experiments/{LANE}/claims.tsv",
    f"tests/test_{LANE}.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(results_sha: str) -> Dict:
    sources = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise SystemExit(f"missing owned source file: {rel}")
        sources[rel] = sha256_file(path)
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "notes_file": f"experiments/{LANE}/notes.md",
        "claims_file": f"experiments/{LANE}/claims.tsv",
        "source_sha256": sources,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    )
    return manifest


def main() -> None:
    t0 = time.time()
    print(f"[{LANE}] building results...", flush=True)
    results = E.build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    blob = json.dumps(results, indent=1, sort_keys=True) + "\n"
    results_path.write_text(blob)
    results_sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    manifest = write_manifest(results_sha)
    print(
        f"[{LANE}] wrote {results_path.relative_to(ROOT)} "
        f"({len(blob)} bytes, sha256={results_sha})",
        flush=True,
    )
    print(
        f"[{LANE}] checks: {results['check_summary']}",
        flush=True,
    )
    print(
        f"[{LANE}] manifest sources: {len(manifest['source_sha256'])}",
        flush=True,
    )
    print(f"[{LANE}] done in {time.time() - t0:.2f}s", flush=True)


if __name__ == "__main__":
    main()
