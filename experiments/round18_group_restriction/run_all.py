"""Deterministic runner for Round-18 lane ``round18_group_restriction``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_group_restriction"
OWNER = "round18-group-restriction"
ROUND = 18
PREFIX = "R18GR-"
COMMAND = "python3 -m experiments.round18_group_restriction.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_group_restriction.py"

SOURCE_NAMES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]

PARAMETERS = {
    "exact_arithmetic": (
        "Python int and fractions.Fraction; cyclotomic fields Q(zeta_n) for "
        "n in {1,3,4,6,8,12}; exact modular inclusion-exclusion modulo "
        "1000000009 with coefficient bound |coeff| <= d! < p/2 for d <= 12; "
        "no floating point, no RNG, no clock, no third-party numerical library "
        "and no sibling-lane import"
    ),
    "field": (
        "Q / Q(i) / Q(zeta_3) / Q(zeta_6) / Q(zeta_8) / Q(zeta_12) exact "
        "certificates; asymptotic statements over C via cited CVZ/Strassen theorems"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": sections.CAPS,
}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def claim_count():
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results():
    body = sections.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        "startup_web_search_ids": list(sections.STARTUP_WEB_SEARCH_IDS),
        "fetch_response_ids": list(sections.FETCH_RESPONSE_IDS),
        **body,
    }


def write_results_and_manifest(results):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round18_group_restriction.py"
    if test_path.exists():
        source_sha["tests/test_round18_group_restriction.py"] = sha256_file(test_path)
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
        "claim_count": claim_count(),
        "evidence_type": (
            "exact group/cocycle support and rank certificates; exact degree-d "
            "alternating contractions I_d via inclusion-exclusion; absolute GL^4 "
            "invariant R_d=det(X_{02|13})/I_d^d; exact rank-1 line-pencil GL^4 "
            "invariant (cycle-length histogram and projective pencil classes); "
            "all-n equal-copy cycle-length formula; cited primary theorems with "
            "exact versions/URLs/theorem labels"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "19-record exact catalogue (orders 4,6,8,9,12,16) including nonabelian "
            "twisted cocycles D4_nontriv and A4_nontriv.  New exact GL^4 invariants "
            "I_d, R_d and LP separate the three previously unseparated same-order "
            "pairs (D4_triv vs Q8_triv; Z2Z4_nontriv vs D4_nontriv; A4_nontriv vs "
            "Z2Z6_nontriv) at n=1 and, via the cycle-length formula, for all equal "
            "tensor powers; C4_triv vs F2_2_triv is separated by I_4 (0 vs 192) and "
            "LP.  R17REG-07 is a different (support d^3) four-leg tensor and does not "
            "imply D4/Q8 LU equivalence for T_{G,alpha}.  Standard asymptotic "
            "restriction remains open; no spectrum point, omega>2 or priority claim."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print("lane=%s checks=%d all_ok=%s results_sha256=%s bytes=%d" % (
        LANE,
        results["summary"]["check_count"],
        results["summary"]["all_checks_passed"],
        manifest["results_sha256"],
        manifest["results_bytes"],
    ))
    if not results["summary"]["all_checks_passed"]:
        print("FAILED:", results["summary"]["failed_checks"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
