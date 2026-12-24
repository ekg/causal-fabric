"""Tests for the Round-18 reconciliation / consistency audit lane."""

from __future__ import annotations

import ast
import json
import pathlib

from experiments.round18_reconciliation_audit import core, run_all, sections

ROOT = pathlib.Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_reconciliation_audit"


def _results() -> dict:
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def _manifest() -> dict:
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def test_owned_paths_only_and_no_banned_imports():
    """Owned modules import no banned third-party module and use no float."""
    owned = sorted(list(LANE_DIR.glob("*.py")) + [ROOT / "tests" / "test_round18_reconciliation_audit.py"])
    for path in owned:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in core.BANNED_MODULES, (path.name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                assert mod not in core.BANNED_MODULES, (path.name, node.module)
            elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {path.name}:{node.lineno}")
    hygiene = core.arithmetic_hygiene()
    assert hygiene["ok"], hygiene


def test_results_are_deterministic_and_all_checks_pass():
    first = sections.build_all()
    second = sections.build_all()
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)
    assert first["summary"]["all_checks_passed"] is True
    assert first["summary"]["failed_checks"] == []
    assert first["summary"]["check_count"] == len(first["checks"])
    committed = _results()
    assert committed["summary"]["all_checks_passed"] is True
    assert committed["summary"]["failed_checks"] == []


def test_committed_results_and_manifest_hashes():
    manifest = _manifest()
    blob = (LANE_DIR / "data" / "results.json").read_bytes()
    results = json.loads(blob.decode("utf-8"))
    import hashlib

    assert hashlib.sha256(blob).hexdigest() == manifest["results_sha256"]
    assert len(blob) == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert manifest["check_count"] == results["summary"]["check_count"]
    assert manifest["claim_count"] == len(core.load_tsv("experiments/round18_reconciliation_audit/claims.tsv"))
    assert manifest["prefix"] == "R18RECA-"


def test_claims_tsv_shape_and_prefix():
    rows = core.load_tsv("experiments/round18_reconciliation_audit/claims.tsv")
    assert len(rows) == 15
    for row in rows:
        assert row["id"].startswith("R18RECA-")
        assert row["round"] == "18"
        assert row["owner"] == "round18-reconciliation-audit"
        assert row["status"] in core.CANONICAL_STATUSES
        assert row["claim"] and row["evidence"] and row["strongest_objection"]
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids)


def test_claims_ledger_integrity():
    ledger = core.claims_ledger_audit()
    assert ledger["ok"], ledger["field_mismatches"]
    assert ledger["duplicate_ids"] == []
    assert ledger["extra_in_root"] == []
    assert ledger["missing_from_root"] == []
    assert ledger["lane_row_total"] == ledger["r18_claims"]
    assert ledger["unregistered_r18_lanes"] == []
    assert ledger["unclassified_statuses"] == []


def test_manifest_integrity_all_round18_lanes():
    integ = core.manifest_integrity_audit()
    assert integ["lane_count"] >= 42
    assert integ["results_sha256_mismatch"] == []
    assert integ["results_bytes_mismatch"] == []
    assert integ["missing_manifest"] == []
    assert integ["missing_results_file"] == []
    assert integ["claim_count_mismatch"] == []
    assert integ["hash_groups"]["source_sha256"]["mismatch"] == []
    assert integ["hash_groups"]["read_only_provenance_sha256"]["mismatch"] == []
    for key, grp in integ["hash_groups"].items():
        assert grp["entries"] >= grp["match"], key


def test_tools_registration_of_committed_lanes():
    reg = core.tools_registration_audit()
    assert reg["ok"], reg["unregistered_other_lanes"]
    assert reg["unregistered_other_lanes"] == []
    assert reg["audit_lane_row"] is not None
    # the auditor lane itself is not expected to be registered inside its own worktree
    assert reg["audit_lane_row"]["lane"] == "round18_reconciliation_audit"


def test_threshold_table_exact_values():
    rec = core.threshold_table()
    targets = [r["target"] for r in rec["rows"]]
    crossing = [r["crossing_bound_C_n"] for r in rec["rows"]]
    quad = [r["pauli_quadratic_upper_U_n"] for r in rec["rows"]]
    assert targets == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert crossing == [3, 11, 45, 181, 724, 2896, 11585, 46341]
    assert quad == [2, 9, 35, 135, 527, 2079, 8255, 32895]
    assert all(r["target_certificate"] for r in rec["rows"])
    assert all(r["crossing_bound_certificate"] for r in rec["rows"])
    assert [r["trivial_verdict"] for r in rec["rows"]] == [
        "impossible",
        "impossible",
        "impossible",
        "open",
        "open",
        "open",
        "open",
        "open",
    ]
    assert [r["pauli_verdict"] for r in rec["rows"]] == [
        "impossible",
        "impossible",
        "impossible",
        "impossible",
        "impossible",
        "open",
        "open",
        "open",
    ]
    assert rec["certified_lower_bounds"]["T_trivial_n1_to_5"] == [2, 6, 16, 36, 96]
    assert rec["certified_lower_bounds"]["T_pauli_n1_to_5"] == [2, 6, 12, 36, 72]
    assert rec["certified_lower_bounds"]["certificate_ok"] is True
    assert rec["intervals"]["T_trivial_n2"] == [6, 11]
    assert rec["intervals"]["T_pauli_n2"] == [6, 9]
    assert core.manuscript_threshold_table_check()["ok"] is True


