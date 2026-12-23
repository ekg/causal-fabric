"""Deterministic runner for Round-17 lane `realize`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_realize"
OWNER = "round17-realize"
ROUND = 17
PREFIX = "R17REAL-"
COMMAND = "python3 -m experiments.round17_realize.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_realize.py"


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
            "proved": "symbolic proof in notes.md plus exact rational finite certificates",
            "independently reproduced": "geoexist padding/transport/GP axioms re-used as cited data",
            "numerically supported": "not used",
            "conjectural": "omega>2 and R~(U3) value remain open; conditional statements labeled",
            "refuted": "earlier CW R~(U3)=4/R~(U_d)=d+1 claim refuted",
        },
        "conventions": {
            "field": "complex tensors; exact rational certificates",
            "exact_arithmetic": "fractions.Fraction; no floating point/RNG/wall clock/sibling imports",
            "scope": "finite-metric GP1-GP7 spectral-space class; optional GP8 only when perimeter identity holds",
        },
        **body,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in ["__init__.py", "core.py", "run_all.py", "notes.md", "claims.tsv"]:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round17_realize.py"
    if test_path.exists():
        source_sha["tests/test_round17_realize.py"] = sha256_file(test_path)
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
        "notes": "3-party spectral point -> GP1-GP7 finite-metric price realization; converse separation equivalence; conditional Delta4/M2 iff omega>2 and Y3/U3 if omega>2; corrected CW asymptotic-rank scope; GP8 perimeter caveat.",
    }
    (LANE_DIR / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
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
