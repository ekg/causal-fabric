"""Deterministic runner for the Round-17 Wave-8 lane `round17_oa_subrank`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_oa_subrank"
OWNER = "round17-oa-subrank"
ROUND = 17
PREFIX = "R17OASUB-"
COMMAND = "python3 -m experiments.round17_oa_subrank.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_oa_subrank.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "int, fractions.Fraction, GF(2) ranks and GF(4) support arithmetic; no floats, no RNG, no clock, no sibling imports",
    "field": "Q/GF(4)/GF(2) exact support and linear-algebra certificates; spectral statements over C via cited CVZ/VZ26 theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "catalog_tensors_4party": 4,
        "tensor_squares": 4,
        "box_certificates": 8,
        "box_search_nodes_twisted_N16": 1000000,
        "box_search_nodes_oa16": 1000000,
        "box_search_instances": 9,
        "hypergraph_vertices": 4,
        "hypergraph_profiles": 46,
        "tightness_systems": 4,
        "balanced_checks": 4,
        "party_variable_instances": 4,
        "graph_family_m": [1, 2, 3],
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
    test_path = ROOT / "tests" / "test_round17_oa_subrank.py"
    if test_path.exists():
        source_sha["tests/test_round17_oa_subrank.py"] = sha256_file(test_path)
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
            "exact int/Fraction/GF(2)/GF(4) tensor profiles, explicit monomial box "
            "certificates, bounded exhaustive box searches, Fourier/party-permutation "
            "identities, hypergraph profile classification, party-variable GF(2) "
            "rank certificates, and cited primary theorems with exact versions/URLs/"
            "theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Exact box r=6 in T_trivial^{x2} and T_pauli^{x2} sharpens the twisted "
            "pair to Q~ in [sqrt(6),4] (from [sqrt(5),4]); exhaustive bounded box "
            "searches prove max monomial box 6 for twisted squares and 9 (no r=10) for "
            "OA_plus^{x2}; T_trivial=4-qubit path P4 squared; T1_m=T_2(G_m) graph "
            "tensor of triangle+m pendants with maxcut m+2, mincut 1, Q~=2 and "
            "R~ in [4*2^m, 2^(omega+m)] (exact if omega=2); no unconditional endpoint "
            "difference or separator; all declared intervals preserved."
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
        "all_checks_passed": results["summary"]["all_checks_passed"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
