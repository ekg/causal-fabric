"""Deterministic runner for the Round-19 independent manuscript audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round19_manuscript_audit"
OWNER = "round19-manuscript-audit"
ROUND = 19
PREFIX = "R19MANA-"
COMMAND = "python3 -m experiments.round19_manuscript_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round19_manuscript_audit.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


def sha256_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines()
             if ln.strip()]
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


def write_results_and_manifest(results: dict) -> dict:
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
    test_path = ROOT / "tests" / "test_round19_manuscript_audit.py"
    if test_path.exists():
        source_sha["tests/test_round19_manuscript_audit.py"] = sha256_file(
            test_path)
    summary = results["summary"]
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
        "check_count": summary["check_count"],
        "claim_count": claim_count(),
        "evidence_type": (
            "independent read-only audit of manuscript_necessary_organization."
            "md against committed Round-19 lane JSON/TSV/text, exact "
            "int/Fraction/GF(2)/finite-partition spot checks, theorem/proof "
            "QED structure parser, manifest SHA-256 verification, verdict "
            "ledger and discrepancy register with remediation"
        ),
        "notes_file": "notes.md",
        "parameters": results["caps"],
        "notes": (
            "Round-19 independent manuscript/publication audit. 9/9 checks "
            "pass. 15 verdicts (6 confirmed, 8 qualified, 1 open), 15 "
            "discrepancies (1 high, 7 moderate, 7 low) with concrete "
            "coordinator remediations. Key findings: Theorem 7.2 lacks own "
            "proof/QED; non-existent audit lanes cited in §11.2; Zhang-Yeung "
            "DOI error; cybernetics 0/256 one-state controller count "
            "contradicts m1=4; AND class-count typo; resource 13-field "
            "mismatch; Theorem 7.1 missing rho_i>=1 hypothesis; bibliography "
            "ledger gaps. All numeric tables in sections 2-8 verified against "
            "committed lane results."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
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
        "failed_checks": results["summary"]["checks_failed"],
        "numeric_claims_total": results["summary"]["numeric_claims_total"],
        "numeric_claims_failed": results["summary"]["numeric_claims_failed"],
        "verdict_count": results["summary"]["verdict_count"],
        "discrepancy_count": results["summary"]["discrepancy_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
