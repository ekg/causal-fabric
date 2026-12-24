"""Deterministic runner for Round-18 lane ``round18_group_cocycle2``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_group_cocycle2"
OWNER = "round18-group-cocycle2"
ROUND = 18
PREFIX = "R18GC2-"
COMMAND = "python3 -m experiments.round18_group_cocycle2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_group_cocycle2.py"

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
        "n in {1,3,4,6,8,12} as polynomials modulo Phi_n; exact integer/rational/"
        "cyclotomic ranks via Q-realification and gcd-reduced elimination; exact "
        "GF(2) bitmask linear algebra; no floating point, no RNG, no clock, no "
        "third-party numerical library and no sibling-lane import"
    ),
    "field": (
        "Q / Q(i) / Q(zeta_3) / Q(zeta_6) / Q(zeta_8) / Q(zeta_12) exact certificates; "
        "asymptotic rank/subrank/spectral statements over C via cited Strassen/CVZ theorems"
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
    test_path = ROOT / "tests" / "test_round18_group_cocycle2.py"
    if test_path.exists():
        source_sha["tests/test_round18_group_cocycle2.py"] = sha256_file(test_path)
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
            "exact Q(zeta_n) group/cocycle tensor profiles, cut Gram rank/flatness "
            "certificates, exact partial-transpose ranks, twisted group algebra centre "
            "and explicit projective-representation Wedderburn certificates, exact "
            "twisted Frobenius determinant probe identities, GF(2) cocycle cohomology "
            "dimensions, Alder-Strassen rank windows, exact rational asymptotics and "
            "cited primary theorems with exact versions/URLs/theorem labels"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Extended exact catalogue of 14 group/cocycle records (orders 6,8,12,16) "
            "including nonabelian nontrivial Schur classes (D4, A4) and a complex order-4 "
            "cocycle on Z4^2.  All 4-party T_{G,alpha} and 3-party A_{G,alpha} are balanced, "
            "concise, connected with universal flat profiles [d,d,d^2,d,d^2,d,d] and [d,d,d].  "
            "New exact invariants: partial-transpose rank equals sum_i d_i^4 for the "
            "Wedderburn block degrees of C^alpha[G] (all finite groups/unit-modulus cocycles), "
            "and the twisted Frobenius determinant identity "
            "D_T(lambda)=eps*(prod_b alpha(b,b^{-1}))*prod_{rho} det(rho(z))^{deg rho}.  "
            "Exact GF(2) cohomology census, single-copy rank windows and conditional omega>2 "
            "asymptotic form ledger; omega>2 remains open and no unconditional asymptotic "
            "restriction-class separation is claimed."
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
