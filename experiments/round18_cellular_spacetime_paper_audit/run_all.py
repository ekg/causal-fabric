"""Deterministic runner for lane ``round18_cellular_spacetime_paper_audit``.

Usage (from repo root):
    python3 -m experiments.round18_cellular_spacetime_paper_audit.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources,
notes, claim ledger and test file.  No float, RNG, clock, third-party or
sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_cellular_spacetime_paper_audit"
OWNER = "round18-cellular-spacetime-paper-audit"
ROUND = 18
PREFIX = "R18CSPA-"
COMMAND = "python3 -m experiments.round18_cellular_spacetime_paper_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_cellular_spacetime_paper_audit.py"

SOURCE_NAMES = [
    "__init__.py", "core.py", "sections.py", "run_all.py",
    "notes.md", "claims.tsv",
]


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
        "claim_prefix": PREFIX,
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
    test_path = ROOT / "tests" / "test_round18_cellular_spacetime_paper_audit.py"
    if test_path.exists():
        source_sha["tests/test_round18_cellular_spacetime_paper_audit.py"] = sha256_file(test_path)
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
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "claim_count": claim_count(),
        "evidence_type": (
            "self-contained exact integer/GF(2)/Fraction recomputation of "
            "manuscript certificates (Rule-150 inverse support/radius, code "
            "duality, flat Gram, exact Hadamard algebra, Myhill-Nerode "
            "streaming states, suffix profiles, all-256 ECA, threshold/"
            "symmetric/class-A families, word metric, B_h family, unit census, "
            "box/axis communication, layout conflict, partitioned closure), "
            "read-only committed-artifact numeric cross-check, proof/QED "
            "structure scan, bibliography/provenance audit, verdict ledger and "
            "discrepancy register"
        ),
        "notes": (
            "Adversarial publication-readiness audit of manuscript_cellular_"
            "spacetime.md. Verdicts: 17 confirmed, 8 qualified, 1 refuted "
            "(Theorem 4.4 'In particular' specialisations) in the verdict "
            "ledger; discrepancy register D01-D11 (4 medium: D01/D02/D03/D07; "
            "5 low: D04/D05/D06/D08/D09; 2 informational: D10/D11). All central matched-spectrum separation "
            "theorems are confirmed; corrections are localised and listed with "
            "concrete remediation. Historical audit findings (identity tau=0, "
            "n=4 degeneracy, sparse-offset X_A failure, reversible-linear "
            "correction, rule-name correction 127=NAND/254=OR) are preserved."
        ),
        "notes_file": "notes.md",
        "parameters": {
            "exact_arithmetic": (
                "Python int, fractions.Fraction, GF(2) bit masks; no float, "
                "RNG, clock, third-party or sibling-lane import"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "caps": results["conventions"]["caps"],
            "read_only_paths": results["conventions"]["read_only_paths"],
            "audit_base_commit": results["conventions"]["audit_base_commit"],
            "target_manuscript_sha256": results["conventions"]["target_manuscript_sha256"],
            "verdict_counts": results["verdict_ledger"]["counts"],
            "discrepancy_severity_counts": results["discrepancy_register"]["severity_counts"],
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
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
        "claims": manifest["claim_count"],
        "checks": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "verdict_counts": results["verdict_ledger"]["counts"],
        "discrepancy_severity": results["discrepancy_register"]["severity_counts"],
    }, sort_keys=True))
    failed = results["summary"]["failed_checks"]
    if failed:
        print("FAILED:", failed)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
