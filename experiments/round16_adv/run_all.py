"""Deterministic runner for the Round-16 C1 ``tensor-adv`` adversarial audit.

Usage (from repo root):
    python3 -m experiments.round16_adv.run_all

Parses target lane JSON/claims/source files as data only (bound by SHA-256 in
the results), re-runs independent exact audit checks, writes
data/results.json with canonical sorted keys and indentation.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

TARGET_LANES = core.TARGET_LANES


def _load_target_results() -> dict:
    out = {}
    for lane in TARGET_LANES:
        p = core.ROOT / "experiments" / lane / "data" / "results.json"
        out[lane] = json.loads(p.read_text(encoding="utf-8"))
    return out


def build_results() -> dict:
    log = core.AuditLog()
    target_results = _load_target_results()

    provenance = core.provenance_and_schema_section(log)
    foundations = core.foundations_audit(log)
    euclidean = core.euclidean_chart_audit(log)
    invariants = core.invariants_audit(log)
    ca_lab = core.ca_lab_audit(log)
    inverse = core.inverse_audit(log)
    arithmetic = core.arithmetic_audit(log, target_results)
    separations = core.separations_audit(log, target_results)
    competitive = core.competitive_audit(log, target_results)

    audit_results = {
        **foundations,
        **euclidean,
        **invariants,
        **ca_lab,
        **inverse,
        **arithmetic,
        **separations,
        **competitive,
    }
    crosscheck = core.crosscheck_target_data(log, target_results, audit_results)
    verdict_ledger = core.build_verdict_ledger(log)
    no_sub = core.no_substitution_audit(log)

    failures = log.failures()
    return {
        "lane": "round16_adv",
        "owner": "round16-tensor-adv",
        "round": 16,
        "stage": "C",
        "conventions": {
            "evidence_type": "exact integer/Fraction/GF(2) arithmetic; deterministic; no floating point, randomness or wall clock",
            "fields": "GF(2) for Boolean/matroid/CA support, Q for tensor amplitudes/flattening ranks and planar geometry, R^2 Euclidean placements; complex amplitudes only where explicitly declared",
            "target_import_policy": "target lane JSON/TSV/source files are parsed as data only and hashed by SHA-256; audit core imports only stdlib and experiments.round16_adv",
            "verdict_vocabulary": ["replicated", "replicated_with_qualification", "refuted", "underdetermined"],
            "caps": {
                "subspace_enumeration_n_max": 6,
                "local_h_orbit_n_max": 6,
                "cut_kernel_exact_n_max": 7,
                "quadratic_rank_primes": [2, 3, 5, 7, 11],
                "eca_snf_atlas": "N=3 t=1,2,3 and N=4 t=1 all 256 rules; N=6 t=2 selected rules",
                "ca_modular_screens": "N=3 T=2, N=4 T=1, causal cone T=2 all 256 rules",
                "w_family_d_max": 8,
                "threshold_scan_d_max": 64,
            },
        },
        "provenance": provenance,
        "foundations_audit": foundations,
        "euclidean_chart_audit": euclidean,
        "invariants_audit": invariants,
        "ca_lab_audit": ca_lab,
        "inverse_audit": inverse,
        "arithmetic_geom_audit": arithmetic,
        "separations_audit": separations,
        "competitive_discovery_audit": competitive,
        "crosscheck_target_data": crosscheck,
        "verdict_ledger": verdict_ledger,
        "no_substitution_audit": no_sub,
        "check_summary": {
            "total_checks": log.count(),
            "failures": len(failures),
            "failed_names": [c["name"] for c in failures],
            "by_claim_weights": log.by_claim(),
            "checks": log.checks,
        },
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    cs = results["check_summary"]
    vl = results["verdict_ledger"]["summary"]
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"audit checks={cs['total_checks']} failures={cs['failures']}")
    print(f"verdict ledger claims={vl['total_claims']} counts={vl['verdict_counts']}")
    if cs["failures"]:
        print("failed:", cs["failed_names"])


if __name__ == "__main__":
    main()
