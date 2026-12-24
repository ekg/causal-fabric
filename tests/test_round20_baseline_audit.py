"""Tests for the Round-20 baseline-repair audit lane ``round20_baseline_audit``."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round20_baseline_audit import core, sections, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round20_baseline_audit"
TEST_PATH = Path(__file__).resolve()
OWNED_MODULES = [
    LANE / "__init__.py",
    LANE / "core.py",
    LANE / "sections.py",
    LANE / "run_all.py",
    TEST_PATH,
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_results():
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


def load_manifest():
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def walk_no_float(obj, path=""):
    assert not isinstance(obj, float), "float value at %s" % path
    if isinstance(obj, dict):
        for key, value in obj.items():
            walk_no_float(value, path + "/" + str(key))
    elif isinstance(obj, list):
        for idx, value in enumerate(obj):
            walk_no_float(value, path + "/%d" % idx)


# ---------------------------------------------------------------------------
# hygiene and ownership
# ---------------------------------------------------------------------------


def test_no_float_literals_or_banned_imports():
    banned = {
        "numpy", "scipy", "random", "time", "datetime", "statistics",
        "decimal", "sympy", "pandas", "torch",
    }
    for path in OWNED_MODULES:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError("float literal in %s" % path)
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in banned, (path.name, alias.name)
                    if alias.name.startswith("experiments."):
                        assert alias.name.startswith(
                            "experiments.round20_baseline_audit"
                        ), "sibling import %s in %s" % (alias.name, path)
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                root = module.split(".")[0]
                assert root not in banned, (path.name, module)
                if module.startswith("experiments."):
                    assert module.startswith(
                        "experiments.round20_baseline_audit"
                    ), "sibling import %s in %s" % (module, path)
    # core.py must not need subprocess or process execution
    core_text = (LANE / "core.py").read_text(encoding="utf-8")
    assert "subprocess" not in core_text
    assert "float(" not in core_text


def test_core_has_no_sibling_lane_text_import():
    text = (LANE / "core.py").read_text(encoding="utf-8")
    for sibling in (
        "round19_gap", "round19_core_audit", "round19_foundation",
        "round18_ca_composition4", "round18_cellular_spacetime_paper_audit",
    ):
        assert ("from experiments." + sibling) not in text
        assert ("import " + sibling) not in text


# ---------------------------------------------------------------------------
# independent exact mathematics
# ---------------------------------------------------------------------------


def test_repeated_discrete_witness_and_multiset_enumeration():
    witness = core.repeated_discrete_witness()
    assert witness["passed"] is True
    assert witness["witness_strings"] == [
        "0011", "0101", "0110", "0123", "0123", "0123", "0123"
    ]
    assert witness["product"] == 2048
    assert witness["profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert witness["pairwise_meets_discrete"] is True
    assert witness["pairs_checked"] == 21
    assert witness["repeated_discrete_copies"] == 4

    multiset = core.partition_multiset_audit()
    assert multiset["passed"] is True
    assert multiset["bell_4"] == 15
    m7 = multiset["message_model_rows"][-1]
    assert m7["m"] == 7
    assert m7["scanned_multisets"] == 116280
    assert m7["min_product"] == 2048
    assert m7["optimal_multiset_count"] == 1
    assert m7["one_optimal_profile"] == [2, 2, 2, 4, 4, 4, 4]
    distinct = multiset["distinct_only_variant"]["rows"][0]
    assert distinct["scanned_subsets"] == 6435
    assert distinct["min_product"] == 2916
    assert distinct["optimal_set_count"] == 1
    assert distinct["one_optimal_profile"] == [3, 3, 3, 3, 3, 3, 4]
    constants = multiset["constant_semantics"]
    assert constants["constant_with_discrete"] is True
    assert constants["constant_with_any_nondiscrete"] is False
    assert constants["constant_plus_discrete_profile_feasible"] is True
    assert constants["constant_plus_discrete_profile_product"] == 4096
    # n=4 exact rows m=2..7
    assert [r["min_product"] for r in multiset["message_model_rows"]] == [
        4, 8, 32, 128, 512, 2048
    ]


def test_collision_bound_r4_star_and_log2_ceiling_distinction():
    r = core.collision_and_r4_audit()
    assert r["passed"] is True
    assert r["collision_min_a"] == {"1": 6, "2": 2, "3": 1, "4": 0}
    assert r["collision_formula_a"] == {"1": 6, "2": 2, "3": 1, "4": 0}
    assert r["witness_collision_sum"] == 6
    assert r["product_square_lower_bound"] == 2 ** 22 == 4194304
    assert r["product_lower_bound"] == 2048
    assert r["collision_bound_qmin1"]["min_product"] == 2048
    assert r["collision_bound_qmin1"]["min_profiles"] == [[2, 2, 2, 4, 4, 4, 4]]
    assert r["r4_star_qmin1"]["min_product"] == 1458
    assert r["r4_star_qmin2"]["min_product"] == 1458
    assert r["r4_star_qmin1"]["min_profiles"] == [[2, 3, 3, 3, 3, 3, 3]]
    assert r["r4_star_qmin2"]["min_profiles"] == [[2, 3, 3, 3, 3, 3, 3]]
    assert r["historical_q2_profiles_at_or_below_1458"] == 16
    assert r["constant_profile_r4_product"] == 4096
    assert r["combined_bound_product"] == 2048
    assert r["combined_equals_optimum"] is True

    ratio = core.log2_and_ceiling_audit()
    assert ratio["passed"] is True
    assert ratio["exact_ratio_corrected_over_r4"] == "1024/729"
    assert ratio["ratio_is_power_of_two"] is False
    assert ratio["exact_bracket"]["lower_checked_by_integer_powers"] is True
    assert ratio["exact_bracket"]["upper_checked_by_integer_powers"] is True
    costs = ratio["profile_costs"]
    assert costs["corrected_2048"]["ceiling_bit_sum"] == 11
    assert costs["r4_star_1458"]["ceiling_bit_sum"] == 13
    assert costs["historical_distinct_2916"]["ceiling_bit_sum"] == 14
    assert costs["r4_star_1458"]["floor_log2_product"] == 10
    assert costs["r4_star_1458"]["ceil_log2_product"] == 11
    assert ratio["ceiling_bit_gap_corrected_minus_r4"] == -2
    assert ratio["ceiling_bit_gap_distinct_minus_r4"] == 1
    assert ratio["historical_bits_ratio"] == "2"


def test_independent_pairwise_table_all_rows():
    t = core.pairwise_table_audit()
    assert t["passed"] is True
    assert t["row_count"] == 22
    assert t["positive_gap_vs_combined_rows"] == []
    assert t["positive_gap_vs_r4_star_only_count"] == 12
    assert t["n4_rows_match_multiset_enumeration"] is True
    rows = {(r["n"], r["m"]): r for r in t["rows"]}
    expected = {
        (4, 2): 4, (4, 3): 8, (4, 4): 32, (4, 5): 128, (4, 6): 512, (4, 7): 2048,
        (5, 2): 5, (5, 3): 18, (5, 4): 54, (5, 5): 243, (5, 6): 1215,
        (5, 7): 6075, (5, 8): 30375, (5, 9): 151875, (5, 10): 759375,
        (5, 11): 3796875, (6, 2): 6, (6, 3): 18, (6, 4): 54, (6, 5): 243,
        (6, 6): 1458, (6, 7): 8748,
    }
    assert {k: rows[k]["realizable_product"] for k in expected} == expected
    for key, value in expected.items():
        assert rows[key]["combined_bound_product"] == value
        assert rows[key]["exact_equals_combined"] is True
        assert rows[key]["positive_gap_vs_combined"] is False
    assert rows[(4, 7)]["realizable_class_profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert rows[(4, 7)]["r4_star_qmin1_product"] == 1458
    assert rows[(4, 7)]["gap_vs_r4_star_ratio"] == "1024/729"
    assert rows[(5, 2)]["r4_star_qmin1_product"] == 5
    assert rows[(5, 2)]["r4_star_qmin2_product"] == 6
    assert rows[(5, 2)]["r4_star_qmin1_vs_qmin2_differ"] is True


def test_product_additivity_audit():
    a = core.product_additivity_audit()
    assert a["passed"] is True
    brute = a["bruteforce"]
    assert brute["single_gadget"]["min_product"] == 2
    assert brute["single_gadget"]["feasible_assignments"] == 3
    assert brute["single_gadget"]["enumeration_size"] == 4
    assert brute["product_gadget"]["min_product"] == 4
    assert brute["product_gadget"]["feasible_assignments"] == 21316
    assert brute["product_gadget"]["enumeration_size"] == 50625
    assert a["additivity_holds_on_tiny_product"] is True
    assert [r["gap_ratio"] for r in a["corrected_product_rows"]] == ["1", "1", "1"]
    assert [r["gap_bits"] for r in a["corrected_product_rows"]] == [0, 0, 0]
    assert [r["historical_gap_bits"] for r in a["historical_distinct_only_rows"]] == [1, 2, 3]
    assert all(r["exact_ratio_is_two_to_t"] for r in a["historical_distinct_only_rows"])
    naive = a["naive_joint_averaging"]
    assert naive["product"] == "800704476782743824084831595134976/297558232675799463481"
    assert naive["matches_declared_fraction"] is True
    assert naive["exceeds_realizable_2048_squared"] is True


def test_round18_prop61_thm62_numeric_recomputation():
    ca = core.round18_ca_audit()
    assert ca["passed"] is True
    assert ca["order_recurrence_ok"] is True
    assert len(ca["order_rows"]) == 28
    assert ca["order_max_d"] == 29127
    assert ca["bfs_ok"] is True
    assert len(ca["bfs_rows"]) == 9
    assert ca["tau_ok"] is True
    assert ca["composition_ok"] is True
    assert ca["weight7_ok"] is True
    assert len(ca["weight7_rows"]) == 7
    assert ca["layout_ok"] is True
    assert len(ca["layout_rows"]) == 4
    assert all(r["weight_product"] == 7 for r in ca["weight7_rows"])
    for row in ca["weight7_rows"]:
        expect = row["n"] // 4 + 1 if row["n"] % 8 == 0 else row["n"] // 4 + 2
        assert row["product_r_circ"] == expect
        assert row["product_r_tw"] == expect
    for row in ca["layout_rows"]:
        assert row["twist_argmin_matches"] is True
        assert row["layouts_disjoint"] is True
        assert row["omega_tw"] == 3 * row["n"]


def test_core_checks_all_pass():
    checks = core.run_all_checks()
    assert len(checks) == 7
    assert all(c["passed"] for c in checks)


# ---------------------------------------------------------------------------
# static baseline audit checks
# ---------------------------------------------------------------------------


def test_static_checks_all_pass_and_findings():
    checks = sections.all_static_checks()
    assert len(checks) == 6
    by_name = {c["name"]: c for c in checks}
    assert all(c["passed"] for c in checks)

    compat = by_name["compatibility_bug_scan_irreflexive_simple_clique_strict_index_reflexive"]
    assert compat["live_compatibility_bugs_found"] == []
    assert len(compat["residual_sites"]) == 2
    assert all(r["call_sites_found"] == 0 for r in compat["residual_sites"]
               if r["symbol"] == "_orthogonality_graph")
    assert compat["reflexive_guards"]["gap_include_self_guarded"] is True

    stale = by_name["stale_2916_1458_unbounded_claim_scan"]
    assert stale["stale_root_claim_count"] == 7
    assert sorted(stale["stale_root_files"]) == sorted(sections.STALE_ROOT_DOCS)
    assert stale["manuscript_typo_lines"] == [432, 466]
    assert stale["unqualified_2916_outside_root_docs"] == []
    assert any(h["file"].endswith("round19_manuscript_audit/sections.py")
               for h in stale["arithmetic_typo_hits"])

    hist = by_name["historical_refuted_ledger_preservation"]
    assert hist["root_refuted_ids"] == ["R19GAP-07", "R19GAP-08", "R19GAP-09", "R19GAP-11"]
    assert hist["lane_refuted_ids"] == hist["root_refuted_ids"]
    assert hist["R19GAP_10_proved_not_refuted"] is True
    assert any("R19GAP-10" in item for item in hist["inconsistencies"])
    assert any("2·3^6" in item for item in hist["inconsistencies"])

    r18 = by_name["round18_prop61_thm62_repair_audit"]
    assert all(r18["repair_presence"].values())
    assert all(r18["remediation_verification_flags"].values())
    assert r18["numeric_recomputation_passed"] is True
    stale_labels = {item["id"] for item in r18["stale_verdict_label_findings"]}
    assert "V20" in stale_labels and "V21" in stale_labels

    consistency = by_name["baseline_repair_stored_results_consistency"]
    assert consistency["mismatch_count"] == 0
    assert consistency["baseline_pairwise_rows_checked"] == 22


# ---------------------------------------------------------------------------
# stored results, manifest, claims and determinism
# ---------------------------------------------------------------------------


def test_stored_results_schema_and_no_floats():
    results = load_results()
    manifest = load_manifest()
    assert results["lane"] == "round20_baseline_audit"
    assert results["owner"] == "round20-baseline-audit"
    assert results["round"] == 20
    assert results["prefix"] == "R20BAUD-"
    assert results["command"] == "python3 -m experiments.round20_baseline_audit.run_all"
    assert results["test_command"] == "python3 -m pytest -q tests/test_round20_baseline_audit.py"
    summary = results["summary"]
    assert summary["all_checks_passed"] is True
    assert summary["failed_checks"] == []
    assert summary["check_count"] == 13
    assert summary["checks_passed"] == 13
    assert summary["core_check_count"] == 7
    assert summary["static_check_count"] == 6
    assert summary["claim_count"] == 12
    assert summary["verdict_count"] == 12
    assert summary["discrepancy_count"] == 7
    assert summary["residual_risk_count"] >= 4
    assert len(results["checks"]) == 13
    assert len(results["verdict_ledger"]) == 12
    assert len(results["discrepancy_register"]) == 7
    assert results["historical_refuted_ledger_preserved"]["passed"] is True
    assert results["round18_prop61_thm62_repair_audit"]["passed"] is True
    assert results["compatibility_bug_scan"]["passed"] is True
    assert results["stale_claims_scan"]["passed"] is True
    assert results["parameters"]["baseline_commit"] == sections.BASELINE_COMMIT
    assert results["parameters"]["no_floating_point"] is True
    walk_no_float(results)
    assert manifest["lane"] == "round20_baseline_audit"
    assert manifest["owner"] == "round20-baseline-audit"
    assert manifest["round"] == 20
    assert manifest["prefix"] == "R20BAUD-"
    assert manifest["baseline_commit"] == sections.BASELINE_COMMIT


def test_manifest_hashes_and_metadata():
    manifest = load_manifest()
    results_path = LANE / manifest["results_file"]
    assert manifest["results_sha256"] == sha256_file(results_path)
    assert manifest["results_bytes"] == results_path.stat().st_size
    assert manifest["check_count"] == 13
    assert manifest["checks_passed"] == 13
    assert manifest["all_checks_passed"] is True
    assert manifest["claim_count"] == 12
    assert manifest["claim_ids"] == ["R20BAUD-%02d" % i for i in range(1, 13)]
    expected_sources = {
        "experiments/round20_baseline_audit/__init__.py",
        "experiments/round20_baseline_audit/core.py",
        "experiments/round20_baseline_audit/sections.py",
        "experiments/round20_baseline_audit/run_all.py",
        "experiments/round20_baseline_audit/notes.md",
        "experiments/round20_baseline_audit/claims.tsv",
        "tests/test_round20_baseline_audit.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, digest in manifest["source_sha256"].items():
        assert sha256_file(ROOT / rel) == digest, rel
    assert manifest["test_file"] == "tests/test_round20_baseline_audit.py"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["all_checks_passed"] is True
    assert manifest["discrepancy_count"] == 7
    assert manifest["verdict_count"] == 12


def test_claims_tsv_schema_prefix_owner():
    lines = [
        ln for ln in (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    rows = list(csv.DictReader(lines, delimiter="\t"))
    assert len(rows) == 12
    assert [r["id"] for r in rows] == ["R20BAUD-%02d" % i for i in range(1, 13)]
    allowed = {"proved", "independently reproduced", "refuted", "conjectural"}
    for row in rows:
        assert row["owner"] == "round20-baseline-audit"
        assert row["round"] == "20"
        assert row["status"] in allowed, row["status"]
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["source"].strip()
        assert row["assumptions"].strip()
        assert row["strongest_objection"].strip()


def test_deterministic_rebuild_matches_stored_results():
    rebuilt = run_all.build_results()
    walk_no_float(rebuilt)
    stored = load_results()
    assert json.dumps(rebuilt, sort_keys=True) == json.dumps(stored, sort_keys=True)
    # second independent build remains identical
    rebuilt2 = run_all.build_results()
    assert json.dumps(rebuilt2, sort_keys=True) == json.dumps(rebuilt, sort_keys=True)
