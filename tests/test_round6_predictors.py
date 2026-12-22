"""Tests for Round 6 lane 3: compact predictors and query/communication bounds.

All checks are exact integer/table computations.  The tests directly recompute
the bounded exhaustive unary check (n<=4, 34,132 machine-context instances),
the critical-entry chain families, the INDEX communication family, the exact
n=2/n=3 minimax query complexities, and the small boundary counterexamples.
The committed ``results.json`` is checked for structure and agreement.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.context4_partial.semantics import (
    DC,
    MealyMachine,
    PartialObservationContext,
)
from experiments.r5b_predictors.core import cost_summary
from experiments.round6_predictors import (
    bounds,
    core,
    fixtures,
    run_all,
)

RESULTS_PATH = ROOT / "experiments" / "round6_predictors" / "results.json"


# ---------------------------------------------------------------------------
# Unary-context positive theorem
# ---------------------------------------------------------------------------


def test_unary_theorem_exhaustive_n1_to_n4():
    report = run_all.check_unary_theorem_exhaustive(max_n=4)
    assert [row["n"] for row in report] == [1, 2, 3, 4]
    assert [row["instances"] for row in report] == [4, 64, 1296, 32768]
    for row in report:
        assert row["c_arb_mismatches"] == 0
        assert row["c_quot_mismatches"] == 0
        assert row["trajectory_states_le_n"] is True
        assert row["max_summary_bits"] == 2 * core.ceil_log2(row["n"] + 1)


def test_unary_summary_explicit_examples():
    # constant stream: p=0, q=1 -> 1 state.
    r0 = core.build_unary_region(1, (0,), (0,), 0, output_alphabet=(0,))
    e0 = core.build_unary_context({0: 0})
    s0 = core.unary_summary(r0, e0)
    assert (s0["p_obs"], s0["q_obs"]) == (0, 1)
    assert s0["predicted_c_arb_states"] == 1
    assert cost_summary(r0, e0)["c_arb_states"] == 1

    # alternating stream: p=0, q=2 -> 2 states.
    r1 = core.build_unary_region(2, (1, 0), (0, 1), 0)
    e1 = core.build_unary_context({0: 0, 1: 1})
    s1 = core.unary_summary(r1, e1)
    assert (s1["p_obs"], s1["q_obs"]) == (0, 2)
    assert s1["predicted_c_arb_states"] == 2
    assert cost_summary(r1, e1)["c_arb_states"] == 2

    # preperiod 2, period 2: p+q=4 states.
    r2 = core.build_unary_region(
        4, (1, 2, 3, 2), (0, 1, 2, 3), 0, output_alphabet=(0, 1, 2, 3)
    )
    e2 = core.build_unary_context({0: "x", 1: "y", 2: "a", 3: "b"})
    s2 = core.unary_summary(r2, e2)
    assert (s2["p_obs"], s2["q_obs"]) == (2, 2)
    assert s2["predicted_c_arb_states"] == 4
    assert s2["summary_bits"] == 2 * core.ceil_log2(5)
    assert cost_summary(r2, e2)["c_arb_states"] == 4

    # unary chain of length 4: p=3, q=1 -> 4 states.
    r3 = bounds.unary_chain_machine(4)
    e3 = bounds.unary_context()
    s3 = core.unary_summary(r3, e3)
    assert (s3["p_obs"], s3["q_obs"]) == (3, 1)
    assert s3["predicted_c_arb_states"] == 4
    assert s3["trajectory_queries"] <= 2 * 4
    assert cost_summary(r3, e3)["c_arb_states"] == 4

    examples = fixtures.unary_positive_examples()
    assert all(row["matches"] for row in examples)
    assert {row["name"]: (row["p_obs"], row["q_obs"]) for row in examples} == {
        "constant_zero": (0, 1),
        "period2_alternating": (0, 2),
        "preperiod2_period2": (2, 2),
        "unary_chain4": (3, 1),
    }


def test_unary_dc_and_hidden_input_boundaries():
    dc_result = fixtures.unary_dc_counterexample()
    assert dc_result["has_dc"] is True
    assert (dc_result["literal_p"], dc_result["literal_q"]) == (1, 1)
    assert dc_result["literal_p_plus_q"] == 2
    assert dc_result["exact_c_arb_states"] == 1
    assert dc_result["exact_c_arb_bits"] == 0
    assert dc_result["exact_c_quot_states"] == 2
    assert dc_result["exact_c_quot_bits"] == 1

    pair = fixtures.unary_hidden_input_cquot_pair()
    assert pair["same"]["exact_c_arb_states"] == 1
    assert pair["distinct"]["exact_c_arb_states"] == 1
    assert pair["same"]["p_obs"] == pair["distinct"]["p_obs"] == 0
    assert pair["same"]["q_obs"] == pair["distinct"]["q_obs"] == 1
    assert pair["same"]["predicted_c_quot_states"] is None
    assert pair["distinct"]["predicted_c_quot_states"] is None
    assert pair["same"]["exact_c_quot_states"] == 1
    assert pair["distinct"]["exact_c_quot_states"] == 2


def test_unary_summary_rejects_dc_and_multiple_active_inputs():
    # A DC map needs a legal observed label; use a 2-output region for that check.
    region2 = core.build_unary_region(1, (0,), (0,), 0, output_alphabet=(0, 1))
    ctx_dc = PartialObservationContext(
        "E_dc_test", allowed_inputs=("a",), observation_map={0: DC, 1: "A"}
    )
    try:
        core.unary_summary(region2, ctx_dc)
        raise AssertionError("expected ValueError for DC observation")
    except ValueError:
        pass

    region_two_inputs = MealyMachine(
        name="R_two_inputs",
        states=(0,),
        inputs=("a", "b"),
        outputs=(0,),
        transition={(0, "a"): 0, (0, "b"): 0},
        output={(0, "a"): 0, (0, "b"): 0},
        initial=(0,),
    )
    ctx_two = PartialObservationContext(
        "E_two_test", allowed_inputs=("a", "b"), observation_map={0: 0}
    )
    try:
        core.unary_summary(region_two_inputs, ctx_two)
        raise AssertionError("expected ValueError for two active inputs")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# Deterministic query lower bounds
# ---------------------------------------------------------------------------


def test_chain_family_critical_entries_full_and_unary():
    full_ctx = bounds.full_observation_context()
    unary_ctx = bounds.unary_context()
    for n in range(2, 7):
        base = cost_summary(bounds.chain_machine(n), full_ctx)
        assert base["c_arb_states"] == n
        assert base["c_quot_states"] == n
        entries = bounds.chain_critical_entries(n)
        assert len(entries) == n
        seen_entries = set()
        for entry_kind, index in entries:
            assert (entry_kind, index) not in seen_entries
            seen_entries.add((entry_kind, index))
            variant = bounds.chain_single_entry_variant(n, entry_kind, index)
            vc = cost_summary(variant, full_ctx)
            assert vc["c_arb_states"] == 1
            assert vc["c_quot_states"] == 1
            assert vc["c_arb_bits"] == 0

        ubase = cost_summary(bounds.unary_chain_machine(n), unary_ctx)
        assert ubase["c_arb_states"] == n
        assert ubase["c_quot_states"] == n
        uentries = bounds.unary_chain_critical_entries(n)
        assert len(uentries) == n
        for entry_kind, index in uentries:
            variant = bounds.unary_chain_single_entry_variant(n, entry_kind, index)
            vc = cost_summary(variant, unary_ctx)
            assert vc["c_arb_states"] == 1
            assert vc["c_quot_states"] == 1

    # Every committed chain evidence row certifies all variants differ.
    evidence_full = bounds.chain_query_evidence(5)
    assert evidence_full["critical_entries"] == 5
    assert evidence_full["all_variants_change_cost"] is True
    evidence_unary = bounds.unary_chain_query_evidence(5)
    assert evidence_unary["critical_entries"] == 5
    assert evidence_unary["all_variants_change_cost"] is True


def test_exact_minimax_small_query_complexities():
    assert bounds.exact_minimax_full_n2() == 6
    assert bounds.exact_minimax_unary(2) == 3
    assert bounds.exact_minimax_unary(3) == 6


# ---------------------------------------------------------------------------
# One-way communication INDEX family
# ---------------------------------------------------------------------------


def test_index_family_one_way_lower_bound_instances():
    ctx = bounds.full_observation_context()
    for k in range(1, 5):
        evidence = bounds.index_family_evidence(k)
        assert evidence["instances"] == (1 << k) * k
        assert evidence["mismatches"] == 0
        assert evidence["distinct_rows"] == (1 << k)
        assert evidence["all_rows_distinct"] is True
        assert evidence["one_way_message_lower_bound_bits"] == k
        assert evidence["n_states"] == k + 1
        # Direct spot check of both target values.
        for x_bits, i in [((0,) * k, 1), ((1,) * k, k)]:
            cost = cost_summary(bounds.index_machine(k, x_bits, i), ctx)
            expected = 2 if x_bits[i - 1] else 1
            assert cost["c_arb_states"] == expected
            assert cost["c_quot_states"] == expected


def test_index_communication_rows_are_distinct_truth_tables():
    for k in range(1, 4):
        rows = []
        for x_code in range(1 << k):
            x_bits = tuple((x_code >> j) & 1 for j in range(k))
            rows.append(x_bits)
        assert len(set(rows)) == 2 ** k
        # Distinct rows imply distinct one-way messages for all 2^k Alice inputs.
        assert k == (len(set(rows)) - 1).bit_length()


# ---------------------------------------------------------------------------
# Boundary counterexample to naive linear-rank extrapolation
# ---------------------------------------------------------------------------


def test_affine_nonzero_initial_rank_formulas_fail():
    ev = fixtures.affine_nonzero_initial_linear_evidence()
    assert ev["reachable_states"] == [0, 1, 2, 4]
    assert ev["exact_c_arb_states"] == 4
    assert ev["exact_c_arb_bits"] == 2
    assert ev["exact_c_quot_states"] == 4
    assert ev["round5b_zero_initial_W_dimension"] == 0
    assert ev["round5b_zero_initial_predicted_c_arb_states"] == 1
    assert ev["difference_span_dimension"] == 3
    assert ev["observability_rank_on_difference_span"] == 3
    assert ev["difference_span_predicted_c_arb_states"] == 8
    assert ev["difference_span_predicted_c_arb_bits"] == 3
    assert ev["naive_formulas_fail"] is True


# ---------------------------------------------------------------------------
# Committed results consistency
# ---------------------------------------------------------------------------


def test_results_json_structure_and_recomputed_agreement():
    assert RESULTS_PATH.exists()
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    assert data["lane"] == "round6-l3-compact-predictors"
    for key in (
        "model",
        "definitions_of_cheap",
        "unary_theorem",
        "query_lower_bound",
        "one_way_communication",
        "boundaries",
    ):
        assert key in data

    unary_rows = data["unary_theorem"]["exhaustive"]
    assert [row["n"] for row in unary_rows] == [1, 2, 3, 4]
    assert [row["instances"] for row in unary_rows] == [4, 64, 1296, 32768]
    assert all(row["c_arb_mismatches"] == 0 for row in unary_rows)
    assert all(row["c_quot_mismatches"] == 0 for row in unary_rows)

    full_chain = data["query_lower_bound"]["full_observation_chain"]
    unary_chain = data["query_lower_bound"]["unary_chain"]
    assert len(full_chain) == len(unary_chain) == 6
    assert all(row["all_variants_change_cost"] for row in full_chain)
    assert all(row["all_variants_change_cost"] for row in unary_chain)
    assert data["query_lower_bound"]["exact_minimax"] == {
        "full_binary_n2_exact_queries": 6,
        "unary_binary_n2_exact_queries": 3,
        "unary_binary_n3_exact_queries": 6,
    }

    assert data["boundaries"]["unary_dc"]["exact_c_arb_states"] == 1
    assert data["boundaries"]["unary_dc"]["exact_c_quot_states"] == 2
    assert (
        data["boundaries"]["affine_nonzero_initial_linear"]["exact_c_arb_states"]
        == 4
    )
    assert data["boundaries"]["affine_nonzero_initial_linear"]["naive_formulas_fail"] is True
