"""Deterministic runner for the Round-17 Wave-9 lane `round17_pauli`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_pauli"
OWNER = "round17-pauli"
ROUND = 17
PREFIX = "R17PAULI-"
COMMAND = "python3 -m experiments.round17_pauli.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_pauli.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "Python int, fractions.Fraction, GF(2) bit-mask ranks, unnormalised integer Hadamard matrices; no floats, no RNG, no clock, no sibling imports",
    "field": "Q and GF(2) exact certificates; asymptotic subrank/slice/spectral statements over C via cited CVZ/VZ26/Kleinberg theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "n1_coordinate_boxes_enumerated": 65536,
        "n2_box_search_node_cap": 2000000,
        "n2_box_search_nodes_used_r6": 15470,
        "n2_box_search_nodes_used_r7": 15470,
        "cocycle_bit_assignments_enumerated": 512,
        "n2_cocycle_triples_checked": 4096,
        "rectangles_checked": 9,
        "support_preserving_local_permutations": 96,
        "note": "bounded exact searches/certificates certify finite facts only; no finite cap promoted to an asymptotic theorem",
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
    test_path = ROOT / "tests" / "test_round17_pauli.py"
    if test_path.exists():
        source_sha["tests/test_round17_pauli.py"] = sha256_file(test_path)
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
            "exact int/Fraction/GF(2) tensor powers and sign tables, exact sign-gauge "
            "ranks and rectangle holonomy tables, exhaustive n=1 coordinate boxes and "
            "symmetry-exhaustive capped n=2 tri-colored DFS, exact cube/rational "
            "asymptotic-constant certificate, exact partial-transpose/Gram/charpoly "
            "and twisted-group-algebra certificates, integer Hadamard/Fourier "
            "identities, local-monomial enumeration, and cited primary theorems "
            "with exact versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "The Pauli twist (-1)^{a1 b2} is invisible to monomial/diagonal/tri-colored "
            "box restrictions: on any matching local diagonal signs on party 0 remove it, "
            "so both tensors have identical maximum box diagonal size tau(2n) and exact "
            "asymptotic monomial subrank 2^{2H_2(1/3)} = 9/2^{4/3} = 3.571652... "
            "(Kleinberg upper 6*C(m,floor(m/3)) and lower C(m,floor(m/3))*2^{-sqrt(16m/3)} "
            "at m=2n), giving Q~(T_trivial), Q~(T_pauli) in [2^{2H_2(1/3)},4]. "
            "The twist is visible to coherent invariants: PT rank of rho_{01} is 4 vs 16 "
            "(charpoly lambda^12(lambda-4)^4 vs distinct), twisted algebras C^4 vs M_2(C), "
            "Fourier support 16 vs 64; both tensors are balanced, identical on all 14 cuts, "
            "rank/border 16, LU/GL-distinct and restriction-incomparable. All known class-K "
            "spectral values coincide at 4 and intervals coincide, so no spectral/price "
            "separator; exact Q~ open. Naming caveat preserved: the round17_isospectral "
            "'alternating M_2(C)' label is refuted; T_alternating is LU-equivalent to T_trivial."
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
