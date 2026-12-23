#!/usr/bin/env python3
"""Run the Round-17 research-lane audit and write results.json + manifest.json.

Deterministic and offline: reads committed sibling-lane artifacts as data plus
this lane's own evidence snapshots.  Network evidence is refreshed separately by
``python3 -m experiments.round17_research_audit.fetch_primary``.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

SOURCE_FILES = [
    "experiments/round17_research_audit/__init__.py",
    "experiments/round17_research_audit/core.py",
    "experiments/round17_research_audit/fetch_primary.py",
    "experiments/round17_research_audit/run_all.py",
    "experiments/round17_research_audit/notes.md",
    "experiments/round17_research_audit/claims.tsv",
    "experiments/round17_research_audit/data/primary_evidence.json",
    "experiments/round17_research_audit/data/literature_evidence.json",
    "tests/test_round17_research_audit.py",
]


def main() -> int:
    results = core.build_results()
    results_path = core.DATA_DIR / core.RESULTS_FILE
    payload = json.dumps(results, indent=1, sort_keys=True) + "\n"
    results_path.write_text(payload)

    manifest = {
        "lane": core.LANE,
        "owner": core.OWNER,
        "prefix": core.PREFIX,
        "round": core.ROUND,
        "command": core.COMMAND,
        "test_command": core.TEST_COMMAND,
        "results_file": f"data/{core.RESULTS_FILE}",
        "results_sha256": core.sha256_bytes(payload.encode()),
        "results_bytes": len(payload.encode()),
        "source_sha256": {
            rel: core.sha256_file(core.ROOT / rel) for rel in SOURCE_FILES
        },
        "parameter_caps": results["parameters"]["caps"],
        "notes": (
            "Fresh independent source/proof/novelty audit of experiments/round17_"
            "openai, round17_spectral, round17_regular and round17_realize. Sibling "
            "lanes parsed as data only; no sibling imports; no floating point; "
            "network evidence captured by fetch_primary.py into data/*_evidence.json."
        ),
        "network_evidence": {
            "captured_on": core.AUDITED_ON,
            "fetched_by": "experiments/round17_research_audit/fetch_primary.py",
            "files": ["data/primary_evidence.json", "data/literature_evidence.json"],
        },
    }
    manifest_path = core.LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")

    summary = results["summary"]
    print(f"checks: {summary['check_count']} ok={summary['ok']} failures={summary['failed_checks']}")
    print(f"verdicts: {summary['verdict_counts']}")
    print(f"novelty: {summary['novelty_counts']}")
    print(f"wrote {results_path} and {manifest_path}")
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
