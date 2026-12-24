"""Runner for lane ``round18_heterodox9`` (final adversarial completion audit).

Commands
--------
python3 -m experiments.round18_heterodox9.run_all
python3 -m pytest -q tests/test_round18_heterodox9.py

Writes ``data/results.json`` (canonical sorted keys, no floats) and
``manifest.json`` (lane metadata, caps, hashes of results and owned sources).
"""

from __future__ import annotations

import json
import os

from . import core, sections

LANE = core.LANE
OWNER = core.OWNER
PREFIX = core.PREFIX
ROUND = core.ROUND

CAPS = {
    "audited_target_manifests_excluding_own_lane": 82,
    "audit_target_claims_total": 5106,
    "audit_target_r18_claims": 1096,
    "expected_verify_manifests_round18_hashes": 529,
    "pauli_lemma2_F2_assignments": 729,
    "m2_index_triples": 64,
    "m344_contraction_entries": 512,
    "coherent_targets_n_max": 12,
    "group_I8_inclusion_exclusion_subsets": 256,
    "group_I8_matrix_size": 8,
    "eca_rule_qmin_rules": 7,
    "rule150_n_values": [5, 7, 8],
    "code_duality_N_values": [4, 8],
    "code_duality_N4_cuts": 256,
    "code_duality_N8_cuts_size_le_2": 137,
    "repro_log": "/tmp/repro_final_r18_3.log (read as text if present)",
    "note": "all audit recomputations are bounded exact certificates; no bounded scan is promoted to an unbound theorem",
}


def _own_files():
    base = os.path.dirname(os.path.abspath(__file__))
    files = [os.path.join(base, name) for name in
             ("__init__.py", "core.py", "sections.py", "run_all.py")]
    files.append(os.path.join(base, "notes.md"))
    files.append(os.path.join(base, "claims.tsv"))
    files.append(os.path.join(core.REPO_ROOT, "tests", "test_round18_heterodox9.py"))
    return files


