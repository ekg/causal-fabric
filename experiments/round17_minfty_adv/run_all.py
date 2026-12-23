"""Deterministic runner for Round-17 Wave-3 lane ``round17_minfty_adv``.

Usage (from repo root):
    python3 -m experiments.round17_minfty_adv.run_all

Writes ``data/results.json`` and ``manifest.json`` with canonical JSON and
SHA-256 hashes of results and owned source files.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from . import core

LANE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = LANE_DIR / "data"
RESULTS_FILE = RESULTS_DIR / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

OWNER = "round17-minfty-adv"
LANE = "round17_minfty_adv"
PREFIX = "R17MINF-"

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "tools/build_claims.py",
    "experiments/round17_regular/notes.md",
    "experiments/round17_balanced/notes.md",
    "experiments/round17_fourparty/notes.md",
    "experiments/round17_isospectral/notes.md",
]

OWNED_SOURCE_FILES = [
    "experiments/round17_minfty_adv/__init__.py",
    "experiments/round17_minfty_adv/core.py",
    "experiments/round17_minfty_adv/run_all.py",
    "experiments/round17_minfty_adv/claims.tsv",
    "experiments/round17_minfty_adv/notes.md",
    "tests/test_round17_minfty_adv.py",
]

PARAMETERS = {
    "lane": LANE,
    "owner": OWNER,
    "round": 17,
    "prefix": PREFIX,
    "caps": core.CAPS,
    "web_search_startup_response_id": core.WEB_SEARCH_STARTUP["response_id"],
    "cvz_fetch_response_id": core.WEB_SEARCH_STARTUP["cvz_fetch_response_id"],
    "moment_fetch_response_id": core.WEB_SEARCH_STARTUP["moment_fetch_response_id"],
    "exact_arithmetic": ("integers, fractions.Fraction, exact rational polynomials, "
                         "symbolic entropies in Q[log2 p], Q(sqrt2,sqrt3); no "
                         "floating point, no randomness, no wall clock"),
    "note": ("bounded exact computations are certificates only and never prove "
             "asymptotic or all-n statements; external theorems are cited, not "
             "imported; sibling-lane results are cited, not imported"),
}


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_path(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def count_claims() -> int:
    path = LANE_DIR / "claims.tsv"
    if not path.exists():
        return 0
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results() -> Dict[str, Any]:
    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": 17,
        "conventions": core.conventions_section(),
        "rank_mass_bound": core.rank_mass_bound_section(),
        "unit_tensors": core.unit_tensor_section(),
        "tensor_power_noninvariance": core.tensor_power_noninvariance_section(),
        "entropy_point_transfer": core.entropy_transfer_section(),
        "asymptotic_monotonicity": core.asymptotic_monotonicity_section(),
        "operation_behaviour": core.operations_section(),
        "determination_scope": core.determination_scope_section(),
        "naive_transfer_counterexamples": core.naive_transfer_counterexamples_section(),
        "obstruction_register": core.obstruction_register_section(),
        "open_questions": core.open_questions_section(),
        "citations": core.citations_section(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }
    checks = core.run_checks(results)
    results["checks"] = checks
    results["check_count"] = len(checks)
    results["check_failures"] = sum(1 for c in checks if not c["passed"])
    if results["check_failures"] != 0:
        failed = [c["name"] for c in checks if not c["passed"]]
        raise SystemExit(f"internal exact checks failed: {failed}")
    return results


def owned_source_hashes() -> Dict[str, str]:
    root = LANE_DIR.parents[1]
    out = {}
    for rel in OWNED_SOURCE_FILES:
        p = root / rel
        if not p.exists():
            raise SystemExit(f"missing owned source file {rel}")
        out[rel] = sha256_path(p)
    return out


def write_results() -> Dict[str, Any]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    results = build_results()
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_FILE.write_text(text, encoding="utf-8")
    return results


def write_manifest(results: Dict[str, Any]) -> Dict[str, Any]:
    raw = RESULTS_FILE.read_bytes()
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": 17,
        "prefix": PREFIX,
        "command": f"python3 -m experiments.{LANE}.run_all",
        "test_command": f"python3 -m pytest -q tests/test_{LANE}.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(raw),
        "results_bytes": len(raw),
        "check_count": int(results["check_count"]),
        "check_failures": int(results["check_failures"]),
        "claim_count": count_claims(),
        "claim_file": "claims.tsv",
        "parameters": PARAMETERS,
        "source_sha256": owned_source_hashes(),
        "evidence_type": ("exact integers/Fraction/rational polynomials/symbolic "
                          "entropies/Q(sqrt2,sqrt3); no floating point, no "
                          "randomness, no wall clock, no sibling imports"),
    }
    MANIFEST_FILE.write_text(
        json.dumps(manifest, sort_keys=True, indent=1, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    results = write_results()
    manifest = write_manifest(results)
    print(json.dumps({
        "results_file": f"experiments/{LANE}/data/results.json",
        "results_sha256": manifest["results_sha256"],
        "results_bytes": manifest["results_bytes"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