def test_mm_windows_and_omega_certificate():
    rec = core.mm_windows()
    assert rec["consistent"] is True
    windows = rec["windows"]
    assert windows["2"] == {"lower": 2, "upper": 2}
    assert windows["3"] == {"lower": 6, "upper": 6}
    assert windows["4"] == {"lower": 9, "upper": 9}
    assert windows["5"] == {"lower": 12, "upper": 14}
    assert windows["8"] == {"lower": 21, "upper": 35}
    assert windows["16"] == {"lower": 45, "upper": 135}
    assert windows["32"] == {"lower": 93, "upper": 527}
    assert windows["64"] == {"lower": 189, "upper": 2079}
    assert core.manuscript_mm_table_check()["ok"] is True
    omega = core.omega_certificate()
    assert omega["ok"] is True
    assert omega["exact_fraction"] == "74111/31250"


def test_rule150_family_and_b4_table():
    rec = core.rule150_family()
    assert rec["failures"] == []
    assert rec["n_checked"] == 38  # n in [4,60] with 3 not dividing n
    assert core.manuscript_b4_table_check()["ok"] is True
    row64 = rec["appendix_b4_rows"]["64"]
    assert row64["rho_Q"] == 31
    assert row64["W_R_min"] == [256, 4096]
    assert row64["q_min"] == [4, 2 ** 62]


def test_layout_radius_family():
    rec = core.layout_radius_family()
    assert rec["ok"] is True
    assert rec["failures"] == []
    assert rec["sum_at_64"] == 22
    for row in rec["rows"]:
        assert row["R_star_P"] == 1
        assert row["R_star_Q"] == (row["n"] - 1) // 3


def test_eca_rule_labels_and_identities():
    rec = core.eca_rule_labels()
    assert rec["ok"] is True
    rules = rec["rule_numbers"]
    assert rules["rule_102 = c xor h"] == 102
    assert rules["rule_60 = l xor c"] == 60
    assert rules["rule_90 = l xor h"] == 90
    assert rec["identity_checks"]["P90_pow_equals_S_pow_times_P60_pow_unconditional"] is True
    assert (
        rec["identity_checks"]["P90_pow_equals_S_pow_times_P102_pow_iff_N_divides_4_2k"]
        is True
    )


def test_manuscript_structure_and_bibliography():
    rec = core.manuscript_structure_audit()
    assert rec["ok"] is True
    assert rec["malformed_doi"] == []
    assert rec["malformed_arxiv"] == []
    assert rec["duplicate_doi"] == []
    assert rec["placeholder_tokens"] == []
    assert rec["unresolved_clusters"] == []
    assert rec["bibliography_entries"] >= 25
    assert rec["statement_count"] >= 13


def test_discrepancy_register_shape_and_recommendations():
    results = _results()
    register = results["discrepancy_register"]
    assert len(register) == results["discrepancy_summary"]["total"]
    ids = [e["id"] for e in register]
    assert ids == [f"D{i:02d}" for i in range(1, len(register) + 1)]
    for entry in register:
        for key in ("id", "key", "severity", "category", "location", "observation", "recommendation"):
            assert entry[key], (entry["id"], key)
        assert entry["severity"] in ("medium", "low", "informational")
        assert entry["recommendation"] != "review"
    cats = {e["category"] for e in register}
    for expected in (
        "stale_snapshot_counts",
        "stale_mathematical_claim",
        "broken_reference",
        "claims_status_mapping",
        "manifest_integrity",
        "documentation_omission",
    ):
        assert expected in cats, expected
    keys = {e["key"] for e in register}
    assert "status_inversion_R18CAA-10" in keys
    assert "appendix_b5_round18_manuscript_audit" in keys
    assert "manuscript_nonexistent_lane_ref" in keys
    assert "manifest_owned_source_hash_stale" in keys
    assert "auditor_lane_not_registered" in keys


def test_no_mathematical_contradiction_verdict_and_prior_status():
    results = _results()
    assert results["verdict"]["mathematical_contradictions_found"] == 0
    prior = {row["id"]: row["current_status"] for row in results["prior_findings_status"]}
    assert len(prior) == 17
    assert prior["D01"].startswith("fixed")
    assert prior["D02"].startswith("partially")
    assert prior["D08"].startswith("fixed")
    assert prior["D12"].startswith("fixed")
    assert prior["D15"].startswith("open")
    assert prior["D17"].startswith("fixed")


def test_results_source_hashes_recorded_for_docs_and_tools():
    results = _results()
    targets = results["parameters"]["read_only_targets"]
    for doc in core.DOCS:
        assert targets["documents_sha256"][doc] == core.sha256_file(doc)
    assert targets["claims_sha256"] == core.sha256_file("claims.tsv")
    for rel in ("tools/build_claims.py", "tools/reproduce.sh", "tools/verify_manifests.py"):
        assert targets["tools_sha256"][rel] == core.sha256_file(rel)
    assert results["startup_provenance"]["web_search_response_ids"]
    assert results["startup_provenance"]["fetch_content_response_ids"]
    assert len(results["startup_provenance"]["primary_checks"]) == 3


def test_runner_writes_identical_bytes(tmp_path):
    import hashlib

    before = (LANE_DIR / "data" / "results.json").read_bytes()
    run_all.main()
    after = (LANE_DIR / "data" / "results.json").read_bytes()
    assert hashlib.sha256(before).hexdigest() == hashlib.sha256(after).hexdigest()
