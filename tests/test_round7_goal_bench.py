"""Tests for Round-7 lane 10: goal protocol and compressed spacetime benchmark."""

from __future__ import annotations

import copy
import csv
import hashlib
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7_goal_bench import benchmark as bench
from experiments.round7_goal_bench import ca
from experiments.round7_goal_bench import evaluate_queue as eq
from experiments.round7_goal_bench import grammars as gr
from experiments.round7_goal_bench import slp as slp_mod

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7_goal_bench"
QUEUE_PATH = ROOT / "mission_queue.json"


def test_slp_encoding_point_queries_and_range_queries():
    zero8 = gr.all_zero(8)
    assert zero8.n == 8 and zero8.g == 4
    assert zero8.bits["total_bits"] == 27
    p01_8 = gr.periodic_01(8)
    assert p01_8.g == 5 and p01_8.bits["total_bits"] == 37
    tm3 = gr.thue_morse(3)
    assert tm3.n == 8 and tm3.g == 7 and tm3.bits["total_bits"] == 53
    fib5 = gr.fibonacci(5)
    assert fib5.n == 13 and fib5.g == 7 and fib5.bits["total_bits"] == 53
    lcg8 = gr.lcg_row(8)
    assert lcg8.n == 8 and lcg8.g == 7 and lcg8.bits["total_bits"] == 53
    assert slp_mod.expansion_ops(8) == 15

    row = gr.single_seed(16, 5)
    bits = row.slp.expand(row.root)
    assert bits == [0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    visits_all = []
    for pos in range(16):
        bit, visits = row.slp.point_query(row.root, pos)
        assert bit == bits[pos]
        assert 1 <= visits <= row.g
        visits_all.append(visits)
    assert max(visits_all) <= row.g
    leaf = row.slp.bit(0)
    assert row.slp.point_query(leaf, 0) == (0, 1)  # one inspection at a leaf

    # Grammar bits breakdown sums exactly.
    b = row.bits
    assert b["total_bits"] == b["length_bits"] + b["ref_bits"] + b["node_bits"]
    assert b["node_bits"] == b["terminal_nodes"] * 3 + b["cat_nodes"] * (2 + 2 * b["ref_bits"])
    assert row.g == b["node_count"]

    # All-one metadata and cyclic range queries.
    ones = gr.all_one(16)
    meta = ones.slp.all_one_metadata(ones.root)
    assert meta["prep_ops"] == ones.g
    assert meta["all_one"][ones.root] is True
    full = ones.slp.range_all_ones_cyclic(ones.root, meta, 3, 16)
    assert full["all_one"] is True and full["visits"] == 0
    seg = ones.slp.range_all_ones_cyclic(ones.root, meta, 12, 8)
    assert seg["all_one"] is True and seg["range_parts"] == 2 and seg["visits"] > 0
    mixed = gr.single_seed(16, 5)
    meta_m = mixed.slp.all_one_metadata(mixed.root)
    assert mixed.slp.range_all_ones_cyclic(mixed.root, meta_m, 5, 1)["all_one"] is True
    assert mixed.slp.range_all_ones_cyclic(mixed.root, meta_m, 4, 2)["all_one"] is False
    wrapped = mixed.slp.range_all_ones_cyclic(mixed.root, meta_m, 15, 8)
    assert wrapped["all_one"] is False and wrapped["range_parts"] == 2


def test_rule_conventions_additive_terms_and_small_exact_predictions():
    # Linear elementary rules under the calibration convention.
    linear = sorted(ca.ADDITIVE_RULES)
    assert linear == [0, 60, 90, 102, 150, 170, 204, 240]
    assert ca.RULE_INFO[90]["D"] == (-1, 1)
    assert ca.RULE_INFO[102]["D"] == (-1, 0)
    assert ca.RULE_INFO[60]["D"] == (0, 1)
    assert ca.RULE_INFO[150]["D"] == (-1, 0, 1)
    assert ca.RULE_INFO[170]["D"] == (-1,)
    assert ca.RULE_INFO[240]["D"] == (1,)
    assert ca.RULE_INFO[204]["D"] == (0,)
    assert ca.RULE_INFO[51]["closed_form"] == "not_center"
    assert ca.RULE_INFO[128]["closed_form"] == "and_cone"

    # Unary/small sanity values under f_R(l,c,h) = (R >> (4l+2c+h)) & 1.
    assert ca.rule_eval(90, 1, 0, 1) == 0
    assert ca.rule_eval(90, 1, 0, 0) == 1
    assert ca.rule_eval(51, 0, 0, 0) == 1
    assert ca.rule_eval(51, 0, 1, 1) == 0
    assert ca.rule_eval(128, 1, 1, 1) == 1
    assert ca.rule_eval(128, 1, 1, 0) == 0
    assert ca.rule_eval(30, 1, 1, 1) == 0

    # Exhaustive small comparison for every rule on several grammars.
    rows = [gr.periodic_01(8), gr.single_seed(8, 3), gr.thue_morse(3), gr.all_one(8), gr.all_zero(8)]
    for row in rows:
        bits = row.slp.expand(row.root)
        gb = row.bits["total_bits"]
        for rule in ca.BENCHMARK_RULES:
            for T in range(0, 5):
                brute = ca.evolve(bits, T, rule)
                for i in range(8):
                    tr = ca.trivial_prediction(row.slp, row.root, 8, rule, T, i, gb)
                    if tr is not None:
                        assert tr["predicted_bit"] == brute[i]
                    if ca.RULE_INFO[rule]["D"] is not None:
                        ad = ca.additive_prediction(row.slp, row.root, 8, rule, T, i, gb)
                        assert ad["predicted_bit"] == brute[i]
                        prof = ca.additive_support_profile(8, rule, T)
                        assert prof["support_size"] <= min(8, len(ca.RULE_INFO[rule]["D"]) ** prof["popcount_T"])


def test_rule128_and_cone_formula_counters():
    # Rule 128 equals AND over radius-T window on the closed ring.
    for n in range(1, 9):
        row = gr.lcg_row(n)
        bits = row.slp.expand(row.root)
        for T in range(0, 5):
            brute = ca.evolve(bits, T, 128)
            for i in range(n):
                window = [(i + o) % n for o in range(-T, T + 1)]
                expected = 1
                for pos in window:
                    expected &= bits[pos]
                assert brute[i] == expected
                tr = ca.trivial_prediction(row.slp, row.root, n, 128, T, i, row.bits["total_bits"])
                assert tr["predicted_bit"] == expected

    for n in range(1, 12):
        for T in range(0, 10):
            brute = sum(min(n, 2 * r + 1) for r in range(T))
            assert ca.cone_rule_evals(n, T) == brute
            assert ca.cone_base_queries(n, T) == min(n, 2 * T + 1)

    # Exact layer counters on small rows including wrap saturation.
    for n in (1, 2, 3, 8, 9):
        row = gr.periodic_01(n) if n % 2 == 0 else gr.single_seed(n, n // 2)
        bits = row.slp.expand(row.root)
        gb = row.bits["total_bits"]
        for rule in (30, 90, 128):
            for T in range(0, 7):
                brute = ca.evolve(bits, T, rule)
                for i in range(n):
                    cc = ca.compressed_cone_prediction(row.slp, row.root, n, rule, T, i, gb)
                    ec = ca.expanded_cone_prediction(row.slp, row.root, n, rule, T, i, gb)
                    assert cc["predicted_bit"] == brute[i] == ec["predicted_bit"]
                    assert cc["rule_evals"] == ec["rule_evals"] == ca.cone_rule_evals(n, T)
                    assert cc["base_queries"] == ec["base_queries"] == ca.cone_base_queries(n, T)
                    assert cc["time_ops"] == cc["base_visits"] + cc["rule_evals"] + 1
                    assert cc["memory_bits"] == gb + cc["peak_layer_terms"]
                    assert ec["time_ops"] == slp_mod.expansion_ops(n) + ca.cone_base_queries(n, T) + ca.cone_rule_evals(n, T) + 1
                    assert ec["memory_bits"] == max(
                        gb + n, n + ca.cone_base_queries(n, T), ec["peak_layer_terms"]
                    )


def test_additive_support_sizes_and_large_sparse_identities():
    # Dense vs sparse support family N=3*2^k.
    dense_150 = []
    for k in range(1, 11):
        n = 3 * (1 << k)
        dense = (1 << k) - 1
        sparse = 1 << k
        for rule in (60, 90, 102):
            pd = ca.additive_support_profile(n, rule, dense)
            ps = ca.additive_support_profile(n, rule, sparse)
            assert pd["support_size"] == dense + 1 == 1 << k
            assert ps["support_size"] == 2
            assert pd["popcount_T"] == k
        p150 = ca.additive_support_profile(n, 150, dense)
        dense_150.append(p150["support_size"])
        assert ca.additive_support_profile(n, 150, sparse)["support_size"] == 3
        assert p150["support_size"] <= 3 ** k
    assert dense_150 == [3, 5, 11, 21, 43, 85, 171, 341, 683, 1365]

    # Exact supports at N=2^30, T=2^29 (single-bit Frobenius horizon).
    n = 1 << 30
    T = 1 << 29
    expected = {
        60: (0, T),
        90: (),
        102: (0, T),
        150: (0,),
        170: (T,),
        204: (0,),
        240: (T,),
    }
    for rule, support in expected.items():
        prof = ca.additive_support_profile(n, rule, T)
        assert prof["support"] == support
        assert prof["support_size"] == len(support)
    # Cached support profile and exact SLP prediction at huge N.
    tm = gr.thue_morse(30)
    gb = tm.bits["total_bits"]
    prof = ca.additive_support_profile(n, 240, T)
    ad = ca.additive_prediction(tm.slp, tm.root, n, 240, T, 0, gb, prof)
    assert ad["predicted_bit"] == ((0 - T) % n).bit_count() & 1
    assert ad["time_ops"] == prof["factor_ops"] + prof["conv_ops"] + ad["slp_visits"] + 1


def test_reduced_current_verification_grid_zero_failures():
    # A compact fresh execution of the verification harness (committed full
    # battery counts are asserted separately).
    rows = []
    for n in range(1, 6):
        for row in bench._grammar_rows_for_n(n):
            rows.append((row, [0, 1, 2, 3]))
    result = bench._verification_grid(rows, "pytest_reduced")
    assert result["failure_count"] == 0
    assert result["failures"] == []
    assert result["formula_checks"] > 0
    assert set(result["cell_comparisons"]) == {
        "compressed_additive",
        "compressed_cone_slp",
        "compressed_trivial",
        "expanded_cone",
        "expanded_full",
    }
    assert all(count > 0 for count in result["cell_comparisons"].values())


def test_committed_results_manifest_and_all_quoted_counts():
    manifest = json.loads((LANE / "manifest.json").read_text())
    raw = (LANE / "data" / "results.json").read_bytes()
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["parameters"]["verification_small_N_max"] == 10
    assert manifest["parameters"]["verification_small_T_max"] == 6
    assert manifest["parameters"]["additive_k_max"] == 10
    assert manifest["parameters"]["nonlinear_k_max"] == 8
    assert manifest["parameters"]["large_N_log2"] == 30

    results = json.loads(raw)
    assert results["lane"] == "round7_goal_bench"
    assert results["benchmark_rules"] == [0, 30, 51, 60, 90, 102, 110, 128, 150, 170, 204, 240, 255]
    assert results["additive_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]

    ver = results["checks"]["verification"]
    assert ver["failure_count"] == 0
    assert ver["total_checks"] == 599718
    assert ver["formula_checks"] == 455100
    assert ver["cell_comparisons_total"] == 144618
    small = ver["batteries"]["small_exhaustive"]
    med = ver["batteries"]["medium_targeted"]
    assert small["failure_count"] == 0 and med["failure_count"] == 0
    assert small["total_checks"] == 356394
    assert med["total_checks"] == 243324
    assert small["cell_comparisons"] == {
        "compressed_additive": 15904,
        "compressed_cone_slp": 25844,
        "compressed_trivial": 13916,
        "expanded_cone": 25844,
        "expanded_full": 4914,
    }
    assert med["cell_comparisons"] == {
        "compressed_additive": 11264,
        "compressed_cone_slp": 18304,
        "compressed_trivial": 9856,
        "expanded_cone": 18304,
        "expanded_full": 468,
    }
    assert ver["caps"]["small_N"] == [1, 10]
    assert ver["caps"]["small_T"] == [0, 6]

    large = results["checks"]["large_closed_form"]
    assert large["failure_count"] == 0
    assert large["N"] == 1 << 30
    assert large["total_checks"] == 5014
    assert large["point_checks"] == 44
    assert large["trivial_checks"] == 1120
    assert large["additive_checks"] == 336
    assert large["counter_checks"] == 3514
    assert large["explicit_expansion_infeasible"] is True
    assert large["explicit_expansion_time_ops_lower_bound_at_T_2p29"] == 576460754450907136
    assert large["grammar_node_counts"] == {
        "thue_morse": 61,
        "periodic_01": 32,
        "all_one": 31,
        "all_zero": 31,
    }
    assert large["grammar_bits"] == {
        "thue_morse": 869,
        "periodic_01": 402,
        "all_one": 399,
        "all_zero": 399,
    }

    additive = results["benchmark"]["additive_scaling"]
    nonlinear = results["benchmark"]["nonlinear_scaling"]
    assert additive["row_count"] == 200 == len(additive["rows"])
    assert nonlinear["row_count"] == 305 == len(nonlinear["rows"])
    fb = results["benchmark"]["finite_boundaries"]
    add_fb = fb["additive"]
    nl_fb = fb["nonlinear"]
    assert add_fb["time_strict_loss_count"] == 1
    assert add_fb["time_tie_count"] == 1
    only_loss = add_fb["time_strict_losses_vs_expanded_full"][0]
    assert (only_loss["k"], only_loss["N"], only_loss["T"], only_loss["rule"], only_loss["grammar"]) == (
        1, 6, 1, 150, "periodic_01"
    )
    assert only_loss["additive"]["time_ops"] == 19
    assert only_loss["expanded_full"]["time_ops"] == 18
    assert add_fb["memory_wins_sparse_count"] == 64
    assert add_fb["memory_wins_dense_count"] == 0
    assert add_fb["memory_strict_loss_count"] == 136
    assert add_fb["memory_tie_count"] == 0
    sep = {r["rule"]: r["first_separation"] for r in add_fb["support_dense_vs_sparse_first_separation"]}
    for rule in (60, 90, 102):
        assert sep[rule]["k"] == 2 and sep[rule]["N"] == 12
        assert sep[rule]["dense_support"] == 4 and sep[rule]["sparse_support"] == 2
    assert sep[150]["dense_support"] == 5 and sep[150]["sparse_support"] == 3
    # First sparse memory win rows.
    first_wins = {
        (r["grammar"], r["rule"]): r for r in add_fb["first_sparse_memory_win_by_grammar_rule"]
    }
    assert first_wins[("periodic_01", 60)]["k"] == 4
    assert first_wins[("periodic_01", 60)]["N"] == 48
    assert first_wins[("periodic_01", 60)]["T"] == 16
    assert first_wins[("periodic_01", 60)]["additive_memory_bits"] == 93
    assert first_wins[("periodic_01", 60)]["expanded_full_memory_bits"] == 111
    assert first_wins[("periodic_01", 150)]["additive_memory_bits"] == 105
    assert first_wins[("single_seed", 150)]["additive_memory_bits"] == 188

    # Exact dense k=10 periodic row values.
    dense_k10 = {
        r["rule"]: r
        for r in additive["rows"]
        if r["k"] == 10 and r["grammar"] == "periodic_01" and r["horizon_kind"] == "dense_popcount"
    }
    assert dense_k10[60]["additive"]["support_size"] == 1024
    assert dense_k10[90]["additive"]["support_size"] == 1024
    assert dense_k10[102]["additive"]["support_size"] == 1024
    assert dense_k10[150]["additive"]["support_size"] == 1365
    assert dense_k10[60]["additive"]["memory_bits"] == 18598
    assert dense_k10[150]["additive"]["memory_bits"] == 24778
    assert dense_k10[60]["expanded_full"]["memory_bits"] == 6144
    # Sparse k=4 periodic row values.
    sparse_k4 = {
        r["rule"]: r
        for r in additive["rows"]
        if r["k"] == 4 and r["grammar"] == "periodic_01" and r["horizon_kind"] == "sparse_power_two"
    }
    assert [sparse_k4[r]["additive"]["support_size"] for r in (60, 90, 102, 150)] == [2, 2, 2, 3]
    assert [sparse_k4[r]["additive"]["time_ops"] for r in (60, 90, 102, 150)] == [18, 19, 18, 27]
    assert all(sparse_k4[r]["expanded_full"]["time_ops"] == 864 for r in (60, 90, 102, 150))

    assert nl_fb["cone_vs_expanded_cone_time_strict_loss_count"] == 72
    assert nl_fb["cone_vs_expanded_cone_time_tie_count"] == 0
    assert nl_fb["cone_vs_expanded_full_time_strict_loss_count"] == 0
    assert nl_fb["cone_vs_expanded_full_time_tie_count"] == 0
    assert nl_fb["cone_vs_expanded_full_memory_strict_loss_count"] == 64
    assert nl_fb["cone_vs_expanded_full_memory_tie_count"] == 6
    assert nl_fb["trivial_time_strict_loss_count"] == 0
    assert nl_fb["trivial_time_tie_count"] == 0
    assert nl_fb["trivial_memory_strict_loss_count"] == 44
    assert nl_fb["trivial_memory_tie_count"] == 2
    first_ec = {r["grammar"]: r for r in nl_fb["first_cone_vs_expanded_cone_time_loss_by_grammar"]}
    assert first_ec["periodic_01"]["k"] == 4 and first_ec["periodic_01"]["N"] == 16
    assert first_ec["periodic_01"]["T"] == 8 and first_ec["periodic_01"]["rule"] == 30
    assert first_ec["periodic_01"]["compressed_cone_slp"]["time_ops"] == 145
    assert first_ec["periodic_01"]["expanded_cone"]["time_ops"] == 112
    assert first_ec["lcg_uncompressed"]["k"] == 6
    assert first_ec["lcg_uncompressed"]["compressed_cone_slp"]["time_ops"] == 1473
    first_mem = {r["grammar"]: r for r in nl_fb["first_cone_vs_expanded_full_memory_loss_by_grammar"]}
    assert first_mem["periodic_01"]["compressed_cone_slp"]["memory_bits"] == 77
    assert first_mem["periodic_01"]["expanded_full"]["memory_bits"] == 62
    first_triv = {
        (r["grammar"], r["rule"]): r
        for r in nl_fb["first_trivial_strict_memory_win_by_grammar_rule"]
    }
    assert first_triv[("periodic_01", 128)]["k"] == 7
    assert first_triv[("periodic_01", 128)]["trivial_memory_bits"] == 209
    assert first_triv[("thue_morse", 128)]["k"] == 8
    assert first_triv[("thue_morse", 128)]["trivial_memory_bits"] == 416
    assert first_triv[("single_seed", 128)]["k"] == 8
    assert first_triv[("single_seed", 128)]["trivial_memory_bits"] == 504
    assert ("periodic_01", 51) in first_triv and first_triv[("periodic_01", 51)]["k"] == 4
    assert ("lcg_uncompressed", 128) not in first_triv

    poly = results["poly_classification"]
    assert {rule for entry in poly["proved_poly"] for rule in entry["rules"]} == {
        0, 51, 128, 170, 204, 240, 255
    }
    assert poly["conditional_additive_support"]["rules"] == [60, 90, 102, 150]
    assert poly["nonlinear_cone"]["rules"] == [30, 110]
    assert poly["finite_caps"]["large_closed_form_N_log2"] == 30

    selftests = results["checks"]["queue_evaluator_self_tests"]
    assert selftests["failure_count"] == 0
    assert selftests["cases_total"] == 15
    assert selftests["cases_passed"] == 15
    assert selftests["baseline_ok"] is True
    assert results["queue_validation"]["ok"] is True
    assert results["queue_validation"]["errors"] == []


def test_queue_protocol_content_and_claims_ledger():
    queue = json.loads(QUEUE_PATH.read_text())
    assert queue["schema_version"] == "round7-mission-queue-v1"
    assert queue["priorities"] == ["G1", "G2", "G3"]
    goals = {goal["id"]: goal for goal in queue["goals"]}
    assert list(goals) == ["G1", "G2", "G3"]
    assert goals["G1"]["priority"] == 1 and goals["G2"]["priority"] == 2 and goals["G3"]["priority"] == 3
    assert goals["G1"]["dependencies"] == []
    assert goals["G2"]["dependencies"] == []
    assert goals["G3"]["dependencies"] == ["G1", "G2"]
    assert goals["G1"]["status"] == "active"
    assert goals["G2"]["status"] == "active"
    assert goals["G3"]["status"] == "queued"
    for gid, goal in goals.items():
        assert goal["objective"].strip()
        assert goal["model_assumptions"] and goal["baselines"]
        assert goal["success_certificate"].strip()
        assert goal["next_experiment"].strip()
        assert goal["acceptance_criteria"]
        assert goal["stop_rules"]
        for rule in goal["stop_rules"]:
            assert rule["condition"].strip()
            assert rule["redirect"].strip()
        for criterion in goal["acceptance_criteria"]:
            assert criterion["kind"] in eq.CRITERION_KINDS
            assert criterion["id"] and criterion["description"]
    done_tasks = [
        (goal["id"], task["id"])
        for goal in queue["goals"]
        for task in goal["tasks"]
        if task["status"] == "done"
    ]
    assert done_tasks == [("G2", "G2-T5")]
    # Task-level dependencies are declared and acyclic.
    assert any(task["id"] == "G2-T3" and task["depends_on"] == ["G2-T2"] for task in goals["G2"]["tasks"])
    g3_tasks = {task["id"]: task for task in goals["G3"]["tasks"]}
    assert g3_tasks["G3-T1"]["depends_on"] == ["G1-T1", "G1-T2"]
    assert g3_tasks["G3-T2"]["depends_on"] == ["G2-T1", "G2-T2"]

    # Claim ledger format and referenced claim rows.
    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        assert reader.fieldnames == eq.CLAIM_COLUMNS
        rows = list(reader)
    assert [row["id"] for row in rows] == [f"G7-L10-C{i}" for i in range(1, 7)]
    assert all(row["status"] == "proved" for row in rows)
    assert all(row["claim"].strip() and row["evidence"].strip() for row in rows)
    assert all(row["owner"] == "lane10-goal-bench" and row["round"] == "7" for row in rows)

    notes = (LANE / "notes.md").read_text()
    for phrase in (
        "stop_after_rounds_without_progress",
        "poly(g, logN, logT)",
        "poly(g,logN,logT)",
        "599,718",
        "5,014",
        "Strongest objections",
    ):
        assert phrase in notes


def test_queue_evaluator_report_cli_and_mutations():
    report = eq.evaluate_queue_file(QUEUE_PATH, ROOT)
    assert report["ok"] is True
    assert report["errors"] == []
    assert report["queue_path"] == "mission_queue.json"
    assert report["summary"]["goals"] == 3
    assert report["summary"]["tasks"] == 11
    assert report["summary"]["queue_checks"] == 9
    crit = report["summary"]["criteria"]
    assert crit["total"] == 53
    assert crit["failed"] == 0
    assert crit["pending"] > 0
    assert report["summary"]["goal_statuses"] == {"active": 2, "queued": 1, "blocked": 0, "done": 0}
    by_id = {entry["id"]: entry for entry in report["criteria"]}
    for i in range(1, 10):
        assert by_id[f"Q-{i}"]["status"] == "passed"
    for suffix in ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10", "A11", "A12", "A13"):
        assert by_id[f"G2-T5-{suffix}"]["status"] == "passed"
    # Evidence produced by the merged Round-7 lanes has moved G1/G2 criteria
    # from planned/pending to passed; G3 remains planned future evidence.
    assert by_id["G1-AC1"]["status"] == "passed"
    assert by_id["G2-AC2"]["status"] == "passed"
    assert by_id["G3-AC1"]["status"] == "pending"

    # CLI returns 0 on the committed queue and non-zero on a malformed queue.
    assert eq.main(["--queue", str(QUEUE_PATH), "--root", str(ROOT)]) == 0
    mutated = json.loads(QUEUE_PATH.read_text())
    del mutated["goals"][0]["objective"]
    tmp = Path(__file__).resolve().parent / "_tmp_bad_queue.json"
    try:
        tmp.write_text(json.dumps(mutated))
        assert eq.main(["--queue", str(tmp), "--root", str(ROOT)]) == 1
    finally:
        tmp.unlink(missing_ok=True)

    # Direct mutation checks and pending semantics.
    base = json.loads(QUEUE_PATH.read_text())
    bad_cycle = copy.deepcopy(base)
    bad_cycle["goals"][0]["dependencies"] = ["G2"]
    bad_cycle["goals"][1]["dependencies"] = ["G1"]
    rep = eq.evaluate_queue(bad_cycle, ROOT)
    assert rep["ok"] is False and any("cycle" in e for e in rep["errors"])

    pending_only = copy.deepcopy(base)
    pending_only["current_round"] = 7
    rep_pending = eq.evaluate_queue(pending_only, ROOT)
    assert rep_pending["ok"] is True
    assert rep_pending["summary"]["criteria"]["pending"] > 0
    assert rep_pending["summary"]["criteria"]["failed"] == 0

    stalled = copy.deepcopy(base)
    stalled["goals"][0]["last_progress_round"] = 5
    stalled["goals"][0].pop("obstruction_record", None)
    rep_stalled = eq.evaluate_queue(stalled, ROOT)
    assert rep_stalled["ok"] is False
    assert any("obstruction_record" in e for e in rep_stalled["errors"])

    # Self-tests recorded in results agree with a fresh execution.
    fresh = bench.queue_evaluator_self_tests()
    assert fresh["failure_count"] == 0
    assert fresh["cases_total"] == 15
    assert fresh["cases_passed"] == 15
    committed = json.loads((LANE / "data" / "results.json").read_text())["checks"]["queue_evaluator_self_tests"]
    assert fresh["failure_count"] == committed["failure_count"]
    assert fresh["cases_total"] == committed["cases_total"]
    assert [c["name"] for c in fresh["cases"]] == [c["name"] for c in committed["cases"]]
