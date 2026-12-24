"""Deterministic runner for the Round-19 R19CAUD independent core audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
RESULTS_REL = "data/results.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_results():
    core_checks = core.run_all_checks()
    static_checks = sections.all_static_checks()
    checks = core_checks + static_checks
    verdicts = sections.verdict_ledger()
    discrepancies = sections.discrepancy_register()
    historical = sections.historical_findings_preserved()
    risks = sections.residual_risks()
    failed = [c["name"] for c in checks if not c.get("passed")]
    verdict_counts = {"confirmed": 0, "qualified": 0, "refuted": 0, "open": 0}
    for v in verdicts:
        verdict_counts[v["verdict"]] = verdict_counts.get(v["verdict"], 0) + 1
    severity_counts = {}
    for d in discrepancies:
        severity_counts[d["severity"]] = severity_counts.get(d["severity"], 0) + 1
    return {
        "lane": "round19_core_audit",
        "owner": "round19-core-audit",
        "prefix": "R19CAUD-",
        "round": 19,
        "command": "python3 -m experiments.round19_core_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round19_core_audit.py",
        "parameters": {
            "exact_arithmetic": "Python int and fractions.Fraction only; no floats, numpy/scipy, RNG, clock, third-party or sibling imports",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "caps": {
                "local_factorization_X_sizes": [2, 3, 4],
                "global_realization_solver_max_X": 4,
                "gap_realization_enumeration_edges_max": 4,
                "gap_G_star_subsets": 6435,
                "R4_star_profile_search_q_range": [2, 4],
                "algebra_F2_factorization_pairs": 320,
                "algebra_ingleton_witness_X": 8,
                "algebra_U24_F2_quadruples": 81,
                "communication_EQ_matrix": "4x4",
                "note": "all scans are bounded exact finite checks; analytic statements (additivity, tree k-bit family, R4 counting) are symbolic",
            },
            "read_only_lanes_audited": [
                "experiments/round19_foundation",
                "experiments/round19_distinctions",
                "experiments/round19_gap",
                "experiments/round19_algebra",
                "experiments/round19_prior_art",
            ],
            "root_docs_read_only": ["ROUND19_BRIEF.md", "claims.tsv"],
        },
        "checks": checks,
        "verdict_ledger": verdicts,
        "discrepancy_register": discrepancies,
        "historical_findings_preserved": historical,
        "residual_risks": risks,
        "summary": {
            "all_checks_passed": len(failed) == 0,
            "check_count": len(checks),
            "checks_passed": len(checks) - len(failed),
            "failed_checks": failed,
            "core_check_count": len(core_checks),
            "static_check_count": len(static_checks),
            "verdict_count": len(verdicts),
            "verdict_counts": verdict_counts,
            "discrepancy_count": len(discrepancies),
            "discrepancy_severity_counts": severity_counts,
            "residual_risk_count": len(risks),
        },
    }


def write_outputs():
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    rpath = LANE_DIR / RESULTS_REL
    rpath.write_text(json.dumps(results, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    source_files = [
        "__init__.py",
        "core.py",
        "sections.py",
        "run_all.py",
        "claims.tsv",
        "notes.md",
    ]
    source_sha = {}
    for name in source_files:
        p = LANE_DIR / name
        if p.exists():
            source_sha["experiments/round19_core_audit/" + name] = sha256_file(p)
    test_path = ROOT / "tests/test_round19_core_audit.py"
    if test_path.exists():
        source_sha["tests/test_round19_core_audit.py"] = sha256_file(test_path)
    results_sha = sha256_file(rpath)
    manifest = {
        "lane": "round19_core_audit",
        "owner": "round19-core-audit",
        "prefix": "R19CAUD-",
        "round": 19,
        "command": "python3 -m experiments.round19_core_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round19_core_audit.py",
        "check_count": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "claim_count": 12,
        "verdict_count": results["summary"]["verdict_count"],
        "discrepancy_count": results["summary"]["discrepancy_count"],
        "evidence_type": "self-contained exact finite-set/partition enumeration, exact rational LP, exact GF(2) rank arithmetic, static manifest/hash/schema audit and prior-art compliance scan",
        "results_file": RESULTS_REL,
        "results_sha256": results_sha,
        "results_bytes": rpath.stat().st_size,
        "source_sha256": source_sha,
        "notes_file": "notes.md",
        "claims_file": "claims.tsv",
        "test_file": "tests/test_round19_core_audit.py",
        "exact_arithmetic": "Python int and fractions.Fraction only; no floats/RNG/clock/third-party/sibling imports",
        "parameters": results["parameters"],
        "notes": "Independent adversarial audit lane for the Round-19 core claims; verifies representative central claims with self-contained code, checks manifests/statuses/hashes, preserves historical prior-art findings, and records a verdict ledger plus severity-tagged discrepancy register.",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return results, manifest


def main():
    results, manifest = write_outputs()
    print(
        "round19_core_audit: checks %d/%d passed; verdicts=%s discrepancies=%s"
        % (
            results["summary"]["checks_passed"],
            results["summary"]["check_count"],
            results["summary"]["verdict_counts"],
            results["summary"]["discrepancy_severity_counts"],
        )
    )
    if not results["summary"]["all_checks_passed"]:
        raise SystemExit("failed checks: %s" % results["summary"]["failed_checks"])


if __name__ == "__main__":
    main()
