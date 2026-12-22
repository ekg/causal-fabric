"""Tests for Round-8 lane X3: held-out exact frontier benchmark."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round8_bench import additive, checks, core
from experiments.round8_bench import examples as ex
from experiments.round8_bench import quotients, rule110

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_bench"

_RESULTS = None


def _results():
    global _RESULTS
    if _RESULTS is None:
        _RESULTS = json.loads((LANE / "data/results.json").read_text())
    return _RESULTS


def test_committed_results_manifest_and_sources_reproduce_hashes():
    results_path = LANE / "data/results.json"
    manifest = json.loads((LANE / "manifest.json").read_text())
    digest = hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert digest == manifest["results_sha256"]
    assert results_path.stat().st_size == manifest["results_bytes"]
    for name, meta in manifest["source_files"].items():
        p = LANE / name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == meta["sha256"], name
        assert p.stat().st_size == meta["bytes"], name
    assert manifest["timings_excluded_from_manifest"] is True
    assert (LANE / "data/timings.json").exists()
    results = _results()
    assert results["lane"] == "round8_bench"
    assert results["parameters"]["heldout_seed"] == ex.HELDOUT_SEED == 20250813
    assert results["parameters"]["calibration_seed_reference"] == 20250709
    # No floating point in the deterministic certificate data.
    def has_float(x):
        if isinstance(x, float):
            return True
        if isinstance(x, dict):
            return any(has_float(v) for v in x.values())
        if isinstance(x, list):
            return any(has_float(v) for v in x)
        return False

    assert not has_float(results)


def test_bounded_batteries_exact_counts_and_zero_failures():
    results = _results()
    checks_res = results["checks"]
    assert checks_res["total_failures"] == 0
    assert checks_res["total_checks"] == 93645
    expected = {
        "affine_classification": 331,
        "slp_shape_table": 31,
        "dyadic_battery": 23328,
        "terms_battery": 8960,
        "periodic_battery": 24000,
        "delta_battery": 22560,
        "open_boundary_battery": 3600,
        "additive_false_positive_probes": 202,
        "rule110_periodic_battery": 600,
        "rule110_window_and_seed_battery": 24,
        "rule110_block_codebooks": 8,
        "rule110_slp_battery": 24,
        "quotient_small_battery": 9216,
        "quotient_clock_and_linear": 274,
        "quotient_feedback_battery": 487,
    }
    for name, count in expected.items():
        battery = checks_res["batteries"][name]
        assert battery["failures"] == 0, name
        assert battery["checks"] == count, name
    # Affine classification and skew-grammar false positive are pinned.
    aff = checks_res["batteries"]["affine_classification"]
    assert aff["affine_rules"] == list(core.AFFINE_RULES)
    assert aff["affine_offset_rules"] == list(core.AFFINE_OFFSET_RULES)
    skew = checks_res["batteries"]["slp_shape_table"]["skew_power2_root_grammar"]
    assert skew["root_length_power_of_two"] is True
    assert skew["canonical_dyadic"] is False
    assert skew["naive_screen_accepts"] is True
    assert skew["dyadic_rejected_reason"] == "canonical_dyadic_grammar_required"


def test_additive_heldout_grids_and_exact_ratio_samples():
    results = _results()
    add = results["heldout"]["additive"]
    canonical = add["canonical_grid"]
    assert canonical["counts"] == {
        "cases": 1152,
        "dyadic_applicable": 1152,
        "terms_applicable": 1152,
    }
    assert canonical["mismatches"] == 0
    boundary = add["boundary_grid"]
    assert boundary["cases"] == 432
    assert boundary["mismatches"] == 0
    assert boundary["reject_counts"] == {
        "dyadic:canonical_dyadic_grammar_required": 288,
        "dyadic:unsupported_model": 144,
        "terms:unsupported_model": 144,
    }
    huge = results["heldout"]["huge_additive"]
    assert huge["delta"]["count"] == 480
    assert huge["delta"]["mismatches"] == 0
    assert huge["periodic"]["count"] == 192
    assert huge["periodic"]["mismatches"] == 0
    # Exact selected finite ratio samples.
    rows = {
        (r["rule"], r["kind"], r["T"], r["model"], r["target"]): r
        for r in results["ratios"]["additive_selected"]
    }
    r90 = rows[(90, "dyadic_lcg8", 5, "ring", 6)]
    assert r90["expanded_total_ops"] == 304
    assert r90["cone_total_ops"] == 265
    assert r90["dyadic_total_ops"] == 110
    assert r90["terms_total_ops"] == 7
    assert r90["ratio_dyadic_to_expanded"]["text"] == "55/152"
    assert r90["ratio_terms_to_expanded"]["text"] == "7/304"
    assert r90["ratio_dyadic_memory_to_expanded"]["text"] == "43/11"
    r150 = rows[(150, "dyadic_lcg8", 5, "ring", 2)]
    assert r150["ratio_dyadic_to_expanded"]["text"] == "109/344"
    r204 = rows[(204, "dyadic_periodic8", 6, "ring", 7)]
    assert r204["ratio_dyadic_to_expanded"]["text"] == "19/156"
    r90_inf = rows[(90, "dyadic_lcg8", 5, "infinite", 9)]
    assert r90_inf["ratio_dyadic_to_expanded"]["text"] == "145/864"
    # Exact huge-case sample (expansion impossible at H=64, 63-bit T).
    huge90 = next(
        r
        for r in huge["delta"]["cases"]
        if r["rule"] == 90
        and r["H"] == 64
        and r["model"] == "ring"
        and r["T_bits"] == 63
    )
    assert huge90["dyadic_node_evaluations"] == 129
    assert huge90["dyadic_matrix_multiplications"] == 254
    assert huge90["dyadic_total_ops"] == 1720
    assert huge90["dyadic_memory_bits"] == 6493
    assert huge90["delta_formula_total_ops"] == 5
    assert huge90["declared_expansion_rule_evals"] == (1 << 64) * ((1 << 63) - 1)


def test_additive_recompute_and_false_positive_probes():
    results = _results()
    # Recompute selected held-out canonical case from scratch.
    seed = ex.HELDOUT_SEED
    slp = core.slp_from_word(core.lcg_bits(8, seed + 97 * 90))
    exp = additive.expanded_baseline(slp, 90, 5, 6, model="ring")
    dy = additive.dyadic_candidate(slp, 90, 5, 6, model="ring")
    tm = additive.terms_candidate(slp, 90, 5, 6, model="ring")
    assert exp["output"] == dy["output"] == tm["output"] == 0
    assert exp["total_ops"] == 304
    assert dy["total_ops"] == 110
    assert tm["total_ops"] == 7
    # Huge 63-bit delta query recomputes against the independent carry DP.
    slp_big = core.dyadic_delta(64, 1177)
    T = (1 << 63) - 1
    big_dy = additive.dyadic_candidate(slp_big, 90, T, 1177, model="ring")
    big_df = additive.delta_formula_candidate(
        90, T, 1177, model="ring", N=(1 << 64), seed_pos=1177, slp=slp_big
    )
    assert big_dy["output"] == big_df["output"] == 0
    assert big_dy["node_evaluations"] == 129
    assert big_dy["matrix_multiplications"] == 254
    # False-positive probes.
    fp = results["false_positives"]["additive"]
    assert fp["homogeneous_filter"]["count"] == 8
    assert fp["homogeneous_filter"]["misclassified_rules"] == list(
        core.AFFINE_OFFSET_RULES
    )
    assert fp["offset_drop"]["mismatches"] == 168
    assert fp["offset_drop"]["witness"]["rule"] == 15
    assert fp["periodic_ignore_divisibility"]["mismatches"] == 72
    assert fp["terms_cap"]["cap_hit"] is True
    assert fp["rejections"] == {
        "delta_nondyadic_ring": "dyadic_ring_required",
        "dyadic_nonaffine": "non_affine_rule",
        "dyadic_noncanonical": "canonical_dyadic_grammar_required",
        "dyadic_open": "unsupported_model",
        "periodic_nonmultiple": "period_not_divisor",
        "terms_open": "unsupported_model",
    }
    sep = results["checks"]["batteries"]["open_boundary_battery"]
    assert sep["separation_counts"]["open_vs_infinite"] > 0
    assert sep["separation_counts"]["ring_vs_infinite"] > 0
    assert sep["naive_boundary_mismatches"] == {
        "open_equals_infinite": sep["separation_counts"]["open_vs_infinite"],
        "ring_equals_infinite": sep["separation_counts"]["ring_vs_infinite"],
    }
    assert sep["witnesses"]["open_vs_infinite"] is not None
    assert sep["witnesses"]["ring_vs_infinite"] is not None


def test_rule110_heldout_grid_batteries_and_false_positives():
    results = _results()
    grid = results["heldout"]["rule110"]
    assert grid["exact_window_mismatches"] == 0
    assert grid["truncated_trials"] == 15
    assert grid["truncated_mismatches"] == 6
    row32 = next(r for r in grid["rows"] if r["n"] == 32 and r["T"] == 4)
    assert row32["output"] == 0
    assert row32["expanded_rule_evals"] == 128
    assert row32["exact_window_rule_evals"] == 36
    assert row32["exact_window_total_ops"] == 442
    assert row32["expanded_total_ops"] == 1569
    assert row32["ratio_exact_window_to_expanded_ops"]["text"] == "442/1569"
    assert row32["truncated_match"] is False
    # Recompute that row from the held-out seed.
    row = core.lcg_bits(32, ex.HELDOUT_SEED + 401 * 3)
    exp = rule110.expanded_ring_row(row, 110, 4, 12)
    exact = rule110.gadget_window_candidate(row, 4, 12, 4, model="ring")
    trunc = rule110.gadget_window_candidate(row, 4, 12, 3, model="ring")
    assert exp["output"] == exact["output"] == 0
    assert exp["total_ops"] == 1569
    assert exact["total_ops"] == 442
    assert trunc["output"] != exp["output"]
    # Seed+periodic-background boundary failure.
    b = results["checks"]["batteries"]["rule110_window_and_seed_battery"][
        "seed_background"
    ]
    assert b["trials"] == 432
    assert b["background_only_mismatches"] == 78
    assert b["witness"]["expected"] != b["witness"]["background_only_got"]
    # Block-codebook bounded search and false-positive screens.
    blocks = results["checks"]["batteries"]["rule110_block_codebooks"]
    assert blocks["searches"]["2"]["subsets_checked"] == 11
    assert blocks["searches"]["2"]["closed_nontrivial_count"] == 1
    assert blocks["searches"]["2"]["closed_proper_nontrivial_count"] == 0
    assert blocks["searches"]["3"]["subsets_checked"] == 247
    assert blocks["searches"]["4"]["subsets_checked"] == 2500
    assert blocks["searches"]["4"]["closed_nontrivial_count"] == 0
    assert blocks["partial_screen_false_positives"]["L2"][
        "false_positives_under_full_closure"
    ] == 4
    assert blocks["partial_screen_false_positives"]["L3"][
        "false_positives_under_full_closure"
    ] == 74
    assert blocks["one_step_screen_false_positives"]["L2"][
        "false_positives_under_L_step_dynamics"
    ] == 0
    assert blocks["periodic_backgrounds"]["nonzero_periodic_count"] == 4
    assert all(
        row["period"] == 4 and row["time_period"] == 2
        for row in blocks["periodic_backgrounds"]["backgrounds"]
    )
    # SLP-row Rule-110 cone vs expansion.
    slp_rows = results["checks"]["batteries"]["rule110_slp_battery"]["rows"]
    assert len(slp_rows) == 12
    assert slp_rows[0]["expanded"]["total_ops"] == 120
    assert slp_rows[0]["cone"]["total_ops"] == 33
    assert slp_rows[0]["ratio_cone_to_expanded"]["text"] == "11/40"


def test_quotient_heldout_grid_feedback_and_false_positives():
    results = _results()
    grid = results["heldout"]["quotients"]
    assert grid["case_count"] == 32
    assert grid["mismatches"] == 0
    assert grid["replay_checks"] == 23120
    assert grid["time_invariant_bits_gt_layered_cases"] == 1
    assert grid["time_invariant_classes_gt_max_layered_cases"] == 4
    assert grid["time_invariant_memory_lt_retain_cases"] == 15
    assert grid["reversal_examples"][0]["case_id"] == 9
    assert grid["reversal_examples"][0]["rule"] == 55
    assert grid["reversal_examples"][0]["layered_bits"] == 2
    assert grid["reversal_examples"][0]["time_invariant_bits"] == 3
    q9 = next(r for r in grid["cases"] if r["case_id"] == 9)
    assert q9["retain_all_memory_bits"] == 59
    assert q9["time_invariant_memory_bits"] == 38
    assert q9["ratio_time_invariant_to_retain_memory"]["text"] == "38/59"
    # Recompute case 9 from its committed parameters.
    spec = quotients.default_spec(
        "recompute", q9["rule"], q9["w"], q9["obs_kind"],
        quotients.RESTRICTED_BOUNDARY,
    )
    layered = quotients.layered_quotient(spec, q9["h"])
    ti = quotients.time_invariant_quotient(spec, verification_horizon=1)
    assert layered["class_counts"] == q9["layered_class_counts"]
    assert layered["persistent_bits_free_clock"] == 2
    assert ti["class_count"] == 5
    assert ti["persistent_bits"] == 3
    assert ti["replay_mismatches"] == 0
    assert ti["distinguish_failures"] == 0
    assert ti["realization_memory_bits"] == 38
    # Feedback boundary: observed well-defined; raw hidden/signal ambiguity.
    fb = results["checks"]["batteries"]["quotient_feedback_battery"][
        "feedback_scan"
    ]
    assert fb["observed_cases"] == 120
    assert fb["observed_well_defined_failures"] == 0
    assert fb["raw_cases"] == 120
    assert fb["raw_well_defined_failures"] == 56
    assert fb["raw_refined_well_defined_failures"] == 0
    assert fb["raw_observed_replay_mismatch_cases"] == 12
    spec0 = quotients.default_spec("s", 0, 3, "parity")
    fa = quotients.feedback_analysis(spec0, 2, "raw")
    assert fa["well_defined_under_feedback"] is False
    assert fa["refined_well_defined"]["well_defined"] is True
    obs_fa = quotients.feedback_analysis(spec0, 2, "observed")
    assert obs_fa["well_defined_under_feedback"] is True
    # False-positive mechanisms.
    fp = results["false_positives"]["quotients"]
    assert fp["horizon_screen"]["cases_with_false_positive_pairs"] == 476
    assert fp["horizon_screen"]["total_false_positive_pairs"] == 1378
    assert fp["linear_rank_vs_exact"]["mismatch_cases"] == 16
    assert all(
        row["output_mismatches"] > 0 for row in fp["donotcare_merge"]
    )
    assert results["checks"]["batteries"]["quotient_clock_and_linear"][
        "clock_bit_convention_diff_h"
    ] == [1, 2, 4, 8]
    # Small exhaustive battery details.
    small = results["checks"]["batteries"]["quotient_small_battery"]
    assert small["rules_checked"] == 256
    # At w=2,h=1 over all 256 rules the free-clock bit bound and the
    # time-invariant bit bound coincide; the held-out w=3,h=1 case 9 above
    # supplies the strict bit gap witness.
    assert small["time_invariant_bit_gt_layered_bit_cases"] == 0


def test_model_boundary_rejections_are_machine_readable():
    slp_left = core.slp_left_fold(core.lcg_bits(8, 20250813))
    for fn, expected in [
        (lambda: additive.dyadic_candidate(slp_left, 90, 3, 2, "ring"),
         "canonical_dyadic_grammar_required"),
        (lambda: additive.dyadic_candidate(slp_left, 110, 3, 2, "ring"),
         "non_affine_rule"),
        (lambda: additive.dyadic_candidate(slp_left, 90, 3, 2, "open"),
         "unsupported_model"),
        (lambda: additive.periodic_candidate((1, 0), 90, 3, 1, 5),
         "period_not_divisor"),
        (lambda: additive.delta_formula_candidate(90, 3, 1, "ring", N=5),
         "dyadic_ring_required"),
    ]:
        try:
            fn()
            raise AssertionError("expected CandidateRejected")
        except core.CandidateRejected as exc:
            assert exc.reason == expected
