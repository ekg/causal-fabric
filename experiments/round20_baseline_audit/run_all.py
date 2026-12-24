"""Deterministic runner for the Round-20 baseline-repair audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = "round20_baseline_audit"
OWNER = "round20-baseline-audit"
ROUND = 20
PREFIX = "R20BAUD-"
COMMAND = "python3 -m experiments.round20_baseline_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_baseline_audit.py"
RESULTS_REL = "data/results.json"

SOURCE_FILES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def claim_count() -> int:
    path = LANE_DIR / "claims.tsv"
    if not path.exists():
        return 0
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results():
    core_checks = core.run_all_checks()
    static_checks = sections.all_static_checks()
    checks = core_checks + static_checks
    verdicts = sections.verdict_ledger()
    discrepancies = sections.discrepancy_register()
    historical = sections.check_historical_ledger_preserved()
    round18 = sections.check_round18_repair_audit()
    compatibility = sections.check_compatibility_bug_scan()
    stale = sections.check_stale_claims_scan()
    failed = [c["name"] for c in checks if not c.get("passed")]
    verdict_counts = {}
    for row in verdicts:
        key = row["verdict"]
        verdict_counts[key] = verdict_counts.get(key, 0) + 1
    discrepancy_status_counts = {}
    severity_counts = {}
    for row in discrepancies:
        status = row["status"].split(";")[0].strip()
        discrepancy_status_counts[status] = discrepancy_status_counts.get(status, 0) + 1
        severity_counts[row["severity"]] = severity_counts.get(row["severity"], 0) + 1
    parameters = {
        "baseline_commit": sections.BASELINE_COMMIT,
        "exact_arithmetic": (
            "Python int and fractions.Fraction only; logarithms compared via exact "
            "integer powers; no floats, RNG, clock or third-party library"
        ),
        "no_floating_point": True,
        "no_randomness": True,
        "no_wall_clock": True,
        "no_sibling_lane_import": True,
        "read_policy": (
            "audited baseline artifacts read via git show/git grep of commit "
            "2fa96cc96317e4f113d5481de472f872978705ec as text/JSON/TSV only"
        ),
        "caps": {
            "partition_domain_max": 6,
            "bell_4": 15,
            "multisets_7_from_15": 116280,
            "distinct_subsets_7_from_15": 6435,
            "pairwise_declared_rows": 22,
            "round18_order_max_n": 44,
            "round18_bfs_max_n": 16,
            "round18_composition_max_n": 16,
            "round18_weight7_max_n": 44,
            "round18_layout_conflict_n": [7, 11, 13, 17],
            "note": "finite exact checks certify declared finite instances only",
        },
        "audited_baseline_paths": [
            "experiments/round19_gap",
            "experiments/round19_core_audit",
            "experiments/round19_manuscript_audit",
            "experiments/round18_cellular_spacetime_paper_audit",
            "manuscript_necessary_organization.md",
            "manuscript_cellular_spacetime.md",
            "claims.tsv and root documentation as text only",
        ],
    }
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": parameters,
        "definitions": sections.definitions_report(),
        "startup_provenance": sections.startup_provenance(),
        "checks": checks,
        "verdict_ledger": verdicts,
        "discrepancy_register": discrepancies,
        "historical_refuted_ledger_preserved": historical,
        "round18_prop61_thm62_repair_audit": round18,
        "compatibility_bug_scan": compatibility,
        "stale_claims_scan": stale,
        "residual_risks": sections.residual_risks(),
        "summary": {
            "all_checks_passed": len(failed) == 0,
            "check_count": len(checks),
            "checks_passed": len(checks) - len(failed),
            "failed_checks": failed,
            "core_check_count": len(core_checks),
            "static_check_count": len(static_checks),
            "claim_count": claim_count(),
            "verdict_count": len(verdicts),
            "verdict_counts": verdict_counts,
            "discrepancy_count": len(discrepancies),
            "discrepancy_status_counts": discrepancy_status_counts,
            "discrepancy_severity_counts": severity_counts,
            "residual_risk_count": len(sections.residual_risks()),
        },
    }
    return results


def write_outputs():
    results = build_results()
    rpath = LANE_DIR / RESULTS_REL
    rpath.parent.mkdir(parents=True, exist_ok=True)
    rpath.write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    source_sha = {}
    for name in SOURCE_FILES:
        path = LANE_DIR / name
        if path.exists():
            source_sha["experiments/round20_baseline_audit/" + name] = sha256_file(path)
    test_path = ROOT / "tests/test_round20_baseline_audit.py"
    if test_path.exists():
        source_sha["tests/test_round20_baseline_audit.py"] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "baseline_commit": sections.BASELINE_COMMIT,
        "claim_count": claim_count(),
        "claim_ids": ["R20BAUD-%02d" % i for i in range(1, claim_count() + 1)],
        "check_count": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "verdict_count": results["summary"]["verdict_count"],
        "discrepancy_count": results["summary"]["discrepancy_count"],
        "evidence_type": (
            "self-contained exact partition-multiset enumeration, exact integer "
            "collision/R4* profile searches, exact independent pairwise table solver, "
            "brute-force tiny product additivity, exact GF(2) ring/group/BFS CA "
            "recomputation, and read-only committed-baseline text/JSON/TSV scans"
        ),
        "results_file": RESULTS_REL,
        "results_sha256": sha256_file(rpath),
        "results_bytes": rpath.stat().st_size,
        "source_sha256": source_sha,
        "notes_file": "notes.md",
        "claims_file": "claims.tsv",
        "test_file": "tests/test_round20_baseline_audit.py",
        "parameters": parameters_for_manifest(results),
        "notes": (
            "Independent Round-20 audit of baseline repair commit 2fa96cc: confirms "
            "repeated-discrete witness and 116280-multiset optimum 2048, distinct-only "
            "2916, collision bound a=(6,2,1,0) and R4c=2048, R4*=1458 in both q ranges, "
            "exact log2 ratio 1024/729 vs ceiling-bit distinction, tiny product "
            "additivity 4=2*2, all 22 pairwise table rows, and Round-18 Prop6.1/Thm6.2 "
            "repairs; records residual compatibility-helper and stale root/typo findings "
            "with remediation statuses."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return results, manifest


def parameters_for_manifest(results):
    return results["parameters"]


def main():
    results, manifest = write_outputs()
    print(
        "round20_baseline_audit: checks %d/%d passed; verdicts=%s; discrepancies=%s"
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
