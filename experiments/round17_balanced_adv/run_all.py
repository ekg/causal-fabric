"""Deterministic runner for Round-17 Wave-3 lane `round17_balanced_adv`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_balanced_adv"
OWNER = "round17-balanced-adv"
ROUND = 17
PREFIX = "R17BALADV-"
COMMAND = "python3 -m experiments.round17_balanced_adv.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_balanced_adv.py"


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
            "proved": "symbolic proof plus exact Fraction/Quad certificates in core/notes",
            "independently reproduced": "prior Round-17 lane data / published theorems re-verified exactly where feasible",
            "numerically supported": "not used",
            "conjectural": "open problems and coordinate-wise open reductions only",
            "refuted": "no counterexample to the lane's own claims",
        },
        "conventions": {
            "field": "complex tensors; exact rational/Q(sqrt2,sqrt3) certificates",
            "exact_arithmetic": "int / fractions.Fraction / Q(sqrt2,sqrt3); no floats, no randomness, no clock, no sibling imports",
            "scope": "balanced/intrinsic geometric-price separation: obstruction theorems, exact reductions to omega>2 and R~(U_3)>3, exact certificates",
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
    test_path = ROOT / "tests" / "test_round17_balanced_adv.py"
    if test_path.exists():
        source_sha["tests/test_round17_balanced_adv.py"] = sha256_file(test_path)
    claim_count = None
    claims_path = LANE_DIR / "claims.tsv"
    if claims_path.exists():
        claim_count = max(0, len(claims_path.read_text().splitlines()) - 1)
    manifest = {
        "lane": LANE,
        "claim_count": claim_count,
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
            "Round-17 Wave-3 lane balanced_adv (repaired after R17W3AUD audit): scoped flat quantum evaluation "
            "(lower E_theta all theta; upper E^theta laminar/noncrossing and maximal-rank all theta; "
            "crossing upper non-laminar refuted by exact U_2^4 witness), blindness of constructive class K "
            "(lower quantum/cut-rank/gauge/grouping/singleton support/laminar points), exact reductions "
            "(Delta_4,M_2) iff omega>2 and (Y_3,U_3) iff R~(U_3)>3, lifted connected all-n "
            "family (T1_m,T2_m) ratio identity with omega=2 blindness, GL/balance/filtering "
            "lemma and sharp flatness boundary, orbit-regularised determination, exact "
            "certificates and bounded 4-qubit diagonal-family scan (negative). No "
            "unconditional balanced separation claimed."
        ),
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
