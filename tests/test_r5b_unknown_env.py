"""Tests for Round 5B lane 4: unknown/adaptive environments.

Checks the committed results/manifest, exact quotient/cost calibration against
Round 4, exhaustive query-tree and sensor-mask enumeration, separated
accounting identities, both-direction adaptive-vs-robust witnesses, timing
separation T1/T2, minimax-vs-expected tree choice, and the greedy sensor
failure witness.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.context4_use import core as r4_core
from experiments.contextual_use import core as r3_core
from experiments.r5b_unknown_env import analysis, games, instances, model, run_all

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments/r5b_unknown_env"
RESULTS_PATH = EXP / "results.json"
MANIFEST_PATH = EXP / "manifest.json"
CLAIMS_PATH = EXP / "claims.tsv"
NOTES_PATH = EXP / "notes.md"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text())


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _exact(x):
    return x["exact"] if isinstance(x, dict) and "exact" in x else str(x)


# ---------------------------------------------------------------------------
# Manifest, determinism, calibration
# ---------------------------------------------------------------------------


def test_manifest_hashes_match_committed_files(results, manifest):
    assert manifest["command"] == "python3 -m experiments.r5b_unknown_env.run_all"
    assert manifest["seed"] == 20250428
    rec = manifest["results.json"]
    assert rec["bytes"] == RESULTS_PATH.stat().st_size
    assert rec["sha256"] == _sha256(RESULTS_PATH)
    for name, digest in manifest["source_files"].items():
        assert digest == _sha256(EXP / name), name
    assert results["meta"]["command"] == manifest["command"]
    assert results["meta"]["seed"] == manifest["seed"]


def test_calibration_against_round4(results):
    cal = results["calibration_against_round4"]
    assert cal["ok"] is True
    assert cal["count"] == 8
    assert cal["mismatches"] == []
    recheck = run_all.ca_calibration()
    assert recheck["ok"] is True
    assert recheck["count"] == 8


def test_interface_convention():
    K4, K5 = 4, 5
    full = [[0, 1, 2, 3]] * 3
    const = [[2]] * 3
    other = [[0, 1]] * 3
    assert model.schedule_interface_bits(full, K4) == 0
    assert model.schedule_interface_bits(const, K4) == 2
    assert model.schedule_interface_bits(other, K4) == K4 * 3
    assert model.schedule_interface_bits([[0]] * 2, K5) == 3


# ---------------------------------------------------------------------------
# Exact quotient and cost accounting
# ---------------------------------------------------------------------------


def test_abs_bits_quotient_and_cost_formulas():
    reg = instances.abs_bits_region(4)
    assert reg.n_states == 18
    const0 = [[0], [0]]
    q0 = model.build_quotient(reg, const0)
    assert q0["class_counts"] == [2, 2, 1]
    assert q0["persistent_bits"] == 1
    ver0 = model.verify_quotient(reg, const0, q0)
    assert ver0["ok"] is True

    full = [[0, 1, 2, 3], [0, 1, 2, 3]]
    qu = model.build_quotient(reg, full)
    assert qu["class_counts"] == [16, 2, 1]
    assert qu["persistent_bits"] == 4
    veru = model.verify_quotient(reg, full, qu)
    assert veru["ok"] is True

    iface = model.schedule_interface_bits(full, 4)
    c = model.cost_quotient(reg, full, qu, iface)
    assert c["transition_bits"] == c["output_class_bits"] + c["next_class_bits"]
    assert c["active_table_bits"] == (
        c["region_tables_bits"] + c["active_interface_bits"]
    )
    assert c["runtime_stored_bits"] == c["persistent_bits"] + c["active_table_bits"]
    assert c["full_description_bits"] == (
        c["runtime_stored_bits"] + c["all_layer_encoder_bits"]
    )
    assert c["runtime_task_lookups"] == reg.h


def test_ca_quotient_matches_round4_and_rule_counts():
    cases = [
        (1, 3, 3, [0], True, [[0, 1, 2, 3]] * 3, [1, 4, 1, 4]),
        (6, 3, 3, [0], True, [[0, 1, 2, 3]] * 3, [1, 2, 4, 6]),
        (30, 2, 3, [0], False, [[0, 1, 2, 3]] * 3, [1, 4, 4, 1]),
    ]
    for rule, w, h, init, final, B, expected_counts in cases:
        reg = model.ca_region([rule] * w, w, h, init, final)
        q = model.build_quotient(reg, B)
        rq = r4_core.build_quotient(rule, w, h, B, init, final)
        c = model.cost_quotient(reg, B, q, model.schedule_interface_bits(B, 4))
        rc = r4_core.cost_quotient(rq)
        assert q["class_counts"] == expected_counts
        assert q["class_counts"] == rq["class_counts"]
        assert q["persistent_bits"] == rq["persistent_bits"]
        assert c["transition_bits"] == rc["transition_bits"]
        assert c["initialization_table_bits"] == rc["initialization_table_bits"]
        assert c["transition_bits"] + c["initialization_table_bits"] == rc["region_table_bits"]
        assert model.verify_quotient(reg, B, q)["ok"] is True


def test_ca_ring_environment_schedule_metadata():
    fam, meta = instances.family_ca_ring_sensor_partial()
    assert fam.m == 8
    assert len(fam.sensors) == 3
    assert set(meta["ring_interface_table_bits_per_env"].values()) == {120}
    assert all(env.env_state_bits == 3 for env in fam.envs)


# ---------------------------------------------------------------------------
# Exhaustive policy enumeration and accounting identities
# ---------------------------------------------------------------------------


def test_query_tree_enumeration_and_accounting():
    fam, _ = instances.family_abs_four_bit_minimax_expected()
    trees, info = games.enumerate_query_trees(fam)
    assert info["truncated"] is False
    assert info["enumerated"] == 18
    lc = games.LeafCache(fam)
    robust = games.robust_policy(fam, lc)
    root = [t for t in trees if t.is_leaf]
    assert len(root) == 1
    p_root = games.query_tree_policy(fam, lc, root[0])
    for k in [
        "task_persistent_bits_worst",
        "task_active_table_bits_worst",
        "task_runtime_stored_bits_worst",
        "library_total_bits",
        "queries_worst",
        "runtime_total_ops_worst",
    ]:
        assert p_root[k] == robust[k], k
    for tree in trees:
        pol = games.query_tree_policy(fam, lc, tree)
        all_envs = sorted(e for leaf in pol["leaves"] for e in leaf)
        assert all_envs == [fam.envs[e].name for e in range(fam.m)]
        assert pol["query_protocol_bits"] == (
            pol["query_branch_bits"] + pol["query_structure_bits"]
        )
        assert pol["library_total_bits"] == (
            pol["selector_bits"]
            + pol["leaf_persistent_bits_max"]
            + pol["leaf_active_table_bits_sum"]
            + pol["protocol_bits_total"]
        )
        assert pol["runtime_total_ops_worst"] == (
            pol["identification_ops_worst"]
            + pol["runtime_task_lookups"]
            + pol["runtime_selection_lookups"]
        )
        assert pol["verification_ok"] is True


def test_sensor_mask_enumeration_and_accounting():
    fam, _ = instances.family_abs_five_bit_sensor_greedy()
    lc = games.LeafCache(fam)
    pols = games.enumerate_sensor_policies(fam, lc)
    assert len(pols) == 64
    for pol in pols:
        assert pol["sensor_protocol_bits"] == (
            pol["sensor_mask_bits"] + pol["sensor_decoder_bits"]
        )
        assert pol["library_total_bits"] == (
            pol["selector_bits"]
            + pol["leaf_persistent_bits_max"]
            + pol["leaf_active_table_bits_sum"]
            + pol["protocol_bits_total"]
        )
        assert pol["verification_ok"] is True
    # Identical leaf schedules are charged once in library_total_bits.
    fam_eq, _ = instances.family_ca_rule6_task_equivalent()
    lc_eq = games.LeafCache(fam_eq)
    qpol = [p for p in games.enumerate_query_trees(fam_eq)[0] if not p.is_leaf]
    assert qpol
    pol = games.query_tree_policy(fam_eq, lc_eq, qpol[0])
    assert pol["distinct_leaf_schedules"] == 1
    assert pol["leaf_active_table_bits_sum"] < pol["leaf_active_table_bits_sum_unshared"]


def test_robust_accounting_identities(results):
    for inst_name, res in results["instances"].items():
        rob = res["robust"]
        assert rob["library_total_bits"] == rob["task_runtime_stored_bits_worst"], inst_name
        assert rob["queries_worst"] == 0
        assert rob["sensor_count"] == 0
        assert rob["selector_bits"] == 0
        assert rob["verification_ok"] is True
        assert res["verification"]["leaf_structure_and_minimality_ok"] is True
        assert res["verification"]["leaf_rollout_errors"] == 0


def test_global_verification_totals(results):
    v = results["verification_global"]
    assert v["instances"] == 9
    assert v["leaf_structure_and_minimality_ok"] is True
    assert v["leaf_minimality_pairs_checked"] == v["leaf_minimality_pairs_distinguished"]
    assert v["leaf_minimality_pairs_checked"] > 1000
    assert v["leaf_rollout_checks"] > 4000
    assert v["leaf_rollout_errors"] == 0
    assert v["query_enumeration_truncated"] is False
    assert v["belief_adaptive_all_ok"] is True


# ---------------------------------------------------------------------------
# Witnesses: adaptive vs robust in both directions
# ---------------------------------------------------------------------------


def test_abs4_adaptive_vs_robust_witness(results):
    w = results["witnesses"]["abs4_adaptive_vs_robust"]
    assert w["robust"] == {
        "persistent": 4,
        "active_table": 146,
        "library": 150,
        "queries": 0,
        "runtime_ops": 2,
    }
    q = w["query_min_library"]
    assert q["persistent"] == 3
    assert q["active_table"] == 54
    assert q["library"] == 123
    assert q["queries"] == 1
    assert q["runtime_ops"] == 4
    assert w["adaptive_storage_better"] is True
    assert w["robust_runtime_better"] is True
    pf = results["witnesses"]["abs4_partial_vs_full_query"]
    assert pf["partial_library"] == 123
    assert pf["full_library"] == 129
    assert pf["full_active_worst"] == 24
    assert pf["partial_active_worst"] == 54
    assert pf["partial_library_better"] is True
    assert pf["full_active_better"] is True
    sq = results["witnesses"]["abs4_sensor_vs_query"]
    assert sq["sensor_best_library"] == 110
    assert sq["query_best_library"] == 123
    assert sq["sensor_count"] == 2
    assert sq["query_count"] == 1
    assert sq["sensor_runtime_ops"] == 5
    assert sq["query_runtime_ops"] == 4


def test_abs4_full_query_policy_identity(results):
    pol = results["instances"]["abs_four_bit_uniform"]["query_game"][
        "best_by_objective"
    ]["min_active_informative_query"]
    assert pol["leaf_count"] == 4
    assert pol["queries_worst"] == 1
    assert pol["task_persistent_bits_worst"] == 3
    assert pol["task_active_table_bits_worst"] == 24
    assert pol["library_total_bits"] == 129
    assert pol["query_tree"]["query"] == "q_full"
    assert pol["runtime_total_ops_worst"] == 4


def test_abs2_robust_wins_library_adaptive_wins_active(results):
    w = results["witnesses"]["abs2_robust_vs_adaptive"]
    assert w["robust_library"] == 24
    assert w["query_full_library"] == 32
    assert w["sensor_full_library"] == 27
    assert w["robust_active"] == 22
    assert w["query_full_active"] == 11
    assert w["sensor_full_active"] == 11
    assert w["robust_persistent"] == 2
    assert w["query_full_persistent"] == 2
    assert w["robust_library_smaller_than_query"] is True
    assert w["robust_library_smaller_than_sensor"] is True
    assert w["adaptive_active_smaller"] is True


def test_ca_constant_rule6_and_rule1_witnesses(results):
    r6 = results["witnesses"]["ca_rule6_constant_unknown"]
    assert r6["robust"]["persistent"] == 3
    assert r6["robust"]["active_table"] == 100
    assert r6["robust"]["library"] == 103
    assert r6["query_full_min_library"]["persistent"] == 2
    assert r6["query_full_min_library"]["active_table"] == 11
    assert r6["query_full_min_library"]["library"] == 76
    assert r6["query_partial_min_library"]["library"] == 61
    assert r6["query_partial_min_library"]["active_table"] == 26
    assert _exact(r6["query_partial_min_library"]["expected_persistent"]) == "3/2"
    assert r6["sensor_min_library"]["mask"] == ["R_bit"]
    assert r6["sensor_min_library"]["library"] == 53
    assert r6["adaptive_beats_robust_library"] is True
    assert r6["partial_beats_full_library"] is True
    assert r6["belief_adaptive_online"]["persistent"] == 2
    assert r6["belief_adaptive_online"]["active_table"] == 59
    assert r6["belief_adaptive_online"]["library"] == 61
    assert r6["belief_adaptive_online"]["dominates_robust_library"] is True
    assert r6["belief_adaptive_online"]["queries"] == 0
    assert r6["belief_adaptive_online"]["runtime_ops"] == 3
    assert r6["belief_adaptive_online"]["verification_ok"] is True
    assert r6["full_state_baseline"]["persistent_bits"] == 3
    assert r6["full_state_baseline"]["runtime_task_cell_evals"] == 9

    r1 = results["witnesses"]["ca_rule1_constant_unknown"]
    assert r1["robust"]["persistent"] == 2
    assert r1["robust"]["active_table"] == 40
    assert r1["robust"]["library"] == 42
    assert r1["query_full_min_library"]["active_table"] == 11
    assert r1["query_full_min_library"]["library"] == 76
    assert r1["query_partial_min_library"]["library"] == 74
    assert r1["query_partial_min_library"]["active_table"] == 30
    assert r1["sensor_min_library"]["mask"] == ["L_bit", "R_bit"]
    assert r1["sensor_min_library"]["library"] == 56
    assert r1["robust_beats_adaptive_library"] is True
    assert r1["adaptive_beats_robust_library"] is False
    assert r1["partial_beats_full_library"] is True
    assert r1["belief_adaptive_online"]["active_table"] == 62
    assert r1["belief_adaptive_online"]["library"] == 64
    assert r1["belief_adaptive_online"]["dominates_robust_library"] is False


def test_task_equivalent_zero_value_of_information(results):
    w = results["witnesses"]["task_equivalent_zero_voi"]
    assert w["robust_library"] == 11
    assert w["robust_persistent"] == 0
    assert w["robust_active"] == 11
    assert w["query_split_library"] == 20
    assert w["query_split_persistent"] == 1
    assert w["query_split_active"] == 11
    assert w["query_split_queries"] == 1
    assert w["sensor_split_library"] == 15
    assert w["sensor_split_persistent"] == 1
    assert w["robust_dominates_nonempty_sensor"] is True
    assert w["belief_T2_ties_robust"] is True
    assert w["belief_adaptive_T2"]["persistent"] == 0
    assert w["belief_adaptive_T2"]["active_table"] == 11
    assert w["belief_adaptive_T2"]["library"] == 11
    assert w["belief_adaptive_T2"]["verification_ok"] is True


def test_observational_indistinguishability_timing_separation(results):
    w = results["witnesses"]["observational_indistinguishability"]
    assert w["clairvoyant_T0_persistent_worst"] == 0
    assert w["clairvoyant_T0_active_worst"] == 11
    assert w["robust_persistent"] == 3
    assert w["robust_active"] == 78
    assert w["robust_library"] == 81
    assert w["T1_only_query_policy_leaves"] == [["const0", "const1"]]
    assert w["T1_only_query_policy_library"] == 81
    assert w["T1_robust_dominates_all_nonempty_sensors"] is True
    assert w["T1_clairvoyant_gap_unattainable"] is True
    for rec in w["T1_sensor_mask_libraries"]:
        if rec["count"] > 0:
            assert rec["library"] == 83
            assert rec["leaf_count"] == 1
            assert rec["persistent"] == 3
            assert rec["active"] == 78
    t2 = w["T2_online_belief_policy"]
    assert t2["persistent"] == 1
    assert t2["active_table"] == 26
    assert t2["library"] == 27
    assert t2["queries"] == 0
    assert t2["runtime_ops"] == 3
    assert t2["verification_ok"] is True
    assert w["T2_online_beats_robust"] is True


def test_minimax_vs_expected_tree_divergence(results):
    w = results["witnesses"]["minimax_vs_expected_tree"]
    assert w["divergent_policies"] is True
    assert w["minimax_policy_tree"]["query"] == "q_bal1"
    assert w["expected_policy_tree"]["query"] == "q_unbal"
    assert w["minimax_queries_worst"] == 2
    assert _exact(w["minimax_queries_expected"]) == "2"
    assert w["expected_queries_worst"] == 3
    assert _exact(w["expected_queries_expected"]) == "4/3"
    assert w["minimax_active_worst"] == 24
    assert _exact(w["expected_active_expected"]) == "24"
    assert w["identical_active_worst"] is True
    assert w["minimax_prefers_lower_worst_queries"] is True
    assert w["expected_prefers_lower_expected_queries"] is True


def test_greedy_sensor_failure(results):
    w = results["witnesses"]["sensor_greedy_failure"]
    g = w["greedy_full_id"]
    assert g["greedy_sensor_count"] == 3
    assert g["exact_min_full_id_sensor_count"] == 2
    assert g["greedy_observation_bits"] == 6
    assert g["exact_min_observation_bits_given_min_count"] == 4
    assert g["count_suboptimal"] is True
    assert g["observation_bits_suboptimal"] is True
    assert g["greedy_mask"] == ["sA", "sB", "sC"]
    ga = w["greedy_active_table"]
    assert ga["greedy_active_table_worst"] == 41
    assert ga["exact_min_active_table_worst"] == 41
    assert ga["greedy_sensor_count"] == 3
    assert ga["exact_best_active_sensor_count"] == 2
    assert ga["sensor_count_suboptimal_at_tie"] is True
    gl = w["greedy_library"]
    assert gl["greedy_library_total_bits"] == 229
    assert gl["exact_min_library_total_bits"] == 229
    exact = w["exact_min_full_id_policy"]
    assert exact["mask"] == ["sB", "sC"]
    assert exact["sensor_count"] == 2
    assert exact["library"] == 230
    assert exact["active_table"] == 41


def test_ring_sensor_partial_identification(results):
    w = results["witnesses"]["ring_sensor_partial_identification"]
    assert w["robust"] == {"persistent": 2, "active_table": 58, "library": 60}
    assert _exact(w["clairvoyant"]["active_table_expected"]) == "53/4"
    assert w["clairvoyant"]["persistent"] == 0
    best = w["best_sensor"]
    assert best["mask"] == ["cell2_t0"]
    assert best["sensor_count"] == 1
    assert best["persistent"] == 3
    assert best["active_table"] == 30
    assert best["library"] == 56
    full = w["full_id_sensor"]
    assert full["sensor_count"] == 3
    assert full["leaves"] == [[f"q{q}"] for q in range(8)]
    assert full["library"] == 122
    assert full["active_table"] == 14
    assert full["persistent"] == 3
    assert w["partial_beats_robust_library"] is True
    assert w["partial_beats_full_library"] is True
    assert w["robust_beats_best_sensor_persistent"] is True


def test_belief_adaptive_all_instances_verified(results):
    for name, res in results["instances"].items():
        b = res["belief_adaptive"]
        assert b["verification_ok"] is True, name
        assert b["verification_rollout_checks"] > 0, name
        assert b["queries_worst"] == 0
        assert b["sensor_count"] == 0
        assert b["selector_bits"] == 0
        assert b["library_total_bits"] == b["runtime_stored_bits"]
    # Constructive policy wins on rule6 constant and timing witness, loses on
    # rule1 constant, abstract 4-bit and ring.
    dom = {
        "ca_rule6_constant_unknown": True,
        "ca_rule6_uninformative_observations": True,
        "ca_rule1_constant_unknown": False,
        "abs_four_bit_uniform": False,
        "ca_ring_rule1_N5_w2_h2_sensor": False,
    }
    for inst, expected in dom.items():
        b = results["instances"][inst]["belief_adaptive"]
        rob = results["instances"][inst]["robust"]
        is_better = b["library_total_bits"] < rob["library_total_bits"]
        assert is_better is expected, inst


def test_expected_values_exact_rationals(results):
    w = results["witnesses"]
    assert _exact(w["minimax_vs_expected_tree"]["expected_queries_expected"]) == "4/3"
    assert _exact(
        w["ring_sensor_partial_identification"]["clairvoyant"]["active_table_expected"]
    ) == "53/4"
    assert _exact(
        w["ca_rule6_constant_unknown"]["query_partial_min_library"]["expected_persistent"]
    ) == "3/2"


# ---------------------------------------------------------------------------
# Ledger and notes
# ---------------------------------------------------------------------------


def test_claims_and_notes_present_and_wellformed():
    assert NOTES_PATH.exists()
    text = NOTES_PATH.read_text()
    for section in [
        "Model, interface, timing, and cost units",
        "Elementary lemmas",
        "Exact instance results",
        "Witnesses and counterexamples",
        "Negative results, scope limits, and open risks",
    ]:
        assert section in text
    lines = CLAIMS_PATH.read_text().strip().splitlines()
    header = lines[0].split("\t")
    assert header == [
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
    assert len(lines) >= 11
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    ids = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].startswith("L4R5B-")
        assert cols[0] not in ids
        ids.add(cols[0])
        assert cols[2] in allowed
        assert cols[7] == "worker-r5b-l4"
        assert cols[8] == "5B"
    assert "L4R5B-01" in ids and "L4R5B-10" in ids
