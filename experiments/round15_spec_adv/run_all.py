"""Deterministic driver for Round-15 lane C2 `spec-adv`.

Writes ``data/results.json`` (the audit results) and ``manifest.json`` with
results SHA-256/bytes and repo-relative source SHA-256 map for all owned files.
Run from the repository root:

    python3 -m experiments.round15_spec_adv.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from . import core

LANE_DIR = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[2]


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _owned_source_paths() -> Dict[str, Path]:
    return {
        "experiments/round15_spec_adv/__init__.py": LANE_DIR / "__init__.py",
        "experiments/round15_spec_adv/core.py": LANE_DIR / "core.py",
        "experiments/round15_spec_adv/run_all.py": LANE_DIR / "run_all.py",
        "experiments/round15_spec_adv/notes.md": LANE_DIR / "notes.md",
        "experiments/round15_spec_adv/claims.tsv": LANE_DIR / "claims.tsv",
        "tests/test_round15_spec_adv.py": REPO_ROOT / "tests" / "test_round15_spec_adv.py",
    }


def main() -> Dict[str, Any]:
    results = core.build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    payload = json.dumps(results, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    results_path.write_text(payload, encoding="ascii")
    results_bytes = results_path.stat().st_size
    results_sha = _sha256_file(results_path)

    source_map: Dict[str, str] = {}
    missing: list[str] = []
    for rel, path in sorted(_owned_source_paths().items()):
        if not path.exists():
            missing.append(rel)
            continue
        source_map[rel] = _sha256_file(path)

    manifest = {
        "lane": core.LANE,
        "owner": core.OWNER,
        "round": core.ROUND,
        "command": core.COMMAND,
        "test_command": core.TEST_COMMAND,
        "evidence_type": core.EVIDENCE_TYPE,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "source_sha256": source_map,
        "missing_source_files": missing,
        "claim_file": "claims.tsv",
        "claim_count": len(core.read_claims_tsv(
            "experiments/round15_spec_adv/claims.tsv"
        )["rows"]) if (LANE_DIR / "claims.tsv").exists() else None,
        "check_count": results["checks"]["total"],
        "check_failures": results["checks"]["failed"],
        "failed_checks": results["checks"]["failed_names"],
        "parameters": {
            "audited_experimental_lanes": [s["lane"] for s in core.LANE_SPECS],
            "audited_claim_files": 11,
            "conflict_witness_count": len(results["conflict_witnesses"]),
            "verdict_ledger_count": len(results["verdict_ledger"]),
            "rule54_ring_n": core.RULE54_RING_N,
            "rule54_catalog_orders": [2, 12],
            "rule54_safe_margin": core.RULE54_SAFE_MARGIN,
            "construct_ring_n": 24,
            "construct_radius": core.CONSTRUCT_RADIUS,
            "construct_setpoint": core.CONSTRUCT_SETPOINT,
            "sustained_T": core.SUSTAINED_T,
            "sustained_period": core.SUSTAINED_PERIOD,
            "requisite_variety_scan": {"max_disturbances": 4, "max_actions": 3},
            "truth_table_scans": {"A1_base_atoms": 8, "B3_base_atoms": 12},
            "caps": {
                "audit_read_only": True,
                "no_floating_point": True,
                "no_rng": True,
                "no_sibling_code_imports": True,
            },
        },
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, sort_keys=True, indent=1, ensure_ascii=True) + "\n",
        encoding="ascii",
    )
    return {
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "checks_total": results["checks"]["total"],
        "checks_failed": results["checks"]["failed"],
    }


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True))
