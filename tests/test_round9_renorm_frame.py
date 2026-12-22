"""Tests for round9_renorm_frame: exact frame covariance/non-invariance checks."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_frame import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round9_renorm_frame"


def test_mirror_classification():
    info = core.mirror_classification()
    assert info["symmetric_count"] == 64
    assert info["pair_count"] == 96
    assert len(info["symmetric_rules"]) == 64
    assert info["named"]["60_mirror"] == 102
    assert info["named"]["102_mirror"] == 60
    assert info["named"]["170_mirror"] == 240
    assert info["named"]["90_mirror"] == 90
    assert info["named"]["30_mirror"] == 86


def test_mirror_isomorphism_all_small_blocks():
    # full scan for w=1..4 over all 256 rules
    res = core.mirror_isomorphism_scan(widths=(1, 2, 3, 4))
    assert res["checks"] == 1024
    assert res["fail_count"] == 0
    assert res["quotient_checks"] == 1024
    assert res["quotient_fail_count"] == 0
    assert core.mirror_isomorphism_check(60, 3)


def test_ring_mirror_covariance():
    res = core.check_ring_mirror_covariance(rules=(0, 30, 60, 90, 102, 170, 255), ns=(3, 4, 5))
    assert res["checks"] == 7 * (8 + 16 + 16)
    assert res["fail_count"] == 0


def test_time_origin_shift_invariant_and_stabilization():
    res = core.myhill_nerode_horizon_stabilization(widths=(1, 2, 3))
    assert res["checks"] == 256 * 3
    assert res["fail_count"] == 0
    # explicit finite-horizon equality for a sample
    machine = core.block_transducer(102, 3, 0)
    assert core.horizon_state_count(machine, machine["n_states"]) == core.minimize(machine)["q"]


def test_time_varying_counterexamples():
    tv = core.time_varying_counterexample()
    assert tv["origin_0_q"] == 2
    assert tv["origin_1_q"] == 1
    assert tv["origin_0_signatures"] == [(0, 0), (1, 0)]
    assert tv["origin_1_signatures"] == [(0, 0), (0, 0)]
    ca = core.ca_time_varying_origin_shift(rules=(90, 0), w=3)
    assert ca["phase_q"] == {"0": 8, "1": 4}
    assert ca["phase_machine_q"] == 12


def test_stacked_time_blocking_q_invariance():
    res = core.blocked_invariance_scan(widths=(1, 2, 3), taus=(1, 2, 3))
    assert res["checks"] == 2304
    assert res["fail_count"] == 0
    # witness at a larger tau too
    for rule in (0, 60, 90, 102, 170):
        for w in (2, 3):
            fine = core.block_transducer(rule, w, 0)
            assert core.minimize(core.block_power(fine, 3, stacked=True))["q"] == core.minimize(fine)["q"]


def test_finite_horizon_time_blocking_scaling():
    res = core.finite_horizon_time_block_check(widths=(2, 3), taus=(2, 3), block_horizons=(1, 2))
    assert res["checks"] == 2048
    assert res["fail_count"] == 0
    fine = core.block_transducer(90, 3, 0)
    blocked = core.block_power(fine, 2, stacked=True)
    for k in (1, 2, 3):
        assert core.horizon_state_count(blocked, k) == core.horizon_state_count(fine, 2 * k)


def test_ring_boost_covariance():
    res = core.check_ring_boost_covariance(rules=(0, 30, 60, 90, 102, 170, 255), ns=(5, 7),
                                           vs=(-2, -1, 0, 1, 2), steps=4)
    assert res["checks"] == 7 * 2 * 5 * 3 * 4
    assert res["fail_count"] == 0


def test_boost_standard_rule_classification():
    rules = [core.boosted_standard_rule(r, 1) for r in range(256)]
    assert sum(1 for x in rules if x is not None) == 16
    assert core.boosted_standard_rule(60, 1) == 102
    assert core.boosted_standard_rule(60, 1) == core.mirror_rule(60)
    assert sum(1 for r in range(256) if core.boosted_standard_rule(r, 2) is not None) == 4
    assert sum(1 for r in range(256) if core.boosted_standard_rule(r, 3) is not None) == 2
    assert sum(1 for r in range(256) if core.boosted_standard_rule(r, 0) is not None) == 256
    assert core.boosted_standard_rule(90, 1) is None
    assert core.boosted_standard_rule(60, -1) is None
    assert core.boost_radius(0) == 1
    assert core.boost_radius(1) == 2
    assert core.boost_radius(-2) == 3


def test_rule60_boost_equals_mirror_rule102():
    res = core.check_rule60_boost_equals_102(ns=(5, 6, 7, 8), steps=4)
    assert res["checks"] == 896
    assert res["fail_count"] == 0


def test_fixed_frame_rule60_vs_102_witness():
    w = core.ring_fixed_frame_witness(60, 102)
    assert w == {"n": 3, "config": 1, "y_a": 3, "y_b": 5}
    # boost_{+1} of Rule 60 equals Rule 102 exactly on the ring
    x = 1
    n = 5
    boosted = core.ring_step(60, x, n)
    # after one step the boosted frame config is z_i = y_{i+1}
    z = sum((((boosted >> ((i + 1) % n)) & 1) << i) for i in range(n))
    assert z == core.ring_step(102, x, n)


def test_boost_interface_formula_and_ext_positions():
    assert core.ext_positions(3, 0) == [-1, 3]
    assert core.ext_positions(3, 1) == [3, 4]
    assert core.ext_positions(3, 2) == [3, 4, 5]
    assert core.ext_positions(3, -1) == [-2, -1]
    assert core.ext_positions(3, -2) == [-3, -2, -1]
    for v in (-3, -2, -1, 0, 1, 2, 3):
        machine = core.block_transducer(90, 3, v)
        ext = len(machine["ext_positions"])
        assert ext == (2 if v == 0 else abs(v) + 1)
        assert machine["input_alphabet"] == 1 << ext
        cost = core.cost_vector(core.minimize(machine))
        assert cost["interface_bits_step"] == 4 + max(0, abs(v) - 1)


def test_boost_transducer_matches_lab_moving_window():
    res = core.boost_transducer_simulation_check()
    assert res["checks"] == 3360
    assert res["fail_count"] == 0


def test_boost_changes_minimal_state_count_rule90():
    qs = {v: core.minimize(core.block_transducer(90, 3, v))["q"] for v in (-2, -1, 0, 1, 2)}
    assert qs == {-2: 8, -1: 4, 0: 8, 1: 4, 2: 8}
    # check the exact boosted table in committed results
    res = json.loads((LANE / "data/results.json").read_text())
    table = res["rule90_w3_boost_table"]
    assert {int(k): v["q"] for k, v in table.items()} == qs
    assert table["-1"]["cost"]["transition_entries"] == 16
    assert table["-1"]["cost"]["program_bits"] == 64
    assert table["2"]["cost"]["interface_bits_step"] == 5
    assert res["boost_state_count_scan"]["diff_count"] == 444


def test_decimation_time_blocking_reduces_minimal_states():
    witness = core.decimation_mealy_counterexample()
    assert witness["fine_q"] == 3
    assert witness["stacked_tau2_q"] == 3
    assert witness["decimated_tau2_q"] == 2
    assert witness["fine_classes"] == [0, 1, 2, 1, 1]
    assert witness["decimated_classes"] == [0, 0, 1, 0, 0]
    # CA witness: Rule 90 w=3 tau=2
    fine = core.block_transducer(90, 3, 0)
    dec = core.block_power(fine, 2, stacked=False)
    assert core.minimize(fine)["q"] == 8
    assert core.minimize(dec)["q"] == 4
    # Rule 60 w=3 tau=2 witness
    fine60 = core.block_transducer(60, 3, 0)
    assert core.minimize(fine60)["q"] == 8
    assert core.minimize(core.block_power(fine60, 2, stacked=False))["q"] == 4
    res = json.loads((LANE / "data/results.json").read_text())
    assert res["decimation_reduction_scan"]["reduction_count"] == 46


def test_coarse_grain_commutes_when_pi_constant():
    res = core.check_coarse_grain_commutation_when_constant(widths=(2, 3))
    assert res["checks"] == 2910
    assert res["fail_count"] == 0


def test_coarse_grain_noncommutation_rule0_center():
    w = core.coarse_grain_witness_rule0_w3_center()
    assert w["fine_q"] == 4
    assert w["fine_classes"] == [0, 1, 0, 1, 2, 3, 2, 3]
    assert w["pi_values"] == [0, 0, 1, 1, 0, 0, 1, 1]
    assert w["pi_constant_on_fine_classes"] is False
    assert w["pi_class_witness"]["class"] == 0
    assert w["pi_class_witness"]["first_pi"] != w["pi_class_witness"]["state_pi"]
    assert w["coarse_observed_q"] == 2
    res = json.loads((LANE / "data/results.json").read_text())
    scan = res["coarse_grain_commutation_scan"]
    assert scan["total_cases"] == 4608
    assert scan["nonconstant_count"] == 494
    assert scan["constant_on_classes"] == 4114


def test_observation_monotonicity_and_mirror_port_swap():
    res = core.observation_monotonicity_scan(widths=(2, 3))
    assert res["checks"] == 512
    assert res["fail_count"] == 0
    # g=edge factors through h=identity, so equiv_identity refines equiv_edge and
    # q_min(M_edge) <= q_min(M_identity) (injective state observation has at least as many classes)
    for rule in (0, 60, 90, 102, 170, 255):
        for w in (2, 3):
            full = core.block_transducer(rule, w, 0)
            ident = list(range(1 << w))
            edge = [((x & 1) << 1) | ((x >> (w - 1)) & 1) for x in range(1 << w)]
            q_ident = core.minimize(core.observed_machine(full, ident))["q"]
            q_edge = core.minimize(core.observed_machine(full, edge))["q"]
            assert q_edge <= q_ident
    # mirror swaps observed ports: observed left-cell of R is isomorphic in count to
    # observed right-cell of M(R) at equal width
    for rule in (60, 102, 170, 240):
        w = 3
        left = core.pi_functions(w)["left_cell"]
        right = core.pi_functions(w)["right_cell"]
        q_left_R = core.minimize(core.observed_machine(core.block_transducer(rule, w, 0), left))["q"]
        q_right_MR = core.minimize(core.observed_machine(core.block_transducer(core.mirror_rule(rule), w, 0), right))["q"]
        assert q_left_R == q_right_MR


def test_cost_transformation_rules_match_computed_costs():
    res = core.cost_transformation_check()
    assert res["checks"] == 140
    assert res["fail_count"] == 0
    # concrete Rule 90 w=3 tau=2 cost vector from the declared formulas
    base = core.cost_vector(core.minimize(core.block_transducer(90, 3, 0)))
    blocked = core.cost_after_time_block(base, 2, stacked=True)
    assert blocked == {
        "q": 8,
        "state_bits": 3,
        "input_alphabet_size": 16,
        "input_bits": 4,
        "output_alphabet_size": 16,
        "output_bits": 4,
        "transition_entries": 128,
        "output_entries": 128,
        "program_bits": 896,
        "interface_bits_step": 8,
        "clock_bits": 1,
        "encoder_table_bits": 0,
    }
    # mirror cost equality
    assert core.cost_after_mirror(base) == base
    assert core.cost_after_time_shift(base) == base


def test_frame_scale_table_exact_examples():
    rows = {
        (row["rule"], row["w"], row["frame"], row["tau"]): row
        for row in json.loads((LANE / "data/results.json").read_text())["frame_scale_table"]
    }
    assert len(rows) == 72
    r90_lab = rows[(90, 3, "lab_v0", 1)]["cost"]
    assert rows[(90, 3, "lab_v0", 1)]["q"] == 8
    assert r90_lab["program_bits"] == 160
    assert rows[(90, 3, "boost_v1", 1)]["q"] == 4
    assert rows[(90, 3, "boost_v2", 1)]["cost"]["interface_bits_step"] == 5
    assert rows[(90, 3, "lab_v0", 2)]["cost"]["transition_entries"] == 128
    assert rows[(90, 3, "coarse_center", 1)]["q"] == 4
    assert rows[(90, 3, "coarse_parity", 1)]["q"] == 4
    assert rows[(60, 3, "coarse_center", 1)]["q"] == 4
    assert rows[(60, 3, "coarse_parity", 1)]["q"] == 8


def test_committed_results_and_manifest():
    results_path = LANE / "data/results.json"
    res = json.loads(results_path.read_text())
    assert res["lane"] == "round9_renorm_frame"
    assert res["mirror_classification"]["symmetric_count"] == 64
    assert res["mirror_classification"]["pair_count"] == 96
    assert res["mirror_isomorphism_scan"]["fail_count"] == 0
    assert res["ring_mirror_covariance"]["checks"] == 10240
    assert res["ring_mirror_covariance"]["fail_count"] == 0
    assert res["ring_boost_covariance"]["checks"] == 30720
    assert res["ring_boost_covariance"]["fail_count"] == 0
    assert res["rule60_boost_equals_102"]["checks"] == 896
    assert res["rule60_boost_equals_102"]["fail_count"] == 0
    assert res["boost_transducer_simulation"]["checks"] == 3360
    assert res["blocked_invariance_scan"]["checks"] == 2304
    assert res["finite_horizon_time_block_check"]["checks"] == 2048
    assert res["cost_transformation_check"]["checks"] == 140
    assert res["coarse_grain_commutation_when_constant"]["checks"] == 2910
    assert res["observation_monotonicity_scan"]["checks"] == 512
    assert res["myhill_nerode_horizon_stabilization"]["checks"] == 768
    assert res["total_frame_scale_rows"] == 72
    for key in (
        "mirror_isomorphism_scan",
        "ring_mirror_covariance",
        "ring_boost_covariance",
        "rule60_boost_equals_102",
        "boost_transducer_simulation",
        "blocked_invariance_scan",
        "finite_horizon_time_block_check",
        "cost_transformation_check",
        "coarse_grain_commutation_when_constant",
        "observation_monotonicity_scan",
        "myhill_nerode_horizon_stabilization",
    ):
        assert res[key]["fail_count"] == 0, key

    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round9_renorm_frame"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    sources = manifest["source_sha256"]
    required = [
        "experiments/round9_renorm_frame/__init__.py",
        "experiments/round9_renorm_frame/core.py",
        "experiments/round9_renorm_frame/run_all.py",
        "experiments/round9_renorm_frame/notes.md",
        "experiments/round9_renorm_frame/claims.tsv",
        "tests/test_round9_renorm_frame.py",
    ]
    for rel in required:
        assert rel in sources
        path = ROOT / rel
        assert sources[rel] == hashlib.sha256(path.read_bytes()).hexdigest(), rel


def test_claims_ledger_header_and_owner():
    expected = [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    path = LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == expected
        rows = list(reader)
    assert len(rows) == 15
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids)
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for row in rows:
        assert row["owner"] == "round9-renorm-frame"
        assert row["round"] == "9"
        assert row["status"] in allowed
        assert row["claim"].strip()
        assert row["evidence"].strip()
