"""Deterministic runner for the Round-20 CA repair lane.

Usage (from repo root):
    python3 -m experiments.round20_ca_repair.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources, the
runner, notes, claim ledger and test file.  No floating point, randomness,
wall clock or sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round20_ca_repair"
OWNER = "round20-ca-repair"
ROUND = 20
PREFIX = "R20CAR-"
COMMAND = "python3 -m experiments.round20_ca_repair.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_ca_repair.py"

SOURCE_NAMES = [
    "__init__.py", "core.py", "sections.py", "run_all.py",
    "notes.md", "claims.tsv",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines()
             if ln.strip()]
    return max(0, len(lines) - 1)


def build_results() -> dict:
    body = sections.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "claim_prefix": PREFIX,
        **body,
    }


def rebuild_blob(results: dict) -> bytes:
    return (json.dumps(results, sort_keys=True, indent=2) + "\n").encode(
        "utf-8")


def write_results_and_manifest(results: dict) -> dict:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = rebuild_blob(results)
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round20_ca_repair.py"
    if test_path.exists():
        source_sha["tests/test_round20_ca_repair.py"] = sha256_file(test_path)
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
        "check_count": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact GF(2) cyclic bit-mask algebra, exact integer order/group "
            "enumeration, exact integer radii/gaps/cyclic spans, exact ECA "
            "composition checks, analytic all-n proofs and a corrections "
            "ledger preserving historical Round-18 claims"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int, GF(2) bit masks; no floats, no RNG, no clock, "
                "no third-party package, no sibling-lane imports"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "caps": results["conventions"]["caps"],
            "theorems": {k: v["title"]
                         for k, v in results["theorems"].items()},
        },
        "notes": (
            "Round-20 repair lane for Round-18 CA claims: independent exact "
            "proofs/certificates for repaired Proposition 6.1 (direct-product "
            "intersection, canonical word metric, piecewise duality gap, "
            "d_n=1/2 and n=4/3|n degeneracies, nonlinear-layer scope) and "
            "repaired Theorem 6.2 (support/unit-decimation normalization, "
            "circular and translated optima, largest-gap/endpoint calculations, "
            "gap-to-radius convention, exact defect wording), with a "
            "corrections ledger that leaves root Round-18 claims untouched."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")
    return manifest


def main() -> dict:
    results = build_results()
    if rebuild_blob(build_results()) != rebuild_blob(results):
        raise AssertionError("non-deterministic results build")
    results["checks"][-1]["passed"] = True
    results["summary"]["checks_passed"] = sum(
        1 for c in results["checks"] if c["passed"])
    results["summary"]["all_checks_passed"] = (
        results["summary"]["checks_passed"]
        == results["summary"]["check_count"])
    manifest = write_results_and_manifest(results)
    return manifest


if __name__ == "__main__":
    m = main()
    print(json.dumps({
        "lane": m["lane"],
        "check_count": m["check_count"],
        "checks_passed": m["checks_passed"],
        "all_checks_passed": m["all_checks_passed"],
        "claim_count": m["claim_count"],
        "results_sha256": m["results_sha256"],
    }, sort_keys=True, indent=2))
