"""Tests for Round-18 Wave-10 lane `round18_mm_asymptotic2`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_asymptotic2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_asymptotic2"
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
    assert RESULTS["lane"] == "round18_mm_asymptotic2"
    assert RESULTS["owner"] == "round18-mm-asymptotic2"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MMAS2-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_asymptotic2.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_mm_asymptotic2.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_mm_asymptotic2.py"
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
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18MMAS2-"), r[0]
        assert r[7] == "round18-mm-asymptotic2"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)
    assert {r[0] for r in rows[1:]} == {"R18MMAS2-%02d" % i for i in range(1, 15)}


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round18_mm_asymptotic2/core.py",
                "experiments/round18_mm_asymptotic2/sections.py",
                "experiments/round18_mm_asymptotic2/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        tree = ast.parse(text)
        for node in ast.walk(tree):
            assert not (isinstance(node, ast.Constant) and isinstance(node.value, float))
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mod = getattr(node, "module", "") or ""
                names = [a.name for a in node.names]
                assert "round18_mm_" not in mod
                assert "round17" not in mod
                for nm in names:
                    assert nm not in {"random", "time", "numpy", "scipy", "datetime"}


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] >= 15
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_wedderburn_records_recomputed():
    recs = core.all_records()
    expected = {
        "V4_trivial": (4, [1, 1, 1, 1]),
        "V4_pauli": (4, [2]),
        "Z2_3_trivial": (8, [1] * 8),
        "Z2_3_pauli": (8, [2, 2]),
        "F2_4_trivial": (16, [1] * 16),
        "F2_4_k1": (16, [2, 2, 2, 2]),
        "F2_4_k2": (16, [4]),
        "s3_trivial": (6, [1, 1, 2]),
        "d4_trivial": (8, [1, 1, 1, 1, 2]),
        "q8_trivial": (8, [1, 1, 1, 1, 2]),
        "a4_trivial": (12, [1, 1, 1, 3]),
    }
    assert len(recs) == 11
    for name, (mult, ident, inv, alpha), rec in recs:
        assert rec["certified"], name
        assert rec["order"] == len(mult)
        assert rec["blocks"] == expected[name][1]
        assert rec["order"] == expected[name][0]
        assert sum(b * b for b in rec["blocks"]) == rec["order"]
        assert rec["center_dimension"] == len(rec["blocks"])
        assert rec["group_axioms"]["associativity"]
        assert rec["group_axioms"]["identity"]
        assert rec["group_axioms"]["inverses"]
        assert rec["cocycle_axioms"]["normalised"]
        assert rec["cocycle_axioms"]["unit_modulus"]
        assert rec["cocycle_axioms"]["cocycle_identity"]
    # row table consistency
    rows = {r["name"]: r for r in RESULTS["records"]["records"]}
    assert len(rows) == 11
    assert rows["F2_4_k2"]["R_tilde"] == "4^omega"
    assert rows["a4_trivial"]["R_single_copy_exact"] is False
    assert rows["F2_4_k2"]["Qbar_C"] == 12
    assert rows["a4_trivial"]["R_tilde_at_omega_2"] == 12


def test_strassen_and_identities_recomputed():
    st = core.verify_strassen_7_terms()
    assert st["terms"] == 7 and st["equal_to_M2"] is True
    sq = core.verify_m2_tensor_square_identity()
    assert sq["equal"] and sq["support_M2"] == 8 and sq["support_M4"] == 64
    prof = core.check_matrix_mult_tensor_flatness()
    assert [list(x) for x in prof["M_2"]["profile"]] == [[1, 4], [3, 4], [5, 4]]
    assert all(prof["M_2"]["grams_flat"]) and all(prof["M_3"]["grams_flat"])


def test_product_identities_and_t4_ranks_recomputed():
    prod = core.verify_product_identities()
    assert len(prod) == 2
    for p in prod:
        assert p["A_tensor_product_identity"]
        assert p["T4_tensor_product_identity"]
        assert sum(b * b for b in p["block_product_degrees"]) == p["order_product"]
    t4 = core.group_t4_rank_report()
    assert len(t4) == 7
    for v in t4.values():
        assert v["rank_squeeze_equal_d2"]
        assert v["support"] == v["order"] * v["order"]
        assert v["crossing_cut_rank"] == v["order"] * v["order"]


def test_gr_border_and_power_ranges_recomputed():
    for m in range(1, 7):
        assert core.kmz_square(m) == core.kmz_gr(m, m, m)
    assert core.kmz_gr(2, 2, 2) == 3
    assert core.kmz_gr(4, 4, 4) == 12
    assert core.kmz_gr(1, 2, 4) == 2  # e+h<l branch eh
    assert core.kmz_group([1, 1, 2]) == 5
    assert core.kmz_group([2, 2, 2, 2]) == 12
    assert core.gr_m_n_power(2, k=1) == 3
    assert core.gr_m_n_power(2, k=2) == 12
    assert core.gr_m_n_power(2, k=3) == 48
    for k in range(1, 4):
        assert core.gr_group_power([2, 2, 2, 2], k) == core.gr_group_power([4], k)
    assert RESULTS["geometric_border_rank"]["gr_blind_all_checked_equal"] is True


def test_rectangular_table_recomputed():
    assert len(RESULTS["rectangular_kmz"]["formats"]) == 64
    assert RESULTS["rectangular_kmz"]["min_dim_one_count"] == 37
    for r in RESULTS["rectangular_kmz"]["formats"]:
        b, a, c = r["format"]
        assert r["GR_C"] == core.kmz_gr(b, a, c)
        assert r["Qbar_C"] == r["GR_C"]
    for s in RESULTS["rectangular_kmz"]["squares"]:
        assert s["agree"]


def test_asymptotic_chain_thresholds_recomputed():
    # x = 2^omega; at omega=2, x=4
    p = core.poly_sub([0, 0, 1], [0, 4])  # x^2 - 4x
    assert p == [0, -4, 1]
    assert core.poly_eval(p, 4) == 0
    assert core.poly_positive_above_4(p) is True
    q = core.poly_sub([0, 4], [16])
    assert q == [-16, 4] and core.poly_eval(q, 4) == 0
    assert core.poly_positive_above_4(q) is True
    assert core.poly_positive_above_4([0, 1]) is True
    assert core.poly_positive_above_4([0, -3, 1]) is True
    deck = {c["label"]: c for c in RESULTS["asymptotic_chains"]["difference_checks"]}
    assert deck["R~(M_4) - R~(M_2^oplus4)"]["zero_at_omega_2"]
    assert deck["R~(M_4) - R~(M_2^oplus4)"]["positive_for_x_gt_4"]
    assert RESULTS["asymptotic_chains"]["all_threshold_checks_ok"] is True


def test_padding_correction_recomputed():
    rep = core.padding_report()
    assert rep["padded_M2_padding_party_rank"] == 1
    assert rep["padded_Delta4_padding_party_rank"] == 1
    assert rep["padded_M2_profile_ranks"] == [4, 4, 4, 1, 4, 4, 4]
    assert rep["padded_Delta4_profile_ranks"] == [4, 4, 4, 1, 4, 4, 4]
    corr = RESULTS["padding_correction"]
    assert corr["corrected_Q_tilde_padded_M2"] == 1
    assert corr["corrected_Q_tilde_padded_Delta4"] == 1
    assert corr["corrected_R_tilde_padded_M2"] == "2^omega"
    assert corr["corrected_R_tilde_padded_Delta4"] == 4
    assert "1" in corr["correction"]["corrected_endpoints"]["Delta_M2_padded"]


def test_omega_brackets_recomputed():
    ar = core.omega_arithmetic()
    assert ar["omega_upper"] == "74111/31250"
    assert ar["omega_upper_lt_12_over_5"] is True
    assert ar["omega_upper_lt_5_over_2"] is True
    assert 2 ** 12 < 7 ** 5
    assert 3 ** 12 < 14 ** 5
    assert Fraction(2371552, 1000000) == Fraction(74111, 31250)
    assert RESULTS["omega_arithmetic"]["brackets"]["2^omega"].startswith("4 <= 2^omega")


def test_open_ledger_sources_and_non_empty():
    ol = RESULTS["open_ledger"]
    assert len(ol["honest_negatives"]) >= 5
    assert len(ol["open_problems"]) >= 4
    assert len(ol["residual_risks"]) >= 4
    src = RESULTS["sources"]
    for key in ("KMZ20", "WZ25", "CVZ17/23", "AS81", "VVWXZ24", "STR69"):
        assert key in str(src)
    assert "my108zx03z163u" in src["startup_web_search_response_ids"]
    assert "my1095zmlgf51b" in src["startup_fetch_content_response_ids"]
    assert RESULTS["matched_pair_ledger"]["no_certified_disjoint_interval"] is True
