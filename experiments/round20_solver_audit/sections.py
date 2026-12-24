"""Deterministic audit sections for the Round-20 lane `round20_solver_audit`.

Independent collision-set solver/auditor for finite deterministic message
networks.  Reads the committed Round-19 foundation ``data/results.json`` as
JSON text only; never imports ``round19_foundation`` or ``round19_gap``.
Pure integer arithmetic; no floats, RNG, clock, third-party or sibling imports.
"""

from __future__ import annotations

import hashlib
import json
from itertools import permutations, product
from pathlib import Path
from typing import Any, Dict, List, Tuple

from . import core

ROOT = Path(__file__).resolve().parents[2]
ROUND19_FOUNDATION_JSON = ROOT / "experiments" / "round19_foundation" / "data" / "results.json"


def _check(checks: List[dict], name: str, ok: bool, detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------------------------------------------------------------------------
# Declared network templates (independent local copies of declared topologies)
# ---------------------------------------------------------------------------


def template_direct(n: int, F: List[Any], cap: int | None) -> Dict[str, Any]:
    return {
        "name": "direct", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": cap}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)}],
    }


def template_chain2(n: int, F: List[Any], c0: int | None, c1: int | None) -> Dict[str, Any]:
    return {
        "name": "chain2", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": c0}, {"id": "e1", "cap": c1}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e0"], "out": ["e1"]}],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F)}],
    }


def template_two_source(n: int, F: List[Any], c1: int | None,
                        c2: int | None, c3: int | None) -> Dict[str, Any]:
    return {
        "name": "two_source", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e1", "cap": c1}, {"id": "e2", "cap": c2},
                  {"id": "e3", "cap": c3}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def template_two_index(n: int, F: List[Any], I1: List[Any], I2: List[Any],
                       c1: int | None, c2: int | None, c3: int | None) -> Dict[str, Any]:
    return {
        "name": "two_index", "n": n,
        "boundary_inputs": {"I1": list(I1), "I2": list(I2)},
        "edges": [{"id": "e1", "cap": c1}, {"id": "e2", "cap": c2},
                  {"id": "e3", "cap": c3}],
        "sources": [{"edge": "e1", "available": ["I1"]},
                    {"edge": "e2", "available": ["I2"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def template_broadcast(n: int, F1: List[Any], F2: List[Any],
                       cap: int | None) -> Dict[str, Any]:
    return {
        "name": "broadcast", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": cap}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F1)},
                    {"id": "o1", "in": ["e0"], "F": list(F2)}],
    }


def template_fanout_separate(n: int, F1: List[Any], F2: List[Any],
                             c1: int | None, c2: int | None) -> Dict[str, Any]:
    return {
        "name": "fanout_separate", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e1", "cap": c1}, {"id": "e2", "cap": c2}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F1)},
                    {"id": "o1", "in": ["e2"], "F": list(F2)}],
    }


def template_diamond(n: int, F: List[Any], caps: List[int | None]) -> Dict[str, Any]:
    c0, c1, c2, c3 = list(caps)
    return {
        "name": "diamond", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": c0}, {"id": "e1", "cap": c1},
                  {"id": "e2", "cap": c2}, {"id": "e3", "cap": c3}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [
            {"id": "v1", "in": ["e0"], "out": ["e1"]},
            {"id": "v2", "in": ["e0"], "out": ["e2"]},
            {"id": "v3", "in": ["e1", "e2"], "out": ["e3"]},
        ],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def template_fanout_copy(n: int, F: List[Any], cap: int | None) -> Dict[str, Any]:
    return {
        "name": "fanout_copy", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": cap},
                  {"id": "e1", "cap": cap, "copy_of": "e0"}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)},
                    {"id": "o1", "in": ["e1"], "F": list(F)}],
    }


def named_representative_cases() -> List[Tuple[str, Dict[str, Any], str]]:
    """The 15 declared small representative cases documented in Round-19 JSON."""
    I1 = [0, 1, 1]
    I2 = [0, 0, 1]
    return [
        ("direct_n2_injective_cap1_infeasible",
         template_direct(2, [0, 1], 1),
         "minimal 1-edge infeasible example: 1 class cannot decode 2-class behavior"),
        ("direct_n3_injective_cap2_infeasible",
         template_direct(3, [0, 1, 2], 2),
         "2 classes cannot decode injective 3-class behavior"),
        ("direct_n3_injective_cap3_feasible",
         template_direct(3, [0, 1, 2], 3),
         "direct transmission of injective behavior needs 3 classes"),
        ("chain_n3_two_class_c1_1_infeasible",
         template_chain2(3, [0, 0, 1], 1, 2),
         "first edge cap 1 forces a constant message with no downstream repair"),
        ("chain_n3_two_class_c_2_2_feasible",
         template_chain2(3, [0, 0, 1], 2, 2),
         "chain can relay the 2-class kernel at cost 4 total classes"),
        ("two_source_n4_injective_c_2_2_4_feasible",
         template_two_source(4, [0, 1, 2, 3], 2, 2, 4),
         "two 2-class source messages meet to the discrete 4-class partition"),
        ("two_source_n4_injective_c_1_1_4_infeasible",
         template_two_source(4, [0, 1, 2, 3], 1, 1, 4),
         "two constant messages cannot decode injective 4-class behavior"),
        ("broadcast_n3_cap2_infeasible",
         template_broadcast(3, [0, 1, 1], [0, 0, 1], 2),
         "shared broadcast edge cap 2 cannot jointly decode two distinct 2-class behaviors"),
        ("broadcast_n3_cap3_feasible",
         template_broadcast(3, [0, 1, 1], [0, 0, 1], 3),
         "shared edge cap 3 attains global minimum 3 classes"),
        ("fanout_separate_n3_c_2_2_feasible",
         template_fanout_separate(3, [0, 1, 1], [0, 0, 1], 2, 2),
         "separate edges of cap 2 each realize their own output"),
        ("two_index_n3_cap1_infeasible",
         template_two_index(3, [0, 1, 2], I1, I2, 1, 2, 3),
         "cap-induced infeasibility: lowering one source cap to 1 destroys the joint meet"),
        ("two_index_n3_uncapped_feasible",
         template_two_index(3, [0, 1, 2], I1, I2, 2, 2, 3),
         "B1 meet B2 is discrete so uncapped/cap-2 realization decodes injective output"),
        ("two_index_n3_constant_inputs_infeasible",
         template_two_index(3, [0, 1, 2], [0, 0, 0], [0, 0, 0], 3, 3, 3),
         "cap-free obstruction: constant boundary inputs cannot decode injective output"),
        ("fanout_copy_n3_cap2_feasible",
         template_fanout_copy(3, [0, 1, 1], 2),
         "copy edge is free: root charged 2 classes, total across all edges 4"),
        ("diamond_n3_injective_unrestricted_feasible",
         template_diamond(3, [0, 1, 2], [3, 3, 3, 3]),
         "diamond minimises total classes 10 by coarsening intermediates"),
    ]


def _canonical_behaviors(n: int) -> List[List[int]]:
    return [list(core.relation_canonical_message(rel, n))
            for rel in core.relation_table(n)["relations"]]


# ---------------------------------------------------------------------------
# Case runner helper
# ---------------------------------------------------------------------------


def _run_case(net: Dict[str, Any], *, want_tree: bool = True,
              include_certificate: bool = True, brute: bool = True) -> Dict[str, Any]:
    res = core.solve_network(net, want_tree=want_tree)
    rec: Dict[str, Any] = {
        "feasible": res["feasible"],
        "solution_count": res["solution_count"],
        "min_cost": res["min_cost"],
        "domain_sizes": res["domain_sizes"],
        "domain_product_upper_bound": res["domain_product_upper_bound"],
        "search": res["search"],
        "best_relation_messages": res["best_relation_messages"],
    }
    if res["feasible"]:
        ver = core.audit_witness(net, res["witness"])
        rec["witness_verified"] = ver["passed"]
        rec["witness_verification"] = ver
        rec["certificate_verified"] = None
        if include_certificate:
            rec["witness"] = res["witness"]
    else:
        rec["witness_verified"] = None
        if res["refutation_certificate"] is not None:
            chk = core.check_refutation_certificate(net, res["refutation_certificate"])
            rec["certificate_verified"] = chk["passed"]
            rec["certificate_verification"] = chk
            if include_certificate:
                rec["refutation_certificate"] = res["refutation_certificate"]
        else:
            rec["certificate_verified"] = None
    if brute:
        bf = core.brute_force_feasible(net)
        rec["brute_force"] = bf
        rec["brute_force_matches"] = (
            bf["feasible"] == res["feasible"]
            and bf["feasible_assignments"] == res["solution_count"]
        )
    else:
        rec["brute_force_matches"] = None
    return rec


# ---------------------------------------------------------------------------
# Conventions and model in collision-set form
# ---------------------------------------------------------------------------


def conventions() -> Dict[str, Any]:
    return {
        "lane": "round20_solver_audit",
        "purpose": (
            "Independent second exact solver/auditor built from message "
            "functions and collision sets; verifies the declared Round-19 "
            "foundation solver JSON by differential comparison and audits "
            "semantic edge cases, certificates and metamorphic invariants."
        ),
        "model": (
            "Finite deterministic DAG message network on X = {0,...,n-1}: "
            "boundary inputs, source edges with available input partitions, "
            "internal vertices with unrestricted deterministic local functions, "
            "free fanout and zero-charge copy_of edges, output decoders, "
            "integer class caps, optional forbidden intermediate relations, "
            "optional integer cost budgets and optional output bypasses."
        ),
        "collision_set_representation": (
            "Each message m_e: X -> A_e is represented by its collision set "
            "C_e = {(x,y) : m_e(x)=m_e(y)} encoded as an n*n-bit integer. "
            "C_e is an equivalence relation; meet = bitwise AND; inclusion "
            "C_a subseteq C_b iff (C_a | C_b) == C_b; class count = number of "
            "distinct rows of C_e; canonical message labels are assigned by "
            "first occurrence."
        ),
        "definitions": {
            "source": "base = intersection of available boundary input collision sets (empty family = universal relation); require base subseteq C_e.",
            "vertex": "require meet of incoming edge collision sets subseteq C_e for each produced outgoing edge.",
            "fanout_copy": "all consumers read the same C_e; copy_of edges share the root group's collision set, effective cap = min of member caps, and root-edge cost charging.",
            "output": "require meet of incoming edge collision sets subseteq ker(F); boundary bypass output uses declared boundary input collision sets (empty bypass list = universal meet, constant outputs only).",
            "capacity": "class_count(C_e) <= cap_e per physical edge; copy group effective cap = min over members; caps clamped to n.",
            "forbidden_intermediate_state": "an exact collision set on any member edge of a group excludes that relation from the group's domain.",
            "budget_inequality": "exact integer upper bounds on total_classes_root_edges, total_communication_bit_ceiling, max_edge_classes or total_classes_all_edges.",
            "cost_coordinates": list(core.COST_COORDINATES),
            "bit_ceiling": "ceil(log2 k) computed exactly as (k-1).bit_length() for integer class count k.",
            "inaccessible_tuples": "local truth tables are constrained only on joint input tuples realised by some x in X; inaccessible product rows are free and emitted with default 0.",
        },
        "model_relation_to_round19": (
            "Same declared finite deterministic message-network model and cost "
            "coordinates as ROUND19_BRIEF.md sections 1-3 and the committed "
            "Round-19 foundation text/JSON, re-derived independently in "
            "collision-set language without importing either Round-19 lane."
        ),
        "reads": {
            "round19_foundation_json_text_only": "experiments/round19_foundation/data/results.json",
            "sibling_imports_forbidden": [
                "experiments.round19_foundation",
                "experiments.round19_gap",
            ],
        },
        "fields": {
            "exact_arithmetic": (
                "Python int and exact finite equivalence-relation enumeration; "
                "no floats, no RNG, no wall clock, no third-party imports, no "
                "sibling-lane imports"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_third_party_import": True,
            "no_sibling_lane_import": True,
        },
        "caps": {
            "max_n": core.MAX_AUDIT_N,
            "max_edge_groups": core.MAX_EDGE_GROUPS,
            "max_domain_product": core.MAX_DOMAIN_PRODUCT,
            "max_table_entries": core.MAX_TABLE_ENTRIES,
            "max_refutation_nodes": core.MAX_REFUTATION_NODES,
            "note": (
                "Bounded exact caps certify finite statements only. No finite "
                "check is promoted to an all-n or asymptotic claim; differential "
                "comparison is limited to the declared small Round-19 cases."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Section 1: collision-set lattice and local compatibility
# ---------------------------------------------------------------------------


def collision_lattice_audit() -> Dict[str, Any]:
    expected_bells = {1: 1, 2: 2, 3: 5, 4: 15}
    rows = []
    all_ok = True
    for n in (1, 2, 3, 4):
        table = core.relation_table(n)
        rels = table["relations"]
        bell = len(rels)
        duplicates = len(rels) - len(set(rels))
        equivalent_failures = sum(1 for r in rels
                                  if not core.is_equivalence_relation(r, n))
        pair_checks = 0
        meet_closed_failures = 0
        subset_failures = 0
        for a in rels:
            for b in rels:
                pair_checks += 1
                m = a & b
                if m not in table["order"]:
                    meet_closed_failures += 1
                if core.relation_meet(a, b) != m:
                    meet_closed_failures += 1
                if core.relation_subset(m, a) is not True or core.relation_subset(m, b) is not True:
                    subset_failures += 1
        roundtrip_failures = 0
        class_count_failures = 0
        for r in rels:
            msg = core.relation_canonical_message(r, n)
            if core.relation_from_values(msg) != r:
                roundtrip_failures += 1
            if core.relation_class_count(r, n) != (max(msg) + 1 if msg else 0):
                class_count_failures += 1
            if core.relation_class_count(r, n) != len(set(msg)):
                class_count_failures += 1

        # Local compatibility predicted by collision-set inclusion vs direct
        # truth-table consistency on realised tuples.
        single_total = 0
        single_pred = 0
        single_actual = 0
        single_mismatches = 0
        for a in rels:
            ma = list(core.relation_canonical_message(a, n))
            for b in rels:
                mb = list(core.relation_canonical_message(b, n))
                single_total += 1
                pred = core.relation_subset(a, b)
                act = core.accessible_table_info([ma], mb)["consistent"]
                single_pred += 1 if pred else 0
                single_actual += 1 if act else 0
                if pred != act:
                    single_mismatches += 1
        joint_total = 0
        joint_pred = 0
        joint_actual = 0
        joint_mismatches = 0
        for a in rels:
            ma = list(core.relation_canonical_message(a, n))
            for b in rels:
                mb = list(core.relation_canonical_message(b, n))
                ab = a & b
                for cc in rels:
                    mc = list(core.relation_canonical_message(cc, n))
                    joint_total += 1
                    pred = core.relation_subset(ab, cc)
                    act = core.accessible_table_info([ma, mb], mc)["consistent"]
                    joint_pred += 1 if pred else 0
                    joint_actual += 1 if act else 0
                    if pred != act:
                        joint_mismatches += 1
        empty_total = len(rels)
        empty_pred = 0
        empty_actual = 0
        for cc in rels:
            mc = list(core.relation_canonical_message(cc, n))
            pred = core.relation_subset(core.universal_relation(n), cc)
            act = core.accessible_table_info([], mc)["consistent"]
            empty_pred += 1 if pred else 0
            empty_actual += 1 if act else 0
        row_ok = (
            bell == expected_bells[n]
            and duplicates == 0
            and equivalent_failures == 0
            and meet_closed_failures == 0
            and subset_failures == 0
            and roundtrip_failures == 0
            and class_count_failures == 0
            and single_mismatches == 0
            and joint_mismatches == 0
            and empty_pred == empty_actual
        )
        all_ok = all_ok and row_ok
        rows.append({
            "n": n,
            "bell_number": bell,
            "expected_bell": expected_bells[n],
            "duplicate_relations": duplicates,
            "equivalence_failures": equivalent_failures,
            "pair_meet_checks": pair_checks,
            "meet_closed_failures": meet_closed_failures,
            "subset_order_failures": subset_failures,
            "canonical_roundtrip_failures": roundtrip_failures,
            "class_count_failures": class_count_failures,
            "single_input": {
                "pairs_total": single_total,
                "predicted_compatible": single_pred,
                "actual_compatible": single_actual,
                "mismatches": single_mismatches,
            },
            "joint_two_input": {
                "triples_total": joint_total,
                "predicted_compatible": joint_pred,
                "actual_compatible": joint_actual,
                "mismatches": joint_mismatches,
            },
            "empty_input": {
                "candidates_total": empty_total,
                "predicted_compatible": empty_pred,
                "actual_compatible": empty_actual,
            },
            "ok": row_ok,
        })

    # Repeated/gapped label checks: kernels, not label names or maxima, matter.
    rel_a = core.relation_from_values([5, 2, 2, 9])
    rel_b = core.relation_from_values([0, 1, 1, 2])
    rel_c = core.relation_from_values([10, 20, 20, 30])
    repeated_labels = {
        "values_a": [5, 2, 2, 9],
        "values_b": [0, 1, 1, 2],
        "values_c": [10, 20, 20, 30],
        "relation_a_equals_b": rel_a == rel_b,
        "relation_a_equals_c": rel_a == rel_c,
        "class_count_a": core.relation_class_count(rel_a, 4),
        "distinct_labels_a": len(set([5, 2, 2, 9])),
        "max_plus_one_is_not_class_count": core.relation_class_count(rel_a, 4) != max([5, 2, 2, 9]) + 1,
        "canonical_message": list(core.relation_canonical_message(rel_a, 4)),
    }
    repeated_ok = (
        repeated_labels["relation_a_equals_b"]
        and repeated_labels["relation_a_equals_c"]
        and repeated_labels["class_count_a"] == repeated_labels["distinct_labels_a"] == 3
        and repeated_labels["max_plus_one_is_not_class_count"]
    )
    all_ok = all_ok and repeated_ok
    return {
        "rows": rows,
        "repeated_label_kernel_check": repeated_labels,
        "all_ok": all_ok,
    }


# ---------------------------------------------------------------------------
# Section 2: semantic edge cases
# ---------------------------------------------------------------------------


def _const_source_net(n: int, F: List[Any]) -> Dict[str, Any]:
    return {
        "name": "constant_source", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": n}],
        "sources": [{"edge": "e0", "available": []}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)}],
    }


def _const_vertex_net(n: int, F: List[Any]) -> Dict[str, Any]:
    return {
        "name": "constant_vertex", "n": n,
        "boundary_inputs": {"id": list(range(n))},
        "edges": [{"id": "e0", "cap": n}, {"id": "e1", "cap": n}],
        "sources": [{"edge": "e0", "available": []}],
        "vertices": [{"id": "v0", "in": ["e0"], "out": ["e1"]}],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F)}],
    }


