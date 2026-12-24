"""Tests for the Round-18 independent Wave-1 adversarial audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round18_wave1_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_wave1_audit"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())

TARGET_LANES = [
    "round18_heterodox",
    "round18_coherent_obstruction",
    "round18_algebraic_sep",
    "round18_ca_spacetime",
    "round18_mm_connection",
    "round18_geometry_compression",
    "round18_q2_proof",
    "round18_q2_adv",
]


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_wave1_audit"
    assert RESULTS["owner"] == "round18-wave1-audit"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18W1AUD-"
    assert RESULTS["command"] == "python3 -m experiments.round18_wave1_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_wave1_audit.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round18_wave1_audit.py" in MANIFEST["source_sha256"]
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_wave1_audit.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 14
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 14
    seen = set()
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == "R18W1AUD-%02d" % i
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round18-wave1-audit"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_banned_tokens():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_wave1_audit/core.py",
                "experiments/round18_wave1_audit/sections.py",
                "experiments/round18_wave1_audit/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_wave1_audit/core.py",
                "experiments/round18_wave1_audit/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        assert "import experiments" not in text
    # target modules must never be imported or edited by lane code
    for rel in ["experiments/round18_wave1_audit/core.py",
                "experiments/round18_wave1_audit/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "import round18_" not in text
        assert "from round18_" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"]
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0
    assert RESULTS["summary"]["checks_passed"] == len(checks)


def test_static_target_hashes():
    hashes = RESULTS["audited_target_sha256"]
    assert len(hashes) == len(TARGET_LANES) * 4
    for lane in TARGET_LANES:
        for rel in ["claims.tsv", "notes.md", "data/results.json"]:
            key = "experiments/%s/%s" % (lane, rel)
            p = ROOT / key
            assert p.exists(), key
            assert hashes[key] == hashlib.sha256(p.read_bytes()).hexdigest(), key
        tkey = "tests/test_%s.py" % lane
        tp = ROOT / tkey
        assert tp.exists(), tkey
        assert hashes[tkey] == hashlib.sha256(tp.read_bytes()).hexdigest(), tkey


def test_key_recomputations():
    rep = RESULTS["audit_reports"]

    # heterodox
    hd = rep["heterodox"]["hyperdeterminant_ranks"]
    assert hd["det_ghz_is_one"] and hd["det_w_is_zero"] and hd["det_d2_is_two"]
    assert hd["tangle_ghz"] == "1" and hd["tangle_w"] == "0" and hd["tangle_d2"] == "8/9"
    assert hd["R_D2_certified"] and hd["R_W_certified"]
    tp = rep["heterodox"]["twisted_pair"]
    assert tp["trivial"]["canonical_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert tp["pauli"]["canonical_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert tp["trivial"]["pt01_rank"] == 4 and tp["pauli"]["pt01_rank"] == 16
    assert tp["filter_witness"][1]["pt01_rank"] == 16
    tg = rep["heterodox"]["twisted_pair"]["trivial"]["rho01_trace"]
    assert tg == "16"
    cc = rep["heterodox"]["coherent_counterexample"]
    assert cc["T_values_expected_2_3_3_3_5_5_5_9"] and cc["Q_M_standard_is_one"]
    assert cc["Q_coherent_equals_two"] and cc["Q_M_not_GL_invariant"]
    pt = rep["heterodox"]["p_theta_rescaling"]["L_3_2"]
    assert pt["P_D2"] == "3/2 + (0)*log2(3)"
    assert pt["gap_equals_half_log2_32_over_27"] and pt["gap_positive"]
    w9 = rep["heterodox"]["wave9_constants"]
    assert w9["bracket_ok"] and w9["c_gt_sqrt6"] and w9["binomial_diagnostic_n_1_to_12_all_below"]
    assert rep["heterodox"]["n2_tricolored_witness"]["coefficients_match_expected"]
    ca5 = rep["heterodox"]["ca_n5_static_causal"]
    assert ca5["cuts_checked"] == 1022 and ca5["lambda_every_cut_equal"]
    assert ca5["min_radius1_depth_T1"] == 1 and ca5["min_radius1_depth_T2"] == 2

    # coherent obstruction
    tgt = rep["coherent_obstruction"]["target_table"]
    assert tgt["targets_n1_to_n8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert tgt["pauli_beats_target_all_n_ge_3"] and tgt["n2_pauli_obstructed"]
    gr = rep["coherent_obstruction"]["geometric_rank"]
    assert gr["GR4_trivial_n1"] == 4 and gr["GR4_pauli_n1"] == 3
    prof = rep["coherent_obstruction"]["profiles_and_invariants"]
    assert prof["pauli"]["fourier_support"] == 64
    assert prof["pauli"]["fourier_value_counts"] == {"-8": 16, "8": 48}
    assert prof["trivial"]["fourier_support"] == 16

    # algebraic separation
    gp = rep["algebraic_sep"]["group_profiles"]
    assert gp["count"] == 12 and all(r["profile_matches_universal"] for r in gp["records"])
    pt = rep["algebraic_sep"]["pt_invariants"]
    assert pt["separated_pair_count"] == 11
    ranks = {r["name"]: r.get("pt_rank") for r in pt["records"]}
    assert ranks["F2_2_trivial"] == 4 and ranks["F2_2_pauli"] == 16
    assert ranks["F2_4_k1"] == 64 and ranks["F2_4_k2"] == 256
    assert ranks["D4_trivial"] == 20 and ranks["Q8_trivial"] == 20
    coc = rep["algebraic_sep"]["cocycle_classification"]
    assert coc["fields"]["F_2^2"]["cocycle_dim"] == 4
    assert coc["fields"]["F_2^3"]["beta_map_rank"] == 3
    assert coc["fields"]["F_2^4"]["cocycle_counts_by_beta_rank"] == {
        "0": 32768, "2": 1146880, "4": 917504}
    assert coc["q_i_lu_reduction"]["solved"] == 16
    assert coc["fourier_gauge_dependence"]["support_distribution_all_16"] == {
        "16": 1, "64": 9, "256": 6}
    assert all(r["ok"] for r in rep["algebraic_sep"]["class_k_log_sums"]["rows"])

    # CA
    assert rep["ca_spacetime"]["formula"]["n_checked"] == 38
    spec = rep["ca_spacetime"]["spectrum"]
    assert spec["lambda_mismatches"] == 0 and spec["gram_spot_cuts"] == 172
    rd = rep["ca_spacetime"]["resource_and_depth"]
    assert rd["pinned_all_deterministic"] == [5, 8, 16, 32, 64]
    depths = {r["n"]: r["depth_Q"] for r in rd["depth_rows"]}
    assert depths[11] == 30 and depths[13] == 20 and depths[32] == 15 and depths[64] == 31

    # mm connection
    mm = rep["mm_connection"]["bounds_and_profiles"]
    assert mm["Q_M2_equals_2"] and mm["monomial_box_search"]["checked"] == 3375
    assert mm["monomial_box_search"]["best_r"] == 2 and mm["monomial_box_search"]["best_count"] == 16
    assert mm["slice_block_identity_ok"] and mm["min_nonzero_slice_rank"] == 2
    assert mm["rectangular_factorization_ok"] and mm["padding_ok"]
    ident = rep["mm_connection"]["identities"]
    assert ident["M2_tensor_M2_equals_M4"] and ident["M2_equals_T2_C3_up_to_local_maps"]
    assert ident["strassen_7_terms_equals_M2"]
    gg = rep["mm_connection"]["graphs_and_groups"]
    assert gg["K4_profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert gg["D4_Q8"]["D4"]["canonical_profile"] == [8, 8, 20, 8, 8, 8, 8]

    # geometry compression
    gs = rep["geometry_compression"]["slice_and_symbolic"]
    assert gs["wedderburn_conjugation_ok"] and gs["det_B_equals_det_X_squared"]
    assert gs["all_3x3_minors_divisible_by_det_X"] and gs["nonzero_3x3_minors"] == 8
    assert gs["cross_block_2x2_minor_squares"]
    assert gs["grid_rank_set_pauli"] == [2, 4]
    assert gs["grid_rank_set_triv"] == [1, 2, 3, 4]
    gf3 = rep["geometry_compression"]["gf3_compression"]
    assert gf3["classes_checked"] == 1600
    assert gf3["image_dim_histogram"] == {"3": 64, "4": 1536}
    assert gf3["max_independent_rank1_histogram"] == {"0": 576, "1": 768, "2": 256}
    assert gf3["diagonal_3space_count"] == 0
    mas = rep["geometry_compression"]["matroids_subspaces"]
    assert mas["gf3_subspaces_total"] == 212
    assert mas["gf3_distinct_invariant_rows"] == 25
    assert mas["gf3_nonzero_by_dim"] == {"0": 1, "1": 40, "2": 130, "3": 40, "4": 1}
    assert mas["dual_involution_ok"] and mas["contraction_ok"] and mas["eval_matroid_ok"]
    mp = rep["geometry_compression"]["minrank_powers"]
    assert mp["minrank_table_ok"] and mp["W_std_x2_equals_I4_tensor_M4"]
    assert mp["W_triv_x2_Fourier_diagonal"] and mp["tensor_power_ok"]
    assert mp["minrank_not_monotone"]

    # q2 cross-check
    q2 = rep["q2_crosscheck"]["crosscheck"]
    assert q2["slice_normal_form_identity_ok"]
    assert q2["box_ok"] and q2["naive_singular_inference_refuted"]


def test_verdict_ledger():
    ledger = RESULTS["verdict_ledger"]
    counts = ledger["counts"]
    assert set(counts) == {"confirmed", "qualified", "refuted", "open"}
    assert sum(counts.values()) == ledger["total"] == len(ledger["entries"])
    assert counts["confirmed"] > 0 and counts["qualified"] > 0 and counts["refuted"] == 0
    assert counts["open"] >= 1
    allowed = {"confirmed", "qualified", "refuted", "open"}
    for e in ledger["entries"]:
        assert e["verdict"] in allowed
        assert e["target_id"] and e["lane"] and e["evidence"] and e["note"]
    ids = [e["target_id"] for e in ledger["entries"]]
    assert "R18COBS-04" in ids and "R18MM-03" in ids and "R18COMP-09" in ids
    assert "R18MM-13" in ids


def test_discrepancy_register_and_sources():
    disc = RESULTS["discrepancy_register"]
    assert len(disc) >= 8
    assert all(d["id"] and d["target"] and d["detail"] for d in disc)
    ids = {d["id"] for d in disc}
    assert {"D1", "D2", "D3", "D4"} <= ids
    src = RESULTS["primary_sources"]
    assert len(src) >= 6
    for s in src:
        assert s["url"] and s["version"] and s["theorems_used"] and s["fetched"]
    by_id = {s["id"]: s for s in src}
    assert "1709.07851" in by_id["CVZ"]["url"]
    assert "2002.09472" in by_id["KMZ"]["url"]
    assert "1605.08416" in by_id["Kleinberg"]["url"]
    assert any("Theorem 3" in t for t in by_id["KMZ"]["theorems_used"])
    assert len(RESULTS["open_risks"]) >= 5


def test_no_target_claim_refuted_and_honest_limits():
    assert RESULTS["summary"]["verdict_counts"]["refuted"] == 0
    assert RESULTS["summary"]["target_files_hashed"] == len(TARGET_LANES) * 4
    assert RESULTS["audited_base_commit"] == "2bbe63a"
    assert set(RESULTS["summary"]["audited_lanes"]) == set(TARGET_LANES)
    # results must not contain unsupported float values or Fraction repr strings
    assert not _has_float(RESULTS)


def test_core_fast_recomputations_and_ledger_constant():
    # fast direct core calls (full rebuild is exercised by the manifest test)
    assert core.heterodox_wave9_report()["ok"]
    assert core.heterodox_n2_witness_report()["ok"]
    assert core.ca_formula_report()["ok"]
    assert core.ca_formula_report()["n_checked"] == 38
    counts = RESULTS["verdict_ledger"]["counts"]
    assert counts["refuted"] == 0
    assert all(v in ("confirmed", "qualified", "refuted", "open")
               for v in counts)
    # verdict counts recomputed from entries match the stored counts
    recomputed = {"confirmed": 0, "qualified": 0, "refuted": 0, "open": 0}
    for e in RESULTS["verdict_ledger"]["entries"]:
        recomputed[e["verdict"]] += 1
    assert recomputed == counts
