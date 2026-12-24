"""Runner for lane ``round18_heterodox8`` (Round-18 adversarial audit lane).

Commands
--------
python3 -m experiments.round18_heterodox8.run_all
python3 -m pytest -q tests/test_round18_heterodox8.py

Writes ``data/results.json`` (canonical, sorted keys, no floats) and
``manifest.json`` (lane metadata, caps, SHA-256 of results and owned sources).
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
    "audited_lanes": list(core.TARGET_LANES),
    "mm_catalogue_formats": 216,
    "mm_cell_ansatz_subsets_3x5": 6435,
    "coherent_targets_n_max": 12,
    "coherent_crossing_dp_n_max": 8,
    "coherent_character_caps_N_max": 256,
    "ca_nonlinear_exhaustive_rules": 65812,
    "ca_nonlinear_symmetric_W_max": 6,
    "ca_nonlinear_threshold_W_max": 10,
    "ca_nonlinear_power_window_max": 10,
    "ca_higherdim_dp_vectors": 25,
    "ca_higherdim_aut_census_tori": [[2, 2, 2], [2, 2, 4], [2, 3, 3]],
    "ca_higherdim_sampled_cuts_N20": 820,
    "ca_higherdim_volume_masks": 399,
    "group_lp_groups": 17,
    "group_pair_lp_n2_sides": 134,
    "spectral_four_party_records": 6,
    "note": "all audit recomputations are bounded exact certificates; no bounded scan is promoted to an unbound theorem",
}


def _own_files():
    base = os.path.dirname(os.path.abspath(__file__))
    files = [os.path.join(base, name) for name in
             ("__init__.py", "core.py", "sections.py", "run_all.py")]
    files.append(os.path.join(base, "notes.md"))
    files.append(os.path.join(base, "claims.tsv"))
    files.append(os.path.join(core.REPO_ROOT, "tests", "test_round18_heterodox8.py"))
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

    schema = core.audit_schema_and_manifests()
    c02 = dict(schema)

    claims = sections.audit_claims_and_integration()
    c03 = dict(claims)

    mm = core.audit_mm_windows6()
    cb = core.audit_coherent_bounds5()
    cn = core.audit_ca_nonlinear4()
    hd = core.audit_ca_higherdim()
    gr = core.audit_group_restriction3()
    sng = core.audit_spectral_no_go3()

    verdicts = sections.verdict_ledger()
    discrepancies = sections.discrepancy_register()
    opens = sections.open_ledger()
    risks = sections.residual_risks()

    allowed_verdicts = {"confirmed", "qualified", "refuted", "open"}
    allowed_severity = {"medium", "low", "informational"}
    v_ids = [v["id"] for v in verdicts]
    d_ids = [d["id"] for d in discrepancies]
    verdict_targets = sorted(set(v["target"] for v in verdicts))
    c10 = {
        "ok": (len(set(v_ids)) == len(v_ids)
               and all(v["verdict"] in allowed_verdicts for v in verdicts)
               and all(d["severity"] in allowed_severity for d in discrepancies)
               and len(set(d_ids)) == len(d_ids)
               and all(lane in verdict_targets for lane in core.TARGET_LANES)
               and any(v["verdict"] == "refuted" for v in verdicts)
               and any(d["id"] == "D01" for d in discrepancies)),
        "verdict_count": len(verdicts),
        "verdict_tally": {k: sum(1 for v in verdicts if v["verdict"] == k)
                          for k in sorted(allowed_verdicts)},
        "discrepancy_count": len(discrepancies),
        "discrepancy_tally": {k: sum(1 for d in discrepancies if d["severity"] == k)
                              for k in sorted(allowed_severity)},
        "verdict_targets": verdict_targets,
        "refuted_verdicts": [v["id"] for v in verdicts if v["verdict"] == "refuted"],
        "qualified_verdicts": [v["id"] for v in verdicts if v["verdict"] == "qualified"],
    }

    c11 = {
        "ok": (len(opens) >= 8 and len(risks) >= 3
               and any(entry["status"] == "open" for entry in opens)
               and all("status" in entry for entry in opens)),
        "open_items": len(opens),
        "residual_risk_items": len(risks),
        "check_count": 11,
    }

    checks = {
        "C01_hygiene_and_contract": c01,
        "C02_manifests_hashes_and_schema": c02,
        "C03_claims_status_scope_and_root_integration": c03,
        "C04_mm_windows6_recomputation": mm,
        "C05_coherent_bounds5_recomputation": cb,
        "C06_ca_nonlinear4_recomputation": cn,
        "C07_ca_higherdim_recomputation": hd,
        "C08_group_restriction3_recomputation": gr,
        "C09_spectral_no_go3_recomputation": sng,
        "C10_verdict_ledger_and_discrepancy_register": c10,
        "C11_open_ledger_and_residual_risks": c11,
    }
    failed = [name for name, val in checks.items() if not val.get("ok")]
    results = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "command": "python3 -m experiments.round18_heterodox8.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_heterodox8.py",
        "caps": CAPS,
        "check_count": len(checks),
        "checks_passed": len(checks) - len(failed),
        "failed_checks": failed,
        "all_checks_passed": not failed,
        "checks": checks,
        "verdict_ledger": verdicts,
        "discrepancy_register": discrepancies,
        "open_ledger": opens,
        "residual_risks": risks,
        "remediation_verification": claims.get("remediation_verification", {}),
        "literature_checks": {
            "web_search_response_id": "my15270bbig1un",
            "CHL19_arxiv_1911.07981": "confirmed: border rank of M_3 >= 17 (implies rank >= 17); consistent with R18MW6-08 lower bound 17",
            "VZ26_arxiv_2611.34664": "resolves: 'The asymptotic spectrum of tensors is connected' (Vrana-Zuiddam); unrefereed v1 preprint as declared by spectral_no_go3",
            "BEAURKARI2020": "confirmed: LIPIcs MFCS 2020 vol. 170 Art. No. 12, DOI 10.4230/LIPIcs.MFCS.2020.12; theorem numbers in R18CAHD-11 not re-derived in-lane",
        },
        "novelty_and_scope": {
            "no_priority_claim": True,
            "no_new_theorem_claimed_by_this_audit": True,
            "audit_scope": "independent exact recomputation, schema/hash checks, claim/scope consistency, verdict and discrepancy ledger",
        },
    }

    results_path = os.path.join(base, "data", "results.json")
    os.makedirs(os.path.dirname(results_path), exist_ok=True)
    payload = json.dumps(results, sort_keys=True, indent=1) + "\n"
    with open(results_path, "w", encoding="utf-8") as handle:
        handle.write(payload)

    # manifest
    claim_header, claim_rows = core.load_tsv(os.path.join(base, "claims.tsv"))
    source_hashes = {}
    for path in _own_files():
        if os.path.exists(path):
            rel = os.path.relpath(path, core.REPO_ROOT)
            source_hashes[rel] = core.sha256_file(path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "command": "python3 -m experiments.round18_heterodox8.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_heterodox8.py",
        "results_file": "data/results.json",
        "results_sha256": core.sha256_file(results_path),
        "results_bytes": os.path.getsize(results_path),
        "claim_count": len(claim_rows),
        "check_count": len(checks),
        "checks_passed": len(checks) - len(failed),
        "all_checks_passed": not failed,
        "failed_checks": failed,
        "caps": CAPS,
        "audited_lanes": list(core.TARGET_LANES),
        "source_sha256": source_hashes,
        "exact_arithmetic": "int / fractions.Fraction / GF(2) bit masks; no floats, no RNG, no clock, no third-party or sibling import",
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
        "runtime_note": "no wall-clock value recorded",
    }
    manifest_path = os.path.join(base, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(manifest, sort_keys=True, indent=1) + "\n")

    print("lane %s: %d/%d checks passed" % (LANE, len(checks) - len(failed), len(checks)))
    for name, val in checks.items():
        print("  %-50s %s" % (name, "PASS" if val.get("ok") else "FAIL"))
    if failed:
        print("FAILED: %s" % ", ".join(failed))
    return 0 if not failed else 1


def main():
    raise SystemExit(run())


if __name__ == "__main__":
    main()
