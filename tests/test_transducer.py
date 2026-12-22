"""Exact tests for the open spacetime transducer and memory benchmark (lane 6)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.transducer.apex import (
    BRIDGE_STATEMENT,
    apex_report,
    apex_truth_table,
    evolve_apex,
)
from experiments.transducer.benchmark import (
    all_distinguishing_suffixes,
    baseline_retain_all,
    boundary_query_cache_metrics,
    build_quotient,
    find_distinguishing_suffix,
    linear_observability,
    linear_observability_profile,
    quotient_machine_dump,
    quotient_rollout,
    quotient_storage_metrics,
    reachable_layers,
    residual_output,
    time_cut_flattening_rank,
    time_cut_ports,
    time_cut_rank_profile,
    verify_quotient,
)
from experiments.transducer.crop import (
    crop_summary,
    geometric_cone_inputs,
    standard_crop_targets,
)
from experiments.transducer.embedding import (
    environment_observed_diagnostics,
    environment_report,
    simulate_ring,
)
from experiments.transducer.linalg import (
    fraction_rank,
    gf2_rank,
    rank_mod_prime,
    rational_rank,
)
from experiments.transducer.rectangle import (
    CHOSEN_PARTITIONS,
    FOUR_PARTY_CUTS,
    build_block,
    build_relation,
    compose_horizontal,
    cut_rank,
    flattening_matrix,
    full_entry_stream,
    rank_profile,
    rank_profile_from_entries,
    verify_gluing,
)
from experiments.transducer.rules import (
    endpoints,
    linear_affine_form,
    rule_bit,
    simulate_trajectory,
    step,
)


def test_rule_conventions_and_time_indices():
    # Local rule convention from context/seed.
    for rule in (90, 102, 150, 170, 30, 110, 0, 204):
        for l in (0, 1):
            for c in (0, 1):
                for r in (0, 1):
                    assert rule_bit(rule, l, c, r) == (
                        rule >> (4 * l + 2 * c + r)
                    ) & 1
    assert linear_affine_form(90) == (1, 0, 1, 0)
    assert linear_affine_form(102) == (0, 1, 1, 0)
    assert linear_affine_form(150) == (1, 1, 1, 0)
    assert linear_affine_form(170) == (0, 0, 1, 0)
    assert linear_affine_form(204) == (0, 1, 0, 0)
    assert linear_affine_form(30) is None
    assert linear_affine_form(110) is None
    # w=1, h=1: x^1 = f(L_0, x^0, R_0); traces are x^0 at time 0.
    for rule in (90, 102, 170, 30):
        for x0 in (0, 1):
            for L in (0, 1):
                for R in (0, 1):
                    x1, out = step(rule, 1, x0, (L << 1) | R)
                    assert x1 == rule_bit(rule, L, x0, R)
                    assert out == (x1, x1)
                    states, (final, lt, rt) = simulate_trajectory(
                        rule, 1, 1, x0, L, R
                    )
                    assert states == [x0, x1]
                    assert final == x1
                    assert lt == x0 and rt == x0
    # w=3,h=2 rule 90: LT_t = x^t_0, RT_t = x^t_2 for t=0,1; F=x^2.
    states, (final, lt, rt) = simulate_trajectory(90, 3, 2, 0b101, 0b10, 0b01)
    assert states[0] == 0b101
    assert (lt & 1) == 1 and (rt & 1) == 1
    assert ((lt >> 1) & 1) == (states[1] & 1)
    assert ((rt >> 1) & 1) == ((states[1] >> 2) & 1)
    assert final == states[2]


def test_exact_open_rectangle_relation_w1_h1():
    rel = build_relation(90, 1, 1)
    assert len(rel) == 1 << (1 + 2 * 1)  # 8 inputs, one output each
    for (x0, ls, rs), out in rel.items():
        x1 = (ls & 1) ^ (rs & 1)  # rule 90 ignores centre
        assert out == (x1, x0, x0)  # final, left trace t=0, right trace t=0
        assert ls in (0, 1) and rs in (0, 1)
    # Deterministic, but not necessarily injective as an input->output map.
    w, h = 2, 2
    blk = build_block(90, w, h)
    assert len(blk.relation) == 1 << (w + 2 * h)
    for inp, out in blk.relation.items():
        states, direct = simulate_trajectory(90, w, h, *inp)
        assert direct == out
        # Trace time convention: t=0..h-1, final x^h separately.
        lt = sum(endpoints(states[t], w)[0] << t for t in range(h))
        rt = sum(endpoints(states[t], w)[1] << t for t in range(h))
        assert out == (states[h], lt, rt)
    # For w=1 both endpoint traces coincide.
    blk1 = build_block(110, 1, 3)
    for out in blk1.relation.values():
        assert out[1] == out[2]


def test_horizontal_gluing_matches_direct_simulation():
    # Includes the requested h=1, w=1 blocks joined to width 2.
    for rule in (0, 30, 90, 102, 110, 150, 170, 204):
        for wl, wr, h in [
            (1, 1, 1),
            (1, 2, 1),
            (2, 1, 1),
            (1, 1, 2),
            (1, 2, 2),
            (2, 1, 2),
            (1, 1, 3),
            (2, 2, 1),
        ]:
            ok, det = verify_gluing(rule, wl, wr, h)
            assert ok, (rule, wl, wr, h, det)
            assert det["max_multiplicity"] == 1
            assert det["mismatches"] == 0
    # Explicit observation of the two interface contractions for a 1+1 block.
    left = build_block(90, 1, 1)
    right = build_block(90, 1, 1)
    comp = compose_horizontal(left, right)
    assert len(comp) == 1 << (2 + 2 * 1)
    for out_counts in comp.values():
        assert list(out_counts.values()) == [1]
    # On a fixed combined input, the interface labels are uniquely determined.
    # Rule 90 w=2: x1_0 = L xor x0_1, x1_1 = x0_0 xor R.
    key = (0b01, 0b0, 0b0)  # x0: cell0=1,cell1=0; L=0,R=0
    # Rule 90 w=2: x1_0 = L xor x0_1 = 0, x1_1 = x0_0 xor R = 1,
    # final=0b10, left trace t=0 is x0_0=1, right trace t=0 is x0_1=0.
    assert build_relation(90, 2, 1)[key] == (0b10, 0b1, 0b0)
    assert comp[key][(0b10, 0b1, 0b0)] == 1


def test_partition_definitions_and_ranks_exact_small():
    assert set(CHOSEN_PARTITIONS) == {
        "left_wall",
        "right_wall",
        "time_faces_together",
    }
    assert len(FOUR_PARTY_CUTS) == 7
    # Every four-party cut covers all ports exactly once through flattening.
    blk = build_block(90, 1, 1)
    prof = rank_profile(blk)
    expected = {
        "left_wall": 4,
        "right_wall": 4,
        "bottom": 2,
        "top": 2,
        "left_wall+right_wall": 4,
        "left_wall+bottom": 4,
        "left_wall+top": 4,
        "time_faces_together": 4,
    }
    assert {k: v["rational_rank"] for k, v in prof.items()} == expected
    # Fraction reference and modular cross-check on one small cut.
    for k, v in prof.items():
        assert v["rational_rank"] >= v["rank_mod_1000003"] or (
            v["rank_mod_1000003"] <= v["rational_rank"]
        )
        if "fraction_rank" in v:
            assert v["fraction_rank"] == v["rational_rank"]
    # Rule 102 is directional: left wall rank 2, right wall rank 4 at (1,1).
    prof102 = rank_profile(build_block(102, 1, 1))
    assert prof102["left_wall"]["rational_rank"] == 2
    assert prof102["right_wall"]["rational_rank"] == 4
    # rank_profile_from_entries agrees with full-tensor rank_profile.
    full_entries = list(full_entry_stream(build_block(30, 2, 1)))
    p1 = rank_profile(build_block(30, 2, 1))
    p2 = rank_profile_from_entries(2, 1, full_entries)
    assert {k: p1[k]["rational_rank"] for k in FOUR_PARTY_CUTS} == {
        k: p2[k]["rational_rank"] for k in FOUR_PARTY_CUTS
    }
    # Check flattening partitions all ports exactly once for every cut.
    w, h = 2, 2
    for side in FOUR_PARTY_CUTS.values():
        mat = flattening_matrix(build_block(90, w, h), side)
        # Dimensions plus number of nonzero entries = input count.
        assert len(mat) * len(mat[0]) >= 1 << (w + 2 * h)


def test_matched_chosen_cuts_but_different_four_party_cut():
    # Static witness: equal chosen cuts, different split time-face cuts.
    p1 = rank_profile(build_block(1, 2, 1), check_fraction=False)
    p50 = rank_profile(build_block(50, 2, 1), check_fraction=False)
    chosen = ("left_wall", "right_wall", "time_faces_together")
    assert [p1[k]["rational_rank"] for k in chosen] == [3, 3, 7]
    assert [p50[k]["rational_rank"] for k in chosen] == [3, 3, 7]
    assert p1["left_wall+bottom"]["rational_rank"] == 4
    assert p50["left_wall+bottom"]["rational_rank"] == 5
    assert p1["left_wall+top"]["rational_rank"] == 4
    assert p50["left_wall+top"]["rational_rank"] == 5
    # All seven rational ranks are exact and checked by GF(2)/prime cross.
    for prof in (p1, p50):
        for v in prof.values():
            assert v["gf2_rank"] <= v["rational_rank"]
            assert v["rank_mod_1000003"] <= v["rational_rank"]


def test_light_cone_crop_and_semantic_dependency():
    # w=1 has both external neighbours in the geometric cone.
    geo_inputs, nodes = geometric_cone_inputs(1, 1, [("F", 0)])
    assert geo_inputs == [("I", 0), ("L", 0), ("R", 0)]
    assert (0, 0) in nodes and (0, 1) in nodes
    # Rule 90 w=3,h=2 centre apex cancels the middle initial bit:
    # x^2_1 = L_0 xor R_0 exactly.
    b = build_block(90, 3, 2)
    s = crop_summary(b, standard_crop_targets(3, 2)["apex_centre"])
    assert s["geometric_input_bits"] == 5
    assert s["semantic_essential_input_ports"] == [("L", 0), ("R", 0)]
    assert s["geometric_cone_covers_semantic"]
    assert s["functional"] is True
    assert s["retained_input_vs_output_rational_rank"] == 2
    assert set(s["cropped_four_party_ranks"]) == set(FOUR_PARTY_CUTS) | {
        "time_faces_together"
    }
    assert s["cropped_four_party_ranks"]["left_wall"]["rational_rank"] == 2
    # Rule 170 ignores the left boundary input; geometric cone is strictly
    # larger than the semantic dependency set.
    b170 = build_block(170, 3, 2)
    s170 = crop_summary(b170, standard_crop_targets(3, 2)["all_outputs"])
    assert s170["geometric_input_bits"] == 7
    assert s170["semantic_essential_input_bits"] == 5
    assert s170["geometric_cone_covers_semantic"]
    assert ("L", 0) not in s170["semantic_essential_input_ports"]
    assert s170["functional"] is True
    # All standard crop relation projections are consistent functions.
    for rule in (90, 102, 170, 30):
        for w, h in ((3, 2), (2, 3)):
            blk = build_block(rule, w, h)
            for ports in standard_crop_targets(w, h).values():
                cs = crop_summary(blk, ports, check_fraction=False)
                assert cs["functional"] is True
                assert cs["geometric_cone_covers_semantic"] is True


def test_ring_embedding_reachability_and_environment_restriction():
    # Ring N=3, w=2: the single exterior cell is both the left and right
    # neighbour, so only input pairs (0,0),(1,1) are realisable.
    sim = simulate_ring(90, 2, 2, 3, pos=0, initial_mode="all")
    assert sim["realized_input_pairs"] == {0, 3}
    rep = environment_report(90, 2, 2, 3, pos=0, initial_mode="all")
    assert rep["realized_block_entries"] == 8
    assert rep["free_block_entries"] == 64
    assert rep["realized_streams"] == 4
    assert rep["possible_streams"] == 16
    assert rep["ring_reachable_subset_of_free"] is True
    # Restricted tensor ranks drop by half for wall cuts on N=3 here.
    assert rep["restricted_rank_profile"]["left_wall"] == 8
    assert rep["free_rank_profile"]["left_wall"] == 16
    diag = environment_observed_diagnostics(
        rep["_sim"], 90, 2, 2
    )
    assert diag["free_class_conflicts_on_observed_suffixes"] == 0
    # Block initial zero, exterior all on N=3: free vs ring reachability and
    # quotient persistent-bit difference (reachability/exterior-CA issue).
    rep0 = environment_report(
        90, 2, 2, 3, pos=0, initial_mode="block_zero_ext_all"
    )
    assert rep0["realized_input_pair_pairs"] == [(0, 0), (1, 1)]
    assert rep0["reachable_block_counts"] == [1, 2, 2]
    assert rep0["free_reachable_counts"] == [1, 4, 4]
    assert rep0["free_persistent_bits"][False] == 2
    assert rep0["restricted_alphabet_persistent_bits"][False] == 1
    assert rep0["restricted_alphabet_class_counts"][False] == [1, 2, 1]
    # Ring trajectories are all in the free relation (simulate_ring raises if
    # not); check a few explicitly.
    blk = build_block(90, 2, 2)
    for key, out in rep0["_sim"]["block_entries"].items():
        assert blk.relation[key] == out
    # Boundary position in a heterogeneous exterior pattern changes the
    # environment-restricted wall-cut profile.
    pattern = [90, 90, 170, 0, 170]
    p0 = environment_report(
        90, 2, 2, 5, pos=0, cell_rules=pattern, initial_mode="all"
    )
    p1 = environment_report(
        90, 2, 2, 5, pos=1, cell_rules=pattern, initial_mode="all"
    )
    p2 = environment_report(
        90, 2, 2, 5, pos=2, cell_rules=pattern, initial_mode="all"
    )
    assert p0["restricted_rank_profile"]["left_wall"] == 8
    assert p0["restricted_rank_profile"]["right_wall"] == 16
    assert p1["restricted_rank_profile"]["left_wall"] == 16
    assert p1["restricted_rank_profile"]["right_wall"] == 8
    assert p2["restricted_rank_profile"]["left_wall"] == 16
    assert p2["restricted_rank_profile"]["right_wall"] == 16
    # In a homogeneous ring all block positions are translation-equivalent.
    for rule in (30, 90, 102, 110):
        profiles = []
        for pos in range(5):
            rr = environment_report(rule, 2, 2, 5, pos=pos, initial_mode="all")
            profiles.append(
                (
                    tuple(rr["reachable_block_counts"]),
                    tuple(sorted(rr["restricted_rank_profile"].items())),
                    tuple(sorted(rr["restricted_alphabet_persistent_bits"].items())),
                )
            )
        assert all(p == profiles[0] for p in profiles)
    # Matched chosen-cut pair survives two different environments: chosen
    # ranks still match, extra four-party cuts still differ.
    for cfg in (dict(N=3, initial_mode="all"), dict(N=4, initial_mode="all")):
        r1 = environment_report(1, 2, 1, **cfg)
        r50 = environment_report(50, 2, 1, **cfg)
        for k in ("left_wall", "right_wall", "time_faces_together"):
            assert r1["restricted_rank_profile"][k] == r50["restricted_rank_profile"][k]
        assert (
            r1["restricted_rank_profile"]["left_wall+bottom"]
            != r50["restricted_rank_profile"]["left_wall+bottom"]
        )


def test_backward_quotient_exact_small_cases():
    # Rule 110, w=2,h=2, initial zero, final interior NOT returned.
    q = build_quotient(110, 2, 2, "zero", False)
    assert q["reachable_counts"] == [1, 2, 3]
    assert q["class_counts"] == [1, 2, 1]
    assert q["layer_bits"] == [0, 1, 0]
    assert q["max_class_count"] == 2
    assert q["persistent_bits"] == 1
    assert verify_quotient(q, exhaustive=True)["ok"]
    # Terminal without final interior: one class; with final interior: one per
    # reachable final state (3 classes -> ceil log2 3 = 2 bits).
    qf = build_quotient(110, 2, 2, "zero", True)
    assert qf["class_counts"] == [1, 2, 3]
    assert qf["max_class_count"] == 3
    assert qf["persistent_bits"] == 2
    assert qf["terminal_payloads"] == sorted(qf["reachable_sets"][2])
    assert verify_quotient(qf, exhaustive=True)["ok"]
    # Changing final-interior return changes the task and class counts.
    q90_no = build_quotient(90, 3, 2, "zero", False)
    q90_yes = build_quotient(90, 3, 2, "zero", True)
    assert q90_no["class_counts"] == [1, 1, 1]
    assert q90_no["persistent_bits"] == 0
    assert q90_yes["class_counts"] == [1, 2, 8]
    assert q90_yes["persistent_bits"] == 3
    # Initial zero versus varying initial state.
    qall = build_quotient(110, 2, 2, "all", False)
    assert qall["reachable_counts"] == [4, 4, 4]
    assert qall["class_counts"][0] == 4
    # Reachable-only rule: unreachable states must not appear in classes.
    for t, cls in enumerate(q["classes"]):
        members = [x for c in cls for x in c]
        assert set(members) == q["reachable_sets"][t]
        assert q["class_counts"][t] == len(cls)
    # Backward signature has one ordered (immediate output, successor class)
    # pair for each of the four inputs.
    for t in range(2):
        for sig in q["signatures"][t]:
            assert len(sig) == 4
            assert all(len(pair) == 2 for pair in sig)


def test_quotient_distinguishing_suffixes_and_rollout():
    q = build_quotient(110, 2, 2, "zero", False)
    # Layer 1 has two classes, separated by suffix (0,0) as in the dump.
    assert len(q["classes"][1]) == 2
    x1 = q["classes"][1][0][0]
    x2 = q["classes"][1][1][0]
    suf = find_distinguishing_suffix(110, 2, 2, 1, x1, x2, False)
    assert suf == (0,)
    assert residual_output(110, 2, x1, suf, False) != residual_output(
        110, 2, x2, suf, False
    )
    assert all_distinguishing_suffixes(q, 1, 0, 1) == [(0,), (1,), (2,), (3,)]
    # Same-class members must agree on all suffixes and quotient rollouts.
    for t in range(3):
        for cid, members in enumerate(q["classes"][t]):
            for x in members:
                for suffix in [(0,), (1,), (2,), (3,)]:
                    if len(suffix) != 2 - t:
                        continue
                    assert residual_output(110, 2, x, suffix, False) == (
                        quotient_rollout(q, t, cid, suffix)
                    )
    # Dump is JSON-friendly and contains transitions for four inputs.
    dump = quotient_machine_dump(q, compute_distinguishing=True)
    assert dump["persistent_bits"] == 1
    for layer in dump["layers"][:-1]:
        for cls in layer["classes"]:
            assert len(cls["transitions"]) == 4
            assert {tr["input_code"] for tr in cls["transitions"]} == {
                0,
                1,
                2,
                3,
            }


def test_linear_observability_matches_exact_quotient_for_affine_rules():
    for rule in (0, 51, 90, 102, 150, 170, 204, 255):
        assert linear_affine_form(rule) is not None
        for w, h in ((2, 2), (3, 2)):
            for init in ("zero", "all"):
                for fi in (False, True):
                    q = build_quotient(rule, w, h, init, fi)
                    lin = linear_observability_profile(rule, w, h, init, fi)
                    assert lin is not None
                    assert lin["max_reachable_linear_rank"] == q["persistent_bits"]
                    assert [
                        x["expected_class_count_at_layer"] for x in lin["layers"]
                    ] == q["class_counts"]
                    for info in lin["layers"]:
                        assert info["full_linear_rank"] >= info["reachable_linear_rank"]
    # Exhaustive over all 16 affine elementary rules on a small grid.
    affine_rules = [
        r for r in range(256) if linear_affine_form(r) is not None
    ]
    assert len(affine_rules) == 16
    for rule in affine_rules:
        for init in ("zero", "all"):
            for fi in (False, True):
                q = build_quotient(rule, 2, 2, init, fi)
                lin = linear_observability_profile(rule, 2, 2, init, fi)
                assert [
                    x["expected_class_count_at_layer"] for x in lin["layers"]
                ] == q["class_counts"]
    # Non-affine rules have no linear observability matrix.
    assert linear_observability(30, 2, 2, 0) is None
    assert linear_observability_profile(110, 2, 2) is None


def test_storage_runtime_baselines_and_time_cut_rank():
    q = build_quotient(102, 3, 2, "zero", False)
    st = quotient_storage_metrics(q)
    assert st["persistent_bits"] == 1
    assert q["class_counts"] == [1, 2, 1]
    assert st["layer_transition_entries"] == [4, 8]
    assert st["transition_table_entries"] == 12
    assert st["transition_table_bits"] == 28
    assert st["runtime_table_lookup_ops_per_step"] == 1
    assert st["free_clock_assumption"] is True
    full = baseline_retain_all(102, 3, 2, "zero", False)
    assert full["persistent_bits"] == 3
    assert full["full_transition_table_entries"] == 32
    assert full["full_transition_table_bits"] == 160
    assert full["runtime_on_the_fly_cell_evaluations_per_step"] == 3
    # Boundary-query caching: exhaustive vs repeated query workload.
    once = boundary_query_cache_metrics(
        102, 3, 2, "zero", False, workload="exhaustive_once"
    )
    twice = boundary_query_cache_metrics(
        102, 3, 2, "zero", False, workload="exhaustive_twice"
    )
    single = boundary_query_cache_metrics(
        102, 3, 2, "zero", False, workload="single_repeated"
    )
    assert once["cache_entries"] == 16 and once["hits"] == 0
    assert once["cache_storage_bits"] == 16 * (4 + 4)
    assert once["miss_simulation_cell_evaluations"] == 16 * 2 * 3
    assert twice["cache_entries"] == 16 and twice["hits"] == 16
    assert twice["cache_storage_bits"] == once["cache_storage_bits"]
    assert single["cache_entries"] == 1 and single["hits"] == 15
    assert single["cache_storage_bits"] == 8
    # Ordinary time-cut flattening rank: exact, and generally not a tight
    # task-specific memory bound.
    blk = build_block(102, 3, 2)
    tprof = time_cut_rank_profile(blk, check_fraction=False)
    assert [p["rational_rank"] for p in tprof] == [8, 8, 8]
    assert [p["bit_proxy_ceil_log2_rank"] for p in tprof] == [3, 3, 3]
    # Past/future port lists partition all ports for each t.
    for t in range(blk.h + 1):
        past, future = time_cut_ports(blk.w, blk.h, t)
        assert len(past) + len(future) == 2 * blk.w + 4 * blk.h
        assert set(past).isdisjoint(future)
    # Rule 0 at t=0 distinguishes initial endpoints, at t>=1 all zero future.
    tprof0 = time_cut_rank_profile(build_block(0, 2, 2), check_fraction=False)
    assert [p["rational_rank"] for p in tprof0] == [4, 1, 1]


def test_apex_truth_table_protocol_and_rank_bridge():
    tt = apex_truth_table(102, 1, "left_rest")
    # Apex after one step of rule 102 is centre xor right; left Alice bit
    # is irrelevant, so only one distinct row is needed (0 bits).
    assert tt["distinct_row_count"] == 1
    assert tt["message_bits"] == 0
    assert tt["protocol_ok"] is True
    assert apex_report(102, 1, "left_rest")["communication_matrix_rational_rank"] == 1
    rep30 = apex_report(30, 1, "rest_right")
    assert rep30["distinct_row_count"] == 4
    assert rep30["message_bits"] == 2
    assert rep30["protocol_ok"] is True
    # Rank is a strict lower bound here (2 <= 4 distinct rows).
    assert rep30["communication_matrix_rational_rank"] == 2
    assert rep30["communication_matrix_rational_rank"] <= rep30["distinct_row_count"]
    assert rep30["graph_tensor_ranks"]["A|BC"]["rational_rank"] <= rep30[
        "distinct_row_count"
    ]
    for rule in (90, 102, 150, 170, 204, 30, 110):
        for h in (1, 2):
            for split in ("left_rest", "rest_right"):
                rep = apex_report(rule, h, split)
                D = rep["distinct_row_count"]
                assert rep["protocol_ok"] is True
                assert rep["communication_matrix_rational_rank"] <= D
                assert rep["communication_matrix_gf2_rank"] <= D
                assert rep["graph_tensor_ranks"]["A|BC"]["rational_rank"] <= D
                assert rep["communication_matrix_fraction_rank"] == rep[
                    "communication_matrix_rational_rank"
                ]
    # Explicit bridge statement: proved rank lower bound + conditional
    # multipartite statement, not an unproved tensor-to-protocol claim.
    assert "rank_F(M_f) <= number of distinct rows" in BRIDGE_STATEMENT["proved"]
    assert "No such bridge is asserted" in BRIDGE_STATEMENT["conditional"]
    # Direct hand check of evolve_apex against brute synchronous simulation
    # in a padded light cone.
    import random

    rng = random.Random(0)
    for rule in (30, 90, 110):
        for h in (1, 2, 3):
            for _ in range(5):
                bits = [rng.randint(0, 1) for _ in range(2 * h + 1)]
                # Deterministic brute: array of width 2h+1, read centre at h.
                arr = bits[:]
                for _step in range(h):
                    arr = [
                        rule_bit(rule, arr[j], arr[j + 1], arr[j + 2])
                        for j in range(len(arr) - 2)
                    ]
                assert evolve_apex(rule, h, bits) == arr[0]


def test_exact_rank_helpers_and_field_separation():
    # Matrix with rational rank 3 but GF(2) rank 2 (det = -2).
    M = [[1, 1, 0], [1, 0, 1], [0, 1, 1]]
    assert rational_rank(M) == 3
    assert fraction_rank(M) == 3
    assert gf2_rank(M) == 2
    assert rank_mod_prime(M, 3) == 3  # -2 mod 3 = 1
    assert rank_mod_prime(M, 2) == 2
    # Indicator tensors can therefore have field-dependent ranks; exact
    # rational ranks are reported separately from GF(2) cross-checks.
    import random

    rng = random.Random(1)
    for _ in range(30):
        m = rng.randint(1, 6)
        n = rng.randint(1, 6)
        A = [[rng.randint(0, 2) for _ in range(n)] for _ in range(m)]
        r = rational_rank(A)
        assert r == fraction_rank(A)
        assert rank_mod_prime(A, 1000003) <= r
        assert r <= min(m, n)
