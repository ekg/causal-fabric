"""Tests for the Round-17 Wave-3 independent audit lane `round17_wave3_audit`.

These tests touch only this lane's owned files and read sibling lanes as
committed JSON/TSV data (never as Python imports).
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round17_wave3_audit import cores

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave3_audit"
RESULTS = LANE_DIR / "results.json"
MANIFEST = LANE_DIR / "manifest.json"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_hashes_and_schema(manifest):
    assert manifest["lane"] == "round17_wave3_audit"
    assert manifest["prefix"] == "R17W3AUD-"
    assert manifest["audited_head"].startswith("d2e2299")
    assert manifest["results_sha256"] == _sha(RESULTS)
    assert manifest["results_bytes"] == RESULTS.stat().st_size
    assert manifest["check_count"] == manifest["check_count"]
    for rel, want in manifest["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha(p) == want, rel
    assert manifest["audited_lanes"] == [
        "round17_balanced_adv",
        "round17_spectral_adv2",
        "round17_minfty_adv",
        "round17_ca_level5",
    ]
    assert manifest["claim_counts_audited"] == {
        "round17_balanced_adv": 12,
        "round17_spectral_adv2": 10,
        "round17_minfty_adv": 13,
        "round17_ca_level5": 11,
    }
    for lane, hashes in manifest["audited_artifact_sha256"].items():
        assert hashes["results_sha256"] == hashes["manifest_results_sha256"], lane


def test_own_claims_tsv_schema():
    rows = cores.read_claims_tsv("round17_wave3_audit")
    assert len(rows) == 12
    assert all(r["id"].startswith("R17W3AUD-") for r in rows)
    assert len({r["id"] for r in rows}) == 12
    assert {r["status"] for r in rows} <= {
        "proved", "independently reproduced", "conjectural", "refuted"
    }
    assert not any(r["status"] == "refuted" for r in rows)
    ref = [r for r in rows if r["id"] == "R17W3AUD-04"]
    assert ref and "Refutation" in ref[0]["claim"] and "R17BALADV-01" in ref[0]["claim"]


def test_summary_and_checks(results):
    s = results["summary"]
    assert s["check_count"] == 32
    assert s["check_failures"] == 0
    assert s["failed_checks"] == []
    assert s["all_ok"] is True
    names = [c["name"] for c in results["checks"]]
    assert len(names) == 32
    assert all(c["passed"] for c in results["checks"])
    for required in (
        "startup_web_search_recorded",
        "claim_schema_dynamic",
        "manifest_hashes_verified",
        "static_no_float_rng_clock_sibling_imports",
        "projector_u24_crossing_certificate",
        "cross_lane_tension_adjudicated",
        "verdict_ledger_complete",
        "no_substitution_audit",
    ):
        assert required in names, required


def test_startup_and_sources(results):
    assert results["startup_web_search"]["response_id"] == "my0b3uwwecaizq"
    arxivs = {s["arxiv"] for s in results["sources"]}
    for need in (
        "1709.07851v3", "2601.21553v2", "2604.01386v2", "2604.18283v2",
        "2611.34664v1", "2605.21738v2", "2503.22633v1", "0804.4447v1",
        "2007.15371v3", "1404.3586", "2212.06737v2",
    ):
        assert need in arxivs, need
    assert all(s["url"].startswith("https://arxiv.org/abs/") for s in results["sources"])


def test_claim_schema_and_discrepancy(results):
    schema = results["claim_schema"]
    assert {k: v["row_count"] for k, v in schema.items()} == {
        "round17_balanced_adv": 12,
        "round17_spectral_adv2": 10,
        "round17_minfty_adv": 13,
        "round17_ca_level5": 11,
    }
    assert schema["round17_balanced_adv"]["ids_prefixed"] is True
    assert schema["round17_spectral_adv2"]["ids_prefixed"] is False
    ids = [d["id"] for d in results["discrepancy_register"]]
    assert ids == ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]
    d1 = results["discrepancy_register"][0]
    assert d1["severity"] == "refutation"
    assert "R17BALADV-01" in d1["affected_claims"]
    assert "U_2^4" in d1["detail"]


def test_verdict_ledger(results):
    ledger = results["verdict_ledger"]
    assert len(ledger) == 46
    assert {x["verdict"] for x in ledger} <= {
        "replicated", "replicated_with_qualification", "underdetermined", "refuted"
    }
    refuted = [x for x in ledger if x["verdict"] == "refuted"]
    assert len(refuted) == 1
    assert refuted[0]["claim_id"] == "R17BALADV-12"
    assert any(x["claim_id"] == "R17BALADV-01" and x["verdict"] == "replicated" for x in ledger)
    spec03 = [x for x in ledger if x["claim_id"] == "R17SPEC2-03"]
    assert spec03 and spec03[0]["verdict"] == "replicated"
    expected_ids = (
        {f"R17BALADV-{i:02d}" for i in range(1, 13)}
        | {f"R17SPEC2-{i:02d}" for i in range(1, 11)}
        | {f"R17MINF-{i:02d}" for i in range(1, 14)}
        | {f"R17CA5-{i:02d}" for i in range(1, 12)}
    )
    assert {x["claim_id"] for x in ledger} == expected_ids
    counts = {}
    for x in ledger:
        counts[x["verdict"]] = counts.get(x["verdict"], 0) + 1
    assert counts == {"replicated": 29, "replicated_with_qualification": 16, "refuted": 1}
    assert len(results["underdetermined_findings"]) == 3


def test_registers(results):
    assert len(results["qualification_register"]) == 9
    assert len(results["open_risk_register"]) == 6
    assert any("omega>2" in r for r in results["open_risk_register"])
    assert all("Q" in q for q in results["qualification_register"])


def test_projector_certificate_direct():
    """Direct (results-independent) recomputation of the U_2^4 certificate."""
    proj = cores.recompute_projector_witness()
    assert proj["projector_diagnostics"]["(2,2)"]["trace"] == "40"
    assert proj["projector_diagnostics"]["(2,1,1)"]["trace"] == "45"
    assert proj["projector_diagnostics"]["(2,2)"]["idempotent"]
    assert proj["projector_diagnostics"]["(2,1,1)"]["idempotent"]
    assert proj["support_after_BC"] == 36
    assert proj["support_after_AB_after_BC"] == 384
    assert proj["norm_sq_after_both"] == "1/4"
    assert proj["order_AB_then_BC_nonzero"] is True
    assert proj["order_BC_then_AB_nonzero"] is False
    assert proj["witness_entropy_contribution"] == "5/4"
    assert proj["rank_sum_M_theta"] == "1"
    assert proj["strict_excess_over_rank_sum"] is True


def test_projector_certificate_recorded(results):
    p = results["recomputed"]["projector"]
    assert p["support_after_BC"] == 36
    assert p["support_after_AB_after_BC"] == 384
    assert p["norm_sq_after_both"] == "1/4"
    assert p["strict_excess_over_rank_sum"] is True
    cross = [c for c in results["checks"] if c["name"] == "cross_lane_tension_adjudicated"][0]
    assert cross["passed"] is True
    assert cross["details"]["refuted_claims"] == ["R17BALADV-12"]


def test_catalog_and_reduction_values(results):
    cat = results["recomputed"]["catalog"]
    assert all(v["profiles_equal"] for v in cat["pairs"].values())
    assert cat["OA_plus"]["profile"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert cat["T1_m1"]["profile"]["ranks"] == [8, 8, 8, 2, 4, 4, 4]
    assert cat["Delta4"]["profile"]["singleton_charpoly"] == ["1", "-1", "3/8", "-1/16", "1/256"]
    red = results["recomputed"]["reduction"]
    assert [red["m1"]["cuts"], red["m2"]["cuts"], red["m3"]["cuts"]] == [7, 15, 31]
    assert all(red[k]["all_rows_ok"] for k in ("m1", "m2", "m3"))
    obst = results["recomputed"]["obstructions"]
    assert obst["U3_slice"]["R_U3_lower"] == 4
    assert obst["U3_slice"]["minors"]["01"] == {"(0, 2, 0)": "-1"}
    assert obst["M2_slice"]["R_M2_lower"] == 5
    assert obst["T1_m1_slice"]["R_T1_lower"] == 9
    assert results["recomputed"]["strassen7"]["T1_m1_equals_T1"] is True


def test_diagonal_and_laminar(results):
    dg = results["recomputed"]["diagonal_4qubit"]
    assert dg["balanced_tensors"] == 80
    assert dg["profile_classes"] == 5
    assert dg["all_classes_size_16"] is True
    assert dg["all_cuts_flat_classes"] == 3
    assert dg["nonflat_cut_classes"] == 2
    assert dg["all_matched_classes_single_gl_orbit"] is True
    lam = results["recomputed"]["laminar"]
    assert lam["n4"]["laminar_subsets"] == 64
    assert lam["n4"]["nonlaminar_subsets"] == 64
    assert lam["n5"]["laminar_subsets"] == 832
    assert lam["n5"]["nonlaminar_subsets"] == 31936


def test_d4_q8_and_alp(results):
    d4q8 = results["recomputed"]["d4q8"]
    assert d4q8["support_sizes"] == [512, 512]
    assert d4q8["norms_sq"] == ["512", "512"]
    assert d4q8["D4_group"]["ok"] and d4q8["Q8_group"]["ok"]
    assert d4q8["U_D4_unitary"] and d4q8["U_Q8_unitary"] and d4q8["U_unitary"]
    assert d4q8["U_tensor_power_maps_D4_to_Q8"] is True
    alp = results["recomputed"]["alp"]
    assert alp["two_sqrt_sum_value"] == 1586
    assert alp["value_at_rho_one_third"] == 674
    assert alp["min_p_q"] == 4096
    assert alp["condition_min_gt_two_sqrt_sum"] is True
    assert alp["strict_gap_at_rho_one_third"] is True


def test_minfty_values(results):
    m = results["recomputed"]["minfty"]
    assert m["rank_mass_bound"]["U2_b_1_3_rA_b"] == "2/3"
    assert m["rank_mass_bound"]["strictly_below_1"] is True
    assert all(v["all_cuts_match_expected"] for v in m["filtered_U4"].values())
    assert m["operations"]["direct_sum_alpha"] == "5/7"
    assert m["operations"]["direct_sum_formula_holds"] is True
    assert m["operations"]["tensor_product_formula_holds"] is True
    assert m["operations"]["direct_sum_U2_U2_equals_U4"] is True
    assert m["bipartite_counterexample"]["profiles_differ"] is True
    assert m["q23_witness"]["balanced_P4_prime"] is True
    assert m["q23_witness"]["minrank_P4_is_3"] is True


def test_ca_values(results):
    ca = results["recomputed"]["ca"]
    rt = ca["rule150"]
    assert rt["bridge_inequality_checks"] == 80
    assert rt["bridge_inequality_failures"] == 0
    assert rt["all_lambda_mismatches_zero"] is True
    assert rt["all_transfer_identities"] is True
    rows = {(r["N"], r["T"]): r for r in rt["rows"]}
    assert rows[(5, 1)]["cost_A"]["W"] == 20 and rows[(5, 1)]["cost_B"]["W"] == 30
    assert rows[(5, 1)]["cost_A"]["D1"] == 1 and rows[(5, 1)]["cost_B"]["D1"] == 2
    assert rows[(7, 1)]["cost_B"]["D1"] == 6 and rows[(7, 1)]["cost_B"]["W"] == 56
    assert rows[(7, 2)]["cost_A"]["W"] == rows[(7, 2)]["cost_B"]["W"] == 42
    assert rows[(8, 2)]["trivial_self_pair"] is True
    assert ca["gram"]["cuts_checked"] == 12 and ca["gram"]["mismatches"] == 0
    cen = ca["census_nonlinear"]["circulant_census"]
    assert [cen[str(n)]["class_count"] for n in (2, 3, 4, 5, 6, 7)] == [4, 8, 16, 27, 58, 107]
    assert all(cen[str(n)]["all_size2_classes_are_duality_pairs"] for n in (2, 3, 4, 5, 6, 7))
    nl = ca["census_nonlinear"]["nonlinear"]
    assert nl["N3"]["unique_tensors_across_T"] == 256
    assert nl["N3"]["min_depth_histogram"] == {"1": 256}
    assert nl["N3"]["T1_profile_classes"] == 72
    assert nl["N4"]["unique_tensors_across_T"] == 457
    assert nl["N4"]["min_depth_histogram"] == {"1": 256, "2": 201}
    assert nl["N4"]["filter_signature_classes"] == 162
    assert nl["N4"]["filter_mixed_depth_classes"] == 1
    assert nl["N4"]["no_cross_depth_matched_complete_spectrum"] is True
    dist = nl["N4"]["mixed_resolution"][0]["distinguishing_cut"]
    assert dist["cut_mask"] == 21
    assert dist["depth1"][0] == 4 and dist["depth2"][0] == 2


def test_static_and_no_substitution(results):
    static = results["static_audit"]
    for lane, info in static.items():
        assert info["float_literals"] == 0, lane
        assert info["forbidden_imports"] == [], lane
        assert info["sibling_lane_imports"] == [], lane
        assert info["verdict"] == "clean", lane
    nsa = results["no_substitution_audit"]
    assert nsa["own_sibling_imports"] == []
    assert nsa["own_float_literals"] == 0
    assert nsa["own_forbidden_imports"] == []
    assert nsa["all_targets_match_manifests"] is True
    assert nsa["sibling_lanes_read_as_data_only"] is True


def test_own_sources_have_no_floats_or_sibling_imports():
    own = sorted(LANE_DIR.glob("*.py")) + [Path(__file__)]
    for f in own:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail(f"float literal in {f}")
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert not (a.name.startswith("experiments.round17")
                                and "round17_wave3_audit" not in a.name), (f, a.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod.startswith("experiments.round17"):
                    assert "round17_wave3_audit" in mod, (f, mod)


def test_sibling_cross_check_agreement(results):
    xc = results["sibling_cross_check"]
    assert all(v is True for v in xc["agreement"].values()), xc["agreement"]
    assert xc["balanced_adv"]["all_ok"] is True
    assert xc["balanced_adv"]["finite_checks_count"] == 17
    assert xc["spectral_adv2"]["d4q8_ok"] is True
    assert xc["spectral_adv2"]["projector_traces"] == ["40", "45"]
    assert xc["minfty_adv"]["check_failures"] == 0
    assert xc["ca_level5"]["bridge_inequality_checks"] == 80
    assert xc["ca_level5"]["gram_spot_cuts"] == 12


def test_rebuild_is_deterministic_and_matches_manifest(manifest):
    rebuilt = cores.jsonable(cores.build_all())
    blob = (json.dumps(rebuilt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    assert hashlib.sha256(blob).hexdigest() == manifest["results_sha256"]
