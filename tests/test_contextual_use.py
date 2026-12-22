"""Tests for lane 10 contextual operational benchmark.

These tests validate the exact finite contextual quotient, its coupled-ring
convention, the affine linear collapse, sensor placement, baseline
comparisons, and the committed deterministic results manifest.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.contextual_use import core
from experiments.contextual_use import run_benchmark

ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "experiments/contextual_use/results.json"
MANIFEST_PATH = ROOT / "experiments/contextual_use/manifest.json"
CLAIMS_PATH = ROOT / "experiments/contextual_use/claims.tsv"
NOTES_PATH = ROOT / "experiments/contextual_use/notes.md"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


def _ring_case(rule: int, w: int, h: int, N: int, init_states, final: bool):
    env = core.ring_environment([rule] * N, list(range(w)), h, init_q_states=None)
    q = core.build_quotient(rule, w, h, env["B"], init_states, final)
    return env, q


def test_rule_conventions_match_context_and_block_step():
    for rule, fn in (
        (90, lambda l, c, r: l ^ r),
        (102, lambda l, c, r: c ^ r),
        (170, lambda l, c, r: r),
    ):
        for l in (0, 1):
            for c in (0, 1):
                for r in (0, 1):
                    assert core.rule_bit(rule, l, c, r) == fn(l, c, r)
    # Direct local update agrees with block_step for heterogeneous rules.
    rules = [90, 102, 170]
    for x in range(1 << 3):
        for b in range(4):
            y = core.block_step(rules, 3, x, b)
            expected = 0
            L, R = (b >> 1) & 1, b & 1
            for i, rule in enumerate(rules):
                left = L if i == 0 else (x >> (i - 1)) & 1
                centre = (x >> i) & 1
                right = R if i == 2 else (x >> (i + 1)) & 1
                expected |= core.rule_bit(rule, left, centre, right) << i
            assert y == expected
    assert core.endpoints_code(0b10, 2) == 0b01  # x_0=0, x_1=1


def test_empty_horizon_and_free_environment_limits():
    q0 = core.build_quotient(30, 2, 0, [], [0, 2], final_interior=False)
    assert q0["class_counts"] == [1]
    assert q0["persistent_bits"] == 0
    assert core.verify_quotient_structure(q0)["ok"]
    assert core.verify_quotient_minimality(q0)["ok"]

    env = core.free_environment(2)
    q_free = core.build_quotient(30, 2, 2, env["B"], [0], final_interior=False)
    # Explicit independent free signature construction.
    X = [set() for _ in range(3)]
    X[0] = {0}
    for t in range(2):
        X[t + 1] = {
            core.block_step((30, 30), 2, x, b)
            for x in X[t]
            for b in range(4)
        }
    class_of = [{} for _ in range(3)]
    for x in X[2]:
        class_of[2][x] = 0
    counts = [0, 0, 1]
    for t in (1, 0):
        sigs = {}
        for x in sorted(X[t]):
            sig = (
                core.endpoints_code(x, 2),
                tuple(class_of[t + 1][core.block_step((30, 30), 2, x, b)] for b in range(4)),
            )
            sigs.setdefault(sig, []).append(x)
        for cid, sig in enumerate(sorted(sigs, key=str)):
            for x in sigs[sig]:
                class_of[t][x] = cid
        counts[t] = len(sigs)
    assert q_free["class_counts"] == counts
    assert q_free["persistent_bits"] == max(0, max(counts) - 1).bit_length()


def test_terminal_layer_has_no_endpoint_output_when_final_false():
    """Regression: terminal layer h has no e output unless final_interior.

    On the layer-h class, states need not have equal endpoints; only the
    t = 0..h-1 classes carry endpoint outputs.  This previously failed the
    structural check and the coupled checker for rule 1 w=2 h=2 N=3.
    """
    env, q = _ring_case(1, 2, 2, 3, [0], final=False)
    assert q["class_counts"][-1] == 1
    assert core.verify_quotient_structure(q)["ok"]
    assert core.verify_quotient_minimality(q)["ok"]
    assert core.verify_allowed_rollouts(q)["ok"]
    assert core.verify_coupled_ring(q, env)["ok"]
    assert core.verify_robust_consistency(q, env)["ok"]
    # If terminal interior is requested, terminal classes are singleton states.
    env2, q2 = _ring_case(1, 2, 2, 3, [0], final=True)
    assert q2["class_counts"][-1] == len(q2["states"][-1])
    assert all(len(members) == 1 for members in q2["classes"][-1])
    assert core.verify_coupled_ring(q2, env2)["ok"]


def test_coupled_ring_convention_matches_direct_simulation():
    """Regression: synchronous convention e_t=endpoints(x^t), b_t from E(q_t).

    Both systems update from layer t to t+1 using each other's current
    outputs; the exterior update uses block endpoints at time t (not x^{t+1}),
    matching the open-rectangle LT/RT leg convention.
    """
    rule, w, h, N = 1, 2, 2, 3
    env, q = _ring_case(rule, w, h, N, list(range(1 << w)), final=False)
    assert env["B"] == [[0, 3], [0, 3]]
    cell_rules = env["cell_rules"]
    block_pos = env["block_positions"]
    ext_pos = env["ext_positions"]
    checks = 0
    for g0 in range(1 << N):
        g = g0
        for t in range(h):
            x = core._extract_x(g, block_pos)
            qstate = core._extract_q(g, ext_pos)
            b = core.ring_boundary_pair(qstate, ext_pos, N, block_pos)
            L = (g >> ((block_pos[0] - 1) % N)) & 1
            R = (g >> ((block_pos[0] + w) % N)) & 1
            assert b == ((L << 1) | R)
            cid = q["class_of"][t][x]
            assert q["output_code"][t][cid] == core.endpoints_code(x, w)
            xn = core.block_step(tuple(cell_rules[p] for p in block_pos), w, x, b)
            qn = core.ring_eta(cell_rules, block_pos, ext_pos, qstate, core.endpoints_code(x, w))
            g_next = core._ring_step(cell_rules, g)
            assert g_next == core._pack_ring(block_pos, ext_pos, xn, qn)
            assert q["transition_next"][t][cid][b] == q["class_of"][t + 1][xn]
            g = g_next
            checks += 1
    assert checks == (1 << N) * h
    assert core.verify_coupled_ring(q, env)["ok"]


def test_nested_alphabet_monotonicity_held_out_rules():
    rules = [42, 48, 100, 107, 121, 125, 126, 128, 141, 190, 230, 249]
    for rule in rules:
        fixed0 = core.fixed_boundary_environment(0, 2)
        ring_env = core.ring_environment([rule] * 4, [0, 1, 2], 2, init_q_states=None)
        free_env = core.free_environment(2)
        bits = []
        counts = []
        for env in (fixed0, ring_env, free_env):
            q = core.build_quotient(rule, 3, 2, env["B"], [0], final_interior=True)
            bits.append(q["persistent_bits"])
            counts.append(q["class_counts"])
        assert bits[0] <= bits[1] <= bits[2]
        for t in range(3):
            assert counts[0][t] <= counts[1][t] <= counts[2][t]


def test_affine_collapse_to_linear_observability_exact():
    affine_rules = [r for r in range(256) if core.affine_form(r) is not None]
    assert affine_rules == [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]
    checked = 0
    for rule in affine_rules:
        for init_states in ([0], list(range(4))):
            for final in (False, True):
                for env in (
                    core.fixed_boundary_environment(0, 2),
                    core.ring_environment([rule] * 3, [0, 1], 2, init_q_states=None),
                    core.free_environment(2),
                ):
                    q = core.build_quotient(rule, 2, 2, env["B"], init_states, final)
                    lin = core.linear_observability_profile(rule, 2, 2, env["B"], init_states, final)
                    assert lin is not None
                    assert q["class_counts"] == lin["expected_class_counts"]
                    assert q["persistent_bits"] == lin["persistent_bits"]
                    checked += 1
    assert checked == 16 * 2 * 2 * 3


def test_contextual_gain_rule18_exact_and_cost_components():
    rule, w, h, N = 18, 3, 2, 4
    env = core.ring_environment([rule] * N, [0, 1, 2], h, init_q_states=None)
    q_ctx = core.build_quotient(rule, w, h, env["B"], [0], True)
    free_env = core.free_environment(h)
    q_free = core.build_quotient(rule, w, h, free_env["B"], [0], True)
    c_ctx = core.cost_quotient(q_ctx, env)
    c_free = core.cost_quotient(q_free, free_env)
    assert env["B"] == [[0, 3], [0, 3]]
    assert q_ctx["class_counts"] == [1, 2, 2]
    assert q_free["class_counts"] == [1, 4, 7]
    assert c_ctx["persistent_bits"] == 1
    assert c_free["persistent_bits"] == 3
    assert c_ctx["transition_bits"] == 12 < c_free["transition_bits"] == 66
    assert c_ctx["environment_interface_table_bits"] == 20
    assert c_ctx["preprocessing_cell_evals"] == 18 < c_free["preprocessing_cell_evals"] == 60
    for fn in (
        core.verify_quotient_structure,
        core.verify_quotient_minimality,
        core.verify_allowed_rollouts,
    ):
        assert fn(q_ctx)["ok"]
    assert core.verify_coupled_ring(q_ctx, env)["ok"]
    assert core.verify_robust_consistency(q_ctx, env)["ok"]


def test_init_all_has_no_persistent_bit_gain_w2_ring():
    w, h, N = 2, 2, 3
    for rule in range(256):
        env = core.ring_environment([rule] * N, [0, 1], h, init_q_states=None)
        q_ctx = core.build_quotient(rule, w, h, env["B"], list(range(4)), False)
        q_free = core.build_quotient(rule, w, h, core.free_environment(h)["B"], list(range(4)), False)
        assert q_ctx["persistent_bits"] == q_free["persistent_bits"]
        assert q_ctx["persistent_bits"] <= 2


def test_exact_pair_quotient_is_conservative_bound():
    robust_bits = {}
    for final in (False, True):
        env = core.ring_environment([2] * 3, [0, 1], 2, init_q_states=None)
        q = core.build_quotient(2, 2, 2, env["B"], [0], final)
        assert core.verify_coupled_ring(q, env)["ok"]
        robust_bits[final] = q["persistent_bits"]
        pair = core.exact_pair_quotient_bits([2] * 3, [0, 1], 2, "block_zero_ext_all", final)
        assert pair["ok"]
        assert pair["persistent_bits"] <= robust_bits[final]
    assert robust_bits[True] == 2
    assert core.exact_pair_quotient_bits([2] * 3, [0, 1], 2, "block_zero_ext_all", True)["persistent_bits"] == 1


def test_static_cut_g_and_mpo_baselines():
    s90 = core.static_invariant_signature(90)
    s102 = core.static_invariant_signature(102)
    s170 = core.static_invariant_signature(170)
    for s in (s90, s102, s170):
        assert s["cut_flattening_ranks"] == [4, 4, 4]
        assert s["cut_log2_ranks"] == [2, 2, 2]
        assert s["cut_flat_flags"] == [True, True, True]
    assert s90["g"] == 2 and s102["g"] == 0 and s170["g"] == 0
    assert s90["e"] == {"e_AB": 0, "e_BC": 0, "e_CA": 0}
    assert s102["e"] == {"e_AB": 1, "e_BC": 1, "e_CA": 1}

    mpo = core.mpo_bond_profile(30, 2, 2)
    assert mpo["cut_ranks_with_final"] == [4, 4, 4]
    assert mpo["cut_ranks_task_only"] == [4, 4, 1]
    assert mpo["bit_proxy_with_final"] == 2

    # Independent cross-check against lane 6's transucer rectangle flattening.
    from experiments.transducer.benchmark import time_cut_ports
    from experiments.transducer.linalg import rational_rank
    from experiments.transducer.rectangle import build_block, entry_port_bits, indicator_matrix

    block = build_block(30, 2, 2)
    entries = [entry_port_bits(inp, out, 2, 2) for inp, out in block.relation.items()]
    lane6_ranks = []
    for cut in range(3):
        past, future = time_cut_ports(2, 2, cut)
        M = indicator_matrix(entries, past, future)
        lane6_ranks.append(rational_rank(M))
    assert lane6_ranks == mpo["cut_ranks_with_final"]


def test_sensor_placement_exact_gains_and_greedy_failure():
    # Held-out gain: rule 27 on w=2,h=2,N=3 ring needs 1 contextual sensor vs 2 free.
    ring = core.ring_trajectories([27] * 3, [0, 1], 2)
    free = core.free_trajectories(27, 2, 2)
    ctx = core.sensor_search(ring, 2, 2)
    fre = core.sensor_search(free, 2, 2)
    assert ctx["exact_min_sensor_count"] == 1
    assert ctx["optimal_masks"] == [2]
    assert fre["exact_min_sensor_count"] == 2
    assert fre["optimal_masks"] == [3]
    assert core.verify_sensor_mask(ring, 2, 2, 2)["ok"]
    assert core.verify_sensor_mask(free, 3, 2, 2)["ok"]
    assert ctx["individual_observation_min_bits"] == 2

    # Greedy failure on w=3,h=2,N=5: rule 62 exact 2 (mask 5), overlap greedy 3.
    ring62 = core.ring_trajectories([62] * 5, [0, 1, 2], 2)
    s62 = core.sensor_search(ring62, 3, 2)
    assert s62["exact_min_sensor_count"] == 2
    assert s62["optimal_masks"] == [5]
    assert s62["greedy_overlap_pairs"]["cost"] == 3
    assert s62["greedy_overlap_pairs"]["suboptimal"] is True
    assert core.verify_sensor_mask(ring62, 5, 3, 2)["ok"]

    # Held-out gain: rule 41 on w=3,h=2,N=5: 2 contextual vs 3 free sensors.
    ring41 = core.ring_trajectories([41] * 5, [0, 1, 2], 2)
    free41 = core.free_trajectories(41, 3, 2)
    assert core.sensor_search(ring41, 3, 2)["exact_min_sensor_count"] == 2
    assert core.sensor_search(free41, 3, 2)["exact_min_sensor_count"] == 3


def test_retained_state_mode_and_placement_decision_examples():
    cache = run_benchmark.QuotientCache()
    rec = run_benchmark._mode_costs(18, 3, 2, 4, "block_zero_ext_all", True, "ring", cache)
    m = rec["modes"]
    assert m["contextual_quotient"]["persistent_bits"] == 1
    assert m["uncontextual_quotient"]["persistent_bits"] == 3
    assert m["full_on_the_fly"]["persistent_bits"] == 3
    assert m["contextual_quotient"]["persistent_memory_bits"] == 2  # m=1 + 1
    assert m["uncontextual_quotient"]["persistent_memory_bits"] == 4
    assert m["full_on_the_fly"]["persistent_memory_bits"] == 4
    assert m["contextual_quotient"]["region_memory_bits"] == 14
    assert m["full_on_the_fly"]["region_memory_bits"] == 4
    assert m["contextual_quotient"]["total_stored_bits_with_interface"] == 34
    assert m["contextual_quotient"]["interface_table_bits"] == 20
    assert m["contextual_quotient"]["runtime_cell_evals_per_step"] == 0
    assert m["contextual_quotient"]["runtime_table_lookups_per_step"] == 1
    assert m["full_on_the_fly"]["runtime_cell_evals_per_step"] == 3

    # Placement example: uniform_seed ring 5, all init, final interior true.
    ring = [79, 246, 229, 171, 78]
    vals = {}
    for pos in range(5):
        block_pos = [(pos + i) % 5 for i in range(2)]
        rules = [ring[p] for p in block_pos]
        env = core.ring_environment(ring, block_pos, 2, init_q_states=None)
        qctx = core.build_quotient(rules, 2, 2, env["B"], [0, 1, 2, 3], True)
        qfree = core.build_quotient(rules, 2, 2, core.free_environment(2)["B"], [0, 1, 2, 3], True)
        assert core.verify_coupled_ring(qctx, env)["ok"]
        cctx = core.cost_quotient(qctx, env)
        cfree = core.cost_quotient(qfree, core.free_environment(2))
        vals[pos] = (env["env_state_bits"] + cctx["persistent_bits"] + cctx["transition_bits"] + cctx["initialization_table_bits"],
                     env["env_state_bits"] + cfree["persistent_bits"] + cfree["transition_bits"] + cfree["initialization_table_bits"])
    assert vals[1][0] == 85
    assert min(v[0] for v in vals.values()) == 85
    assert min(v[1] for v in vals.values()) == 93
    assert all(v[1] == 93 for v in vals.values())

    # Homogeneous partition example rule 95 final interior true.
    partitions = [(5, 1), (4, 2), (3, 3), (4, 1, 1), (3, 2, 1), (2, 2, 2)]
    block_region = {}
    for part in partitions:
        total_ctx = 0
        total_free = 0
        for width in part:
            env = core.ring_environment([95] * 6, list(range(width)), 2, init_q_states=None)
            qctx = core.build_quotient(95, width, 2, env["B"], [0], True)
            qfree = core.build_quotient(95, width, 2, core.free_environment(2)["B"], [0], True)
            total_ctx += core.cost_quotient(qctx, env)["persistent_bits"] + core.cost_quotient(qctx, env)["transition_bits"] + core.cost_quotient(qctx, env)["initialization_table_bits"]
            total_free += core.cost_quotient(qfree, core.free_environment(2))["persistent_bits"] + core.cost_quotient(qfree, core.free_environment(2))["transition_bits"] + core.cost_quotient(qfree, core.free_environment(2))["initialization_table_bits"]
        block_region[part] = (total_ctx, total_free)
    assert block_region[(5, 1)] == (26, 33)
    assert block_region[(4, 2)] == (28, 28)
    assert block_region[(3, 3)] == (28, 28)
    assert min(v[0] for v in block_region.values()) == 26
    assert min(v[1] for v in block_region.values()) == 28


def test_committed_results_manifest_and_aggregates(results):
    manifest = json.loads(MANIFEST_PATH.read_text())
    data = RESULTS_PATH.read_bytes()
    assert hashlib.sha256(data).hexdigest() == manifest["files"]["results.json"]["sha256"]
    assert len(data) == manifest["files"]["results.json"]["bytes"]
    assert results["meta"]["seed"] == 20250310
    assert results["meta"]["rules"] == 256

    vg = results["verification_global"]
    assert vg["errors"] == 0
    assert vg["structure_checks"] == vg["quotients_built"]
    assert vg["minimality_pairs_checked"] == vg["minimality_pairs_distinguished"]
    assert vg["coupled_checks"] > 0 and vg["robust_checks"] > 0

    t1 = results["task1_streaming_memory"]
    assert len(t1["sweeps"]) == 36
    for sweep in t1["sweeps"]:
        agg = sweep["summary"]
        assert agg["persistent_bits_ctx_vs_free"]["ctx_gt_free"] == 0
        assert agg["transition_bits_ctx_vs_free"]["ctx_gt_free"] == 0
        assert agg["region_bits_ctx_vs_free"]["ctx_gt_free"] == 0
        assert agg["affine"]["n"] == 16
        assert agg["affine"]["linear_free_matches_free_classes"] == 16
        assert agg["affine"]["linear_ctx_matches_ctx_classes"] == 16
        assert agg["affine"]["ctx_bits_equals_linear_ctx"] == 16
    for mono in t1["environment_monotonicity"]:
        for comp in mono["comparisons"].values():
            assert comp["persistent_bit_violations"] == 0
            assert comp["class_count_violations"] == 0
    pair = t1["exact_pair_quotient_diagnostic"]["by_final"]
    assert pair["False"]["exact_pair_lt_robust"] == 0
    assert pair["True"]["exact_pair_lt_robust"] == 152
    assert pair["True"]["equal"] == 104

    t2 = results["task2_sensor_placement"]
    assert len(t2["sweeps"]) == 3
    sweep_by_cfg = {(s["w"], s["h"], s["N"]): s for s in t2["sweeps"]}
    s223 = sweep_by_cfg[(2, 2, 3)]["summary"]
    assert s223["ctx_min_vs_free_min"] == {"ctx_lt_free": 18, "equal": 238, "ctx_gt_free": 0}
    s234 = sweep_by_cfg[(2, 3, 4)]["summary"]
    assert s234["ctx_min_vs_free_min"] == {"ctx_lt_free": 0, "equal": 256, "ctx_gt_free": 0}
    s325 = sweep_by_cfg[(3, 2, 5)]["summary"]
    assert s325["ctx_min_vs_free_min"] == {"ctx_lt_free": 4, "equal": 252, "ctx_gt_free": 0}
    assert s325["greedy"]["ctx_overlap_suboptimal"] == 2
    for s in t2["sweeps"]:
        assert s["verification"]["errors"] == 0
        p = s["summary"]["preprocessing"]
        assert p["ctx_ring_cell_evals_total"] < p["free_cell_evals_total"]
        assert p["cases_ctx_preproc_lt_free"] == 256
        assert p["cases_ctx_preproc_gt_free"] == 0

    t3 = results["task3_partition_retained_state"]
    modes = t3["retained_state_mode_choice"]["sweeps"]
    for s in modes:
        crit = s["summary"]["criteria"]
        assert crit["total_stored_bits_with_interface"]["winner_counts"] == {"full_on_the_fly": 256}
    first = modes[0]
    assert first["summary"]["criteria"]["persistent_memory_bits"]["winner_counts"] == {
        "contextual_quotient": 86,
        "contextual_quotient+uncontextual_quotient": 170,
    }
    place = t3["heterogeneous_placement_choice"]
    assert place["uniform_seed"]["summary"]["verification_errors"] == 0
    assert place["constant_mixed_seed"]["summary"]["verification_errors"] == 0
    assert place["uniform_seed"]["summary"]["region_memory"]["ctx_breaks_free_tie"] == 2
    assert place["constant_mixed_seed"]["summary"]["region_memory"]["ctx_min_lt_free_min"] == 3
    hp = t3["homogeneous_partition_choice"]["summary"]
    assert hp["block_region_bits"]["argmin_disjoint"] == 2
    assert hp["block_region_bits"]["free_choice_regret_best"]["total_positive_bits"] == 4
    assert hp["total_stored_with_interface"]["ctx_min_lt_free_min"] == 0


def test_claims_ledger_canonical_and_notes_present():
    columns = [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    rows = CLAIMS_PATH.read_text().strip().splitlines()
    assert rows[0].split("\t") == columns
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    ids = set()
    for line in rows[1:]:
        cells = line.split("\t")
        assert len(cells) == len(columns)
        row = dict(zip(columns, cells))
        assert row["id"].startswith("L10-")
        assert row["id"] not in ids
        ids.add(row["id"])
        assert row["status"] in allowed
        assert row["round"] == "3"
        assert "lane-10" in row["owner"]
        for key in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert row[key]
    assert len(ids) >= 6
    text = NOTES_PATH.read_text()
    for needle in (
        "C(R|E)", "persistent", "transition", "preprocessing", "runtime",
        "MPO", "linear observability", "open risks",
    ):
        assert needle.lower() in text.lower()
