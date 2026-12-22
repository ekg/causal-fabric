"""Exact deterministic tests for Round 8 lane C2 (partial-observation/feedback models)."""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.context4_ca_partial import replacement as r4_ca
from experiments.round8_partial_models import analysis, core, solvers
from experiments.round8_partial_models.core import (
    DC,
    FeedbackEnv,
    LayeredReplacement,
    Region,
    StationaryReplacement,
    ceil_log2,
    compatible,
    is_dc,
)

LANE_DIR = ROOT / "experiments" / "round8_partial_models"
ROUND4_RESULTS = ROOT / "experiments" / "context4_ca_partial" / "data" / "results.json"


def _load_results() -> dict:
    return json.loads((LANE_DIR / "results.json").read_text())


def _load_manifest() -> dict:
    return json.loads((LANE_DIR / "manifest.json").read_text())


# ---------------------------------------------------------------------------
# Committed results / manifest
# ---------------------------------------------------------------------------


def test_committed_manifest_hashes_and_all_checks():
    results = _load_results()
    manifest = _load_manifest()
    assert results["lane"] == manifest["lane"] == "round8-c2-partial-observation-feedback-models"
    assert results["round"] == 8
    assert results["all_checks_pass"] is True
    assert all(results["checks"].values())
    assert manifest["all_checks_pass"] is True
    assert manifest["checks"] == results["checks"]
    digest = hashlib.sha256((LANE_DIR / "results.json").read_bytes()).hexdigest()
    assert digest == manifest["results_sha256"]
    for name, expected in manifest["sources"].items():
        actual = hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest()
        assert actual == expected, f"source hash mismatch for {name}"
    # No floating point values anywhere in committed results.
    def walk(value):
        if isinstance(value, dict):
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
        else:
            assert not isinstance(value, float), f"float found: {value!r}"
    walk(results)


# ---------------------------------------------------------------------------
# Core semantics / exact rollouts
# ---------------------------------------------------------------------------


def test_compatibility_and_validation_semantics():
    assert compatible(DC, 0)
    assert compatible(DC, DC)
    assert compatible(1, 1)
    assert not compatible(1, 0)
    assert not compatible(1, DC)
    region = core.build_open_ca_region(6, 2, "none", "parity")
    env = core.build_ring_env(6, 2, 4, 0, "all")
    core.validate_region(region)
    core.validate_env(env, region)
    assert set(core.env_allowed_input_report(env).values()) == {(0,), (1,), (2,), (3,)}
    # Missing entry / bad replacement rejected.
    bad = StationaryReplacement(
        name="bad",
        states=(0,),
        inputs=region.inputs,
        iface_outputs=region.iface_outputs,
        observations=region.observations,
        transition={},
        iface={},
        obs={},
        terminal={0: DC},
        initial_map={0: 0},
    )
    with pytest.raises(ValueError):
        core.validate_stationary_replacement(region, bad)


def test_rule6_round4_coupled_replacement_matches_round4_rollouts():
    region = core.build_open_ca_region(6, 2, "none", "parity")
    env = core.build_ring_env(6, 2, 4, 0, "all")
    repl = analysis._round4_rule6_layered_replacement(region, 2)
    check = core.check_coupled_validity(region, env, repl, horizon=2)
    assert check["valid"] and check["checks"] == 16 and check["mismatches"] == 0
    rows = core.replacement_rollout_table(region, env, repl, 2)
    assert len(rows) == 16 and all(r["compatible"] for r in rows)
    # Cross-check against the committed Round-4 coupled rollout table.
    r4 = json.loads(ROUND4_RESULTS.read_text())["witness"]["coupled_replacement"]
    r4_rows = {
        row["initial_global"]: row for row in r4["rollout_check"]["rollouts"]
    }
    assert len(r4_rows) == 16
    by_initial = {}
    for row in rows:
        s0 = int(row["s0"])
        q0 = int(row["q0"])
        g0 = s0 | (q0 << 2)
        by_initial[g0] = row
    for g0, r4row in r4_rows.items():
        ours = by_initial[g0]
        assert [int(x) for x in ours["spec_states"]] == r4row["region_block_states"]
        assert [int(x) for x in ours["spec_inputs"]] == r4row["region_inputs"]
        assert [int(x) for x in ours["repl_states"]] == r4row["replacement_states"]
        spec_obs = [int(x) for x in ours["spec_obs"]] + [int(ours["spec_terminal"])]
        repl_obs = [int(x) for x in ours["repl_obs"]] + [int(ours["repl_terminal"])]
        assert spec_obs == r4row["region_observations"]
        assert repl_obs == r4row["replacement_observations"]
    # Round-4 replacement cost in our accounting.
    cost = core.replacement_cost_report(region, env, repl, 2)
    assert cost["reachable_state_profile"] == [2, 2, 2]
    assert cost["persistent_bits"] == 1
    assert cost["used_entries_by_layer"] == [8, 5]
    assert cost["used_entry_count"] == 13
    assert cost["full_table_entries"] == 16


