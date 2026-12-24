"""Tests for Round-19 lane ``round19_cybernetics``.

Deterministic and exact: load committed results/manifest, verify hashes and
discipline, spot-recompute primitive exact certificates and assert the
declared interactive/feedback, Ashby, good-regulator and memory/adaptation
witnesses.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round19_cybernetics import core as C
from experiments.round19_cybernetics import sections as S
from experiments.round19_cybernetics import run_all as R

REPO = Path(__file__).resolve().parent.parent
BASE = REPO / "experiments" / "round19_cybernetics"
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
CLAIMS_PATH = BASE / "claims.tsv"


def _load():
    return json.loads(RESULTS_PATH.read_text())


def test_manifest_hashes_and_owned_sources():
    manifest = json.loads(MANIFEST_PATH.read_text())
    data = RESULTS_PATH.read_bytes()
    assert manifest["lane"] == "round19_cybernetics"
    assert manifest["owner"] == "round19-cybernetics"
    assert manifest["round"] == 19
    assert manifest["prefix"] == "R19CYB-"
    assert manifest["results_file"] == \
        "experiments/round19_cybernetics/data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(data).hexdigest()
    assert manifest["results_bytes"] == len(data)
    assert manifest["command"] == \
        "python3 -m experiments.round19_cybernetics.run_all"
    assert manifest["test_command"] == \
        "python3 -m pytest -q tests/test_round19_cybernetics.py"
    assert manifest["failed_checks"] == []
    assert manifest["no_floats_no_rng_no_clock_no_sibling_import"] is True
    prefix = "experiments/round19_cybernetics/"
    owned = {
        prefix + "__init__.py", prefix + "core.py", prefix + "sections.py",
        prefix + "run_all.py", prefix + "notes.md", prefix + "claims.tsv",
        "tests/test_round19_cybernetics.py",
    }
    assert set(manifest["source_sha256"]) == owned
    for rel, sha in manifest["source_sha256"].items():
        p = REPO / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, rel


def test_checks_and_no_floats_and_determinism_hash():
    data = _load()
    assert data["check_count"] == len(data["checks"]) == 12
    assert data["failed_checks"] == []
    assert all(c["passed"] for c in data["checks"])
    assert not R.has_float(data)
    recorded = data["determinism"]["payload_sha256_excluding_determinism"]
    copy = dict(data)
    copy.pop("determinism")
    assert C.sha256_ascii(C.canonical_json(copy)) == recorded


def test_claims_prefix_and_count():
    manifest = json.loads(MANIFEST_PATH.read_text())
    lines = [ln for ln in CLAIMS_PATH.read_text().splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    ids = [ln.split("\t")[0] for ln in lines[1:]]
    assert len(ids) == 12
    assert all(i.startswith("R19CYB-") for i in ids)
    assert ids == manifest["claim_ids"]
    assert manifest["claim_count"] == 12
    assert set(manifest["theorem_index"]) == set(ids)


def test_ast_discipline_scan():
    rep = R.ast_discipline_report()
    assert rep and all(d["ok"] for d in rep)
    for d in rep:
        assert d["float_literals"] == 0
        assert d["forbidden_imports"] == []
        assert d["sibling_imports"] == []


def test_sources_and_caps_present():
    data = _load()
    items = data["sources"]["items"]
    assert len(items) == 5
    keys = {it["key"] for it in items}
    assert keys == {"ASHBY1956", "ASHBY1958", "CONANT_ASHBY1970",
                    "KLC1998", "FW1976"}
    for it in items:
        assert it["urls"] or it.get("doi")
        assert it["use"]
        assert it["caveats"]
        assert len(it["quote_sha256_ascii"]) == len(it["quotes"])
        for q, h in zip(it["quotes"], it["quote_sha256_ascii"]):
            assert C.sha256_ascii(q) == h
    assert data["conventions"]["caps"] == S.CAPS
    assert data["one_shot_examples"]["ashby_tight_equality"][
        "column_injective"] is True


def test_one_shot_blockwise_helly_and_ashby():
    helly = S.one_shot_examples()[
        "helly_pairwise_compatible_no_common_action"]
    R_lists = [frozenset(x) for x in helly["demand_lists"]]
    assert all(R_lists[i] & R_lists[j]
               for i in range(3) for j in range(i + 1, 3))
    assert len(set.intersection(*[set(r) for r in R_lists])) == 0
    assert helly["tau"] == 2
    assert helly["full_policy_count"] == 8
    assert helly["admissible_partition_count"] == 4

    # tight table recomputation
    phi_tight = [[0, 3], [1, 2], [2, 0], [3, 1]]
    good = C.good_matrix_from_goal(phi_tight, {0, 1})
    an = C.analyze_demand_lists(C.demand_lists(phi_tight, good), 2)
    scan = C.ashby_strategy_scan(phi_tight, good, 4, 2)
    assert scan["column_injective"] is True
    assert scan["ashby_product_violations"] == 0
    assert an["tau"] == 2 and an["full_policy_count"] == 1
    assert an["min_response_variety"] == 2

    # counterexample to dropping column injectivity
    phi_const = [[0, 0] for _ in range(4)]
    good_c = C.good_matrix_from_goal(phi_const, {0})
    scan_c = C.ashby_strategy_scan(phi_const, good_c, 4, 2)
    assert scan_c["column_injective"] is False
    assert scan_c["min_outcome_variety_over_strategies"] == 1
    assert scan_c["max_v_o_times_used_actions"] == 2
    assert scan_c["max_v_o_times_used_actions"] < 4
    # constant strategy h=(0,0,0,0): V_O=1, V_R_used=1, product 1 < D=4
    assert 1 * 1 < 4

    # restricted actuator: bound holds but no regulator
    phi_act = [[0, 1], [2, 3]]
    good_a = C.good_matrix_from_goal(phi_act, {0})
    R_a = C.demand_lists(phi_act, good_a)
    assert C.column_injective(phi_act, 2, 2) is True
    assert R_a[1] == frozenset()
    assert C.ashby_strategy_scan(phi_act, good_a, 2, 2)[
        "ashby_product_violations"] == 0

    # partial observation: trivial partition fails, discrete works
    phi_po = [[0, 1], [1, 0]]
    good_po = C.good_matrix_from_goal(phi_po, {0})
    R_po = C.demand_lists(phi_po, good_po)
    assert C.blockwise_regulator_condition((0, 0), R_po, 2)[0] is False
    assert C.blockwise_regulator_condition((0, 1), R_po, 2)[0] is True


def test_unrolling_and_belief_certificates():
    data = _load()
    ix = data["interactive_examples"]
    probe = ix["probe_action_dependent_observation"]
    assert probe["open_loop_winning_sequences"] == []
    assert probe["memoryless_winning_policies"] == [[0, 1]]
    assert probe["action_independent_constant_observation"][
        "belief_dp_win"] is False
    assert probe["unrolled_dag"]["all_ok"] is True
    assert probe["unrolled_dag"]["failures"] == []
    assert probe["unrolled_dag"]["acyclic"] is True
    assert probe["unrolled_dag"]["sum_edge_ceil_log2_bits"] == 5
    assert probe["interaction_tree"]["leaves"] == 4
    assert probe["interaction_tree"]["all_leaves_in_target"] is True

    mem = ix["memory_necessity"]
    assert mem["memoryless_winning_count"] == 0
    assert mem["m2_controller_enumeration"]["winning_controllers"] == 24
    assert mem["m2_controller_enumeration"]["total_controllers"] == 256
    assert mem["final_step_safe_sets"]["safe_intersection"] == []
    assert mem["unrolled_dag"]["all_ok"] is True
    assert mem["unrolled_dag"]["sum_edge_ceil_log2_bits"] == 8
    assert mem["interaction_tree"]["leaves"] == 8

    adapt = ix["adaptation_unknown_regime"]
    assert adapt["common_open_loop_sequences"] == []
    assert adapt["common_memoryless_policies"] == []
    assert adapt["common_time_aware_trees"] == [[0, [1, 2]]]
    assert adapt["joint_m2_controller_count"] == 24
    assert adapt["unrolled_dag_theta0"]["all_ok"] is True
    assert adapt["unrolled_dag_theta1"]["all_ok"] is True

    # recompute belief DP on the declared probe frames
    f_dep, f_const = S.probe_frames()
    assert C.BeliefDP(f_dep).initial_report()["win"] is True
    assert C.BeliefDP(f_const).initial_report()["win"] is False
    assert C.enumerate_memoryless_policies(f_dep)["winning_count"] == 1
    assert C.enumerate_memoryless_policies(f_const)["winning_count"] == 0

    f_mem = S.memory_frame()
    assert C.BeliefDP(f_mem).initial_report()["win"] is True
    assert C.enumerate_memoryless_policies(f_mem)["winning_count"] == 0
    assert C.enumerate_fsm_winners(f_mem, 2)["winning_controllers"] == 24


def test_exhaustive_certificates_recompute():
    eq = S.enumerate_one_shot_frame_equivalence()
    assert eq["checks"] == 2224
    assert eq["agree"] == 2224
    assert eq["win_true"] == 704

    inter = S.enumerate_interactive_universe()
    assert inter["frames"] == 4096
    assert inter["open_loop_solvable"] == 2352
    assert inter["memoryless_solvable"] == 2256
    assert inter["full_history_solvable"] == 2352
    assert inter["open_mem_hist_cross_table"] == {
        "111": 2256, "000": 1744, "101": 96}
    assert inter["belief_dp_agrees_with_bruteforce"] == 4096
    assert inter["action_dependent_solvable_with_no_state_only_h_prime"] == 0

    adapt = S.enumerate_adaptation_family_one_shot()
    assert adapt["ordered_distinct_model_pairs"] == 4032
    assert adapt["both_individually_regulable_but_no_common_policy"] == 308
    assert adapt["both_individually_regulable_and_identical_obs_no_common"] == 100


def test_one_shot_universe_ledger_matches_results():
    data = _load()
    u = data["one_shot_universes"]
    assert u["D2_A2_Z2"]["tables"] == 16
    assert u["D2_A2_Z2"]["column_injective_tables"] == 4
    assert u["D2_A2_Z2"]["ashby_violations"] == 0
    assert u["D2_A2_Z2"]["ashby_equalities"] == 12
    assert u["D3_A2_Z3"]["tables"] == 729
    assert u["D3_A2_Z3"]["column_injective_tables"] == 36
    assert u["D3_A2_Z3"][
        "column_injective_all_demand_lists_nonempty"] == 0
    assert u["D3_A2_Z3"]["column_injective_ashby_violations"] == 0
    u33 = u["D3_A3_Z3"]
    assert u33["tables_scanned"] == 19683
    assert u33["column_injective_tables"] == 216
    g0 = u33["goals"]["singleton_0"]
    assert g0["all_demand_lists_nonempty"] == 48
    assert g0["some_empty_demand_list"] == 168
    assert g0["tau_histogram"] == {"3": 48}
    assert g0["admissible_partition_count_histogram"] == {"1": 48}
    assert g0["ashby_violations"] == 0
    g01 = u33["goals"]["size2_01"]
    assert g01["all_demand_lists_nonempty"] == 192
    assert g01["some_empty_demand_list"] == 24
    assert g01["tau_histogram"] == {"2": 192}
    assert g01["admissible_partition_count_histogram"] == {"3": 144, "4": 48}
    assert g01["pairwise_but_no_common_helly_failures"] == 48
    assert g01["ashby_violations"] == 0
