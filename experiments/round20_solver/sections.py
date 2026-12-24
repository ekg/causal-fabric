"""Deterministic checks for Round-20 lane ``round20_solver``.

Independent brute-force message-function solver on declared small networks.
Comparison is against a lane-local snapshot of Round-19 solver outputs at
baseline commit 2fa96cc; no sibling module is imported.
"""

from __future__ import annotations

from itertools import combinations_with_replacement

from . import core

BASELINE_COMMIT = "2fa96cc"
PREFIX = "R20SOLV-"

CAPS = {
    "solver_max_assignment_space": core.MAX_ASSIGNMENT_SPACE,
    "plain_check_cap": core.PLAIN_CHECK_CAP,
    "domain_sizes": [2, 3, 4],
    "message_enumeration": "normalized surjective functions X -> {0,..,q-1}, q<=cap",
    "exact_arithmetic": "int and fractions.Fraction (exact); no float, RNG, clock, third-party library, sibling import",
    "note": "Bounded brute-force enumeration certifies finite small networks only.",
}

# ---------------------------------------------------------------------------
# Network builders in this lane's function-centric schema
# ---------------------------------------------------------------------------

def _id(n):
    return list(range(n))


def net_direct(n, F, cap):
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e0", "cap": cap, "copy_of": None}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)}],
    }


def net_chain2(n, F, c0, c1):
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e0", "cap": c0, "copy_of": None},
                  {"id": "e1", "cap": c1, "copy_of": None}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e0"], "out": ["e1"]}],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F)}],
    }


def net_two_source(n, F, c1, c2, c3):
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e1", "cap": c1, "copy_of": None},
                  {"id": "e2", "cap": c2, "copy_of": None},
                  {"id": "e3", "cap": c3, "copy_of": None}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def net_two_index(n, F, I1, I2, c1, c2, c3):
    return {
        "n": n,
        "boundary_inputs": {"I1": list(I1), "I2": list(I2)},
        "edges": [{"id": "e1", "cap": c1, "copy_of": None},
                  {"id": "e2", "cap": c2, "copy_of": None},
                  {"id": "e3", "cap": c3, "copy_of": None}],
        "sources": [{"edge": "e1", "available": ["I1"]},
                    {"edge": "e2", "available": ["I2"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def net_broadcast(n, F1, F2, cap):
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e0", "cap": cap, "copy_of": None}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F1)},
                    {"id": "o1", "in": ["e0"], "F": list(F2)}],
    }


def net_fanout_separate(n, F1, F2, c1, c2):
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e1", "cap": c1, "copy_of": None},
                  {"id": "e2", "cap": c2, "copy_of": None}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F1)},
                    {"id": "o1", "in": ["e2"], "F": list(F2)}],
    }


def net_fanout_copy(n, F, cap):
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e0", "cap": cap, "copy_of": None},
                  {"id": "e1", "cap": cap, "copy_of": "e0"}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)},
                    {"id": "o1", "in": ["e1"], "F": list(F)}],
    }


