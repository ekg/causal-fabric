"""Deterministic runner for the Round-18 adversarial lane ``round18_q2_adv``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_q2_adv"
OWNER = "round18-q2-adv"
ROUND = 18
PREFIX = "R18Q2A-"
COMMAND = "python3 -m experiments.round18_q2_adv.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_q2_adv.py"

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
        "int, fractions.Fraction, Q(i) as pairs of Fractions; no floats, "
        "no RNG, no clock, no sibling imports"
    ),
    "field": (
        "C (char 0) for subrank; exact certificates over Q and Q(i); "
        "no characteristic-2 claim"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "pauli_products_checked": 16,
        "tensor_basis_tuples_checked": 256,
        "reduced_contraction_entries": 81,
        "slice_rank_grid_points": 81,
        "slice_space_dimension": 4,
        "rank1_pairs_checked": 6,
        "support_partition_ordered_triples": 60,
        "coset_configurations": 72,
        "all_invertible_cosets": 144,
        "coset_rule_evaluations": 72,
        "note": (
            "All bounded counts are exact finite identities/case splits; no "
            "finite computation is promoted to an asymptotic theorem."
        ),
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
    test_path = ROOT / "tests" / "test_round18_q2_adv.py"
    if test_path.exists():
        source_sha["tests/test_round18_q2_adv.py"] = sha256_file(test_path)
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
            "exact Q(i)/Fraction tensor identities, slice-space determinant and "
            "conjugacy certificates, exact <2>_4 box contraction, complete "
            "72-case coset enumeration, verdict/discrepancy registers, and "
            "primary-source versions with quote SHA-256"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Independent adversarial audit of the proposed Q(T_pauli)=2 proof: "
            "slice space re-derived (W conjugate to M_2(C)(x)I_2, det=+-Delta^2, "
            "ranks {0,2,4}, no rank-1/rank-3); <2>_4 <= T_pauli certified; "
            "<3>_4 <= T_pauli proved impossible over C via dim B=4 and dim B=3 "
            "case analysis, with the remaining rank(R)=1 subcase closed by an "
            "exact 72-configuration all-invertible coset obstruction; the naive "
            "'all basis elements singular' inference is refuted with an exact "
            "counterexample; sibling q2_proof was uncommitted at audit time."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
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
