"""Lane-local tests for Round-18 lane ``round18_heterodox2``.

Run only this file:
    python3 -m pytest -q tests/test_round18_heterodox2.py
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

from experiments.round18_heterodox2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox2"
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
    assert res["lane"] == sections.LANE == "round18_heterodox2"
    assert res["owner"] == sections.OWNER == "round18-heterodox2"
    assert res["prefix"] == sections.PREFIX == "R18HET2-"
    assert res["round"] == 18
    assert res["audited_base"] == sections.AUDITED_BASE == "a4a3a61"
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == len(RESULTS.read_bytes())
    assert man["check_count"] == res["check_count"] == 13
    assert man["failed_checks"] == res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len(res["checks"]) == 13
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
        "experiments/round18_q2_proof/notes.md",
        "experiments/round18_q2_adv/notes.md",
        "experiments/round18_geometry_compression/claims.tsv",
        "experiments/round18_mm_connection/notes.md",
        "experiments/round18_ca_spacetime/notes.md",
        "experiments/round18_coherent_obstruction/claims.tsv",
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
    assert len(data) == 14
    allowed = {"proved", "independently reproduced", "conjectural",
               "refuted", "open"}
    ids = []
    for row in data:
        assert len(row) == 9
        assert row[0].startswith("R18HET2-")
        ids.append(row[0])
        assert row[2] in allowed, row[2]
        assert row[7] == "round18-heterodox2"
        assert row[8] == "18"
        assert all(cell.strip() for cell in row)
    assert ids == ["R18HET2-%02d" % i for i in range(1, 15)]


def test_static_hygiene_of_lane_modules():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for rel in (
        "experiments/round18_heterodox2/__init__.py",
        "experiments/round18_heterodox2/core.py",
        "experiments/round18_heterodox2/sections.py",
        "experiments/round18_heterodox2/run_all.py",
        "tests/test_round18_heterodox2.py",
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
            assert name not in ("experiments.round18_q2_proof",), rel


def test_deterministic_rebuild_equals_committed_results():
    rebuilt = run_all.jsonable(run_all.build_results())
    text = run_all.canonical_json(rebuilt)
    assert text == RESULTS.read_text(encoding="utf-8")


def test_direct_recomputation_of_core_certificates():
    sn = core.slice_normal_form_report()
    assert sn["all_normal_form_identities"] is True
    assert sn["q2_proof_identity_Q0T_S_Q1s_eq_2_Xc_tensor_I2"] is True
    assert sn["q2_adv_K_W_i_eq_T_index_K"] == [0, 1, 2, 3]
    assert sn["geom_slice_space_eq_pauli_slice_space"] is False

    dp = core.determinant_polynomial_report()
    assert dp["det_I2_tensor_X_eq_Delta_squared"] is True
    assert dp["det_sum_c_S_eq_minus_Delta_squared"] is True

    rd = core.gf_rank_distribution_report()
    assert rd["gf3"] == {"0": 1, "2": 32, "4": 48}
    assert rd["closed_form_check"]["p5_matches"] is True

    assert core.case_A_pattern_report()["all_have_singleton"] is True
    assert core.f2_orthogonality_report()["good_offdiagonal"] == 3

    qa = core.q2_adv_coset_report()
    assert qa["configurations"] == 72
    assert qa["bad_configurations"] == 0
    assert qa["all_singleton_cosets_all_invertible"] is True

    ce = core.counterexample_report()
    assert ce["rank_one_spanning"]["span_dim"] == 3
    assert ce["singular_basis_counterexample"]["sum_det"] == "-1"
    assert ce["left_right_normalisation_identity"] is True

    m2 = core.m2_report()
    assert m2["block_identity_under_row_perm_0_2_1_3"] is True
    assert m2["no_rank1_slices"] is True
    assert m2["box_terms"] == [[0, 0, 0], [1, 3, 2]]
    assert m2["monomial_box_search"] == {
        "checked": 3375, "max_r": 2, "count_at_max": 16,
        "matches_sibling_3375_2_16": True,
    }


def test_balance_refutation_and_pt_audit():
    br = core.balance_refutation_report()
    assert br["refutes_R18COMP_18_A_pauli_not_balanced"] is True
    assert br["pair_is_balanced_matched_B"] is True
    assert br["canonical_profiles_equal"] is True
    assert br["fourier_A_triv_eq_16_unit4"] is True
    assert br["spaces"]["A_triv"]["balanced"] is True
    assert br["spaces"]["A_pauli"]["balanced"] is True
    for party in br["spaces"]["A_pauli"]["balanced_per_party"]:
        assert party["diag"] == [4, 4, 4, 4]
        assert party["is_4I"] is True
    assert br["spaces"]["A_triv"]["slice_minrank_scan_grid_minus2_to_2"] == 1
    assert br["spaces"]["A_pauli"]["slice_minrank_scan_grid_minus2_to_2"] == 2

    pt = core.pt_audit_report()
    assert pt["pt_ranks"]["T_trivial"]["PT_rank_rho01"] == 4
    assert pt["pt_ranks"]["T_pauli"]["PT_rank_rho01"] == 16
    assert pt["pt_ranks"]["T_C4_trivial"]["PT_rank_rho01"] == 4
    assert pt["pt_ranks"]["T_D4_cocycle_trivial"]["PT_rank_rho01"] == 20
    assert pt["spectator_filter_PT_noninvarianance"][
        "shows_PT_rank_not_GL_invariant"] is True
    assert all(pt["balanced"].values())
    assert pt["twisted_pair_rank_equal_16"]["T_trivial"]["R_asymptotic"] == 16


def test_ca_all_n_and_layout_counterexamples():
    can = core.ca_all_n_report()
    assert can["all_ok"] is True
    assert can["checked_n_count"] == 38
    layout = core.ca_layout_report()
    assert layout["unit_decimation_theorem_checked_n4_to_60"]["all_ok"] is True
    assert layout["n5_conjugacy"]["Pi_P5_Pi_inv_eq_Q5"] is True
    assert layout["n5_conjugacy"]["P5_eq_Q5"] is False
    table = {row["n"]: row for row in layout["table"]}
    expected_min = {5: 1, 7: 2, 8: 2, 10: 3, 11: 3,
                    13: 4, 16: 5, 32: 10, 64: 21}
    for n, val in expected_min.items():
        assert table[n]["layout_min_rho_Q_over_units"] == val
        assert table[n]["support_lower_bound_k"] == val
    assert [row["abs_gap"] for row in layout["two_power_table"]] == [1, 0, 1, 0]
    assert table[11]["decimated_rho_Q"] < table[11]["decimated_rho_P"]
    cc = core.ca_cost_compare_report()
    assert all(row["V_min_both"] == row["n"] for row in cc["rows"])
    assert all(row["tau_unbounded_both"] == 1 for row in cc["rows"])


def test_coherent_targets_and_provenance_hashes():
    co = core.coherent_report()
    assert co["targets_1_to_5"] == [4, 13, 46, 163, 582]
    assert co["n2_pauli_target_13_impossible"] is True
    assert co["n1_pauli_target_4_impossible"] is True
    assert co["all_n_ge3_bound_exceeds_c_pow_n"] is True
    assert co["group_algebra"]["F2_2_trivial_centre_dim"] == 4
    assert co["group_algebra"]["F2_2_pauli_centre_dim"] == 1
    assert co["group_algebra"]["pauli_products"]["all_16"] is True

    res = load_results()
    for src in sections.primary_sources_with_hashes():
        stored = [s for s in res["primary_sources"] if s["id"] == src["id"]]
        assert stored
        if src["normalized_quote"]:
            assert stored[0]["normalized_quote_sha256"] == (
                hashlib.sha256(src["normalized_quote"].encode("utf-8")
                               ).hexdigest())


def test_verdict_and_reconciliation_ledgers():
    res = load_results()
    verdicts = res["verdict_ledger"]
    assert len(verdicts) == 22
    allowed = {"confirmed", "confirmed_with_qualification",
               "confirmed_with_reframing", "confirmed_with_counterexample",
               "refuted", "outdated", "open"}
    for v in verdicts:
        assert v["verdict"] in allowed
        assert v["id"].startswith("V")
    counts = {}
    for v in verdicts:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    assert counts == res["verdict_counts"]
    assert any(v["verdict"] == "refuted" for v in verdicts)
    assert any(v["verdict"] == "outdated" for v in verdicts)
    recs = res["reconciliation_ledger"]
    assert len(recs) == 8
    assert any("A_pauli" in r["detail"] for r in recs)
    assert any("floor((n-1)/3)" in r["detail"] for r in recs)