def net_diamond(n, F, caps):
    c0, c1, c2, c3 = list(caps)
    return {
        "n": n,
        "boundary_inputs": {"id": _id(n)},
        "edges": [{"id": "e0", "cap": c0, "copy_of": None},
                  {"id": "e1", "cap": c1, "copy_of": None},
                  {"id": "e2", "cap": c2, "copy_of": None},
                  {"id": "e3", "cap": c3, "copy_of": None}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [{"id": "v1", "in": ["e0"], "out": ["e1"]},
                     {"id": "v2", "in": ["e0"], "out": ["e2"]},
                     {"id": "v3", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def foundation_cases():
    """The 15 declared Round-19 foundation representative instances."""
    I1 = [0, 1, 1]
    I2 = [0, 0, 1]
    cases = [
        ("direct_n2_injective_cap1_infeasible", net_direct(2, [0, 1], 1)),
        ("direct_n3_injective_cap2_infeasible", net_direct(3, [0, 1, 2], 2)),
        ("direct_n3_injective_cap3_feasible", net_direct(3, [0, 1, 2], 3)),
        ("chain_n3_two_class_c1_1_infeasible", net_chain2(3, [0, 0, 1], 1, 2)),
        ("chain_n3_two_class_c_2_2_feasible", net_chain2(3, [0, 0, 1], 2, 2)),
        ("two_source_n4_injective_c_2_2_4_feasible", net_two_source(4, [0, 1, 2, 3], 2, 2, 4)),
        ("two_source_n4_injective_c_1_1_4_infeasible", net_two_source(4, [0, 1, 2, 3], 1, 1, 4)),
        ("broadcast_n3_cap2_infeasible", net_broadcast(3, [0, 1, 1], [0, 0, 1], 2)),
        ("broadcast_n3_cap3_feasible", net_broadcast(3, [0, 1, 1], [0, 0, 1], 3)),
        ("fanout_separate_n3_c_2_2_feasible", net_fanout_separate(3, [0, 1, 1], [0, 0, 1], 2, 2)),
        ("fanout_copy_n3_cap2_feasible", net_fanout_copy(3, [0, 1, 1], 2)),
        ("two_index_n3_cap1_infeasible", net_two_index(3, [0, 1, 2], I1, I2, 1, 2, 3)),
        ("two_index_n3_uncapped_feasible", net_two_index(3, [0, 1, 2], I1, I2, 2, 2, 3)),
        ("two_index_n3_constant_inputs_infeasible", net_two_index(3, [0, 1, 2], [0, 0, 0], [0, 0, 0], 3, 3, 3)),
        ("diamond_n3_injective_unrestricted_feasible", net_diamond(3, [0, 1, 2], [3, 3, 3, 3])),
    ]
    return cases


def gap_cases():
    """Declared Round-19 gap small cases that fit this lane's brute-force cap."""
    theta = [0, 0, 0, 1]
    id4 = [0, 1, 2, 3]
    return [
        ("gap_chain_L1", {
            "n": 4, "boundary_inputs": {"id": id4},
            "edges": [{"id": "e0", "cap": 4, "copy_of": None}],
            "sources": [{"edge": "e0", "available": ["id"]}],
            "vertices": [],
            "outputs": [{"id": "out", "in": ["e0"], "F": id4}],
        }),
        ("gap_chain_L2", {
            "n": 4, "boundary_inputs": {"id": id4},
            "edges": [{"id": "e0", "cap": 4, "copy_of": None},
                      {"id": "e1", "cap": 4, "copy_of": None}],
            "sources": [{"edge": "e0", "available": ["id"]}],
            "vertices": [{"id": "v0", "in": ["e0"], "out": ["e1"]}],
            "outputs": [{"id": "out", "in": ["e1"], "F": id4}],
        }),
        ("gap_tree_2leaves", {
            "n": 4, "boundary_inputs": {"id": id4},
            "edges": [{"id": "e0", "cap": 4, "copy_of": None},
                      {"id": "f0", "cap": 4, "copy_of": None},
                      {"id": "f1", "cap": 4, "copy_of": None}],
            "sources": [{"edge": "e0", "available": ["id"]}],
            "vertices": [{"id": "v0", "in": ["e0"], "out": ["f0", "f1"]}],
            "outputs": [{"id": "o0", "in": ["f0"], "F": [0, 0, 1, 1]},
                        {"id": "o1", "in": ["f1"], "F": [0, 1, 0, 1]}],
        }),
        ("gap_minimal_structural_counterexample", {
            "n": 4, "boundary_inputs": {"id": id4},
            "edges": [{"id": "e0", "cap": 4, "copy_of": None},
                      {"id": "e1", "cap": 4, "copy_of": None},
                      {"id": "e2", "cap": 4, "copy_of": None}],
            "sources": [{"edge": "e0", "available": ["id"]},
                        {"edge": "e1", "available": ["id"]},
                        {"edge": "e2", "available": ["id"]}],
            "vertices": [],
            "outputs": [{"id": "o01", "in": ["e0", "e1"], "F": theta},
                        {"id": "o02", "in": ["e0", "e2"], "F": theta},
                        {"id": "o12", "in": ["e1", "e2"], "F": id4}],
        }),
        ("gap_pairwise_n4_m2", {
            "n": 4, "boundary_inputs": {"id": id4},
            "edges": [{"id": "e0", "cap": 4, "copy_of": None},
                      {"id": "e1", "cap": 4, "copy_of": None}],
            "sources": [{"edge": "e0", "available": ["id"]},
                        {"edge": "e1", "available": ["id"]}],
            "vertices": [],
            "outputs": [{"id": "o01", "in": ["e0", "e1"], "F": id4}],
        }),
        ("gap_pairwise_n4_m3", {
            "n": 4, "boundary_inputs": {"id": id4},
            "edges": [{"id": "e0", "cap": 4, "copy_of": None},
                      {"id": "e1", "cap": 4, "copy_of": None},
                      {"id": "e2", "cap": 4, "copy_of": None}],
            "sources": [{"edge": "e0", "available": ["id"]},
                        {"edge": "e1", "available": ["id"]},
                        {"edge": "e2", "available": ["id"]}],
            "vertices": [],
            "outputs": [{"id": "o01", "in": ["e0", "e1"], "F": id4},
                        {"id": "o02", "in": ["e0", "e2"], "F": id4},
                        {"id": "o12", "in": ["e1", "e2"], "F": id4}],
        }),
    ]


FOUNDATION_REFERENCE = {
    "source": "experiments/round19_foundation/data/results.json",
    "source_sha256_baseline": "5bc39f3f33a1b869fb8698c73192c0ccfea2c5320ab7c25c6f4d085ba89eff00",
    "instances": {
        "direct_n2_injective_cap1_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "direct_n3_injective_cap2_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "direct_n3_injective_cap3_feasible": {"feasible": True, "solution_count": 1, "min_cost": {"max_edge_classes": 3, "root_edge_count": 1, "total_classes_all_edges": 3, "total_classes_root_edges": 3, "total_communication_bit_ceiling": 2, "total_edge_count": 1}},
        "chain_n3_two_class_c1_1_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "chain_n3_two_class_c_2_2_feasible": {"feasible": True, "solution_count": 1, "min_cost": {"max_edge_classes": 2, "root_edge_count": 2, "total_classes_all_edges": 4, "total_classes_root_edges": 4, "total_communication_bit_ceiling": 2, "total_edge_count": 2}},
        "two_source_n4_injective_c_2_2_4_feasible": {"feasible": True, "solution_count": 6, "min_cost": {"max_edge_classes": 4, "root_edge_count": 3, "total_classes_all_edges": 8, "total_classes_root_edges": 8, "total_communication_bit_ceiling": 4, "total_edge_count": 3}},
        "two_source_n4_injective_c_1_1_4_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "broadcast_n3_cap2_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "broadcast_n3_cap3_feasible": {"feasible": True, "solution_count": 1, "min_cost": {"max_edge_classes": 3, "root_edge_count": 1, "total_classes_all_edges": 3, "total_classes_root_edges": 3, "total_communication_bit_ceiling": 2, "total_edge_count": 1}},
        "fanout_separate_n3_c_2_2_feasible": {"feasible": True, "solution_count": 1, "min_cost": {"max_edge_classes": 2, "root_edge_count": 2, "total_classes_all_edges": 4, "total_classes_root_edges": 4, "total_communication_bit_ceiling": 2, "total_edge_count": 2}},
        "fanout_copy_n3_cap2_feasible": {"feasible": True, "solution_count": 1, "min_cost": {"max_edge_classes": 2, "root_edge_count": 1, "total_classes_all_edges": 4, "total_classes_root_edges": 2, "total_communication_bit_ceiling": 1, "total_edge_count": 2}},
        "two_index_n3_cap1_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "two_index_n3_uncapped_feasible": {"feasible": True, "solution_count": 1, "min_cost": {"max_edge_classes": 3, "root_edge_count": 3, "total_classes_all_edges": 7, "total_classes_root_edges": 7, "total_communication_bit_ceiling": 4, "total_edge_count": 3}},
        "two_index_n3_constant_inputs_infeasible": {"feasible": False, "solution_count": 0, "min_cost": None},
        "diamond_n3_injective_unrestricted_feasible": {"feasible": True, "solution_count": 15, "min_cost": {"max_edge_classes": 3, "root_edge_count": 4, "total_classes_all_edges": 10, "total_classes_root_edges": 10, "total_communication_bit_ceiling": 6, "total_edge_count": 4}},
    },
}

GAP_REFERENCE = {
    "source": "experiments/round19_gap/data/results.json",
    "source_sha256_baseline": "e7bcd640e4a6e787c7004cfd8410cd8856dfb4a53744e65ac6c4e416b039480d",
    "instances": {
        "gap_chain_L1": {"min_product": 4, "feasible_assignments": 1},
        "gap_chain_L2": {"min_product": 16, "feasible_assignments": 1},
        "gap_tree_2leaves": {"min_product": 16, "feasible_assignments": 16},
        "gap_minimal_structural_counterexample": {"min_product": 8, "feasible_assignments": 1039},
        "gap_pairwise_n4_m2": {"min_product": 4, "feasible_assignments": None},
        "gap_pairwise_n4_m3": {"min_product": 8, "feasible_assignments": None},
    },
}

UNKNOWN_CAPS = [
    {"case": "round19_gap pairwise (4,4)", "reason": "candidate function space 75^4=31,640,625 > 1,000,000"},
    {"case": "round19_gap pairwise (4,7) canonical G*", "reason": "candidate function space 75^7 > cap; specialized pairwise solver not used by this lane"},
    {"case": "round19_gap diamond identity kernel n=4 caps4", "reason": "candidate function space 75^4=31,640,625 > cap"},
    {"case": "round19_gap 512-network census n=4 m=3", "reason": "512 * 75^3 = 215,625,000 > cap"},
    {"case": "round19_gap pairwise table n=5,6 rows", "reason": "n>=5 candidate counts times m exceed cap"},
    {"case": "round19_foundation aggregate solver_cross_check 95 instances", "reason": "snapshot records only aggregate 95/95 agreement, not per-instance rows; not row-wise re-derived here"},
]


def check_foundation_comparison():
    records = {}
    disagreements = []
    for name, net in foundation_cases():
        ref = FOUNDATION_REFERENCE["instances"][name]
        res = core.solve(net)
        got = {
            "feasible": res["feasible"],
            "solution_count": res["solution_count"],
            "min_cost": res["min_cost"],
        }
        agree = (got == ref)
        records[name] = {
            "our": got,
            "round19": ref,
            "assignment_space": res["assignment_space"],
            "witness_verified": None if res["witness"] is None else res["verification"]["passed"],
            "negative_plain_check": None if res["negative_certificate"] is None else res["negative_certificate"]["independent_plain_check"],
            "agreement": agree,
        }
        if not agree:
            disagreements.append({"case": name, "our": got, "round19": ref})
    ok = not disagreements and len(records) == 15
    return {
        "name": "compare_round19_foundation_representative_instances",
        "passed": bool(ok),
        "cases_compared": len(records),
        "agreements": len(records) - len(disagreements),
        "disagreements": disagreements,
        "records": records,
        "note": "Compares feasibility, canonical solution count and all six min_cost coordinates against lane-local baseline snapshot of round19_foundation.",
    }


def check_gap_comparison():
    records = {}
    disagreements = []
    for name, net in gap_cases():
        ref = GAP_REFERENCE["instances"][name]
        res = core.solve(net)
        got = {
            "min_product_all_edges": res["all_edges_product"],
            "solution_count_canonical": res["solution_count"] if ref["feasible_assignments"] is not None else None,
            "raw_feasible_function_assignments": res["feasible_assignments"],
            "feasible": res["feasible"],
        }
        agree = (res["feasible"] and got["min_product_all_edges"] == ref["min_product"])
        if ref["feasible_assignments"] is not None:
            agree = agree and (res["solution_count"] == ref["feasible_assignments"])
        records[name] = {
            "our": got,
            "round19": ref,
            "assignment_space": res["assignment_space"],
            "witness_verified": None if res["witness"] is None else res["verification"]["passed"],
            "agreement": bool(agree),
        }
        if not agree:
            disagreements.append({"case": name, "our": got, "round19": ref})
    ok = not disagreements and len(records) == len(GAP_REFERENCE["instances"])
    return {
        "name": "compare_round19_gap_declared_small_cases",
        "passed": bool(ok),
        "cases_compared": len(records),
        "agreements": len(records) - len(disagreements),
        "disagreements": disagreements,
        "records": records,
        "unknown_or_outside_independent_cap": UNKNOWN_CAPS,
        "note": "Compares product cost and canonical feasible-assignment counts for declared round19_gap small cases within brute-force cap; lists cases left uncompared due to cap or aggregate-only snapshot.",
    }


def check_witnesses_and_negatives():
    # Feasible witnesses are already independently verified in solve(); collect proof.
    feasible_checks = []
    negative_checks = []
    for name, net in foundation_cases():
        res = core.solve(net)
        if res["feasible"]:
            w = res["witness"]
            feasible_checks.append({
                "case": name,
                "verification": res["verification"],
                "edge_maps": w["edge_maps"],
                "has_source_tables": bool(w["source_tables"]),
                "has_vertex_tables": bool(w["vertex_tables"]),
                "has_output_decoders": bool(w["output_decoders"]),
            })
        else:
            nc = res["negative_certificate"]
            negative_checks.append({
                "case": name,
                "method": nc["method"],
                "assignment_space": nc["assignment_space_after_source_filter"],
                "independent_plain_check": nc["independent_plain_check"],
            })
    ok = (all(x["verification"]["passed"] for x in feasible_checks)
          and all(x["independent_plain_check"].get("executed")
                  and x["independent_plain_check"]["feasible_assignments"] == 0
                  for x in negative_checks)
          and len(feasible_checks) == 8 and len(negative_checks) == 7)
    return {
        "name": "explicit_witnesses_and_checkable_negatives",
        "passed": bool(ok),
        "feasible_count": len(feasible_checks),
        "negative_count": len(negative_checks),
        "feasible_checks": feasible_checks,
        "negative_checks": negative_checks,
        "note": "Every feasible case returns explicit edge maps, source/vertex/decoder tables and passes independent pointwise verification; every infeasible case returns an exhaustive normalized-function certificate confirmed by no-pruning plain product enumeration.",
    }


def check_metamorphic():
    results = {}
    # 1. Relabeling invariance.
    relabel_cases = [
        ("direct_n3_cap3", net_direct(3, [0, 1, 2], 3), [1, 2, 0]),
        ("broadcast_n3_cap2", net_broadcast(3, [0, 1, 1], [0, 0, 1], 2), [2, 0, 1]),
        ("chain_n3_c2_2", net_chain2(3, [0, 0, 1], 2, 2), [0, 2, 1]),
        ("fanout_copy_n3", net_fanout_copy(3, [0, 1, 1], 2), [2, 1, 0]),
        ("two_index_n3", net_two_index(3, [0, 1, 2], [0, 1, 1], [0, 0, 1], 2, 2, 3), [1, 0, 2]),
        ("two_source_n4", net_two_source(4, [0, 1, 2, 3], 2, 2, 4), [2, 0, 3, 1]),
    ]
    relabel_rows = []
    for name, net, perm in relabel_cases:
        a = core.solve(net)
        b = core.solve(core.relabel_network(net, perm))
        same = (a["feasible"] == b["feasible"] and a["min_cost"] == b["min_cost"]
                and a["solution_count"] == b["solution_count"]
                and a["root_product"] == b["root_product"]
                and a["all_edges_product"] == b["all_edges_product"])
        relabel_rows.append({"case": name, "perm": perm, "invariant": bool(same)})
    results["relabeling_invariance"] = {
        "rows": relabel_rows, "all_ok": all(r["invariant"] for r in relabel_rows)}

    # 2. Adding an unconstrained message edge.
    add_edge_rows = []
    for name, net, cap in [
        ("direct_n3_cap3", net_direct(3, [0, 1, 2], 3), 2),
        ("chain_n3_c2_2", net_chain2(3, [0, 0, 1], 2, 2), 2),
        ("broadcast_n3_cap3", net_broadcast(3, [0, 1, 1], [0, 0, 1], 3), 2),
        ("two_source_n4", net_two_source(4, [0, 1, 2, 3], 2, 2, 4), 2),
    ]:
        a = core.solve(net)
        b = core.solve(core.add_unused_edge(net, edge_id="dummy", cap=cap))
        n = net["n"]
        # Distinct normalized kernels with q<=cap = sum_q S(n,q).
        distinct_kernels = len({c["rgs"] for c in core.generate_normalized_messages(n, cap)})
        expected_cost = dict(a["min_cost"])
        expected_cost["total_classes_root_edges"] += 1
        expected_cost["total_classes_all_edges"] += 1
        expected_cost["root_edge_count"] += 1
        expected_cost["total_edge_count"] += 1
        ok = (a["feasible"] == b["feasible"]
              and a["root_product"] == b["root_product"]
              and a["all_edges_product"] * 1 == b["all_edges_product"]
              and b["min_cost"] == expected_cost
              and b["solution_count"] == a["solution_count"] * distinct_kernels)
        add_edge_rows.append({
            "case": name, "extra_cap": cap, "distinct_kernels": distinct_kernels,
            "old_solution_count": a["solution_count"], "new_solution_count": b["solution_count"],
            "old_cost": a["min_cost"], "new_cost": b["min_cost"], "ok": bool(ok)})
    results["adding_unused_message_edge"] = {
        "rows": add_edge_rows, "all_ok": all(r["ok"] for r in add_edge_rows)}

    # 3. Cap relaxation monotonicity.
    cap_rows = []
    cap_pairs = [
        ("broadcast_cap2_to_cap3", net_broadcast(3, [0, 1, 1], [0, 0, 1], 2),
         core.relax_caps(net_broadcast(3, [0, 1, 1], [0, 0, 1], 2), {"e0": 3})),
        ("direct_n3_cap2_to_cap3", net_direct(3, [0, 1, 2], 2),
         core.relax_caps(net_direct(3, [0, 1, 2], 2), {"e0": 3})),
        ("chain_n3_1_2_to_2_2", net_chain2(3, [0, 0, 1], 1, 2),
         core.relax_caps(net_chain2(3, [0, 0, 1], 1, 2), {"e0": 2, "e1": 2})),
        ("two_index_cap1_to_cap2", net_two_index(3, [0, 1, 2], [0, 1, 1], [0, 0, 1], 1, 2, 3),
         core.relax_caps(net_two_index(3, [0, 1, 2], [0, 1, 1], [0, 0, 1], 1, 2, 3), {"e1": 2})),
        ("direct_n4_cap2_to_cap4", net_direct(4, [0, 0, 1, 1], 2),
         core.relax_caps(net_direct(4, [0, 0, 1, 1], 2), {"e0": 4})),
    ]
    for name, old, new in cap_pairs:
        a = core.solve(old)
        b = core.solve(new)
        ok = True
        if a["feasible"]:
            ok = ok and b["feasible"] and b["all_edges_product"] <= a["all_edges_product"]
            ok = ok and b["solution_count"] >= a["solution_count"]
        else:
            ok = ok and b["feasible"] in (True, False)
        cap_rows.append({
            "case": name, "old_feasible": a["feasible"], "new_feasible": b["feasible"],
            "old_solution_count": a["solution_count"], "new_solution_count": b["solution_count"],
            "old_product": a["all_edges_product"], "new_product": b["all_edges_product"],
            "monotone": bool(ok)})
    results["cap_relaxation_monotonicity"] = {
        "rows": cap_rows, "all_ok": all(r["monotone"] for r in cap_rows)}

    # 4. Adding an optional message input at a vertex (constraint relaxation).
    old_infeasible = net_chain2(3, [0, 1, 2], 1, 3)  # e0 cap1 -> e1 cannot decode identity
    new_feasible = core.add_message_input(old_infeasible, "v0", edge_id="extra", cap=3)
    a = core.solve(old_infeasible)
    b = core.solve(new_feasible)
    feasible_case_old = net_chain2(3, [0, 0, 1], 2, 2)
    feasible_case_new = core.add_message_input(feasible_case_old, "v0", edge_id="extra", cap=3)
    c = core.solve(feasible_case_old)
    d = core.solve(feasible_case_new)
    rows = [
        {"case": "infeasible_becomes_feasible", "old_feasible": a["feasible"],
         "new_feasible": b["feasible"],
         "new_witness_verified": b["verification"]["passed"] if b["feasible"] else None,
         "relation_ok": (not a["feasible"]) and b["feasible"]},
        {"case": "feasible_relaxation_cost", "old_feasible": c["feasible"],
         "new_feasible": d["feasible"],
         "old_product": c["all_edges_product"], "new_product": d["all_edges_product"],
         "old_solution_count": c["solution_count"], "new_solution_count": d["solution_count"],
         "relation_ok": (c["feasible"] and d["feasible"]
                         and d["all_edges_product"] <= c["all_edges_product"]
                         and d["solution_count"] >= c["solution_count"])},
    ]
    results["adding_optional_message_input"] = {
        "rows": rows, "all_ok": all(r["relation_ok"] for r in rows)}

    # 5. Adding a constraint (output) shrinks feasible set.
    old = net_direct(3, [0, 1, 1], 3)
    new = core.add_output_constraint(old, output_id="o_strict", in_edges=["e0"], F=[0, 1, 2])
    a = core.solve(old)
    b = core.solve(new)
    old_inf = net_direct(3, [0, 1, 2], 2)
    new_inf = core.add_output_constraint(old_inf, output_id="o_extra", in_edges=["e0"], F=[0, 1, 2])
    c = core.solve(old_inf)
    d = core.solve(new_inf)
    rows = [
        {"case": "feasible_shrinks", "old_feasible": a["feasible"], "new_feasible": b["feasible"],
         "old_product": a["all_edges_product"], "new_product": b["all_edges_product"],
         "old_solution_count": a["solution_count"], "new_solution_count": b["solution_count"],
         "relation_ok": (a["feasible"] and b["feasible"]
                         and b["all_edges_product"] >= a["all_edges_product"]
                         and b["solution_count"] <= a["solution_count"])},
        {"case": "infeasible_stays_infeasible", "old_feasible": c["feasible"],
         "new_feasible": d["feasible"],
         "relation_ok": (not c["feasible"]) and (not d["feasible"])},
    ]
    results["adding_constraint_monotonicity"] = {
        "rows": rows, "all_ok": all(r["relation_ok"] for r in rows)}

    # 6. Fanout copy is free for the root and adds an edge.
    old_f = net_broadcast(3, [0, 1, 1], [0, 0, 1], 3)
    new_f = core.add_fanout_copy(old_f, "e0", copy_id="copy0", redirect_consumers=True)
    a = core.solve(old_f)
    b = core.solve(new_f)
    ok = (a["feasible"] == b["feasible"]
          and a["root_product"] == b["root_product"]
          and a["solution_count"] == b["solution_count"]
          and b["min_cost"]["total_classes_root_edges"] == a["min_cost"]["total_classes_root_edges"]
          and b["min_cost"]["total_communication_bit_ceiling"] == a["min_cost"]["total_communication_bit_ceiling"]
          and b["min_cost"]["root_edge_count"] == a["min_cost"]["root_edge_count"]
          and b["min_cost"]["total_edge_count"] == a["min_cost"]["total_edge_count"] + 1
          and b["all_edges_product"]
          == a["all_edges_product"] * a["witness"]["edge_alphabet_sizes"]["e0"])
    results["fanout_copy"] = {"ok": bool(ok), "old_cost": a["min_cost"],
                              "new_cost": b["min_cost"],
                              "old_product": a["all_edges_product"],
                              "new_product": b["all_edges_product"]}

    all_ok = all([
        results["relabeling_invariance"]["all_ok"],
        results["adding_unused_message_edge"]["all_ok"],
        results["cap_relaxation_monotonicity"]["all_ok"],
        results["adding_optional_message_input"]["all_ok"],
        results["adding_constraint_monotonicity"]["all_ok"],
        results["fanout_copy"]["ok"],
    ])
    results["all_ok"] = bool(all_ok)
    return {
        "name": "metamorphic_tests",
        "passed": bool(all_ok),
        "results": results,
        "note": "Relabeling, adding unconstrained message edge, cap relaxation, adding optional message input, adding output constraint, and zero-charge fanout copy.",
    }


def check_identical_constants_repeated_fanout():
    n = 4
    id4 = [0, 1, 2, 3]
    # (a) pairwise injectivity: identical non-discrete partitions fail, crossing succeed.
    pair_net = {
        "n": n, "boundary_inputs": {"id": id4},
        "edges": [{"id": "e1", "cap": 2, "copy_of": None},
                  {"id": "e2", "cap": 2, "copy_of": None}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e1", "e2"], "F": id4}],
    }
    pair_res = core.solve(pair_net)
    # Count canonical assignments independently from partition pairs with q<=2.
    msgs = [m for m in core.generate_normalized_messages(4, 2)]
    kernels = sorted({m["rgs"] for m in msgs})
    # Use function tuples represented by kernel RGS; pairwise check by collision sets.
    def coll(rgs):
        return frozenset((x, y) for x in range(4) for y in range(x + 1, 4)
                         if rgs[x] == rgs[y])
    feasible_pairs = 0
    for a in kernels:
        for b in kernels:
            if coll(a).isdisjoint(coll(b)):
                feasible_pairs += 1
    identical_non_discrete_fail = all(
        not coll(a).isdisjoint(coll(a)) for a in kernels if len(set(a)) < 4 and coll(a)
    )
    # Force repeated discrete partitions with individual identity outputs plus pair output.
    rep_net = {
        "n": n, "boundary_inputs": {"id": id4},
        "edges": [{"id": "e1", "cap": 4, "copy_of": None},
                  {"id": "e2", "cap": 4, "copy_of": None}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o1", "in": ["e1"], "F": id4},
                    {"id": "o2", "in": ["e2"], "F": id4},
                    {"id": "o12", "in": ["e1", "e2"], "F": id4}],
    }
    rep_res = core.solve(rep_net)
    # Same edge repeated in output input list.
    same_edge_net = {
        "n": n, "boundary_inputs": {"id": id4},
        "edges": [{"id": "e0", "cap": 4, "copy_of": None}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0", "e0"], "F": id4}],
    }
    same_edge_res = core.solve(same_edge_net)
    same_edge_bin = {
        "n": n, "boundary_inputs": {"id": id4},
        "edges": [{"id": "e0", "cap": 2, "copy_of": None}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0", "e0"], "F": id4}],
    }
    same_edge_bin_res = core.solve(same_edge_bin)
    # Constants: q=1 one edge + q=3 identity other edge.
    const_net = {
        "n": 3, "boundary_inputs": {"id": [0, 1, 2]},
        "edges": [{"id": "e1", "cap": 1, "copy_of": None},
                  {"id": "e2", "cap": 3, "copy_of": None}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e1", "e2"], "F": [0, 1, 2]}],
    }
    const_res = core.solve(const_net)
    # Repeated labels / alphabet relabeling: raw message has same kernel as canonical.
    canon = core.canonical_rgs((1, 1, 0, 0))
    label_ok = (canon == (0, 0, 1, 1)
                and len({m["rgs"] for m in core.generate_normalized_messages(4, 4)}) == 15)
    ok = (
        pair_res["feasible"] and pair_res["solution_count"] == feasible_pairs == 6
        and pair_res["all_edges_product"] == 4
        and identical_non_discrete_fail
        and rep_res["feasible"] and rep_res["solution_count"] == 1
        and rep_res["min_cost"]["total_classes_root_edges"] == 8
        and rep_res["all_edges_product"] == 16
        and rep_res["best_relations"]["e1"] == id4
        and rep_res["best_relations"]["e2"] == id4
        and same_edge_res["feasible"] and same_edge_res["solution_count"] == 1
        and same_edge_res["all_edges_product"] == 4
        and not same_edge_bin_res["feasible"]
        and const_res["feasible"] and const_res["solution_count"] == 1
        and const_res["all_edges_product"] == 3
        and const_res["min_cost"]["total_classes_root_edges"] == 4
        and label_ok
    )
    return {
        "name": "identical_constants_repeated_labels_fanout",
        "passed": bool(ok),
        "pair_identical_non_discrete": {
            "solver_feasible": pair_res["feasible"],
            "solver_solution_count": pair_res["solution_count"],
            "independently_counted_feasible_pairs": feasible_pairs,
            "identical_non_discrete_self_fails": bool(identical_non_discrete_fail),
        },
        "repeated_discrete_partitions": {
            "feasible": rep_res["feasible"],
            "solution_count": rep_res["solution_count"],
            "min_cost": rep_res["min_cost"],
            "best_relations": rep_res["best_relations"],
            "all_edges_product": rep_res["all_edges_product"],
        },
        "same_edge_repeated_in_output": {
            "discrete_cap4_feasible": same_edge_res["feasible"],
            "discrete_cap4_solution_count": same_edge_res["solution_count"],
            "binary_cap2_feasible": same_edge_bin_res["feasible"],
        },
        "constants": {
            "feasible": const_res["feasible"],
            "solution_count": const_res["solution_count"],
            "min_cost": const_res["min_cost"],
            "all_edges_product": const_res["all_edges_product"],
            "best_relations": const_res["best_relations"],
        },
        "repeated_labels": {
            "raw_to_canonical": {"raw": [1, 1, 0, 0], "canonical": list(canon)},
            "distinct_kernels_cap4": len({m["rgs"] for m in core.generate_normalized_messages(4, 4)}),
            "note": "Solver enumerates surjective normalized functions but canonicalizes for solution counts; alphabet relabelings do not inflate solution_count.",
        },
        "note": "Identical partitions: only orthogonal pairs (6 ordered balanced pairs) feasible; repeated discrete partitions legal and forced witness uses two identity partitions; constants q=1 included; repeated labels canonicalized; broadcast/fanout handled via multiple outputs and copy edges.",
    }


def build_checks():
    checks = [
        check_foundation_comparison(),
        check_gap_comparison(),
        check_witnesses_and_negatives(),
        check_metamorphic(),
        check_identical_constants_repeated_fanout(),
    ]
    failed = [c["name"] for c in checks if not c["passed"]]
    return checks, failed


DEFINITIONS = {
    "network_schema": "n, boundary_inputs arrays, edges (id, cap, optional copy_of), sources (edge, available inputs), vertices (id, in, out), outputs (id, in, F array)",
    "message_function": "m_e: X -> A_e; solver enumerates image-normalized surjective functions onto {0,..,q-1} with q<=cap",
    "local_constraints": "source message factors through available boundary inputs; each vertex outgoing message factors through joint incoming messages; each output F factors through joint incoming messages; copy_of forces equal message and shares one root cost",
    "cost_coordinates": "total_classes_root_edges, total_communication_bit_ceiling (sum ceil log2 q over root groups), max_edge_classes, total_classes_all_edges, root_edge_count, total_edge_count; plus root_product and all_edges_product for gap comparison",
    "comparison_snapshot": "lane-local JSON values transcribed from baseline 2fa96cc Round-19 foundation/gap results; source SHA-256 recorded; no sibling import",
}