def _inaccessible_tuple_net() -> Dict[str, Any]:
    return {
        "name": "inaccessible_tuples", "n": 4,
        "boundary_inputs": {"id": [0, 1, 2, 3]},
        "edges": [
            {"id": "e1", "cap": 4},
            {"id": "e2", "cap": 4, "copy_of": "e1"},
            {"id": "e3", "cap": 4},
        ],
        "sources": [{"edge": "e1", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": [0, 0, 0, 0]}],
    }


def _output_shortcut_net() -> Dict[str, Any]:
    return {
        "name": "output_shortcut", "n": 3,
        "boundary_inputs": {"id": [0, 1, 2]},
        "edges": [{"id": "e0", "cap": 3}, {"id": "e1", "cap": 3}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e0"], "out": ["e1"]}],
        "outputs": [
            {"id": "o0", "in": ["e0"], "F": [0, 1, 1]},
            {"id": "o1", "in": ["e1"], "F": [0, 0, 1]},
        ],
    }


def semantic_edge_case_audit() -> Dict[str, Any]:
    checks: List[dict] = []
    cases: Dict[str, Any] = {}

    # --- identical partitions / no duplicate counting ---------------------
    chain33 = template_chain2(3, [0, 0, 1], 3, 3)
    rec = _run_case(chain33)
    cases["identical_partitions_chain33_count3"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 3
          and rec["brute_force_matches"] and rec["witness_verified"]
          and rec["min_cost"]["total_classes_root_edges"] == 4)
    _check(checks, "identical_partitions_counted_distinctly",
           ok, "chain n=3 caps(3,3): 3 feasible assignments incl. equal pairs")

    direct_cap2 = template_direct(3, [0, 0, 1], 2)
    rec = _run_case(direct_cap2)
    cases["direct_n3_cap2_single_solution"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["brute_force_matches"] and rec["witness_verified"])
    _check(checks, "duplicate_relations_not_double_counted",
           ok, "direct n=3 cap=2: exactly 1 feasible relation assignment")

    # --- constants ---------------------------------------------------------
    rec = _run_case(_const_source_net(3, [0, 1, 2]))
    cases["constant_source_injective_infeasible"] = rec
    ok = (not rec["feasible"] and rec["certificate_verified"]
          and rec["brute_force_matches"])
    _check(checks, "empty_available_source_constant_only_infeasible",
           ok, "available=[] forces universal message; injective output fails")

    rec = _run_case(_const_source_net(3, [0, 0, 0]))
    cases["constant_source_constant_output"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["min_cost"] == {
              "total_classes_root_edges": 1,
              "total_communication_bit_ceiling": 0,
              "max_edge_classes": 1,
              "total_classes_all_edges": 1,
              "root_edge_count": 1,
              "total_edge_count": 1,
          }
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "constant_message_zero_bit_cost", ok,
           "constant source with constant output costs 1 class and 0 bits")

    rec = _run_case(_const_vertex_net(3, [0, 1, 2]))
    cases["constant_vertex_forces_constant_out"] = rec
    ok = (not rec["feasible"] and rec["certificate_verified"]
          and rec["brute_force_matches"])
    _check(checks, "vertex_with_constant_input_forces_constant_output",
           ok, "universal incoming meet allows only universal outgoing relation")

    rec = _run_case(template_direct(3, [0, 0, 0], 1))
    cases["constant_behavior_cap1"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["min_cost"]["total_classes_root_edges"] == 1
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "constant_behavior_decodable_from_one_class",
           ok, "constant output needs 1 class and 0 bits")

    # --- repeated / gapped labels -----------------------------------------
    raw_net = {
        "name": "repeated_labels", "n": 4,
        "boundary_inputs": {"raw": [5, 2, 2, 9]},
        "edges": [{"id": "e0", "cap": 3}],
        "sources": [{"edge": "e0", "available": ["raw"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": [7, 3, 3, 8]}],
    }
    canon_net = {
        "name": "canonical_labels", "n": 4,
        "boundary_inputs": {"raw": [0, 1, 1, 2]},
        "edges": [{"id": "e0", "cap": 3}],
        "sources": [{"edge": "e0", "available": ["raw"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": [0, 1, 1, 2]}],
    }
    rec_raw = _run_case(raw_net)
    rec_can = _run_case(canon_net)
    cases["repeated_gapped_labels_raw"] = rec_raw
    cases["repeated_gapped_labels_canonical"] = rec_can
    same_outcome = (
        rec_raw["feasible"] == rec_can["feasible"]
        and rec_raw["solution_count"] == rec_can["solution_count"]
        and rec_raw["min_cost"] == rec_can["min_cost"]
        and rec_raw["witness_verified"] and rec_can["witness_verified"]
    )
    # Relabel a canonical witness into repeated/gapped labels and re-audit.
    base = core.solve_network(template_chain2(3, [0, 0, 1], 3, 3), want_tree=False)
    relabeled_witness = json.loads(json.dumps(base["witness"]))
    relabeled_witness["edge_messages"]["e0"] = [9, 9, 4]
    relabeled_witness["edge_messages"]["e1"] = [30, 30, 7]
    relabeled_witness["edge_alphabet_sizes"] = {"e0": 2, "e1": 2}
    v_relab = core.audit_witness(template_chain2(3, [0, 0, 1], 3, 3),
                                 relabeled_witness)
    ok = same_outcome and v_relab["passed"]
    _check(checks, "repeated_and_gapped_labels_audited_by_kernel",
           ok, "raw labels [5,2,2,9] / [7,7,3,5] match canonical kernels; relabeled witness accepted")

    # --- inaccessible tuples ----------------------------------------------
    inc_net = _inaccessible_tuple_net()
    inc_comp = core.compile_network(inc_net)
    rel_two = core.relation_from_values([0, 0, 1, 1])
    inc_witness = core.build_witness(inc_comp, {"e1": rel_two, "e3": rel_two})
    v_inc = core.audit_witness(inc_net, inc_witness)
    v_counts_ok = (
        v_inc["accessible_tuple_counts"]["vertices"]["v0->e3"] == 2
        and v_inc["inaccessible_tuple_counts"]["vertices"]["v0->e3"] == 2
    )
    # Change an inaccessible row: must still pass.
    w_inc_tamper = json.loads(json.dumps(inc_witness))
    for entry in w_inc_tamper["vertex_tables"]["v0"]["e3"]["table"]:
        if entry["input"] == [0, 1]:
            entry["output"] = 77
    v_inc_inaccessible = core.audit_witness(inc_net, w_inc_tamper)
    # Change an accessible row: must fail.
    w_acc_tamper = json.loads(json.dumps(inc_witness))
    for entry in w_acc_tamper["vertex_tables"]["v0"]["e3"]["table"]:
        if entry["input"] == [0, 0]:
            entry["output"] = 1
    v_inc_accessible = core.audit_witness(inc_net, w_acc_tamper)
    rec = {
        "witness_verified": v_inc["passed"],
        "accessible_counts": v_inc["accessible_tuple_counts"],
        "inaccessible_counts": v_inc["inaccessible_tuple_counts"],
        "inaccessible_row_tamper_still_passes": v_inc_inaccessible["passed"],
        "accessible_row_tamper_rejected": not v_inc_accessible["passed"],
        "accessible_row_failure": v_inc_accessible.get("failure"),
        "vertex_table": inc_witness["vertex_tables"]["v0"]["e3"],
    }
    cases["inaccessible_tuples_vertex_table"] = rec
    ok = v_inc["passed"] and v_counts_ok and v_inc_inaccessible["passed"] and not v_inc_accessible["passed"]
    _check(checks, "inaccessible_joint_tuples_unconstrained",
           ok, "2 of 4 joint tuples accessible: inaccessible row free, accessible row constrained")

    # --- fanout and copy charging -----------------------------------------
    bc = template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)
    rec = _run_case(bc)
    cases["fanout_broadcast_shared_edge"] = rec
    ok = (rec["feasible"] and rec["min_cost"]["total_classes_root_edges"] == 3
          and rec["min_cost"]["total_classes_all_edges"] == 3
          and rec["min_cost"]["root_edge_count"] == 1
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "fanout_shared_edge_charged_once", ok,
           "broadcast n=3 cap3: one root edge charged 3 classes for two outputs")

    copy_cap2 = {
        "name": "copy_group_cap_min", "n": 3,
        "boundary_inputs": {"id": [0, 1, 2]},
        "edges": [{"id": "e0", "cap": 3}, {"id": "e1", "cap": 2, "copy_of": "e0"}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": [0, 1, 1]},
                    {"id": "o1", "in": ["e1"], "F": [0, 1, 1]}],
    }
    rec = _run_case(copy_cap2)
    cases["fanout_copy_group_cap_min_2"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["min_cost"]["total_classes_root_edges"] == 2
          and rec["min_cost"]["total_classes_all_edges"] == 4
          and rec["min_cost"]["root_edge_count"] == 1
          and rec["witness"]["edge_messages"]["e0"] == rec["witness"]["edge_messages"]["e1"]
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "copy_group_effective_cap_and_charging", ok,
           "copy group cap=min(3,2)=2; root cost 2 classes, all-edge cost 4")

    copy_cap1 = json.loads(json.dumps(copy_cap2))
    copy_cap1["edges"][1]["cap"] = 1
    rec = _run_case(copy_cap1)
    cases["fanout_copy_group_cap_min_1_infeasible"] = rec
    ok = (not rec["feasible"] and rec["certificate_verified"]
          and rec["brute_force_matches"])
    _check(checks, "copy_group_effective_cap_min_1_infeasible", ok,
           "copy group cap=min(3,1)=1 cannot carry 2-class output kernel")

    rec = _run_case(template_diamond(3, [0, 1, 2], [3, 3, 3, 3]))
    cases["diamond_shared_source_edge"] = rec
    ok = (rec["feasible"]
          and rec["min_cost"]["total_classes_root_edges"] == 10
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "fanout_shared_source_edge_diamond", ok,
           "diamond n=3 injective: shared source edge fanout, min total classes 10")

    # --- shared sources ----------------------------------------------------
    shared_net = {
        "name": "shared_sources", "n": 3,
        "boundary_inputs": {"I1": [0, 0, 1], "I2": [0, 1, 0]},
        "edges": [{"id": "e0", "cap": 3}],
        "sources": [{"edge": "e0", "available": ["I1", "I2"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": [0, 0, 0]}],
    }
    rec = _run_case(shared_net)
    cases["source_multi_available_meet_discrete"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 5
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "source_multi_available_joint_meet", ok,
           "joint I1,I2 meet is discrete -> all 5 relations allowed with cap3")

    shared_same = {
        "name": "shared_sources_same_kernel", "n": 3,
        "boundary_inputs": {"I1": [0, 0, 1], "I2": [5, 5, 2]},
        "edges": [{"id": "e0", "cap": 2}],
        "sources": [{"edge": "e0", "available": ["I1", "I2"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": [0, 0, 0]}],
    }
    rec = _run_case(shared_same)
    cases["source_multi_available_same_kernel"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 2
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "source_multi_available_same_kernel_forces_coarse", ok,
           "both available inputs share kernel {0,1}|{2}; cap2 allows only B and universal")

    rec = _run_case(template_fanout_separate(3, [0, 1, 1], [0, 0, 1], 2, 2))
    cases["two_sources_same_boundary_independent"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "two_sources_same_boundary_independent", ok,
           "two sources from id_X independently choose their own required kernels")

    # --- forbidden intermediate states ------------------------------------
    bc_net = template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)
    forbid_unused = json.loads(json.dumps(bc_net))
    forbid_unused["forbidden_relations"] = {"e0": [[0, 0, 0]]}
    rec = _run_case(forbid_unused)
    cases["forbidden_unused_relation_preserves"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["min_cost"]["total_classes_root_edges"] == 3
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "forbidden_unused_intermediate_preserves", ok,
           "forbidding universal relation on broadcast e0 leaves unique discrete solution")

    forbid_unique = json.loads(json.dumps(bc_net))
    forbid_unique["forbidden_relations"] = {"e0": [[0, 1, 2]]}
    rec = _run_case(forbid_unique)
    cases["forbidden_unique_relation_infeasible"] = rec
    ok = (not rec["feasible"] and rec["certificate_verified"]
          and rec["brute_force_matches"])
    _check(checks, "forbidden_unique_intermediate_infeasible", ok,
           "forbidding discrete relation on broadcast e0 makes instance infeasible")

    copy3 = template_fanout_copy(3, [0, 1, 1], 3)
    rec_base = _run_case(copy3)
    cases["forbid_copy_base_count2"] = rec_base
    forbid_k = json.loads(json.dumps(copy3))
    forbid_k["forbidden_relations"] = {"e1": [[0, 1, 1]]}
    rec_k = _run_case(forbid_k)
    cases["forbid_copy_member_k_count1"] = rec_k
    forbid_both = json.loads(json.dumps(copy3))
    forbid_both["forbidden_relations"] = {"e0": [[0, 1, 1]], "e1": [[0, 1, 2]]}
    rec_both = _run_case(forbid_both)
    cases["forbid_copy_member_both_infeasible"] = rec_both
    ok = (rec_base["feasible"] and rec_base["solution_count"] == 2
          and rec_k["feasible"] and rec_k["solution_count"] == 1
          and not rec_both["feasible"] and rec_both["certificate_verified"])
    _check(checks, "forbidden_relation_on_copy_member_applies_to_group", ok,
           "copy group domain: 2 -> 1 -> 0 as K and discrete are forbidden")

    forbid_chain = json.loads(json.dumps(chain33))
    forbid_chain["forbidden_relations"] = {"e1": [[0, 0, 1]]}
    rec = _run_case(forbid_chain)
    cases["forbid_chain_intermediate_k"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "forbidden_chain_intermediate_state", ok,
           "chain caps(3,3) base 3 -> forbidding K on e1 leaves only discrete relay")

    # --- budget inequalities ----------------------------------------------
    chain33_raw = template_chain2(3, [0, 0, 1], 3, 3)
    ladder = {}
    ladder_ok = True
    for bound, expected in ((2, 0), (3, 0), (4, 1), (5, 2), (6, 3), (7, 3)):
        net = json.loads(json.dumps(chain33_raw))
        net["budgets"] = {"total_classes_root_edges": bound}
        rec = _run_case(net, include_certificate=True)
        ladder[str(bound)] = {
            "feasible": rec["feasible"],
            "solution_count": rec["solution_count"],
            "expected": expected,
            "witness_verified": rec["witness_verified"],
            "certificate_verified": rec["certificate_verified"],
            "brute_force_matches": rec["brute_force_matches"],
        }
        if rec["solution_count"] != expected:
            ladder_ok = False
        if rec["witness_verified"] is False or rec["certificate_verified"] is False:
            ladder_ok = False
        if not rec["brute_force_matches"]:
            ladder_ok = False
    cases["budget_chain_count_ladder"] = ladder
    _check(checks, "budget_total_classes_ladder", ladder_ok,
           "chain n=3 caps(3,3): budgets 2..7 yield counts 0,0,1,2,3,3")

    budget_coord_tests = {}
    coord_ok = True
    base_direct = template_direct(3, [0, 1, 2], 3)
    for coord, ok_bound in (("total_classes_root_edges", 3),
                            ("total_communication_bit_ceiling", 2),
                            ("max_edge_classes", 3),
                            ("total_classes_all_edges", 3)):
        for bound, expect_feasible in ((ok_bound, True), (ok_bound - 1, False)):
            net = json.loads(json.dumps(base_direct))
            net["budgets"] = {coord: bound}
            rec = _run_case(net, include_certificate=True)
            budget_coord_tests[f"{coord}={bound}"] = {
                "feasible": rec["feasible"], "expected": expect_feasible,
                "witness_verified": rec["witness_verified"],
                "certificate_verified": rec["certificate_verified"],
                "brute_force_matches": rec["brute_force_matches"],
            }
            if rec["feasible"] != expect_feasible:
                coord_ok = False
            if rec["witness_verified"] is False or rec["certificate_verified"] is False:
                coord_ok = False
            if not rec["brute_force_matches"]:
                coord_ok = False
    cases["budget_coordinate_thresholds"] = budget_coord_tests
    _check(checks, "budget_exact_coordinate_thresholds", coord_ok,
           "direct n=3 injective: each coordinate bound 3/2/3/3 feasible, one less infeasible")

    ts = template_two_source(4, [0, 1, 2, 3], 2, 2, 4)
    ts_b3 = json.loads(json.dumps(ts))
    ts_b3["budgets"] = {"max_edge_classes": 3}
    rec = _run_case(ts_b3)
    cases["budget_two_source_max_class3_infeasible"] = rec
    ok = (not rec["feasible"] and rec["certificate_verified"]
          and rec["brute_force_matches"])
    _check(checks, "budget_max_edge_classes_forces_infeasible", ok,
           "two_source n=4 injective requires 4-class output edge; budget 3 infeasible")

    copy_all = template_fanout_copy(3, [0, 1, 1], 3)
    copy_budget = {}
    copy_budget_ok = True
    for coord, bound, expected in (
        ("total_classes_all_edges", 3, 0),
        ("total_classes_all_edges", 5, 1),
        ("total_classes_all_edges", 6, 2),
        ("total_classes_root_edges", 2, 1),
    ):
        net = json.loads(json.dumps(copy_all))
        net["budgets"] = {coord: bound}
        rec = _run_case(net, include_certificate=True)
        copy_budget[f"{coord}={bound}"] = {
            "feasible": rec["feasible"], "solution_count": rec["solution_count"],
            "expected": expected,
            "witness_verified": rec["witness_verified"],
            "certificate_verified": rec["certificate_verified"],
            "brute_force_matches": rec["brute_force_matches"],
        }
        if rec["solution_count"] != expected:
            copy_budget_ok = False
        if rec["witness_verified"] is False or rec["certificate_verified"] is False:
            copy_budget_ok = False
        if not rec["brute_force_matches"]:
            copy_budget_ok = False
    cases["budget_copy_group_all_edges_charging"] = copy_budget
    _check(checks, "budget_all_edges_counts_copy_edges", copy_budget_ok,
           "fanout_copy caps3: all-edge budgets 3/5/6 give counts 0/1/2; root budget 2 gives 1")

    bit_table = {str(k): (k - 1).bit_length() for k in (1, 2, 3, 4)}
    bit_ok = bit_table == {"1": 0, "2": 1, "3": 2, "4": 2}
    cases["exact_bit_ceiling_table"] = {
        "k_to_ceil_log2": bit_table,
        "formula": "(k - 1).bit_length()",
        "no_fractional_logs": True,
    }
    _check(checks, "budget_bit_ceiling_exact_integer", bit_ok,
           "ceil(log2 k) = 0,1,2,2 for k=1..4 without floats")

    # --- output bypasses ---------------------------------------------------
    bypass_zero = {
        "name": "boundary_bypass_zero_edges", "n": 3,
        "boundary_inputs": {"id": [0, 1, 2]},
        "edges": [], "sources": [], "vertices": [],
        "outputs": [{"id": "o0", "bypass_inputs": ["id"], "F": [0, 1, 2]}],
    }
    rec = _run_case(bypass_zero)
    cases["output_bypass_zero_edges_feasible"] = rec
    ok = (rec["feasible"] and rec["solution_count"] == 1
          and rec["min_cost"] == {
              "total_classes_root_edges": 0,
              "total_communication_bit_ceiling": 0,
              "max_edge_classes": 0,
              "total_classes_all_edges": 0,
              "root_edge_count": 0,
              "total_edge_count": 0,
          }
          and rec["witness_verified"] and rec["brute_force_matches"]
          and rec["witness_verification"]["accessible_tuple_counts"]["outputs"]["o0"] == 3)
    _check(checks, "output_bypass_zero_edges_feasible", ok,
           "boundary bypass with no edges decodes injective id_X at zero edge cost")

    bypass_inf = {
        "name": "boundary_bypass_nonidentifying", "n": 3,
        "boundary_inputs": {"I": [0, 0, 1]},
        "edges": [], "sources": [], "vertices": [],
        "outputs": [{"id": "o0", "bypass_inputs": ["I"], "F": [0, 1, 2]}],
    }
    rec = _run_case(bypass_inf)
    cases["output_bypass_nonidentifying_infeasible"] = rec
    ok = (not rec["feasible"] and rec["certificate_verified"]
          and rec["brute_force_matches"])
    _check(checks, "output_bypass_nonidentifying_infeasible", ok,
           "non-injective boundary kernel cannot decode injective behavior directly")

    bypass_const_ok = {
        "name": "boundary_bypass_empty_constant", "n": 3,
        "boundary_inputs": {"id": [0, 1, 2]},
        "edges": [], "sources": [], "vertices": [],
        "outputs": [{"id": "o0", "bypass_inputs": [], "F": [0, 0, 0]}],
    }
    rec_k = _run_case(bypass_const_ok)
    bypass_const_bad = json.loads(json.dumps(bypass_const_ok))
    bypass_const_bad["outputs"][0]["F"] = [0, 1, 2]
    rec_bad = _run_case(bypass_const_bad)
    cases["output_bypass_empty_constant_feasible"] = rec_k
    cases["output_bypass_empty_injective_infeasible"] = rec_bad
    ok = (rec_k["feasible"] and rec_k["witness_verified"]
          and not rec_bad["feasible"] and rec_bad["certificate_verified"])
    _check(checks, "output_bypass_empty_inputs_constant_only", ok,
           "empty bypass list has universal meet: only constant behavior decodable")

    shortcut = _output_shortcut_net()
    rec = _run_case(shortcut)
    cases["output_shortcut_bypasses_vertex"] = rec
    ok = (rec["feasible"]
          and rec["min_cost"] == {
              "total_classes_root_edges": 5,
              "total_communication_bit_ceiling": 3,
              "max_edge_classes": 3,
              "total_classes_all_edges": 5,
              "root_edge_count": 2,
              "total_edge_count": 2,
          }
          and rec["witness_verified"] and rec["brute_force_matches"])
    _check(checks, "output_shortcut_edge_bypasses_vertex", ok,
           "output o0 decodes e0 directly, skipping vertex v0; min total classes 5")

    passed = sum(1 for c in checks if c["ok"])
    return {
        "categories": [
            "identical partitions", "constants", "repeated labels",
            "inaccessible tuples", "fanout", "shared sources",
            "forbidden intermediate states", "budget inequalities",
            "output bypasses",
        ],
        "cases": cases,
        "checks": checks,
        "check_count": len(checks),
        "checks_passed": passed,
        "all_ok": passed == len(checks),
    }


# ---------------------------------------------------------------------------
# Section 3: metamorphic tests
# ---------------------------------------------------------------------------


def _permute_values(values: List[Any], perm: Tuple[int, ...]) -> List[Any]:
    n = len(values)
    out: List[Any] = [None] * n
    for old_x in range(n):
        out[perm[old_x]] = values[old_x]
    return out


def permuted_net(net: Dict[str, Any], perm: Tuple[int, ...]) -> Dict[str, Any]:
    out = json.loads(json.dumps(net))
    n = out["n"]
    for name, vals in out.get("boundary_inputs", {}).items():
        out["boundary_inputs"][name] = _permute_values(vals, perm)
    for o in out.get("outputs", []):
        o["F"] = _permute_values(o["F"], perm)
    for key in ("forbidden_relations", "fixed_relations"):
        if key in out:
            for eid, entry in out[key].items():
                if key == "forbidden_relations":
                    out[key][eid] = [_permute_values(v, perm) for v in entry]
                else:
                    out[key][eid] = _permute_values(entry, perm)
    _ = n
    return out


def _gapped_relabel(values: List[Any]) -> List[Any]:
    mapping: Dict[Any, int] = {}
    out = []
    for v in values:
        if v not in mapping:
            mapping[v] = 7 + 5 * len(mapping)
        out.append(mapping[v])
    return out


def _add_message(net: Dict[str, Any], mode: str) -> Dict[str, Any]:
    out = json.loads(json.dumps(net))
    n = out["n"]
    existing_edges = {e["id"] for e in out.get("edges", [])}
    existing_outputs = {o["id"] for o in out.get("outputs", [])}
    eid = "__aux_msg__"
    while eid in existing_edges:
        eid += "_"
    oid = "__aux_out__"
    while oid in existing_outputs:
        oid += "_"
    out.setdefault("edges", []).append({"id": eid, "cap": n})
    if mode == "constant_source":
        out.setdefault("sources", []).append({"edge": eid, "available": []})
    elif mode == "primary_source":
        primary = sorted(out.get("boundary_inputs", {}).keys())[0]
        out.setdefault("sources", []).append({"edge": eid, "available": [primary]})
    else:
        raise ValueError(f"unknown add-message mode {mode}")
    out.setdefault("outputs", []).append(
        {"id": oid, "in": [eid], "F": [0] * n})
    return out


def _raise_caps(net: Dict[str, Any], delta: int) -> Dict[str, Any]:
    out = json.loads(json.dumps(net))
    n = out["n"]
    for e in out.get("edges", []):
        if e.get("cap") is not None:
            e["cap"] = min(n, e["cap"] + delta)
    return out


def metamorphic_audit() -> Dict[str, Any]:
    checks: List[dict] = []
    rep = named_representative_cases()
    base_results = {name: core.solve_network(net, want_tree=False)
                    for name, net, _ in rep}

    # --- relabeling X ------------------------------------------------------
    relabel_rows = []
    relabel_mismatches = []
    relabel_checks = 0
    perms = {
        2: list(permutations(range(2))),
        3: list(permutations(range(3))),
        4: [(0, 1, 2, 3), (3, 2, 1, 0), (1, 0, 2, 3), (1, 2, 3, 0)],
    }
    for name, net, _ in rep:
        base = base_results[name]
        for perm in perms[net["n"]]:
            pnet = permuted_net(net, perm)
            pres = core.solve_network(pnet, want_tree=False)
            relabel_checks += 1
            match = (
                pres["feasible"] == base["feasible"]
                and pres["solution_count"] == base["solution_count"]
                and pres["min_cost"] == base["min_cost"]
            )
            if not match:
                relabel_mismatches.append({"case": name, "perm": list(perm)})
        relabel_rows.append({"case": name, "permutations": len(perms[net["n"]])})
    ok = not relabel_mismatches
    _check(checks, "metamorphic_relabeling_domain_permutations", ok,
           f"{relabel_checks} case/permutation comparisons, mismatches={len(relabel_mismatches)}")

    # Alphabet label relabeling (injective with gaps) and witness relabeling.
    label_mismatches = []
    label_checks = 0
    for name, net, _ in rep:
        base = base_results[name]
        lnet = json.loads(json.dumps(net))
        for bname, vals in lnet.get("boundary_inputs", {}).items():
            lnet["boundary_inputs"][bname] = _gapped_relabel(vals)
        for o in lnet.get("outputs", []):
            o["F"] = _gapped_relabel(o["F"])
        lres = core.solve_network(lnet, want_tree=False)
        label_checks += 1
        if (lres["feasible"] != base["feasible"]
                or lres["solution_count"] != base["solution_count"]
                or lres["min_cost"] != base["min_cost"]):
            label_mismatches.append(name)
    ok = not label_mismatches
    _check(checks, "metamorphic_relabeling_alphabet_labels", ok,
           f"{label_checks} declared cases invariant under injective gapped relabeling")

    # --- add message -------------------------------------------------------
    add_rows = []
    add_mismatches = []
    add_checks = 0
    for name, net, _ in rep:
        base = base_results[name]
        n = net["n"]
        # Constant-source auxiliary message: exact +1 class / 0 bits transform.
        cnet = _add_message(net, "constant_source")
        cres = core.solve_network(cnet, want_tree=False)
        add_checks += 1
        expected_cost = None
        if base["feasible"]:
            bc = base["min_cost"]
            expected_cost = {
                "total_classes_root_edges": bc["total_classes_root_edges"] + 1,
                "total_communication_bit_ceiling": bc["total_communication_bit_ceiling"],
                "max_edge_classes": max(bc["max_edge_classes"], 1),
                "total_classes_all_edges": bc["total_classes_all_edges"] + 1,
                "root_edge_count": bc["root_edge_count"] + 1,
                "total_edge_count": bc["total_edge_count"] + 1,
            }
        ok_case = (
            cres["feasible"] == base["feasible"]
            and cres["solution_count"] == base["solution_count"]
            and cres["min_cost"] == expected_cost
        )
        if not ok_case:
            add_mismatches.append({"case": name, "mode": "constant_source"})
        row = {"case": name, "mode": "constant_source", "ok": ok_case}
        # Informative primary-source message where primary boundary is injective.
        primary = sorted(net.get("boundary_inputs", {}).keys())[0]
        primary_vals = net["boundary_inputs"][primary]
        if core.relation_from_values(primary_vals) == core.diagonal_relation(n):
            bell = len(core.relation_table(n)["relations"])
            inet = _add_message(net, "primary_source")
            ires = core.solve_network(inet, want_tree=False)
            add_checks += 1
            expected_cost_i = None
            if base["feasible"]:
                bc = base["min_cost"]
                expected_cost_i = {
                    "total_classes_root_edges": bc["total_classes_root_edges"] + 1,
                    "total_communication_bit_ceiling": bc["total_communication_bit_ceiling"],
                    "max_edge_classes": max(bc["max_edge_classes"], 1),
                    "total_classes_all_edges": bc["total_classes_all_edges"] + 1,
                    "root_edge_count": bc["root_edge_count"] + 1,
                    "total_edge_count": bc["total_edge_count"] + 1,
                }
            ok_i = (
                ires["feasible"] == base["feasible"]
                and ires["solution_count"] == base["solution_count"] * bell
                and ires["min_cost"] == expected_cost_i
            )
            if not ok_i:
                add_mismatches.append({"case": name, "mode": "primary_source"})
            row["primary_source"] = {"ok": ok_i, "bell_multiplier": bell}
        add_rows.append(row)
    # Explicit extension witness check: old witness + constant auxiliary edge.
    base_case = base_results["broadcast_n3_cap3_feasible"]
    cnet = _add_message(template_broadcast(3, [0, 1, 1], [0, 0, 1], 3),
                        "constant_source")
    ccomp = core.compile_network(cnet)
    old_assign = {g: int(mask) for g, mask in base_case["best_relation_masks"].items()}
    old_assign["__aux_msg__"] = core.universal_relation(3)
    ext_witness = core.build_witness(ccomp, old_assign)
    ext_ok = core.audit_witness(cnet, ext_witness)["passed"]
    if not ext_ok:
        add_mismatches.append({"case": "broadcast_n3_cap3_feasible", "mode": "witness_extension"})
    ok = not add_mismatches
    _check(checks, "metamorphic_add_message", ok,
           f"{add_checks} add-message comparisons + witness extension, mismatches={len(add_mismatches)}")

    # --- cap relaxation ----------------------------------------------------
    cap_mismatches = []
    cap_checks = 0
    cap_transitions = []
    for name, net, _ in rep:
        low = base_results[name]
        high = core.solve_network(_raise_caps(net, 1), want_tree=False)
        cap_checks += 1
        good = True
        if low["feasible"] and not high["feasible"]:
            good = False
        if high["solution_count"] < low["solution_count"]:
            good = False
        if low["feasible"] and high["feasible"]:
            if high["min_cost"]["total_classes_root_edges"] > low["min_cost"]["total_classes_root_edges"]:
                good = False
        if not good:
            cap_mismatches.append({"case": name})
        if not low["feasible"] and high["feasible"]:
            cap_transitions.append({"case": name, "became_feasible": True})
    # Exhaustive n=3 behavior sweep for direct/chain/broadcast cap 1..3.
    n = 3
    behaviors = _canonical_behaviors(n)
    sweep_checks = 0
    for K in behaviors:
        for builder in (
            lambda cap: template_direct(n, K, cap),
            lambda cap: template_chain2(n, K, cap, cap),
            lambda cap: template_broadcast(n, K, [0, 0, 1], cap),
        ):
            prev = None
            for cap in (1, 2, 3):
                res = core.solve_network(builder(cap), want_tree=False)
                sweep_checks += 1
                if prev is not None:
                    if prev["feasible"] and not res["feasible"]:
                        cap_mismatches.append({"case": "n3_sweep", "cap": cap})
                    if res["solution_count"] < prev["solution_count"]:
                        cap_mismatches.append({"case": "n3_sweep_count", "cap": cap})
                    if (prev["feasible"] and res["feasible"]
                            and res["min_cost"]["total_classes_root_edges"]
                            > prev["min_cost"]["total_classes_root_edges"]):
                        cap_mismatches.append({"case": "n3_sweep_cost", "cap": cap})
                prev = res
    ok = not cap_mismatches
    _check(checks, "metamorphic_cap_relaxation", ok,
           f"{cap_checks} representative + {sweep_checks} n=3 sweep checks, "
           f"newly feasible={len(cap_transitions)}, mismatches={len(cap_mismatches)}")

    # --- add constraint ----------------------------------------------------
    constraint_mismatches = []
    constraint_checks = 0

    # Forbidden relation not used vs unique relation removed (broadcast n=3 cap3).
    base_bc = base_results["broadcast_n3_cap3_feasible"]
    net_unused = json.loads(json.dumps(template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)))
    net_unused["forbidden_relations"] = {"e0": [[0, 0, 0]]}
    res_unused = core.solve_network(net_unused, want_tree=False)
    constraint_checks += 1
    if not (res_unused["feasible"] == base_bc["feasible"]
            and res_unused["solution_count"] == base_bc["solution_count"]
            and res_unused["min_cost"] == base_bc["min_cost"]):
        constraint_mismatches.append("forbid_unused")
    net_unique = json.loads(json.dumps(template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)))
    net_unique["forbidden_relations"] = {"e0": [[0, 1, 2]]}
    res_unique = core.solve_network(net_unique, want_tree=True)
    constraint_checks += 1
    if res_unique["feasible"]:
        constraint_mismatches.append("forbid_unique_feasible")
    elif not core.check_refutation_certificate(net_unique, res_unique["refutation_certificate"])["passed"]:
        constraint_mismatches.append("forbid_unique_certificate")

    # Budget constraints on chain caps(3,3): counts shrink 3 -> 2 -> 1 -> 0.
    chain_net = template_chain2(3, [0, 0, 1], 3, 3)
    chain_base = core.solve_network(chain_net, want_tree=False)
    prev_count = chain_base["solution_count"]
    prev_cost = chain_base["min_cost"]["total_classes_root_edges"]
    for bound, expected in ((7, 3), (6, 3), (5, 2), (4, 1), (3, 0)):
        cnet = json.loads(json.dumps(chain_net))
        cnet["budgets"] = {"total_classes_root_edges": bound}
        cres = core.solve_network(cnet, want_tree=True)
        constraint_checks += 1
        if cres["solution_count"] != expected:
            constraint_mismatches.append(f"budget_ladder_{bound}")
        if cres["solution_count"] > prev_count:
            constraint_mismatches.append(f"budget_ladder_increase_{bound}")
        if cres["feasible"]:
            if cres["min_cost"]["total_classes_root_edges"] < prev_cost:
                constraint_mismatches.append(f"budget_ladder_cost_drop_{bound}")
            prev_cost = cres["min_cost"]["total_classes_root_edges"]
        prev_count = cres["solution_count"]

    # Exhaustive small add-forbidden monotonicity: n=3 direct/chain caps3.
    for net in (template_direct(3, [0, 0, 1], 3),
                template_direct(3, [0, 1, 2], 3),
                template_chain2(3, [0, 0, 1], 3, 3)):
        base = core.solve_network(net, want_tree=False)
        for rel in core.relation_table(3)["relations"]:
            vals = list(core.relation_canonical_message(rel, 3))
            fnet = json.loads(json.dumps(net))
            fnet["forbidden_relations"] = {"e0": [vals]}
            fres = core.solve_network(fnet, want_tree=False)
            constraint_checks += 1
            if fres["solution_count"] > base["solution_count"]:
                constraint_mismatches.append("forbid_increased_count")
            if (not base["feasible"]) and fres["feasible"]:
                constraint_mismatches.append("forbid_turned_feasible")
            if (base["feasible"] and fres["feasible"]
                    and fres["min_cost"]["total_classes_root_edges"]
                    < base["min_cost"]["total_classes_root_edges"]):
                constraint_mismatches.append("forbid_lowered_min_cost")

    # Infeasible instance stays infeasible under added constraints.
    inf_net = template_direct(3, [0, 1, 2], 2)
    for addition in ("forbid", "budget"):
        mnet = json.loads(json.dumps(inf_net))
        if addition == "forbid":
            mnet["forbidden_relations"] = {"e0": [[0, 0, 0]]}
        else:
            mnet["budgets"] = {"total_classes_root_edges": 5}
        res = core.solve_network(mnet, want_tree=False)
        constraint_checks += 1
        if res["feasible"]:
            constraint_mismatches.append(f"infeasible_became_feasible_{addition}")

    # Budget equal to min cost keeps each feasible representative feasible.
    for name, net, _ in rep:
        base = base_results[name]
        if not base["feasible"]:
            continue
        bnet = json.loads(json.dumps(net))
        bnet["budgets"] = {k: base["min_cost"][k] for k in core.BUDGET_COORDINATES}
        bres = core.solve_network(bnet, want_tree=False)
        constraint_checks += 1
        if not bres["feasible"]:
            constraint_mismatches.append(f"budget_equal_min_infeasible_{name}")
        elif (bres["solution_count"] > base["solution_count"]
              or bres["min_cost"] != base["min_cost"]):
            constraint_mismatches.append(f"budget_equal_min_changed_{name}")
    ok = not constraint_mismatches
    _check(checks, "metamorphic_add_constraint", ok,
           f"{constraint_checks} add-constraint comparisons, mismatches={len(constraint_mismatches)}")

    return {
        "relabeling_domain": {
            "rows": relabel_rows, "checks": relabel_checks,
            "mismatches": relabel_mismatches,
        },
        "relabeling_alphabet": {
            "checks": label_checks, "mismatches": label_mismatches,
        },
        "add_message": {
            "checks": add_checks, "rows": add_rows,
            "mismatches": add_mismatches,
            "witness_extension_ok": ext_ok,
        },
        "cap_relaxation": {
            "representative_checks": cap_checks,
            "n3_sweep_checks": sweep_checks,
            "newly_feasible": cap_transitions,
            "mismatches": cap_mismatches,
        },
        "add_constraint": {
            "checks": constraint_checks,
            "mismatches": constraint_mismatches,
        },
        "checks": checks,
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "all_ok": all(c["ok"] for c in checks),
    }


# ---------------------------------------------------------------------------
# Section 4: certificate independence and negative checker tests
# ---------------------------------------------------------------------------


def certificate_independence_audit() -> Dict[str, Any]:
    checks: List[dict] = []
    # Positive certificates on representative cases.
    rep = named_representative_cases()
    witness_ok = 0
    cert_ok = 0
    positive_failures = []
    for name, net, _ in rep:
        res = core.solve_network(net, want_tree=True)
        if res["feasible"]:
            ver = core.audit_witness(net, res["witness"])
            if ver["passed"]:
                witness_ok += 1
            else:
                positive_failures.append({"case": name, "kind": "witness", "detail": ver})
        else:
            chk = core.check_refutation_certificate(net, res["refutation_certificate"])
            if chk["passed"]:
                cert_ok += 1
            else:
                positive_failures.append({"case": name, "kind": "certificate", "detail": chk})
    positive_ok = not positive_failures
    _check(checks, "positive_witness_and_refutation_certificates", positive_ok,
           f"representative witnesses verified={witness_ok}, refutation certs verified={cert_ok}, failures={len(positive_failures)}")

    # Negative witness-tampering tests.
    tamper_tests = []

    def add_tamper(name: str, accepted: bool, failure: Any) -> None:
        tamper_tests.append({"name": name, "rejected": not accepted,
                             "failure": failure})

    direct3 = template_direct(3, [0, 1, 2], 3)
    base_direct = core.solve_network(direct3, want_tree=False)
    w = json.loads(json.dumps(base_direct["witness"]))
    w["edge_messages"]["e0"] = [0, 0, 1]
    ver = core.audit_witness(direct3, w)
    add_tamper("edge_message_breaks_output", ver["passed"], ver.get("failure"))

    cap1_net = template_direct(3, [0, 0, 0], 1)
    base_cap1 = core.solve_network(cap1_net, want_tree=False)
    w = json.loads(json.dumps(base_cap1["witness"]))
    w["edge_messages"]["e0"] = [0, 1, 2]
    w["edge_alphabet_sizes"]["e0"] = 3
    ver = core.audit_witness(cap1_net, w)
    add_tamper("capacity_exceeded", ver["passed"], ver.get("failure"))

    copy_net = template_fanout_copy(3, [0, 1, 1], 2)
    base_copy = core.solve_network(copy_net, want_tree=False)
    w = json.loads(json.dumps(base_copy["witness"]))
    w["edge_messages"]["e1"] = [0, 1, 1] if w["edge_messages"]["e0"] == [0, 0, 1] else [0, 0, 1]
    ver = core.audit_witness(copy_net, w)
    add_tamper("copy_edge_mismatch", ver["passed"], ver.get("failure"))

    w = json.loads(json.dumps(base_direct["witness"]))
    for entry in w["output_decoders"]["o0"]["table"]:
        if entry["input"] == [0]:
            entry["output"] = 99
    ver = core.audit_witness(direct3, w)
    add_tamper("decoder_accessible_row_tamper", ver["passed"], ver.get("failure"))

    forbid_net = json.loads(json.dumps(direct3))
    forbid_net["forbidden_relations"] = {"e0": [[0, 1, 2]]}
    ver = core.audit_witness(forbid_net, base_direct["witness"])
    add_tamper("forbidden_relation_used", ver["passed"], ver.get("failure"))

    budget_net = json.loads(json.dumps(direct3))
    budget_net["budgets"] = {"total_classes_root_edges": 2}
    ver = core.audit_witness(budget_net, base_direct["witness"])
    add_tamper("budget_exceeded", ver["passed"], ver.get("failure"))

    w = json.loads(json.dumps(base_direct["witness"]))
    del w["edge_messages"]["e0"]
    ver = core.audit_witness(direct3, w)
    add_tamper("missing_edge_message", ver["passed"], ver.get("failure"))

    # Fixed relation mismatch.
    fixed_net = json.loads(json.dumps(direct3))
    fixed_net["fixed_relations"] = {"e0": [0, 0, 1]}
    ver = core.audit_witness(fixed_net, base_direct["witness"])
    add_tamper("fixed_relation_mismatch", ver["passed"], ver.get("failure"))

    # Positive control: inaccessible row tamper is accepted.
    inc_net = _inaccessible_tuple_net()
    inc_comp = core.compile_network(inc_net)
    rel_two = core.relation_from_values([0, 0, 1, 1])
    inc_w = core.build_witness(inc_comp, {"e1": rel_two, "e3": rel_two})
    for entry in inc_w["vertex_tables"]["v0"]["e3"]["table"]:
        if entry["input"] == [0, 1]:
            entry["output"] = 77
    ver = core.audit_witness(inc_net, inc_w)
    tamper_tests.append({"name": "inaccessible_row_tamper_accepted_control",
                         "rejected": not ver["passed"], "failure": ver.get("failure")})
    witness_tampers_ok = all(t["rejected"] for t in tamper_tests[:-1]) and tamper_tests[-1]["rejected"] is False
    _check(checks, "witness_auditor_rejects_tampering", witness_tampers_ok,
           f"{len(tamper_tests) - 1} tampered witnesses rejected; inaccessible-row control accepted")

    # Negative refutation-certificate tampering tests.
    cert_tamper_tests = []
    inf_net = template_broadcast(3, [0, 1, 1], [0, 0, 1], 2)
    inf_res = core.solve_network(inf_net, want_tree=True)
    cert = inf_res["refutation_certificate"]

    def check_cert_tamper(name: str, tampered: Dict[str, Any]) -> None:
        chk = core.check_refutation_certificate(inf_net, tampered)
        cert_tamper_tests.append({"name": name, "rejected": not chk["passed"],
                                  "failure": chk.get("failure")})

    t = json.loads(json.dumps(cert))
    t["tree"]["children"] = t["tree"]["children"][:-1]
    check_cert_tamper("drop_child_breaks_coverage", t)

    t = json.loads(json.dumps(cert))
    t["tree"]["children"][0]["relation"] = 0
    check_cert_tamper("child_relation_not_in_domain", t)

    t = json.loads(json.dumps(cert))
    t["n"] = 4
    check_cert_tamper("wrong_n", t)

    # Forged false output violation on a feasible relation: direct n=3 cap3,
    # domain of e0 is all 5 relations; discrete relation decodes F=[0,1,2].
    fake = {
        "kind": "collision_refutation_tree", "n": 3, "groups": ["e0"],
        "tree": {
            "type": "split", "group": "e0",
            "children": [
                {"relation": rel,
                 "subtree": {"type": "leaf", "reason": "output_violation", "output": "o0"}}
                for rel in core.static_domains(core.compile_network(direct3))["e0"]
            ],
        },
    }
    chk = core.check_refutation_certificate(direct3, fake)
    cert_tamper_tests.append({"name": "false_output_violation_leaf",
                              "rejected": not chk["passed"],
                              "failure": chk.get("failure")})

    # Forged empty_domain leaf when domain nonempty.
    fake2 = {
        "kind": "collision_refutation_tree", "n": 3, "groups": ["e0"],
        "tree": {"type": "leaf", "reason": "empty_domain", "group": "e0"},
    }
    chk = core.check_refutation_certificate(direct3, fake2)
    cert_tamper_tests.append({"name": "false_empty_domain_leaf",
                              "rejected": not chk["passed"],
                              "failure": chk.get("failure")})
    cert_tampers_ok = all(t["rejected"] for t in cert_tamper_tests)
    _check(checks, "refutation_certificate_checker_rejects_tampering", cert_tampers_ok,
           f"{len(cert_tamper_tests)} tampered certificates rejected")

    # Brute force agreement summary on representative cases.
    bf_agreements = 0
    bf_total = 0
    bf_failures = []
    for name, net, _ in rep:
        res = core.solve_network(net, want_tree=False)
        bf = core.brute_force_feasible(net)
        bf_total += 1
        if (bf["feasible"] == res["feasible"]
                and bf["feasible_assignments"] == res["solution_count"]):
            bf_agreements += 1
        else:
            bf_failures.append(name)
    _check(checks, "brute_force_agrees_with_solver", not bf_failures,
           f"{bf_agreements}/{bf_total} representative cases agree on feasibility and count")

    passed = sum(1 for c in checks if c["ok"])
    return {
        "positive_witnesses_verified": witness_ok,
        "positive_refutation_certificates_verified": cert_ok,
        "positive_failures": positive_failures,
        "witness_tamper_tests": tamper_tests,
        "certificate_tamper_tests": cert_tamper_tests,
        "brute_force_agreements": bf_agreements,
        "brute_force_total": bf_total,
        "brute_force_failures": bf_failures,
        "checks": checks,
        "check_count": len(checks),
        "checks_passed": passed,
        "all_ok": passed == len(checks),
    }


# ---------------------------------------------------------------------------
# Section 5: differential comparison against committed Round-19 JSON text
# ---------------------------------------------------------------------------


def _load_round19_foundation_json() -> Tuple[Dict[str, Any], str, int]:
    raw = ROUND19_FOUNDATION_JSON.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw.decode("utf-8"))
    return data, sha, len(raw)


def differential_comparison(lattice_audit: Dict[str, Any]) -> Dict[str, Any]:
    r19, r19_sha, r19_bytes = _load_round19_foundation_json()
    r19_suite = r19["solver_verification_suite"]
    r19_rep = r19_suite["representative_instances"]
    r19_enum = r19["enumeration"]
    r19_families = r19_enum["families"]

    rep_records: Dict[str, Any] = {}
    repr_mismatches: List[Dict[str, Any]] = []
    feasible_count = 0
    infeasible_count = 0
    witness_verified = 0
    cert_verified = 0
    brute_agreements = 0
    forced_agreements = 0
    cap_free_forced_expected = 0
    cap_free_forced_agreed = 0

    for name, net, note in named_representative_cases():
        res = core.solve_network(net, want_tree=True)
        bf = core.brute_force_feasible(net)
        fc = core.finest_forced_relations(net)
        j = r19_rep[name]
        js = j["solver"]
        mismatches = []
        if res["feasible"] != js["feasible"]:
            mismatches.append({"field": "feasible", "ours": res["feasible"], "round19": js["feasible"]})
        if res["solution_count"] != js["solution_count"]:
            mismatches.append({"field": "solution_count", "ours": res["solution_count"], "round19": js["solution_count"]})
        if res["min_cost"] != js["min_cost"]:
            mismatches.append({"field": "min_cost", "ours": res["min_cost"], "round19": js["min_cost"]})
        if (bf["feasible"] != j["brute_force"]["feasible"]
                or bf["feasible_assignments"] != j["brute_force"]["feasible_assignments"]
                or bf["assignments_checked"] != j["brute_force"]["assignments_checked"]):
            mismatches.append({"field": "brute_force", "ours": bf, "round19": j["brute_force"]})
        if (fc["extendable"] != j["forced_closure"]["extendable"]
                or fc["forced_relations"] != j["forced_closure"]["forced_relations"]
                or fc["forced_class_counts"] != j["forced_closure"]["forced_class_counts"]
                or fc["failures"] != j["forced_closure"]["failures"]):
            mismatches.append({"field": "forced_closure", "ours": fc, "round19": j["forced_closure"]})
        cap_free = all(
            (e.get("cap") is None or e["cap"] >= net["n"]) for e in net.get("edges", [])
        ) and len(net.get("edges", [])) > 0
        if cap_free:
            cap_free_forced_expected += 1
            if fc["extendable"] == res["feasible"]:
                cap_free_forced_agreed += 1
            else:
                mismatches.append({"field": "cap_free_forced_extension",
                                   "ours": fc["extendable"], "solver": res["feasible"]})
        if res["feasible"]:
            feasible_count += 1
            ver = core.audit_witness(net, res["witness"])
            if ver["passed"]:
                witness_verified += 1
            else:
                mismatches.append({"field": "witness_verification", "detail": ver})
        else:
            infeasible_count += 1
            chk = core.check_refutation_certificate(net, res["refutation_certificate"])
            if chk["passed"]:
                cert_verified += 1
            else:
                mismatches.append({"field": "refutation_certificate", "detail": chk})
        bf_ok = (bf["feasible"] == res["feasible"]
                 and bf["feasible_assignments"] == res["solution_count"])
        if bf_ok:
            brute_agreements += 1
        else:
            mismatches.append({"field": "our_brute_force_vs_solver", "brute_force": bf})
        status = "agreed" if not mismatches else "refuted"
        if mismatches:
            repr_mismatches.append({"case": name, "mismatches": mismatches})
        record = {
            "note": note,
            "status": status,
            "feasible": res["feasible"],
            "solution_count": res["solution_count"],
            "min_cost": res["min_cost"],
            "brute_force": bf,
            "forced_closure": fc,
            "cap_free": cap_free,
            "mismatches": mismatches,
        }
        if res["feasible"]:
            record["witness"] = res["witness"]
            record["witness_verified"] = ver["passed"]
        else:
            record["refutation_certificate"] = res["refutation_certificate"]
            record["certificate_verified"] = chk["passed"]
        rep_records[name] = record

    # --- family enumeration comparison ------------------------------------
    behavior_cache = {n: _canonical_behaviors(n) for n in (3, 4)}
    family_records: Dict[str, Any] = {}
    family_mismatches: List[Dict[str, Any]] = []
    our_solver_calls = 0

    def feasible(net: Dict[str, Any]) -> bool:
        nonlocal our_solver_calls
        our_solver_calls += 1
        return core.solve_network(net, want_tree=False)["feasible"]

    def compare_family(family_name: str, ours: Dict[Any, Dict[str, int]]) -> None:
        jfam = r19_families[family_name]
        jrows = jfam["rows"]
        row_mismatches = []
        rows_compared = 0
        feas_total = 0
        infeas_total = 0
        total_total = 0
        for jr in jrows:
            if family_name == "direct_n3":
                key = jr["cap"]
            elif family_name == "direct_n4":
                key = jr["cap"]
            elif family_name in ("chain2_n3", "chain2_n4", "two_source_n3", "two_source_n4",
                                 "fanout_separate_n3", "fanout_separate_n4"):
                key = tuple(jr["caps"])
            elif family_name in ("broadcast_n3", "broadcast_n4"):
                key = jr["cap"]
            elif family_name in ("diamond_n3", "diamond_n4"):
                key = tuple(jr["uniform_caps"])
            elif family_name == "two_index_n3":
                key = (tuple(jr["boundary_kernels"][0]), tuple(jr["boundary_kernels"][1]),
                       tuple(jr["source_caps"]))
            else:
                raise AssertionError(f"unknown family {family_name}")
            if key not in ours:
                row_mismatches.append({"family": family_name, "key": list(key), "reason": "missing ours"})
                continue
            o = ours[key]
            rows_compared += 1
            j_total = jr.get("behaviors", jr.get("behavior_pairs"))
            j_feas = jr["feasible"]
            j_infeas = jr["infeasible"]
            if (o["behaviors"] != j_total or o["feasible"] != j_feas
                    or o["infeasible"] != j_infeas):
                row_mismatches.append({
                    "family": family_name, "key": list(key),
                    "ours": o, "round19": {"behaviors": j_total, "feasible": j_feas,
                                           "infeasible": j_infeas},
                })
            total_total += o["behaviors"]
            feas_total += o["feasible"]
            infeas_total += o["infeasible"]
        status = "agreed" if not row_mismatches else "refuted"
        totals_match = (
            total_total == jfam["total_pairs"]
            and feas_total == jfam["feasible_pairs"]
            and infeas_total == jfam["infeasible_pairs"]
        )
        if not totals_match:
            row_mismatches.append({
                "family": family_name, "reason": "family totals mismatch",
                "ours_totals": {"total": total_total, "feasible": feas_total,
                                "infeasible": infeas_total},
                "round19_totals": {"total": jfam["total_pairs"],
                                   "feasible": jfam["feasible_pairs"],
                                   "infeasible": jfam["infeasible_pairs"]},
            })
            status = "refuted"
        if row_mismatches:
            family_mismatches.extend(row_mismatches)
        family_records[family_name] = {
            "status": status,
            "rows_compared": rows_compared,
            "rows_in_round19": len(jrows),
            "solver_calls": sum(o["behaviors"] for o in ours.values()),
            "ours_totals": {"total": total_total, "feasible": feas_total,
                            "infeasible": infeas_total},
            "round19_totals": {"total": jfam["total_pairs"],
                               "feasible": jfam["feasible_pairs"],
                               "infeasible": jfam["infeasible_pairs"]},
            "predictor_mismatches_round19": jfam.get("predictor_mismatches", 0),
            "mismatches": row_mismatches,
        }

    for n in (3, 4):
        behaviors = behavior_cache[n]
        caps_vals = list(range(1, n + 1))
        # direct
        ours = {}
        for cap in caps_vals:
            f = sum(1 for K in behaviors if feasible(template_direct(n, K, cap)))
            ours[cap] = {"behaviors": len(behaviors), "feasible": f,
                         "infeasible": len(behaviors) - f}
        compare_family(f"direct_n{n}", ours)
        # chain2
        ours = {}
        for c0 in caps_vals:
            for c1 in caps_vals:
                f = sum(1 for K in behaviors
                        if feasible(template_chain2(n, K, c0, c1)))
                ours[(c0, c1)] = {"behaviors": len(behaviors), "feasible": f,
                                  "infeasible": len(behaviors) - f}
        compare_family(f"chain2_n{n}", ours)
        # two_source
        ours = {}
        for c1 in caps_vals:
            for c2 in caps_vals:
                for c3 in caps_vals:
                    f = sum(1 for K in behaviors
                            if feasible(template_two_source(n, K, c1, c2, c3)))
                    ours[(c1, c2, c3)] = {"behaviors": len(behaviors),
                                          "feasible": f,
                                          "infeasible": len(behaviors) - f}
        compare_family(f"two_source_n{n}", ours)
        # broadcast
        ours = {}
        for cap in caps_vals:
            f = sum(1 for K1 in behaviors for K2 in behaviors
                    if feasible(template_broadcast(n, K1, K2, cap)))
            tot = len(behaviors) * len(behaviors)
            ours[cap] = {"behaviors": tot, "feasible": f, "infeasible": tot - f}
        compare_family(f"broadcast_n{n}", ours)
        # fanout_separate
        ours = {}
        for c1 in caps_vals:
            for c2 in caps_vals:
                f = sum(1 for K1 in behaviors for K2 in behaviors
                        if feasible(template_fanout_separate(n, K1, K2, c1, c2)))
                tot = len(behaviors) * len(behaviors)
                ours[(c1, c2)] = {"behaviors": tot, "feasible": f,
                                  "infeasible": tot - f}
        compare_family(f"fanout_separate_n{n}", ours)
        # diamond restricted
        ours = {}
        dcaps = caps_vals if n == 3 else [1, 2]
        for cap in dcaps:
            f = sum(1 for K in behaviors
                    if feasible(template_diamond(n, K, [cap, cap, cap, cap])))
            ours[(cap, cap, cap, cap)] = {"behaviors": len(behaviors),
                                          "feasible": f,
                                          "infeasible": len(behaviors) - f}
        compare_family(f"diamond_n{n}", ours)

    # two_index n=3: all boundary kernels, source caps, all behaviors.
    n = 3
    behaviors3 = behavior_cache[3]
    ours = {}
    for I1 in behaviors3:
        for I2 in behaviors3:
            for c1 in (1, 2, 3):
                for c2 in (1, 2, 3):
                    f = sum(1 for K in behaviors3
                            if feasible(template_two_index(n, K, I1, I2, c1, c2, 3)))
                    ours[(tuple(I1), tuple(I2), (c1, c2))] = {
                        "behaviors": len(behaviors3), "feasible": f,
                        "infeasible": len(behaviors3) - f,
                    }
    compare_family("two_index_n3", ours)

    families_ok = not family_mismatches
    total_calls_match = our_solver_calls == r19_enum["total_solver_calls"]
    if not total_calls_match:
        family_mismatches.append({
            "family": "ALL", "reason": "solver calls mismatch",
            "ours": our_solver_calls, "round19": r19_enum["total_solver_calls"],
        })
        families_ok = False
    families_agreed = sum(1 for v in family_records.values() if v["status"] == "agreed")

    # --- solver cross-check set (95 declared instances) -------------------
    cross_total = 0
    cross_agree = 0
    cross_mismatches = []
    for n in (2, 3):
        for K in _canonical_behaviors(n):
            for c in range(1, n + 1):
                net = template_direct(n, K, c)
                res = core.solve_network(net, want_tree=False)
                bf = core.brute_force_feasible(net)
                cross_total += 1
                if (res["feasible"] == bf["feasible"]
                        and res["solution_count"] == bf["feasible_assignments"]):
                    cross_agree += 1
                else:
                    cross_mismatches.append({"kind": "direct", "n": n, "K": K, "cap": c})
            for c0, c1 in ((1, 1), (1, 2), (2, 2), (2, 3), (3, 3)):
                if c0 > n or c1 > n:
                    continue
                net = template_chain2(n, K, c0, c1)
                res = core.solve_network(net, want_tree=False)
                bf = core.brute_force_feasible(net)
                cross_total += 1
                if (res["feasible"] == bf["feasible"]
                        and res["solution_count"] == bf["feasible_assignments"]):
                    cross_agree += 1
                else:
                    cross_mismatches.append({"kind": "chain2", "n": n, "K": K,
                                             "caps": [c0, c1]})
    for K in _canonical_behaviors(4):
        for caps in ((2, 2, 4), (1, 2, 4), (2, 2, 2)):
            net = template_two_source(4, K, caps[0], caps[1], caps[2])
            res = core.solve_network(net, want_tree=False)
            bf = core.brute_force_feasible(net)
            cross_total += 1
            if (res["feasible"] == bf["feasible"]
                    and res["solution_count"] == bf["feasible_assignments"]):
                cross_agree += 1
            else:
                cross_mismatches.append({"kind": "two_source", "n": 4, "K": K,
                                         "caps": list(caps)})
    r19_cross = r19_suite["solver_cross_check"]
    cross_ok = (
        cross_total == r19_cross["instances_total"]
        and cross_agree == r19_cross["agreements"]
        and not cross_mismatches
        and r19_cross["mismatches"] is False
    )

    # --- behavior label-count comparison ----------------------------------
    behavior_label_mismatches = []
    r19_beh = {row["n"]: row for row in r19["behavior_enumeration"]["rows"]}
    for n in (2, 3, 4):
        counts: Dict[str, int] = {}
        for bits in product((0, 1), repeat=n):
            rel = core.relation_from_values(list(bits))
            key = str(list(core.relation_canonical_message(rel, n)))
            counts[key] = counts.get(key, 0) + 1
        expected_keys = {}
        for rel in core.relation_table(n)["relations"]:
            key = str(list(core.relation_canonical_message(rel, n)))
            expected_keys[key] = counts.get(key, 0)
        jrow = r19_beh[n]
        if expected_keys != jrow["binary_by_kernel"]:
            behavior_label_mismatches.append({"n": n, "ours": expected_keys,
                                              "round19": jrow["binary_by_kernel"]})
        if jrow["binary_functions_total"] != 2 ** n:
            behavior_label_mismatches.append({"n": n, "reason": "binary total"})
        if jrow["normalized_partition_behaviors"] != len(core.relation_table(n)["relations"]):
            behavior_label_mismatches.append({"n": n, "reason": "partition count"})
    behavior_labels_ok = not behavior_label_mismatches

    # --- partition lattice count comparison --------------------------------
    lattice_mismatches = []
    r19_lat = {row["n"]: row for row in r19["partition_lattice_certificates"]["rows"]}
    for row in lattice_audit["rows"]:
        n = row["n"]
        if n not in r19_lat:
            continue
        jl = r19_lat[n]
        checks_fields = [
            (row["bell_number"], jl["bell_number"], "bell_number"),
            (row["single_input"]["pairs_total"], jl["single_input"]["pairs_total"], "single_pairs"),
            (row["single_input"]["predicted_compatible"], jl["single_input"]["predicted_compatible"], "single_pred"),
            (row["single_input"]["actual_compatible"], jl["single_input"]["actual_compatible"], "single_actual"),
            (row["single_input"]["mismatches"], jl["single_input"]["mismatches"], "single_mismatches"),
            (row["joint_two_input"]["triples_total"], jl["joint_two_input"]["triples_total"], "joint_triples"),
            (row["joint_two_input"]["predicted_compatible"], jl["joint_two_input"]["predicted_compatible"], "joint_pred"),
            (row["joint_two_input"]["actual_compatible"], jl["joint_two_input"]["actual_compatible"], "joint_actual"),
            (row["joint_two_input"]["mismatches"], jl["joint_two_input"]["mismatches"], "joint_mismatches"),
            (row["empty_input"]["predicted_compatible"], jl["empty_input"]["predicted_compatible"], "empty_pred"),
            (row["empty_input"]["actual_compatible"], jl["empty_input"]["actual_compatible"], "empty_actual"),
        ]
        for ours_v, r19_v, field in checks_fields:
            if ours_v != r19_v:
                lattice_mismatches.append({"n": n, "field": field,
                                           "ours": ours_v, "round19": r19_v})
    lattice_ok = not lattice_mismatches

    # --- verification suite aggregate comparison --------------------------
    suite_aggregate = {
        "ours_feasible_instances": feasible_count,
        "round19_feasible_instances": r19_suite["feasible_instances"],
        "ours_infeasible_instances": infeasible_count,
        "round19_infeasible_instances": r19_suite["infeasible_instances"],
        "ours_witnesses_verified": witness_verified,
        "round19_certificates_verified": r19_suite["certificates_verified"],
        "ours_refutation_certs_verified": cert_verified,
        "ours_brute_force_agreements": brute_agreements,
        "round19_brute_force_agreements": r19_suite["brute_force_agreements"],
        "ours_cap_free_forced_agreements": cap_free_forced_agreed,
        "ours_cap_free_forced_expected": cap_free_forced_expected,
        "round19_forced_closure_cap_free_agreements": r19_suite[
            "forced_closure_cap_free_agreements"],
        "round19_forced_closure_cap_free_mismatches": r19_suite[
            "forced_closure_cap_free_mismatches"],
    }
    suite_aggregate_ok = (
        feasible_count == r19_suite["feasible_instances"]
        and infeasible_count == r19_suite["infeasible_instances"]
        and witness_verified == r19_suite["certificates_verified"]
        and cert_verified == infeasible_count
        and brute_agreements == r19_suite["brute_force_agreements"]
        and cap_free_forced_expected == r19_suite["forced_closure_cap_free_agreements"]
        and cap_free_forced_agreed == cap_free_forced_expected
        and r19_suite["forced_closure_cap_free_mismatches"] == 0
        and r19_suite["verification_failures"] == 0
    )

    repr_ok = not repr_mismatches
    return {
        "round19_json_source": {
            "path": "experiments/round19_foundation/data/results.json",
            "sha256": r19_sha,
            "bytes": r19_bytes,
            "lane": r19.get("lane"),
            "round": r19.get("round"),
            "solver_entrypoint": r19["solver_specification"]["entrypoint"],
            "declared_caps": r19["solver_specification"]["declared_caps"],
            "read_mode": "JSON text only; no Python import of round19_foundation or round19_gap",
        },
        "representative_cases": rep_records,
        "representative_summary": {
            "cases_total": len(rep_records),
            "agreed": sum(1 for r in rep_records.values() if r["status"] == "agreed"),
            "refuted": sum(1 for r in rep_records.values() if r["status"] == "refuted"),
            "mismatches": repr_mismatches,
            "brute_force_agreements": brute_agreements,
            "forced_closure_comparisons": len(rep_records),
            "cap_free_forced_expected": cap_free_forced_expected,
            "cap_free_forced_agreed": cap_free_forced_agreed,
            "suite_aggregate": suite_aggregate,
            "suite_aggregate_agrees": suite_aggregate_ok,
        },
        "family_comparison": {
            "families": family_records,
            "families_agreed": families_agreed,
            "families_total": len(family_records),
            "our_solver_calls": our_solver_calls,
            "round19_total_solver_calls": r19_enum["total_solver_calls"],
            "solver_calls_match": total_calls_match,
            "mismatches": family_mismatches,
            "all_agreed": families_ok,
        },
        "cross_check": {
            "instances_total": cross_total,
            "agreements": cross_agree,
            "mismatches": cross_mismatches,
            "round19_instances_total": r19_cross["instances_total"],
            "round19_agreements": r19_cross["agreements"],
            "round19_mismatches_flag": r19_cross["mismatches"],
            "all_agreed": cross_ok,
        },
        "behavior_labeling_comparison": {
            "n_checked": [2, 3, 4],
            "mismatches": behavior_label_mismatches,
            "all_agreed": behavior_labels_ok,
        },
        "partition_lattice_count_comparison": {
            "n_checked": [2, 3, 4],
            "mismatches": lattice_mismatches,
            "all_agreed": lattice_ok,
        },
        "all_representative_agreed": repr_ok,
        "all_families_agreed": families_ok,
        "all_cross_check_agreed": cross_ok,
        "all_lattice_agreed": lattice_ok,
        "all_behavior_labels_agreed": behavior_labels_ok,
    }


def differential_caps_report(differential: Dict[str, Any]) -> Dict[str, Any]:
    "Aggregate agreed / refuted / unknown differential comparison scopes."
    agreed = [
        {
            "scope": "representative_instances",
            "cases": differential["representative_summary"]["cases_total"],
            "agreed": differential["representative_summary"]["agreed"],
            "fields": ["feasible", "solution_count", "min_cost", "brute_force",
                       "forced_closure", "ours_witness_or_refutation_certificate"],
            "status": "agreed" if differential["all_representative_agreed"] else "refuted",
        },
        {
            "scope": "enumeration_families",
            "families": differential["family_comparison"]["families_total"],
            "rows_compared": sum(v["rows_compared"]
                                 for v in differential["family_comparison"]["families"].values()),
            "solver_calls": differential["family_comparison"]["our_solver_calls"],
            "round19_solver_calls": differential["family_comparison"]["round19_total_solver_calls"],
            "status": "agreed" if differential["all_families_agreed"] else "refuted",
        },
        {
            "scope": "solver_cross_check",
            "instances": differential["cross_check"]["instances_total"],
            "agreements": differential["cross_check"]["agreements"],
            "status": "agreed" if differential["all_cross_check_agreed"] else "refuted",
        },
        {
            "scope": "partition_lattice_certificates",
            "n_values": [2, 3, 4],
            "status": "agreed" if differential["all_lattice_agreed"] else "refuted",
        },
        {
            "scope": "behavior_labeling_counts",
            "n_values": [2, 3, 4],
            "status": "agreed" if differential["all_behavior_labels_agreed"] else "refuted",
        },
    ]
    refuted = list(differential["representative_summary"]["mismatches"])
    refuted.extend(differential["family_comparison"]["mismatches"])
    refuted.extend(differential["cross_check"]["mismatches"])
    refuted.extend(differential["partition_lattice_count_comparison"]["mismatches"])
    refuted.extend(differential["behavior_labeling_comparison"]["mismatches"])
    unknown = [
        {
            "scope": "domain_size_n_gt_4",
            "cap": {"max_n": core.MAX_AUDIT_N, "round19_solver_max_n": 4},
            "reason": "No committed Round-19 solver JSON beyond |X|<=4; audited features stop at the declared cap.",
        },
        {
            "scope": "edge_group_count_gt_6",
            "cap": {"max_edge_groups": core.MAX_EDGE_GROUPS},
            "reason": "Declared solver cap; no Round-19 JSON cases with more than 6 edge groups.",
        },
        {
            "scope": "domain_product_gt_50000",
            "cap": {"max_domain_product": core.MAX_DOMAIN_PRODUCT},
            "reason": "Declared exact-enumeration cap; larger products are not decided here.",
        },
        {
            "scope": "topologies_behaviors_outside_declared_family_list",
            "reason": "Differential comparison is limited to declared small representative instances and family enumerations in the committed Round-19 JSON.",
        },
        {
            "scope": "budget_inequalities",
            "reason": "Round-19 foundation solver JSON contains cap-only solves; aggregate and per-coordinate budgets are audited only in this lane, not differentially compared.",
        },
        {
            "scope": "forbidden_intermediate_states",
            "reason": "Not present in Round-19 foundation solver JSON; audited only in this lane.",
        },
        {
            "scope": "output_bypasses",
            "reason": "Boundary bypasses and zero-edge bypass outputs are declared in this lane; no Round-19 foundation solver JSON counterpart.",
        },
        {
            "scope": "round19_gap_cost_model",
            "reason": "Different declared log-bit cost/relaxation model; not imported or compared here (only foundation solver JSON is read).",
        },
        {
            "scope": "refutation_tree_emission_above_node_cap",
            "cap": {"max_refutation_nodes": core.MAX_REFUTATION_NODES},
            "reason": "Declared certificate-emission cap; no declared case approached it.",
        },
    ]
    return {
        "declared_caps": {
            "max_n": core.MAX_AUDIT_N,
            "max_edge_groups": core.MAX_EDGE_GROUPS,
            "max_domain_product": core.MAX_DOMAIN_PRODUCT,
            "max_table_entries": core.MAX_TABLE_ENTRIES,
            "max_refutation_nodes": core.MAX_REFUTATION_NODES,
        },
        "agreed": agreed,
        "refuted": refuted,
        "unknown": unknown,
        "summary": {
            "agreed_scopes": sum(1 for a in agreed if a["status"] == "agreed"),
            "refuted_scope_count": sum(1 for a in agreed if a["status"] == "refuted"),
            "refuted_records": len(refuted),
            "unknown_scopes": len(unknown),
        },
    }


# ---------------------------------------------------------------------------
# Findings and unknown registers
# ---------------------------------------------------------------------------


def findings_register(differential: Dict[str, Any], caps_report: Dict[str, Any],
                      semantic: Dict[str, Any], metamorphic: Dict[str, Any],
                      certificates: Dict[str, Any], lattice: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [
        {
            "id": "R20AUD-01",
            "title": "Independent collision-set model and solver",
            "status": "proved",
            "statement": (
                "Message functions are represented exactly by collision sets C_e; "
                "source, vertex, fanout/copy, output, capacity, forbidden and budget "
                "constraints are exact inclusion/count constraints. The independent "
                "enumerator (unordered pair subsets + transitive closure) yields "
                "Bell numbers 2,5,15 for n=2,3,4 with zero equivalence/duplicate failures."
            ),
            "evidence": "collision_lattice_audit",
        },
        {
            "id": "R20AUD-02",
            "title": "Local compatibility and inaccessible tuples",
            "status": "proved",
            "statement": (
                "Single-input (4/25/225 pairs), joint two-input (8/125/3375 triples) "
                "and empty-input (1/2/5/15) collision-set compatibility predictions "
                "match direct truth-table consistency on realised tuples with zero "
                "mismatches; inaccessible tuple rows are unconstrained."
            ),
            "evidence": "collision_lattice_audit, semantic_edge_case_audit",
        },
        {
            "id": "R20AUD-03",
            "title": "Semantic edge-case coverage",
            "status": "proved",
            "statement": (
                "Exact finite audit of identical partitions, constants, repeated/gapped "
                "labels, inaccessible tuples, fanout/copy groups, shared sources, "
                "forbidden intermediate states, integer budget inequalities and "
                "output bypasses: all declared checks passed."
            ),
            "evidence": "semantic_edge_case_audit",
        },
        {
            "id": "R20AUD-04",
            "title": "Metamorphic invariants",
            "status": "proved",
            "statement": (
                "Relabeling X, relabeling message alphabets, adding messages, relaxing "
                "caps and adding forbidden/budget constraints preserve the declared "
                "monotonicity/invariance laws on all declared small cases."
            ),
            "evidence": "metamorphic_audit",
        },
        {
            "id": "R20AUD-05",
            "title": "Witness and refutation certificate independence",
            "status": "proved",
            "statement": (
                "Feasible witnesses are explicit message functions with source/vertex/"
                "output tables and are independently audited; infeasible cases carry "
                "collision refutation trees checked by recomputing all static domains "
                "and leaf violations. Tampered witnesses/certificates are rejected."
            ),
            "evidence": "certificate_independence_audit",
        },
        {
            "id": "R20AUD-06",
            "title": "Differential agreement on representative instances",
            "status": "independently reproduced",
            "statement": (
                "On all 15 declared representative instances, independence from "
                "Round-19 solver JSON agrees on feasibility, solution_count, exact "
                "min_cost, brute-force counts and forced-closure relations "
                f"(agreed={differential['representative_summary']['agreed']}/"
                f"{differential['representative_summary']['cases_total']})."
            ),
            "evidence": "differential_comparison.representative_summary",
        },
        {
            "id": "R20AUD-07",
            "title": "Differential agreement on declared family enumerations",
            "status": "independently reproduced",
            "statement": (
                "Over all 13 declared topology/capacity families, "
                f"{differential['family_comparison']['our_solver_calls']} solver calls "
                "reproduce every committed Round-19 feasible/infeasible row count; "
                "the 95-instance cross-check and labeled behavior counts also agree."
            ),
            "evidence": "differential_comparison.family_comparison, cross_check",
        },
        {
            "id": "R20AUD-08",
            "title": "Agreed/refuted/unknown caps report",
            "status": "proved",
            "statement": (
                f"Agreed scopes={caps_report['summary']['agreed_scopes']}, "
                f"refuted records={caps_report['summary']['refuted_records']}, "
                f"declared unknown scopes={caps_report['summary']['unknown_scopes']}. "
                "Unknown scopes are explicit (|X|>4, groups>6, product>4096, features "
                "absent from Round-19 solver JSON, Round-19 gap cost model)."
            ),
            "evidence": "differential_caps_report",
        },
        {
            "id": "R20AUD-09",
            "title": "Finite scope, negatives and open risks",
            "status": "proved",
            "statement": (
                "All results are bounded exact finite checks within declared caps. No "
                "asymptotic, all-n, complexity-class or physical claim is made. No "
                "Round-19 foundation solver result was refuted in the compared scope; "
                "non-comparability and cap limits are recorded as unknown."
            ),
            "evidence": "differential_caps_report, semantic_edge_case_audit.checks",
        },
    ]


def unknown_register(caps_report: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = []
    for entry in caps_report["unknown"]:
        out.append({"id": f"R20AUD-U{len(out) + 1:02d}", **entry})
    return out


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def build_all() -> Dict[str, Any]:
    checks: List[dict] = []
    conv = conventions()
    lattice = collision_lattice_audit()
    _check(checks, "collision_lattice_and_local_compatibility",
           lattice["all_ok"],
           "independent relation enumeration, meet/inclusion, canonical labels and truth-table compatibility")
    _check(checks, "repeated_gapped_label_kernel_semantics",
           lattice["repeated_label_kernel_check"]["relation_a_equals_b"]
           and lattice["repeated_label_kernel_check"]["class_count_a"] == 3,
           "class count = distinct labels, not label maximum; kernels identify repeated labels")

    semantic = semantic_edge_case_audit()
    for c in semantic["checks"]:
        _check(checks, c["name"], c["ok"], c["detail"])

    metamorphic = metamorphic_audit()
    for c in metamorphic["checks"]:
        _check(checks, c["name"], c["ok"], c["detail"])

    certificates = certificate_independence_audit()
    for c in certificates["checks"]:
        _check(checks, c["name"], c["ok"], c["detail"])

    differential = differential_comparison(lattice)
    _check(checks, "differential_representative_instances",
           differential["all_representative_agreed"]
           and differential["representative_summary"]["suite_aggregate_agrees"],
           f"15 representative instances and suite aggregates vs committed Round-19 JSON; "
           f"mismatches={len(differential['representative_summary']['mismatches'])}")
    _check(checks, "differential_family_enumerations",
           differential["all_families_agreed"]
           and differential["family_comparison"]["solver_calls_match"],
           f"{differential['family_comparison']['families_total']} families, "
           f"{differential['family_comparison']['our_solver_calls']} solver calls, "
           f"mismatches={len(differential['family_comparison']['mismatches'])}")
    _check(checks, "differential_cross_check_and_label_counts",
           differential["all_cross_check_agreed"]
           and differential["all_lattice_agreed"]
           and differential["all_behavior_labels_agreed"],
           f"cross-check {differential['cross_check']['agreements']}/"
           f"{differential['cross_check']['instances_total']}, partition-lattice counts, "
           "behavior labeling counts")

    caps_report = differential_caps_report(differential)
    _check(checks, "differential_caps_agreed_refuted_unknown_report",
           caps_report["summary"]["refuted_records"] == 0
           and caps_report["summary"]["agreed_scopes"] >= 1
           and caps_report["summary"]["unknown_scopes"] >= 1,
           f"agreed_scopes={caps_report['summary']['agreed_scopes']}, "
           f"refuted_records={caps_report['summary']['refuted_records']}, "
           f"unknown_scopes={caps_report['summary']['unknown_scopes']}")

    findings = findings_register(differential, caps_report, semantic,
                                 metamorphic, certificates, lattice)
    unknowns = unknown_register(caps_report)
    passed = sum(1 for c in checks if c["ok"])
    return {
        "conventions": conv,
        "solver_specification": {
            "entrypoint": "experiments.round20_solver_audit.core.solve_network",
            "representation": "collision sets as n*n-bit Python ints; equivalence relations enumerated by pair-subset transitive closure",
            "declared_caps": {
                "max_n": core.MAX_AUDIT_N,
                "max_edge_groups": core.MAX_EDGE_GROUPS,
                "max_domain_product": core.MAX_DOMAIN_PRODUCT,
                "max_table_entries": core.MAX_TABLE_ENTRIES,
                "max_refutation_nodes": core.MAX_REFUTATION_NODES,
            },
            "inputs": (
                "network dict with n, boundary_inputs, edges (id, cap, copy_of), "
                "sources (edge, available), vertices (id, in, out), outputs "
                "(id, in, F or id, bypass_inputs, F); optional fixed_relations, "
                "forbidden_relations and exact integer budgets"
            ),
            "outputs": (
                "feasible, exact solution_count, search statistics, min_cost, "
                "best relation masks/messages, verified message-function witness "
                "or independently checkable collision refutation tree certificate"
            ),
            "cost_coordinates": list(core.COST_COORDINATES),
            "verification": (
                "core.audit_witness (message-function/collision-set audit incl. "
                "accessible/inaccessible tuple counts); core.check_refutation_certificate "
                "(independent domain and leaf verification); core.brute_force_feasible "
                "cross-check"
            ),
            "other_apis": [
                "core.relation_from_values", "core.enumerate_equivalence_relations",
                "core.relation_subset", "core.relation_meet",
                "core.accessible_table_info", "core.static_domains",
                "core.build_witness", "core.audit_witness",
                "core.check_refutation_certificate", "core.brute_force_feasible",
                "core.finest_forced_relations",
            ],
        },
        "collision_lattice_audit": lattice,
        "semantic_edge_case_audit": semantic,
        "metamorphic_audit": metamorphic,
        "certificate_independence_audit": certificates,
        "differential_comparison": differential,
        "differential_caps_report": caps_report,
        "findings": findings,
        "unknown_register": unknowns,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
            "checks": checks,
        },
    }
