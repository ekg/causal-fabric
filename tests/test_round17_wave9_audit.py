"""Lane-local tests for the Round-17 Wave-9 independent audit lane.

Run only this file:
    python3 -m pytest -q tests/test_round17_wave9_audit.py

Tests avoid the multi-second DFS and master-table recomputation (those are
re-run by the lane runner) and check committed results, hashes, schema,
static hygiene and the lightweight exact certificates directly.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_wave9_audit import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave9_audit"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def test_committed_results_and_target_artifacts():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE
    assert res["owner"] == sections.OWNER
    assert res["prefix"] == sections.PREFIX == "R17W9AUD-"
    assert res["audited_head"] == "cc7c8c0"
    assert res["check_count"] == len(res["checks"])
    assert res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["check_count"] == res["check_count"]
    # target artifacts
    ta = res["target_artifacts"]
    assert ta["total_claim_count"] == 72
    for lane, expect in sections.TARGET_EXPECT.items():
        rec = ta["lanes"][lane]
        assert rec["claim_count"] == expect["claims"]
        assert rec["manifest_count_ok"]
        assert rec["prefix_ok"]
        assert rec["duplicate_ids"] == []
        assert rec["checks_in_results"] == expect["checks"]
    # master table recomputation stored result
    assert res["master_table"]["rows_compared"] == 22
    assert res["master_table"]["mismatch_count"] == 0
    # search reconciliation stored result
    sn = res["search_normalizations"]
    assert sn["m4_r6"]["tcsf_normalisation_solutions"] == 10752
    assert sn["m4_r6"]["pauli_normalisation_solutions"] == 672
    assert sn["m4_r6"]["reconciliation_exact"] is True
    assert 16 * 672 == 10752
    assert sn["m4_r7"]["tcsf_normalisation_solutions"] == 0
    assert sn["m2_r2"]["tcsf_normalisation_solutions"] == 8
    assert sn["m2_r2"]["pauli_normalisation_solutions"] == 2
    # verdict ledger covers all 72 target claims
    vl = res["verdict_ledger"]
    assert vl["target_claim_total"] == 72
    assert vl["missing_ids"] == [] and vl["extra_ids"] == []
    assert vl["verdict_counts"] == res["verdict_counts"]
    assert sum(vl["verdict_counts"].values()) == 72
    assert vl["verdict_counts"].get("refuted", 0) == 0
    assert len(res["discrepancy_register"]) == 12
    assert len(res["qualification_register"]) == 12
    assert len(res["open_risk_register"]) == 8
    assert len(res["cross_lane_reconciliation"]) >= 7


def test_claims_schema_and_manifest_hashes():
    with CLAIMS.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    assert len(rows) == 13
    assert list(rows[0].keys())[:9] == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    for r in rows:
        assert r["id"].startswith("R17W9AUD-")
        assert r["owner"] == "round17-wave9-audit"
        assert r["round"] == "17"
        assert r["status"] in {"proved", "independently reproduced", "conjectural"}
    man = load_manifest()
    assert man["claim_count"] == 13
    assert man["prefix"] == "R17W9AUD-"
    for rel, digest in man["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert sha256_file(p) == digest, rel
    for rel, digest in man["audited_target_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert sha256_file(p) == digest, rel


def test_static_hygiene_and_manifest():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for name in ("core.py", "sections.py", "run_all.py", "__init__.py"):
        p = LANE_DIR / name
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert a.name.split(".")[0] not in forbidden, (name, a.name)
                    assert not (a.name.startswith("experiments.round17_")
                                and "wave9_audit" not in a.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod.split(".")[0] not in forbidden, (name, mod)
                assert not (mod.startswith("experiments.round17_")
                            and "wave9_audit" not in mod)
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), name
    # results.json has no floats / Fraction text
    text = RESULTS.read_text(encoding="utf-8")
    assert "Fraction(" not in text
    assert res_has_no_float(json.loads(text))


def res_has_no_float(obj):
    if isinstance(obj, dict):
        return all(res_has_no_float(v) for v in obj.values())
    if isinstance(obj, list):
        return all(res_has_no_float(v) for v in obj)
    return not isinstance(obj, float)


def test_support_endpoint_and_binomial():
    sp = core.support_power_report()
    assert sp["powers"]["trivial"][1]["support"] == 16
    assert sp["powers"]["trivial"][2]["support"] == 256
    assert sp["powers"]["pauli"][1]["plus"] == 12
    assert sp["powers"]["pauli"][1]["minus"] == 4
    assert sp["powers"]["pauli"][2]["plus"] == 160
    assert sp["powers"]["pauli"][2]["minus"] == 96
    assert sp["cocycle_identity"]["1"]["triples"] == 64
    assert sp["cocycle_identity"]["2"]["triples"] == 4096
    assert sp["cocycle_identity"]["1"]["pauli_violations"] == 0
    assert sp["cocycle_identity"]["2"]["pauli_violations"] == 0
    ep = core.endpoint_arithmetic_report()
    assert ep["all_ok"]
    # exact sixth-power check sqrt(6) > 2^{H_2(1/3)}
    assert 216 * 16 > 729
    assert 16 * 3571652 ** 3 < 729 * 10 ** 18 < 16 * 3571653 ** 3
    assert 4 * 1889881 ** 3 < 27 * 10 ** 18 < 4 * 1889882 ** 3
    be = core.binomial_entropy_report(80)
    assert be["pairs_checked"] == 3321
    assert be["upper_squeeze_failures"] == 0
    assert be["lower_squeeze_failures"] == 0
    assert be["cube_all_ok"]


def test_tcs_equivalence_and_witnesses():
    t1 = core.tcs_equivalence_bruteforce(1)
    t2 = core.tcs_equivalence_bruteforce(2)
    assert t1["equal_size_triples_checked"] == 10
    assert t1["free_diagonal_boxes"] == 5
    assert t1["mismatches"] == 0
    assert t2["equal_size_triples_checked"] == 346
    assert t2["free_diagonal_boxes"] == 65
    assert t2["mismatches"] == 0
    nb = core.n1_exhaustive_boxes()
    assert nb["boxes_enumerated"] == 65536
    assert nb["distinct_matching_sets"] == 64
    assert nb["matchings_by_size"] == {"1": 16, "2": 48}
    assert nb["max_box_diagonal"] == 2
    w = core.witness_reports()
    assert w["tcsf_pauli_r6"]["expected_sets_match"]
    assert w["tcsf_pauli_r6"]["pauli_coefficients"] == [1, 1, 1, -1, -1, 1]
    assert w["balcon_r6"]["triples_form_tcsf"]
    assert w["balcon_r6"]["pauli_coefficients"] == [1, 1, -1, 1, -1, -1]
    assert w["n1_boxes"]["tcsf_signed_box"]["pauli_coefficients"] == [1, -1]


def test_pauli_gauge_and_pt():
    fg = core.full_support_gauge_report(2)
    assert fg["1"]["full_gauge_rank"] == 8
    assert fg["2"]["full_gauge_rank"] == 42
    assert not fg["1"]["q_pauli_in_span"] and fg["1"]["q_alternating_in_span"]
    assert not fg["2"]["q_pauli_in_span"] and fg["2"]["q_alternating_in_span"]
    rg = core.rectangle_gauge_report()
    assert rg["count"] == 9
    assert rg["pauli_non_gaugeable_count"] == 1
    assert rg["pauli_non_gaugeable_entries"] == [
        {"d": 3, "d_prime": 3, "c_labels": [0, 3]}
    ]
    assert rg["all_alternating_gaugeable"]
    mg = core.matching_gauge_report()
    assert mg["n1"]["gauge_rank"] == 2 and mg["n2"]["gauge_rank"] == 6
    assert mg["n1"]["q_pauli_in_span"] and mg["n2"]["q_pauli_in_span"]
    rl = core.repeated_label_counterexample_report()
    assert rl["pauli_signs"] == [-1, 1]
    assert not rl["d_leg_single_multiplier_can_remove_both"]
    assert not rl["is_matching"]
    aff = core.support_preserving_monomial_report()
    assert all(aff["checks"].values())
    assert aff["support_preserving_local_permutation_tuples"] == 96
    assert aff["pauli_gaugeable_count"] == 0
    assert aff["alternating_gaugeable_count"] == 96
    pt = core.partial_transpose_report()
    assert all(pt["checks"].values())
    assert pt["trivial"]["pt_party0"]["charpoly_coeffs"] == [1, -16, 96, -256, 256] + [0] * 12
    assert pt["pauli"]["pt_party0"]["rank"] == 16
    alg = core.twisted_algebra_report()
    assert all(alg["checks"].values())
    coc = core.cocycle_classification_report()
    assert all(coc["checks"].values())
    assert coc["normalized_cocycles"] == 16
    assert coc["pt_rank_cocycle_counts"] == {4: 8, 16: 8}


def test_coherent_fourier_and_cluster():
    co = core.coherent_counterexample_report()
    assert co["inverse_verified"]
    assert co["T_full_support"]
    assert co["T_monomial_box_max_n1"]["max_r"] == 1
    assert co["unit2_monomial_box_max_n1"]["max_r"] == 2
    assert co["T_back_equals_unit2"]
    assert co["cut_profile_T"] == [2, 2, 2]
    assert co["min_cut_rank_T"] == 2
    assert co["strict_coherent_gap"]
    fo = core.fourier_report()
    assert fo["all_ok"]
    assert fo["T_trivial_fourier"]["support"] == 16
    assert fo["T_trivial_fourier"]["plus"] == 16
    assert fo["T_pauli_fourier"]["support"] == 64
    assert fo["T_pauli_fourier"]["plus"] == 48
    assert fo["T_pauli_fourier"]["minus"] == 16
    assert fo["trivial_fourier_equals_16_permuted"]
    assert fo["A_trivial_fourier_equals_16_Delta4"]
    cl = core.cluster_alternating_report()
    assert cl["all_ok"]
    assert cl["H_parties_1_3_P4_equals_4_TG1"]
    assert cl["T_G1_square_equals_T_trivial"]
    assert cl["alternating_diagonal_coboundary_equals_T_alternating"]


def test_spectral_refutations_and_catalogs():
    rf = core.rectangular_factorisation_report()
    assert rf["product_equals_M2"]
    assert rf["factor_supports"] == [2, 2, 2]
    assert all(rf["factor_has_1d_leg"])
    s7 = core.strassen7_certificate()
    assert s7["equals_M2_entrywise"] and s7["terms"] == 7
    mr = core.monomial_subrank_refutations_report()
    assert all(mr["checks"].values())
    c4 = core.cycle_graph_c4_report()
    assert c4["matches_tcsf_scope_claim"]
    ck = core.class_k_log_values_report()
    assert all(ck["checks"].values())
    el = core.endpoint_ledger_intersection_report()
    assert el["all_ok"]
    # exact class-K values
    assert ck["twisted"]["uniform_7"] == "18/7"
    assert ck["twisted"]["uniform_2by2"] == "10/3"
    assert ck["twisted"]["uniform_singletons"] == "2"
    assert ck["OA"]["uniform_7"] == "20/7"
    assert ck["OA"]["uniform_2by2"] == "4"
    # source quote hashes present and well-formed
    res = load_results()
    for src in res["sources"]:
        q = src.get("quotes", [])
        h = src.get("quote_sha256", [])
        assert len(q) == len(h)
        for quote, digest in zip(q, h):
            assert hashlib.sha256(quote.encode("utf-8")).hexdigest() == digest
