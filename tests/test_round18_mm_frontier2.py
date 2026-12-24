"""Tests for Round-18 Wave-7 lane `round18_mm_frontier2`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_frontier2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_frontier2"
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
    assert RESULTS["lane"] == "round18_mm_frontier2"
    assert RESULTS["owner"] == "round18-mm-frontier2"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MMF2-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_frontier2.run_all"
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round18_mm_frontier2.py"
    )
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["claim_count"] == 14
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 14
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "%02d" % int(r[0])
        assert r[7] == "round18-mm-frontier2"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_mm_frontier2/core.py",
                "experiments/round18_mm_frontier2/sections.py",
                "experiments/round18_mm_frontier2/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_mm_frontier2/core.py",
                "experiments/round18_mm_frontier2/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "experiments.round18_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 13
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_identities_recomputed():
    for spec in [(2, 2, 2, 2, 2, 2), (2, 2, 3, 2, 2, 3),
                 (2, 3, 4, 2, 2, 2), (3, 4, 4, 2, 2, 2),
                 (3, 3, 3, 3, 3, 3)]:
        assert core.kronecker_mm_check(*spec)["equal"], spec
    for spec in [(3, 4, 4, 4), (2, 2, 3, 3), (2, 2, 4, 4), (1, 2, 3, 3)]:
        assert core.restriction_M_to_N(*spec)["equal"], spec
    ds = core.direct_sum_M5_check()
    assert ds["equal_direct_sum"]
    assert ds["selected_support"] == ds["direct_sum_support"] == 35
    assert ds["q_lower_bound_using_cited_values"] == 8


def test_m3_m4_rank_certificates_recomputed():
    lad = core.laderman_m3_check()
    assert lad["equal_to_M3"] and lad["terms"] == 23
    assert lad["support"] == 27
    assert lad["rank_distribution"]["counts"] == {"1": 51, "2": 12, "3": 6}
    assert lad["rank_distribution"]["rank3_product_indices"] == [1, 3, 6, 10, 11, 14]
    cbh = core.cbh_m3_check()
    assert cbh["equal_to_M3"] and cbh["terms"] == 23
    assert cbh["rank_distribution"]["counts"] == {"1": 47, "2": 20, "3": 2}
    assert cbh["rank_distribution"]["rank3_product_indices"] == [18, 20]
    m4 = core.m4_48_check()
    assert m4["equal_to_M4"] and m4["terms"] == 48 and m4["support"] == 64
    assert m4["rank_type_distribution"] == {"(1, 1, 1)": 32, "(2, 2, 2)": 16}
    assert m4["type_polynomial_matches_catalogue"] is True
    assert m4["weight_denominators"] == [8, 64, 512]


def test_rank_brackets_and_border_brackets():
    rb = {r["tensor"]: r for r in RESULTS["rank_certificates"]["rank_brackets"]}
    assert (rb["M_2"]["lower"], rb["M_2"]["upper"]) == (7, 7)
    assert (rb["M_3"]["lower"], rb["M_3"]["upper"]) == (17, 23)
    assert (rb["M_4"]["lower"], rb["M_4"]["upper"]) == (31, 48)
    bb = {r["tensor"]: r for r in RESULTS["rank_certificates"]["border_rank_brackets"]}
    assert (bb["M_2"]["lower"], bb["M_2"]["upper"]) == (7, 7)
    assert (bb["M_3"]["lower"], bb["M_3"]["upper"]) == (17, 23)
    assert (bb["M_4"]["lower"], bb["M_4"]["upper"]) == (29, 48)
    assert (bb["M_5"]["lower"], bb["M_5"]["upper"]) == (46, 125)


def test_koszul_subspace_certificates_and_caps_recomputed():
    certs = {c["name"]: c for c in core.koszul_subspace_certificates()}
    expected = {
        "M2_p1_a3": (12, 2, 6),
        "M3_p2_a5": (90, 6, 15),
        "M4_p1_a3": (48, 2, 24),
        "M4_p3_a7": (560, 20, 28),
        "M5_p4_a9": (3150, 70, 45),
        "M344_p3_a7": (420, 20, 21),
    }
    for name, (rank, div, bound) in expected.items():
        c = certs[name]
        assert c["rank_gf2"] == rank
        assert c["divisor"] == div
        assert c["bound_ceil"] == bound
        assert c["full_min_dim_rank"] is True
    full2 = core.koszul_full_table(2, [0, 1, 2, 3])
    assert [r["rank_gf2"] for r in full2] == [4, 16, 16, 4]
    assert [r["bound_ceil_from_gf2"] for r in full2] == [4, 6, 6, 4]
    caps = {tuple(r["format"]): r for r in RESULTS["koszul"]["dimension_caps"]}
    assert caps[(2, 2, 2)]["max_cap"] == "6"
    assert caps[(3, 3, 3)]["max_cap"] == "81/5"
    assert caps[(4, 4, 4)]["max_cap"] == "30"
    assert caps[(5, 5, 5)]["max_cap"] == "625/13"
    assert caps[(3, 4, 4)]["max_cap"] == "176/7"
    assert Fraction(caps[(4, 4, 4)]["max_cap"]) < 31
    assert caps[(3, 3, 3)]["max_cap_ceil"] == 17
    assert caps[(5, 5, 5)]["max_cap_ceil"] == 49
    assert RESULTS["koszul"]["no_go"]["M4_cap_strictly_below_31"] is True


def test_koszul_functional_counterexample_recomputed():
    f = core.koszul_functional_counterexample()
    assert f["rho1_M2"] == "16/3"
    assert f["rho1_M4"] == "256/15"
    assert f["rho1_M2_squared"] == "256/9"
    assert f["rho1_M2_plus_M2"] == "64/7"
    assert f["rho1_additivity_expected"] == "32/3"
    assert f["rho1_Delta4"] == "4"
    assert f["multiplicativity_fails"] is True
    assert f["additivity_fails"] is True
    assert f["normalized_on_Delta4"] is True


def test_subrank_witnesses_and_coordinate_maxima_recomputed():
    table = {tuple(r["dims"]): r for r in RESULTS["subrank_frontier"]["selected_table"]}
    assert table[(5, 5, 5)]["window"] == [12, 15]
    assert table[(3, 4, 4)]["window"] == [7, 8]
    assert table[(2, 2, 3)]["window"] == [3, 3]
    assert table[(2, 2, 4)]["window"] == [4, 4]
    assert table[(2, 3, 4)]["window"] == [4, 4]
    assert table[(3, 3, 4)]["window"] == [6, 6]
    assert table[(4, 4, 4)]["window"] == [9, 9]
    for dims, row in table.items():
        assert core.coordinate_restriction_ok(*dims, row["witness_triples"])["certified"]
    assert core.integer_refinement_upper(5, 5, 5) == 15
    assert core.integer_refinement_upper(3, 4, 4) == 8
    maxes = {}
    for dims in [(2, 2, 3), (2, 2, 4), (2, 3, 4), (3, 3, 4),
                 (3, 4, 4), (4, 4, 4), (5, 5, 5)]:
        mc = core.max_coordinate_matching(*dims)
        assert mc["certified"]
        maxes[dims] = mc["max_matching"]
    assert maxes == {
        (2, 2, 3): 3, (2, 2, 4): 4, (2, 3, 4): 4, (3, 3, 4): 6,
        (3, 4, 4): 7, (4, 4, 4): 9, (5, 5, 5): 12,
    }
    eq = core.equality_conditions_344()
    assert eq["bound_value"] == 8
    assert eq["equality_requires_t_plus_u"] == 4
    assert all(row["valid"] for row in eq["distribution_p_eq_q_table"])
    assert len(eq["distribution_p_eq_q_table"]) == 5


def test_profiles_class_k_slice_and_spectral_nogos():
    ck = core.class_k_data()
    assert ck["all_matched_profiles"] and ck["all_class_K_blind"]
    assert ck["all_rho1_separate"]
    for row in ck["rows"]:
        assert row["profile_M"] == row["profile_Delta"]
        assert row["slice_dim_M"] == row["slice_dim_Delta"] == row["n"] * row["n"]
        assert row["slice_maxrank_M"] == row["slice_maxrank_Delta"] == row["n"] * row["n"]
        assert row["rho1_M"] == 0 and row["rho1_Delta"] == row["r"]
    sn = core.spectral_nogos()
    assert sn["GR_M2"] == 3 and sn["GR_M4"] == 12
    assert sn["GR_Multiplicativity_fails"]
    assert sn["GR_M2_below_Qtilde_M2"]
    assert sn["Qbar_multiplicativity_fails"]
    assert sn["GR_is_not_universal_spectral_point"]
    rmd = core.rectangular_matched_diagonal_check()
    assert rmd["equal_iff_square"] and rmd["all_equal_profiles"] == 4
    assert rmd["non_equal_profiles"] == 60
    p344 = core.profile_M(3, 4, 4)
    assert p344["profile"] == [12, 16, 12] and p344["all_flat"]
    s344 = core.slice_invariants_M(3, 4, 4)
    assert s344["slice_space_dim"] == 12
    assert s344["maxrank"] == 12 and s344["rank_one_span_dim"] == 0


def test_asymptotic_omega_and_matched_pairs_recomputed():
    om = core.omega_exact_data()
    assert om["omega_upper_reduced"] == "74111/31250"
    assert om["omega_upper_from_2371552_1000000"]
    assert om["omega_gt_2_proved"] is False
    got = {r["n"]: (r["r_tilde_lower"], r["r_tilde_upper_exclusive"])
           for r in om["power_brackets"]}
    assert got[2] == (4, 6)
    assert got[3] == (9, 14)
    assert got[4] == (16, 27)
    assert got[5] == (25, 46)
    assert got[8] == (64, 139)
    for r in om["power_brackets"]:
        assert r["lower_inequality_verified"] and r["upper_bracket_verified"]
    mp = core.matched_pair_asymptotic_data()
    assert len(mp["matched_pairs"]) == 4
    assert all(r["spectral_separator_iff_omega_gt_2"] for r in mp["matched_pairs"])
    assert mp["powers_of_two"][0]["r_tilde_formula"] == "2^(k*omega)"
    assert [p["q_tilde"] for p in mp["powers_of_two"]] == [4, 16, 64]
    rect = {tuple(r["dims"]): r for r in core.rectangular_asymptotic_rows()}
    assert rect[(2, 2, 4)]["exact"] and rect[(2, 2, 4)]["q_tilde_exact_value"] == 4
    assert rect[(1, 2, 3)]["exact"] and rect[(1, 2, 3)]["q_tilde_exact_value"] == 2
    assert rect[(5, 5, 5)]["q_tilde_exact_via_WZ25_square"]
    assert rect[(5, 5, 5)]["q_tilde_exact_value"] == 25
    assert rect[(3, 4, 4)]["window"] == [7, 12]


def test_sources_and_ledger_fields():
    src = RESULTS["sources"]
    assert len(src) >= 14
    ids = {s["id"] for s in src}
    for required in ["LADERMAN76", "CBH11", "FMM_4X4X4", "DPS25",
                     "LO15", "LM17", "CHL19", "KMZ20", "WZ25", "CVZ23",
                     "VVWXZ24", "ZENODO26"]:
        assert required in ids
    assert RESULTS["summary"]["omega_gt_2_proved"] is False
    assert RESULTS["open_ledger"]["open_items"]
    assert RESULTS["open_ledger"]["honest_negatives"]
    assert RESULTS["open_ledger"]["conditional_dependencies"]
    assert RESULTS["startup_web_search"]["web_search_response_ids"]
    assert RESULTS["startup_web_search"]["fetch_content_response_ids"]
    for s in src:
        assert s["title"].strip() and s["url"].strip()
