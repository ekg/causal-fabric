"""Tests for the Round-17 Wave-6 independent audit lane (R17W6AUD-)."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_wave6_audit import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave6_audit"


def _load_results():
    return json.loads((LANE_DIR / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def test_target_artifact_audit():
    results = _load_results()
    audited = results["audited_targets"]
    assert set(audited) == {"round17_endpoint_exact", "round17_spectral_status"}
    e = audited["round17_endpoint_exact"]
    s = audited["round17_spectral_status"]
    assert e["claims_committed"] == 16
    assert e["check_count"] == 14
    assert s["claims_committed"] == 10
    assert s["check_count"] == 10
    for t in (e, s):
        assert t["schema_9_columns_ok"]
        assert t["claims_committed"] == len(t["claim_ids"])
        assert t["results_sha256_match"]
        assert t["source_hashes_match"]
        assert t["checks_all_ok"]
        assert t["counts_match_tasking"]
        assert t["static_ok"]
        assert t["results_json_float_paths"] == []
        assert all(scan["ok"] for scan in t["static_scans"])


def test_endpoint_recomputations():
    e = core.endpoint_recompute()
    assert e["K4"]["profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert e["K4"]["support"] == 16
    assert e["K4"]["box2_notes_subsets"]["certified"]
    assert e["K4"]["box2_diag_subsets"]["certified"]
    assert e["OA"]["profile_plus"] == [4, 16, 16, 4, 16, 4, 4]
    assert e["OA"]["profile_minus"] == [4, 16, 16, 4, 16, 4, 4]
    assert e["OA"]["box3_plus"]["certified"]
    assert e["OA"]["box3_minus"]["certified"]
    assert e["OA"]["cut2_2_mask3_rank"] == 16
    assert e["OA"]["unit4_mask3_rank"] == 4
    assert e["twisted"]["profile_trivial"] == [4, 4, 16, 4, 16, 4, 4]
    assert e["twisted"]["profile_pauli"] == [4, 4, 16, 4, 16, 4, 4]
    assert e["rect"]["profile"] == [2, 2, 4, 2, 4, 2, 2]
    assert e["rect"]["balanced"]
    assert e["rect"]["singleton_cut_ranks"] == [2, 2, 2, 2]
    assert e["rect"]["first_four_profile_ranks_bug"] == [2, 2, 4, 2]
    assert e["unit2"]["balanced"]
    assert not e["W4"]["balanced"]
    assert e["W4"]["profile"] == [2, 2, 2, 2, 2, 2, 2]
    assert e["bracket"]["bracket_ok"]
    assert {k: v["max_r"] for k, v in e["monomial_n1"].items()} == {
        "T_trivial": 2, "T_pauli": 2, "OA_plus": 3, "OA_minus": 3,
        "K_4_trace4": 2, "T_rect": 1}
    for g in ("D4", "Q8"):
        assert e["groups"][g]["support"] == 512
        assert e["groups"][g]["profile"] == [8, 8, 20, 8, 8, 8, 8]
        assert not e["groups"][g]["flat_mask5"]
        assert e["groups"][g]["certificates"]["ok"]
        assert e["groups"][g]["certificates"]["trace_identity_all_4096_tuples"]
    assert e["groups"]["fourier_d4_to_q8"]["U_unitary"]


def test_rect_degeneration_and_bracket():
    rd = core.rect_degeneration_recompute()
    assert rd["both_ok"]
    assert rd["T_rect"]["T0_empty"] and rd["T_rect_conj"]["T0_empty"]
    assert rd["T_rect"]["T1_coefficients"] == {
        "[0, 0, 0, 1]": "-2-1i", "[0, 0, 1, 0]": "-2-1i",
        "[0, 1, 0, 0]": "-1i", "[1, 0, 0, 0]": "-1i"}
    assert rd["T_rect_conj"]["T1_coefficients"] == {
        "[0, 0, 0, 1]": "-2+1i", "[0, 0, 1, 0]": "-2+1i",
        "[0, 1, 0, 0]": "1i", "[1, 0, 0, 0]": "1i"}
    e = core.endpoint_recompute()
    assert e["bracket"]["bracket_ok"]
    assert e["bracket"]["lower_certificate"] == "64827 < 65536"
    assert e["bracket"]["upper_certificate"] == "177147 > 160000"


def test_packing_counterexample():
    p = core.endpoint_packing_counterexample()
    assert p["n"] == 2 and p["r"] == 5
    assert p["r_squared"] == 25
    assert p["group_order"] == 16
    assert p["T_trivial"]["certified_5_restriction"]
    assert p["T_pauli"]["certified_5_restriction"]
    assert p["T_trivial"]["inside_count"] == 5
    assert p["T_trivial"]["projections_size"] == [5, 5, 5, 5]
    assert p["refutes_r_le_2_pow_n_and_r_squared_le_4_pow_n"]
    assert p["audit_improved_lower_bound_gt_2_squared"]
    # exact terms listed
    keys = [tuple(x[0]) for x in p["T_trivial"]["inside"]]
    assert keys == [(0, 0, 0, 0), (1, 6, 7, 7), (2, 9, 11, 11),
                    (4, 14, 10, 10), (8, 13, 5, 5)]


def test_spectral_recomputations():
    s = core.spectral_recompute()
    assert all(x["all_eq_r"] for x in s["normalization"])
    assert s["k3_masks"]
    assert s["a1"]["profile"] == [1, 4, 4]
    assert s["a1_square"] == [1, 16, 16]
    assert s["a1_plus_a2_profile"] == [5, 5, 8]
    assert s["superadditivity_Mtheta_squared"] == 40
    assert s["tx"]["profile"] == [1, 2, 2]
    assert s["tx_tz_profile"] == [2, 2, 4]
    assert s["tx_ty_profile"] == [2, 4, 2]
    assert s["p322_p223_profile"] == [6, 6, 4]
    assert s["S_1_5"]["profile"] == [2, 4, 2, 2, 4, 2, 2]
    assert s["S_1_5"]["balanced"]
    assert s["S_1_5"]["flat_masks"] == [1, 7, 11, 13]
    assert s["S_1_5"]["nonflat_masks"] == [3, 5, 9]
    assert s["Q_12_13"]["profile"] == [2, 4, 4, 2, 4, 2, 2]
    assert s["Q_12_13"]["balanced"]
    assert s["W_4"]["profile"] == [2, 2, 2, 2, 2, 2, 2]
    assert not s["W_4"]["balanced"]
    assert s["S_entropy"]["num_den_L"] == [9765625, 64, 10]
    assert s["S_entropy"]["bracket_17_10_9_5"]
    assert s["Q_entropy"]["num_den_L"] == [302875106592253, 16777216, 13]
    assert s["Q_entropy"]["bracket_9_5_19_10"]
    assert s["Q_entropy"]["is_log2_13_minus_24_over_13"]
    assert s["S2"]["profile"] == [4, 16, 4, 4, 16, 4, 4]
    assert s["S2"]["rank16"]
    assert s["S2"]["pairwise_products_ok"]
    assert s["S2"]["entropy_additive_integer_identity"]
    assert s["determinant_bounds"]["S_1_5"]["c"] == "1/625"
    assert s["determinant_bounds"]["Q_12_13"]["c"] == "64/28561"
    assert s["determinant_bounds"]["S_1_5"]["c_lt_1_over_256"]
    assert s["determinant_bounds"]["Q_12_13"]["c_lt_1_over_256"]
    assert s["Q_tightness"]["spectrum_matches"]
    assert s["Q_tightness"]["product_saturates"]
    assert s["Q_tightness"]["strict_F_theta_lt_4"]
    assert s["tensor_powers"]["S_1_5"]["checks"]["n=2"]["c_n_lt_uniform"]
    assert s["tensor_powers"]["Q_12_13"]["checks"]["n=2"]["c_n_lt_uniform"]
    assert s["no_gos"]["filter_entropy_monotonicity_fails"]
    assert s["no_gos"]["gm_cut_rank_additivity_fails"]
    assert s["no_gos"]["pointwise_min_fails"]
    assert s["no_gos"]["pointwise_max_fails"]
    assert s["no_gos"]["convex_fails"]
    assert s["no_gos"]["convex_defect"] == "-1/4"
    assert s["no_gos"]["geometric_additivity_fails"]
    c = s["choi"]
    assert c["det_W"] == -15 and c["rank_W"] == 2
    assert c["ranks_powers_1_2_3"] == {"n=1": 2, "n=2": 4, "n=3": 8}
    assert c["M1_rank_W"] == 1
    assert c["T_M1_flat_mask3"]
    assert not c["T_M_flat_mask3"]
    assert c["qualification_M_identity"]["counterexample_to_unqualified_iff"]
    assert s["unitaries"]["H2_Qsqrt2i_unitary"]
    assert s["unitaries"]["U4_Qi_unitary"]
    assert s["unitaries"]["SWAP_Qi_unitary"]


def test_unitaries_and_d4_q8():
    for g in ("D4", "Q8"):
        cert = core.group_certificates(g)
        assert cert["ok"]
        assert cert["trace_identity_all_4096_tuples"]
        assert core.fourier_unitary(g)["unitary"]
    U = core.fourier_u_d4_to_q8()
    assert U["FD_unitary"] and U["FQ_unitary"] and U["U_unitary"]
    a = core.QS(0, Fraction(1, 2), 0, 0)
    H2 = [[a, a], [a, core.QS(0, -Fraction(1, 2), 0, 0)]]
    assert core.qs_is_unitary(H2)


def test_declared_pairs():
    p = core.declared_pairs_recompute()
    assert p["rebuilt_matches_committed"]
    assert p["D4_uniform_vs_2_18_7"]["strict_gt"]
    assert p["OA_plus_vs_OA_minus"]["exponent"] == "20/7"
    assert p["T1_m1_vs_T2_m1"]["exponent"] == "16/7"
    assert p["T1_m2_vs_T2_m2"]["exponent"] == "8/3"
    assert p["Twisted_Z2xZ2_pair"]["exponent"] == "18/7"
    assert p["D4_vs_Q8"]["rank_product"] == 8 ** 6 * 20


def test_verdict_ledger_and_registers():
    results = _load_results()
    ledger = results["verdict_ledger"]
    assert len(ledger) == 26
    assert sum(1 for r in ledger if r["claim"].startswith("R17EXACT-")) == 16
    assert sum(1 for r in ledger if r["claim"].startswith("R17STAT-")) == 10
    counts = results["verdict_counts"]
    assert counts["replicated"] == 16
    assert counts["replicated_with_qualification"] == 9
    assert counts["partially_refuted"] == 1
    assert counts.get("refuted", 0) == 0
    assert counts.get("underdetermined", 0) == 0
    ex06 = [r for r in ledger if r["claim"] == "R17EXACT-06"][0]
    assert ex06["verdict"] == "partially_refuted"
    assert len(results["discrepancy_register"]) == 8
    assert len(results["qualification_register"]) == 14
    assert len(results["open_risk_register"]) == 8
    assert any(d["id"] == "D1" for d in results["discrepancy_register"])
    assert any(d["id"] == "D2" for d in results["discrepancy_register"])
    assert any(d["id"] == "D3" for d in results["discrepancy_register"])
    assert any(d["id"] == "D4" for d in results["discrepancy_register"])


def test_manifest_and_results_hashes():
    results = _load_results()
    manifest = _load_manifest()
    blob = (LANE_DIR / "results.json").read_bytes()
    assert hashlib.sha256(blob).hexdigest() == manifest["results_sha256"]
    assert len(blob) == manifest["results_bytes"]
    assert manifest["check_count"] == results["summary"]["check_count"]
    assert manifest["check_failures"] == results["summary"]["check_failures"] == 0
    for rel, h in manifest["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h, rel
    # claims schema
    lines = [ln for ln in (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
             if ln.strip()]
    header = lines[0].split("\t")
    rows = [ln.split("\t") for ln in lines[1:]]
    assert len(header) == 9
    assert len(rows) == 9
    assert all(len(r) == 9 for r in rows)
    ids = [r[0] for r in rows]
    assert len(set(ids)) == 9
    assert all(i.startswith("R17W6AUD-") for i in ids)
    assert all(r[2] in {"proved", "independently reproduced", "conjectural", "refuted"}
               for r in rows)


def test_static_and_no_substitution():
    results = _load_results()
    ns = results["no_substitution_audit"]
    assert ns["own_sources_ok"]
    assert ns["target_static_ok"]
    assert all(s["ok"] for s in ns["own_source_scans"])
    for rel in ("experiments/round17_wave6_audit/core.py",
                "experiments/round17_wave6_audit/run_all.py",
                "tests/test_round17_wave6_audit.py"):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), (rel, node.lineno)
                assert not isinstance(node.value, complex), (rel, node.lineno)
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert a.name.split(".")[0] not in {
                        "numpy", "scipy", "random", "time", "datetime",
                        "secrets"}
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod.split(".")[0] not in {
                    "numpy", "scipy", "random", "time", "datetime",
                    "secrets"}
                assert not (mod.startswith("experiments.")
                            and not mod.startswith("experiments.round17_wave6_audit"))


def test_rebuild_is_deterministic():
    e1 = core.endpoint_recompute()
    e2 = core.endpoint_recompute()
    s1 = core.spectral_recompute()
    s2 = core.spectral_recompute()
    p1 = core.endpoint_packing_counterexample()
    p2 = core.endpoint_packing_counterexample()
    r1 = core.rect_degeneration_recompute()
    r2 = core.rect_degeneration_recompute()
    assert run_all.canonical_json({"e": e1, "s": s1, "p": p1, "r": r1}) == \
        run_all.canonical_json({"e": e2, "s": s2, "p": p2, "r": r2})


def test_results_checks_all_pass():
    results = _load_results()
    assert results["summary"]["ok"]
    assert results["summary"]["check_failures"] == 0
    assert all(c["ok"] for c in results["checks"])
    assert results["summary"]["check_count"] >= 14
