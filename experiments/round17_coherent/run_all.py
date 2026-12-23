"""Deterministic runner for the Round-17 Wave-9 lane `round17_coherent`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_coherent"
OWNER = "round17-coherent"
ROUND = 17
PREFIX = "R17COHER-"
COMMAND = "python3 -m experiments.round17_coherent.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_coherent.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": "Python int and fractions.Fraction; integer Hadamard/Fourier matrices; no floats, no RNG, no clock, no sibling imports",
    "field": "Q for all finite certificates; asymptotic statements over C via cited CVZ/STR/VZ/Kleinberg theorems",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "n1_box_enumeration_cap": 5000,
        "tcs_dfs_node_cap": 60000,
        "matrix_dim_max": 16,
        "note": "bounded exact enumerations certify finite facts only",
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
    test_path = ROOT / "tests" / "test_round17_coherent.py"
    if test_path.exists():
        source_sha["tests/test_round17_coherent.py"] = sha256_file(test_path)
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
            "exact int/Fraction tensor profiles, explicit coordinate-box and "
            "tri-colored-sum-free certificates, exact entropy cube brackets, "
            "exact integer Fourier and partial-transpose ranks, explicit rational "
            "coherent basis-change counterexample, and cited primary theorems with "
            "exact versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Coherent local changes cannot change Q~ but can change monomial box "
            "maxima (explicit rational counterexample Q_M=1 < Q=2).  Exact "
            "bijection Q_M(T(G_m))=s(F_2^m) with tri-colored sum-free families plus "
            "Kleinberg/Kleinberg-Sawin-Speyer gives monomial asymptotic subrank "
            "2^{2H_2(1/3)} for T_trivial and T_pauli, hence Q~ in "
            "[2^{2H_2(1/3)},4], sharpening the Wave-8 [sqrt(6),4] lower endpoint.  "
            "Single-copy Q(OA)=3 and Q(T(G_1))=1 are exact with no coherent gap; "
            "Q(T_trivial),Q(T_pauli) in {2,3} remains open; no Q~ separation is proved."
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
