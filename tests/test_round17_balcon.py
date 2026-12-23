"""Tests for Round-17 Wave-9 lane `round17_balcon`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_balcon import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_balcon"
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
    assert RESULTS["lane"] == "round17_balcon"
    assert RESULTS["owner"] == "round17-balcon"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17BALCON-"
    assert RESULTS["command"] == "python3 -m experiments.round17_balcon.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_balcon.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_balcon.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 15
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 15
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0].startswith("R17BALCON-")
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round17-balcon"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_balcon/core.py",
                "experiments/round17_balcon/sections.py",
                "experiments/round17_balcon/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_balcon/core.py",
                "experiments/round17_balcon/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 15
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_master_table_profiles_recomputed():
    dims4 = (4, 4, 4, 4)
    for kind in ("trivial", "pauli", "alternating"):
        T, d = core.twisted_tensor(kind)
        p = core.profile_summary(T, d)
        assert p["cut_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        assert p["flat_all_cuts"] and p["balanced_report"]["balanced"]
        assert p["concise_report"]["concise"] and p["connected_report"]["connected"]
    T, d = core.oa_tensor(False)
    assert core.cut_profile(T, d) == [4, 16, 16, 4, 16, 4, 4]
    T, d = core.k4_tensor()
    assert core.cut_profile(T, d) == [4, 4, 16, 4, 4, 4, 4]
    T, d = core.mm2_tensor()
    assert core.cut_profile(T, d) == [4, 4, 4]
    T, d = core.u3_tensor()
    assert core.cut_profile(T, d) == [3, 3, 3]
    T, d = core.rect_tensor(False)
    p = core.profile_summary(T, d)
    assert p["cut_ranks"] == [2, 2, 4, 2, 4, 2, 2]
    assert p["nonflat_masks"] == [3, 5, 9]
    T, d = core.t1_family(1)
    p1 = core.profile_summary(T, d)
    T, d = core.t2_family(1)
    p2 = core.profile_summary(T, d)
    assert p1["cut_ranks"] == p2["cut_ranks"] == [8, 8, 8, 2, 4, 4, 4]
    assert p1["support_size"] == 16 and p2["support_size"] == 8
    assert p1["flat_all_cuts"] and p2["flat_all_cuts"]
    mul, inv = core.group_d4()
    TD, dD = core.group_tensor(mul, inv)
    pD = core.profile_summary(TD, dD)
    assert pD["cut_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert pD["nonflat_masks"] == [5]
    assert pD["balanced_report"]["balanced"]


def test_boxes_searches_and_tcsf_reduction():
    T, d = core.twisted_tensor("trivial")
    c = core.box_certificate(T, d, [[0, 1], [0, 2], [0, 3], [0, 3]])
    assert c["certified"] and c["r"] == 2
    S2, sd2 = core.t_tensor_product(T, d, T, d)
    A = [0, 1, 2, 4, 8, 15]
    B = [0, 6, 9, 12, 13, 14]
    C = [0, 3, 5, 7, 10, 11]
    c6 = core.box_certificate(S2, sd2, [A, B, C, C])
    assert c6["certified"] and c6["r"] == 6
    assert [t["coords"] for t in c6["terms"]] == [
        [0, 0, 0, 0], [1, 6, 7, 7], [2, 9, 11, 11],
        [4, 14, 10, 10], [8, 13, 5, 5], [15, 12, 3, 3],
    ]
    Tp, _ = core.twisted_tensor("pauli")
    S2p, _ = core.t_tensor_product(Tp, d, Tp, d)
    c6p = core.box_certificate(S2p, sd2, [A, B, C, C])
    assert c6p["certified"] and [t["coeff"] for t in c6p["terms"]] == [
        "1", "1", "-1", "1", "-1", "-1"]
    assert core.tcsf_n1_bruteforce(1)["max_r"] == 1
    assert core.tcsf_n1_bruteforce(2)["max_r"] == 2
    assert core.search_group_box(2, 2)["solutions"] == 0
    assert core.search_group_box(4, 3)["solutions"] == 0
    # exhaustive N=16, r=7: no solution (node cap not hit)
    s7 = core.search_group_box(16, 7)
    assert s7["solutions"] == 0 and s7["exhaustive"] and not s7["node_cap_hit"]
    assert s7["nodes"] == 247537
    # n=1 maxima
    assert core.max_monomial_box_n1(*core.t_g1())["max_r"] == 1
    assert core.max_monomial_box_n1(*core.k4_tensor())["max_r"] == 2
    assert core.max_monomial_box_n1(*core.rect_tensor(False))["max_r"] == 1
    assert core.max_monomial_box_n1(*core.a_trivial_tensor())["max_r"] == 2


def test_cluster_fourier_and_rectangular_certificates():
    assert core.tensor_square_identity_certificate()["T(G_1)_square_equals_T_trivial"]
    cl = core.cluster_equivalence_certificate()
    assert cl["H_H_is_2I"] and cl["H_on_qubits_1_3_maps_P4_to_4TGG1"]
    fo = core.fourier_a_trivial_certificate()
    assert fo["F_squared_is_4I"] and fo["Fourier_maps_A_trivial_to_16_Delta4"]
    assert core.alternating_coboundary_certificate()[
        "T_alternating_equals_diagonal_Unitary_image_of_T_trivial"]
    rect = core.rectangular_factorisation_certificate()
    assert rect["product_equals_M2"]
    assert rect["product_support"] == 8
    assert all(f["has_1d_leg"] for f in rect["factors"])
    assert core.strassen7_certificate()["expands_to_M2"]


def test_exact_brackets_and_ledger():
    rb = core.radical_brackets()
    assert rb["two_H2_bracket_ok"] and rb["H2_bracket_ok"]
    assert rb["greater_than_sqrt6"] and rb["greater_than_3"] and rb["less_than_4"]
    assert rb["H2_value_greater_than_six_quarter"]
    assert rb["H2_value_less_than_2"]
    assert all(x["upper_cube_check_16n_C3_le_729n"] for x in rb["binomial_upper_checks"])
    # aggregate exact comparisons
    assert Fraction(729, 16) ** 2 > 216
    assert Fraction(729, 16) > 27 and Fraction(729, 16) < 64
    lo, hi = 3571652, 3571653
    assert 16 * lo ** 3 < 729 * 10 ** 18 < 16 * hi ** 3
    rows = RESULTS["pair_ledger"]
    assert len(rows) == 8
    tw = [r for r in rows if r["pair"] == "T_trivial / T_pauli"][0]
    assert tw["Q_tilde"] == ["[((729/16)^(1/3)),4] conditional",
                             "[((729/16)^(1/3)),4] conditional"]
    assert tw["R_tilde"] == ["16", "16"]
    vals = RESULTS["endpoint_and_separator"]["flat_rank_log2_values"]
    assert vals["T_trivial_T_pauli_uniform_7"] == "18/7"
    assert vals["OA_plus_OA_minus_uniform_7"] == "20/7"
    assert vals["T_trivial_T_pauli_uniform_2by2"] == "10/3"
    assert vals["OA_uniform_2by2"] == "4"
    assert len(RESULTS["endpoint_and_separator"]["updated_open_ledger"]) >= 8
    assert RESULTS["conditional_results"]["premiss"]["sibling_lane"] == "round17_tcsf"


def test_sources_recorded_with_versions():
    keys = [s["key"] for s in RESULTS["sources"]["primary"]]
    for k in ["KLEINBERG16", "KSS18", "VZ26", "CVZ", "CVZ_GRAPH", "VC17",
              "STR88", "STR69", "STR91", "CGZ23", "ALP26", "BCFLN26",
              "SDW26", "AL26", "SHITOV19"]:
        assert k in keys
    blob = json.dumps(RESULTS["sources"])
    assert "1605.08416" in blob and "1607.00047" in blob
    assert "2611.34664" in blob and "1709.07851" in blob
    assert "Definition 1" in blob and "Theorem 1" in blob
    assert "Theorem 1.1.37" in blob and "Theorem 6.7" in blob
    assert RESULTS["startup_web_search"]["executed_before_edits"] is True
    assert len(RESULTS["startup_web_search"]["fetch_content_response_ids"]) >= 4
