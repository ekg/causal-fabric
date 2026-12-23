"""Deterministic driver for Round-16 Stage-C lane C2 ``spec-adv``.

Writes ``data/results.json`` (the audit results) and ``manifest.json`` with
results SHA-256/bytes and repo-relative source SHA-256 map for all owned
files.  Run from the repository root:

    python3 -m experiments.round16_spec_adv.run_all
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
        "experiments/round16_spec_adv/__init__.py": LANE_DIR / "__init__.py",
        "experiments/round16_spec_adv/core.py": LANE_DIR / "core.py",
        "experiments/round16_spec_adv/run_all.py": LANE_DIR / "run_all.py",
        "experiments/round16_spec_adv/notes.md": LANE_DIR / "notes.md",
        "experiments/round16_spec_adv/claims.tsv": LANE_DIR / "claims.tsv",
        "tests/test_round16_spec_adv.py": REPO_ROOT / "tests" / "test_round16_spec_adv.py",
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

    claims_path = LANE_DIR / "claims.tsv"
    claim_rows = core.read_claims_tsv("experiments/round16_spec_adv/claims.tsv")["rows"] if claims_path.exists() else []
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
        "claim_count": len(claim_rows),
        "check_count": results["checks"]["total"],
        "check_failures": results["checks"]["failed"],
        "failed_checks": results["checks"]["failed_names"],
        "parameters": {
            "audited_experimental_lanes": [s["lane"] for s in core.LANE_SPECS],
            "audited_lanes": core.ALL_AUDIT_LANES,
            "convention_concept_rows": results["summary"]["convention_rows"],
            "reconciliation_items": results["summary"]["reconciliation_items"],
            "verdict_ledger_count": results["summary"]["ledger_count"],
            "contract_violation_count": results["summary"]["contract_violation_count"],
            "hygiene_deviation_count": results["summary"]["hygiene_deviation_count"],
            "caps": {
                "audit_read_only": True,
                "no_floating_point": True,
                "no_rng": True,
                "no_sibling_code_imports": True,
                "ecasnf_independent_batch": "ring N=3 t=1 all 256 rules x 31 cuts",
                "ca_linear_formula_caps": {"N": [3, 4], "T": [1, 2]},
                "code_enumeration_n": [4, 5, 6],
                "fourier_abs_cos_n_max": 16,
                "quadratic_rank_primes": [2, 3, 5, 7, 11],
                "adelic_lambda_max": 4,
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
        "claim_count": len(claim_rows),
    }


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True))
