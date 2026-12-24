"""Tests for the Round-19 R19CAUD independent core audit lane."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round19_core_audit import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round19_core_audit"
OWNED_MODULES = [
    LANE / "__init__.py",
    LANE / "core.py",
    LANE / "sections.py",
    LANE / "run_all.py",
    Path(__file__).resolve(),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def test_no_float_literals_or_banned_imports():
    banned = {
        "numpy",
        "scipy",
        "random",
        "time",
        "datetime",
        "statistics",
        "decimal",
        "mpmath",
        "sympy",
        "pandas",
        "torch",
    }
    for path in OWNED_MODULES:
        tree = ast.parse(path.read_text(), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError("float literal in %s" % path)
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in banned, "banned import %s in %s" % (alias.name, path)
                    if alias.name.startswith("experiments"):
                        raise AssertionError("package import in %s" % path)
            if isinstance(node, ast.ImportFrom):
                if node.module:
                    root = node.module.split(".")[0]
                    assert root not in banned, "banned import %s in %s" % (node.module, path)
                    if node.module.startswith("experiments.round19_") and "round19_core_audit" not in node.module:
                        raise AssertionError("sibling lane import %s in %s" % (node.module, path))


def test_no_sibling_import_text():
    for path in [LANE / "core.py", LANE / "sections.py", LANE / "run_all.py", Path(__file__).resolve()]:
        text = path.read_text()
        for lane in ("round19_foundation", "round19_distinctions", "round19_gap", "round19_algebra", "round19_prior_art"):
            assert ("import " + lane) not in text
            assert ("from experiments." + lane) not in text


def test_core_checks_all_pass():
    checks = core.run_all_checks()
    assert len(checks) == 9
    assert all(c["passed"] for c in checks)


def test_local_factorization_counts():
    rows = core.check_local_factorization()["rows"]
    assert [(r["single_pairs_total"], r["single_pairs_predicted_true"]) for r in rows] == [
        (4, 3),
        (25, 12),
        (225, 60),
    ]
    assert [(r["joint_triples_total"], r["joint_triples_predicted_true"]) for r in rows] == [
        (8, 7),
        (125, 94),
        (3375, 2188),
    ]
    assert [r["empty_input_compatible_outputs"] for r in rows] == [1, 1, 1]
    assert all(r["single_mismatches"] == 0 and r["joint_mismatches"] == 0 for r in rows)


def test_solver_recomputes_declared_networks():
    r = core.check_global_realization_and_solver()
    assert r["passed"]
    res = r["results"]
    assert res["broadcast_n3_cap2"]["feasible"] is False
    assert res["broadcast_n3_cap3"]["min_total_classes"] == 3
    assert res["broadcast_n3_cap3"]["feasible_assignments"] == 1
    assert res["two_source_n4_caps_2_2_4"]["feasible_assignments"] == 6
    assert res["two_source_n4_caps_2_2_4"]["min_total_classes"] == 8
    assert res["diamond_n3_injective"]["min_total_classes"] == 10
    assert res["chain2_n3_injective"]["min_total_classes"] == 6


def test_gap_and_gadget_values():
    r = core.check_gap_tractable_and_counterexample()
    assert r["passed"]
    n = r["networks"]
    assert [n["chain_L1"]["min_product"], n["chain_L2"]["min_product"], n["chain_L3"]["min_product"]] == [4, 16, 64]
    assert n["tree_2leaves"]["r1_bits"] == "3" and n["tree_2leaves"]["r1_dmb_bits"] == "4"
    assert n["diamond_identity_kernel"]["min_product"] == 16 and n["diamond_identity_kernel"]["r1_bits"] == "4"
    ce = r["minimal_structural_counterexample"]
    assert ce["feasible_tuples_total"] == 1039
    assert ce["feasible_tuples_with_product_at_most_4"] == 0
    assert ce["min_product"] == 8
    assert ce["r1_bits"] == "2" and ce["r1_dmb_bits"] == "2"


def test_G_star_and_unbounded_products():
    r = core.check_gap_gadget_additivity()
    assert r["passed"]
    g = r["G_star"]
    assert g["min_realizable_product"] == 2048
    assert g["optimal_profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert g["r4_star_product_q2_to_4"] == 1458
    assert g["r4_star_product_q1_to_4"] == 1458
    assert g["collision_bound_product"] == 2048
    assert g["combined_bound_product"] == 2048
    assert g["distinct_only_historical"]["min_realizable_product"] == 2916
    assert g["gap_vs_r4_star_ratio"] == "1024/729"
    assert [row["gap_ratio"] for row in r["product_rows"]] == ["1", "1", "1"]
    assert [row["historical_gap_bits"] for row in r["historical_distinct_only_rows"]] == [1, 2, 3]
    assert r["additivity_bruteforce"]["product_min_product"] == 4
    assert r["naive_joint_averaging"]["naive_amgm_product"] == "800704476782743824084831595134976/297558232675799463481"


def test_algebra_witnesses():
    r = core.check_algebra()
    assert r["passed"]
    lf = r["linear_factorization_F2"]
    assert lf["pairs_checked"] == 320 and lf["five_conditions_agreement"] == 320
    assert lf["factor_exists_true_pairs"] == lf["constructed_factor_verified"]
    ig = r["ingleton_8point_witness"]
    assert ig["lhs_product"] == 2592 and ig["rhs_product"] == 2500
    assert ig["violates_ingleton"] is True
    u = r["U_2_4_representability"]
    assert u["F2_pairwise_independent_quadruples"] == 0
    assert u["F3_representable"] and u["Q_representable"]
    assert r["non_submodularity_8point"]["c12_times_c13"] == 20
    assert r["non_submodularity_8point"]["c123_times_c1"] == 21


def test_static_audit_checks_pass():
    checks = sections.all_static_checks()
    assert len(checks) == 5
    for c in checks:
        assert c["passed"], c["name"]


def test_manifest_hashes_self_consistent():
    manifest = json.loads((LANE / "manifest.json").read_text())
    results_path = LANE / manifest["results_file"]
    assert sha256_file(results_path) == manifest["results_sha256"]
    for rel, want in manifest["source_sha256"].items():
        assert sha256_file(ROOT / rel) == want, rel
    assert manifest["lane"] == "round19_core_audit"
    assert manifest["owner"] == "round19-core-audit"
    assert manifest["prefix"] == "R19CAUD-"
    assert manifest["round"] == 19
    assert manifest["all_checks_passed"] is True


def test_results_summary_and_ledgers():
    results = json.loads((LANE / "data/results.json").read_text())
    assert results["summary"]["all_checks_passed"] is True
    assert results["summary"]["check_count"] == 14
    assert results["summary"]["checks_passed"] == 14
    verdicts = results["verdict_ledger"]
    assert len(verdicts) == 47
    assert all(v["verdict"] in {"confirmed", "qualified", "refuted", "open"} for v in verdicts)
    assert results["summary"]["verdict_counts"] == {"confirmed": 32, "qualified": 8, "refuted": 4, "open": 3}
    disc = results["discrepancy_register"]
    assert [d["id"] for d in disc] == ["D-0%d" % i for i in range(1, 10)]
    assert all(d["severity"] in {"moderate", "minor", "informational"} for d in disc)
    assert all(d["remediation"] for d in disc)
    hist = results["historical_findings_preserved"]
    assert hist["prior_art_findings"] and hist["required_coordinator_revisions"]
    assert results["residual_risks"]


def test_claims_schema_prefix_owner():
    rows = list(csv.DictReader((LANE / "claims.tsv").open(), delimiter="\t"))
    assert len(rows) == 12
    assert [r["id"] for r in rows] == ["R19CAUD-%02d" % i for i in range(1, 13)]
    assert all(r["owner"] == "round19-core-audit" for r in rows)
    assert all(r["round"] == "19" for r in rows)
    assert all(r["claim"].strip() and r["evidence"].strip() for r in rows)


def test_verdicts_and_discrepancies_cover_audited_lanes():
    verdicts = {v["id"]: v for v in sections.verdict_ledger()}
    for cid in [
        "R19FND-02",
        "R19FND-03",
        "R19DIST-03",
        "R19DIST-08",
        "R19DIST-10",
        "R19GAP-06",
        "R19GAP-13",
        "R19GAP-14",
        "R19GAP-15",
        "R19GAP-16",
        "R19ALG-02",
        "R19ALG-06",
        "R19AUD-13",
    ]:
        assert cid in verdicts
        assert verdicts[cid]["verdict"] in {"confirmed", "qualified"}
    disc = {d["id"]: d for d in sections.discrepancy_register()}
    for did in ["D-01", "D-02", "D-03", "D-04", "D-05", "D-06"]:
        assert did in disc and disc[did]["remediation"]
