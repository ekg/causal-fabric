"""Deterministic runner for the Round-19 applied audit lane (R19AAUD-).

Usage: python3 -m experiments.round19_applied_audit.run_all

Writes canonical sorted-key, float-free ``data/results.json`` and
``manifest.json`` (SHA-256 over owned sources, claims, notes, test and
results).  Every check is exact and deterministic.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections as S

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent


def _canonical(out_obj) -> str:
    return json.dumps(out_obj, sort_keys=True, indent=2) + "\n"


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(write: bool = True) -> dict:
    results = S.build_results()
    text = _canonical(results)
    if write:
        out = LANE_DIR / "data" / "results.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        manifest = _build_manifest(results, text)
        (LANE_DIR / "manifest.json").write_text(
            _canonical(manifest), encoding="utf-8")
    return results


def _build_manifest(results: dict, results_text: str) -> dict:
    src = {}
    for rel in S.OWNED_FILES:
        p = ROOT / rel
        if p.exists():
            src[rel] = _sha256_file(p)
    claim_ids = [c.get("id") for c in results.get("verdict_ledger", [])]
    return {
        "lane": "round19_applied_audit",
        "owner": "round19-applied-audit",
        "round": 19,
        "prefix": "R19AAUD-",
        "command": "python3 -m experiments.round19_applied_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round19_applied_audit.py",
        "evidence_type": (
            "independent adversarial exact recomputation of committed Round-19 "
            "resource, CA-recovery, cybernetics and prior-art claims; manifest/"
            "schema/ledger/Revision-2/scope review; target files read as text only"
        ),
        "check_count": results["check_count"],
        "claim_count": results["claim_count"],
        "failed_checks": results["failed_checks"],
        "claim_ids": results["claim_ids"],
        "verdict_ledger_entries": len(results["verdict_ledger"]),
        "discrepancy_count": len(results["discrepancy_register"]),
        "caps": S.CAPS,
        "results_file": "data/results.json",
        "results_sha256": _sha256_text(results_text),
        "results_bytes": len(results_text.encode("utf-8")),
        "source_sha256": src,
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "theorem_index": {
            "A01": "target provenance and text-only read inventory",
            "A02": "target manifest/schema/owner/prefix/status/hash audit",
            "A03": "resource lane exact recomputation (tradeoffs/bounds/serial/product/amortization)",
            "A04": "CA recovery recomputation (embedding/Rule-150/intrinsic/attainment)",
            "A05": "CA recovery product-box DP and constrained depth ratio",
            "A06": "cybernetics one-shot hitting/Helly and Ashby integer bound",
            "A07": "cybernetics belief DP, interactive universe and examples",
            "A08": "prior-art metadata and source ledger spot checks",
            "A09": "Revision 2 compliance, scope and overclaim scan",
            "A10": "own-lane AST discipline",
            "A11": "target-lane AST discipline (text only)",
            "A12": "caps vs analytic separation review",
        },
    }


def main() -> None:
    results = run(write=True)
    print(f"lane={results['lane']} checks={results['check_count']} "
          f"failed={results['failed_checks']} status={results['status']} "
          f"verdicts={len(results['verdict_ledger'])} "
          f"discrepancies={len(results['discrepancy_register'])}")


if __name__ == "__main__":
    main()
