"""Tests for Round 5B lane 1: compact predictors of contextual cost.

All checks are exact integer/rational computations.  The large exhaustive
n=3 scan results are committed in experiments/r5b_predictors/results.json and
independently spot-verified here by reconstructing stored minimal pairs; the
small exhaustive domains, linear theorem, fixtures, and finite-prefix theorem
are recomputed directly in the tests.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.context4_partial.semantics import DC, MealyMachine, PartialObservationContext
from experiments.r5b_predictors import (
    core,
    fixtures,
    fixtures_results,
    linear,
    scan,
    summaries,
)

RESULTS_PATH = ROOT / "experiments" / "r5b_predictors" / "results.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def region_from_serialized(obj: dict) -> MealyMachine:
    states = tuple(obj["states"])
    inputs = tuple(obj["inputs"])
    outputs = tuple(obj["outputs"])
    initial = tuple(obj["initial"])
    trans = {}
    out = {}
    for entry in obj["transition"]:
        (s, a), t = entry
        trans[(s, a)] = t
    for entry in obj["output"]:
        (s, a), b = entry
        out[(s, a)] = b
    return MealyMachine(
        name="serialized",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=initial,
    )


def context_from_serialized(obj: dict) -> PartialObservationContext:
    obs = {}
    for raw, label in obj["observation_map"]:
        obs[raw] = DC if label == "DC" else label
    return PartialObservationContext(
        name=obj["name"],
        allowed_inputs=tuple(obj["allowed_inputs"]),
        observation_map=obs,
    )


def verify_pair(pair: dict, group: str) -> tuple[dict, dict]:
    """Recompute costs/features for a stored pair and assert its claims."""
    assert pair is not None
    ctx = context_from_serialized(pair["context"])
    ra = region_from_serialized(pair["machine_a"])
    rb = region_from_serialized(pair["machine_b"])
    ca = core.cost_summary(ra, ctx)
    cb = core.cost_summary(rb, ctx)
    assert ca == {k: v for k, v in pair["cost_a"].items()}
    assert cb == {k: v for k, v in pair["cost_b"].items()}
    fa = summaries.compute_summaries(ra, ctx)
    fb = summaries.compute_summaries(rb, ctx)
    va = summaries.feature_vector(fa, group)
    vb = summaries.feature_vector(fb, group)
    assert va == vb
    assert pair["feature_equal_verified"] is True
    return ca, cb


@pytest.fixture(scope="module")
def fixture_results():
    return fixtures_results.build_fixture_results()


@pytest.fixture(scope="module")
def results_json():
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def small_scan():
    return scan.scan_domain([1, 2], fixtures.binary_context_panel())


# ---------------------------------------------------------------------------
# 1. Distributional / causal-state counterexample
# ---------------------------------------------------------------------------


def test_distributional_and_causal_state_summaries_fail(fixture_results):
    rec = fixture_results["distributional_pair"]
    assert rec["cost_a"]["c_arb_bits"] == 0
    assert rec["cost_b"]["c_arb_bits"] == 1
    assert rec["cost_a"]["c_quot_bits"] == 0
    assert rec["cost_b"]["c_quot_bits"] == 1
    for length in ("1", "2", "3", "4"):
        d = rec["iid_uniform_output_distributions"][length]
        assert d["equal"] is True
        assert d["total_variation"] == "0"
        assert d["uniform_a"] and d["uniform_b"]
        assert d["support_size_a"] == d["support_size_b"] == 2 ** int(length)
    assert rec["feature_equal_by_group"]["causal_state"] is True
    assert rec["feature_equal_by_group"]["per_time_alphabet"] is True
    scalar_equal = (
        "out_image_size",
        "init_out_histogram",
        "out_entropy_init_bits",
        "out_rank_init_gf2",
        "out_rank_init_q",
        "marginal_histogram_profile_H3",
        "marginal_entropy_profile_H3",
        "alpha_profile_H3",
        "hankel_rank_gf2_L2",
        "hankel_rank_q_L2",
        "predictive_state_classes_H2",
        "causal_state_count_H2L2",
        "causal_state_distribution_H2L2",
        "statistical_complexity_bits_H2L2",
        "output_history_entropy_H2",
    )
    for key in scalar_equal:
        assert rec["feature_equal_by_key"][key] is True, key
    # The two machines really are the declared fixtures.
    ctx = fixtures.binary_context_panel()[0]
    r1, r2 = fixtures.r_not_a(), fixtures.r_parity_accumulate()
    assert core.cost_summary(r1, ctx)["c_arb_bits"] == 0
    assert core.cost_summary(r2, ctx)["c_arb_bits"] == 1
    f1 = summaries.compute_summaries(r1, ctx)
    f2 = summaries.compute_summaries(r2, ctx)
    assert summaries.feature_vector(f1, "causal_state") == summaries.feature_vector(
        f2, "causal_state"
    )
    assert f1["causal_state_count_H2L2"] == f2["causal_state_count_H2L2"] == 1
    assert f1["statistical_complexity_bits_H2L2"] == 0.0
    assert f2["statistical_complexity_bits_H2L2"] == 0.0


# ---------------------------------------------------------------------------
# 2. Quotient-relative and all-cheap counterexample for C_quot
# ---------------------------------------------------------------------------


def test_quotient_relative_witness_and_all_cheap_equality(fixture_results):
    rec = fixture_results["quotient_relative_pair"]
    assert rec["restricted_response_equal_all_checked"] is True
    assert all(rec["restricted_response_equal_lengths_0_to_12"])
    assert rec["all_cheap_feature_equal"] is True
    assert rec["cost_a"]["c_arb_bits"] == rec["cost_b"]["c_arb_bits"] == 1
    assert rec["cost_a"]["c_quot_states"] == 2
    assert rec["cost_b"]["c_quot_states"] == 4
    assert rec["cost_a"]["c_quot_bits"] == 1
    assert rec["cost_b"]["c_quot_bits"] == 2
    ctx = fixtures.coarse_parity_context()
    r2, r4 = fixtures.r_parity2(), fixtures.r_parity4()
    f2 = summaries.compute_summaries(r2, ctx)
    f4 = summaries.compute_summaries(r4, ctx)
    assert summaries.feature_vector(f2, "all_cheap") == summaries.feature_vector(
        f4, "all_cheap"
    )
    # Also a small binary example: 1-state vs 2-state under E_fixed0 with
    # identical all_cheap vector and C_arb=0 both, C_quot 0 vs 1 bit.
    ctx_f0 = fixtures.binary_context_panel()[1]
    r_one = MealyMachine(
        name="R_one_const0",
        states=(0,), inputs=(0, 1), outputs=(0, 1),
        transition={(0, 0): 0, (0, 1): 0},
        output={(0, 0): 0, (0, 1): 0}, initial=(0,),
    )
    r_two = MealyMachine(
        name="R_two_hidden_input",
        states=(0, 1), inputs=(0, 1), outputs=(0, 1),
        transition={(0, 0): 1, (0, 1): 0, (1, 0): 0, (1, 1): 0},
        output={(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 1}, initial=(0,),
    )
    assert core.cost_summary(r_one, ctx_f0)["c_arb_bits"] == 0
    assert core.cost_summary(r_two, ctx_f0)["c_arb_bits"] == 0
    assert core.cost_summary(r_one, ctx_f0)["c_quot_bits"] == 0
    assert core.cost_summary(r_two, ctx_f0)["c_quot_bits"] == 1
    assert summaries.feature_vector(
        summaries.compute_summaries(r_one, ctx_f0), "all_cheap"
    ) == summaries.feature_vector(
        summaries.compute_summaries(r_two, ctx_f0), "all_cheap"
    )


# ---------------------------------------------------------------------------
# 3. Free-DC S3 witness
# ---------------------------------------------------------------------------


def test_free_dc_s3_closed_cover_vs_partition_and_quotient(fixture_results):
    rec = fixture_results["s3_free_dc"]
    assert rec["cost_summary"]["c_arb_states"] == 2
    assert rec["cost_summary"]["c_arb_bits"] == 1
    assert rec["cost_summary"]["c_arb_method"] == "closed_cover"
    assert rec["cost_summary"]["c_quot_states"] == 3
    assert rec["cost_summary"]["c_quot_bits"] == 2
    assert rec["min_closed_cover_states"] == 2
    assert rec["min_partition_quotient_states"] == 3
    assert rec["min_full_region_quotient_states"] == 3
    assert rec["strict_cover_beats_partition"] is True
    assert rec["strict_cover_beats_quotient"] is True


# ---------------------------------------------------------------------------
# 4. Delay family no-go and deterministic size split
# ---------------------------------------------------------------------------


def test_delay_family_no_go_and_heldout_failure(fixture_results):
    rec = fixture_results["delay_family"]
    pair = rec["counterexample_pair_6_9"]
    assert pair["all_cheap_equal_6_9"] is True
    assert pair["all_cheap_equal_6_7_8_9"] is True
    assert pair["cost_a"]["c_arb_states"] == 6
    assert pair["cost_b"]["c_arb_states"] == 9
    assert pair["cost_a"]["c_arb_bits"] == 3
    assert pair["cost_b"]["c_arb_bits"] == 4
    assert pair["cost_a"]["c_quot_bits"] == 3
    assert pair["cost_b"]["c_quot_bits"] == 4
    for row in rec["rows"]:
        k = row["k"]
        assert row["c_arb_states"] == k
        assert row["c_quot_states"] == k
        assert row["c_arb_bits"] == (0 if k == 1 else (k - 1).bit_length())
    lookup = rec["delay_heldout_lookup"]
    assert lookup["heldout_ks"] == [9, 12]
    for row in lookup["heldout_rows"]:
        assert row["key_seen_in_train"] is True
        assert row["predicted_c_arb_bits"] == 3
        assert row["true_c_arb_bits"] == 4
    # Directly check delay 5 differs from delay 6 in finite-prefix features,
    # while delays 6..9 tie all_cheap; and delays >=4 tie observed words <=3.
    ctx = fixtures.binary_context_panel()[0]
    f5 = summaries.compute_summaries(fixtures.delay_region(5), ctx)
    f6 = summaries.compute_summaries(fixtures.delay_region(6), ctx)
    assert summaries.feature_vector(f5, "all_cheap") != summaries.feature_vector(f6, "all_cheap")
    # Truncated observed response equality for any fixed H: D_k with k>=H+1
    # produce all-zero output words of length <=H.
    for H in (1, 2, 3, 4):
        wm = summaries.build_word_maps(fixtures.delay_region(H + 1), ctx, max_length=H)
        for word, trace in wm["traces"].items():
            if len(word) > 0:
                assert all(v == 0 for v in trace)


# ---------------------------------------------------------------------------
# 5. Linear observability-rank theorem and feedthrough counterexample
# ---------------------------------------------------------------------------


def test_linear_feedthrough_and_observability_rank_theorem(fixture_results):
    rec = fixture_results["linear_feedthrough"]
    assert rec["cost_summary"]["c_arb_states"] == 1
    assert rec["cost_summary"]["c_arb_bits"] == 0
    assert rec["observability_prediction"]["predicted_c_arb_states"] == 1
    assert rec["observability_prediction"]["predicted_c_arb_bits"] == 0
    assert rec["features"]["hankel_rank_gf2_L2"] == 2
    assert rec["features"]["hankel_rank_q_L2"] == 2

    # Full exhaustive check over all 4,688 linear regions (n<=2, m=1, p<=2)
    # and 52,032 context instances.
    theorem = linear.check_linear_theorem_domain(max_n=2, include_p2=True)
    assert theorem["mismatches"] == 0
    assert theorem["systems"] == 4688
    assert theorem["context_instances"] == 52032
    assert theorem["mismatch_examples"] == []
    assert fixture_results["linear_theorem_check"]["mismatches"] == 0


# ---------------------------------------------------------------------------
# 6. CA static cut spectrum collision
# ---------------------------------------------------------------------------


def test_ca_cut_spectrum_collision(fixture_results):
    rec = fixture_results["ca_cut_spectrum_90_150"]
    assert rec["static_cut_spectra_equal"] is True
    assert rec["zero_boundary_costs_differ"] is True
    assert rec["rule_90"]["zero_boundary_final_full_persistent_bits"] == 2
    assert rec["rule_150"]["zero_boundary_final_full_persistent_bits"] == 1
    assert rec["rule_90"]["zero_boundary_class_counts"] == [4, 4]
    assert rec["rule_150"]["zero_boundary_class_counts"] == [2, 2]
    assert len(rec["rule_90"]["static_cut_rational_ranks"]) == 7


# ---------------------------------------------------------------------------
# 7. Cost solver cross-check and small exhaustive invariants
# ---------------------------------------------------------------------------


def test_cost_solver_crosscheck_and_small_exhaustive_invariants(small_scan, fixture_results):
    cross = fixture_results["cost_solver_crosscheck"]
    assert cross["checked"] == 1536
    assert cross["mismatches"] == 0

    panel = fixtures.binary_context_panel()
    checked = 0
    for region in core.enumerate_binary_mealy_machines(2):
        for ctx in panel:
            cs = core.cost_summary(region, ctx)
            assert cs["c_arb_states"] >= 1
            assert cs["c_arb_states"] <= cs["c_quot_states"]
            assert cs["c_arb_bits"] == (cs["c_arb_states"] - 1).bit_length()
            assert cs["c_quot_bits"] == (cs["c_quot_states"] - 1).bit_length()
            checked += 1
    assert checked == 1536

    assert small_scan["total_machines"] == 260
    assert small_scan["total_instances"] == 1560
    info = small_scan["groups"]["all_cheap"]
    assert info["distinct_feature_values"] == 106
    quo = info["targets"]["c_quot_bits"]
    assert quo["all_keys_with_conflict"] == 6
    assert quo["heldout_conflicting_pairs"] > 0
    assert quo["heldout_lookup_accuracy"] < 1.0
    mp = quo["minimal_counterexample"]
    ca, cb = verify_pair(mp, "all_cheap")
    assert ca["c_arb_bits"] == cb["c_arb_bits"] == 0
    assert ca["c_quot_bits"] == 0 and cb["c_quot_bits"] == 1
    assert len(mp["machine_a"]["states"]) == 1
    assert len(mp["machine_b"]["states"]) == 2
    assert mp["context"]["name"] == "E_fixed0"


# ---------------------------------------------------------------------------
# 8. Finite-prefix stabilization theorem: exhaustive n=3 full observation
# ---------------------------------------------------------------------------


def test_finite_prefix_stabilization_theorem_exhaustive_n3_full():
    ctx = fixtures.binary_context_panel()[0]  # E_full
    active = core.active_inputs_of(ctx)
    checked = 0
    max_stable_depth = 0
    for region in core.enumerate_binary_mealy_machines(3):
        reachable = core.reachable_states_under_active(region, ctx)
        counts = []
        for h in range(1, 5):
            cls = core.refine_partition(
                reachable,
                active,
                lambda s, a: ctx.observation_map[region.output[(s, a)]],
                lambda s, a: region.transition[(s, a)],
                max_rounds=h,
            )
            counts.append(core.count_classes(cls))
        cost = core.cost_summary(region, ctx)
        # Partition refinement stabilizes by depth <= number_of_states - 1.
        assert counts[-1] == cost["c_arb_states"]
        assert counts[-1] == cost["c_quot_states"]
        assert counts[0] <= counts[1] <= counts[2] <= counts[3]
        # If a finite depth h has the same class count as h+1, it is stable
        # and exact.
        stable_depths = [
            h for h in range(1, 4) if counts[h - 1] == counts[h]
        ]
        if stable_depths:
            h = stable_depths[0]
            assert counts[h - 1] == cost["c_arb_states"]
            max_stable_depth = max(max_stable_depth, h)
        else:
            # For <=3 states, depth 2 must already be stable (n-1 upper bound).
            assert counts[1] == counts[2] == cost["c_arb_states"]
            max_stable_depth = max(max_stable_depth, 2)
        checked += 1
    assert checked == 46656
    assert max_stable_depth <= 2


# ---------------------------------------------------------------------------
# 9. Results.json held-out statistics and stored minimal pairs
# ---------------------------------------------------------------------------


def test_results_json_heldout_statistics_and_minimal_pairs(results_json):
    domains = results_json["scans"]["domains"]
    assert set(domains) == {
        "n1_n2_all_contexts",
        "n1_n2_n3_full",
        "n1_n2_and_n3_partial_sample_stride17",
    }
    assert domains["n1_n2_all_contexts"]["total_instances"] == 1560
    assert domains["n1_n2_n3_full"]["total_machines"] == 46916
    assert domains["n1_n2_n3_full"]["total_instances"] == 46916
    partial = domains["n1_n2_and_n3_partial_sample_stride17"]
    assert partial["total_machines"] == 3005
    assert partial["total_instances"] == 6010

    full_groups = domains["n1_n2_n3_full"]["groups"]
    # Compact non-prefix groups have held-out collisions on exhaustive 3-state
    # full observation, with exact lookup accuracy < 1.
    for group in (
        "output_image_entropy_rank",
        "per_time_alphabet",
        "hankel_cut",
        "causal_state",
        "all_cheap_no_prefix",
        "all_cheap_no_prefix_plus_syntax",
    ):
        for target in ("c_arb_bits", "c_quot_bits"):
            stats = full_groups[group]["targets"][target]
            assert stats["heldout_lookup_accuracy"] < 1.0, (group, target)
            assert stats["heldout_conflicting_pairs"] > 0, (group, target)
    # Depth-5 finite-prefix partition stabilizes for all 3-state machines, so
    # finite_prefix and all_cheap (which contains it) are exact on this bounded
    # domain.  This is the positive bounded-n result, not a universal predictor.
    for group in ("finite_prefix", "all_cheap"):
        for target in ("c_arb_bits", "c_quot_bits"):
            stats = full_groups[group]["targets"][target]
            assert stats["all_keys_with_conflict"] == 0
            assert stats["heldout_lookup_accuracy"] == 1.0

    partial_groups = partial["groups"]
    for group in (
        "output_image_entropy_rank",
        "per_time_alphabet",
        "finite_prefix",
        "hankel_cut",
        "causal_state",
        "all_cheap",
        "all_cheap_plus_syntax",
        "all_cheap_no_prefix",
        "all_cheap_no_prefix_plus_syntax",
    ):
        stats = partial_groups[group]["targets"]["c_quot_bits"]
        assert stats["heldout_lookup_accuracy"] < 1.0, group
        assert stats["heldout_conflicting_pairs"] > 0, group

    # Selected minimal stored pairs: reconstruct and independently verify.
    selected = [
        ("n1_n2_n3_full", "output_image_entropy_rank", "c_arb_bits", "E_full", (2, 3), 1, 2),
        ("n1_n2_n3_full", "per_time_alphabet", "c_arb_bits", "E_full", (1, 2), 0, 1),
        ("n1_n2_n3_full", "hankel_cut", "c_arb_bits", "E_full", (1, 2), 0, 1),
        ("n1_n2_n3_full", "causal_state", "c_arb_bits", "E_full", (1, 2), 0, 1),
        ("n1_n2_n3_full", "all_cheap_no_prefix_plus_syntax", "c_arb_bits", "E_full", (3, 3), 2, 1),
        (
            "n1_n2_and_n3_partial_sample_stride17",
            "all_cheap",
            "c_quot_bits",
            "E_fixed0",
            (1, 2),
            0,
            1,
        ),
        (
            "n1_n2_and_n3_partial_sample_stride17",
            "all_cheap_plus_syntax",
            "c_quot_bits",
            "E_fixed0",
            (2, 2),
            0,
            1,
        ),
    ]
    for dname, group, target, ctx_name, ns, ta, tb in selected:
        pair = domains[dname]["groups"][group]["targets"][target]["minimal_counterexample"]
        assert pair is not None, (dname, group, target)
        assert pair["context"]["name"] == ctx_name
        assert (len(pair["machine_a"]["states"]), len(pair["machine_b"]["states"])) == ns
        assert (pair["target_a"], pair["target_b"]) == (ta, tb)
        ca, cb = verify_pair(pair, group)
        assert ca[target] == ta and cb[target] == tb
        if "heldout_counterexample" in domains[dname]["groups"][group]["targets"][target]:
            hp = domains[dname]["groups"][group]["targets"][target]["heldout_counterexample"]
            if hp is not None:
                assert hp["split_a"] == hp["split_b"] == "heldout"
                verify_pair(hp, group)

    # Independently verify every stored minimal and held-out pair in the
    # committed JSON (not just the selected rows above).
    verified_pairs = 0
    for dname, dom in domains.items():
        for group, gi in dom["groups"].items():
            for target, ti in gi["targets"].items():
                for field in ("minimal_counterexample", "heldout_counterexample"):
                    pair = ti.get(field)
                    if pair is None:
                        continue
                    ca, cb = verify_pair(pair, group)
                    assert ca[target] != cb[target], (dname, group, target, field)
                    verified_pairs += 1
    assert verified_pairs >= 100

    # Deterministic split rule sanity: bucket function of table only.
    panel = fixtures.binary_context_panel()
    seen_splits = set()
    for region in core.enumerate_binary_mealy_machines(2):
        key = core.machine_table_key(region)
        split = scan.split_for_table_key(key)
        assert split in ("train", "heldout")
        assert split == scan.split_for_table_key(key)
        seen_splits.add(split)
    assert seen_splits == {"train", "heldout"}
    # All contexts of a machine are in one split (checked by group stats
    # consistency: train + heldout == total).
    for dname, dom in domains.items():
        info = dom["groups"]["all_cheap"]
        assert info["train_instances"] + info["heldout_instances"] == info["total_instances"]


# ---------------------------------------------------------------------------
# 10. Feature definitions and declared horizons
# ---------------------------------------------------------------------------


def test_feature_groups_and_horizons_are_declared():
    for group in (
        "output_image_entropy_rank",
        "per_time_alphabet",
        "finite_prefix",
        "hankel_cut",
        "causal_state",
        "all_cheap_no_prefix",
        "all_cheap",
        "all_cheap_plus_syntax",
    ):
        assert group in summaries.FEATURE_GROUPS
    assert summaries.WORD_MAX_LENGTH == 4
    assert summaries.BEHAVIOR_HORIZON_MAX == 5
    assert summaries.ALPHA_HORIZON == 3
    assert summaries.NERODE_HORIZON == 5
    assert "nerode_classes_H1_to_H5" in summaries.FEATURE_GROUPS["finite_prefix"]
    assert "nerode_classes_H1_to_H5" not in summaries.FEATURE_GROUPS["all_cheap_no_prefix"]
    assert set(summaries.FEATURE_GROUPS["all_cheap_no_prefix"]) == set(
        summaries.FEATURE_GROUPS["output_image_entropy_rank"]
    ) | set(summaries.FEATURE_GROUPS["per_time_alphabet"]) | set(
        summaries.FEATURE_GROUPS["hankel_cut"]
    ) | set(summaries.FEATURE_GROUPS["causal_state"])
