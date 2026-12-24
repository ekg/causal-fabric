"""Lane-local tests for Round-18 lane ``round18_heterodox3``.

Run only this file:
    python3 -m pytest -q tests/test_round18_heterodox3.py
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round18_heterodox3 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox3"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_committed_results_and_manifest():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_heterodox3"
    assert res["owner"] == sections.OWNER == "round18-heterodox3"
    assert res["prefix"] == sections.PREFIX == "R18HET3-"
    assert res["round"] == 18
    assert res["audited_base"] == sections.AUDITED_BASE == "c1ff9c7"
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    assert man["check_count"] == res["check_count"] == 12
    assert man["failed_checks"] == res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len(res["checks"]) == 12
    assert not _has_float(res)
    assert "Fraction(" not in RESULTS.read_text(encoding="utf-8")


def test_manifest_owned_sources_and_audited_targets():
    man = load_manifest()
    for rel in run_all.OWNED_SOURCES:
        p = ROOT / rel
        assert p.exists(), rel
        assert man["owned_source_sha256"][rel] == sha256_file(p), rel
    assert man["audited_target_sha256"], "audited targets present"
    for rel in (
        "ROUND18_BRIEF.md",
        "experiments/round18_heterodox2/notes.md",
        "experiments/round18_geometry_monotones/core.py",
        "experiments/round18_geometry_monotones/claims.tsv",
        "experiments/round18_coherent_audit/data/results.json",
        "experiments/round18_coherent_algebra/notes.md",
        "experiments/round18_gauge_reformulation/notes.md",
        "experiments/round18_spectral_frontier/data/results.json",
        "experiments/round18_ca_bridge_audit/notes.md",
        "experiments/round18_coherent_construction/notes.md",
        "claims.tsv",
    ):
        assert rel in man["audited_target_sha256"], rel


def test_claims_schema_and_statuses():
    with CLAIMS.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    header = rows[0]
    assert header == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    data = rows[1:]
    assert len(data) == 16
    allowed = {"proved", "independently reproduced", "conjectural",
               "refuted", "open"}
    ids = []
    for row in data:
        assert len(row) == 9
        assert row[0].startswith("R18HET3-")
        ids.append(row[0])
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-heterodox3"
        assert row[8] == "18"
        assert all(cell.strip() for cell in row)
    assert ids == ["R18HET3-%02d" % i for i in range(1, 17)]


def test_static_hygiene_of_lane_modules():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for rel in (
        "experiments/round18_heterodox3/__init__.py",
        "experiments/round18_heterodox3/core.py",
        "experiments/round18_heterodox3/sections.py",
        "experiments/round18_heterodox3/run_all.py",
        "tests/test_round18_heterodox3.py",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(text)
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module.split(".")[0])
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), rel
        assert not (set(imports) & forbidden), rel
        for name in imports:
            if name == "experiments":
                continue
            assert name not in (
                "experiments.round18_geometry_monotones",
                "experiments.round18_coherent_audit",
            ), rel


def test_deterministic_rebuild_equals_committed_results():
    rebuilt = run_all.jsonable(run_all.build_results())
    text = run_all.canonical_json(rebuilt)
    assert text == RESULTS.read_text(encoding="utf-8")


def test_direct_recomputation_quadratic_and_q2_routes():
    q = core.quadratic_bound_report()
    assert q["all_matchings_valid"] is True
    assert q["Q_M2_exact_2"] and q["Q_M3_exact_6"] and q["Q_M4_exact_9"]
    assert q["cyclic_asymmetry"]["strict_cyclic_improvement"] is True
    assert q["cyclic_asymmetry"]["bound_fixed_middle_a"] == "101"
    assert q["cyclic_asymmetry"]["min_cyclic"] == "100/17"
    assert q["pauli_obstructed_n1_to_5"] is True
    assert q["pauli_open_at_n6_margin"] == 3
    assert all(v["matches"] for v in q["refinement_table"].values())

    r = core.q2_route_report()
    assert r["pauli_products_all_16"] is True
    assert r["trace_identity_all_64"] is True
    assert r["pauli_basis_rank"] == 4
    assert r["box_n1_trivial"]["bijective_matching"] is True
    assert r["box_n1_pauli"]["bijective_matching"] is True
    assert r["box_m2_unit2"]["bijective_matching"] is True
    assert r["rank_squeeze"]["T_trivial_exact_rank"] == 16
    assert r["rank_squeeze"]["T_pauli_exact_rank"] == 16
    assert r["m2_slice_block_rank_formula"]["rank_formula_holds_81"] is True
    assert r["m2_slice_block_rank_formula"]["nonzero_ranks"] == [2, 4]
    assert r["contraction_trivial_eq_S_trivial"] is True
    assert r["contraction_pauli_eq_S_pauli"] is True
    ce = r["theorem1_forward_lemma_counterexample"]
    assert ce["refutes_span_equals_D_r"] is True
    assert ce["dim_span_u_c"] == 3 and ce["dim_D_2"] == 2
    assert r["theorem2_n1_to_6_inequality_true"] is True
    assert r["theorem2_fails_n7"] is True
    assert r["box_n2"]["construction_pauli"]["bijective_matching"] is True
    assert r["box_n2"]["obstruction_pauli"]["coefficients"] == [
        "1", "1", "1", "-1", "-1", "1"]


def test_direct_recomputation_ca_and_bridge():
    ci = core.ca_inverse_report()
    assert ci["all_ok"] is True and ci["count"] == 38 and ci["failures"] == []
    lay = core.ca_layout_report()
    assert lay["all_ok"] is True
    assert lay["decimated_mask_equals_ball_all"] is True
    assert lay["layout_min_Q_eq_k_all"] is True
    assert lay["layout_min_P_eq_1_all"] is True
    assert lay["n5_conjugacy"]["Pi_P5_Pi_inv_eq_Q5"] is True
    assert lay["n5_conjugacy"]["P5_eq_Q5"] is False
    assert lay["n5_conjugacy"]["layout_min_radius_Q"] == 1
    assert lay["n11_ordering_flip"]["ordering_reversed"] is True
    assert lay["two_power_shared_gaps"] == [1, 0, 1, 0]
    assert lay["two_power_separate_gaps"] == [1, 4, 9, 20]
    table = {r["n"]: r for r in lay["table"]}
    for n, k in ((5, 1), (7, 2), (8, 2), (10, 3), (11, 3),
                 (13, 4), (16, 5), (32, 10), (64, 21)):
        assert table[n]["layout_min_radius_Q"] == k
    ct = core.ca_cost_tie_report()
    assert ct["all_ties"] is True
    cb = core.ca_bridge_counterexample_report()
    assert cb["all_ok"] is True
    assert cb["sparse_example_a"]["refutes_lower_bound"] is True
    assert cb["sparse_example_b"]["refutes_lower_bound"] is True
    assert cb["reversible_linear"]["8"]["invertible"] is True
    assert cb["reversible_linear"]["8"]["not_permutation_mask"] is True


def test_direct_recomputation_oa_bug_refutation():
    oa = core.oa_bug_report()
    assert oa["bug_mul_i_2_eq_i"] is True
    assert oa["geometry_OA_plus_equals_T_trivial"] is True
    assert oa["profiles"]["OA_plus_true"] == [4, 16, 16, 4, 16, 4, 4]
    assert oa["profiles"]["OA_minus_true"] == [4, 16, 16, 4, 16, 4, 4]
    assert oa["profiles"]["OA_plus_geometry_bug"] == [4, 4, 16, 4, 16, 4, 4]
    assert oa["refutes_R18GEOM_03"] is True
    assert oa["refutes_R18GEOM_02"] is True
    assert oa["pt_rank_leg0"]["OA_plus_true"] == 16
    assert oa["pt_rank_leg0"]["OA_minus_true"] == 16
    assert oa["pt_rank_leg0"]["OA_minus_geometry_bug"] == 10
    assert oa["true_OA_slice_algebra_Mat4"] is True


def test_direct_recomputation_moment_operator_and_factorization():
    p4 = core.p4_certificate_report()
    assert p4["membership_in_full_polytope_exact"] is True
    assert p4["sum_weights"] == "1"
    assert p4["diagonal_marginals"] == [
        ["1/2", "1/2", "0", "0"],
        ["1/3", "1/3", "1/3", "0"],
        ["1/4", "1/4", "1/4", "1/4"],
    ]
    d2 = core.d2_w3_report()
    assert d2["matched_profile"] is True
    assert d2["gap_certificate_32_gt_27"] is True
    assert d2["lambda_notin_Delta_W3"] is True
    fl = core.flat_cvz_pair_report()
    assert fl["matched_flat_profile_4_4_4"] is True
    assert fl["both_balanced"] is True
    op = core.operator_algebra_report()
    assert op["expected_values_match"] is True
    assert op["commutator_separates_M2_Delta4"] is True
    assert op["alg111_separates_M2_Delta4"] is True
    assert op["nonmonotone_filter"]["commutator_increases"] is True
    assert op["nonmonotone_filter"]["slice_algebra_increases"] is True
    assert op["unit2_le_M2"] is True
    assert op["alg111_dim_not_monotone"] is True
    assert op["type_nogo_witness"]["U2_image_type_eq_T_pauli_type"] is True
    mf = core.m2_factorization_report()
    assert mf["factorization_holds_after_party2_transpose"] is True
    assert mf["strassen_7_term_sum_equals_M2_spec"] is True
    assert mf["Q_tilde_R_tilde_not_multiplicative"] is True
    co = core.coherent_targets_report()
    assert co["all_exact"] is True
    assert co["target_1_to_8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert co["c_bracket_exact_cube_check"] is True


def test_primary_source_hashes_and_ledgers():
    res = load_results()
    for src in sections.primary_sources_with_hashes():
        stored = [s for s in res["primary_sources"] if s["id"] == src["id"]]
        assert stored
        assert stored[0]["normalized_quote_sha256"] == (
            src["normalized_quote_sha256"])
        for q in src["quotes"]:
            assert hashlib.sha256(
                " ".join(q.split()).encode("utf-8")).hexdigest() in (
                    stored[0]["normalized_quote_sha256"])
    verdicts = res["verdict_ledger"]
    assert len(verdicts) == 33
    allowed = {"confirmed", "confirmed_with_qualification",
               "confirmed_with_counterexample", "confirmed_with_reframing",
               "refuted", "outdated", "open"}
    counts = {}
    for v in verdicts:
        assert v["verdict"] in allowed
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    assert counts == res["verdict_counts"]
    assert any(v["verdict"] == "refuted" for v in verdicts)
    ids = {v["target_claim"] for v in verdicts}
    assert "R18GEOM-02" in ids and "R18GEOM-03" in ids
    disc = res["discrepancy_register"]
    assert any(d["id"] == "D1" and "gf4" in d["summary"].lower()
               for d in disc)
    assert res["hidden_assumptions"] and res["redirected_questions"]
    assert len(res["definitional_audit"]) >= 7
    assert len(res["campaign_assessment"]) == 4
