"""Deterministic driver for Round-14 lane C1 (``org-adv``).

Run from the repository root:

    python3 -m experiments.round14_adv.run_all

Writes ``experiments/round14_adv/data/results.json`` and
``experiments/round14_adv/manifest.json``.  All target lane artifacts are parsed
as read-only data; no target lane module is imported (verified by ``ast_audit``).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import (
    closure_alg,
    core,
    r_a1,
    r_a2,
    r_a3,
    r_a4,
    r_attacks,
    r_b1,
    r_b2,
    r_b3,
    r_b4,
    r_claims,
    targets,
)

LANE = "round14_adv"
OWNER = "round14-org-adv"
ROUND = 14
LANE_DIR = "experiments/round14_adv"
COMMAND = "python3 -m experiments.round14_adv.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round14_adv.py"

OWNED_FILES = [
    "experiments/round14_adv/__init__.py",
    "experiments/round14_adv/closure_alg.py",
    "experiments/round14_adv/core.py",
    "experiments/round14_adv/targets.py",
    "experiments/round14_adv/r_a1.py",
    "experiments/round14_adv/r_a2.py",
    "experiments/round14_adv/r_a3.py",
    "experiments/round14_adv/r_a4.py",
    "experiments/round14_adv/r_b1.py",
    "experiments/round14_adv/r_b2.py",
    "experiments/round14_adv/r_b3.py",
    "experiments/round14_adv/r_b4.py",
    "experiments/round14_adv/r_attacks.py",
    "experiments/round14_adv/r_claims.py",
    "experiments/round14_adv/run_all.py",
    "experiments/round14_adv/notes.md",
    "experiments/round14_adv/claims.tsv",
    "tests/test_round14_adv.py",
]

CAPS: Dict[str, Any] = {
    "evidence_type": "exact finite Boolean/integer enumeration, own ECA simulation, SHA-256 over deterministic ASCII; no floating point or RNG",
    "background_census_p_max": 14,
    "background_selection_pool_p_max": {"110": 14, "others": 8},
    "panel_scan_cap": "full declared finite panel/construct lists from target artifacts",
    "rule54_ring_n": 320,
    "rule54_base_period": 250,
    "rule54_base_shift": 238,
    "rule54_interface_window": 10,
    "rule54_delay_cap": 8,
    "rule54_region_cap": 1000,
    "rule54_phase0_scan_horizon": 2500,
    "rule54_recruitment_horizon": 1500,
    "rule54_horizon_spot_checks": 100000,
    "rule110_glider_width": 600,
    "rule110_glider_ring_n": 602,
    "rule110_interface_pair_ring_n": 1120,
    "rule184_car_ring_n": 160,
    "rule184_car_line_shape": 160,
    "rule184_alternating_wall_ring_n": 80,
    "rule232_ring_n": 16,
    "reproduction_template_horizon": 14,
    "reproduction_template_line_n": 48,
    "reproduction_all256_line_n": 32,
    "reproduction_conservation_ring_n_max": 10,
    "construct_ca_n": 24,
    "construct_ca_horizon": 20,
    "competitive_hunt_ring_n": 80,
    "competitive_hunt_cycle_cap": 6000,
    "competitive_hunt_safe_margin": 8,
    "cybernetic_truth_table_base_predicates": 12,
    "cybernetic_truth_table_models_max": 4096,
    "cybernetic_exhaustive_maps_size_max": 4,
    "cybernetic_panel_horizon": 32,
    "bounded_statement": "every result is bounded by the declared finite caps and target artifact field values; bounded scans never prove asymptotic or unbounded claims",
}


def build_results(repo_root: Path) -> Dict[str, Any]:
    tgt = targets.load_targets(repo_root)
    rec = targets.Recorder()
    lane_details: Dict[str, Any] = {}
    for module, name in (
        (r_a1, "A1_org_formalism"),
        (r_a2, "A2_org_discovery"),
        (r_a3, "A3_panel_org"),
        (r_a4, "A4_bench"),
        (r_b1, "B1_perturbation"),
        (r_b2, "B2_reproduction"),
        (r_b3, "B3_sustained_competitive"),
        (r_b4, "B4_cybernetic"),
        (r_attacks, "C1_attacks"),
        (r_claims, "C1_claims_provenance"),
    ):
        out = module.run(tgt, rec)
        lane_details[name] = out.get("details", {})
    summary = rec.summary()
    audit = targets.ast_audit(repo_root / LANE_DIR)
    provenance = targets.provenance_table(tgt)

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "evidence_type": "exact finite enumeration + own fresh ECA simulation + SHA-256 provenance; no target-lane imports",
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "cell_indexing": "cell i is bit i, cell 0 leftmost",
            "shift": "shift_s(w)[i] = w[(i-s) mod n]; pattern moves right for s>0",
            "background": "periodic word w minimal period p with F_R(w)=shift_s(w); L=p/gcd(p,s); B_t[i]=w[(i-s*t-phi) mod p]",
            "defect": "D_t = X_t XOR B_t",
            "arithmetic": "exact Python integers/bools/SHA-256; no floating point and no RNG",
            "verdict_labels": ["replicated", "replicated_with_qualification", "refuted", "underdetermined"],
        },
        "caps": CAPS,
        "provenance": provenance,
        "target_ast_audit": audit,
        "verdict_summary": summary,
        "field_checks": rec.records,
        "lane_details": lane_details,
        "counts": {
            "checks_total": summary["checks_total"],
            "matched_total": summary["matched_total"],
            "mismatched_total": summary["mismatched_total"],
            "verdict_totals": summary["verdict_totals"],
            "target_lanes_parsed": len(targets.LANES),
            "ast_import_violations": len(audit["violations"]),
        },
        "limitations": [
            "All checks are bounded by the declared finite caps and target artifact field values; a bounded scan never proves asymptotic or unbounded claims.",
            "Target lane artifacts are parsed as data only; the AST audit confirms this package imports only stdlib and its own modules.",
            "Some target lane searches (e.g., full A2 discovery reaction tables, B3 competitive-hunt reproduction search and A4 numeric proxy discovery) were cross-checked field-by-field as data rather than fully re-enumerated; those records carry replicated_with_qualification.",
            "No biological-agency, actual-life, physical-constant, completed-theory, quantum or relativity claim is made; organization/maintenance/repair/recruitment/reproduction are operational terms under declared finite definitions.",
        ],
        "open_risks": [
            "Rule-110 elementary species counts remain vocabulary/cap-dependent across A2/A3/A4; no reconciliation attempt to unify them (declared gauge difference).",
            "Lane-internal trajectory hashes whose canonical serialization is not fully specified in notes were marked underdetermined (2 A1 trajectory-hash checks), while row contents and per-row SHA-256 matched exactly.",
            "B3 competitive-hunt reproduction obstruction and bounded panel screen were data-crosschecked, not re-enumerated; independent evidence rests on exact catalog/growth/repair replication.",
            "Claims status 'proved' across target lanes is used for exact finite-cap certification; readers must retain the declared finite caps.",
        ],
    }
    return results


def write_outputs(results: Dict[str, Any], repo_root: Path) -> Dict[str, Any]:
    out_dir = repo_root / LANE_DIR / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.json"
    text = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    size = results_path.stat().st_size

    source_hashes = {}
    missing = []
    for rel in OWNED_FILES:
        p = repo_root / rel
        if p.exists():
            source_hashes[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        else:
            missing.append(rel)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "results_file": "data/results.json",
        "results_sha256": sha,
        "results_bytes": size,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": CAPS,
        "source_sha256": source_hashes,
        "missing_source_files": missing,
    }
    manifest_path = repo_root / LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    return {
        "results_sha256": sha,
        "results_bytes": size,
        "manifest": manifest,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    results = build_results(repo_root)
    info = write_outputs(results, repo_root)
    print(json.dumps({
        "lane": LANE,
        "results_sha256": info["results_sha256"],
        "results_bytes": info["results_bytes"],
        "checks_total": results["counts"]["checks_total"],
        "matched_total": results["counts"]["matched_total"],
        "mismatched_total": results["counts"]["mismatched_total"],
        "verdict_totals": results["counts"]["verdict_totals"],
        "missing_source_files": info["manifest"]["missing_source_files"],
    }, indent=2))


if __name__ == "__main__":
    main()