def test_coupled_validity_reports_minimal_mismatch_for_bad_replacement():
    region = core.build_open_ca_region(6, 2, "none", "parity")
    env = core.build_ring_env(6, 2, 4, 0, "all")
    # Constant-zero one-state replacement cannot separate terminal parity values.
    repl = LayeredReplacement(
        name="bad_degenerate",
        state_sets=((0,), (0,), (0,)),
        transition=(
            {(0, a): 0 for a in region.inputs},
            {(0, a): 0 for a in region.inputs},
        ),
        iface=(
            {(0, a): 0 for a in region.inputs},
            {(0, a): 0 for a in region.inputs},
        ),
        obs=(
            {(0, a): 0 for a in region.inputs},
            {(0, a): 0 for a in region.inputs},
        ),
        terminal={0: 0},
        initial_map={s: 0 for s in region.initial},
    )
    check = core.check_coupled_validity(region, env, repl, horizon=2)
    assert not check["valid"]
    assert check["first_mismatch"] is not None
    assert check["first_mismatch"]["layer"] == 2
    assert check["first_mismatch"]["spec_terminal"] != check["first_mismatch"]["repl_terminal"]


def test_partition_quotient_dp_cross_checked_by_independent_enumeration():
    region = core.build_open_ca_region(6, 2, "none", "parity")
    env = core.build_ring_env(6, 2, 4, 0, "all")
    paths = core.collate_spec_paths(region, env, 2)
    summary = core.summarize_paths(paths, 2)
    dp = solvers.minimum_partition_quotient_from_summary(
        summary, 2, require_iface=False, input_alphabet=region.inputs
    )
    # Independent brute force over all partition sequences (15^3 = 3375).
    states = summary["states_by_layer"]
    trans = summary["transitions_by_layer"]
    obs = summary["obs_by_layer"]
    term = summary["terminal_labels"]
    index = [{s: i for i, s in enumerate(layer)} for layer in states]
    partitions = [solvers.set_partitions(len(layer)) for layer in states]
    best = None
    for p0 in partitions[0]:
        for p1 in partitions[1]:
            for p2 in partitions[2]:
                seq = (p0, p1, p2)
                ok = True
                for t in range(3):
                    blocks = solvers._blocks_from_partition(seq[t])
                    if t < 2:
                        for block in blocks:
                            concrete = set()
                            for i in block:
                                x = states[t][i]
                                for (xx, a, yy) in trans[t]:
                                    if xx != x:
                                        continue
                                    lab = obs[t].get((xx, a), DC)
                                    if not is_dc(lab):
                                        concrete.add(lab)
                            if len(concrete) > 1:
                                ok = False
                                break
                        if not ok:
                            break
                        for (x, a, y) in trans[t]:
                            b = seq[t][index[t][x]]
                            tgt = seq[t + 1][index[t + 1][y]]
                            for (x2, a2, y2) in trans[t]:
                                if a2 == a and seq[t][index[t][x2]] == b:
                                    if seq[t + 1][index[t + 1][y2]] != tgt:
                                        ok = False
                                        break
                            if not ok:
                                break
                        if not ok:
                            break
                    else:
                        for block in blocks:
                            concrete = {
                                term.get(states[2][i], DC)
                                for i in block
                                if not is_dc(term.get(states[2][i], DC))
                            }
                            if len(concrete) > 1:
                                ok = False
                                break
                if not ok:
                    continue
                prof = tuple(max(p) + 1 for p in seq)
                key = (max(prof), sum(prof), prof)
                if best is None or key < best[0]:
                    best = (key, prof)
    assert list(dp["class_counts"]) == list(best[1]) == [4, 3, 2]
    assert dp["persistent_bits"] == 2
    assert dp["used_entries_by_layer"] == [16, 10]


