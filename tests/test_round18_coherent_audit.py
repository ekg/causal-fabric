"""Tests for Round-18 independent audit lane `round18_coherent_audit`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_coherent_audit"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_coherent_audit"
    assert RESULTS["owner"] == "round18-coherent-audit"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18COHAUD-"
    assert RESULTS["base_commit"] == "732fc05"
    assert RESULTS["command"] == "python3 -m experiments.round18_coherent_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_coherent_audit.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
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
    allowed = {"proved", "independently reproduced", "numerically supported",
               "conjectural", "refuted"}
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "R18COHAUD-%02d" % int(r[0].split("-")[1])
        assert r[7] == "round18-coherent-audit"
        assert r[8] == "18"
        assert r[2] in allowed, r[2]
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_coherent_audit/core.py",
                "experiments/round18_coherent_audit/sections.py",
                "experiments/round18_coherent_audit/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_coherent_audit/core.py",
                "experiments/round18_coherent_audit/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "experiments.round18_coherent_obstruction" not in text
        assert "experiments.round18_coherent_construction" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 14
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0


def test_targets_and_proof_lemma_counterexample_recomputed():
    tab = core.target_table(8)
    assert [r["target"] for r in tab] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert all(r["strict_above"] and r["previous_not_above"] for r in tab)
    c = core.c_checks()
    assert c["c_gt_3"] and c["c_lt_4"] and c["c_squared_gt_6"]
    assert c["c_gt_3571_over_1000"] and c["c_lt_3572_over_1000"]
    pav = core.pauli_upper_vs_c_n(8)
    assert all(r["holds"] for r in pav["rows"])
    # exact counterexample to the construction-lane proof lemma
    ce = core.theorem1_proof_lemma_counterexample()
    assert ce["identity_sum_Tc_outer_uc_equals_sum_Ejj_outer_Ejj"]
    assert ce["all_uc_rank_le_1"]
    assert ce["span_dim"] == 3 and ce["dim_D_r"] == 2
    assert ce["span_equals_D_r"] is False
    assert ce["u_1_is_diagonal"] is False
    assert ce["E12_in_span"] and not ce["E12_in_D_r"]


def test_kmz_contraction_and_profiles_recomputed():
    km = core.kmz20_arithmetic(8)
    assert all(r["all_equal"] for r in km["rows"])
    assert km["n2_upper"] == 12 and km["n2_target"] == 13
    assert km["n2_strict_12_lt_13"]
    tf = core.trivial_structure_tensor_fourier()
    assert tf["support_equals_unit3_support"]
    assert tf["all_coefficients_N_squared"]
    ps = core.pauli_structure_tensor_certificate()
    assert ps["products_all_16_exact"] and ps["trace_identity_all_64_exact"]
    assert ps["basis_rank"] == 4
    ps2 = core.pauli_structure_n2_certificate()
    assert ps2["products_all_256_exact"] and ps2["basis_rank"] == 16
    for kind in ("trivial", "pauli"):
        cp = core.cut_profile(kind)
        assert cp["canonical_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        assert sorted(k for k, v in cp["all_mask_ranks"].items() if v == 16) == ["10", "5", "6", "9"]
        sm = core.singleton_marginals(kind)
        assert all(sm[str(i)]["is_4I"] for i in range(4))
        pt = core.partial_transpose_ranks(kind)
        assert pt["rho_rank"] == 4
        assert pt["partial_transpose_rank"] == (4 if kind == "trivial" else 16)
        f = core.fourier_support_base(kind)
        if kind == "trivial":
            assert f["support_size"] == 16
            assert f["coefficient_distribution"] == {"16": 16}
        else:
            assert f["support_size"] == 64
            assert f["coefficient_distribution"] == {"8": 48, "-8": 16}
    assert core.n1_box_max_exhaustive("trivial")["max_matching_size"] == 2
    assert core.n1_box_max_exhaustive("pauli")["max_matching_size"] == 2


def test_reduction_converse_n8_and_tensor_products_recomputed():
    boxes = {
        "construction": [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
                         [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]],
        "obstruction": [[0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
                        [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13]],
    }
    for subs in boxes.values():
        for kind in ("trivial", "pauli"):
            b = core.box_terms(kind, 2, subs)
            assert b["matching"] and b["r"] == 6
            r = core.reduction_converse_certificate(kind, 2, subs)
            assert r["verified"] and r["r"] == 6
            assert r["P_Mj_QT_equals_Ejj"] and r["P_Q_full_row_rank"]
            assert r["contraction_equals_unit4"]
    n8 = core.n8_certificate_independent()
    assert n8["contraction_equals_unit4"]
    assert n8["classes_disjoint_cover_G"] and n8["lambda_nonzero_on_all_G"]
    assert n8["nonzero_output_keys"] == [
        [[0, 0, 0, 0], "1"], [[1, 1, 1, 1], "1"],
        [[2, 2, 2, 2], "1"], [[3, 3, 3, 3], "1"]]
    assert core.tensor_product_identity_check(1, 1, "trivial")["equals_T_G_ab"]
    assert core.tensor_product_identity_check(1, 2, "trivial")["equals_T_G_ab"]
    assert core.tensor_product_identity_check(2, 2, "trivial")["equals_T_G_ab"]
    assert core.tensor_product_identity_check(2, 2, "pauli")["equals_T_G_ab"]
    assert core.unit_tensor_product_check(2, 3)["identity_holds"]


def test_tightness_class_k_and_gr_recomputed():
    t1 = core.tightness_linear_check(1)
    t2 = core.tightness_linear_check(2)
    assert t1["no_injective_solution"] and t2["no_injective_solution"]
    assert t1["forced_equality_count"] > 0 and t2["forced_equality_count"] > 0
    ck = core.class_k_report(8)
    assert ck["masks_rank_16"] == [5, 6, 9, 10]
    assert len(ck["masks_rank_4"]) == 10
    assert ck["gauge_points_n1"] == [4, 4, 4, 4]
    assert ck["four_pow_1_equals_target_1"]
    assert all(ck["four_pow_n_strictly_gt_target"][str(n)] for n in range(2, 9))
    grt = core.gr_trivial_n1_certificate()
    grp = core.gr_pauli_n1_certificate()
    assert grt["geometric_rank"] == 4 and grt["max_component_dim"] == 8
    assert grt["ambient_dim"] == 12
    assert grp["geometric_rank"] == 3 and grp["max_component_dim"] == 9
    assert all(r["pauli_match"] for r in core.gr_values(8))


def test_discrepancy_register_verdict_ledger_and_sources():
    dr = RESULTS["discrepancy_register"]
    assert {d["id"] for d in dr} == {"D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"}
    d1 = [d for d in dr if d["id"] == "D1"][0]
    assert "R18COBS-12" in d1["targets"] and "R18CCOH-04" in d1["targets"]
    d5 = [d for d in dr if d["id"] == "D5"][0]
    assert d5["severity"] == "high"
    vl = RESULTS["verdict_ledger"]
    assert len(vl) == 26
    counts = {}
    for entry in vl:
        counts[entry["verdict"]] = counts.get(entry["verdict"], 0) + 1
        assert entry["verdict"] in {"confirmed", "qualified", "refuted", "open"}
    assert counts == RESULTS["summary"]["verdict_counts"]
    assert counts["refuted"] >= 1 and counts["open"] >= 1 and counts["confirmed"] >= 10
    sib = RESULTS["sources"]["sibling_claim_status_snapshot"]
    assert sib["R18COBS"]["R18COBS-13"] == "conjectural/open"
    assert sib["R18CCOH"]["R18CCOH-04"] == "proved"
    assert sib["R17K4"]["08"] == "proved"
    snap = RESULTS["sources"]["target_snapshot"]
    assert all(v["exists"] for v in snap.values())
    assert "experiments/round18_coherent_obstruction/claims.tsv" in snap
    assert "experiments/round18_coherent_construction/claims.tsv" in snap
    assert RESULTS["open_ledger"]["open_problems"]
    assert len(RESULTS["open_ledger"]["residual_risks"]) >= 6
    assert RESULTS["parameters"]["caps"] == {
        "box_enumeration_masks_pow_4": 50625,
        "tensor_power_n_max": 2,
        "group_m_max": 4,
        "tightness_m_max": 2,
        "target_n_max": 8,
        "kmz20_n_max": 12,
        "matrix_dim_max": 16,
        "note": "bounded exact checks certify finite facts only; no unbounded search or numerical optimization used",
    }