def run():
    base = os.path.dirname(os.path.abspath(__file__))
    hygiene_files = [os.path.join(base, n) for n in
                     ("__init__.py", "core.py", "sections.py", "run_all.py")]
    findings = core.static_hygiene(hygiene_files)
    c01 = {
        "ok": not findings,
        "ast_findings": findings,
        "modules_scanned": [os.path.basename(p) for p in hygiene_files],
        "exact_arithmetic": "int / fractions.Fraction / GF(2) bit masks only",
        "reads_committed_lanes_as_text_only": True,
        "sibling_imports": 0,
    }
    c02 = dict(core.audit_snapshot_and_stale())
    c03 = dict(core.audit_manifests_hashes_schema())
    c04 = dict(core.audit_d01_d08_remediation())
    c05 = dict(core.audit_refutation_consistency())
    c06 = dict(core.audit_pauli_m2_344_coherent())
    c07 = dict(core.audit_group_restriction_I8())
    c08 = dict(core.audit_ca_and_code_duality())
    c09 = dict(core.audit_manuscript_structure())
    ctx = {
        "C02_snapshot_stale_historical": c02,
        "C03_manifests_hashes_schema_root": c03,
        "C04_heterodox8_d01_d08_remediation": c04,
        "C05_refutation_consistency": c05,
        "C06_independent_certificates": c06,
        "C07_group_restriction_I8": c07,
        "C08_ca_memory_and_code_duality": c08,
        "C09_manuscript_structure": c09,
    }
    vled = sections.verdict_ledger(ctx)
    dreg = sections.discrepancy_register(ctx)
    opens = sections.open_ledger(ctx)
    risks = sections.residual_risks(ctx)
    c10 = {"ok": vled["ok"], "verdict_count": len(vled["verdicts"]),
           "verdict_tally": vled["tally"]}
    c11 = {"ok": (dreg["ok"] and opens["ok"] and risks["ok"]
                  and len(opens["items"]) >= 5 and len(risks["risks"]) >= 3),
           "discrepancy_count": len(dreg["discrepancies"]),
           "discrepancy_tally": dreg["tally"],
           "open_items": len(opens["items"]),
           "residual_risk_items": len(risks["risks"])}
    checks = {
        "C01_hygiene_and_contract": c01,
        "C02_snapshot_stale_historical": c02,
        "C03_manifests_hashes_schema_root": c03,
        "C04_heterodox8_d01_d08_remediation": c04,
        "C05_refutation_consistency": c05,
        "C06_independent_certificates": c06,
        "C07_group_restriction_I8": c07,
        "C08_ca_memory_and_code_duality": c08,
        "C09_manuscript_structure": c09,
        "C10_verdict_ledger": c10,
        "C11_discrepancy_open_residual": c11,
    }
    failed = [name for name, val in checks.items() if not val.get("ok")]
    results = {
        "lane": LANE, "owner": OWNER, "prefix": PREFIX, "round": ROUND,
        "command": "python3 -m experiments.round18_heterodox9.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_heterodox9.py",
        "caps": CAPS,
        "check_count": len(checks),
        "checks_passed": len(checks) - len(failed),
        "failed_checks": failed,
        "all_checks_passed": not failed,
        "checks": checks,
        "verdict_ledger": vled["verdicts"],
        "verdict_tally": vled["tally"],
        "discrepancy_register": dreg["discrepancies"],
        "discrepancy_tally": dreg["tally"],
        "open_ledger": opens["items"],
        "residual_risks": risks["risks"],
        "audit_scope": {
            "base_commit": "c47b42a",
            "integrated_head_snapshot": "5,106 claims; 1,096 R18 (791/198/75/32); 82 R18 manifests; 529 hashes; 4,260 tests/337 files; Lake 65 jobs",
            "no_root_or_sibling_edits": True,
            "no_new_theorem_claimed_by_this_audit": True,
            "no_priority_or_novelty_claim": True,
            "literature": "no new primary fetch required; provenance checked against committed citations/versions in siblings and manuscript",
        },
    }
    results_path = os.path.join(base, "data", "results.json")
    os.makedirs(os.path.dirname(results_path), exist_ok=True)
    with open(results_path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(results, sort_keys=True, indent=1) + "\n")
    _, claim_rows = core.load_tsv(os.path.join(base, "claims.tsv"))
    source_hashes = {}
    for path in _own_files():
        if os.path.exists(path):
            source_hashes[os.path.relpath(path, core.REPO_ROOT)] = core.sha256_file(path)
    manifest = {
        "lane": LANE, "owner": OWNER, "prefix": PREFIX, "round": ROUND,
        "command": "python3 -m experiments.round18_heterodox9.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_heterodox9.py",
        "results_file": "data/results.json",
        "results_sha256": core.sha256_file(results_path),
        "results_bytes": os.path.getsize(results_path),
        "claim_count": len(claim_rows),
        "check_count": len(checks),
        "checks_passed": len(checks) - len(failed),
        "all_checks_passed": not failed,
        "failed_checks": failed,
        "caps": CAPS,
        "source_sha256": source_hashes,
        "exact_arithmetic": "int / fractions.Fraction / GF(2) bit masks; no floats, no RNG, no clock, no third-party or sibling import",
        "no_floating_point": True, "no_randomness": True, "no_sibling_imports": True,
        "runtime_note": "no wall-clock value recorded",
    }
    with open(os.path.join(base, "manifest.json"), "w", encoding="utf-8") as handle:
        handle.write(json.dumps(manifest, sort_keys=True, indent=1) + "\n")
    print("lane %s: %d/%d checks passed" % (LANE, len(checks) - len(failed), len(checks)))
    for name, val in checks.items():
        print("  %-48s %s" % (name, "PASS" if val.get("ok") else "FAIL"))
    if failed:
        print("FAILED: %s" % ", ".join(failed))
    return 0 if not failed else 1


def main():
    raise SystemExit(run())


if __name__ == "__main__":
    main()
