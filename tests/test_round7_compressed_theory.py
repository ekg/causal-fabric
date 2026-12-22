"""Tests for Round-7 lane 4: compressed spacetime prediction theory."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7_compressed_theory import checks as ch
from experiments.round7_compressed_theory import core as c
from experiments.round7_compressed_theory import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7_compressed_theory"


def test_rule_classification_and_predicates():
    res = ch.check_rule_classification()
    assert res["failures"] == 0
    assert res["checks"] == 69
    cl = c.classify_rules()
    assert cl["lists"]["affine"] == [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]
    assert cl["lists"]["linear"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert cl["lists"]["literal"] == [15, 51, 85, 170, 204, 240]
    assert cl["lists"]["and_or"] == [128, 254, 192, 252, 136, 238, 160, 250]
    assert cl["lists"]["nilpotent_two"] == [0, 8, 64, 239, 253, 255]
    assert cl["counts"]["partition_sum"] == 256
    assert cl["counts"]["other_nonlinear"] == 228
    assert len(cl["permutive"]["left"]) == 16
    assert len(cl["permutive"]["right"]) == 16
    assert cl["permutive"]["both_left_right"] == [90, 105, 150, 165]
    assert len(cl["permutive"]["left_nonlinear"]) == 8
    assert 30 in cl["permutive"]["left_nonlinear"]
    # local decision-tree depth distribution
    depths = res["local_decision_tree_depth_counts"]
    assert depths == {"0": 2, "1": 6, "2": 54, "3": 194}
    assert res["local_decision_tree_depth_lists"]["0"] == [0, 255]
    assert res["local_decision_tree_depth_lists"]["1"] == [15, 51, 85, 170, 204, 240]
    # 24 depth-2 rules depend on all three local variables
    assert len([r for r in res["local_decision_tree_depth_lists"]["2"] if c.variable_dependence(r) == "lch"]) == 24
    # calibration / known rules
    assert c.local_rule(90, 1, 0, 0) == 1 and c.local_rule(90, 0, 1, 0) == 0
    assert c.linear_terms(90) == (-1, 1)
    assert c.linear_terms(150) == (-1, 0, 1)
    assert c.linear_terms(170) == (-1,)


def test_trivial_and_nilpotent_exact_forms():
    triv = ch.check_trivial_literal_forms()
    assert triv["failures"] == 0
    assert triv["checks"] == 14112
    nil = ch.check_nilpotent_two()
    assert nil["failures"] == 0
    assert nil["checks"] == 6444
    assert nil["constant_sets_by_T"]["2"]["rules"] == [0, 8, 64, 239, 253, 255]
    assert nil["constant_sets_by_T"]["3"]["rules"] == [0, 8, 64, 239, 253, 255]
    assert nil["constant_sets_by_T"]["4"]["rules"] == [0, 8, 64, 239, 253, 255]
    # exact trivial formulas on a hand fixture w0=[1,0,1,1,0]
    slp = c.slp_from_word([1, 0, 1, 1, 0])
    assert c.predict_trivial(204, 5, 2, slp) == 1
    assert c.predict_trivial(51, 1, 2, slp) == 0
    assert c.predict_trivial(240, 2, 3, slp) == 0  # i-T=1 -> w0[1]=0
    assert c.predict_trivial(15, 3, 4, slp) == 1  # w0[1] xor (3 mod 2) = 1
    assert c.predict_trivial(170, 2, 1, slp) == 1  # w0[3]=1
    assert c.predict_trivial(85, 1, 1, slp) == 0  # w0[2] xor 1 = 0
    # nilpotent rules at T=2 are independent of row
    assert c.predict_nilpotent_two(8, 2, 100, slp) == 0
    assert c.predict_nilpotent_two(239, 2, 100, slp) == 1
    assert c.predict_nilpotent_two(8, 1, 1, slp) == c.local_rule(8, 1, 0, 1) == 0


def test_and_or_closed_forms_and_slp_range_summaries():
    res = ch.check_and_or_forms()
    assert res["failures"] == 0
    assert res["checks"] == 28224
    assert res["max_observed_visits"] <= res["visit_bound"]
    slp = c.slp_from_word([1, 0, 1, 1, 0, 1])
    assert c.predict_and_or_cell(128, 1, 2, slp)[0] == 0  # interval [1,3] contains w0[1]=0
    assert c.predict_and_or_cell(192, 2, 3, slp)[0] == 0  # [1,3] has w0[1]=0
    assert c.predict_and_or_cell(252, 2, 3, slp)[0] == 1  # OR [1,3] =1
    assert c.predict_and_or_cell(160, 2, 2, slp)[0] == 0  # positions 0,2,4 -> 1&1&0
    assert c.predict_and_or_cell(250, 2, 2, slp)[0] == 1
    # Range summaries: empty identities and parity
    assert c.slp_range_query(slp, 0, 0, op="and") == (True, 0)
    assert c.slp_range_query(slp, 0, 0, op="or") == (False, 0)
    assert c.slp_range_query(slp, 0, 0, op="xor") == (0, 0)
    # odd positions 1,3,5 -> 0,1,1
    val, visits = c.slp_range_query(slp, 0, 6, op="and", parity=1)
    assert val is False and visits <= 4 * slp.g + 1
    val, _ = c.slp_range_query(slp, 0, 6, op="or", parity=1)
    assert val is True
    # even positions 0,2,4 -> 1,1,0 -> xor 0
    val, _ = c.slp_range_query(slp, 0, 6, op="xor", parity=0)
    assert val == 0
    assert c.slp_expand(slp) == [1, 0, 1, 1, 0, 1]


def test_slp_bounds_range_queries_and_huge_T():
    res = ch.check_slp_bounds_and_range()
    assert res["failures"] == 0
    assert res["checks"] == 153187
    assert res["max_observed_range_visits"] <= res["max_visit_bound"]
    assert res["max_observed_range_visits"] == 33
    assert res["max_visit_bound"] == 41
    assert res["compressed_and_or_prediction_checks"] == 9936
    assert res["huge_T_checks"] == 480
    pt = ch.check_slp_point_vs_expansion_bound()
    assert pt["failures"] == 0
    assert pt["checks"] == 40
    # doubling chain tight bound and exact visit count
    for g in (4, 8, 10):
        slp = c.doubling_slp(1, g)
        stats = c.slp_stats(slp)
        N = stats["length"][slp.root]
        assert N == 1 << (g - 1)
        assert max(stats["depth"]) == g
        for pos in (0, N // 2, N - 1):
            val, visits = c.slp_query_bit(slp, pos, count_visits=True)
            assert val == 1 and visits == g
    # Fibonacci grammar sanity and range query
    fib = c.fibonacci_slp(10)
    word = c.slp_expand(fib)
    assert len(word) == c.slp_stats(fib)["length"][fib.root]
    for lo, hi in ((0, len(word)), (1, len(word) - 1), (len(word) // 2, len(word))):
        for op in ("and", "or", "xor"):
            for parity in (None, 0, 1):
                got, visits = c.slp_range_query(fib, lo, hi, op=op, parity=parity)
                assert got == ch.direct_range_query(word, lo, hi, op, parity)
                assert visits <= 4 * fib.g + 1
    # huge-T predictions on alternating compressed row against direct endpoint formula
    alt = c.alternating_doubling_slp(8, (0, 1))
    alt_word = c.slp_expand(alt)
    assert len(alt_word) == 64
    T = 10**18 + 7
    for i in (0, 32, 63, -1, 66):
        for r in c.AND_OR_RULES:
            got, visits = c.predict_and_or_cell(r, T, i, alt)
            assert got == ch.direct_and_or_prediction(r, T, i, alt_word)
            assert visits <= 4 * alt.g + 1


def test_affine_offset_and_queries():
    res = ch.check_affine_rules_and_offset()
    assert res["failures"] == 0
    assert res["checks"] == 14880
    for r in c.AFFINE_RULES:
        lin = c.linear_part_of_affine(r)
        assert lin in c.LINEAR_RULES
        if r in c.CONSTANT_RULES:
            assert c.affine_constant_at_time(r, 5) == (1 if r == 255 else 0)
        elif r in (195, 165, 153):
            assert c.affine_constant_at_time(r, 3) == 1
            assert c.affine_constant_at_time(r, 0) == 0
        elif r in (105, 85, 51, 15):
            assert c.affine_constant_at_time(r, 3) == 1
            assert c.affine_constant_at_time(r, 4) == 0
        elif r in c.LITERAL_RULES:
            pass
    # explicit affine witness rule 195 = linear 60 xor 1: T=1 offset flips all-zero row
    slp = c.slp_from_word([0, 0, 0, 0])
    assert c.predict_affine(195, 1, 2, slp) == 1
    assert c.predict_affine(60, 1, 2, slp) == 0
    # rule 105 = linear 150 xor 1: offset T mod 2
    assert c.predict_affine(105, 2, 2, slp) == 0
    assert c.predict_affine(105, 3, 2, slp) == 1


def test_additive_algebra_support_and_digit_dp():
    res = ch.check_additive_algebra()
    assert res["failures"] == 0
    assert res["checks"] == 64019
    assert res["digit_dp_checks"] >= 14341
    block = {row["k"]: row for row in res["rule150_block_rows"]}
    assert block[8]["support_size"] == 341
    assert block[10]["support_size"] == 1365
    assert block[12]["support_size"] == 5461
    assert all(row["support_size"] == row["formula"] for row in res["rule150_block_rows"])
    assert all(row["support_size"] == 3 for row in res["rule150_pow2_rows"])
    # exact support fixtures
    assert len(c.power_polynomial(90, 255)) == 256
    assert len(c.power_polynomial(90, 256)) == 2
    assert len(c.power_polynomial(60, 1023)) == 1024
    assert len(c.power_polynomial(102, 1023)) == 1024
    assert len(c.power_polynomial(150, 1023)) == 1365
    assert len(c.power_polynomial(150, 1024)) == 3
    # digit DP vs specific exact coefficients
    p90 = c.power_polynomial(90, 127)
    for d in (min(p90), max(p90), 0):
        assert c.coefficient_of_power(90, 127, d) == p90.get(d, 0)
    for d in range(-131, 132):
        assert c.coefficient_of_power(90, 127, d) == p90.get(d, 0)
    # closed form support for two-term and Rule150 block
    assert c.support_size_closed_form(60, 127) == 128
    assert c.support_size_closed_form(150, 1023) == 1365
    assert c.support_size_closed_form(150, 1024) is None
    # Frobenius p^T identity check
    for r in c.LINEAR_RULES:
        if not c.LINEAR_TERMS[r]:
            continue
        for k in (1, 2, 3):
            lhs = c.power_polynomial(r, 1 << k)
            terms = c.LINEAR_TERMS[r]
            expected = {d * (1 << k): 1 for d in terms}
            assert lhs == expected


def test_blackbox_queries_degrees_and_local_depths():
    res = ch.check_blackbox_query_certificates()
    assert res["failures"] == 0
    assert res["checks"] == 436
    assert res["wide_T_values"][90] == {7: 8, 255: 256, 1023: 1024}
    assert res["wide_T_values"][150] == {7: 11, 255: 341, 1023: 1365}
    assert ch.and_or_blackbox_count(128, 3, 3, 10) == 7
    assert ch.and_or_blackbox_count(128, 3, 2, 10) == 0
    assert ch.and_or_blackbox_count(192, 3, 3, 10) == 4
    assert ch.and_or_blackbox_count(250, 2, 4, 10) == 3
    deg = ch.check_truth_table_degrees()
    assert deg["failures"] == 0
    assert deg["checks"] == 1350
    assert deg["degree_counts"]["0"] == {"1": 256}
    assert deg["degree_counts"]["1"] == {"0": 2, "1": 14, "2": 112, "3": 128}
    assert deg["degree_counts"]["2"] == {"0": 6, "1": 14, "2": 12, "3": 54, "4": 90, "5": 80}
    assert deg["degree0_sets"]["1"] == [0, 255]
    assert deg["degree0_sets"]["2"] == [0, 8, 64, 239, 253, 255]
    assert deg["dependence_size_counts"]["1"] == {"0": 2, "1": 6, "2": 30, "3": 218}
    seqs = {int(k): v["degrees"] for k, v in deg["selected_degree_sequences"].items()}
    assert seqs[30] == [1, 2, 3, 5, 7, 9, 11]
    assert seqs[110] == [1, 3, 5, 6, 8, 10, 11]
    assert seqs[128] == [1, 3, 5, 7, 9, 11, 13]
    assert seqs[150] == [1, 1, 1, 1, 1, 1, 1]
    assert seqs[160] == [1, 2, 3, 4, 5, 6, 7]
    assert seqs[192] == [1, 2, 3, 4, 5, 6, 7]
    assert seqs[232] == [1, 2, 4, 6, 8, 10, 12]
    # cone cost formulas / boundary witnesses
    bc = ch.check_boundary_and_cost_formulas()
    assert bc["failures"] == 0
    assert bc["checks"] == 304
    rows = bc["boundary_witnesses"]["rows"]
    assert (rows[0]["rule"], rows[0]["line_zero_padded"], rows[0]["ring_mod_N"]) == (170, 0, 1)
    assert (rows[1]["rule"], rows[1]["line_zero_padded"], rows[1]["ring_mod_N"]) == (90, 1, 0)


def test_claims_ledger_notes_and_artifacts():
    claims_path = LANE / "claims.tsv"
    assert claims_path.exists()
    with claims_path.open(newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 13
    allowed_status = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for row in rows:
        assert row["status"] in allowed_status
        assert row["id"].startswith("L7-L4-C")
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["owner"] == "lane4"
        assert row["round"] == "7"
    assert {row["status"] for row in rows} == {"proved", "conjectural"}
    assert any("Open problem A" in row["claim"] or "general non-monomial" in row["claim"] for row in rows if row["status"] == "conjectural")
    notes = (LANE / "notes.md").read_text()
    for needle in (
        "Theorem 1",
        "Theorem 3",
        "Theorem 4",
        "Theorem 5",
        "Theorem 7",
        "Theorem 9",
        "Theorem 10",
        "Theorem 12",
        "Theorem 13",
        "Theorem 14",
        "Theorem 15",
        "Theorem 17",
        "Conjecture B",
        "Open problem A",
        "283,065",
    ):
        assert needle in notes
    # results/manifest consistency in the committed artifacts
    results_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    assert results_path.exists() and manifest_path.exists()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    results = json.loads(results_path.read_text())
    assert results["checks"]["totals"] == {"functions": 11, "checks": 283065, "failures": 0}
    assert results["model"]["coefficient_field"] == "GF(2)"
