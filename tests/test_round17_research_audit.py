"""Tests for the Round-17 research-lane audit (round17_research_audit).

The audit itself is deterministic and offline; the network evidence lives in
committed snapshots produced by ``fetch_primary.py``.  These tests verify the
snapshot structure, the manifest/hash contract, the exact audit checks and key
verdict values, and that no sibling lane file was modified.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_research_audit import core

LANE_DIR = core.LANE_DIR
DATA_DIR = core.DATA_DIR
ROOT = core.ROOT


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def results() -> dict:
    return json.loads((DATA_DIR / core.RESULTS_FILE).read_text())


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads((LANE_DIR / "manifest.json").read_text())


@pytest.fixture(scope="module")
def evidence() -> tuple:
    return core.load_evidence()


# ---------------------------------------------------------------------------
# Startup, provenance and snapshot structure
# ---------------------------------------------------------------------------


def test_startup_web_search_recorded(results):
    ws = results["web_search_startup"]
    assert ws["available"] is True
    assert ws["provider"] == "openai"
    assert re.fullmatch(r"[a-z0-9]{10,}", ws["response_id"])
    assert ws["checked_on"] == "2026-12-23"


def test_primary_evidence_snapshot(evidence, results):
    primary, lit = evidence
    artifacts = primary["artifacts"]
    assert len(artifacts) == 26
    assert all(rec["matches_openai_lane"] for rec in artifacts.values())
    # every required phrase is present with a consistent window
    n = 0
    for name, rec in artifacts.items():
        for phrase, win in (rec.get("phrases") or {}).items():
            n += 1
            assert win is not None, (name, phrase)
            assert core._phrase_window_consistent(win, phrase), (name, phrase)
    assert n >= 60
    # PDF page checks
    pages = [row for rec in artifacts.values() for row in rec.get("pages_checked", [])]
    assert len(pages) == 41
    assert all(row["found_on_page"] for row in pages)
    # printed-label counts reproduce 209 -> 211 with the two new labels
    assert artifacts["euclid_original_pdf"]["printed_label_count"]["count"] == 209
    assert artifacts["euclid_revised_pdf"]["printed_label_count"]["count"] == 211
    assert results["primary_evidence"]["printed_label_counts"] == {
        "orig": 209, "rev": 211, "extra": ["Proposition 5.2", "Theorem 5.3"]}
    # build dir diff
    diff = primary["build_dir_diff"]
    assert diff["file_count"] == 25
    assert sorted(diff["changed"]) == ["ew.tex", "intro.tex", "prices.tex",
                                       "references.bib", "style.tex"]
    assert len(diff["identical"]) == 20
    assert diff["details"]["intro.tex"]["unified_diff_lines"] == 26
    assert diff["details"]["prices.tex"]["unified_diff_lines"] == 29
    assert diff["details"]["ew.tex"]["unified_diff_lines"] == 20
    # literature snapshot
    assert len(lit) == 8
    lit_quotes = sum(len(rec.get("phrases") or {}) for rec in lit.values())
    assert lit_quotes >= 55
    for aid, rec in lit.items():
        for phrase, win in (rec.get("phrases") or {}).items():
            assert win is not None and core._phrase_window_consistent(win, phrase), (aid, phrase)
    assert lit["2611.34664"]["meta"]["authors"] == ["Vrana, Péter", "Zuiddam, Jeroen"]
    assert lit["2611.34664"]["meta"]["version_dates"]["1"] == "25 Nov 2026"


def test_manifest_hashes_match_files(manifest):
    assert manifest["results_file"] == "data/results.json"
    assert sha256(DATA_DIR / core.RESULTS_FILE) == manifest["results_sha256"]
    assert (DATA_DIR / core.RESULTS_FILE).stat().st_size == manifest["results_bytes"]
    assert manifest["lane"] == core.LANE
    assert manifest["prefix"] == core.PREFIX
    assert manifest["round"] == 17
    for rel, want in manifest["source_sha256"].items():
        assert sha256(ROOT / rel) == want, rel


def test_deterministic_rerun_matches_committed(results):
    fresh = core.build_results()
    payload = json.dumps(fresh, indent=1, sort_keys=True)
    committed = (DATA_DIR / core.RESULTS_FILE).read_text().strip()
    assert payload == committed
    assert fresh["summary"]["ok"] is True
    assert fresh["summary"]["check_failures"] == 0


# ---------------------------------------------------------------------------
# Exact mathematics spot checks
# ---------------------------------------------------------------------------


def test_openai_tensor_and_price_certificates(results):
    t = results["lane_audits"]["openai"]["tensor_certificates"]
    assert t["profile_equal_d_scan"] == [3]
    for d in ("2", "3", "4", "5", "25"):
        row = t["by_d"][d]
        assert row["gram_matches_expected"] and row["spectrum_D_equals_U"]
        assert row["flatten_ranks_all_d"] and row["norm2_expected_3_d_minus_1"]
        assert row["gl_map_L_Linv_identity"] and row["gl_map_reconstructs_D_from_Y"]
    p = results["lane_audits"]["openai"]["price_certificates"]
    assert p["first_positive_d"] == 25
    assert p["g24"] == -459 and p["g25"] == 73
    assert p["d25_integer_certificate"] == [15625, 15552, 73]
    assert p["border_degeneration_identity_d2"]["ok"] is True
    assert p["d2_bounds_cubes"]["strict_separation_derived"] is False
    assert p["d3_bounds_cubes"]["straddles"] is True
    mm = results["lane_audits"]["openai"]["mm94_adelic"]
    assert mm["D_star_111"] == "8/3" and mm["ratio_6_over_D"] == "9/4"
    assert mm["decoder_identity_all_ok"] and mm["adelic_gap_strictly_increasing"]


def test_spectral_exact_certificates(results):
    s = results["lane_audits"]["spectral"]
    assert s["catalog_mismatches"] == []
    iso = s["d111_isomorphism"]
    assert iso["isomorphism_ok"] and iso["D111_support_tight"]
    assert iso["rank4_decomposition_ok"] and iso["Q_tilde_D_equals_3"]
    assert iso["U3_standard_support_tight"] is False
    assert iso["U3_standard_support_nontight_witness"]
    g = s["gamma_grid"]
    assert (g["count"], g["boundary"], g["interior"]) == (28, 18, 10)
    assert all(g["checks"].values())
    assert s["graph_tensor"]["all_cuts_ok"] and s["graph_tensor"]["balanced"]
    assert all(s["graph_tensor"]["reconstruction_family_cases"].values())
    assert s["noncrossing_counts"]["k=3"]["crossing_pair_count"] == 0
    assert s["noncrossing_counts"]["k=3"]["laminar_subset_count"] == 8
    assert s["noncrossing_counts"]["k=4"]["crossing_pair_count"] == 3
    assert s["noncrossing_counts"]["k=4"]["laminar_subset_count"] == 64
    assert s["boundary_rigidity"]["det_H"] == "-16"
    assert s["boundary_rigidity"]["inverse_returns_T0"] is True
    assert s["cw_interval_checks"]["table_value_3_930872_lt_3_931"] is True


def test_regular_exact_certificates(results):
    r = results["lane_audits"]["regular"]
    assert r["entropy_scaling"]["scaling_identity_holds"] is True
    assert r["rooted_t2_witness"]["rooted_measure"] == [["1/3", "1/9"], ["2/3", "8/9"]]
    assert r["rooted_t2_witness"]["rooted_measure_in_M_Delta2"] is False
    assert r["mass_bound"]["mass_bound_lt_1"] is True
    gl = r["group_lu"]
    for key in ("D4_Q8_U_unitary", "D4_Q8_algebra_iso", "D4_Q8_coeff_e_preserved",
                "D4_Q8_tensor_map_ok", "Z4_Z2xZ2_U_unitary", "Z4_Z2xZ2_tensor_map_ok"):
        assert gl[key] is True, key
    assert gl["D4_Q8_support_sizes"] == [512, 512]
    assert gl["D4_Q8_mapped_entries"] == 512
    assert gl["Z4_Z2xZ2_support_sizes"] == [64, 64]
    oa = r["oa_ame"]
    assert oa["profiles_equal"] and oa["all_cuts_flat"]
    assert oa["rank_equals_border_rank_16"] and oa["uniform_theta_bits"] == "20/7"
    assert oa["ranks_by_cut_size"] == {"1": [4], "2": [16], "3": [4]}
    ca = r["rule150"]
    assert ca["P_power_3_is_identity"] and ca["d_N"] == 3 and ca["cuts"] == 1022
    assert ca["lambda_mismatches_P_vs_P2"] == 0 and ca["lambda_formula_ok"]
    assert ca["lambda_distribution"] == {"1": 20, "2": 90, "3": 300, "4": 540, "5": 72}
    assert ca["depth1_rules_matching_P2"] == []
    assert ca["rule150_depth2_equals_P2"] is True


def test_realize_exact_certificates(results):
    re_audit = results["lane_audits"]["realize"]
    assert re_audit["geoexist_axiom_phrases_missing"] == []
    assert all(row["perimeter_is_2"] and row["triangle_ok"] and row["pairs_sum_ge_1"]
               for row in re_audit["pair_delta_rows"])
    assert all(row["matches_expected"] for row in re_audit["pair_delta_rows"])
    assert re_audit["rank_additivity_pairs"] == 16
    assert all(re_audit["cw_scope"].values())


# ---------------------------------------------------------------------------
# Verdict ledger, qualifications, novelty
# ---------------------------------------------------------------------------


def test_verdict_ledger(results):
    ledger = results["verdict_ledger"]
    assert len(ledger) == 43
    verdicts = {}
    for row in ledger:
        verdicts[row["verdict"]] = verdicts.get(row["verdict"], 0) + 1
    assert verdicts == {"confirmed": 38, "confirmed_with_qualification": 5}
    assert results["summary"]["promoted_claims_refuted"] == []
    ids = [row["id"] for row in ledger]
    assert len(set(ids)) == len(ids)
    lanes = {row["lane"] for row in ledger}
    assert {"openai", "spectral", "regular", "realize"} <= lanes


def test_qualification_register(results):
    quals = results["qualification_register"]
    assert [q["id"] for q in quals] == [f"Q-0{i}" for i in range(1, 10)]
    text = json.dumps(quals)
    assert "Vrana" in text and "references.bib" in text
    assert "M_3^dagger M_3" in text
    assert "3.930872" in text


def test_novelty_ledger(results):
    novelty = results["novelty_ledger"]
    assert len(novelty) == 26
    classes = {row["classification"] for row in novelty}
    assert classes <= {"established_literature", "independently_reproduced",
                       "original_reduction", "original_theorem", "conditional", "open"}
    assert any(row["classification"] == "open" and "universal spectral point" in row["result"]
               for row in novelty)


def test_citation_audit_flags(results):
    ca = results["citation_audit"]
    historical = ca["initial_flags"]
    assert historical["spectral_2611_34664"] is True
    assert historical["regular_1709_07851_year"] is True
    assert historical["realize_1709_07851_no_version_date"] is True
    assert ca["post_remediation_clean"] is True
    assert ca["issues"] == []
    flags = ca["flags"]
    assert all(v is False for v in flags.values())
    assert "\n".join(ca["issues"]) == ""


# ---------------------------------------------------------------------------
# Hygiene, contract and read-only guarantees
# ---------------------------------------------------------------------------


def test_provenance_staleness_finding(results):
    scan = results["manifest_and_hygiene_audit"]["provenance_scan"]
    assert scan["regular"]["entries"] == 6
    assert scan["regular"]["stale"] == []
    for lane in ("openai", "spectral", "realize"):
        assert scan[lane]["entries"] == 0
    ledger = {row["id"]: row for row in results["verdict_ledger"]}
    assert ledger["V-62"]["verdict"] == "confirmed"
    assert "633bad3b" in ledger["V-62"]["evidence"] or "6/6" in ledger["V-62"]["evidence"]


def test_claims_ledger_contract():
    rows = list(csv.reader((LANE_DIR / "claims.tsv").open(newline=""), delimiter="\t"))
    header, body = rows[0], rows[1:]
    assert header == ["id", "claim", "status", "evidence", "source", "assumptions",
                      "strongest_objection", "owner", "round"]
    assert len(body) == 13
    ids = [row[0] for row in body]
    assert ids == [f"{i:02d}" for i in range(1, 14)]
    allowed = {"proved", "independently reproduced", "numerically supported",
               "conjectural", "refuted"}
    assert {row[2] for row in body} <= allowed
    assert all(row[7] == "round17-research-audit" for row in body)
    assert all(row[8] == "17" for row in body)
    # the registered prefix is present in tools/build_claims.py
    registry = (ROOT / "tools/build_claims.py").read_text()
    assert "experiments/round17_research_audit/claims.tsv" in registry
    assert '"R17RESAUD-"' in registry


def test_no_floats_no_sibling_imports_no_network():
    results = json.loads((DATA_DIR / core.RESULTS_FILE).read_text())
    assert core._scan_floats(results) == []
    for name in ("core.py", "run_all.py"):
        text = (LANE_DIR / name).read_text()
        assert not re.search(r"^\s*(from|import)\s+\S*round17_", text, re.M)
        assert not re.search(r"^\s*(import|from)\s+(random|time|datetime|secrets)\b", text, re.M)
        assert "urllib" not in text and "requests" not in text
    # core.py must not access the network or read sibling results as truth
    core_text = (LANE_DIR / "core.py").read_text()
    assert "subprocess" not in core_text
    assert "socket" not in core_text


def test_network_only_in_fetch_script():
    fetch_text = (LANE_DIR / "fetch_primary.py").read_text()
    assert "subprocess" in fetch_text and "curl" in fetch_text
    # run_all must not call the fetch script
    run_text = (LANE_DIR / "run_all.py").read_text()
    assert "import fetch_primary" not in run_text
    assert "fetch_primary.main" not in run_text
    assert "subprocess" not in run_text


def test_sibling_lanes_unmodified():
    """The audit is read-only: every sibling manifest still matches its files."""
    for lane in core.SIBLING_LANES:
        base = ROOT / "experiments" / f"round17_{lane}"
        manifest = json.loads((base / "manifest.json").read_text())
        results_path = base / manifest["results_file"]
        assert sha256(results_path) == manifest["results_sha256"], lane
        for rel, want in manifest["source_sha256"].items():
            assert sha256(ROOT / rel) == want, (lane, rel)


def test_check_log_complete(results):
    checks = results["checks"]
    assert len(checks) == results["summary"]["check_count"] >= 60
    assert all(row["ok"] for row in checks)
    names = {row["name"] for row in checks}
    for required in (
        "evidence_hashes_reproduced_26_of_26",
        "evidence_printed_label_counts_209_211",
        "finding_openai_revision_omits_two_changed_files",
        "openai_theorem11_12_conditional_structure",
        "openai_d25_threshold",
        "openai_d2_d3_underdetermined",
        "spectral_Q_tilde_U3_via_tight_D111",
        "spectral_catalog_recomputed_matches_sibling",
        "regular_group_lu_certificates",
        "regular_rule150_n5",
        "realize_conditional_logic_and_cw_scope",
        "manifests_and_claims_contract_four_lanes",
        "provenance_staleness_scan",
    ):
        assert required in names, required


def test_small_exact_helpers():
    # entropy sign convention: H = -sum w log2(atom)
    h = core.entropy_from_atoms({Fraction(1, 4): Fraction(1, 4), Fraction(3, 4): Fraction(3, 4)})
    # -1/4*(-2) - 3/4*(log2 3 - 2) = 1/2 + 3/2 - (3/4)log2 3 = 2 - (3/4) log2 3
    assert h == {2: Fraction(2), 3: Fraction(-3, 4)}
    # GF(2) rank and CA transfer
    assert core.rank_gf2([0b101, 0b011, 0b110]) == 2
    P = core.ca_transfer_rule150(5)
    P3 = core.gf2_compose(core.gf2_compose(P, P), P)
    assert P3 == [1 << i for i in range(5)]
