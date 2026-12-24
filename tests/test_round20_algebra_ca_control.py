"""Tests for Round-20 lane ``round20_algebra_ca_control`` (prefix R20ACC-)."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

from experiments.round20_algebra_ca_control import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_algebra_ca_control"


def _load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _assert_json_exact(obj, path="root"):
    if isinstance(obj, float):
        raise AssertionError(f"float found at {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _assert_json_exact(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_json_exact(v, f"{path}[{i}]")


def test_results_schema_and_no_floats():
    results = _load_results()
    assert results["lane"] == "round20_algebra_ca_control"
    assert results["prefix"] == "R20ACC-"
    assert results["round"] == 20
    assert results["summary"]["check_count"] == 10
    assert results["summary"]["check_failures"] == 0
    assert results["summary"]["failed_checks"] == []
    _assert_json_exact(results)
    for name in results["summary"]["check_names"]:
        assert results["checks"][name]["check_ok"] is True
    assert results["parameters"]["no_floating_point"] is True
    assert results["parameters"]["no_randomness"] is True
    assert results["parameters"]["no_sibling_imports"] is True


def test_manifest_hashes_and_source_coverage():
    manifest = _load_manifest()
    results_path = LANE_DIR / "data" / "results.json"
    blob = results_path.read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert manifest["results_bytes"] == len(blob)
    src = manifest["source_sha256"]
    expected = [
        "experiments/round20_algebra_ca_control/__init__.py",
        "experiments/round20_algebra_ca_control/core.py",
        "experiments/round20_algebra_ca_control/sections.py",
        "experiments/round20_algebra_ca_control/run_all.py",
        "experiments/round20_algebra_ca_control/notes.md",
        "experiments/round20_algebra_ca_control/claims.tsv",
        "tests/test_round20_algebra_ca_control.py",
    ]
    for rel in expected:
        assert rel in src, rel
        assert src[rel] == hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert manifest["check_count"] == 10
    assert manifest["claim_count"] == 12


def test_claims_tsv_shape():
    text = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert text[0].split("\t") == [
        "id", "claim", "status", "evidence", "source",
        "assumptions", "strongest_objection", "owner", "round",
    ]
    rows = [ln for ln in text[1:] if ln.strip()]
    assert len(rows) == 12
    allowed = {"proved", "independently reproduced", "conjectural", "refuted", "open"}
    ids = []
    for ln in rows:
        cols = ln.split("\t")
        assert len(cols) == 9, (len(cols), ln[:100])
        assert cols[0].startswith("R20ACC-")
        assert cols[2] in allowed
        assert cols[7] == "round20-algebra-ca-control"
        assert cols[8] == "20"
        ids.append(cols[0])
    assert ids[0] == "R20ACC-01"
    assert len(set(ids)) == len(ids)


def test_deterministic_results_rebuild():
    results = _load_results()
    rebuilt = run_all.build_results()
    blob_new = (json.dumps(rebuilt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    blob_old = (LANE_DIR / "data" / "results.json").read_bytes()
    assert blob_new == blob_old


def test_no_forbidden_imports_or_float_literals():
    banned = ("numpy", "scipy", "random", "time", "datetime", "secrets",
              "statistics", "decimal", "sympy", "math", "__import__")
    for name in ["core.py", "sections.py", "run_all.py"]:
        text = (LANE_DIR / name).read_text(encoding="utf-8")
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {name}")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    low = alias.name.lower()
                    for bad in banned:
                        assert bad not in low, (name, alias.name)
                    assert not any(x in low for x in ("round17", "round18", "round19"))
            if isinstance(node, ast.ImportFrom):
                mod = (node.module or "").lower()
                for bad in banned:
                    assert bad not in mod, (name, node.module)
                assert not any(x in mod for x in ("round17", "round18", "round19"))
                for alias in node.names:
                    assert alias.name.lower() not in banned, (name, alias.name)


def test_provenance_and_caps_declared():
    res = _load_results()["checks"]["provenance_scope_and_model"]
    ids = {x["id"] for x in res["prior_committed_text"]}
    assert {"R19ALG-02..08", "R19CA-05..08", "R19CYB-02..09",
            "R19RES-02..09", "R19MANA-07"}.issubset(ids)
    cap = _load_results()["parameters"]["caps"]
    assert cap["linear_factorization_F2_pairs"].startswith("all 16")
    assert cap["F2_subspace_quadruples"].startswith("all 5^4=625")
    assert cap["note"].startswith("all bounded checks")


def test_linear_dictionary_and_and_witness():
    res = _load_results()["checks"]["linear_dictionary_and_losses"]
    assert res["factorization_F2"]["pairs_checked"] == 320
    assert res["factorization_F2"]["mismatch_count"] == 0
    beh = res["behavior_dictionary"]
    assert beh["AND"]["class_count"] == 2
    assert beh["AND"]["fiber_sizes"] == [1, 3]
    assert beh["AND"]["is_coset_partition"] is False
    assert beh["AND"]["min_linear_boundary_rank"] == 2
    assert beh["XOR"]["min_linear_boundary_rank"] == 1
    # direct recomputation
    assert core.period_subspace_dim([0, 0, 0, 1], "F2", 2) == 0
    assert core.period_subspace_dim([0, 1, 1, 0], "F2", 2) == 1
    assert core.is_coset_partition_f2([0, 0, 0, 1], 2) is False
    assert res["witness_log_submodularity"]["violations"] > 0
    assert res["raw_class_count_witness"]["raw_additive_violations"] > 0
    assert res["partition_lattice_nonmodular"]["modular_equality_in_class_count_product"] is False
    assert res["subspace_lattice_modular"]["modular_equality"] is True


def test_ingleton_witness_and_u24():
    res = _load_results()["checks"]["representability_and_ingleton"]
    assert res["F2_subspace_quadruples"]["checked"] == 625
    assert res["F2_subspace_quadruples"]["ingleton_violations"] == 0
    w = res["entropic_ingleton_witness"]
    assert w["ingleton_lhs_product"] == 2592
    assert w["ingleton_rhs_product"] == 2500
    assert w["ingleton_violated"] is True
    assert w["class_count_cost_submodular"] is False
    u = res["U_2_4_field_dependence"]
    assert u["F2_representable_count"] == 0
    assert u["F3_representable"] is True and u["Q_representable"] is True
    assert u["field_dependent"] is True
    # direct recomputation of the witness counts
    p0 = [0, 0, 0, 0, 1, 0, 2, 3]
    p1 = [0, 1, 0, 1, 2, 1, 1, 2]
    p2 = [0, 0, 0, 1, 2, 0, 1, 2]
    p3 = [0, 1, 0, 1, 0, 0, 0, 2]
    counts = core.joint_class_counts([p0, p1, p2, p3], 8)
    assert core.ingleton_product(counts) == (2592, 2500)


def test_tensor_restriction_graph_partition():
    res = _load_results()["checks"]["tensor_restriction_graph_partition"]
    for name in ["AND", "XOR", "identity", "constant", "three_class"]:
        assert res["partition_graph_flatten_rank_equals_class_count"][name]["equal"] is True
    gs = res["graph_state_cut_rank"]
    assert gs["checks"] == 76 and gs["mismatch_count"] == 0
    lr = res["local_restriction"]
    assert lr["projection_leg0"]["all_non_increasing"] is True
    assert lr["projection_leg0"]["strict_drop_masks"] == [1, 2, 3, 4, 5, 6]
    assert lr["invertible_shear_leg0"]["preserves_all_cuts"] is True
    np_ = res["flattening_profile_nonpolymatroid"]
    assert np_["raw_submodularity_violations"] > 0
    assert np_["interior_submodularity_violations"] > 0
    # direct recomputation of graph-state cut rank on K3
    adj = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    T = core.graph_state_tensor(adj)
    assert core.rank(core.flatten_tensor(T, [2, 2, 2], [0], "Q"), "Q") == 2 ** core.gf2_submatrix_rank(adj, [0], [1, 2])


def test_rule150_support_and_layout():
    res = _load_results()["checks"]["rule150_support_and_layout"]
    assert res["transfer_ring_mismatch_count"] == 0
    assert res["layout_row_count"] == 38
    assert res["layout_coordinate_failures"] == 0
    assert res["pair_uncertainty"]["violations"] == 0
    assert res["pair_uncertainty"]["checks"] == 816
    rows = {r["n"]: r for r in res["layout_rows"]}
    assert rows[4]["P_equals_Q"] is True
    assert rows[5]["R_circ_Q"] == rows[5]["R_circ_P"] == 1
    assert rows[7]["R_circ_Q"] == 2 and rows[7]["R_circ_P"] == 1
    assert rows[37]["layout_gap_rho_minus_Lambda"] == 6
    # direct recomputation
    for n in [5, 7, 20]:
        P = core.rule150_mask(n)
        Q = core.closed_form_Q_mask(n)
        assert core.ring_mul(P, Q, n) == 1
        k = (n - 1) // 3
        assert core.weight(Q) == 2 * k + 1
        assert core.min_decimation_radius(Q, n) == k
        assert core.min_decimation_span_radius(Q, n) == k
        assert core.cyclic_radius(Q, n) == (n - 1) // 2


def test_rule150_word_metric_endpoints():
    res = _load_results()["checks"]["rule150_word_metric_endpoints"]
    assert res["order_row_count"] == 27
    assert res["BFS_mismatch_count"] == 0
    assert len(res["BFS_rows"]) == 24
    assert res["equality_even"] == [4, 8, 16, 32]
    assert res["equality_odd"] == [5]
    assert res["max_certified_ratio"] == {"n": 37, "ratio_num": 14563, "ratio_den": 9}
    endpoint = res["corrected_endpoint_statement"]
    assert endpoint["inverse_pair_gap"] == (
        "D1(P_n^{-j})-D1(P_n^j) = ((-j) mod d_n)-j = 0 for j=0, "
        "and d_n-2j for 0<j<d_n")
    # j=0 endpoint explicitly correct: P_n^0=I and D1(I)=0
    assert "j=0" in endpoint["inverse_pair_gap"] and "d_n-2j for 0<j<d_n" in endpoint["inverse_pair_gap"]
    rows = {r["n"]: r for r in res["order_rows"]}
    assert rows[5]["order_d_n"] == 3 and rows[5]["D1_Q"] == 2
    assert rows[7]["order_d_n"] == 7 and rows[7]["D1_Q"] == 6
    assert rows[8]["order_d_n"] == 4 and rows[8]["D1_Q"] == 3
    assert rows[37]["order_d_n"] == 29127 and rows[37]["D1_Q"] == 29126
    assert rows[7]["diameter"] == (7 - 1) + 7 // 2
    # direct recomputation of endpoints and BFS on a small group
    d, bad, capped = core.rule150_order(7, cap=1000)
    assert (d, bad, capped) == (7, None, False)
    dist = core.bfs_word_metric(7, 1000)
    assert len(dist) == 7 * 7
    P = core.rule150_mask(7)
    Q = core.closed_form_Q_mask(7)
    assert dist[P] == 1 and dist[Q] == 6
    assert dist[core.ring_mul(1, core.ring_pow(P, 3, 7), 7)] == 3
    assert core.ring_pow(P, 3, 7) != Q
    assert core.ring_pow(P, 6, 7) == Q


def test_interactive_unrolling_and_scope():
    res = _load_results()["checks"]["interactive_unrolling"]
    probe = res["probe"]
    assert probe["open_loop"]["wins"] == 0
    assert probe["memoryless"]["wins"] == 1
    assert probe["unrolled_dag"]["failure_count"] == 0
    assert probe["unrolled_dag"]["sum_class_counts"] == 18
    assert probe["interaction_tree"] == {
        "nodes": 7, "leaves": 4, "accepted": 4,
        "distinct_observation_histories": 3, "all_leaves_accepted": True,
    }
    mem = res["memory"]
    assert mem["memoryless"]["wins"] == 0 and mem["two_state"]["wins"] == 24
    assert mem["full_observation_history_policies"] == {
        "history_count": 7, "total": 128, "wins": 16}
    assert mem["memory_lower_bound"]["intersection_empty"] is True
    assert mem["memory_lower_bound"]["minimal_controller_memory"] == 2
    assert mem["unrolled_dag"]["sum_class_counts"] == 26
    assert mem["unrolled_dag"]["failure_count"] == 0
    ad = res["adaptation"]
    assert ad["joint_open_loop"]["common_wins"] == 0
    assert ad["joint_memoryless"]["wins"] == 0
    assert ad["joint_two_state"]["wins"] == 24
    assert ad["joint_history_policies"]["wins"] == 1
    assert ad["unrolled_dag_model0"]["sum_class_counts"] == 15
    assert ad["unrolled_dag_model1"]["sum_class_counts"] == 15


def test_ashby_and_good_regulator_scope():
    res = _load_results()["checks"]["ashby_good_regulator_scope"]
    d2 = res["one_shot_D2"]
    assert d2["tables"] == 16 and d2["column_injective_tables"] == 4
    assert d2["strategy_cases"] == 64 and d2["violations"] == 0 and d2["equalities"] == 12
    d3 = res["one_shot_D3_column_injective"]
    assert d3["singleton_goal"]["regulable"] == 48
    assert d3["singleton_goal"]["violations"] == 0
    assert d3["size2_goal"]["regulable"] == 192
    assert d3["size2_goal"]["violations"] == 0
    assert d3["size2_goal"]["helly_tables"] == 48
    helly = res["helly_obstruction"]
    assert helly["pairwise_compatible"] is True
    assert helly["triple_intersection_empty"] is True
    assert helly["hitting_number"] == 2
    assert helly["admissible_partition_count"]["admissible_count"] == 4
    tight = res["tight_equality_witness"]
    assert tight["good_policy_count"] == 1
    assert tight["hitting_number"] == 2
    assert tight["violations"] == 0
    fw = res["failure_witnesses"]
    assert fw["constant_table"]["column_injective"] is False
    assert fw["restricted_actuator"]["no_good_regulator"] is True
    assert fw["partial_observation"]["trivial_partition_admissible"] is False
    # direct recomputation
    phi = [[0, 3], [1, 2], [2, 0], [3, 1]]
    scan = core.ashby_scan(phi, 4, 2, [0, 1])
    assert scan["violations"] == 0 and scan["good_policy_count"] == 1
    assert core.hitting_number([[0, 1], [1, 2], [0, 2]], 3) == 2


def test_resource_planar_interface_tradeoffs():
    res = _load_results()["checks"]["resource_planar_interface_tradeoffs"]
    rows = {r["M"]: r for r in res["base_q6_region"]}
    assert rows[6]["min_active_edges"] == 1 and rows[6]["min_comm_product"] == 6
    assert rows[3]["min_active_edges"] == 2 and rows[3]["min_sum_classes"] == 5
    assert rows[2]["min_active_edges"] == 3 and rows[2]["min_comm_product"] == 8
    assert rows[2]["extra_bit_ratio_num"] == 4 and rows[2]["extra_bit_ratio_den"] == 3
    mem = {r["k"]: r for r in res["memory_under_locality_q6_h2"]}
    assert mem[3]["total_comm_product"] == 64
    assert mem[3]["extra_bit_ratio_num"] == 16 and mem[3]["extra_bit_ratio_den"] == 9
    assert res["cap_k2_M2_infeasible"] is True
    gap = res["interface_organization_gap"]
    assert gap["global_min_classes"] == 4 and gap["decoupled_local_bound_classes"] == 2
    assert gap["gap_classes"] == 2 and gap["gap_exact_bits"] == 1
    assert gap["capacity_enumeration"]["3"]["feasible_count"] == 0
    assert gap["capacity_enumeration"]["4"]["feasible_count"] == 1
    nc = res["noncanonicity_under_restricted_ops"]
    assert nc["f_sufficient"] and nc["g_sufficient"]
    assert not nc["f_refines_g"] and not nc["g_refines_f"]
    assert nc["target_in_allowed_set"] is False
    assert res["serial_composition"]["naive_additive_condition_holds"] is False
    assert res["direct_sum"]["log_additivity_holds"] is False
    # direct recomputation
    assert core.factor_optima(6, 2)["min_comm_product"] == 8
    parts = core.set_partitions(4)
    feasible = [p for p in parts if core.class_count(p) <= 4
                and core.partition_refines(p, [(x >> 1) & 1 for x in range(4)])
                and core.partition_refines(p, [x & 1 for x in range(4)])]
    assert len(feasible) == 1


def test_bounded_certificates_and_open():
    res = _load_results()["checks"]["bounded_certificates_and_open"]
    assert res["status_counts"]["proved"] >= 6
    assert len(res["honest_negatives"]) >= 7
    assert len(res["open_problems"]) >= 5
    assert len(res["refuted_naive_claims"]) >= 6
    assert any("odd-n" in x for x in res["open_problems"])
    assert any("no all-n" in x or "no unproved" in x
               for x in _load_results()["checks"]["rule150_word_metric_endpoints"]
               ["all_n_proof_status"]["open"])
