"""Tests for Round-18 lane `round18_mm_connection`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_connection import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_connection"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_mm_connection"
    assert RESULTS["owner"] == "round18-mm-connection"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MM-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_connection.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_mm_connection.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_mm_connection.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 18
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 18
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "%02d" % int(r[0])
        assert r[7] == "round18-mm-connection"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_mm_connection/core.py",
                "experiments/round18_mm_connection/sections.py",
                "experiments/round18_mm_connection/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_mm_connection/core.py",
                "experiments/round18_mm_connection/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] >= 20
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_identities_recomputed():
    M2, d2 = core.matrix_mult_tensor(2)
    C3, dC3, verts, edges, inc = core.graph_c3_tensor()
    swap = [0, 2, 1, 3]
    mapped = {(swap[k[0]], k[1], k[2]): v for k, v in C3.items()}
    assert mapped == M2 and dC3 == d2
    assert core.k4_cycle_equals_prior()
    K4, dK4 = core.k4_cycle_tensor()
    assert core.flattening_ranks(K4, dK4) == [4, 4, 16, 4, 4, 4, 4]
    M4, d4 = core.matrix_mult_tensor(4)
    assert len(M4) == 64 and d4 == (16, 16, 16)
    assert len(M2) == 8 and d2 == (4, 4, 4)


def test_m2_exact_bounds_recomputed():
    M2, d2 = core.matrix_mult_tensor(2)
    assert core.flattening_ranks(M2, d2) == [4, 4, 4]
    prof = core.profile_report(M2, d2, flat=True)
    assert prof["balanced"] and all(f["flat"] is True for f in prof["flatness"])
    box = core.box_restriction_certificate(M2, d2, [[0, 1], [0, 3], [0, 2]])
    assert box["certified"] and box["r"] == 2
    maxbox = core.max_monomial_box_n1(M2, d2, cap_boxes=20000)
    assert maxbox["exhaustive"] and maxbox["best_r"] == 2 and maxbox["checked"] == 3375
    sl = core.m2_slice_block_identity()
    assert sl["block_identity_on_basis"] and sl["rank_formula_samples_ok"]
    assert core.m2_slice_rank_one_free()["no_rank_one_slice"]
    st = core.strassen_identity()
    assert st["equal_to_M2"] and st["terms"] == 7
    assert RESULTS["m2_bounds"]["M2_exact_subrank"]["Q_M2"] == 2
    assert RESULTS["m2_bounds"]["M2_exact_subrank"]["border_subrank_M2"] == 3
    assert RESULTS["m2_bounds"]["M2_exact_subrank"]["monomial_n1_max"] == 2
    assert RESULTS["m2_bounds"]["M2_rank_data"]["R_M2_exact"] == 7
    assert RESULTS["m2_bounds"]["M2_rank_data"]["border_R_M2_exact"] == 7


def test_rectangular_factorization_and_nonmultiplicativity():
    rect = core.rectangular_factorization()
    assert rect["equal_to_M2_after_party2_bit_swap"]
    assert rect["product_support"] == 8 and rect["product_dims"] == [4, 4, 4]
    for f in rect["factors"].values():
        assert f["min_singleton_rank"] == 1
        assert f["Q"] == 1 and f["Q_tilde"] == 1
        assert f["R"] == 2 and f["R_tilde"] == 2
    nm = RESULTS["m2_bounds"]["M2_non_multiplicativity"]
    assert nm["Q_M2_vs_factor_product_1"] is True
    assert nm["Q_tilde_M2_vs_factor_product_1"] is True
    assert nm["R_M2_vs_factor_product_8"] is True
    assert nm["R_tilde_M2_vs_factor_product_8"] is True


def test_omega_and_spectral_equivalence_arithmetic():
    om = sections.omega_certificates()
    assert om["omega_upper_input_equals_simplified"]
    assert om["omega_upper_input"] == "2371552/1000000"
    assert om["upper_gt_2"] and om["upper_lt_3"]
    assert om["lower_le_upper"]
    assert Fraction(om["omega_upper"]) == Fraction(2371552, 1000000)
    assert Fraction(2371552, 1000000) < 3
    ep = RESULTS["m2_bounds"]["M2_endpoints"]
    assert ep["Q_tilde_M2"] == 4 and ep["R_tilde_M2"] == "2^omega"
    assert ep["Delta_M2"] == "[4, 2^omega]"
    dec = RESULTS["decoupling"]
    assert dec["single_copy_separators"]["Q_separates"]
    assert dec["single_copy_separators"]["R_separates"]
    assert dec["single_copy_separators"]["border_R_separates"]
    assert dec["spectral_equivalence"]["spectral_separator_exists_iff"] == "omega > 2"
    assert dec["gp8_perimeter"]["e_ab_each_pair"] == "2/3"
    assert dec["gp8_perimeter"]["perimeter_sum"] == "2"
    assert dec["gp8_perimeter"]["perimeter_identity_holds"]
    assert dec["class_k_blindness"]["class_k_blind"]
    assert dec["class_k_blindness"]["uniform_average_log2"] == "2"


def test_padding_and_unconditional_separators():
    dec = RESULTS["decoupling"]
    pad = dec["party_padding"]
    assert pad["dims_both"] == [4, 4, 4, 1]
    assert pad["profiles_equal"] and pad["flat_M2_padded"] and pad["flat_Delta4_padded"]
    assert pad["profile_M2_padded"] == [4, 4, 4, 1, 4, 4, 4]
    assert pad["support_M2_padded"] == 8 and pad["support_Delta4_padded"] == 4
    assert pad["decouples_from_omega"] is False
    y = dec["unconditional_separators"]["Y3_vs_M2"]
    w = dec["unconditional_separators"]["W3_vs_M2"]
    assert y["disjoint"] and y["every_spectral_point_separates"]
    assert w["disjoint"] and w["every_spectral_point_separates"]
    assert w["Q_tilde_W3_lt_2"]
    assert dec["Y3_vs_U3"]["matched_bipartite_spectra"]
    assert dec["Y3_vs_U3"]["Q_separates"] and dec["Y3_vs_U3"]["R_separates"]


def test_catalog_d4_q8_and_graphs_recomputed():
    cat = core.graph_catalog()
    assert set(cat) == {"C3", "C4", "C5", "K4_complete", "P4_path", "K13_star"}
    for name, v in cat.items():
        assert v["cut_rank_formula_ok"], name
    assert cat["C3"]["Q_tilde"] == 4 and cat["C3"]["R_tilde"] == "2^omega"
    assert cat["C4"]["Q_tilde"] == 4 and cat["C4"]["R_tilde"] == 16
    assert cat["C5"]["Q_tilde"] == 4 and not cat["C5"]["R_tilde_exact"]
    assert cat["K4_complete"]["Q_tilde"] == 8
    assert cat["P4_path"]["bipartite"] and cat["P4_path"]["R_tilde"] == 8
    for name, tab in [("D4", core.group_d4()[0]), ("Q8", core.group_q8()[0])]:
        assert core.group_axioms(tab)["ok"]
        T, d = core.group_tensor(tab)
        assert len(T) == 512
        assert core.flattening_ranks(T, d) == [8, 8, 20, 8, 8, 8, 8]
        f5 = core.cut_flatness(T, d, 5)
        assert f5["rank"] == 20 and f5["flat"] is False
    K4, dk4 = core.k4_cycle_tensor()
    assert core.flattening_ranks(K4, dk4) == [4, 4, 16, 4, 4, 4, 4]
    for kind in ("trivial", "pauli"):
        T, d = core.twisted_tensor(kind)
        assert core.flattening_ranks(T, d) == [4, 4, 16, 4, 16, 4, 4]
    for sm in (False, True):
        T, d = core.oa_tensor(sm)
        assert core.flattening_ranks(T, d) == [4, 16, 16, 4, 16, 4, 4]
    assert RESULTS["catalog_and_k4_route"]["k4_open_route"][
        "R_tilde_exact_16_by_max_cut_rank_support_squeeze"] is True


def test_sources_and_open_ledger_recorded():
    src = RESULTS["sources"]
    keys = [s["key"] for s in src["primary"]]
    for k in ["STRASSEN69", "LANDSBERG06", "KMZ20", "CVZ_GRAPH", "VC17",
              "CVZ", "VZ26", "VVWXZ24", "ALMAN_LI26"]:
        assert k in keys
    blob = json.dumps(src)
    assert "1609.07476" in blob and "2307.07970" in blob
    assert "0407224" in blob and "LIPIcs.CCC.2020.35" in blob
    assert "Theorem 4.1" in blob and "Question 1.3.2" in blob
    assert "my0rs57crajt2z" in blob and "my0rs3q1c0dx3h" in blob
    assert RESULTS["open_ledger"]["open"]
    assert RESULTS["open_ledger"]["honest_negatives"]
    assert RESULTS["decoupling"]["spectral_equivalence"]["gp1_gp7_price_equivalent"]
    assert RESULTS["decoupling"]["spectral_equivalence"]["conditional_dependencies"]
