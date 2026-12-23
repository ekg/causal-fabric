"""Deterministic runner for Round-17 lane `higherdim`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_higherdim"
OWNER = "round17-higherdim"
ROUND = 17
PREFIX = "R17HDIM-"
COMMAND = "python3 -m experiments.round17_higherdim.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_higherdim.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> dict:
    body = core.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "status_labels": {
            "proved": "analytic proof in notes.md plus exact rational certificates in this lane where finite",
            "independently reproduced": "classical ingredients and Round-17 foundations F1-F6 re-used with citation",
            "numerically supported": "not used; all central arithmetic is exact",
            "conjectural": "not used for the all-dimensional theorem",
            "refuted": "tetrahedral obstruction to the direct segment-decomposition proof only (not to the theorem)",
        },
        "conventions": {
            "field": "real convex geometry in R^n, n>=2; exact rational certificates",
            "exact_arithmetic": "fractions.Fraction; no floating point, randomness, wall clock or sibling-lane import",
            "bounded_policy": "finite Gegenbauer/Fourier/measure checks support the analytic proof only",
        },
        **body,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    results_path = data_dir / "results.json"
    results_path.write_bytes(blob)
    results_sha = sha256_bytes(blob)

    source_sha = {}
    for name in ["__init__.py", "core.py", "run_all.py", "notes.md", "claims.tsv"]:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round17_higherdim.py"
    if test_path.exists():
        source_sha["tests/test_round17_higherdim.py"] = sha256_file(test_path)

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
        "notes": "All-dimensional Conjecture F under A1,A2,A5+planar triangle bound+HL/A6; exact Gegenbauer/Fourier and odd-measure certificates; tetrahedral obstruction scoped to direct proof route only.",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "checks": results["summary"]["check_count"],
        "failures": results["summary"]["check_failures"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
