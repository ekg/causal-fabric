"""Deterministic runner for the Round-17 Wave-9 lane `round17_tcsf`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_tcsf"
OWNER = "round17-tcsf"
ROUND = 17
PREFIX = "R17TCSF-"
COMMAND = "python3 -m experiments.round17_tcsf.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_tcsf.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": (
        "Python integers, fractions.Fraction internally for exact ranks and "
        "rescaling, GF(2) bitwise xor labels; no floats, no RNG, no clock, no "
        "sibling imports"
    ),
    "field": (
        "exact support/box/rank certificates over Q/GF(2); asymptotic limits "
        "via Kleinberg 2016, KSS 2016/2018 and standard Stirling/binomial "
        "asymptotics"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "support_certificate_n": [1, 2, 3],
        "bruteforce_box_tcs_m": [1, 2],
        "tcs_search_m_r": [[1, 2], [2, 2], [2, 3], [4, 2], [4, 6], [4, 7]],
        "tcs_search_node_cap": 1000000,
        "tcs_search_nodes_m4_r6": 247537,
        "tcs_search_nodes_m4_r7": 247537,
        "normalized_r6_solutions_checked": 10752,
        "explicit_boxes": 8,
        "flattening_ranks_n": [1, 2],
        "note": "bounded exact searches/certificates certify finite identities and bounds only",
    },
}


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
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        **body,
    }


def write_results_and_manifest(results: dict):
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
    test_path = ROOT / "tests" / "test_round17_tcsf.py"
    if test_path.exists():
        source_sha["tests/test_round17_tcsf.py"] = sha256_file(test_path)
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
        "check_failures": results["summary"]["check_failures"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact int/Fraction/GF(2) support, box, rank and rescaling "
            "certificates, bounded exhaustive TCS searches with declared node "
            "caps, exact rational endpoint comparisons, and cited primary "
            "theorems with exact arXiv versions, DOIs and theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Verified support {(A,B,A^B,A^B)} of T_trivial^{x n} and "
            "T_pauli^{x n} (size 16^n, fourth coordinate duplicates third; "
            "Pauli phase (-1)^{sum_j a1^(j) b2^(j)}). Free diagonals of the "
            "support are exactly tri-colored sum-free sets in F_2^{2n}; "
            "Kleinberg 2016 matching exponential bounds give exact asymptotic "
            "monomial subrank 2^{2 H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3} "
            "for both tensors in the displayed basis, and hence "
            "9/2^{4/3} <= Q~(T) <= 4 (improving sqrt(6) <= Q~ <= 4). Pauli "
            "signs rescale on selected diagonals but not globally. Exact Q~ "
            "inside [9/2^{4/3}, 4] remains open; lower endpoint exactness is "
            "for asymptotic monomial subrank only."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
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
        "checks_passed": results["summary"]["checks_passed"],
        "check_failures": results["summary"]["check_failures"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
