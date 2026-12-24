"""Exact assertions for lane ``round19_resource`` (R19RES-)."""

import hashlib
import json
import os

import pytest

from experiments.round19_resource import core as C
from experiments.round19_resource import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round19_resource")
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")


@pytest.fixture(scope="module")
def results():
    assert os.path.exists(RESULTS), "run the lane runner first"
    with open(RESULTS, "r", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def manifest():
    with open(MANIFEST, "r", encoding="utf-8") as fh:
        return json.load(fh)


def test_partitions_meet_and_refinement():
    assert len(C.partitions(4)) == 15
    discrete = tuple(range(4))
    const = (0, 0, 0, 0)
    assert C.refines(discrete, const)
    assert not C.refines(const, discrete)
    assert C.nclasses(C.meet_many([const, const])) == 1
    assert C.nclasses(C.meet_many([(0, 1, 0, 1), (0, 0, 1, 1)])) == 4
    assert C.nclasses(C.meet_many([(0, 1, 0, 1), (0, 0, 0, 0)])) == 2


def test_exact_integer_optimizers():
    assert C.ceil_root(6, 2) == 3
    assert C.ceil_root(6, 3) == 2
    assert C.ceil_root(5, 2) == 3
    assert C.min_product_cap(6, 2) == 8
    assert C.min_product_cap(6, 3) == 6
    assert C.min_product_cap(12, 4) == 12
    assert C.min_sum_cap(6, 2) == 6
    assert C.min_sum_cap(6, 3) == 5
    assert C.min_sum_k(6, 3, 2, 2) == 6
    assert C.min_prod_k(6, 3, 2, 2) == 8
    assert C.min_active_edges(6, 2) == 3
    assert C.log2_block(8)["exact_int_bits"] == 3
    assert C.log2_block(6)["floor"] == 2 and C.log2_block(6)["ceil"] == 3
    assert C.log2_ratio_extra(6, 8)["ratio"] == "4/3"


def test_cut_interface_bound_on_star2():
    G = S.star_topology(2)
    res = C.enumerate_realizations(G, (0, 1, 2, 3), 4)
    cc = C.cut_bound_check(res, G, ["e1", "e2"], 4)
    assert cc["ok"]
    assert cc["lb_max_classes"] == 2
    assert cc["lb_cut_sum"] == 4
    vectors = [C.vector_dict(v) for v in res.vectors]
    assert min(v["max_classes"] for v in vectors) == 2
    assert min(v["comm_product"] for v in vectors) == 4
    assert min(v["sum_classes"] for v in vectors) == 4


def test_bounds_section_values(results):
    b = results["bounds"]
    assert b["all_enumerations_ok"]
    assert b["const_behavior_zero_ok"]
    assert b["q_invariance_ok"]
    rows = {r["topology"] + ":" + r["behavior"]: r
            for r in b["enumeration_rows"]}
    assert rows["star1:const4"]["min_comm_product"] == 1
    assert rows["star1:const4"]["min_active_edges"] == 0
    # q=6 memory tradeoff
    assert rows["star1:id6"]["min_max_classes"] == 6
    assert rows["star2:id6"]["min_max_classes"] == 3
    assert rows["star2:id6"]["min_comm_product"] == 6
    assert rows["star2:id6"]["min_sum_classes"] == 5
    assert rows["star3:id6"]["min_max_classes"] == 2
    assert rows["star3:id6"]["min_comm_product"] == 8
    assert rows["star3:id6"]["min_active_edges"] == 3
    # combine2 local cap certificate
    assert b["combine2_local_cap_2_vectors"] == 0
    assert b["combine2_local_cap_4_vectors"] == 1
    # chain cannot refine id4
    ch2 = rows["line_chain_2:id4"]
    assert ch2["min_comm_product"] == 16 and ch2["min_max_classes"] == 4
    assert rows["line_chain_3:id4"]["min_comm_product"] == 64
    # every stored cut check passed
    for r in b["enumeration_rows"]:
        assert all(cc["ok"] for cc in r["cut_checks"])
    # factor witnesses
    for w in b["factor_witnesses"]:
        assert w["meet_refines_F"]
        assert w["product"] >= 6


def test_tradeoff_tables(results):
    tr = results["tradeoffs"]
    assert tr["all_ok"]
    q6 = {r["M"]: r for r in tr["base_memory_table"]["q6"]}
    assert q6[2]["min_comm_product"] == 8
    assert q6[2]["k_min_active_edges"] == 3
    assert q6[2]["bit_penalty"]["ratio"] == "4/3"
    assert q6[3]["min_comm_product"] == 6
    assert q6[3]["min_sum_classes"] == 5
    assert q6[6]["min_comm_product"] == 6
    assert q6[6]["k_min_active_edges"] == 1
    # locality depth lower bound rows
    for r in tr["locality_range_table"]:
        assert r["min_depth_chain"] == (r["L"] + r["R"] - 1) // r["R"]
        assert r["chain_exact_product"] == 4 ** r["min_depth_chain"]
    # q=6 h=2 memory tradeoff witnesses
    rows = tr["locality_memory_tradeoff_q6_h2"]
    feas = [r for r in rows if r["feasible"]]
    assert len(feas) == 3
    by_k = {r["k"]: r for r in feas}
    assert by_k[1]["max_classes"] == 6 and by_k[1]["local_sum_table_at_v"] == 6
    assert by_k[2]["max_classes"] == 3 and by_k[2]["local_sum_table_at_v"] == 6
    assert by_k[3]["max_classes"] == 2 and by_k[3]["local_sum_table_at_v"] == 8
    assert by_k[3]["bit_penalty_vs_qh"]["ratio"] == "16/9"
    assert any(not r["feasible"] for r in rows)


def test_composition_and_chains(results):
    co = results["composition"]
    assert co["strict_composition_counterexample"]
    assert co["composed_vector"]["depth"] == 2
    assert co["composed_vector"]["edges"] == 2
    assert co["composed_vector"]["comm_product"] == 4
    assert co["direct_optimal_vector"]["depth"] == 1
    assert co["direct_optimal_vector"]["comm_product"] == 2
    assert co["chain_non_refinement"]["id4_chain2_min_vector"][
        "comm_product"] == 16
    assert co["chain_non_refinement"]["id4_chain3_min_vector"][
        "comm_product"] == 64


def test_product_and_direct_sum(results):
    pr = results["product"]
    assert pr["product_exact_match"]
    assert len(pr["product_enumeration_vectors"]) == 1
    vec = pr["product_enumeration_vectors"][0]
    assert vec["edges"] == 2 and vec["active_edges"] == 2
    assert vec["max_classes"] == 2 and vec["comm_product"] == 4
    assert vec["depth"] == 1
    assert all(r["bits_strictly_subadditive"] for r in pr["direct_sum_rows"])
    assert pr["q3_pair_comparison"]["q_direct_sum"] == 6
    assert pr["q3_pair_comparison"]["q_parallel_product"] == 9
    assert pr["q3_pair_comparison"]["direct_less_than_additive_bits"]


def test_amortization_and_regularization(results):
    am = results["amortization"]
    assert am["all_ok"]
    for grp in am["independent_rows"]:
        for r in grp["rows"]:
            assert r["sum_classes_total"] == r["k"] * grp["q"]
            assert r["edges_total"] == r["k"]
    reg = am["regularization_rows"]
    assert reg[0]["shared_local_total"] == 6
    assert reg[2]["shared_local_total"] == 10
    assert reg[2]["shared_local_per_instance"] == "10/3"
    assert reg[0]["broadcast_total_bits_qh2_qb2"] == 2
    assert reg[2]["broadcast_total_bits_qh2_qb2"] == 4
    assert reg[2]["broadcast_per_instance_bits"] == "4/3"
    assert reg[2]["edge_charged_per_instance_bits"] == "2"
    assert all(x["ok"] for x in am["xor_certificates"])


def test_ledger_and_sources(results):
    led = results["ledger"]
    assert led["summary_counts"]["proved"] == 10
    assert led["summary_counts"]["recovered"] >= 4
    assert led["summary_counts"]["refuted"] >= 5
    assert led["summary_counts"]["open"] >= 4
    assert led["no_unproved_promotion"]
    src = {s["id"]: s for s in results["sources"]}
    assert "BRAVERMAN_RAO_2011" in src
    assert "LENGAUER_TARJAN_1982" in src
    assert "ALON_MATIAS_SZEGEDY_1999" in src
    assert "WEBSEARCH_STARTUP" in src
    assert "1106.3595" in src["BRAVERMAN_RAO_2011"]["url"]


def test_manifest_and_no_floats(results, manifest):
    assert results["check_count"] == 12
    assert results["failed_checks"] == []
    assert manifest["prefix"] == "R19RES-"
    assert manifest["claim_count"] == 9
    with open(RESULTS, "rb") as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(
        (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8"))

    def walk(obj):
        if isinstance(obj, float):
            return False
        if isinstance(obj, dict):
            return all(walk(v) for v in obj.values())
        if isinstance(obj, list):
            return all(walk(v) for v in obj)
        return True

    assert walk(results)
