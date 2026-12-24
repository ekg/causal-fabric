"""Deterministic runner for the Round-20 lane ``round20_ca_nonlinear``.

Usage (from repo root):
    python3 -m experiments.round20_ca_nonlinear.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources, the
runner, notes, claim ledger and test file.  No floating point, randomness,
wall clock, third-party package or sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round20_ca_nonlinear"
OWNER = "round20-ca-nonlinear"
ROUND = 20
PREFIX = "R20CAN-"
COMMAND = "python3 -m experiments.round20_ca_nonlinear.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_ca_nonlinear.py"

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
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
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
    return (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")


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
    test_path = ROOT / "tests" / "test_round20_ca_nonlinear.py"
    if test_path.exists():
        source_sha["tests/test_round20_ca_nonlinear.py"] = sha256_file(test_path)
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
            "exact GF(2) cyclic bit-mask algebra, exact finite-map and "
            "Myhill-Nerode enumeration, exhaustive meet-in-the-middle over "
            "bijective ECA radius-one layers, exact integer/rational graph-code "
            "ranks and Gram spots, state-space DP/BFS for charged-layout "
            "presentations, exact 2-torus masks, analytic all-n proofs and "
            "declared open limits"
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int, GF(2) bit masks, finite maps, fractions.Fraction "
                "serialized as [num, den]; no floats, no RNG, no clock, no "
                "third-party package, no sibling-lane imports"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "caps": results["conventions"]["caps"],
            "theorems": {k: v["title"] for k, v in results["theorems"].items()},
        },
        "notes": (
            "Round-20 CA nonlinear/layout lane beyond the linear radius-one "
            "word metric: exact Rule-150 inverse/duality/order rows, "
            "reversible-layer lemma, bounded nonlinear radius-one depth of Q_n "
            "(n=4,5,7,8,10 exact; n=11 in [9,30]), open sup ord(P_m)/m "
            "reduction, ten-cell enumeration and four-site shift/inverse "
            "depths, charged-layout L1/L2 witnesses, streaming memory and "
            "2-torus product certificates.  All finite caps are declared and "
            "all unbounded statements remain open."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> dict:
    results = build_results()
    if rebuild_blob(build_results()) != rebuild_blob(results):
        raise AssertionError("non-deterministic results build")
    manifest = write_results_and_manifest(results)
    return manifest


if __name__ == "__main__":
    m = main()
    print(json.dumps(
        {
            "lane": m["lane"],
            "check_count": m["check_count"],
            "checks_passed": m["checks_passed"],
            "all_checks_passed": m["all_checks_passed"],
            "claim_count": m["claim_count"],
            "results_sha256": m["results_sha256"],
        },
        sort_keys=True,
        indent=2,
    ))
