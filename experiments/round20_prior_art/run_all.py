"""Deterministic runner for Round-20 lane ``round20_prior_art``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = "round20_prior_art"
OWNER = "round20-prior-art"
ROUND = 20
PREFIX = sections.PREFIX
COMMAND = "python3 -m experiments.round20_prior_art.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_prior_art.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]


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
        "tool_access": sections.TOOL_ACCESS,
        "fetched_files": sections.FETCHED_FILES,
        "sources": sections.SOURCES,
        "required_topics": sections.TOPICS,
        "novelty_verdicts": sections.NOVELTY_VERDICTS,
        "uncertainty_register": sections.UNCERTAINTY_REGISTER,
        "relations": sections.RELATIONS,
        "definitions": sections.DEFINITIONS,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
            "source_count": len(sections.SOURCES),
            "fetched_file_count": len(sections.FETCHED_FILES),
            "novelty_verdict_count": len(sections.NOVELTY_VERDICTS),
            "uncertainty_count": len(sections.UNCERTAINTY_REGISTER),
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
    test_path = ROOT / "tests" / "test_round20_prior_art.py"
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
        "claim_ids": ["R20PRIOR-%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": summary["check_count"],
        "evidence_type": (
            "verified HTTP/HTTPS primary-source retrieval (arXiv/DOI/OpenAlex/Crossref) with "
            "explicit publisher-block and metadata-only status; exact ASCII quote SHA-256; "
            "source ledger with theorem labels/hypotheses/caveats; exact finite QI(4,2)=K3 and "
            "G*/OA arithmetic checks; conservative novelty verdicts and uncertainty register"
        ),
        "parameters": {
            "baseline_commit": sections.BASELINE_COMMIT,
            "four_state_check_graph_order_max": 4,
            "source_count": len(sections.SOURCES),
            "required_topics": sections.TOPICS,
            "exact_arithmetic": "int, bool, finite sets, SHA-256; no float/RNG/clock/third-party/sibling import in owned modules",
        },
        "notes": (
            "Prior-art/source ledger for covering arrays on graphs, qualitative independence, graph "
            "homomorphisms, multicoloring, OA(36,4,6,2)/Tarry/Stinson, network coding closure, entropy, "
            "graph entropy, bounded-width CSP vs bounded-treewidth, acyclic joins and projective "
            "GF(2^t) codes/projective spreads. Verifies tool access (web_search extension absent; "
            "HTTPS/OpenAlex/Crossref retrieval verified); preserves metadata-only/uncertain records; "
            "relates sources to four-state model (QI(4,2)=K3 iff 3-colorability) and corrected G* "
            "(2048 vs 1458/2916), with conservative novelty verdicts."
        ),
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(blob),
        "results_bytes": len(blob),
        "source_sha256": source_hashes,
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                             encoding="utf-8")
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
