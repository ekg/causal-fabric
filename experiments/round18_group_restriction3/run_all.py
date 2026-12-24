"""Deterministic runner for Round-18 lane ``round18_group_restriction3``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_group_restriction3"
OWNER = "round18-group-restriction3"
ROUND = 18
PREFIX = "R18GR3-"
COMMAND = "python3 -m experiments.round18_group_restriction3.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_group_restriction3.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": (
        "Python int and fractions.Fraction; universal root modulus MU=24; exact modular "
        "arithmetic modulo the fixed prime MOD = 1 mod 24 with 2*16! < MOD (primality "
        "certified by deterministic Miller-Rabin for n < 3.317e24 plus trial division); "
        "inclusion-exclusion over at most 2^16 subsets; no floating point, no RNG, no clock, "
        "no third-party numerical library and no sibling-lane import"
    ),
    "field": "Q / Q(i) / Q(zeta_3) / Q(zeta_6) / Q(zeta_8) / Q(zeta_12) exact certificates; asymptotic statements over C via cited CVZ theorems",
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
    test_path = ROOT / "tests" / "test_round18_group_restriction3.py"
    if test_path.exists():
        source_sha["tests/test_round18_group_restriction3.py"] = sha256_file(test_path)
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
            "27-record exact group/cocycle catalogue (orders 4,6,8,9,12,16) with verified "
            "cocycle axioms and explicit projective irreducibles; exact degree-d alternating "
            "contractions I_d via inclusion-exclusion at a certified large prime (extends cap "
            "to d<=16); exact R_d; exact LP cycle-length histogram and cycle products; "
            "slice-space rank spectrum and minrank theorem; alternating m-form contraction "
            "family A_m with exact cut ranks; all-n equal-copy separation ledger; PT-filter "
            "certificate"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Extends the matched-profile group/cocycle restriction program to a 27-record "
            "catalogue. Reproduces all 14 sibling published I_d values exactly and adds new "
            "exact I_16/R_16 values by certifying a prime > 2*16!. Proves LP is cocycle-blind "
            "(histogram = element-order distribution) and that its weighted refinement is "
            "trivial; proves the slice-space rank spectrum/minrank theorem; introduces the "
            "alternating m-form contraction family A_m. All 67 same-order pairs of the "
            "catalogue are separated; all-n equal-copy separation holds for all 67. Standard "
            "asymptotic restriction and exact Q~ remain open; no novelty/priority claim."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    s = results["summary"]
    print("lane=%s records=%d checks=%d pairs=%d separated=%d all_n=%d failures=%d" % (
        LANE, s["records"], s["check_count"], s["pairs"], s["pairs_separated"],
        s["pairs_all_n_separated"], len(s["failures"])))
    if s["failures"]:
        print("FAILURES:", s["failures"])
    print("results_sha256=%s" % manifest["results_sha256"])
    return 0 if not s["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
