"""Tests for Round-6 lane 5: additive/linear CA grammar compression."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round6_linear_grammar import checks as ch
from experiments.round6_linear_grammar import core as c
from experiments.round6_linear_grammar import examples as ex

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round6_linear_grammar"


def test_frobenius_and_dyadic_product_identities():
    frob = ch.check_frobenius_identity(4)
    assert frob["checks"] == 32
    assert frob["failures"] == 0
    assert all(r["ok"] for r in frob["rows"])
    prod = ch.check_dyadic_product_identity(4)
    assert prod["checks"] == 248
    assert prod["failures"] == 0
    assert prod["k_max"] == 4
    # Linear elementary rules in the calibration encoding.
    rules = c.linear_elementary_rules()
    assert [r for r, _ in rules] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert dict(rules)[90] == (-1, 1)
    assert dict(rules)[150] == (-1, 0, 1)
    assert dict(rules)[170] == (-1,)


def test_dyadic_rule90_exact_verification_and_size():
    ver = ch.verify_dyadic_rule90(8)
    assert ver["checks"] == 90
    assert ver["failures"] == 0
    assert ver["k_max"] == 8
    assert all(r["bitboard_matches"] for r in ver["rows"])
    assert all(r["support_points"] == 3 ** r["k"] for r in ver["rows"])
    assert all(r["delta_leaves"] == 3 ** r["k"] for r in ver["rows"])
    # Exact k=8 fixture values.
    row8 = ex.dyadic_rule90_row(8)
    assert row8["program_nodes"] == 1 + 3 * 8 == 25
    assert row8["program_bits"] == 590
    assert row8["dense_cells"] == 130816
    assert row8["dense_table_bits"] == 130838
    assert row8["ones_count"] == 6561
    assert row8["sparse_table_bits"] == 111571
    assert row8["unfolded_tree_nodes"] == 16401
    assert row8["dense_to_program"] == {"num": 130838, "den": 590, "exact": "130838/590"}
    b8 = row8["program_bits_breakdown"]
    assert b8["header_bits"] + b8["node_bits"] == b8["total_bits"] == 590
    assert b8["program_nodes"] == 25
    # A larger exact row: no simulation needed, formula/proof gives counts.
    row16 = ex.dyadic_rule90_row(16)
    assert row16["program_nodes"] == 49
    assert row16["program_bits"] == 1752
    assert row16["dense_table_bits"] == 8589869094
    assert row16["ones_count"] == 43046721
    assert row16["program_lt_dense_table"] is True
    table = ex.dyadic_rule90_table(k_max=16, verify_k=8)
    assert table["first_k_program_lt_dense_table"] == 4
    assert table["first_k_program_lt_dense_payload"] == 4
    assert table["first_k_program_lt_sparse_table"] == 3
    assert [r["k"] for r in table["small_reversal_rows"]] == [0, 1, 2, 3]


def test_general_additive_rules_and_rule150_collisions():
    ver = ch.verify_general_additive_rules(5)
    assert ver["checks"] == 294
    assert ver["failures"] == 0
    assert ver["rules_checked"] == [60, 90, 102, 150, 170, 204, 240]
    summary = ex.linear_rule_summary(5)
    rows = {r["rule"]: r for r in summary["rows"]}
    assert rows[0]["nonzero"] is False
    assert rows[90]["program_nodes"] == 16
    assert rows[150]["program_nodes"] == 21
    assert rows[170]["program_nodes"] == 11
    assert rows[90]["support_points"] == 3 ** 5 == 243
    assert rows[150]["support_points"] == 416
    assert rows[150]["unfolded"]["delta_leaves"] == 4 ** 5 == 1024
    assert rows[150]["support_points"] < rows[150]["unfolded"]["delta_leaves"]
    witness = ex.proof_witnesses()
    assert witness["rule150_k_1"]["collisions_present"] is False
    assert witness["rule150_k_2"]["collisions_present"] is True
    assert witness["rule150_k_2"]["support_points"] == 12
    assert witness["rule150_k_2"]["unfolded_delta_leaves"] == 16


def test_row_rule90_program_encoding_and_bigint_eval():
    ver = ch.verify_row_program(255)
    assert ver["checks"] == 2048
    assert ver["failures"] == 0
    rows = {r["t"]: r for r in ver["rows"]}
    for t in range(0, 256):
        s = t.bit_count()
        assert rows[t]["nodes"] == 1 + 3 * s
        assert rows[t]["unfolded_tree_nodes"] == 4 * (2 ** s) - 3
        assert rows[t]["delta_leaves"] == 2 ** s
        assert rows[t]["bigint_shift_ops"] == 2 * s
        assert rows[t]["bigint_xor_ops"] == s
        assert rows[t]["support_bits"] == 2 ** s
    r255 = ex.row_rule90_row(255)
    assert r255["program_nodes"] == 25
    assert r255["program_bits"] == 398
    assert r255["row_payload_bits"] == 511
    assert r255["row_table_bits"] == 525
    assert r255["support_bits"] == 256
    assert r255["unfolded_tree_nodes"] == 1021
    assert r255["row_eval"] == {
        "node_evals": 25,
        "bigint_shift_ops": 16,
        "bigint_xor_ops": 8,
        "operand_width_bits": 511,
    }
    assert r255["dag_path_query_valid_nonzero"] == {
        "node_entries": 17,
        "child_bbox_tests": 16,
        "leaf_entries": 1,
    }
    # Exact dense-row fixture: only 1096 program bits vs 131093 row-table bits.
    r65535 = ex.row_rule90_row(65535)
    assert r65535["popcount"] == 16
    assert r65535["program_nodes"] == 49
    assert r65535["program_bits"] == 1096
    assert r65535["row_table_bits"] == 131093
    assert r65535["support_bits"] == 65536
    assert r65535["row_table_to_program"] == {
        "num": 131093,
        "den": 1096,
        "exact": "131093/1096",
    }
    row_table = ex.row_rule90_table(verify_max=255)
    assert row_table["first_t_program_lt_row_table"] == 255
    assert row_table["first_t_program_lt_row_payload"] == 255
    assert ex.row_rule90_row(127)["program_lt_row_table"] is False
    assert ex.row_rule90_row(255)["program_lt_row_table"] is True


def test_exact_cell_formula_and_dag_path_query_cost():
    ver = ch.verify_cell_queries(127)
    assert ver["failures"] == 0
    assert ver["formula_checks"] == 17152
    assert ver["dag_query_checks"] == 17152
    assert ver["valid_nonzero_queries"] == 3 ** 7 == 2187
    assert ver["bad_valid_cost_count"] == 0
    assert ver["max_node_entries_any"] == 15
    assert ver["max_child_tests_any"] == 14
    assert ver["max_node_entries_valid_nonzero"] == 15
    assert ver["formula_word_ops_upper_bound"] == 9
    for row in ver["valid_cost_stats"]:
        s = row["popcount"]
        assert row["node_entries"] == 2 * s + 1
        assert row["child_bbox_tests"] == 2 * s
        assert row["leaf_entries"] == 1
    # Small signed-binary witnesses (support is not every same-parity cell).
    assert c.rule90_cell_formula(5, 3) == 1
    assert c.rule90_cell_formula(5, 1) == 0
    assert c.rule90_cell_formula(5, -1) == 0
    assert c.rule90_cell_formula(5, -5) == 1
    witness = ex.proof_witnesses()
    assert witness["t_5"]["support_positions"] == [-5, -3, 3, 5]
    assert witness["t_5"]["formula_support_matches"] is True
    assert witness["t_7"]["support_positions"] == [
        -7, -5, -3, -1, 1, 3, 5, 7,
    ]
    assert witness["t_15"]["support_count"] == 16


def test_dyadic_point_query_cost_and_program_accounting():
    q = ch.verify_dyadic_point_queries(5)
    assert q["checks"] == 2666
    assert q["failures"] == 0
    assert q["max_node_entries_any"] == 11
    assert q["max_child_tests_any"] == 15
    assert q["max_node_entries_valid_nonzero"] == 11
    assert q["rows"][-1]["k"] == 5
    assert q["rows"][-1]["max_node_entries"] == 2 * 5 + 1
    assert q["rows"][-1]["max_child_tests"] == 3 * 5
    bits = ch.verify_program_bit_accounting()
    assert bits["checks"] == 539
    assert bits["failures"] == 0
    # Dyadic eval stats at k=8 from the bitboard evaluator.
    ev = c.dyadic_rule90_eval(8)
    assert ev["node_evals"] == 25
    assert ev["bigint_shift_ops"] == 16
    assert ev["bigint_xor_ops"] == 16
    assert ev["canvas_total_bits"] == 130816
    assert ev["final_set_bits"] == 6561


def test_results_and_claims_consistency():
    results_path = LANE / "data" / "results.json"
    assert results_path.exists()
    results = json.loads(results_path.read_text())
    assert results["dyadic_rule90"]["first_k_program_lt_dense_table"] == 4
    assert results["dyadic_rule90"]["rows"][8]["dense_to_program"] == {
        "num": 130838,
        "den": 590,
        "exact": "130838/590",
    }
    assert results["row_rule90"]["first_t_program_lt_row_table"] == 255
    for name, block in results["checks"].items():
        if "failures" in block:
            assert block["failures"] == 0, name
    claims_path = LANE / "claims.tsv"
    rows = list(csv.reader(claims_path.open(), delimiter="\t"))
    assert rows[0] == [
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
    assert len(rows) >= 2
    assert all(len(r) == 9 for r in rows)
    assert [r[0] for r in rows[1:]] == [f"L6-L5-C{i}" for i in range(1, len(rows))]
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    assert all(r[2] in allowed for r in rows[1:])
    assert all(r[7] == "lane5" and r[8] == "6" for r in rows[1:])
