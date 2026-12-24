"""Deterministic runner for Round-18 lane `round18_coherent_construction`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_coherent_construction"
OWNER = "round18-coherent-construction"
ROUND = 18
PREFIX = "R18CCOH-"
COMMAND = "python3 -m experiments.round18_coherent_construction.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_coherent_construction.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]

PARAMETERS = {
    "exact_arithmetic": (
        "Python int and fractions.Fraction only; no floats, RNG, clock or "
        "sibling imports in lane evidence"
    ),
    "field": (
        "Q for all finite certificates; asymptotic statements over C via cited "
        "CVZ/Kleinberg theorems"
    ),
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": {
        "box_exhaustive_dim_max": 4,
        "full_restriction_dim_max": 8,
        "full_restriction_r_max": 4,
        "tightness_m_max": 2,
        "tensor_support_n_max": 3,
        "threshold_table_n_max": 8,
        "note": "bounded exact computations certify finite facts only",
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
    test_path = ROOT / "tests" / "test_round18_coherent_construction.py"
    if test_path.exists():
        source_sha["tests/test_round18_coherent_construction.py"] = sha256_file(test_path)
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
            "exact int/Fraction tensor support/coefficient certificates, "
            "coordinate box and full rational restriction certificates, "
            "Theorem-1 reduction matrices, exact linear-algebra nullspace checks, "
            "exact integer threshold inequalities, and cited primary theorems with "
            "exact versions/URLs/response ids"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Post-audit status: the CONVERSE of the duplicate-output reduction is proved "
            "and exact lower-bound boxes/power certificates are verified; the forward "
            "reduction lemma and proposed Theorem 2 Q(T_omega)<=N/2 are OPEN (forward "
            "lemma refuted by round18_coherent_audit), and all Theorem-2 dependent bounds "
            "are NOT promoted. Unconditional values: Q(T_trivial)=2 (imported R17K4-08), "
            "Q(T_pauli)=2 (proved by round18_q2 lanes/audit), Q(T_trivial^{x2}) in [6,16], "
            "Q(T_pauli^{x2}) in [6,12], lower <4>_4<=T(G_3), <16>_4<=T_trivial^{x3}, "
            "<12>_4<=T_pauli^{x3}. No coherent advantage over 9/2^{4/3} is proved or "
            "refuted; Q~ remains in [9/2^{4/3},4] with open ledger."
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