# ---------------------------------------------------------------------------
# Round-4 direct spec / S3 and rule-specific comparisons
# ---------------------------------------------------------------------------


def test_round4_direct_spec_exhaustive_domains_and_s3():
    d2 = analysis.exhaustive_direct_spec_domain(2)
    d3 = analysis.exhaustive_direct_spec_domain(3)
    assert d2["total_specs"] == 36
    assert d2["arbitrary_lt_partition_gap_count"] == 0
    assert d3["total_specs"] == 729
    assert d3["arbitrary_lt_partition_gap_count"] == 6
    assert d3["canonical_gap_family_count"] == 1
    committed = _load_results()["round4_comparison"]
    assert committed["exhaustive_direct_n2"] == d2
    assert committed["exhaustive_direct_n3"] == d3
    s3 = analysis.s3_witness_report()
    assert s3["partition_quotient"]["num_classes"] == 3
    assert s3["full_interface_quotient"]["num_classes"] == 3
    assert s3["arbitrary_exhaustive_min"]["states"] == 2
    assert s3["arbitrary_exhaustive_min"]["examined_total"] == 4
    assert s3["explicit_replacement"]["validity"]["valid"] is True
    assert s3["separation"]["persistent_bit_separation"] is True


def test_rule6_witness_separations_and_baselines():
    report = analysis.round4_rule6_report()
    q = report["quotient_projected"]
    assert q["class_counts"] == [4, 3, 2]
    assert q["persistent_bits"] == 2
    assert q["used_entries_by_layer"] == [16, 10]
    assert q["full_table_entries"] == 28
    assert report["quotient_interface_faithful"]["class_counts"] == [4, 4, 2]

    layered = report["our_layered_min"]
    assert layered["found"] and layered["search_complete"]
    assert layered["profile"] == [2, 1, 2]
    assert layered["replacement"]["validity"]["valid"]
    assert layered["replacement"]["cost"]["persistent_bits"] == 1
    assert layered["separation_vs_quotient"]["strict_bit_separation"] is True
    assert layered["replacement"]["cost"]["used_entries_by_layer"] == [8, 4]

    stationary = report["our_stationary_min"]
    assert stationary["found"] and stationary["states"] == 2
    assert stationary["search_complete"]
    assert stationary["replacement"]["validity"]["valid"]
    assert stationary["replacement"]["cost"]["used_entry_count"] == 8
    assert stationary["replacement"]["cost"]["used_program_bits"] == 32

    clocked = report["clocked"]
    assert clocked["[0, 0]"]["states"] == 2
    assert clocked["[0, 0]"]["replacement"]["cost"]["used_entry_count"] == 8
    assert clocked["[0, 1]"]["states"] == 2
    assert clocked["[0, 1]"]["replacement"]["cost"]["used_entry_count"] == 13
    assert clocked["[0, 1]"]["replacement"]["cost"]["used_program_bits"] == 52
    assert clocked["[0, 1]"]["replacement"]["cost"]["clock_stream_info_bits"] == 2

    open_base = report["baselines"]["open_block_cartesian"]
    assert open_base["quotient_projected"]["class_counts"] == [4, 4, 2]
    assert open_base["quotient_projected"]["persistent_bits"] == 2
    assert open_base["layered_search_upto_max3"]["found"] is False
    assert open_base["layered_search_upto_max3"]["search_complete"] is True
    assert open_base["direct_profile_442_valid"] is True
    assert open_base["separation_vs_ring"] is False

    complete_base = report["baselines"]["complete_observation_ring"]
    assert complete_base["quotient_projected"]["class_counts"] == [4, 4, 4]
    assert complete_base["layered_search_upto_max3"]["found"] is False
    assert complete_base["layered_search_upto_max3"]["search_complete"] is True
    assert complete_base["direct_profile_444_valid"] is True
    assert complete_base["separation_vs_ring"] is False

    ref = report["round4_reference"]
    assert ref["quotient_matches"]
    assert ref["coupled_profile_matches"]
    assert ref["open_block_quotient_matches"]
    assert ref["complete_observation_quotient_matches"]


