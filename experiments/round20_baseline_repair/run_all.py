"""Deterministic runner for the Round-20 lane ``round20_baseline_repair``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = "round20_baseline_repair"
OWNER = "round20-baseline-repair"
ROUND = 20
PREFIX = sections.PREFIX
COMMAND = "python3 -m experiments.round20_baseline_repair.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_baseline_repair.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md",
                "claims.tsv", "historical_ledger.md"]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def claim_count():
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results():
    checks, failed = sections.build_checks()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "baseline_commit": sections.BASELINE_COMMIT,
        "parameters": sections.CAPS,
        "definitions": sections.DEFINITIONS,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
        },
    }
    return results


def write_results_and_manifest(results):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
    results_path = data_dir / "results.json"
    results_path.write_bytes(blob)
    source_hashes = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_hashes[str(p.relative_to(ROOT))] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round20_baseline_repair.py"
    if test_path.exists():
        source_hashes[str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    summary = results["summary"]
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "baseline_commit": sections.BASELINE_COMMIT,
        "claim_ids": ["R20BASE-%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": summary["check_count"],
        "evidence_type": (
            "independent from-scratch message-function/collision-set enumeration; exhaustive "
            "multiset and distinct-partition scans over Bell(4)=15; exact integer collision "
            "bound and R4* profile enumeration; exact ceiling-bit comparison; baseline scan "
            "inventory of repo paths/lines; historical refuted-claim ledger"
        ),
        "parameters": sections.CAPS,
        "notes": (
            "Independent baseline reproduction: witness 0011,0101,0110,0123x4 has product 2048; "
            "exhaustive multiset scan over 15 partitions incl constants gives unique optimum 2048; "
            "distinct-only variant gives 2916; collision bound a=(6,2,1,0) and (prod q)^2>=2^22 "
            "gives 2048; R4*=1458 on q in [1,4] and [2,4]; combined bound 2048 closes gap; "
            "ceiling-bit convention distinguished from exact log-product; baseline scan inventory "
            "reports stale root docs/typos and reviewed code sites."
        ),
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(blob),
        "results_bytes": len(blob),
        "source_sha256": source_hashes,
        "notes_file": "notes.md",
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return results_path, manifest_path


def main():
    results = build_results()
    results_path, manifest_path = write_results_and_manifest(results)
    print("wrote", results_path.relative_to(ROOT))
    print("wrote", manifest_path.relative_to(ROOT))
    print("checks:", results["summary"]["check_count"], "failed:",
          results["summary"]["failed_checks"])
    if results["summary"]["failed_checks"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
