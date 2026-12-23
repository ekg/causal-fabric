"""Deterministic runner for Round-17 audit lane `round17_audit2`.

Usage (from repo root):
    python3 -m experiments.round17_audit2.run_all

Writes canonical `data/results.json` and `manifest.json` with SHA-256 hashes of
the results file and every owned source/test file.  Reads sibling lanes as data
only; never imports or executes sibling-lane code.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from . import audit_extra

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_bytes(results: Dict[str, Any]) -> bytes:
    return (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")


def build_results() -> Dict[str, Any]:
    return audit_extra.build_results()


def build_manifest(results: Dict[str, Any], data: bytes) -> Dict[str, Any]:
    source_sha256: Dict[str, str] = {}
    for rel in audit_extra.OWNED_SOURCE_PATHS:
        p = ROOT / rel
        source_sha256[rel] = sha256_file(p) if p.exists() else ""
    return {
        "lane": audit_extra.LANE,
        "owner": audit_extra.OWNER,
        "round": audit_extra.ROUND,
        "prefix": audit_extra.PREFIX,
        "command": audit_extra.COMMAND,
        "test_command": audit_extra.TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(data).hexdigest(),
        "results_bytes": len(data),
        "source_sha256": source_sha256,
        "claim_file": "claims.tsv",
        "claim_count": 26,
        "check_count": results["check_summary"]["check_count"],
        "check_failures": results["check_summary"]["check_failures"],
        "parameters": results["parameters"],
    }


def main() -> None:
    results = build_results()
    data = canonical_bytes(results)
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_bytes(data)
    manifest = build_manifest(results, data)
    MANIFEST_FILE.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {RESULTS_FILE.relative_to(ROOT)} ({len(data)} bytes) and "
        f"{MANIFEST_FILE.relative_to(ROOT)}; checks={results['check_summary']['check_count']} "
        f"failures={results['check_summary']['check_failures']} "
        f"verdicts={results['verdict_ledger']['summary']['counts']} "
        f"findings={results['coordinator_repairs_audit']['grouped_finding_count']}"
    )


if __name__ == "__main__":
    main()