def test_rule207_prescribed_gap_is_killed_by_exact_coupled_search():
    report = analysis.round4_rule207_report()
    assert report["quotient_projected"]["class_counts"] == [3, 2, 2]
    assert report["quotient_projected"]["persistent_bits"] == 2
    search = report["coupled_layered_search_max2"]
    assert search["found"] is False
    assert search["search_complete"] is True
    assert search["coupled_valid_layered_max2_exists"] is False
    assert report["round4_reference"]["quotient_matches"] is True
    assert report["round4_reference"]["round4_prescribed_profile"] == [2, 2, 2]


# ---------------------------------------------------------------------------
# State-dependent environment semantics
# ---------------------------------------------------------------------------


def test_state_dependent_feedback_domain_and_minimal_restriction_witness():
    report = analysis.feedback_restriction_report()
    assert report["domain"]["total_declarations"] == 1024
    counts = {
        (
            row["feedback_projected_quotient_states"],
            row["open_loop_quotient_states"],
            row["feedback_arbitrary_states"],
            row["open_loop_arbitrary_states"],
        ): row["count"]
        for row in report["domain"]["table"]
    }
    assert counts[(1, 1, 1, 1)] == 832
    assert counts[(1, 2, 1, 2)] == 44
    assert counts[(2, 2, 2, 2)] == 148
    assert report["domain"]["feedback_strictly_cheaper_count"] == 44
    w = report["witness"]
    assert w["feedback_allowed_inputs_by_state"] == {"0": ["0"], "1": ["1"]}
    assert w["feedback_exercised_pairs"] == [["0", "0"], ["1", "0"]]
    assert w["open_loop_exercised_pairs"] == [["0", "0"], ["0", "1"], ["1", "0"], ["1", "1"]]
    assert w["feedback_projected_quotient"]["num_classes"] == 1
    assert w["feedback_interface_quotient"]["num_classes"] == 1
    assert w["open_loop_projected_quotient"]["num_classes"] == 2
    assert w["full_interface_quotient"]["num_classes"] == 2
    assert w["separation"]["feedback_bits"] == 0
    assert w["separation"]["open_loop_bits"] == 1
    assert w["one_state_replacement_feedback"]["validity"]["valid"] is True
    assert w["one_state_replacement_open_loop"]["validity"]["valid"] is False
    assert list(
        w["one_state_replacement_open_loop"]["validity"]["first_mismatch"]["word"]
    ) == [1]
    assert w["one_state_replacement_feedback"]["cost"]["persistent_bits"] == 0


# ---------------------------------------------------------------------------
# Clock models and Round-7 baseline agreement
# ---------------------------------------------------------------------------


def test_clock_cross_check_matches_round7_committed_values():
    report = analysis.clock_cross_check_report()
    assert report["all_round7_comparisons_match"] is True
    by_key = {(c["machine"], c["horizon"]): c for c in report["cases"]}
    toggle3 = by_key[("toggle_two_phase", 3)]
    assert toggle3["layered_free_clock"]["persistent_bits"] == 0
    assert toggle3["layered_free_clock"]["used_entry_count"] == 3
    assert toggle3["stationary_clock_free"]["states"] == 2
    assert toggle3["stationary_clock_free"]["persistent_bits"] == 1
    assert toggle3["stationary_clock_free"]["used_program_bits"] == 4
    clocked = {tuple(c["word"]): c for c in toggle3["clocked"]}
    assert clocked[(0, 1, 0)]["states"] == 1
    assert clocked[(0, 1, 0)]["used_entry_count"] == 2
    assert clocked[(0, 1, 0)]["used_program_bits"] == 2
    assert clocked[(0, 1, 0)]["clock_stream_info_bits"] == 3
    assert clocked[(0, 1, 2)]["states"] == 1
    assert clocked[(0, 1, 2)]["used_entry_count"] == 3
    assert clocked[(0, 1, 2)]["clock_stream_info_bits"] == 6
    chain3 = by_key[("chain_family_3", 3)]
    assert chain3["stationary_clock_free"]["states"] == 3
    assert chain3["stationary_clock_free"]["persistent_bits"] == 2
    assert chain3["stationary_clock_free"]["used_program_bits"] == 9
    c3 = {tuple(c["word"]): c for c in chain3["clocked"]}
    assert c3[(0, 0, 1)]["states"] == 1
    assert c3[(0, 0, 1)]["used_program_bits"] == 2
    assert c3[(0, 0, 1)]["clock_stream_info_bits"] == 3


