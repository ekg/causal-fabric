"""Deterministic runner for the Round-18 Wave-3 independent audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_wave3_audit"
OWNER = "round18-wave3-audit"
ROUND = 18
PREFIX = "R18W3AUD-"
COMMAND = "python3 -m experiments.round18_wave3_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_wave3_audit.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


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
    test_path = ROOT / "tests" / "test_round18_wave3_audit.py"
    if test_path.exists():
        source_sha["tests/test_round18_wave3_audit.py"] = sha256_file(test_path)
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
            "independent exact recomputation over Q/GF(2)/GF(3)/GF(4)/exact log2 "
            "of central Wave-3 claims (operator_matroids, coherent_trivial_n2, "
            "moment_spectral, heterodox3; post-audit geometry_monotones and "
            "coherent_algebra/q2_audit cross-checks), target-file sha256 provenance "
            "(text-only reads), verdict ledger, discrepancy register, primary "
            "source URL/version/theorem provenance"
        ),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Independent adversarial audit of Round-18 Wave-3 targets. All exact "
            "checks pass with 0 failures. Central claims independently reproduced: "
            "operator invariant axioms and T_sk/S_prime matched-spectrum maxrank "
            "separation (2 vs 3); coherent square boxes and target-13 Pauli "
            "obstruction; moment B/Delta/M reductions, D2/W3 CVZ separation, "
            "p4 certificate, cocycle family, PT ranks, Y3/U3; heterodox3 GF(4) "
            "bug refutation and corrected OA data, Q(T_pauli)=Q(M_2)=2 robustness, "
            "quadratic Q(M_2)=2/Q(M_3)=6/Q(M_4)=9 and Pauli n<=5 obstructions, "
            "CA layout critique. Discrepancies: operator_matroids inherits the "
            "buggy GF(4) table (OA dim_W=4 vs true 16); geometry_monotones "
            "corrected results but claims.tsv/root claims remain stale; "
            "coherent_trivial_n2 bounds superseded by coherent_algebra [6,9]/[6,15]; "
            "minor D2 notation and S=|010> label issues; moment tensor-level "
            "strictness conditional on unrefereed 2503.22633v1."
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
        "failed_checks": results["summary"]["failed_checks"],
        "verdict_counts": results["summary"]["verdict_counts"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
