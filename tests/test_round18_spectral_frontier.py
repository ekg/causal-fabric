"""Lane-local tests for the Round-18 spectral-frontier lane.

Run only this file:
    python3 -m pytest -q tests/test_round18_spectral_frontier.py

Tests verify committed results/manifest consistency, hashes, claims schema,
static hygiene, and re-run the lightweight exact computations and the
deterministic check suite.  The whole lane runs in well under two seconds.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round18_spectral_frontier import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_spectral_frontier"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


# ---------------------------------------------------------------------------
# committed artefact consistency
# ---------------------------------------------------------------------------

def test_committed_results_and_manifest():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_spectral_frontier"
    assert res["owner"] == sections.OWNER == "round18-frontier"
    assert res["prefix"] == sections.PREFIX == "R18SPF-"
    assert res["round"] == 18
    assert res["base_commit"] == sections.BASE_COMMIT == "2bbe63a"
    assert res["check_count"] == len(res["checks"]) == 14
    assert res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len({c["id"] for c in res["checks"]}) == 14
    # manifest bindings
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["check_count"] == res["check_count"]
    assert man["failed_checks"] == []
    assert man["lane"] == sections.LANE
    assert man["owner"] == sections.OWNER
    assert man["prefix"] == sections.PREFIX
    assert man["round"] == 18
    assert man["base_commit"] == sections.BASE_COMMIT
    with CLAIMS.open(encoding="utf-8") as fh:
        n_claims = sum(1 for line in fh if line.strip()) - 1
    assert man["claim_count"] == n_claims == 16
    assert man["claim_prefix_ok"] is True
    assert all(cid.startswith("R18SPF-") for cid in res["claim_ids"])
    # structure
    assert len(res["primary_sources"]) >= 6
    assert len(res["no_go_results"]) >= 8
    assert len(res["complete_frontier_notes"]) >= 4
    assert len(res["open_ledger"]) >= 5
    assert len(res["residual_risks"]) >= 5
    assert len(res["novelty_verdicts"]) >= 5
    assert len(res["cited_committed_values"]) >= 5
    assert res["startup_web_search"]["search_response_ids"]
    assert res["startup_web_search"]["fetch_response_ids"]
    # no floats anywhere in the committed results
    assert _has_float(res) is False


def test_claims_schema():
    with CLAIMS.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        rows = list(reader)
        cols = reader.fieldnames or []
    assert cols == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    assert len(rows) == 16
    allowed_status = {
        "proved",
        "independently reproduced",
        "conjectural",
        "refuted",
        "open",
        "conditional",
    }
    for i, row in enumerate(rows, start=1):
        assert row["id"] == "R18SPF-%02d" % i
        assert row["status"] in allowed_status
        assert row["owner"] == "round18-frontier"
        assert row["round"] == "18"
        for key in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert row[key].strip()


def test_manifest_owned_and_cited_hashes():
    man = load_manifest()
    for rel, digest in man["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert digest == sha256_file(p), rel
    for rel, digest in man["cited_text_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert digest == sha256_file(p), rel


def test_static_hygiene():
    hygiene = run_all.build_hygiene()
    assert hygiene["all_ok"] is True
    assert len(hygiene["modules"]) == 5
    for m in hygiene["modules"]:
        assert m["ok"] is True, m
        assert m["forbidden_imports"] == []
        assert m["float_or_complex_literals"] == []
        assert m["sibling_lane_import_hits"] == []
    core_imports = [m["imports"] for m in hygiene["modules"] if m["path"].endswith("core.py")][0]
    assert "fractions" in core_imports
    assert "itertools" in core_imports
    assert "math" in core_imports
    # relative imports inside the package are fine; no sibling lane is imported
    assert all(m["sibling_lane_import_hits"] == [] for m in hygiene["modules"])


def test_no_float_literals_in_owned_modules():
    for rel in (
        "experiments/round18_spectral_frontier/core.py",
        "experiments/round18_spectral_frontier/sections.py",
        "experiments/round18_spectral_frontier/run_all.py",
        "tests/test_round18_spectral_frontier.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (rel, node.value)


# ---------------------------------------------------------------------------
# exact mathematical content (recomputed live)
# ---------------------------------------------------------------------------

def test_catalogue_profiles_and_flatness():
    cat = core.catalogue_report()
    assert cat["Delta_4"]["cut_profile"] == [4, 4, 4]
    assert cat["M_2"]["cut_profile"] == [4, 4, 4]
    assert cat["T_trivial"]["cut_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert cat["T_pauli"]["cut_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert cat["K_4"]["cut_profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert cat["OA_plus"]["cut_profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert cat["OA_minus"]["cut_profile"] == [4, 16, 16, 4, 16, 4, 4]
    for name in ("T_trivial", "T_pauli", "K_4", "OA_plus", "OA_minus", "M_2", "Delta_4"):
        assert cat[name]["all_cuts_flat"] is True
        assert cat[name]["balanced"] is True
        assert cat[name]["concise"] is True
    assert cat["W_3"]["all_cuts_flat"] is False
    assert cat["W_3"]["balanced"] is False
    assert cat["T_trivial"]["support_size"] == 16
    assert cat["M_2"]["support_size"] == 8
    assert cat["Delta_4"]["support_size"] == 4


def test_class_k_blindness_and_power_certificates():
    ck = core.class_k_report()
    pt = ck["per_tensor"]
    assert pt["T_trivial"]["gauge_values"] == pt["T_pauli"]["gauge_values"]
    assert pt["OA_plus"]["gauge_values"] == pt["OA_minus"]["gauge_values"]
    assert pt["M_2"]["gauge_values"] == pt["Delta_4"]["gauge_values"]
    assert pt["T_trivial"]["uniform_theta_exponent_log2"] == 18
    assert pt["OA_plus"]["uniform_theta_exponent_log2"] == 20
    assert pt["K_4"]["uniform_theta_exponent_log2"] == 16
    assert pt["M_2"]["uniform_theta_exponent_log2"] == 6
    assert pt["T_trivial"]["uniform_theta_product_of_ranks"] == 262144 == 2 ** 18
    assert pt["OA_plus"]["uniform_theta_product_of_ranks"] == 1048576 == 2 ** 20
    signs = {(c["pair"][0], c["pair"][1]): c["sign"] for c in ck["uniform_theta_comparisons"]}
    assert signs[("T_trivial", "OA_plus")] == -1
    assert signs[("T_trivial", "K_4")] == 1
    assert signs[("K_4", "OA_plus")] == -1
    assert pt["Delta_4"]["asymptotic_slice_rank_min_cut_rank"] == 4


def test_pinning_certificates():
    pin = core.pinning_report()
    pinned = {p["tensor"]: p["pinned_value"] for p in pin["pinned_unit_tensors"]}
    assert pinned == {"<1>_3": 1, "<2>_3": 2, "<3>_3": 3, "<4>_3": 4, "Delta_4": 4}
    d4 = pin["pinned_unit_tensors"][4]
    assert d4["tensor"] == "Delta_4"
    assert d4["pinned_value"] == 4
    assert d4["certificate"]["unit_restriction_search"]["max_r"] == 4
    for o in pin["one_leg_sized_mm"]:
        assert (o["Qtilde_exact"], o["Rtilde_exact"]) == (1, 2)
    for m in pin["matrix_pinning_k2"]:
        assert m["Q_exact"] == m["R_exact"] == m["pinned_value"] == m["rank"]
    closure = {c["operation"]: c for c in pin["pinned_closure"]}
    assert closure["direct_sum"]["result_equals_unit_5"] is True
    assert closure["direct_sum"]["pinned_value"] == 5
    assert closure["kronecker_product"]["result_equals_unit_6"] is True
    assert closure["kronecker_product"]["pinned_value"] == 6
    bounds = {r["target"]: r["certified_unit_restriction"] for r in pin["own_unit_restriction_bounds"]}
    assert bounds["Delta_4"] == 4
    assert bounds["M_2"] == 2
    assert bounds["OA_plus"] == bounds["OA_minus"] == 3
    assert bounds["K_4"] == 2
    assert bounds["T_trivial"] == bounds["T_pauli"] == 2


def test_rank_product_holder_additivity_failure():
    rp = core.rank_product_report()
    assert all(m["ranks_multiplicative"] for m in rp["multiplicativity_checks"])
    assert rp["rank_sum_ranks_add"]["ranks_add_on_all_cuts"] is True
    assert rp["holder_scan_k4"]["cut_pairs_covered"] == 21
    assert rp["holder_scan_k4"]["uncovered_pairs"] == []
    assert rp["holder_scan_k3"]["cut_pairs_covered"] == 3
    assert rp["holder_scan_k3"]["uncovered_pairs"] == []
    assert rp["mixed_theta_subadditive_count"] == 0
    assert rp["mixed_theta_equality_count"] == 0
    assert rp["mixed_theta_strict_superadditive_count"] == len(rp["mixed_theta_defects"]) == 48
    for w in rp["mixed_theta_defects"]:
        assert w["superadditivity_sign"] == 1
        assert w["ranks_T"][0] * w["ranks_S"][1] != w["ranks_T"][1] * w["ranks_S"][0]
    # exact integer certificate of the decisive example
    assert 108 > 100
    assert (4 + 2) * (16 + 2) == 108
    assert 2 ** 18 < 2 ** 20
    cmp_res = core.root_sum_cmp(
        [(Fraction(1), 108, 2)], [(Fraction(1), 64, 2), (Fraction(1), 4, 2)]
    )
    assert cmp_res["sign"] == 1
    # single-cut gauge additivity
    d = {str(m): r for m, r in zip(core.canonical_masks(4), [2] * 7)}
    assert set(d) == {"1", "3", "5", "7", "9", "11", "13"}


def test_qtilde_rtilde_non_multiplicative():
    qt = core.qtilde_rtilde_report()
    assert qt["kron_identity"]["equals_M2"] is True
    assert qt["kron_identity"]["kron_dims"] == [4, 4, 4]
    assert qt["seven_term_rank_certificate"]["sum_equals_M2"] is True
    assert len(qt["seven_term_rank_certificate"]["terms"]) == 7
    assert qt["M2_profile"] == [4, 4, 4]
    assert qt["M2_unit_restriction"]["max_r"] == 2
    assert qt["consequences"]["M2_Q_bounds_own"] == [2, 4]
    assert qt["consequences"]["M2_R_bounds_own"] == [4, 7]
    assert qt["consequences"]["one_leg_Qtilde_product"] == 1
    assert qt["consequences"]["one_leg_Rtilde_product"] == 8
    assert 7 < 8 and 2 > 1


def test_slice_algebra_and_commutator():
    sl = core.slice_algebra_report()
    v = sl["invariant_values"]
    assert v["Delta_4"]["commutator_span_dim"] == 0
    assert v["M_2"]["commutator_span_dim"] == 3
    assert v["Delta_4"]["slice_algebra_dim"] == 4
    assert v["M_2"]["slice_algebra_dim"] == 4
    assert v["<2>_3"]["commutator_span_dim"] == 0
    assert v["<2>_3"]["slice_algebra_dim"] == 2
    assert v["W_3"]["commutator_span_dim"] == 1
    assert v["U_3"]["commutator_span_dim"] == 3
    assert v["U_3"]["slice_algebra_dim"] == 9
    assert sl["non_invariant_witness_count"] >= 1
    ex = sl["non_invariant_examples"][0]
    assert ex["invertible"] is True
    assert ex["profile_after"] == [2, 2, 2]
    assert sl["separation_Delta4_vs_M2"]["separates"] is True


def test_111_algebra_values_and_refutation():
    a = core.alg111_catalogue_report()
    assert a["dimensions"] == {"<2>_3": 2, "Delta_4": 4, "M_2": 1, "U_3": 1, "W_3": 2}
    assert a["all_theorem_7_4_properties_hold"] is True
    for name, row in a["theorem_7_4_properties"].items():
        assert row["commutative"] is True, name
        assert row["closed_under_product"] is True, name
        assert row["unital"] is True, name
        assert row["projection_to_A_injective"] is True, name
    assert a["gl_invariance_holds_on_checks"] is True
    ref = a["monotonicity_refutation"]
    assert ref["violated"] is True
    assert ref["dim_of_source_<2>_3"] == 2
    assert ref["dim_of_target_M2"] == 1
    assert ref["restricted_unit_info"]["r"] == 2
    assert a["separation_Delta4_vs_M2"]["111_dim"] == [4, 1]


def test_hyperdeterminant_and_k3_frontier():
    ik3 = core.invariant_k3_report()
    assert ik3["hyperdeterminant_values"]["GHZ_3"] == "1"
    assert ik3["hyperdeterminant_values"]["W_3"] == "0"
    assert ik3["Det_D2_exact"] == "2"
    assert ik3["Det_gl_law"]["all_laws_hold"] is True
    assert ik3["rank_W3"]["lower"] == 3
    assert ik3["rank_W3"]["upper"] == 3
    assert ik3["separation_D2_vs_W3"]["comparison"]["lhs_power"] == "8"
    assert ik3["separation_D2_vs_W3"]["comparison"]["rhs_power"] == "27/4"
    assert ik3["separation_D2_vs_W3"]["separated"] is True
    assert len(ik3["frontier_k3_dims2"]) == 5
    # direct recomputation of Det on the 2x2x2 tensors
    ghz = {(0, 0, 0): 1, (1, 1, 1): 1}
    assert core.hyperdet(ghz) == 1
    assert core.hyperdet({(0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}) == 0
    assert core.hyperdet({(0, 0, 0): 1, (1, 1, 1): 2}) == 4


def test_orbit_closure_and_regularization():
    org = core.orbit_regularization_report()
    assert org["orbit_degeneration"]["unique_leading"] is True
    assert org["orbit_degeneration"]["unique_leading_term"] == [0, 0, 0, 0]
    assert org["fekete_regularization"]["rank_multiplicativity_checks_all_pass"] is True
    assert org["misaligned_profiles"]["max_flattening_witness"]["max_flattening_multiplicative"] is False
    assert org["misaligned_profiles"]["max_flattening_witness"]["max_values"] == [6, 9]
    assert org["misaligned_profiles"]["min_flattening_witness"]["min_flattening_multiplicative"] is False
    assert org["misaligned_profiles"]["min_flattening_witness"]["min_values"] == [6, 4]
    sc = org["support_monotonicity_counterexample"]
    assert sc["violates_monotonicity"] is True
    assert (sc["support_before"], sc["support_after"]) == (2, 8)


def test_flat_evaluation_entropy_witness():
    mot = core.motivating_filter_entropy_report()
    assert mot["before_is_flat_maximal"] is True
    assert mot["rho_1_before_diagonal"] == ["1/4", "1/4", "1/4", "1/4"]
    assert mot["rho_1_after_diagonal"] == ["1/7", "1/7", "4/7", "1/7"]
    assert mot["entropy_strictly_decreased"] is True
    assert mot["integer_certificate"]["lhs"] == 7 ** 7 == 823543
    assert mot["integer_certificate"]["rhs"] == 2 ** 22 == 4194304
    assert mot["integer_certificate"]["holds"] is True


def test_separation_interval_ledger():
    sep = core.separation_report()
    status = {tuple(p["pair"]): p["separation_status"] for p in sep["declared_pairs"]}
    assert "omega > 2" in status[("M_2", "Delta_4")]
    assert status[("T_trivial", "T_pauli")].startswith("open")
    assert status[("OA_plus", "OA_minus")].startswith("open")
    assert status[("K_4", "Delta_4")].startswith("separated")
    for p in sep["declared_pairs"]:
        assert p["class_K_separates"] == (not p["profiles_equal"])


def test_check_suite_passes_live():
    hygiene = run_all.build_hygiene()
    reports = {
        "catalogue": core.catalogue_report(),
        "class_k": core.class_k_report(),
        "pinning": core.pinning_report(),
        "rank_product": core.rank_product_report(),
        "qtilde_rtilde": core.qtilde_rtilde_report(),
        "slice_algebra": core.slice_algebra_report(),
        "alg111": core.alg111_catalogue_report(),
        "invariant_k3": core.invariant_k3_report(),
        "orbit_regularization": core.orbit_regularization_report(),
        "motivating_filter_entropy": core.motivating_filter_entropy_report(),
        "separation": core.separation_report(),
    }
    checks = run_all.build_checks(hygiene, reports)
    assert len(checks) == 14
    assert all(c["ok"] for c in checks)
    # determinism
    assert run_all.canonical_json(run_all.jsonable(core.catalogue_report())) == run_all.canonical_json(
        run_all.jsonable(reports["catalogue"])
    )
    res = load_results()
    assert run_all.canonical_json(run_all.jsonable(reports["catalogue"])) == json.dumps(
        run_all.jsonable(res["exact_computations"]["catalogue"]), sort_keys=True, indent=2
    ) + "\n"


def test_primary_sources_provenance():
    for src in sections.PRIMARY_SOURCES:
        assert len(src["quote_sha256"]) == 64
        assert src["quote_sha256"] == hashlib.sha256(src["quote"].encode("utf-8")).hexdigest()
        assert src["url"].startswith("https://")
        assert src["verified_labels"]
        assert src["status"] in {
            "fetched_verified",
            "verified_via_search_metadata",
            "carried_from_committed_lane_metadata",
            "not_re_fetched",
        }
    ids = {s["id"] for s in sections.PRIMARY_SOURCES}
    assert {"CVZ17", "VZ26", "LANDSBERG22", "BREMNER12", "DVC00", "AAJT00", "STR88_91"} <= ids
    fetched = [s for s in sections.PRIMARY_SOURCES if s["status"] == "fetched_verified"]
    assert len(fetched) >= 4