def test_exhaustive_clock_domains_find_minimal_toggle_and_chain_families():
    d2 = analysis.exhaustive_clock_domain(2)
    d3 = analysis.exhaustive_clock_domain(3)
    assert d2["total_declarations"] == 72
    assert d2["layered_bits_lt_stationary_bits_gap_count"] == 4
    assert d2["canonical_gap_family_count"] == 2
    assert d3["total_declarations"] == 72
    assert d3["layered_bits_lt_stationary_bits_gap_count"] == 4
    assert d3["canonical_gap_family_count"] == 2
    # Representatives: chain (1,1) and toggle (1,0), observations (0,1), init (0).
    reps = {
        (tuple(r["transition"]), tuple(r["observations"]), tuple(r["initial"])): r
        for r in d3["canonical_gap_representatives"]
    }
    toggle = reps[((1, 0), (0, 1), (0,))]
    chain = reps[((1, 1), (0, 1), (0,))]
    assert toggle["layered_class_counts"] == [1, 1, 1, 1]
    assert toggle["stationary_states"] == 2
    assert toggle["clock_min_states_by_word"] == [
        {"word": [0, 0, 0], "found": True, "search_complete": True, "states": 2},
        {"word": [0, 0, 1], "found": True, "search_complete": True, "states": 2},
        {"word": [0, 1, 0], "found": True, "search_complete": True, "states": 1},
        {"word": [0, 1, 1], "found": True, "search_complete": True, "states": 2},
        {"word": [0, 1, 2], "found": True, "search_complete": True, "states": 1},
    ]
    assert chain["clock_min_states_by_word"] == [
        {"word": [0, 0, 0], "found": True, "search_complete": True, "states": 2},
        {"word": [0, 0, 1], "found": True, "search_complete": True, "states": 2},
        {"word": [0, 1, 0], "found": True, "search_complete": True, "states": 2},
        {"word": [0, 1, 1], "found": True, "search_complete": True, "states": 1},
        {"word": [0, 1, 2], "found": True, "search_complete": True, "states": 1},
    ]


# ---------------------------------------------------------------------------
# Cross-checks between exact solvers
# ---------------------------------------------------------------------------


def test_stationary_search_agrees_with_exhaustive_enumeration_on_small_cases():
    cases = [
        ("toggle", (1, 0), (0, 1), 2),
        ("toggle", (1, 0), (0, 1), 3),
        ("chain", (1, 1), (0, 1), 2),
    ]
    for name, trans, obs, horizon in cases:
        region, env = analysis._make_direct_spec(2, trans, obs, (0,))
        paths = core.collate_spec_paths(region, env, horizon)
        dfs = solvers.min_stationary_replacement(
            region, env, paths, horizon, max_states=2, node_limit=200_000
        )
        exh = solvers.min_arbitrary_replacement_exhaustive(
            region,
            env,
            max_states=2,
            horizon=horizon,
            iface_choices=(0,),
        )
        assert dfs["found"] and exh["found"]
        assert dfs["states"] == exh["states"]
        assert dfs["replacement"].transition == exh["replacement"].transition
        assert dfs["replacement"].obs == exh["replacement"].obs
        assert core.check_coupled_validity(
            region, env, dfs["replacement"], horizon=horizon
        )["valid"]
        # No one-state solution exists for these transient/alternating cases.
        one = solvers.min_stationary_replacement(
            region, env, paths, horizon, max_states=1, node_limit=200_000
        )
        assert one["found"] is False
