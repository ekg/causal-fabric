"""Tests for Round-18 Wave-9 lane `round18_mm_higher`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_higher import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_higher"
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
    assert RESULTS["lane"] == "round18_mm_higher"
    assert RESULTS["owner"] == "round18-mm-higher"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MMH-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_higher.run_all"
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round18_mm_higher.py"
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
        assert r[7] == "round18-mm-higher"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_mm_higher/core.py",
                "experiments/round18_mm_higher/sections.py",
                "experiments/round18_mm_higher/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_mm_higher/core.py",
                "experiments/round18_mm_higher/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "experiments.round18_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 8
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_structural_identities_and_matchings_recomputed():
    for spec in [(2, 2, 2, 2, 2, 2), (2, 2, 2, 3, 4, 4), (3, 3, 3, 3, 3, 3)]:
        assert core.kronecker_mm_check(*spec)["equal"], spec
    for r in range(2, 9):
        w = core.standard_square_matching(r)
        cert = core.verify_coordinate_matching(r, r, r, w)
        assert cert["certified"], r
        assert len(w) == (2 if r == 2 else 3 * (r - 1))


def test_rank_certificates_and_rank_product():
    assert core.strassen_m2_check()["equal_to_M2"] is True
    assert core.strassen_m2_check()["terms"] == 7
    m4 = core.kronecker_square_m4_check()
    assert m4["equal_to_M4"] is True and m4["terms"] == 49 and m4["support"] == 64
    table = {r["n"]: r for r in core.rank_product_upper_table()}
    assert table[6]["product_upper"] == 161
    assert table[9]["product_upper"] == 529
    assert table[16]["product_upper"] == 2304
    assert table[32]["product_upper"] == 16128
    assert table[64]["product_upper"] == 110592
    assert table[81]["product_upper"] == 279841
    assert all(r["improves_naive"] for r in table.values())
    cand = {r["name"]: r for r in core.omega_rank_product_candidates()}
    assert cand["M_2"]["bracket_high"] == "17/6"
    assert cand["M_3"]["bracket_high"] == "20/7"
    assert cand["M_4_48"]["bracket_high"] == "14/5"
    assert cand["M_4_49"]["bracket_high"] == "17/6"
    for r in cand.values():
        assert r["lower_checked"] and r["upper_checked"]
    chain = core.m2_invariant_chain()
    assert chain["Q_M2"] == 2 and chain["Qbar_C_M2"] == 3
    assert chain["Q_tilde_M2"] == 4 and chain["R_M2"] == 7
    assert chain["two_to_omega_below_7"] is True
    assert chain["asymptotic_rank_below_rank"] is True
    red = core.omega_upper_reduction_check()
    assert red["raw"] == "74111/31250" and red["equal"] is True
    assert red["omega_gt_2_proved"] is False


def test_koszul_caps_closed_form_and_catalogue():
    ver = core.koszul_cap_square_verification([2, 3, 4, 5, 6, 7, 8, 9, 10])
    assert ver["all_match"] is True
    vals = {r["n"]: (r["brute_cap"], r["cap_ceil"]) for r in ver["rows"]}
    assert vals[2] == ("6", 6)
    assert vals[3] == ("81/5", 17)
    assert vals[4] == ("30", 30)
    assert vals[5] == ("625/13", 49)
    assert vals[6] == ("70", 70)
    assert vals[8] == ("126", 126)
    assert vals[9] == ("6561/41", 161)
    assert vals[10] == ("198", 198)
    for r in ver["rows"]:
        assert r["ceil_below_elementary"] or r["ceil_equals_elementary"]
        if r["n"] % 2 == 0:
            assert r["cap_ceil"] < 2 * r["n"] * r["n"] - 1
    cats = {tuple(r["dims"]): r for r in core.koszul_cap_catalogue()}
    assert cats[(3, 4, 4)]["cap"] == "176/7"
    assert cats[(9, 16, 16)]["cap"] == "35328/89"
    assert cats[(3, 3, 5)]["cap"] == "27"
    assert cats[(4, 4, 9)]["cap"] == "135/2"
    assert cats[(6, 8, 8)]["cap"] == "768/7"
    assert cats[(4, 4, 4)]["closed_form_match"] is True
    assert cats[(4, 4, 4)]["cap_ceil_lt_truth"] is True
    assert cats[(5, 5, 5)]["cap_ceil_lt_truth"] is False
    cert = core.m2_certificate_search()
    assert cert["projections_searched"] == 4096
    assert cert["full_rank_projections"] == 2520
    assert cert["best_rank"] == 12
    assert cert["certifies_Rbar_at_least"] == 6
    assert cert["full_min_dim_rank"] is True
    assert cert["min_matrix_dim"] == 12
    # explicit certificate recomputation with the published P
    again = core.koszul_subspace_certificate(2, 2, 2, cert["best_P"], 1)
    assert again["rank_gf2"] == 12 and again["bound_ceil"] == 6


def test_koszul_functional_counterexamples_recomputed():
    ft = core.koszul_functional_table()
    assert ft["p0_is_gauge"] is True
    assert ft["p1_p2_not_spectral"] is True
    assert ft["normalized_on_Delta4"] == {"p0": True, "p1": True, "p2": True, "p3": True}
    rows = {(r["tensor"], r["p"]): r for r in ft["rows"]}
    assert rows[("M_2", 1)]["rank_gf2"] == 16
    assert rows[("M_2", 2)]["rank_gf2"] == 16
    assert rows[("M_4", 1)]["rank_gf2"] == 256
    assert rows[("M_4", 2)]["rank_gf2"] == 1920
    assert rows[("M_2_plus_M_2", 1)]["rank_gf2"] == 64
    assert rows[("M_2_plus_M_2", 2)]["rank_gf2"] == 208
    assert rows[("Delta_4", 1)]["rank_gf2"] == 12
    assert ft["multiplicativity"]["p1"]["product_rhs"] == "256/9"
    assert ft["multiplicativity"]["p1"]["lhs_M4"] == "256/15"
    assert ft["multiplicativity"]["p2"]["lhs_M4"] == "128/7"
    assert ft["additivity"]["p1"]["lhs_direct_sum"] == "64/7"
    assert ft["additivity"]["p2"]["lhs_direct_sum"] == "208/21"


def test_quadratic_asymptotic_equals_gauge_recomputed():
    qa = core.quadratic_asymptotic_check()
    assert qa["all_ok"] is True
    rows = {tuple(r["dims"]): r for r in qa["rows"]}
    assert rows[(3, 4, 4)]["asymptotic_limit"] == "12"
    assert rows[(3, 4, 4)]["quadratic_k1"] == "8"
    assert rows[(3, 4, 4)]["int_refine_k1"] == 8
    assert rows[(4, 4, 4)]["asymptotic_limit"] == "16"
    assert rows[(9, 16, 16)]["asymptotic_limit"] == "144"
    for r in qa["rows"]:
        assert r["limit_equals_gauge"] is True
        assert all(k["ok"] for k in r["k_sandwich_checks"])
    assert core.asymptotic_quadratic_limit(3, 4, 4) == Fraction(12)
    assert core.asymptotic_quadratic_limit(2, 3, 4) == Fraction(6)
    assert core.quadratic_bound(3, 4, 4) == Fraction(8)
    assert core.integer_refinement_upper(3, 4, 4) == 8
    assert core.integer_refinement_upper(5, 5, 5) == 15
    assert core.integer_refinement_upper(9, 9, 9) == 45
    assert core.integer_refinement_upper(16, 16, 16) == 135


def test_rectangular_new_values_and_composite_windows():
    rect = core.rectangular_subrank_table()
    direct = {tuple(r["dims"]): r for r in rect["direct"]}
    for dims in [(2, 2, 3), (2, 2, 4), (2, 2, 5), (2, 2, 6), (2, 3, 3),
                 (2, 3, 4), (2, 3, 5), (2, 3, 6), (2, 4, 4), (2, 4, 5),
                 (3, 3, 4), (3, 3, 5), (3, 4, 4)]:
        assert direct[dims]["witness_certified"] is True, dims
        w = direct[dims]["witness"]
        cert = core.verify_coordinate_matching(*dims, w)
        assert cert["certified"] is True
    assert direct[(2, 2, 5)]["window"] == [4, 4] and direct[(2, 2, 5)]["exact"]
    assert direct[(2, 2, 6)]["window"] == [4, 4] and direct[(2, 2, 6)]["exact"]
    assert direct[(2, 3, 5)]["window"] == [5, 5] and direct[(2, 3, 5)]["exact"]
    assert direct[(2, 3, 6)]["window"] == [6, 6] and direct[(2, 3, 6)]["exact"]
    assert direct[(2, 4, 5)]["window"] == [6, 6] and direct[(2, 4, 5)]["exact"]
    assert direct[(3, 3, 5)]["window"] == [6, 7] and not direct[(3, 3, 5)]["exact"]
    assert direct[(3, 4, 4)]["window"] == [7, 8] and not direct[(3, 4, 4)]["exact"]
    prods = {tuple(r["dims"]): r for r in rect["products"]}
    for dims, win in {((4, 4, 9)): [9, 13], ((4, 9, 16)): [16, 28],
                      ((9, 9, 16)): [36, 57], ((9, 16, 16)): [49, 80],
                      ((6, 8, 8)): [14, 27], ((8, 8, 12)): [27, 42],
                      ((9, 12, 16)): [42, 68]}.items():
        assert prods[dims]["window"] == win, dims
        assert prods[dims]["witness_certified"] is True
    comp = {r["n"]: r for r in core.composite_square_table()}
    assert comp[9]["product_dp_lower"] == 36
    assert comp[12]["product_dp_lower"] == 54
    assert comp[16]["product_dp_lower"] == 81
    assert comp[25]["product_dp_lower"] == 144
    assert comp[32]["product_dp_lower"] == 189
    assert comp[64]["product_dp_lower"] == 729
    assert comp[81]["product_dp_lower"] == 1296
    assert comp[16]["window_own"] == [81, 135]
    assert comp[64]["window_own"] == [729, 2079]
    assert comp[9]["window_cited_sharp"] == [36, 44]


def test_profiles_class_k_and_spectral_nogos():
    prof = {r["n"]: r for r in core.profile_table([2, 3, 4, 5, 6])}
    for n in [2, 3, 4, 5, 6]:
        assert prof[n]["profiles_match"] is True
    assert prof[6]["M_normalized_eigenvalue"] == "1/36"
    ck = {r["n"]: r for r in core.class_k_table([2, 3, 4, 5, 6])}
    for n in [2, 3, 4, 5, 6]:
        row = ck[n]
        assert row["class_K_blind"] is True
        assert row["slice_maxrank_M"] == n * n
        assert row["slice_maxrank_Delta"] == 1
        assert row["rho1_M"] == 0 and row["rho1_Delta"] == n * n
        assert row["balanced_M"] is True
    ng = core.spectral_nogo_table()
    assert ng["GR_below_Q_tilde"] is True
    assert ng["GR_multiplicativity_fails"] is True
    assert ng["GR_not_universal_spectral_point"] is True
    assert ng["maxrank_axioms"]["normalized"] is False
    assert ng["rho1_axioms"]["monotone"] is False
    # monotonicity counterexample Delta_2 <= M_2
    assert core.verify_coordinate_matching(2, 2, 2, core.standard_square_matching(2))["certified"]


def test_asymptotic_brackets_and_conditional_ledger():
    rows = {r["n"]: r for r in core.asymptotic_rank_rows(
        [2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 25, 32, 64, 81])}
    expected = {2: 6, 3: 14, 4: 27, 5: 46, 6: 71, 7: 101, 8: 139, 9: 184,
                10: 236, 16: 718, 25: 2067, 32: 3712, 64: 19207, 81: 33580}
    for n, U in expected.items():
        assert rows[n]["r_tilde_upper_exclusive"] == U, n
        assert rows[n]["upper_checked"] and rows[n]["minimality_checked"]
        assert rows[n]["q_tilde"] == n * n
    assert rows[2]["r_tilde_equals_n_to_omega"] == "exact"
    assert rows[4]["r_tilde_equals_n_to_omega"] == "exact"
    assert "conditional" in rows[3]["r_tilde_equals_n_to_omega"]
    led = core.conditional_equivalence_ledger()
    assert led["omega_gt_2_proved"] is False
    assert "omega>2" in led["power_of_two_case"]
    wins = {tuple(r["dims"]): r for r in core.rectangular_asymptotic_windows()}
    assert wins[(3, 4, 4)]["window"] == [7, 12]
    assert wins[(9, 16, 16)]["window"] == [49, 144]
    assert wins[(2, 2, 5)]["window"] == [4, 4]
    assert RESULTS["summary"]["omega_gt_2_proved"] is False


def test_sources_and_ledger_fields():
    src = RESULTS["sources"]
    assert len(src) >= 12
    ids = {s["id"] for s in src}
    for required in ["VVWXZ24", "KMZ20", "WZ25", "LO15", "CHL19", "DPS25",
                     "CLVW20", "HEXAGON26", "LANDSBERG06", "VZ26",
                     "STRASSEN69", "LADERMAN76"]:
        assert required in ids
    assert RESULTS["startup_web_search"]["web_search_response_ids"]
    assert RESULTS["startup_web_search"]["fetch_content_response_ids"]
    assert RESULTS["startup_web_search"]["failed_fetches"]
    assert RESULTS["open_ledger"]["open_items"]
    assert RESULTS["open_ledger"]["honest_negatives"]
    assert RESULTS["open_ledger"]["conditional_dependencies"]
    for s in src:
        assert s["title"].strip() and s["url"].strip()
    targets = {t["target"]: t for t in RESULTS["open_ledger"]["target_sharpening_status"]}
    assert targets["Q(M_5)"]["committed_window"] == [12, 14]
    assert targets["Q(M_{3,4,4})"]["committed_window"] == [7, 8]
    assert targets["R(M_3)"]["committed_window"] == [17, 23]
    assert targets["R(M_4)"]["committed_window"] == [31, 48]
